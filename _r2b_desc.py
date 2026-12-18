# -*- coding: utf-8 -*-
import re,sys,json
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
names = ['暗器使','魔法職人','藥師','福音傳道者','人狩','魔弓術','魔法殺手','符咒術','紋章劍術','島田忍術','人偶使','肌肉支配者','馴獸師','業務員','你是那樣拉風的男人']
for n in names:
    t=Path(f'work/experiment/v6/reg/title_{n}.md').read_text(encoding='utf-8')
    m=re.search(r'(?ms)^## 2\..*?(?=^## |\Z)',t); s2=m.group(0)
    src={int(k):v for k,v in json.load(open(f'work/experiment/v6/_r2b_g6/{n}.json',encoding='utf-8'))['blocks'].items()}
    hdr=None
    for line in s2.splitlines():
        s=line.strip()
        if not s.startswith('|'): hdr=None; continue
        if re.match(r'^\|[\s\-:]+\|$',s): continue
        c=[x.strip() for x in s.strip('|').split('|')]
        if '等級' in c: hdr=c; continue
        if not hdr or len(c)!=len(hdr): continue
        lvl=c[0]; desc=c[-1]
        if '缺級' in lvl: continue
        if 'p' not in desc: continue
        ps=[int(x) for x in re.findall(r'p(\d+)',desc)]
        first=src.get(min(ps),'')
        # check 描述 label or expected
        if not (first.startswith('描述：') or first.startswith('描述 ：') or first.startswith('描述:')):
            print(n,lvl,'DESC CELL',desc,'-> p%d:'%min(ps),first[:70])
