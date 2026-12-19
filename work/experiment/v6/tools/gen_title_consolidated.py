# -*- coding: utf-8 -*-
"""產出稱號全量彙整檔：work/experiment/v6/TITLE-CONSOLIDATED-2026-12-18.md"""
import glob
import io
import os
import re
from collections import Counter

ROOT = r'D:\Codex\UHTRPG rulebook'
REG = ROOT + r'\work\experiment\v6\reg'

r2_names = set(re.findall(r'^- (.+?)｜', io.open(ROOT + r'\work\experiment\v6\BATCH-TITLE-40-ROUND2.md', encoding='utf-8').read(), re.M))
r3_names = set(re.findall(r'^- (.+?)｜', io.open(ROOT + r'\work\experiment\v6\BATCH-TITLE-80.md', encoding='utf-8').read(), re.M))

REC = []
for p in sorted(glob.glob(REG + r'\title_*.md')):
    s = io.open(p, encoding='utf-8').read()
    n = os.path.basename(p)[len('title_'):-3]
    t = re.search(r'- type: (.+)', s).group(1).strip()
    d = re.search(r'date: (\S+)', s)
    d = d.group(1) if d else '?'
    sec = s[s.find('## 7.'):s.find('## 8.')]
    c = Counter()
    for l in sec.split('\n'):
        if l.startswith('|') and not set(l) <= set('|- '):
            cc = [x.strip() for x in l.strip('|').split('|')]
            if len(cc) >= 6 and cc[0].isdigit():
                c[cc[1]] += 1
    if d == '2026-12-18':
        batch = '第三輪' if n in r3_names else '第二輪'
    else:
        batch = '回溯批'
    REC.append(dict(n=n, t=t, d=d, batch=batch, c=c, tot=sum(c.values()),
                    s0='§0' in s or '## 0.' in s, sem='語意登錄' in s))

ty = Counter(r['t'] for r in REC)
bt = Counter(r['batch'] for r in REC)
rows = sum(r['tot'] for r in REC)
tot = Counter()
for r in REC:
    tot.update(r['c'])
s0 = sum(1 for r in REC if r['s0'])
sem = sum(1 for r in REC if r['sem'])
flow = [r['n'] for r in REC if r['t'] == '流派']
zero = [r['n'] for r in REC if r['s0']]

L = []
A = L.append
A('# 稱號 全量彙整（2026-12-18）')
A('')
A('範圍：`Resource/資源/稱號` 全部 **172 頁**，扣 4 個總綱頁（總綱、劍士總綱、法師總綱、盜賊總綱）→ **168 頁**。')
A('全部 168 頁已有 `work/experiment/v6/reg/title_<名稱>.md`（v7 八節、§7 六欄、type/date/source 齊）。')
A('')
A('## 一、總覽')
A('')
A('| 項目 | 數字 |')
A('|---|---:|')
A('| 稱號頁（有效） | 168 |')
A('| 有 REG 檔 | 168（100%） |')
A('| 走完四步（R1→R2→R2f→R3） | **120**（第二輪 40＋第三輪 80） |')
A('| 只走體例回溯（六欄） | 48（第一輪 40＋早期 8） |')
A('| type 稱號／流派 | %d／%d |' % (ty.get('稱號', 0), ty.get('流派', 0)))
A('| 有 §0 區段表 | %d 檔 |' % s0)
A('| 有「語意登錄」標記 | %d 檔 |' % sem)
A('| §7 總列數 | **%d** |' % rows)
A('| §7 類別 | 裁定 %d／原文疑誤 %d／變體待補 %d／備註 %d |' % (tot['裁定'], tot['原文疑誤'], tot['變體待補'], tot['備註']))
A('| 舊 K 格式待重做 | 2（死神稱號、預言之子：§2 舊九欄、source 指 txt） |')
A('')
A('## 二、批次與流程結果')
A('')
A('| 批次 | 份數 | date | 走了什麼 | 結果 |')
A('|---|---:|---|---|---|')
A('| 早期 8 | 8 | 12-14／12-15 | R1 → 回溯（六欄） | 無 R2B 複核 |')
A('| 第一輪 | 40 | 2026-12-16 | R1 → 回溯（六欄；A/B 兩組） | 回溯 A 修 §6 2 檔 5 列（一拳超人 4 列、奇蹟劍士 1 列，AB1）；回溯 B 修 §6 1 檔（華山劍派 C 特性 3→4） |')
A('| 第二輪 | 40 | 2026-12-18 | R1 → R2 → R2f → R3 | 實錯 17／疑點 27 → 全修；§6 未動 |')
A('| 第三輪 | 80 | 2026-12-18 | R1 → R2 → R2f → R3 | 實錯 63／疑點 55 → 全修；§6 動 5 檔 |')
A('')
A('### 附註：回溯批（48＝早期 8＋第一輪 40）')
A('- 回溯 A 24 檔：§7 267 列（115／46／46／60）；§6 修正 2 檔 5 列（一拳超人 C/B/A/S 4 列、奇蹟劍士 B 1 列；依 AB1 無標記提升-X 計 1 格）')
A('- 回溯 B 24 檔：§7 241 列（94／41／30／76）；§6 修正 1 檔（華山劍派 C 步隨身動雙特性 3→4、差異 −1→0）')
A('- 回溯只做：§7 五欄→六欄＋分類、清備註問句、補語意登錄標記、輕度回核；**未做 R2B 全量回原文複核**')
A('')
A('### 附註：第二輪（40）')
A('- R2 四組：實錯 17 組（B 級，全在註記段號／交叉引用）、疑點 27、通過 27/40')
A('- R2f：改 29／40 檔；實錯 17/17、疑點 27/27；§6 全未動')
A('- §7 336 列（裁定 128／原文疑誤 76／變體待補 25／備註 107）')
A('')
A('### 附註：第三輪（80）')
A('- R2 六組：實錯 **63**（4/6/12/16/8/17）、疑點 **55**（17/3/5/11/10/9）、通過 35/80')
A('- R2f 三代理（A 組1+2、B 組3+4、C 組5+6）：改 62／80 檔；實錯 63/63、疑點 55/55')
A('- §6 動數字的 5 檔：狙擊手（C/B 無池 +1）、聖鬥士（合計 27→20）、魔法工程師（type→流派、§6 單列）、槍械師（補合計列）、皇家護衛（差異符號修正）')
A('- 其它重大修：人偶使段號整組錯位＋§5 假第 13 列併回；未來人漏 B 技能「思維網-轉移」補；獵人稱號百式觀音「產生實體」補；魔法職人 A 起始 p33；華山氣宗 type 保留稱號、§7 #1 待裁')
A('- §7 本輪 704 列（R1 679 → R2f 704）')
A('')
A('## 三、type 分布')
A('')
A('- **稱號 138**；**流派 30**（一次性無等級／流派歸屬；依 p134 一次性稱號歸流派）')
A('- 流派 30 檔：' + '、'.join(sorted(flow)))
A('')
A('## 四、§0 區段表的 19 檔')
A('')
A('、'.join(sorted(zero)))
A('')
A('## 五、§7 未解統計（全 title 168 檔，1,548 列）')
A('')
A('| 類別 | 列數 |')
A('|---|---:|')
A('| 裁定（待維護者決定） | %d |' % tot['裁定'])
A('| 原文疑誤（錯字／矛盾／異字，不改原文） | %d |' % tot['原文疑誤'])
A('| 變體待補（規範未寫的變體） | %d |' % tot['變體待補'])
A('| 備註（已知） | %d |' % tot['備註'])
A('| **合計** | **%d** |' % rows)
A('')
A('- 逐列完整清單：`PENDING-RULINGS-2026-12-18.md`（全六欄 REG 重生成，含第三輪 80 份）')
A('- 每檔 §7 都在其 REG 內；本檔附錄有逐檔列數。')
A('')
A('## 六、EC 例外類別（合併 v2）')
A('')
A('- 既有 EC1–EC20（`)` 見 `EC-CONSOLIDATED-v2.md`；源：修真／瞳術／魔導書 64 份）')
A('- 第二輪新增 EC21–EC31（雙軌計價、跨級預購補差價、贈送子資源無獨立價、技能樹下消耗品＋學習費、等級只給數值容量、特性格超模板、卡片型技能樹、技能單段內嵌／<br> 多欄、技能正負向雙模式、獨立「稱號能力」子資源、顏色系統二選一共用軸）')
A('- **第三輪新候選（未合併，待覆核）**：')
A('  - 組4：① ST 裁量式特性可取消補償（七曜）② 身份切換式雙名稱雙效果技能（靈魂同行者）③ 原典／出處 metadata 欄（華山氣宗）④ 自訂屬性「共鳴」（超鏈者）⑤ 背景贈予無價起始物資包（未來人）⑥ 跨頁分支改寫母資源既有特性（西鬥月拳）')
A('  - 組5：⑦ 技能樹物品條目無技能本體（遊戲主播、夢境殺手）⑧ 技能內子鏈無獨立價（獵人 鎖鏈手四鏈）⑨ 技能群組合購價（獵人 猜猜拳三位一體）⑩ 稱號頁後道具／藥劑區非技能樹非特性（嗑藥士兵）')
A('  - 組 1、2、3 自報 0；組 6 原代理中斷無自報（待補）')
A('')
A('## 七、仍待維護者／待處理')
A('')
A('1. **2 個舊 K 格式檔**：`title_死神稱號`、`title_預言之子`（§2 舊九欄、source 指 `work/experiment/v6/in/*.txt`）→ 未回溯成功，需重做或手改')
A('2. **第三輪 EC 候選 10 項**（見上）未合併進 `EC-CONSOLIDATED-v2.md`')
A('3. **華山氣宗 type**：保留稱號，§7 #1 待裁（自稱「流派」vs D 級兌換）')
A('4. **48 檔回溯批**只做了體例回溯（六欄＋語意登錄＋輕度回核），未做 R2B 回原文複核；要不要補做一輪')
A('5. **622 條裁定**（全 title）待你裁定；原文疑誤 288 條為 errata 候選')
A('6. 4 個總綱頁（總綱、劍士總綱、法師總綱、盜賊總綱）未登錄（規則頁）')
A('')
A('## 八、逐檔索引（168 檔）')
A('')
A('| 批次 | 檔名 | type | date | §7 列 | 裁／誤／補／註 | §0 |')
A('|---|---|---|---|---:|---|---|')
order = {'回溯批': 0, '第二輪': 1, '第三輪': 2}
for r in sorted(REC, key=lambda x: (order[x['batch']], x['n'])):
    c = r['c']
    A('| %s | %s | %s | %s | %d | %d／%d／%d／%d | %s |' % (
        r['batch'], r['n'], r['t'], r['d'], r['tot'],
        c.get('裁定', 0), c.get('原文疑誤', 0), c.get('變體待補', 0), c.get('備註', 0),
        '✔' if r['s0'] else '—'))
A('')
A('## 九、工具與檢查')
A('')
A('- `build/reg_qa.py`（type-aware 欄位表）：全 title 168 檔 → 166 PASS、2 WARN（死神稱號、預言之子舊 K）；本輪 80 檔全 PASS')
A('- `build/rule_digest.py`：`parse_strays` 已修（同錨段多段游離 pN+1、pN+2…，跨 gap 累加）')
A('- 本檔由 `build/_tmp_title_consolidated.py` 對 168 檔掃描生成；數字以 REG 檔為準')
A('')

out = ROOT + r'\work\experiment\v6\TITLE-CONSOLIDATED-2026-12-18.md'
io.open(out, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('written', out, 'lines', len(L), '| files', len(REC), '| §7', rows, dict(tot), '| type', dict(ty), '| batch', dict(bt), '| s0', s0, '| sem', sem)
