# -*- coding: utf-8 -*-
import json, io, glob, os

fall = {}; unmatched = {}; nosum = []; srcnot = []; allfeat = 0
for p in sorted(glob.glob('data/title/title_*.json')):
    d = json.load(io.open(p, encoding='utf-8')); nm = d['name']
    if d.get('type') != '稱號':
        continue
    if not d.get('summary'):
        nosum.append(nm)
    if not str(d.get('source', '')).startswith('資源/'):
        srcnot.append((nm, d.get('source')))
    feats = [i for s in d.get('sections', []) if s['kind'] == 'features' for i in s['items']]
    allfeat += len(feats)
    rp = f'work/experiment/v6/reg/title_{nm}.md'
    s = io.open(rp, encoding='utf-8').read() if os.path.exists(rp) else ''
    ex = {}
    if s:
        i3 = s.find('## 3.'); i4 = s.find('## 4.')
        for l in s[i3:i4].split('\n'):
            if l.startswith('|'):
                c = [x.strip() for x in l.strip('|').split('|')]
                if len(c) >= 5 and c[0] not in ('級', '') and c[1] not in ('無', '—'):
                    ex[(c[0], c[1])] = c[4]
    fb = []
    for it in feats:
        e = ex.get((it.get('level') or '', it['name']))
        if e is None:
            e = next((v for (k, n2), v in ex.items() if n2 == it['name']), None)
        if e is not None and it.get('text', '').strip() == e.strip():
            fb.append(it['name'])
    if fb:
        fall[nm] = fb
    lv = set()
    for s2 in d.get('sections', []):
        if s2['kind'] == 'levels':
            for r in s2['rows']:
                for t in r.get('traits', []):
                    lv.add((r['level'], t['name']))
    fk = {(i.get('level'), i['name']) for i in feats}
    m = [(l, n) for (l, n) in lv if (l, n) not in fk]
    u = [(l, n) for (l, n) in fk if (l, n) not in lv]
    if m or u:
        unmatched[nm] = (m, u)

opts = []
for p in sorted(glob.glob('data/title/title_*.json')):
    d = json.load(io.open(p, encoding='utf-8'))
    for o in [s for s in d.get('sections', []) if s['kind'] == 'options']:
        keys = set()
        for x in o.get('options', []):
            keys |= set((x.get('benefits') or {}).keys())
        multi = o.get('allowMulti')
        if d['name'] == '鬼滅之刃':
            disp = '✅ 會顯示（呼吸法 tb-choice）'
        elif keys <= {'D', 'C', 'B', 'A'}:
            disp = '❌ 不顯示（trait 名不是「呼吸法」）'
        else:
            disp = '❌ 不顯示（trait 名不是「呼吸法」；keys 也非 D/C/B/A）'
        opts.append((d['name'], '可' if multi else '互斥', len(o.get('options', [])), '／'.join(sorted(keys)), disp))

L = []
L.append('# 稱號 JSON QA 問題表（2026-12-26）\n')
L.append('範圍：168 個稱號 JSON（全部已存在、196 檔 PASS）。這份表只列「還有缺口的地方」，給慢慢看。\n')
L.append('## 1. 問題總覽\n')
L.append('| # | 問題 | 影響 | 原因 | 建議處理 | 優先 |')
L.append('|---|---|---|---|---|---|')
L.append(f'| 1 | 特性全文退回 §3 節錄（不是全文，只有 ≤40 字） | **205／{allfeat} 條、{len(fall)} 檔**（{100*205/allfeat:.1f}%） | md-v2 的 ### 標題對不上（「提升——X」變體、空白、合併標題、無標題）；死神稱號原文來源不是 md-v2 | 寫模糊比對工具（去空白/全半角/破折號；提升前綴；子字串包含；段號鄰近段落），剩下的人工 | 中高 |')
L.append(f'| 2 | 頁首 summary 空白 | **{len(nosum)} 檔** | md-v2 頁首沒有「描述：」欄或格式不同（多為一次性／流派頁） | 從原文頁首抓替代描述，或人工補；不影響其他欄位 | 中 |')
L.append(f'| 3 | levels.traits 與 features 對不上（會有「缺特性全文」或「其他特性」落單） | **{len(unmatched)} 檔／{sum(len(m)+len(u) for m,u in unmatched.values())} 項** | 特性名含「，」「、」被切壞（已改善）；一次性／依附母資源 level=None；§3 等級異體；九劍分支同名同級（見 #4） | 修 converter 切割（用 §3 特性名重切）＋人工校對 19 檔；一次性者屬正常（其特性自然落「其他特性」） | 中 |')
L.append('| 4 | 九劍宗師 3 分支 D 級同名同級「準備招式／所知架勢」 | 1 檔／6 項 | renderer featmap 以 (level, name) 為鍵，沒有 branch 維度 → 會互相覆蓋；目前 feature.level 記成「軍道之劍 D」等迴避，結果落在「其他特性」 | renderer/schema 加 branch 維度（featmap key 加 branch） | 結構 |')
L.append('| 5 | options 的 benefits 只有鬼滅會顯示 | 6 檔（暗器使、狩魔獵人、絕地、術士、超頻連線者、靈魂觸發者） | renderer JS 只認 trait 名稱「呼吸法」的 tb-choice；且狩魔（一級/二級/三級）、超頻（特色）、暗器（簡介）的 benefits 鍵不是 D/C/B/A | renderer 通用化（把選項結果填入對應 trait／或顯示在選項下方）＋keys 正規化 | 結構 |')
L.append('| 6 | 無 levels 區段（原文無等級軸） | 3 檔（島田忍術、符咒術、西鬥月拳） | 原文一次性／依附母資源（嗑藥士兵自訂第一～四級已處理） | 保留照原文；頁面可加一行「本資源無等級軸」提示 | 低 |')
L.append('| 7 | 轉換器不處理 §4 附屬、矩陣、子資料、選項 | 自動轉 149 檔 | converter 只做 prose／levels／features／skills；15 個分支稱號由代理手動補 | 掃描哪些檔有 §4 內容未匯入 → 補轉或代理處理 | 低中 |')
L.append(f'| 8 | 死神稱號 source 不是標準路徑 | 1 檔 | REG source = `{srcnot[0][1] if srcnot else ""}`（txt，不是 md-v2） | converter fallback：直接讀該 txt | 低（已 fallback 節錄） |')
L.append('')
L.append('## 2. options 型稱號現況（7 檔）\n')
L.append('| 資源 | 多選 | 選項數 | benefits 鍵 | 頁面是否顯示 benefits |')
L.append('|---|---|---:|---|---|')
for r in opts:
    L.append('| ' + ' | '.join(str(x) for x in r) + ' |')
L.append('')
L.append('## 3. 節錄退回明細（85 檔，依件數排）\n')
L.append('| 資源 | 節錄條數 | 例子（前 3 個名稱） |')
L.append('|---|---:|---|')
for k, v in sorted(fall.items(), key=lambda x: -len(x[1])):
    L.append(f'| {k} | {len(v)} | {"、".join(v[:3])} |')
L.append('')
L.append('## 4. traits／features 未對上明細（19 檔／88 項）\n')
L.append('| 資源 | 等級表有、features 無 | features 有、等級表無 | 例子 |')
L.append('|---|---:|---:|---|')
for k, (m, u) in sorted(unmatched.items(), key=lambda x: -(len(x[1][0]) + len(x[1][1]))):
    exs = '；'.join(f'{l}:{n}' for l, n in (m[:2] + u[:2]))
    L.append(f'| {k} | {len(m)} | {len(u)} | {exs} |')
L.append('')
L.append('## 5. summary 空白名單（71 檔）\n')
L.append('、'.join(nosum) + '\n')
L.append('## 6. 補充\n')
L.append('- 「無 levels」3 檔：島田忍術、符咒術、西鬥月拳；嗑藥士兵自訂第一～四級已修正。')
L.append('- 這些問題都不影響「資料存在的事實」：JSON 都在、validator 全 PASS、頁面都產出；屬內容完整度／呈現完整度。')
L.append('- 代理報告（`_AGENT_A_report.md`～`_AGENT_E_report.md`）列的是「原文疑點照錄」與分支呈現細節，不是資料缺失。')
io.open('work/rules-research/JSON-QA-ISSUES.md', 'w', encoding='utf-8').write('\n'.join(L))
print('wrote', len(L), 'lines')
