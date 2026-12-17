import os
base='work/experiment/v6/reg'
names=['阿爾特水晶-ALTOCRYSTARIUM','死靈之書','奧術神座','抱朴子','槍火之章','恩至尊魔法師手札','第七之書','至衡之書','天之滅龍魔導書','劍魔魔導書']
for nm in names:
    p=os.path.join(base,'grimoire_'+nm+'.md')
    s=open(p,encoding='utf-8').read()
    print('---',nm, os.path.getsize(p))
    for req in ['- type: 魔導書','- sections:','- source: 資源/魔導書/'+nm,'- date: 2026-12-17','| 等級 | 價格 | 能量池 | 技能樹 | 特性（含標記） | 特殊 | 描述段號 | 基本加成 |','| 級 | 特性名 | 標記 | 段號 | 原文節錄（≤40 字） |','## 5.','## 6.','## 8.','固定內容型（魔導書）：**不核算特性格數**','游離文字：0 段']:
        if req not in s: print('  MISSING:',req)
    i=s.find('## 2.'); j=s.find('## 3.')
    if '| 屬性 |' in s[i:j]: print('  §2 HAS 屬性 COLUMN')
    i=s.find('## 7.')
    # coverage lines
    for l in s.splitlines():
        if l.startswith('- 覆蓋太古'): print(l)
    # count §7 rows
    i=s.find('## 7.'); j=s.find('## 8.')
    rows=[l for l in s[i:j].splitlines() if l.strip().startswith('|') and l.strip().strip('|').split('|')[0].strip().isdigit()]
    print('  §7 rows',len(rows))
