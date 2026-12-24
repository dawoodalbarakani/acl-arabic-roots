#!/usr/bin/env python3
"""Extract indexed triliteral headwords from Jamharat digital text as unverified candidates."""
import argparse, csv, re, sqlite3
from collections import OrderedDict
from pathlib import Path

DB = Path(__file__).resolve().parent / 'acl_roots.sqlite3'
CORPUS = Path('/tmp/jamharat.txt')
OUT = Path(__file__).resolve().parent / 'jamharat_triliteral_candidates.csv'
AR = 'ءاأإؤئابتثجحخدذرزسشصضطظعغفقكلمنهويى'
HEAD = re.compile(r'^# \[\s*([' + AR + r']{3})\s*\]')
PAGE = re.compile(r'PageV\d+P(\d+)')
FIELDS = ['canonical','normalized','radical_count','radical_1','radical_2','radical_3','radical_4','radical_5','radical_6','root_type','status','source_code','page_ref','entry_ref','evidence_type','verified','quotation_note','editorial_note']

def main():
 p=argparse.ArgumentParser(); p.add_argument('--output',type=Path,default=OUT); a=p.parse_args()
 if not CORPUS.exists(): raise SystemExit(f'Missing corpus: {CORPUS}')
 con=sqlite3.connect(DB); existing={x[0] for x in con.execute('select normalized from roots')}; con.close()
 found=OrderedDict(); active=False; section=''; page=''
 for lineno,line in enumerate(CORPUS.read_text(encoding='utf-8').splitlines(),1):
  pm=PAGE.search(line)
  if pm: page=pm.group(1)
  if line.startswith('# | ( باب '):
   section=line.strip('# |() ')
   active=('الثلاثي' in section)
   continue
  if not active: continue
  m=HEAD.match(line)
  if not m: continue
  root=m.group(1)
  if root in existing or root in found: continue
  found[root]=(lineno,page,section)
 with a.output.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=FIELDS); w.writeheader()
  for root,(line,page,section) in found.items():
   w.writerow({'canonical':root,'normalized':root,'radical_count':3,'radical_1':root[0],'radical_2':root[1],'radical_3':root[2],'root_type':'triliteral','status':'candidate','source_code':'JAMHARAT_AL_LUGHA','page_ref':f'ج1 ص{page}' if page else 'موضع الصفحة غير مستخرج','entry_ref':f'{section}؛ رأس المادة {root}؛ سطر النص {line}','evidence_type':'headword','verified':0,'editorial_note':'استخراج آلي لرأس مادة ثلاثي بين معقوفين في أبواب الثلاثي من النص الرقمي لجمهرة اللغة. مرشح معجمي لا يثبت وحده التحليل الصرفي أو أصالة الجذر؛ يحتاج مقابلة الطبعة المطبوعة ومراجعة علمية. لم تُنسخ نصوص المواد. '})
 print(f'Extracted {len(found)} new unique triliteral headwords; skipped {len(existing)} already present. Output: {a.output}')
 print('Initial letters:',', '.join(f'{ch}:{sum(r.startswith(ch) for r in found)}' for ch in sorted(set(r[0] for r in found))))
if __name__=='__main__': main()
