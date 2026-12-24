#!/usr/bin/env python3
"""Audit Jamharat section coverage without promoting ambiguous forms to roots."""
import re, json
from pathlib import Path
CORPUS=Path('/tmp/jamharat.txt')
OUT=Path(__file__).resolve().parent/'jamharat_structural_audit.json'
PAGE=re.compile(r'PageV(\d+)P(\d+)')
HEAD=re.compile(r'^# \[\s*([^]]*)\s*\]')

def classify(s):
    s=s.strip()
    if 'أبواب الرباعي الصحيح' in s: return 'quadriliteral_sound'
    if 'أبواب الرباعي المعتل' in s: return 'quadriliteral_weak'
    if 'أبواب الخماسي' in s: return 'quintiliteral'
    if 'أبواب اللفيف' in s: return 'lafif'
    if 'الثنائي الصحيح' in s: return 'biliteral_sound'
    if 'الثنائي في المعتل' in s: return 'biliteral_weak'
    if 'الثلاثي' in s: return 'triliteral'
    if 'المكرر' in s: return 'reduplicated'
    return None

def main():
    lines=CORPUS.read_text(encoding='utf-8').splitlines(); sections=[]; current=None; page=None
    for n,line in enumerate(lines,1):
        pm=PAGE.search(line)
        if pm: page=f'ج{pm.group(1)} ص{pm.group(2)}'
        if line.startswith('# |'):
            label=line.strip('# |()0123456789')
            kind=classify(label)
            if kind:
                if current: current['end_line']=n-1
                current={'kind':kind,'label':label.strip(),'start_line':n,'start_page':page,'end_line':None,'end_page':None,'bracketed_heads':0,'head_lengths':{}}
                sections.append(current)
        if current:
            m=HEAD.match(line)
            if m:
                token=m.group(1).strip()
                current['bracketed_heads']+=1
                k=str(len(token)); current['head_lengths'][k]=current['head_lengths'].get(k,0)+1
            if pm: current['end_page']=page
    if current: current['end_line']=len(lines)
    totals={}
    for s in sections:
        x=totals.setdefault(s['kind'],{'sections':0,'bracketed_heads':0,'head_lengths':{}})
        x['sections']+=1; x['bracketed_heads']+=s['bracketed_heads']
        for k,v in s['head_lengths'].items(): x['head_lengths'][k]=x['head_lengths'].get(k,0)+v
    data={'corpus':'جمهرة اللغة - النص الرقمي OpenITI','total_lines':len(lines),'sections':sections,'totals':totals,'policy':'لم تُحوّل مواد الثنائي أو الرباعي أو الخماسي آلياً إلى جذور؛ لأن العناوين الثنائية قد تمثل جذوراً ثلاثية مضعفة، وأبواب الرباعي/الخماسي تضم ألفاظاً ملحقة ومولدة وأعلاماً وألفاظاً معربة. يلزم تصنيف صرفي ومراجعة مادة مادة.'}
    OUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'total_lines':len(lines),'sections':len(sections),'totals':totals,'output':str(OUT)},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
