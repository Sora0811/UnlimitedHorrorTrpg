# -*- coding: utf-8 -*-
import re,sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
names = ['暗器使','魔法職人','藥師','福音傳道者','人狩','魔弓術','魔法殺手','符咒術','紋章劍術','島田忍術','人偶使','肌肉支配者','馴獸師','業務員','你是那樣拉風的男人']
for n in names:
    t=Path(f'work/experiment/v6/reg/title_{n}.md').read_text(encoding='utf-8')
    m=re.search(r'(?ms)^## 5\..*?(?=^## |\Z)',t); s5=m.group(0)
    hdr=None
    for line in s5.splitlines():
        s=line.strip()
        if not s.startswith('|'): hdr=None; continue
        if re.match(r'^\|[\s\-:|]+\|$',s): continue
        c=[x.strip() for x in s.strip('|').split('|')]
        if '名稱' in c and '段號' in c:
            hdr=c; ni=c.index('名稱'); li=c.index('級'); pi=c.index('價格'); si=c.index('段號'); continue
        if not hdr or len(c)!=len(hdr): continue
        name=c[ni]; lvl=c[li]; price=c[pi]; ps=c[si]
        if name in ('名稱','—','無'): continue
        mm=re.match(r'^(D|C|B|A|AA|S)(?:\+|\b)',price)
        if mm and lvl!=mm.group(1) and lvl not in ('原文無此欄',):
            print(n,'LEVEL/PRICE mismatch:',name,'lvl',lvl,'price',price,ps)
