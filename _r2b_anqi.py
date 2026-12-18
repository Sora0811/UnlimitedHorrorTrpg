# -*- coding: utf-8 -*-
import re,sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
t=Path('work/experiment/v6/reg/title_暗器使.md').read_text(encoding='utf-8')
def sec(name):
    m=re.search(r'(?ms)^## '+re.escape(name)+r'.*?(?=^## |\Z)',t); return m.group(0)
s5=sec('5. 子資源（技能）')
cur=''
for line in s5.splitlines():
    if line.startswith('###'): cur=line.strip(); print(cur)
    if line.startswith('|') and not re.match(r'^\|[\s\-:|]+\|$',line):
        cells=[c.strip() for c in line.strip('|').split('|')]
        if cells and cells[0] not in ('名稱','無','—'):
            print('  ',cells[0],'|',cells[1] if len(cells)>2 else '', '|', cells[2] if len(cells)>3 else '')
