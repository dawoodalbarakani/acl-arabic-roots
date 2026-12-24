#!/usr/bin/env python3
"""Build a review-only index of four/five-letter dictionary headings.

This does not insert anything into roots: character count is not a
morphological analysis. Every row retains source, line and available page.
"""
import csv,re
from collections import defaultdict,Counter
from pathlib import Path
BASE=Path(__file__).resolve().parent
MARKS=re.compile(r'[\sـًٌٍَُِّْٰٕٖٜٟٓٔٗ٘ٙٚٛٝٞۖ-ۭ]')
PAGE=re.compile(r'PageV(\d+)P(\d+)')
SOURCES={
 'JAMHARAT_AL_LUGHA':('/tmp/jamharat.txt',re.compile(r'^# \[\s*([^\]]*?)\s*\]'), 'jamharat'),
 'MAQAYIS_OPENITI':('/tmp/0395IbnFarisQazwini.MucjamMaqayis.Shamela0021710-ara1',re.compile(r'^### \|\s*\(([^)]+)\)\s*$'),'openiti'),
 'AL_SIHAH_OPENITI':('/tmp/0393IbnHammadJawhari.SihahTajLugha.Shamela0023235-ara1',re.compile(r'^### \|\s*\[([^]]+)\]'),'openiti'),
 'LISAN_AL_ARAB':('/tmp/lisan_al_arab.mARkdown',re.compile(r'^### \$\s*([^:：]+?)\s*[:：]'),'lisan'),
}
entries=[]; totals=Counter(); byroot=defaultdict(set)
for code,(path,head,kind) in SOURCES.items():
 p=Path(path)
 if not p.exists(): raise SystemExit(f'Missing source text: {p}')
 page=''; section=''
 for n,line in enumerate(p.open(encoding='utf-8'),1):
  pm=PAGE.search(line)
  if pm: page=f'ج{int(pm.group(1)):02d} ص{int(pm.group(2)):03d}'
  if kind=='jamharat' and line.startswith('# | ( باب '): section=line.strip('# |() ')
  elif kind=='openiti' and (line.startswith('### | باب') or line.startswith('### | فصل') or line.startswith('### | كتاب')): section=line[7:].strip()
  elif kind=='lisan' and (line.startswith('### || باب') or line.startswith('### || فصل') or line.startswith('### || كتاب')): section=line[7:].strip()
  m=head.match(line.rstrip('\n'))
  if not m: continue
  raw=m.group(1).strip(); key=MARKS.sub('',raw)
  if not key or not all('\u0621' <= ch <= '\u064a' for ch in key): continue
  if len(key) not in (4,5): continue
  totals[(code,len(key))]+=1; byroot[(key,len(key))].add(code)
  entries.append({'heading':key,'letter_count':len(key),'source_code':code,'page_ref':page,'line_number':n,'section':section,'raw_heading':raw,'review_status':'candidate_unreviewed','note':'عنوان معجمي بطول حرفي؛ لا يثبت كونه جذراً صرفياً رباعياً/خماسياً.'})
# occurrence ledger
with (BASE/'nontriliteral_heading_occurrences.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(entries[0]) if entries else ['heading']);w.writeheader();w.writerows(entries)
# aggregate exact-string candidates
agg=[]
for (root,k),sources in sorted(byroot.items()): agg.append({'heading':root,'letter_count':k,'source_count':len(sources),'source_codes':';'.join(sorted(sources)),'review_status':'candidate_unreviewed','editorial_note':'تطابق حرفي في رؤوس المواد؛ لا يعني اتفاقاً صرفياً أو أصالة الجذر.'})
with (BASE/'nontriliteral_heading_candidates.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(agg[0]) if agg else ['heading']);w.writeheader();w.writerows(agg)
# cross-source exact overlap by length
codes=list(SOURCES)
lines=['# فهرس عناوين المواد رباعية وخماسية الحروف — للمراجعة فقط','',f'- عدد مواضع العناوين المسجلة: **{len(entries):,}**.',f'- عدد الصيغ الفريدة بالتطابق الحرفي: **{len(agg):,}**.', '- لا تدخل هذه النتائج جدول `roots`؛ فعدد الحروف ليس تحليلاً صرفياً، وقد يكون العنوان اسماً أو لفظاً مشتقاً أو صيغة مضعفة أو تصحيفاً.', '- احتُفظ بكل موضع مصدر/سطر/صفحة في ملف occurrences، مع ملف تجميعي للصيغ الفريدة والمصادر المتفقة حرفياً.','', '## عدد مواضع العناوين حسب المصدر والطول','', '| المصدر | أربعة أحرف | خمسة أحرف |','|---|---:|---:|']
for c in codes: lines.append(f"| {c} | {totals[(c,4)]:,} | {totals[(c,5)]:,} |")
lines += ['', '## الصيغ المتطابقة حرفياً بين أكثر من مصدر','', '| الطول | مصدران فأكثر | مصدر واحد |','|---:|---:|---:|']
for k in (4,5):
 vals=[x for x in agg if x['letter_count']==k]
 lines.append(f"| {k} | {sum(x['source_count']>1 for x in vals):,} | {sum(x['source_count']==1 for x in vals):,} |")
lines += ['', '## حدود الفهرسة','', '- جمهرة اللغة: نمط العنوان يلتقط أيضاً مواد المعكوسات؛ ينبغي تصنيف هذه المجموعة قبل عدّها جذوراً رباعية.', '- مقاييس اللغة والصحاح ولسان العرب: العناوين مأخوذة من بنية النص الرقمي؛ قد تتضمن ألفاظاً أو أسماء لا جذوراً مجردة.', '- المطابقة بين المصادر حرفية فقط، ولا توحّد الهمزات أو الألفات أو الواو والياء.', '- الصفحات هي علامات النص الرقمي عند توفرها، وأرقام الأسطر تشير إلى الملف المصدر؛ لا تستبدل مقابلة الطبعة المطبوعة.', '- الخطوة التحريرية التالية: استبعاد أسماء الأعيان والمواضع والصيغ المشتقة، ثم اختبار الأصول الرباعية المعروفة ومقابلة شواهد كل مادة قبل أي إدخال إلى قاعدة الجذور.']
(BASE/'NONTRILITERAL_CANDIDATE_INDEX.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print('occurrences',len(entries),'unique',len(agg))
for c in codes: print(c,'4=',totals[(c,4)],'5=',totals[(c,5)])
for k in (4,5):
 vals=[x for x in agg if x['letter_count']==k]
 print('length',k,'unique',len(vals),'multi_source',sum(x['source_count']>1 for x in vals))
