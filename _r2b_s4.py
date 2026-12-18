# -*- coding: utf-8 -*-
import re,sys,json
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
names = ['暗器使','魔法職人','藥師','福音傳道者','人狩','魔弓術','魔法殺手','符咒術','紋章劍術','島田忍術','人偶使','肌肉支配者','馴獸師','業務員','你是那樣拉風的男人']
for n in names:
    t=Path(f'work/experiment/v6/reg/title_{n}.md').read_text(encoding='utf-8')
    m=re.search(r'(?ms)^## 4\..*?(?=^## |\Z)',t); s4=m.group(0)
    blocks=json.load(open(f'work/experiment/v6/_r2b_g6/{n}.json',encoding='utf-8'))['blocks']
    src={int(k):v for k,v in blocks.items()}
    hdr=None; cnt=0
    for line in s4.splitlines():
        s=line.strip()
        if not s.startswith('|'): hdr=None; continue
        if re.match(r'^\|[\s\-:|]+\|$',s): continue
        c=[x.strip() for x in s.strip('|').split('|')]
        if '名稱' in c and '關係' in c: hdr=c; continue
        if not hdr or len(c)!=len(hdr): continue
        if c[0] in ('名稱','無','—'): continue
        cnt+=1
        name=c[0]; rel=c[1]; rng=c[3]
        if rel not in ('構成','生成','裝備'): print(n,'BAD REL',name,rel)
        nums=[int(x) for x in re.findall(r'p(\d+)',rng)]
        if nums:
            sub=re.sub(r'\s+','','\n'.join(src.get(p,'') for p in range(min(nums),max(nums)+1)))
            nm=re.sub(r'\s+','',name)
            # strip suffix parenthetical
            base=re.sub(r'[（(].*?[)）]','',nm)
            if nm not in sub and (not base or base not in sub):
                print(n,'§4 NAME NOT IN RANGE',name,rng)
    print(n,'§4 rows',cnt)
