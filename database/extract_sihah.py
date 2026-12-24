#!/usr/bin/env python3
"""Extract three-letter indexed entries from the OpenITI al-Sihah text.

This creates candidate root records only; four/five-letter entries and
ambiguous/non-root headings are deliberately excluded for separate review.
"""
import argparse,csv,re,sqlite3
from collections import OrderedDict
from pathlib import Path
DB=Path(__file__).resolve().parent/'acl_roots.sqlite3'
CORPUS=Path('/tmp/0393IbnHammadJawhari.SihahTajLugha.Shamela0023235-ara1')
OUT=Path(__file__).resolve().parent/'sihah_triliteral_candidates.csv'
HEAD=re.compile(r'^### \|\s*\[([ء-ي]{3})\]\s*$')
PAGE=re.compile(r'PageV(\d+)P(\d+)')
FIELDS=['canonical','normalized','radical_count','radical_1','radical_2','radical_3','radical_4','radical_5','radical_6','root_type','status','source_code','page_ref','entry_ref','evidence_type','verified','quotation_note','editorial_note']
def main():
 p=argparse.ArgumentParser();p.add_argument('--input',type=Path,default=CORPUS);p.add_argument('--output',type=Path,default=OUT);a=p.parse_args()
 if not a.input.exists():raise SystemExit(f'Missing corpus: {a.input}')
 c=sqlite3.connect(DB);existing={x[0] for x in c.execute('select normalized from roots')};c.close()
 found=OrderedDict();page='';section=''
 for n,line in enumerate(a.input.read_text(encoding='utf8').splitlines(),1):
  pm=PAGE.search(line)
  if pm:page=f'ج{int(pm.group(1)):02d} ص{int(pm.group(2)):03d}'
  if line.startswith('### | فصل') or line.startswith('### | باب') or line.startswith('### | كتاب'):section=line[7:].strip()
  m=HEAD.match(line)
  if not m:continue
  root=m.group(1)
  if root in existing or root in found:continue
  found[root]=(n,page,section)
 with a.output.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader()
  for root,(n,page,section) in found.items():
   w.writerow({'canonical':root,'normalized':root,'radical_count':3,'radical_1':root[0],'radical_2':root[1],'radical_3':root[2],'root_type':'triliteral','status':'candidate','source_code':'AL_SIHAH_OPENITI','page_ref':page,'entry_ref':f'{section}; عنوان المادة {root}؛ سطر النص {n}','evidence_type':'headword','verified':0,'quotation_note':'عنوان مادة فقط؛ لم ينسخ نص المعنى.','editorial_note':'مرشح مستخرج آلياً من عنوان ثلاثي في نص الصحاح ضمن OpenITI؛ لا يثبت وحده أصالة الجذر أو تحليله الصرفي. يحتاج مراجعة علمية ومقابلة الطبعة. النص الرقمي CC BY-NC-SA 4.0؛ تحفظ النسبة وعدم الاستخدام التجاري والمشاركة بالمثل.'})
 print(f'New unique three-letter headings: {len(found)}; skipped existing: {len(existing)}; output: {a.output}')
if __name__=='__main__':main()
