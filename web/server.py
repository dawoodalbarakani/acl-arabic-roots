#!/usr/bin/env python3
"""Read-only web interface for the ACL Arabic roots SQLite database."""
from __future__ import annotations
import argparse, json, mimetypes, os, re, sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[1]
WEB = Path(__file__).resolve().parent
DB_PATH = Path(os.environ.get('ACL_ROOTS_DB', ROOT / 'database/acl_roots.sqlite3')).resolve()
LIMIT_MAX = 100

def connect():
    # Read-only mode prevents the public web process from changing editorial data.
    db = sqlite3.connect(f'file:{DB_PATH}?mode=ro', uri=True, timeout=5)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA query_only=ON')
    return db

def stats(db):
    total = db.execute('SELECT COUNT(*) FROM roots').fetchone()[0]
    statuses = {r['status']: r['n'] for r in db.execute('SELECT status, COUNT(*) n FROM roots GROUP BY status')}
    types = {r['root_type']: r['n'] for r in db.execute('SELECT root_type, COUNT(*) n FROM roots GROUP BY root_type')}
    return {'roots': total, 'sources': db.execute('SELECT COUNT(*) FROM sources').fetchone()[0],
            'references': db.execute('SELECT COUNT(*) FROM root_sources').fetchone()[0],
            'verified_references': db.execute('SELECT COUNT(*) FROM root_sources WHERE verified=1').fetchone()[0],
            'statuses': statuses, 'types': types}

def root_list(db, params):
    q = (params.get('q') or [''])[0].strip()
    letter = (params.get('letter') or [''])[0].strip()
    status = (params.get('status') or [''])[0].strip()
    root_type = (params.get('type') or [''])[0].strip()
    source = (params.get('source') or [''])[0].strip()
    try: limit = max(1, min(LIMIT_MAX, int((params.get('limit') or ['30'])[0])))
    except ValueError: limit = 30
    try: offset = max(0, int((params.get('offset') or ['0'])[0]))
    except ValueError: offset = 0
    where, args = [], []
    if q:
        where.append('(r.canonical LIKE ? OR r.normalized LIKE ? OR r.radical_1 LIKE ? OR r.radical_2 LIKE ? OR COALESCE(r.radical_3,\'\') LIKE ?)')
        args.extend([f'%{q}%'] * 5)
    if letter:
        where.append('r.radical_1 = ?'); args.append(letter)
    if status:
        where.append('r.status = ?'); args.append(status)
    if root_type:
        where.append('r.root_type = ?'); args.append(root_type)
    if source:
        where.append('EXISTS (SELECT 1 FROM root_sources rs JOIN sources s ON s.id=rs.source_id WHERE rs.root_id=r.id AND s.code=?)'); args.append(source)
    clause = (' WHERE ' + ' AND '.join(where)) if where else ''
    total = db.execute('SELECT COUNT(*) FROM roots r' + clause, args).fetchone()[0]
    sql = '''SELECT r.id, r.canonical, r.normalized, r.radical_count, r.root_type, r.status,
      r.confidence, (SELECT COUNT(*) FROM root_sources rs WHERE rs.root_id=r.id) reference_count,
      (SELECT COUNT(*) FROM root_sources rs WHERE rs.root_id=r.id AND rs.verified=1) verified_count
      FROM roots r''' + clause + ' ORDER BY r.canonical COLLATE NOCASE, r.id LIMIT ? OFFSET ?'
    rows = [dict(x) for x in db.execute(sql, args + [limit, offset])]
    return {'items': rows, 'total': total, 'limit': limit, 'offset': offset}

def root_detail(db, root_id):
    row = db.execute('SELECT * FROM roots WHERE id=?', (root_id,)).fetchone()
    if not row: return None
    data = dict(row)
    data['radicals'] = [data[f'radical_{i}'] for i in range(1, 7) if data.get(f'radical_{i}')]
    data['references'] = [dict(x) for x in db.execute('''SELECT s.code, s.title, s.author, s.edition, s.publisher, s.url,
      rs.page_ref, rs.entry_ref, rs.evidence_type, rs.verified, rs.quotation_note
      FROM root_sources rs JOIN sources s ON s.id=rs.source_id WHERE rs.root_id=?
      ORDER BY s.title, rs.page_ref, rs.entry_ref''', (root_id,))]
    data['meanings'] = [dict(x) for x in db.execute('SELECT meaning,domain,sense_order,status,note FROM meanings WHERE root_id=? ORDER BY sense_order', (root_id,))]
    data['variants'] = [dict(x) for x in db.execute('SELECT form,variant_type,note FROM root_variants WHERE root_id=?', (root_id,))]
    data['derivatives'] = [dict(x) for x in db.execute('SELECT lemma,part_of_speech,vocalization,grammatical_note FROM derivatives WHERE root_id=?', (root_id,))]
    return data

def sources_list(db):
    return [dict(x) for x in db.execute('''SELECT s.id,s.code,s.title,s.author,s.edition,s.publisher,s.publication_year,s.source_type,s.url,s.license,
      COUNT(rs.root_id) reference_count, COUNT(DISTINCT rs.root_id) root_count
      FROM sources s LEFT JOIN root_sources rs ON rs.source_id=s.id GROUP BY s.id ORDER BY s.title''')]

class Handler(BaseHTTPRequestHandler):
    server_version = 'ACLRoots/1.0'
    def send_json(self, payload, status=200):
        body = json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Content-Length',str(len(body))); self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff'); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        parsed = urlparse(self.path); path = parsed.path; params = parse_qs(parsed.query)
        try:
            if path == '/api/stats':
                with connect() as db: return self.send_json(stats(db))
            if path == '/api/roots':
                with connect() as db: return self.send_json(root_list(db, params))
            match = re.fullmatch(r'/api/roots/(\d+)', path)
            if match:
                with connect() as db: data = root_detail(db, int(match.group(1)))
                return self.send_json(data or {'error':'root_not_found'}, 200 if data else 404)
            if path == '/api/sources':
                with connect() as db: return self.send_json({'items': sources_list(db)})
            if path == '/api/health':
                with connect() as db: db.execute('SELECT 1')
                return self.send_json({'status':'ok','database':'read-only'})
            relative = 'static/index.html' if path == '/' else 'static/' + path.lstrip('/')
            target = (WEB / relative).resolve()
            if not target.is_relative_to(WEB / 'static') or not target.is_file():
                return self.send_json({'error':'not_found'},404)
            body = target.read_bytes(); mime = mimetypes.guess_type(str(target))[0] or 'application/octet-stream'
            self.send_response(200); self.send_header('Content-Type',mime + ('; charset=utf-8' if mime.startswith('text/') or 'javascript' in mime else ''))
            self.send_header('Content-Length',str(len(body))); self.send_header('X-Content-Type-Options','nosniff'); self.end_headers(); self.wfile.write(body)
        except sqlite3.Error as exc:
            self.send_json({'error':'database_error','message':str(exc)},500)
    def log_message(self, fmt, *args):
        print('%s - %s' % (self.address_string(), fmt % args))

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='ACL Arabic roots read-only web app')
    parser.add_argument('--host', default='127.0.0.1'); parser.add_argument('--port', type=int, default=8787)
    args = parser.parse_args()
    print(f'ACL Roots web app: http://{args.host}:{args.port} | DB: {DB_PATH}')
    ThreadingHTTPServer((args.host,args.port), Handler).serve_forever()
