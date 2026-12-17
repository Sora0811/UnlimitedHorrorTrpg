import os, re
base='work/experiment/v6/reg'
names=['阿爾特水晶-ALTOCRYSTARIUM','死靈之書','奧術神座','抱朴子','槍火之章','恩至尊魔法師手札','第七之書','至衡之書','天之滅龍魔導書','劍魔魔導書']
cats={'裁定','原文疑誤','變體待補','備註'}
for nm in names:
    p=os.path.join(base,'grimoire_'+nm+'.md')
    s=open(p,encoding='utf-8').read()
    print('='*20, nm)
    for sec in ['## 0.','## 1.','## 2.','## 3.','## 4.','## 5.','## 6.','## 7.','## 8.']:
        if sec=='## 0.' and sec not in s: continue
        if sec not in s: print('MISSING',sec)
    # §7
    i=s.find('## 7.'); j=s.find('## 8.')
    sec7=s[i:j]
    lines=[l for l in sec7.splitlines() if l.strip().startswith('|')]
    if not lines: print('no table'); continue
    hdr=lines[0]
    print('HDR:',hdr)
    # table rows before 備註
    rows=[]
    for l in lines[2:]:
        if not l.strip().startswith('|'): continue
        cells=[c.strip() for c in l.strip().strip('|').split('|')]
        if len(cells)==6 and cells[0].isdigit():
            rows.append(cells)
    print('rows',len(rows))
    for c in rows:
        n,cat,pn,x,y,z=c
        if cat not in cats: print(' BAD CAT',c)
        for label,txt,lim in [('現象',x,30),('為何',y,40),('裁定',z,20)]:
            if len(txt)>lim: print(f' OVER {label} {len(txt)}: {txt}')
        if cat=='備註' and ('？' in z or '?' in z or '是否' in z): print(' NOTE Q:',z)
    # table pipe counts all tables
    for k,l in enumerate(s.splitlines(),1):
        if l.strip().startswith('|') and l.count('|')<2: pass
    # count column consistency
    tbl=[]; start=0
    for idx,l in enumerate(s.splitlines(),1):
        if l.strip().startswith('|'):
            if not tbl: start=idx
            tbl.append((idx,l))
        else:
            if tbl:
                cnts={}
                for li,ll in tbl:
                    cnts.setdefault(ll.count('|'),[]).append(li)
                if len(cnts)>1:
                    print('TABLE PIPE MISMATCH starting line',start, {k:(v[0],len(v)) for k,v in cnts.items()})
                tbl=[]
