# -*- coding: utf-8 -*-
import re,sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
names = ['暗器使','魔法職人','藥師','福音傳道者','人狩','魔弓術','魔法殺手','符咒術','紋章劍術','島田忍術','人偶使','肌肉支配者','馴獸師','業務員','你是那樣拉風的男人']
for n in names:
    t=Path(f'work/experiment/v6/reg/title_{n}.md').read_text(encoding='utf-8')
    m=re.search(r'(?ms)^## 6\..*?(?=^## |\Z)',t)
    if not m: continue
    s6=m.group(0)
    print('='*8,n)
    for line in s6.splitlines():
        if not line.startswith('|') or re.match(r'^\|[\s\-:|]+\|$',line): continue
        c=[x.strip() for x in line.strip('|').split('|')]
        if len(c)<8 or c[0] in ('級','') or c[0].startswith('合計'): continue
        lvl=c[0]
        base=c[1]; spec=c[2]; total=c[3]; nnames=c[4]; orig=c[5]; diff=c[6]
        def num(x):
            x=x.replace('−','-').replace('—','-')
            mm=re.match(r'^([+-]?\d+)',x)
            return int(mm.group(1)) if mm else None
        b=num(base); sp=num(spec); to=num(total); o=num(orig); d=num(diff)
        probs=[]
        if b is not None and sp is not None and to is not None and b+sp!=to: probs.append(f'total {b}+{sp}!={to}')
        if to is not None and o is not None and d is not None and o-to!=d: probs.append(f'diff orig{ o }-total{ to }={o-to}!=listed {d}')
        if probs: print(' ',lvl,probs,'|',c[1:8])
