# -*- coding: utf-8 -*-
import subprocess, re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
names = ['太極銃法','奇蹟劍士','孤命篆刻者','小刀使','島田忍術','巫女_神祝','巫師路線','幻獸騎士','幻術師','弓箭手路線','心靈塑師','忍者','怪物獵人','情報員','懶人生存手冊','戰場廚師','戰士','打狗棒法','拔刀師','摔跤冠軍','新格拳_颶風拳斗士']
def rows(t):
    sec7 = t[t.index('## 7.'):t.index('## 8.')]
    out={}
    for line in sec7.split('\n'):
        if re.match(r'^\| \d+ \|', line):
            c=[x.strip() for x in line.strip().strip('|').split('|')]
            out[int(c[0])]=c
    return out
tot_old=0; tot_new=0; tot_closed=0
for n in names:
    old = subprocess.check_output(['git','show',f'HEAD:work/experiment/v6/reg/title_{n}.md']).decode('utf-8')
    new = open(f'work/experiment/v6/reg/title_{n}.md',encoding='utf-8').read()
    ro, rn = rows(old), rows(new)
    old_ruling=[k for k,v in ro.items() if v[1]=='裁定']
    new_ruling=[k for k,v in rn.items() if v[1]=='裁定']
    closed=[k for k in old_ruling if k not in new_ruling]
    codes={}
    for k in closed:
        code=rn[k][5]
        codes[code]=codes.get(code,0)+1
    tot_old+=len(old_ruling); tot_new+=len(new_ruling); tot_closed+=len(closed)
    print(f'{n}\told裁定={len(old_ruling)}\tclosed={len(closed)}\tremain={len(new_ruling)}{new_ruling if new_ruling else ""}\tcodes={codes}')
print('TOTAL old',tot_old,'closed',tot_closed,'remain',tot_new)
