# -*- coding: utf-8 -*-
import re,sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
names = ['暗器使','魔法職人','藥師','福音傳道者','人狩','魔弓術','魔法殺手','符咒術','紋章劍術','島田忍術','人偶使','肌肉支配者','馴獸師','業務員','你是那樣拉風的男人']
for n in names:
    t=Path(f'work/experiment/v6/reg/title_{n}.md').read_text(encoding='utf-8')
    m=re.search(r'(?ms)^## 8\..*?(?=\Z)',t); s=m.group(0)
    print('='*8,n)
    for line in s.splitlines():
        if line.startswith('|') and not re.match(r'^\|[\s\-:|]+\|$',line): print(' ',line)
