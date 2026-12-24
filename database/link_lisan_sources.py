#!/usr/bin/env python3
"""Attach all three-letter Lisan al-Arab headword citations to existing roots.

Idempotent: the root_sources primary key prevents duplicate source/page links.
No root records are created or promoted by this operation.
"""
import argparse, re, sqlite3
from collections import OrderedDict
from pathlib import Path

DB=Path(__file__).resolve().parent/'acl_roots.sqlite3'
DEFAULT_INPUT=Path('/tmp/lisan_al_arab.mARkdown')
HEAD=re.compile(r'^### \$\s*([^:：]+?)\s*[:：]')
PAGE=re.compile(r'PageV(\d+)P(\d+)')
MARKS=re.compile(r'[\sـًٌٍَُِّْٰٕٖٜۣٓٔٗ٘ٙٚٛٝٞ۟۠ۡۢۤۥۦۧۨ۩۪ۭ۫۬]')
ARABIC=re.compile(r'^[ء-ي]{3}$')
BATCH='lisan_al_arab_source_crosslinks_20261224'

def main():
 ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--input',type=Path,default=DEFAULT_INPUT); ap.add_argument('--dry-run',action='store_true'); a=ap.parse_args()
 if not a.input.exists(): raise SystemExit(f'Missing input: {a.input}')
 refs=OrderedDict(); page=''; section=''; heading_count=0
 with a.input.open(encoding='utf-8') as f:
  for n,line in enumerate(f,1):
   pm=PAGE.search(line)
   if pm: page=f'ج{int(pm.group(1)):02d} ص{int(pm.group(2)):03d}'
   if line.startswith('### || فصل') or line.startswith('### || باب') or line.startswith('### || كتاب'): section=line[7:].strip()
   m=HEAD.match(line)
   if not m: continue
   root=MARKS.sub('',m.group(1).strip())
   if not ARABIC.fullmatch(root): continue
   heading_count+=1
   refs.setdefault((root,page),(n,section,m.group(1).strip()))
 con=sqlite3.connect(DB); con.execute('PRAGMA foreign_keys=ON')
 try:
  sid=con.execute("SELECT id FROM sources WHERE code='LISAN_AL_ARAB'").fetchone()
  if not sid: raise SystemExit('Missing LISAN_AL_ARAB source')
  sid=sid[0]; inserted=0; missing=[]
  for (root,page),(n,section,raw) in refs.items():
   row=con.execute('SELECT id FROM roots WHERE normalized=?',(root,)).fetchone()
   if not row: missing.append(root); continue
   if a.dry_run: continue
   cur=con.execute('''INSERT OR IGNORE INTO root_sources(root_id,source_id,page_ref,entry_ref,evidence_type,quotation_note,verified)
     VALUES(?,?,?,?,?,?,0)''',(row[0],sid,page,f'{section}; رأس المادة {raw}؛ سطر OpenITI {n}','headword','عنوان مادة فقط؛ لم يُنسخ نص التعريف أو الشواهد.'))
   inserted+=cur.rowcount
  if missing: raise SystemExit(f'{len(missing)} headings have no exact normalized root in database: {missing[:20]}')
  if a.dry_run:
   print(f'DRY RUN: headings={heading_count}; unique root/page citations={len(refs)}; all roots exist; no writes')
  else:
   con.execute('INSERT OR IGNORE INTO ingestion_batches(batch_name,source_description,record_count,status) VALUES(?,?,? ,\'validated\')',(BATCH,'Idempotent source-link enrichment from OpenITI Lisan al-Arab headings; no root records created.',inserted))
   con.commit()
   distinct=con.execute("SELECT COUNT(DISTINCT rs.root_id) FROM root_sources rs JOIN sources s ON s.id=rs.source_id WHERE s.code='LISAN_AL_ARAB'").fetchone()[0]
   total=con.execute("SELECT COUNT(*) FROM root_sources rs JOIN sources s ON s.id=rs.source_id WHERE s.code='LISAN_AL_ARAB'").fetchone()[0]
   print(f'headings={heading_count}; unique root/page citations={len(refs)}; inserted links={inserted}; total Lisan links={total}; distinct roots cited={distinct}')
 finally: con.close()
if __name__=='__main__': main()
