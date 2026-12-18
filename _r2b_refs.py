# -*- coding: utf-8 -*-
import re,sys,json
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
names = ['暗器使','魔法職人','藥師','福音傳道者','人狩','魔弓術','魔法殺手','符咒術','紋章劍術','島田忍術','人偶使','肌肉支配者','馴獸師','業務員','你是那樣拉風的男人']
pat=re.compile(r'p(\d+)(?:[–\-~～至]p?\d+)?(?:、p\d+)*[：:\s]*「([^」]{2,})」')
for n in names:
    t=Path(f'work/experiment/v6/reg/title_{n}.md').read_text(encoding='utf-8')
    src={int(k):v for k,v in json.load(open(f'work/experiment/v6/_r2b_g6/{n}.json',encoding='utf-8'))['blocks'].items()}
    for line in t.splitlines():
        for m in pat.finditer(line):
            p=int(m.group(1)); q=m.group(2)
            if p not in src: continue
            qq=q.replace('…','').strip()
            # take first 15 chars for quote check
            frag=qq[:15]
            if frag and frag not in src[p].replace('\n',''):
                # try without spaces
                if re.sub(r'\s+','',frag) not in re.sub(r'\s+','',src[p]):
                    print(n,f'p{p}:',repr(qq[:40]),'|| actual:',repr(src[p][:60]))
