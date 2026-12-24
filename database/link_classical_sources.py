#!/usr/bin/env python3
"""Backfill source/page citations for indexed roots already present in SQLite.

Supports the exact OpenITI text files used by the Jamharat, Maqayis and
al-Sihah extractors. It never creates roots or marks evidence verified.
"""
import argparse,re,sqlite3
from collections import OrderedDict
from pathlib import Path

BASE=Path(__file__).resolve().parent
SOURCES=[
 ('JAMHARAT_AL_LUGHA',Path('/tmp/jamharat.txt'),'jamharat'),
 ('MAQAYIS_OPENITI',Path('/tmp/0395IbnFarisQazwini.MucjamMaqayis.Shamela0021710-ara1'),'maqayis'),
 ('AL_SIHAH_OPENITI',Path('/tmp/0393IbnHammadJawhari.SihahTajLugha.Shamela0023235-ara1'),'sihah'),
]
PAGE=re.compile(r'PageV(\d+)P(\d+)')
J_HEAD=re.compile(r'^# \[\s*([ء-ي]{3})\s*\]')
M_HEAD=re.compile(r'^### \|\s*\(([ء-ي]{3})\)\s*$')
S_HEAD=re.compile(r'^### \|\s*\[([ء-ي]{3})\]\s*$')

def extract(path,kind):
 refs=OrderedDict(); page=''; section=''; active=(kind!='jamharat'); heads=0
 with path.open(encoding='utf-8') as f:
  for n,line in enumerate(f,1):
   pm=PAGE.search(line)
   if pm:
    page=f'ج{int(pm.group(1)):02d} ص{int(pm.group(2)):03d}'
   if kind=='jamharat' and line.startswith('# | ( باب '):
    section=line.strip('# |() '); active=('الثلاثي' in section); continue
   if kind=='maqayis' and (line.startswith('### | [باب') or line.startswith('# [باب')):
    section=line.strip('# |[]')
   if kind=='sihah' and (line.startswith('### | فصل') or line.startswith('### | باب') or line.startswith('### | كتاب')):
    section=line[7:].strip()
   if not active: continue
   pat={'jamharat':J_HEAD,'maqayis':M_HEAD,'sihah':S_HEAD}[kind]
   m=pat.match(line)
   if not m: continue
   root=m.group(1); heads+=1
   refs.setdefault((root,page),(n,section))
 return refs,heads

def main():
 ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--dry-run',action='store_true'); a=ap.parse_args()
 con=sqlite3.connect(BASE/'acl_roots.sqlite3'); con.execute('PRAGMA foreign_keys=ON')
 try:
  summaries=[]; plans=[]
  for code,path,kind in SOURCES:
   if not path.exists(): raise SystemExit(f'Missing source text: {path}')
   refs,heads=extract(path,kind); sidrow=con.execute('SELECT id FROM sources WHERE code=?',(code,)).fetchone()
   if not sidrow: raise SystemExit(f'Missing source registry code: {code}')
   sid=sidrow[0]; missing=[]; inserts=[]; distinct=set()
   for (root,page),(n,section) in refs.items():
    row=con.execute('SELECT id FROM roots WHERE normalized=?',(root,)).fetchone()
    if not row: missing.append(root); continue
    distinct.add(root)
    entry=f'{section}; رأس المادة {root}؛ سطر النص {n}'
    inserts.append((row[0],sid,page,entry,'headword','عنوان مادة فقط؛ لم يُنسخ نص التعريف أو الشواهد.',0))
   if missing: raise SystemExit(f'{code}: {len(missing)} extracted headings absent from roots: {missing[:20]}')
   new=sum(1 for x in inserts if not con.execute('SELECT 1 FROM root_sources WHERE root_id=? AND source_id=? AND evidence_type=? AND page_ref IS ?', (x[0],x[1],x[4],x[2])).fetchone())
   summaries.append((code,heads,len(refs),len(distinct),new)); plans.append((code,inserts,new))
  for x in summaries: print(f'{x[0]}: headings={x[1]}, unique root/page refs={x[2]}, distinct roots={x[3]}, new refs={x[4]}')
  if a.dry_run: print('DRY RUN: no writes'); return
  with con:
   for code,inserts,new in plans:
    for row in inserts: con.execute('INSERT OR IGNORE INTO root_sources(root_id,source_id,page_ref,entry_ref,evidence_type,quotation_note,verified) VALUES(?,?,?,?,?,?,?)',row)
    batch=f'{code.lower()}_source_crosslinks_20261224'
    con.execute('INSERT OR IGNORE INTO ingestion_batches(batch_name,source_description,record_count,status) VALUES(?,?,?,\'validated\')',(batch,f'Backfill indexed headword source/page citations for existing roots from {code}; no roots created.',new))
  for code,_,_ in plans:
   print(code,'total source links',con.execute('SELECT COUNT(*) FROM root_sources rs JOIN sources s ON s.id=rs.source_id WHERE s.code=?',(code,)).fetchone()[0])
 finally: con.close()
if __name__=='__main__': main()
