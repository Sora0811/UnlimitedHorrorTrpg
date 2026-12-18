# -*- coding: utf-8 -*-
import re,sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
names = ['暗器使','魔法職人','藥師','福音傳道者','人狩','魔弓術','魔法殺手','符咒術','紋章劍術','島田忍術','人偶使','肌肉支配者','馴獸師','業務員','你是那樣拉風的男人']
for n in names:
    t=Path(f'work/experiment/v6/reg/title_{n}.md').read_text(encoding='utf-8')
    m=re.search(r'(?ms)^## 7\..*?(?=^## |\Z)',t); s=m.group(0)
    rows=[]
    for line in s.splitlines():
        if line.startswith('|') and not re.match(r'^\|[\s\-:|]+\|$',line):
            c=[x.strip() for x in line.strip('|').split('|')]
            rows.append(c)
    if rows and '類別' not in rows[0]:
        print(n,'§7 NO 類別 HEADER',rows[0])
    nums=[int(c[0]) for c in rows[1:] if len(c)>=6 and c[0].isdigit()]
    if nums!=list(range(1,len(nums)+1)): print(n,'§7 numbering',nums)
    print(n,'§7 rows',len(nums))
