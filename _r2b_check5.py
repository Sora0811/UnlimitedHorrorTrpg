# -*- coding: utf-8 -*-
import re, sys, json
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
names = ['暗器使','魔法職人','藥師','福音傳道者','人狩','魔弓術','魔法殺手','符咒術','紋章劍術','島田忍術','人偶使','肌肉支配者','馴獸師','業務員','你是那樣拉風的男人']
def sections(t):
    parts = re.split(r'(?m)^## ', t)
    out = {}
    for p in parts:
        m = re.match(r'(.*?)(?:\n|$)', p)
        key = m.group(1).strip() if m else ''
        out[key] = p
    return out
for n in names:
    t=Path(f'work/experiment/v6/reg/title_{n}.md').read_text(encoding='utf-8')
    dat=json.load(open(f'work/experiment/v6/_r2b_g6/{n}.json',encoding='utf-8'))
    src={int(k):v for k,v in dat['blocks'].items()}
    secs=sections(t)
    s5=[k for k in secs if k.startswith('5.')][0]
    print('='*10,n)
    hdr=None; ni=li=pi=psi=None
    for line in secs[s5].splitlines():
        s=line.strip()
        if not s.startswith('|'): hdr=None; continue
        if re.match(r'^\|[\s\-:|]+\|$', s): continue
        cells=[c.strip() for c in s.strip('|').split('|')]
        if '名稱' in cells and '段號' in cells:
            hdr=cells; ni=hdr.index('名稱'); li=hdr.index('級'); pi=hdr.index('價格'); psi=hdr.index('段號')
            continue
        if hdr is None: continue
        r=cells
        if len(r)!=len(hdr): print('  COLCOUNT MISMATCH',len(r),len(hdr), r[:3])
        if len(r)<=max(ni,li,pi,psi): continue
        name=r[ni]; lvl=r[li]; price=r[pi]; ps=r[psi]
        if name in ('無','—','名稱'): continue
        nums=[int(x) for x in re.findall(r'p(\d+)', ps)]
        if not nums: print('  no ps', name, ps); continue
        sub='\n'.join(src.get(p,'') for p in range(min(nums),max(nums)+1))
        nm=re.sub(r'\s+','',name); nm2=re.sub(r'[（）()「」『』]','',nm)
        subn=re.sub(r'\s+','',sub); subn2=re.sub(r'[（）()「」『』]','',subn)
        if nm not in subn and nm2 not in subn2:
            print('  NAME NOT IN RANGE', name, ps)
        p2=re.sub(r'\s+','',price).replace('點','')
        if p2 not in ('—','無','原文無此欄'):
            subp=re.sub(r'\s+','',sub).replace('點','')
            if p2 not in subp:
                print('  PRICE NOT IN RANGE', name, price, ps)
        if max(nums)>len(src): print('  p out of range', name, ps)
