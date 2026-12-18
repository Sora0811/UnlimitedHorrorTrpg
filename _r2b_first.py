# -*- coding: utf-8 -*-
import re,sys,json
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
names = ['暗器使','魔法職人','藥師','福音傳道者','人狩','魔弓術','魔法殺手','符咒術','紋章劍術','島田忍術','人偶使','肌肉支配者','馴獸師','業務員','你是那樣拉風的男人']
for n in names:
    t=Path(f'work/experiment/v6/reg/title_{n}.md').read_text(encoding='utf-8')
    m=re.search(r'(?ms)^## 5\..*?(?=^## |\Z)',t); s5=m.group(0)
    blocks=json.load(open(f'work/experiment/v6/_r2b_g6/{n}.json',encoding='utf-8'))['blocks']
    src={int(k):v for k,v in blocks.items()}
    hdr=None
    for line in s5.splitlines():
        s=line.strip()
        if not s.startswith('|'): hdr=None; continue
        if re.match(r'^\|[\s\-:|]+\|$',s): continue
        c=[x.strip() for x in s.strip('|').split('|')]
        if '名稱' in c and '段號' in c:
            hdr=c; ni=c.index('名稱'); si=c.index('段號'); continue
        if not hdr or len(c)!=len(hdr): continue
        name=c[ni]; ps=c[si]
        if name in ('名稱','—','無'): continue
        nums=[int(x) for x in re.findall(r'p(\d+)',ps)]
        if not nums: continue
        first=re.sub(r'\s+','',src.get(min(nums),''))
        nm=re.sub(r'\s+','',name)
        if not first.startswith(nm) and nm not in first and not first.startswith('原文無此欄'):
            print(n,'FIRST P NOT NAME:',name,ps,'->',src.get(min(nums),'')[:60].replace('\n',' '))
