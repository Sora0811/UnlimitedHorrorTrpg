# -*- coding: utf-8 -*-
"""Generate work/experiment/v6/reg/title_暗器使.md from the read-only dump."""
import io, re, json, sys

DUMP = r'D:\Codex\UHTRPG rulebook\work\experiment\v6\_title80_agent6\暗器使.txt'
OUT = r'D:\Codex\UHTRPG rulebook\work\experiment\v6\reg\title_暗器使.md'

raw_lines = io.open(DUMP, encoding='utf-8').read().splitlines()
paras = {}
cur = None
for raw in raw_lines:
    m = re.match(r'\[p(\d+)\] (.*)$', raw)
    if m:
        cur = int(m.group(1))
        paras[cur] = m.group(2)
    else:
        if cur is not None:
            paras[cur] += '\n' + raw
assert sorted(paras) == list(range(1, 427))


def norm(t):
    return re.sub(r'\s+', ' ', t).strip()


def cell(t):
    return norm(t).replace('|', '｜')


HEAD = {
    47: ('體流', 'D'), 127: ('體流', 'C'), 151: ('體流', 'B'),
    169: ('技流', 'D'), 221: ('技流', 'C'), 266: ('技流', 'B'),
    320: ('器流', 'D'), 367: ('器流', 'C'), 392: ('器流', 'B'),
}
head_ps = sorted(HEAD)
groups = []
for i, hp in enumerate(head_ps):
    end = head_ps[i+1] - 1 if i + 1 < len(head_ps) else 426
    groups.append({'route': HEAD[hp][0], 'level': HEAD[hp][1], 'head': hp, 'start': hp + 1, 'end': end})

KNOWN = ['價格','動作','消耗','能耗','射程','目標','範圍','持續','描述','效果','被動','分類','本質','體積','前提',
         '武器基本屬性','武器特殊屬性','能量','儲存道具','暗器引爆','起爆爆炸','特殊','武器附着','暗器使專用',
         '整輪迴旋','爆炸投擲','超重鐵球','增幅','研發','備註']
known_re = re.compile(r'^(' + '|'.join(sorted(KNOWN, key=len, reverse=True)) + r')：(.*)$', re.S)

skills = []
for g in groups:
    starts = []
    p = g['start']
    while p <= g['end']:
        next1 = paras.get(p + 1, '')
        next2 = paras.get(p + 2, '')
        if next1.startswith('價格：') or (next1.startswith('本質：') and next2.startswith('價格：')):
            starts.append(p)
            q = p + 1
            while q <= g['end'] and not paras[q].startswith('價格：'):
                q += 1
            p = q + 1
        else:
            p += 1
    for i, sp in enumerate(starts):
        ep = starts[i+1] - 1 if i + 1 < len(starts) else g['end']
        while ep > sp and paras[ep].startswith('開啓'):
            ep -= 1
        name = norm(paras[sp])
        fields = []
        idx = sp + 1
        while idx <= ep:
            t = paras[idx]
            m = known_re.match(t)
            if m:
                lab, val = m.group(1), m.group(2)
                fields.append([lab, [(idx, norm(val))]])
            else:
                assert fields, (sp, idx, t)
                fields[-1][1].append((idx, norm(t)))
            idx += 1
        # merge field values by label (keep order of first occurrence)
        d = {}
        order = []
        for lab, vals in fields:
            if lab not in d:
                d[lab] = []
                order.append(lab)
            d[lab].append(' '.join(v for _, v in vals if v))
        # ordered occurrences, preserving source label order
        occ = []
        for lab, vals in fields:
            occ.append((lab, ' '.join(v for _, v in vals if v)))
        skills.append({'route': g['route'], 'level': g['level'], 'name': name,
                       'start': sp, 'end': ep, 'labels': order, 'd': d, 'occ': occ})

assert len(skills) == 35
for route, n in [('體流', 12), ('技流', 13), ('器流', 10)]:
    assert sum(1 for s in skills if s['route'] == route) == n

def val(s, lab):
    if lab == '消耗' and '能耗' in s['d']:
        lab = '能耗'
    v = s['d'].get(lab)
    if not v:
        return '原文無此欄'
    return ' '.join(x for x in v if x)


def span(s):
    return f"p{s['start']}–p{s['end']}"

# ---------- §3 feature data ----------
features = [
    ('D', '例無虛發', '無', 'p16、p20', '你使用的武器若包含【輕投擲武器】或者【重投擲武器】特性', [20]),
    ('D', '投擲武器製造', '無', 'p16、p21', '暗器使在製造爆炸物、輕投擲武器和重投擲武器時，製造週期改爲分鐘而非一天', [21]),
    ('D', '暗器精通', '雙特性', 'p16、p22–p23', '當你在使用暗器大師的能力時不再侷限於【暗器】', [22, 23]),
    ('D', '精準投擲', '無', 'p16、p24', '當你進行投擲攻擊特定部位的減值降低1*稱號等級', [24]),
    ('C', '提升-暗器精通', '雙特性', 'p28、p30', '你的暗器大師能力提升2級，多次購買本能力。', [30]),
    ('C', '巨形投擲', '雙特性', 'p28、p31–p36', '此時你可以製造更大型號的投擲武器。', [31, 36]),
    ('B', '霧夜的殺人鬼', '雙特性', 'p40、p43–p44', '僅僅在一對一的戰鬥中（這意味着你們彼此的敏感範圍內皆無其他干擾戰鬥的人）。', [43, 44]),
    ('B', '投擲訓練', '無', 'p40、p45', '你的投擲武器在你敏感範圍內攻擊目標時不受到射程減值', [45]),
    ('B', '飛行道具增強', '無', 'p40、p46', '你在進行投擲攻擊時，攻擊檢定獲得10DP的修行加值', [46]),
]
for lvl, name, mark, seg, snip, ps in features:
    assert len(snip) <= 40, (name, len(snip))
    assert any(snip in norm(paras[p]) for p in ps), (name, snip)
for p, expected in [(16, '特性：例無虛發、投擲武器製造、暗器精通（雙特性）、精準投擲'),
                    (28, '特性：提升-暗器精通（雙特性）、巨形投擲（雙特性）'),
                    (40, '特性：霧夜的殺人鬼（雙特性）、投擲訓練、飛行道具增強'),
                    (13, 'D級：'), (25, 'C級：'), (37, 'B級'),
                    (10, '特殊：一名暗器使需要選擇他的戰鬥風格'),
                    (11, '本特性佔用暗器師每等級一個特性。'),
                    (12, '請注意：雖然本稱號並不要求目標擁有對應的能量池')]:
    assert paras[p].startswith(expected), (p, paras[p][:50])

# ---------- §7 rows ----------
sec7 = [
    ('備註', 'p13–p46', '主體僅列 D／C／B 三級，缺 A／AA／S', '依 R4 只記錄缺級，不回流', '—（已列缺級）'),
    ('備註', 'p10', '三流派首購 3 選 1、不得變更；可重購', '已依 P／Q 列 §0 互斥與取得方式', '—（已列 §0）'),
    ('裁定', 'p10', '第二次購買分數減半、第三次免費', '重購其他流派是否另計額度未明', '重購流派是否另計額度'),
    ('裁定', 'p11', '「本特性佔用每等級一個特性」未具名', '特性行未列該項，無名稱與標記', '是否計 1 格及入何節'),
    ('裁定', 'p10、p7–p9', '稱每級獲對應流派效果，但無逐級段', '三流派僅有簡介、技能樹，無效果欄', '是否補列流派效果'),
    ('裁定', 'p25–p46', 'C／B 無能量池欄；p12 稱不要求能量池', 'D 列「無」並 +1；C／B 未寫沒有能量池', 'C／B 是否計無能量池 +1'),
    ('備註', 'p28、p30', 'C 級「提升-暗器精通（雙特性）」', '有括號標記，依 AB1 照標記計 2 格', '—（已計 2 格）'),
    ('備註', 'p321–p426', '器流 5 項為物品形條目（本質／分類等）', '非他技能生成實體，已列 §5 並開物品欄', '—（已列 §5）'),
    ('原文疑誤', 'p11、p47 等', '「暗器師」與「暗器使」同頁混用', '頁名與特性作「暗器使」，多處技能樹作「暗器師」', '是否統一為「暗器使」'),
    ('備註', 'p12', '技能樹部分技能需消耗能量但不要求擁有', '全頁規則，非逐級特殊；已記 §1', '—（已記 §1）'),
    ('備註', 'p323、p336', '起爆符價 15、芭蕉扇價 300點無級前綴', '照原文；級依所屬 D 級技能樹', '—（已照錄）'),
    ('備註', 'p10–p12', '全頁「特殊」列於頁首，非逐級特殊', '依 T6 記 §1 與 §7，不列 §2 特殊', '—（已記 §1）'),
]
for r in sec7:
    assert len(r[2]) <= 30, (r[0], len(r[2]), r[2])
    assert len(r[3]) <= 40, (r[0], len(r[3]), r[3])
    assert len(r[4]) <= 20, (r[0], len(r[4]), r[4])
    if r[0] == '備註':
        assert '？' not in r[4] and '?' not in r[4], r
assert sum(1 for r in sec7 if r[0] == '裁定') == 4
assert sum(1 for r in sec7 if r[0] == '原文疑誤') == 1
assert sum(1 for r in sec7 if r[0] == '備註') == 7

# ---------- generate §5 tables ----------
def effect_text(s):
    out = []
    for lab, text in s['occ']:
        if lab == '效果':
            out.append(text)
        elif lab == '被動':
            out.append('被動：' + text)
    return ' '.join(x for x in out if x) if out else '原文無此欄'


def std_row(s):
    row = [s['name'], s['level'], val(s, '價格'), val(s, '動作'), val(s, '消耗'), val(s, '射程'),
           val(s, '目標'), val(s, '範圍'), val(s, '持續'), val(s, '描述'), effect_text(s), span(s), '無']
    return row


ITEM_FIELDS = ['本質', '分類', '體積', '武器基本屬性', '武器特殊屬性']
NONSTD_EFFECT_LABELS = ['能量', '儲存道具', '暗器引爆', '起爆爆炸', '整輪迴旋', '爆炸投擲', '超重鐵球', '特殊', '武器附着', '暗器使專用']


def item_effect(s):
    out = []
    for lab, text in s['occ']:
        if lab == '效果':
            out.append(text)
        elif lab in NONSTD_EFFECT_LABELS:
            out.append(f'{lab}：{text}')
    return ' '.join(x for x in out if x) if out else '原文無此欄'


def item_row(s):
    row = [s['name'], s['level'], val(s, '價格'), val(s, '前提'), val(s, '本質'), val(s, '分類'),
           val(s, '體積'), val(s, '動作'), val(s, '消耗'), val(s, '射程'), val(s, '目標'),
           val(s, '範圍'), val(s, '持續'), val(s, '描述'), item_effect(s),
           val(s, '武器基本屬性'), val(s, '武器特殊屬性'), span(s), '無']
    return row


STD_COLS = ['名稱', '級', '價格', '動作', '消耗', '射程', '目標', '範圍', '持續', '描述', '效果', '段號', '產生實體']
ITEM_COLS = ['名稱', '級', '價格', '前提', '本質', '分類', '體積', '動作', '消耗', '射程', '目標', '範圍', '持續', '描述', '效果', '武器基本屬性', '武器特殊屬性', '段號', '產生實體']


def md_table(cols, rows):
    lines = ['| ' + ' | '.join(cols) + ' |', '|' + '|'.join(['---'] * len(cols)) + '|']
    for row in rows:
        assert len(row) == len(cols), (len(row), len(cols), row[0])
        lines.append('| ' + ' | '.join(cell(c) for c in row) + ' |')
    return '\n'.join(lines)


out = []
out.append('# REG｜暗器使\n')
out.append('- type: 稱號')
out.append('- sections: 有（主體 D／C／B 等級軸＋三流派技能樹，見 §0）')
out.append('- source: 資源/稱號/戰士類/暗器使')
out.append('- date: 2026-12-18\n')

out.append('## 0. 區段表\n')
out.append('| # | 區段 | 類型 | 段號範圍 | 內部結構 | 取得方式 | 互斥 |')
out.append('|---|---|---|---|---|---|---|')
out.append('| 0 | 主體（D／C／B 等級軸） | 主體 | p1–p46 | 頁首 p1–p12；D 級 p13–p24；C 級 p25–p36；B 級 p37–p46 | 購買 | — |')
out.append('| 1 | 體流技能樹 | 分支（首購 3 選 1，可重購） | p47–p168 | D p47–p126、C p127–p150、B p151–p168 | 購買（首購 3 選 1；第二流派分數減半、第三流派免費，p10） | 首購與 2、3 互斥（3 選 1，p10）；重購可補學 |')
out.append('| 2 | 技流技能樹 | 分支（首購 3 選 1，可重購） | p169–p319 | D p169–p220、C p221–p265、B p266–p319 | 購買（同上，p10） | 首購與 1、3 互斥（3 選 1，p10）；重購可補學 |')
out.append('| 3 | 器流技能樹 | 分支（首購 3 選 1，可重購） | p320–p426 | D p320–p366、C p367–p391、B p392–p426 | 購買（同上，p10） | 首購與 1、2 互斥（3 選 1，p10）；重購可補學 |')
out.append('')
out.append('### 流派→技能樹開啓矩陣\n')
out.append('| 流派 | D 級開啓 | C 級開啓 | B 級開啓 | 互斥 |')
out.append('|---|---|---|---|---|')
out.append('| 體流 | 體流 D（p47） | 體流 C（p127） | 體流 B（p151） | 首購 3 選 1；p10 |')
out.append('| 技流 | 技流 D（p169） | 技流 C（p221） | 技流 B（p266） | 首購 3 選 1；p10 |')
out.append('| 器流 | 器流 D（p320） | 器流 C（p367） | 器流 B（p392） | 首購 3 選 1；p10 |')
out.append('')
out.append('備註：')
out.append('- 區段依 P–Q：主體 D／C／B（p13、p25、p37）；p10 明定首購須於三流派擇一、不得變更，但可重複購買同稱號學習其餘流派（第二次分數減半、第三次免費）。三流派各自開啓同名對應之 D／C／B 技能樹（p17、p27、p39；樹題 p47、p127、p151、p169、p221、p266、p320、p367、p392）。')
out.append('- p7–p9 為三流派簡介（體流／技流／器流），p10 分列「選擇流派…每級獲得對應流派的效果」；無獨立於技能樹的逐級流派特性段（§7 #5）。')
out.append('- 三流派技能樹無 A 級以上，亦無共用技能樹；主體缺 A／AA／S（§7 #1）。')
out.append('- 「本特性佔用暗器師每等級一個特性」（p11）為全頁規則，未在特性行具名，列 §1 與 §7 #4。\n')

out.append('## 1. 身分\n')
out.append('| 欄位 | 內容 | 段號 |')
out.append('|---|---|---|')
out.append('| 名稱 | 暗器使 | 原文 p1 |')
out.append('| 本質 | 魔幻本質 | 原文 p2 |')
out.append('| 前提 | 需求敏捷3以上，需求運動技能等級3以上 | 原文 p3 |')
out.append('| 一次性價格 | 原文無此欄 | — |')
out.append('')
out.append('總描述：原文 p4–p9（p4「無論是在武俠，魔幻世界，甚至多元宇宙，使用投擲類武器的總是少數。…」；p5「主神選取了三個代表性的魔幻與特異本質的暗器使用者，並把他們的技術統一整合。」；p6–p9 分述體流、技流、器流三名暗器使。）')
out.append('')
out.append('備註：')
out.append('- 頁首「本質：魔幻本質」（p2）、「前提：需求敏捷3以上，需求運動技能等級3以上」（p3）、「描述：」（p4–p9）；無「一次性價格」欄。')
out.append('- p10–p12 為全頁規則，依 T6 記本備註與 §7：p10 三流派首購 3 選 1、不得變更，可重複購買（第二次分數減半、第三次免費）；p11 本特性佔用每等級一個特性；p12 不要求擁有能量池，但部分技能需消耗能量。')
out.append('- 原文僅列 D／C／B 三級（p13、p25、p37）；A／AA／S 無等級段（§7 #1）。')
out.append('- 頁首 p10「特殊：」為全頁規則，非逐級「特殊：」欄；逐級特殊僅 D 級 p18（§7 #12）。\n')

out.append('## 2. 階級表\n')
out.append('| 等級 | 價格 | 能量池 | 技能樹 | 特性（含標記） | 特殊 | 描述段號 |')
out.append('|---|---|---|---|---|---|---|')
out.append('| D 級 | D+1000 | 無 | 你選擇一個流派，開啓暗器使對應流派D級技能樹 | 例無虛發、投擲武器製造、暗器精通（雙特性）、精準投擲 | 由於沒有能量池，額外獲得一個特性。 | 原文 p19 |')
out.append('| C 級 | C+2000 | 原文無此欄 | 你選擇一個流派，開啓暗器使對應流派C級技能樹 | 提升-暗器精通（雙特性）、巨形投擲（雙特性） | 原文無此欄 | 原文 p29 |')
out.append('| B 級 | B+4000 | 原文無此欄 | 你選擇一個流派，開啓暗器使對應流派B級技能樹 | 霧夜的殺人鬼（雙特性）、投擲訓練、飛行道具增強 | 原文無此欄 | 原文 p41–p42 |')
out.append('| 缺級 | 缺級 | 缺級 | 缺級 | 缺級 | 缺級 | 缺級 |')
out.append('| 缺級 | 缺級 | 缺級 | 缺級 | 缺級 | 缺級 | 缺級 |')
out.append('| 缺級 | 缺級 | 缺級 | 缺級 | 缺級 | 缺級 | 缺級 |')
out.append('')
out.append('備註：')
out.append('- 欄位依撰寫規則 p143–p157 稱號等級區塊格式：等級／價格／能量池／技能樹／特性／特殊／描述；稱號無「屬性」欄、無級內前提欄（附則 L、T1）。')
out.append('- 等級名未替換，照原文「D 級／C 級／B 級」；主體只列三級，A／AA／S 列缺級（R4；§7 #1）。')
out.append('- D 級有「能量池：無」且 p18「特殊：由於沒有能量池，額外獲得一個特性。」，§6 計特殊 +1；C／B 無能量池欄，亦未寫「沒有能量池」，依 T7 不自動 +1（§7 #6）。')
out.append('- 技能樹欄照原文；實際三流派對應樹與開啓矩陣見 §0。')
out.append('- C 級特性「提升-暗器精通（雙特性）」有括號標記，依 AB1 照標記計 2 格（§7 #7）；D 級「暗器精通」與 C 級「提升-暗器精通」同名跨級，原文有「提升-」字樣，兩級皆列（§3 備註）。\n')

out.append('## 3. 特性清單\n')
out.append('| 級 | 特性名 | 標記 | 段號 | 原文節錄（≤40 字） |')
out.append('|---|---|---|---|---|')
for lvl, name, mark, seg, snip, ps in features:
    out.append(f'| {lvl} | {name} | {mark} | {seg} | {snip} |')
out.append('')
out.append('備註：')
out.append('- 9 個特性名（D 4、C 2、B 3）；正格 D 1+1+2+1=5、C 2+2=4、B 2+1+1=4，合計 13 正格；無負格。')
out.append('- D 級「暗器精通（雙特性）」與 C 級「提升-暗器精通（雙特性）」同名跨級且有「提升-」字樣，依 T3／R15 兩級皆列；C 級有括號標記，依 AB1 計 2 格（§7 #7）。')
out.append('- 無特性內三選一子項；三流派為技能樹分支，見 §0，不列特性。')
out.append('- 全頁無負特性、無「雙負特性」「正負特性」等負向標記。\n')

out.append('## 4. 附屬區塊\n')
out.append('| 名稱 | 關係 | 母資源 | 段號範圍 | 判定理由 |')
out.append('|---|---|---|---|---|')
out.append('| 無 | — | — | — | 原文無獨立具名生成實體；器流之起爆符、操具等為可直接購買之技能樹條目，列 §5，非他技能生成物。 |')
out.append('')

out.append('## 5. 子資源（技能）\n')
route_ranges = {'體流': 'p47–p168', '技流': 'p169–p319', '器流': 'p320–p426'}
route_notes = {
    '體流': [
        '12 項技能（D 7、C 3、B 2）；D 皆 D+500，C 皆 C+1000，B 皆 B+2000。',
        '「驅逐之風，迴轉之剎。」原文以「被動：」列效果，本表效果欄保留「被動：」前綴；技能名含逗號與句號，照原文。',
        '各技能均無「前提：」欄；無「增幅」「研發」欄；無技能生成實體。',
    ],
    '技流': [
        '13 項技能（D 5、C 4、B 4）；D 皆 D+500，C 皆 C+1000，B 皆 B+2000。',
        'p182「能耗：1點魔力」、p285「能耗：5點魔力」原文用「能耗」，本表正規化為「消耗」欄。',
        '多項技能名含原文換行空白（p211、p222、p244、p254、p282、p294），表內以單一空格接續；p302 描述同。',
        '各技能均無「前提：」欄；無「增幅」「研發」欄；無技能生成實體。',
    ],
    '器流': [
        '10 項（D 5、C 2、B 3）：D 為起爆符（15）、操具-芭蕉扇（300點）、命運之矛（D+500）、操具-卷軸（D+500）、手裏劍影分身之術（D+500）；C 皆 C+1000；B 皆 B+2000。',
        '起爆符、操具-芭蕉扇、操具-卷軸、操具-極大鐵球、操具-地團太為物品形條目（有「本質」「分類」「體積」「武器基本屬性」「武器特殊屬性」等，無技能動作欄）；列 §5、開物品欄，不列 §4（非他技能生成物）。',
        '其餘 5 項（命運之矛、手裏劍影分身之術、雙升龍、千之千本、天鎖災）為一般技能格式。',
        'p396「能耗：3點意志力」正規化為「消耗」；起爆符 p325 有「前提：」欄。',
        '物品形條目之「能量」「儲存道具」「暗器引爆」「起爆爆炸」「整輪迴旋」「爆炸投擲」「超重鐵球」「特殊」「武器附着」「暗器使專用」等規則句，依原標籤序收入效果欄（重複「特殊」照原文兩次）。',
        '「手裏劍影分身之術。」名稱含句號，照原文。',
    ],
}
for route in ['體流', '技流', '器流']:
    rs = [s for s in skills if s['route'] == route]
    out.append(f'### {route}技能樹（{route_ranges[route]}）\n')
    if route == '器流':
        rows = [item_row(s) for s in rs]
        out.append(md_table(ITEM_COLS, rows))
    else:
        rows = [std_row(s) for s in rs]
        out.append(md_table(STD_COLS, rows))
    out.append('')
    out.append('備註：')
    for n in route_notes[route]:
        out.append('- ' + n)
    out.append('')

out.append('## 6. 額度核算\n')
out.append('| 級 | 模板基礎 | 特殊加項 | 合計格數 | 原文名稱數 | 原文格數 | 差異 | 處置 |')
out.append('|---|---|---|---|---|---|---|---|')
out.append('| D | 4 | 1 | 5 | 4 | 5 | 0 | 不補，僅記錄 |')
out.append('| C | 4 | 0 | 4 | 2 | 4 | 0 | 不補，僅記錄 |')
out.append('| B | 4 | 0 | 4 | 3 | 4 | 0 | 不補，僅記錄 |')
out.append('| A | 4 | — | 4 | 0 | 0 | 缺級 | 不補，僅記錄 |')
out.append('| AA | 7 | — | 7 | 0 | 0 | 缺級 | 不補，僅記錄 |')
out.append('| S | 4 | — | 4 | 0 | 0 | 缺級 | 不補，僅記錄 |')
out.append('| 合計（D–B） | 12 | 1 | 13 | 9 | 13 | 0 | 不補，僅記錄 |')
out.append('')
out.append('備註：')
out.append('- 模板基礎：撰寫規則 p136–p141（稱號 D／C／B／A＝4、AA＝7、S＝4）。')
out.append('- 特殊加項：D 級「能量池：無」且 p18 明寫「由於沒有能量池，額外獲得一個特性。」→ +1；C／B 無能量池欄且未寫「沒有能量池」，依 T7 不自動 +1（§7 #6）。')
out.append('- 原文格數依 §3 標記權重計正格：D 1+1+2+1=5，C 2+2=4，B 2+1+1=4，合計 13；名稱數 D 4、C 2、B 3 共 9；無負格。')
out.append('- A／AA／S 無等級段（§7 #1），R4 只記錄缺，不回流。')
out.append('- p11「本特性佔用暗器師每等級一個特性」未具名，未計入上表（§7 #4）；p10 重購折扣不另計額度（§7 #3）。')
out.append('- 處置固定「不補，僅記錄」。\n')

out.append('## 7. 未解／待裁定\n')
out.append('| # | 類別 | 段號 | 現象 | 為何無法判定 | 需要裁定 |')
out.append('|---|---|---|---|---|---|')
for i, (cat, seg, phen, why, need) in enumerate(sec7, 1):
    out.append(f'| {i} | {cat} | {seg} | {phen} | {why} | {need} |')
out.append('')
out.append('§7 備註：')
out.append('- #1：p13「D級：」、p25「C級：」、p37「B級」；p46 後直接 p47 體流 D 樹，無 A／AA／S 主體段。')
out.append('- #2：p10「他必須在三條路線中選擇一條，不得變更，每級獲得對應流派的效果。但是他也可以重複購買此稱號…第二次購買時，分數減半，第三次購買時，無需花費分數。」')
out.append('- #3：同上 p10「第二次購買時，分數減半，第三次購買時，無需花費分數」；v7 無重購分支折扣欄。')
out.append('- #4：p11「本特性佔用暗器師每等級一個特性。」；p16／p28／p40 特性行未列此項，亦無獨立名稱或標記。')
out.append('- #5：p10「他必須在三條路線中選擇一條…每級獲得對應流派的效果。」；p7–p9 僅三流派簡介，p47 起為技能樹，無逐級流派效果段。')
out.append('- #6：p15「能量池：無」、p18「特殊：由於沒有能量池，額外獲得一個特性。」；p25–p36、p37–p46 無能量池欄；p12「本稱號並不要求目標擁有對應的能量池」。')
out.append('- #7：p16「暗器精通（雙特性）」、p28「提升-暗器精通（雙特性）」、p30「你的暗器大師能力提升2級，多次購買本能力。」')
out.append('- #8：p321 起爆符（p324 分類「暗器，消耗品，爆炸物」）、p334 操具-芭蕉扇（p337 分類「暗器，消耗品」）、p348 操具-卷軸（p351 分類「法器（卷軸，空間儲存道具）」）、p368 操具-極大鐵球（p371 分類「暗器」、p372 體積10）、p416 操具-地團太（p419 分類「暗器」、p420 體積25）。')
out.append('- #9：p11「暗器師每等級」、p47「開啓暗器師體流D級技能樹」、p127／p151／p169／p221／p266／p320／p367／p392 同作「暗器師」；p1 名稱作「暗器使」，p10／p21／p30／p342 等作「暗器使」。')
out.append('- #10：p12「雖然本稱號並不要求目標擁有對應的能量池，但是本稱號技能樹下的一部分技能需要消耗對應的能量。若你無法滿足消耗，則你就算購買了該技能，也無法使用。」')
out.append('- #11：p323「價格：15」、p336「價格：300點」，皆無 D／C／B 級前綴；依所屬器流 D 級技能樹填級 D。')
out.append('- #12：p10「特殊：一名暗器使需要選擇他的戰鬥風格…」、p11「本特性佔用暗器師每等級一個特性。」、p12「請注意：雖然本稱號並不要求目標擁有對應的能量池…」皆在 D 級 p13 之前。\n')

out.append('## 8. 自檢\n')
out.append('| 區塊 | 段號範圍 | 對應節 |')
out.append('|---|---|---|')
out.append('| 頁首（名稱／本質／前提／描述／全頁規則） | p1–p12 | 1、7 |')
out.append('| D 級主體 | p13–p24 | 2、3 |')
out.append('| C 級主體 | p25–p36 | 2、3 |')
out.append('| B 級主體 | p37–p46 | 2、3 |')
out.append('| 體流技能樹（D／C／B） | p47–p168 | 0、5 |')
out.append('| 技流技能樹（D／C／B） | p169–p319 | 0、5 |')
out.append('| 器流技能樹（D／C／B） | p320–p426 | 0、5 |')
out.append('')
out.append('- 覆蓋：原文段數 426／登錄涵蓋 426／缺 0')
out.append('- 守恆：原文未修改；§3 節錄皆為原文連續子字串（≤40 字）')
out.append('- 名稱-價格同段：0／35（技能名稱與價格分段；器流物品形條目部分於名稱與價格間另有本質段）')
out.append('- HTML 游離文字：0 段')
out.append('- 分區段：主體 D／C／B＋三流派技能樹（見 §0）')

text = '\n'.join(out) + '\n'
io.open(OUT, 'w', encoding='utf-8', newline='\n').write(text)
print('WROTE', OUT, len(text), 'chars')
print('§7', len(sec7), 'rows')
