import os
base='work/experiment/v6/reg'
names=['阿爾特水晶-ALTOCRYSTARIUM','死靈之書','奧術神座','抱朴子','槍火之章','恩至尊魔法師手札','第七之書','至衡之書','天之滅龍魔導書','劍魔魔導書']
add='§7 備註：\n- 與《魔導書總綱》的差異，處置一律「不補，僅記錄」。\n'
for nm in names:
    p=os.path.join(base,'grimoire_'+nm+'.md')
    s=open(p,encoding='utf-8').read()
    if '處置一律「不補，僅記錄」' in s:
        print('already',nm); continue
    if '§7 備註：' not in s:
        print('NO ANCHOR',nm); continue
    s=s.replace('§7 備註：\n',add,1)
    open(p,'w',encoding='utf-8').write(s)
    print('updated',nm)
