#!/usr/bin/env python3
"""Extract three-letter entry headings from the full OpenITI Lisan al-Arab text.

All extracted records remain candidates. Heading length is not proof of a
lexical root or of its morphological status; longer entries are counted but
left for a separate workflow.
"""
import argparse, csv, re, sqlite3
from collections import OrderedDict, Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
DB = BASE / 'acl_roots.sqlite3'
DEFAULT_INPUT = Path('/tmp/lisan_al_arab.mARkdown')
DEFAULT_OUTPUT = BASE / 'lisan_triliteral_candidates.csv'
HEAD = re.compile(r'^### \$\s*([^:：]+?)\s*[:：]')
PAGE = re.compile(r'PageV(\d+)P(\d+)')
MARKS = re.compile(r'[\sـًٌٍَُِّْٰٕٖٜٟٓٔٗ٘ٙٚٛٝٞۖ-ۭ]')
ARABIC = re.compile(r'^[ء-ي]{3}$')
FIELDS = ['canonical','normalized','radical_count','radical_1','radical_2','radical_3','radical_4','radical_5','radical_6','root_type','status','source_code','page_ref','entry_ref','evidence_type','verified','quotation_note','editorial_note']

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input',type=Path,default=DEFAULT_INPUT)
    ap.add_argument('--output',type=Path,default=DEFAULT_OUTPUT)
    a=ap.parse_args()
    if not a.input.exists(): raise SystemExit(f'Missing input: {a.input}')
    con=sqlite3.connect(DB)
    existing={r[0] for r in con.execute('SELECT normalized FROM roots')}
    con.close()
    found=OrderedDict(); lengths=Counter(); page=''; section=''
    with a.input.open(encoding='utf-8') as f:
      for n,line in enumerate(f,1):
        pm=PAGE.search(line)
        if pm: page=f'ج{int(pm.group(1)):02d} ص{int(pm.group(2)):03d}'
        if line.startswith('### || فصل') or line.startswith('### || باب') or line.startswith('### || كتاب'):
            section=line[7:].strip()
        m=HEAD.match(line)
        if not m: continue
        raw=m.group(1).strip(); key=MARKS.sub('',raw)
        lengths[len(key)] += 1
        if not ARABIC.fullmatch(key) or key in existing or key in found: continue
        found[key]=(n,page,section,raw)
    with a.output.open('w',encoding='utf-8-sig',newline='') as f:
      w=csv.DictWriter(f,fieldnames=FIELDS); w.writeheader()
      for root,(n,page,section,raw) in found.items():
        w.writerow({'canonical':root,'normalized':root,'radical_count':3,'radical_1':root[0],'radical_2':root[1],'radical_3':root[2],'root_type':'triliteral','status':'candidate','source_code':'LISAN_AL_ARAB','page_ref':page,'entry_ref':f'{section}; رأس المادة {raw}؛ سطر OpenITI {n}','evidence_type':'headword','verified':0,'quotation_note':'عنوان مادة فقط؛ لم يُنسخ نص التعريف أو الشواهد.','editorial_note':'مرشح مستخرج آلياً من عنوان مادة ثلاثي في لسان العرب ضمن OpenITI؛ لا يثبت وحده أصالة الجذر أو تحليله الصرفي. يحتاج مراجعة علمية ومقابلة موضعه. النص الرقمي وفق CC BY-NC-SA 4.0؛ تحفظ النسبة وعدم الاستخدام التجاري والمشاركة بالمثل.'})
    print('Heading lengths:',dict(sorted(lengths.items())))
    print(f'Unique new triliteral candidates: {len(found)}; existing roots skipped: {len(existing)}; output: {a.output}')

if __name__=='__main__': main()
