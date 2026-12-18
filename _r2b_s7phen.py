# -*- coding: utf-8 -*-
import re,sys,json
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
names = ['暗器使','魔法職人','藥師','福音傳道者','人狩','魔弓術','魔法殺手','符咒術','紋章劍術','島田忍術','人偶使','肌肉支配者','馴獸師','業務員','你是那樣拉風的男人']
for n in names:
    t=Path(f'work/experiment/v6/reg/title_{n}.md').read_text(encoding='utf-8')
    m=re.search(r'(?ms)^## 7\..*?(?=^## |\Z)',t); s=m.group(0)
    src={int(k):v for k,v in json.load(open(f'work/experiment/v6/_r2b_g6/{n}.json',encoding='utf-8'))['blocks'].items()}
    for line in s.splitlines():
        if not line.startswith('|'): continue
        c=[x.strip() for x in line.strip('|').split('|')]
        if len(c)<6 or not c[0].isdigit(): continue
        ps=c[2]; phen=c[3]
        quotes=re.findall(r'「([^」]+)」',phen)
        nums=[int(x) for x in re.findall(r'p(\d+)',ps)]
        for q in quotes:
            if len(q)<3: continue
            if not any(q in src.get(p,'').replace('\n','') for p in nums):
                print(n,'§7#'+c[0],'phen quote not in',ps,':',q)
