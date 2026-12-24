#!/usr/bin/env python3
"""Generate exact-string source coverage and overlap reports from SQLite."""
import csv,itertools,sqlite3
from collections import Counter
from pathlib import Path
BASE=Path(__file__).resolve().parent
DB=BASE/'acl_roots.sqlite3'
MAIN=['JAMHARAT_AL_LUGHA','MAQAYIS_OPENITI','AL_SIHAH_OPENITI','LISAN_AL_ARAB']

def main():
 c=sqlite3.connect(DB)
 names=dict(c.execute('SELECT code,title FROM sources'))
 sets={code:{x[0] for x in c.execute('SELECT DISTINCT r.normalized FROM roots r JOIN root_sources rs ON rs.root_id=r.id JOIN sources s ON s.id=rs.source_id WHERE s.code=?',(code,))} for code in MAIN}
 ref_counts={code:c.execute('SELECT COUNT(*) FROM root_sources rs JOIN sources s ON s.id=rs.source_id WHERE s.code=?',(code,)).fetchone()[0] for code in MAIN}
 root_total=c.execute('SELECT COUNT(*) FROM roots').fetchone()[0]
 all_refs=c.execute('SELECT COUNT(*) FROM root_sources').fetchone()[0]
 verified=c.execute('SELECT COUNT(*) FROM root_sources WHERE verified=1').fetchone()[0]
 coverage=Counter(sum(root in sets[code] for code in MAIN) for (root,) in c.execute('SELECT normalized FROM roots'))
 rows=[]
 for code in MAIN: rows.append({'source_code':code,'source_title':names[code],'distinct_roots':len(sets[code]),'source_citations':ref_counts[code]})
 with (BASE/'source_coverage.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=['source_code','source_title','distinct_roots','source_citations']);w.writeheader();w.writerows(rows)
 overlaps=[]
 for a,b in itertools.combinations(MAIN,2): overlaps.append({'source_a':a,'source_b':b,'exact_normalized_overlap':len(sets[a]&sets[b])})
 with (BASE/'source_overlap.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=['source_a','source_b','exact_normalized_overlap']);w.writeheader();w.writerows(overlaps)
 lines=['# تقرير التغطية والمطابقة بين المصادر','',f'تاريخ التوليد: 2026-12-24','',f'- عدد السجلات في جدول الجذور: **{root_total:,}**.','- عدد إحالات المصادر في `root_sources`: **%s**.'%f'{all_refs:,}',f'- الإحالات الموسومة verified=1: **{verified}**؛ جميع الإحالات الحالية غير متحققة تحريرياً.','- المقارنة أدناه بين أربعة نصوص معجمية مفهرسة: الجمهرة، مقاييس اللغة، الصحاح، ولسان العرب.','- معيار المطابقة: تطابق قيمة `normalized` حرفياً فقط؛ لا يجري التقرير تسوية الهمزات أو الألفات أو الواو/الياء، ولا يقرر اتحاد الجذور أو اختلافها صرفياً.','', '## تغطية كل مصدر','', '| المصدر | صيغ الجذور الفريدة | إحالات المصدر |','|---|---:|---:|']
 for x in rows: lines.append(f"| {x['source_title']} (`{x['source_code']}`) | {x['distinct_roots']:,} | {x['source_citations']:,} |")
 lines += ['', '## التقاطعات الثنائية (تطابق حرفي)', '', '| المصدران | عدد الصيغ المتطابقة |','|---|---:|']
 for x in overlaps: lines.append(f"| `{x['source_a']}` × `{x['source_b']}` | {x['exact_normalized_overlap']:,} |")
 lines += ['', '## عدد المصادر الرئيسية لكل صيغة جذر', '', '| عدد المصادر من الأربعة | عدد الجذور |','|---:|---:|']
 for n in range(1,5): lines.append(f'| {n} | {coverage[n]:,} |')
 lines += ['', '## قراءة تحريرية', '',f"- **{coverage[4]:,}** صيغة تطابقت في المصادر الأربعة جميعاً.",f"- **{coverage[3]+coverage[4]:,}** صيغة لها إحالة في ثلاثة مصادر رئيسية على الأقل.",f"- **{coverage[1]:,}** صيغة لا تظهر إلا في مصدر واحد من الأربعة وفق المطابقة الحرفية.",'- هذه الأعداد تقيس التغطية النصية لا صحة الجذر أو أصالته. قد تكون بعض المواد ألفاظاً غير جذرية، أو جذوراً مقلوبة/معتلة/مهموزة، أو اختلافات ضبط ورسم؛ لا تُدمج الاختلافات آلياً.','- أضيفت إحالات المصدر إلى الجذور الموجودة مسبقاً في الدفعات السابقة، لا إلى الجذور الجديدة فقط؛ لذلك تعكس التقاطعات الآن التغطية الفعلية للعناوين المفهرسة.','- المصادر المسجلة التي لم تُفهرس نصوصها بعد لا تدخل في هذا التقرير.']
 (BASE/'CROSS_SOURCE_AUDIT.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
 print('Generated CROSS_SOURCE_AUDIT.md, source_coverage.csv, source_overlap.csv')
 print('root_total',root_total,'all_source_refs',all_refs,'verified_source_refs',verified,'coverage',dict(sorted(coverage.items())))
 for x in overlaps: print(x)
 c.close()
if __name__=='__main__':main()
