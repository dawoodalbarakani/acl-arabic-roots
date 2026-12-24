#!/usr/bin/env python3
"""Extract three-radical article headings from the OpenITI Maqayis text.

The output is a candidate index only. It intentionally stores no dictionary
prose and never marks roots verified/attested.
"""
import argparse, csv, re, sqlite3
from collections import OrderedDict
from pathlib import Path

DB=Path(__file__).resolve().parent/'acl_roots.sqlite3'
CORPUS=Path('/tmp/0395IbnFarisQazwini.MucjamMaqayis.Shamela0021710-ara1')
OUT=Path(__file__).resolve().parent/'maqayis_triliteral_candidates.csv'
AR='ءاأإؤئابتثجحخدذرزسشصضطظعغفقكلمنهويى'
HEAD=re.compile(r'^### \|\s*\(([ء-ي]{3})\)\s*$')
PAGE=re.compile(r'PageV(\d+)P(\d+)')
FIELDS=['canonical','normalized','radical_count','radical_1','radical_2','radical_3','radical_4','radical_5','radical_6','root_type','status','source_code','page_ref','entry_ref','evidence_type','verified','quotation_note','editorial_note']

def main():
 p=argparse.ArgumentParser();p.add_argument('--input',type=Path,default=CORPUS);p.add_argument('--output',type=Path,default=OUT);a=p.parse_args()
 if not a.input.exists(): raise SystemExit(f'Missing corpus: {a.input}')
 con=sqlite3.connect(DB);existing={x[0] for x in con.execute('select normalized from roots')};con.close()
 found=OrderedDict();page='';section=''
 for lineno,line in enumerate(a.input.read_text(encoding='utf-8').splitlines(),1):
  pm=PAGE.search(line)
  if pm: page=f'ج{int(pm.group(1)):02d} ص{int(pm.group(2)):03d}'
  if line.startswith('### | [باب') or line.startswith('# [باب'):
   section=line.strip('# |[]')
  m=HEAD.match(line)
  if not m: continue
  root=m.group(1)
  if root in existing or root in found: continue
  found[root]=(lineno,page,section)
 with a.output.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader()
  for root,(lineno,page,section) in found.items():
   w.writerow({'canonical':root,'normalized':root,'radical_count':3,'radical_1':root[0],'radical_2':root[1],'radical_3':root[2],'root_type':'triliteral','status':'candidate','source_code':'MAQAYIS_OPENITI','page_ref':page,'entry_ref':f'{section}; عنوان المادة {root}؛ سطر النص {lineno}','evidence_type':'headword','verified':0,'quotation_note':'رأس مادة معجمي فقط؛ لم يُنسخ نص المعنى.','editorial_note':'مرشح مستخرج آلياً من عنوان ثلاثي في نص مقاييس اللغة ضمن OpenITI؛ لا يثبت وحده أصالة الجذر أو تحليله الصرفي. يحتاج مراجعة علمية ومقابلة الطبعة المطبوعة. النص الرقمي CC BY-NC-SA 4.0؛ تحفظ النسبة وعدم الاستخدام التجاري والمشاركة بالمثل.'})
 print(f'New unique three-letter headings: {len(found)}; skipped existing: {len(existing)}; output: {a.output}')
 print('First letters:',', '.join(f'{ch}:{sum(r.startswith(ch) for r in found)}' for ch in sorted({r[0] for r in found})))
if __name__=='__main__':main()
