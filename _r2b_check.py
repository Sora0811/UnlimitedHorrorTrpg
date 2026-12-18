# -*- coding: utf-8 -*-
import re, sys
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
def table_rows(sec):
    rows=[]
    for line in sec.splitlines():
        if line.strip().startswith('|') and not re.match(r'^\s*\|[\s\-:|]+\|\s*$', line):
            cells=[c.strip() for c in line.strip().strip('|').split('|')]
            rows.append(cells)
    return rows
for n in names:
    t=Path(f'work/experiment/v6/reg/title_{n}.md').read_text(encoding='utf-8')
    src={}
    for line in Path(f'work/experiment/v6/_r2b_g6/{n}.src.txt').read_text(encoding='utf-8').splitlines():
        m=re.match(r'\[p(\d+)\] (.*)', line)
        if m: src[int(m.group(1))]=m.group(2)
    secs=sections(t)
    print('='*20,n)
    # §7
    s7=[k for k in secs if k.startswith('7.')]
    if s7:
        rows=table_rows(secs[s7[0]])
        for r in rows[2:]:
            if len(r)>=6 and r[0].isdigit():
                idx,cat,phen,why,need=r[0],r[1],r[3],r[4],r[5]
                probs=[]
                if cat not in ('裁定','原文疑誤','變體待補','備註'): probs.append('badcat='+cat)
                if len(phen)>30: probs.append(f'phen={len(phen)}')
                if len(why)>40: probs.append(f'why={len(why)}')
                if len(need)>20: probs.append(f'need={len(need)}')
                if cat=='備註' and ('?' in need or '？' in need or '是否' in need): probs.append('need-question')
                if probs: print(' §7#'+idx, probs, phen, why, need)
    # §3
    s3=[k for k in secs if k.startswith('3.')][0]
    for r in table_rows(secs[s3])[2:]:
        if len(r)<5 or r[0] in ('級',): continue
        lvl,name,mark,ps,q = r[0],r[1],r[2],r[3],r[4]
        if name in ('—','無'): continue
        nums=[int(x) for x in re.findall(r'p(\d+)', ps)]
        if not nums: print(' §3 no ps', name, ps); continue
        ok=False
        for p in nums:
            if p in src and q and q in src[p]:
                ok=True
        if not ok:
            # check full range
            sub='\n'.join(src.get(p,'') for p in range(min(nums), max(nums)+1))
            ok = q in sub
            if ok: ok='range-only'
        if ok is not True: print(' §3 QUOTE NOT FOUND', name, ps, repr(q[:50]))
        if len(q)>40: print(' §3 QUOTE >40', name, len(q), q)
    # §5
    s5=[k for k in secs if k.startswith('5.')][0]
    rows=table_rows(secs[s5])
    if rows:
        hdr=rows[0]
        try:
            ni=hdr.index('名稱'); li=hdr.index('級'); pi=hdr.index('價格'); psi=hdr.index('段號')
        except ValueError as e:
            print(' §5 hdr missing', hdr); continue
        for r in rows[2:]:
            if len(r)<=max(ni,li,pi,psi): continue
            if r[ni] in ('無','—'): continue
            name=r[ni]; lvl=r[li]; price=r[pi]; ps=r[psi]
            nums=[int(x) for x in re.findall(r'p(\d+)', ps)]
            if not nums: print(' §5 no ps', name); continue
            sub='\n'.join(src.get(p,'') for p in range(min(nums),max(nums)+1))
            nm=re.sub(r'\s+','',name)
            nm2=re.sub(r'[（）()]','',nm)
            subn=re.sub(r'\s+','',sub)
            if nm not in subn and nm2 not in re.sub(r'[（）()]','',subn):
                print(' §5 NAME NOT IN RANGE', name, ps)
            # price check: first p or range
            p2=re.sub(r'\s+','',price).replace('點','')
            if p2 not in ('—','無'):
                subp=re.sub(r'\s+','',sub).replace('點','')
                if p2 not in subp:
                    print(' §5 PRICE NOT IN RANGE', name, price, ps)
            if max(nums)>len(src): print(' §5 p out of range', name, ps)
