# -*- coding: utf-8 -*-
import re,sys,json
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
names = ['暗器使','魔法職人','藥師','福音傳道者','人狩','魔弓術','魔法殺手','符咒術','紋章劍術','島田忍術','人偶使','肌肉支配者','馴獸師','業務員','你是那樣拉風的男人']
for n in names:
    t=Path(f'work/experiment/v6/reg/title_{n}.md').read_text(encoding='utf-8')
    m=re.search(r'(?ms)^## 3\..*?(?=^## |\Z)',t); s3=m.group(0)
    blocks=json.load(open(f'work/experiment/v6/_r2b_g6/{n}.json',encoding='utf-8'))['blocks']
    src={int(k):v for k,v in blocks.items()}
    for line in s3.splitlines():
        if not line.startswith('|') or re.match(r'^\|[\s\-:|]+\|$',line): continue
        c=[x.strip() for x in line.strip('|').split('|')]
        if len(c)<5 or c[1] in ('—','無','特性名'): continue
        name=c[1]; ps=c[3]; q=c[4]
        nums=[int(x) for x in re.findall(r'p(\d+)',ps)]
        sub='\n'.join(src.get(p,'') for p in range(min(nums),max(nums)+1)) if nums else ''
        if q not in sub:
            print(n,'QUOTE NOT IN RANGE',name,ps,repr(q))
        if len(q)>40: print(n,'QUOTE>40',name,len(q))
        if name.replace(' ','') not in re.sub(r'\s+','',sub):
            print(n,'NAME NOT IN RANGE',name,ps)
