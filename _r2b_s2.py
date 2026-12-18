# -*- coding: utf-8 -*-
import re,sys,json
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
names = ['暗器使','魔法職人','藥師','福音傳道者','人狩','魔弓術','魔法殺手','符咒術','紋章劍術','島田忍術','人偶使','肌肉支配者','馴獸師','業務員','你是那樣拉風的男人']
for n in names:
    t=Path(f'work/experiment/v6/reg/title_{n}.md').read_text(encoding='utf-8')
    m=re.search(r'(?ms)^## 2\..*?(?=^## |\Z)',t); s2=m.group(0)
    blocks=json.load(open(f'work/experiment/v6/_r2b_g6/{n}.json',encoding='utf-8'))['blocks']
    src={int(k):v for k,v in blocks.items()}
    print('='*8,n)
    for line in s2.splitlines():
        if not line.startswith('|') or re.match(r'^\|[\s\-:|]+\|$',line): continue
        c=[x.strip() for x in line.strip('|').split('|')]
        if len(c)>=7 and c[0] not in ('等級','') and c[0]!='缺級':
            print(' REG:',c[0],'| traits:',c[4][:100])
    for p,v in list(src.items())[:60]:
        if v.startswith('特性：'): print(' SRC p%d:'%p, v[:110])
