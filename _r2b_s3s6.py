# -*- coding: utf-8 -*-
import re,sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
names = ['暗器使','魔法職人','藥師','福音傳道者','人狩','魔弓術','魔法殺手','符咒術','紋章劍術','島田忍術','人偶使','肌肉支配者','馴獸師','業務員','你是那樣拉風的男人']
weights={'無':1,'雙特性':2,'三特性':3,'四特性':4,'八特性':8,'負特性':0,'雙負特性':0,'正負特性':1,'三正一負特性':3}
def sec(t,num):
    m=re.search(r'(?ms)^## '+str(num)+r'\..*?(?=^## |\Z)',t); return m.group(0) if m else ''
for n in names:
    t=Path(f'work/experiment/v6/reg/title_{n}.md').read_text(encoding='utf-8')
    s3=sec(t,3); s6=sec(t,6)
    rows=[]
    for line in s3.splitlines():
        if not line.startswith('|') or re.match(r'^\|[\s\-:|]+\|$',line): continue
        c=[x.strip() for x in line.strip('|').split('|')]
        if len(c)>=5 and c[0] not in ('級','') and c[1] not in ('—','無','特性名'):
            rows.append(c)
    counts={}
    for c in rows:
        lvl=c[0]; mark=c[2]; w=weights.get(mark)
        if w is None: print(n,'BAD MARK',c[0],c[1],mark)
        k=lvl; counts[k]=counts.get(k,[0,0])
        counts[k][0]+=1
        if mark in ('負特性','雙負特性'): counts[k][1]+=1
        elif w is None: pass
        else: counts[k][1]+=0; counts[k][2 if False else 0]=counts[k][0] # no
    # compute pos cells separately
    pos={}; neg={}
    for c in rows:
        lvl=c[0]; mark=c[2]; w=weights.get(mark,0)
        if mark in ('負特性','雙負特性'): neg[lvl]=neg.get(lvl,0)+ (2 if mark=='雙負特性' else 1); pos.setdefault(lvl,0)
        elif mark=='正負特性': pos[lvl]=pos.get(lvl,0)+1; neg[lvl]=neg.get(lvl,0)+1
        elif mark=='三正一負特性': pos[lvl]=pos.get(lvl,0)+3; neg[lvl]=neg.get(lvl,0)+1
        else: pos[lvl]=pos.get(lvl,0)+w
    # parse §6 原文格數 by level
    s6rows={}
    for line in s6.splitlines():
        if not line.startswith('|') or re.match(r'^\|[\s\-:|]+\|$',line): continue
        c=[x.strip() for x in line.strip('|').split('|')]
        if len(c)<8 or c[0] in ('級','') or c[0].startswith('合計'): continue
        lv=c[0]; key=None
        for k in ['D','C','B','A','AA','S']:
            if re.match(r'^'+k+r'(\b|（|\s|級|$)',lv) or lv==k: key=k
        if key and c[5].isdigit(): s6rows[key]=(int(c[4]) if c[4].isdigit() else None,int(c[5]))
    print('='*6,n,'§3 pos',pos,'neg',neg,'§6',s6rows)
    for k,(nn,og) in s6rows.items():
        if k in pos and (pos[k]!=og): print('  MISMATCH cells',k,pos[k],og)
        if k in counts and nn is not None and counts[k][0]!=nn: print('  MISMATCH names',k,counts[k][0],nn)
