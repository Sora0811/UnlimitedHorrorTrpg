#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v6 切片組裝：魔導書三頁（生化實驗室流漿手冊／抱朴子／天之滅龍魔導書）

原則：只搬字、不寫字。每個 [pN] 恰用一次，全覆蓋。
所有標題文字一律取自原文該段（或該段的「分隔冒號」左側），不新增任何原文沒有的字。
"""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

BASE = Path(r"D:\Codex\UHTRPG rulebook\work\experiment\v6")
STRIP = re.compile(r"[#>*`|\-—–―－=：:\s]")
SEPS = ("：", ":")


def load(name: str) -> dict[int, str]:
    text = (BASE / "in" / f"{name}.txt").read_text(encoding="utf-8")
    segs: dict[int, str] = {}
    for line in text.split("\n"):
        m = re.match(r"^\[p(\d+)\]\s*(.*)$", line)
        if m:
            segs[int(m.group(1))] = m.group(2).rstrip()
    return segs


def src_norm(name: str) -> Counter:
    """與 build/exp_v6_verify.py 的 src_body + norm 完全一致。"""
    t = (BASE / "in" / f"{name}.txt").read_text(encoding="utf-8")
    t = re.sub(r"(?m)^\[p\d+\]\s*", "", t)
    t = re.sub(r"(?m)^#.*$", "", t)
    return Counter(STRIP.sub("", t))


def split_at_sep(line: str):
    idx = [line.find(s) for s in SEPS if line.find(s) >= 0]
    if not idx:
        raise SystemExit(f"找不到分隔逗點：{line!r}")
    i = min(idx)
    return line[:i], line[i + 1:]  # 移掉那一個冒號


def build(name: str, spec: list, notes: list[str]) -> Path:
    segs = load(name)
    maxp = max(segs)
    assert set(segs) == set(range(1, maxp + 1)), "原文段號不連續"

    blocks: list[dict] = []
    used: list[int] = []
    colons_removed = 0
    hash_count = {1: 0, 2: 0, 3: 0, 4: 0}
    cur: dict | None = None

    for op in spec:
        kind = op[0]
        if kind == "h":
            _, level, pn, mode = op
            line = segs[pn]
            if mode == "line":
                head, body = line, ""
            elif mode == "split":
                head, body = split_at_sep(line)
                colons_removed += 1
            else:
                raise SystemExit(f"未知 mode: {mode}")
            cur = {"level": level, "p": pn, "head": head, "paras": []}
            blocks.append(cur)
            hash_count[level] += 1
            used.append(pn)
            if body.strip():
                cur["paras"].append((pn, body))
        elif kind == "p":
            used.append(op[1])
            cur["paras"].append((op[1], segs[op[1]]))
        elif kind == "P":
            for pn in range(op[1], op[2] + 1):
                used.append(pn)
                cur["paras"].append((pn, segs[pn]))
        else:
            raise SystemExit(f"未知 op: {op}")

    # --- 斷言：每 pN 恰用一次、全覆蓋 ---
    assert len(used) == len(set(used)), f"重複使用段落: {[p for p, c in Counter(used).items() if c > 1]}"
    assert set(used) == set(range(1, maxp + 1)), \
        f"未覆蓋: {sorted(set(range(1, maxp + 1)) - set(used))} / 越界: {sorted(set(used) - set(range(1, maxp + 1)))}"
    assert used == sorted(used), "段落順序必須與原文一致"
    assert hash_count[1] == 1, "只能有一個 h1"

    # --- 組裝正文 ---
    out: list[str] = []
    for b in blocks:
        out.append("#" * b["level"] + " " + b["head"])
        out.append("")
        for pn, txt in b["paras"]:
            if txt.strip():
                out.append(txt)
                out.append("")
    while out and out[-1] == "":
        out.pop()
    body_text = "\n".join(out)

    # --- 斷言：字元守恆（與驗證器同一個正規化）---
    src = src_norm(name)
    got = Counter(STRIP.sub("", body_text))
    missing, extra = src - got, got - src
    assert not missing, f"缺字: {dict(missing)}"
    assert not extra, f"多字: {dict(extra)}"
    seen_max = 1  # 層級不跳階：只允許一次上升一層
    for b in blocks:
        assert b["level"] <= seen_max + 1, f"跳階：{b['head']}"
        seen_max = max(seen_max, b["level"])

    # --- 附錄：段號對照（自動由標題順序推出）---
    rows = []
    for i, b in enumerate(blocks):
        start = b["p"]
        end = blocks[i + 1]["p"] - 1 if i + 1 < len(blocks) else maxp
        span = f"[p{start}]" if start == end else f"[p{start}]–[p{end}]"
        rows.append(f"| `{'#' * b['level']} {b['head']}` | {span} |")

    h = hash_count
    accounting = [
        f"- 原文段數：{maxp}（全部使用一次，無重複、無遺漏；由腳本斷言 set(used) == 1..{maxp}）",
        f"- 新增 `#`：{sum(h.values())} 個（h1 {h[1]}／h2 {h[2]}／h3 {h[3]}／h4 {h[4]}）",
        f"- 移除分隔冒號：{colons_removed} 個（升標題時，標題與內文之間的那一個）",
        "- 移除之其他符號：0（未刪任何原文用字、標點、異體字、錯字）",
        "- 新增之編輯符號：附錄分隔線 `---` 1 條（在段號對照之前，屬於編輯資訊，驗證器會剝除）",
    ]

    doc = body_text + "\n\n---\n\n## 段號對照\n\n| 輸出位置 | 段號 |\n|---|---|\n" + "\n".join(rows)
    doc += "\n\n## 轉換記帳\n\n" + "\n".join(accounting)
    doc += "\n\n## 待確認（spec A-6）\n\n" + "\n".join(notes) + "\n"

    dst = BASE / "out" / f"{name}.md"
    dst.write_text(doc, encoding="utf-8")
    print(f"{name}: {maxp} 段 / h{sum(h.values())} 個標題 / 冒號 -{colons_removed} / 缺字 0 / 多字 0 -> {dst.name}")
    return dst


# ============================ 一、生化實驗室流漿手冊 ============================
LIUJIANG = [
    ("h", 1, 1, "line"),        # 生機實驗室實用流漿技術手冊（原文 p1 標題，與頁名不同）
    ("p", 2), ("p", 3),          # 世界觀／手冊用途
    ("h", 2, 4, "split"),        # 魔術甲冑：
    ("p", 5), ("p", 6),          # B 級：…／A 級：…（原文各為一行敘述，不升標題）
    ("h", 2, 7, "split"),        # 鬼械神：
    ("h", 2, 8, "split"),        # 法術列表：
    ("P", 9, 12),                # D/C/B/A 級清單行
    ("h", 2, 13, "split"),       # 解鎖法術：
    ("h", 3, 14, "split"),       # D 級：
    ("h", 4, 15, "line"), ("P", 16, 28),      # 護身粘濘
    ("h", 4, 29, "line"), ("P", 30, 41),      # 名稱：乙太培養室
    ("h", 4, 42, "line"), ("P", 43, 55),      # 名稱：生機成長
    ("h", 3, 56, "split"),       # C 級：
    ("h", 4, 57, "line"), ("P", 58, 73),      # 接殖術
    ("h", 4, 74, "line"), ("P", 75, 91),      # 粘濘守衛
    ("h", 3, 92, "split"),       # B 級：
    ("h", 4, 93, "line"), ("P", 94, 106),     # 虛空粘濘 B ＋ 4000
    ("h", 4, 107, "line"), ("P", 108, 123),   # 頓成雜種
    ("h", 3, 124, "split"),      # A 級：
    ("h", 4, 125, "line"), ("P", 126, 141),   # 獵者智慧
    ("h", 4, 142, "line"), ("P", 143, 153),   # 生命先知
]

LIUJIANG_NOTES = [
    "- 頁名為「生化實驗室流漿手冊」，但原文 p1 標題是「生機實驗室實用流漿技術手冊」（p2 內文亦作「生機法師」）。`#` 採 p1 原文標題：若改用頁名，標題會與 p1 重複或必須改字。頁名與原文標題不一致處未改動，留待維護者判定。",
    "- p29「名稱：乙太培養室」、p42「名稱：生機成長」原文以「名稱：」起頭，而 p15「護身粘濘」只寫名稱。為避免增字，兩個 `####` 標題整行照用（含「名稱：」前綴），未統一命名。",
    "- p93「虛空粘濘 B ＋ 4000」把名稱與價格寫在同一行（同段 p96 另有「價格：B+300」）。`####` 標題整行保留，兩處價格並存，未代為刪除或改寫。",
    "- 魔術甲冑的「B 級：…」「A 級：…」原文各是一行敘述，留在 `## 魔術甲冑` 底下當欄位行、未升標題；解鎖法術的 D／C／B／A 級是 9 個法術的分組容器，才升 `###`。兩處級別待遇不同，是因為原文寫法不同。",
    "- 護身粘濘（p15）沒有「名稱／專業／等級」欄位，乙太培養室與生機成長則有「名稱／專業」無「等級」；欄位不一致照原樣，未補齊。",
    "- 鬼械神（p7）一節為純敘述，段內沒有「欄位：值」行，故驗證器的「無欄位」計 1（rubric B 允許純敘述節）。魔術甲冑段內有「B 級：」「A 級：」兩行，計為欄位，故不計入。",
    "- 法術列表 p12「A 級：生命先知 獵者智慧」的順序與解鎖法術的定義順序（p125 獵者智慧 → p142 生命先知）相反；D／C／B 三級的清單順序則與定義一致。清單照原文，定義段照原文順序，兩處都未重排、未加註。",
    "- 冒號兩種處理：句末的分隔冒號（如 p4「魔術甲冑：」、p13「解鎖法術：」、p14「D 級：」）升標題時移除，共 8 個並記帳；句中連接兩個名稱的冒號（p29「名稱：乙太培養室」、p42「名稱：生機成長」）視為標題的一部分，保留不刪。",
]

# ================================ 二、抱朴子 ================================
BAOPUZI = [
    ("h", 1, 1, "line"),
    ("p", 2), ("p", 3), ("p", 4),                 # 本質／描述／前言
    ("h", 2, 5, "split"),                          # D 級：
    ("P", 6, 9),                                   # 能量池／技能樹／特性／描述
    ("h", 3, 10, "split"),                         # 基本加成
    ("h", 3, 11, "split"),                         # 法術記錄
    ("h", 3, 12, "split"),                         # 物品本質
    ("h", 3, 13, "split"),                         # 認主
    ("h", 3, 14, "split"),                         # 施法者
    ("h", 3, 15, "split"),                         # 獨佔
    ("h", 2, 16, "split"),                         # C 級：
    ("P", 17, 19),                                 # 技能樹／特性／描述
    ("h", 3, 20, "split"),                         # 基本加成
    ("h", 3, 21, "split"),                         # 法術記錄
    ("h", 2, 22, "split"),                         # B 級：
    ("P", 23, 25),
    ("h", 3, 26, "split"),                         # 基本加成
    ("h", 3, 27, "split"),                         # 魔術甲冑（特性，提供概念武裝）
    ("h", 4, 28, "line"), ("P", 29, 33),           # 魔術甲冑（概念武裝規格）
    ("h", 2, 34, "split"),                         # A 級：
    ("P", 35, 37),
    ("h", 3, 38, "split"),                         # 基本加成
    ("h", 3, 39, "split"),                         # 提升 - 魔術甲冑
    ("h", 4, 40, "line"), ("P", 41, 46),           # 魔術甲冑（概念武裝規格）
    ("h", 2, 47, "split"),                         # D 級抱朴子技能樹：
    ("h", 3, 48, "line"), ("P", 49, 62),           # 輕靈煙
    ("h", 3, 63, "line"), ("P", 64, 77),           # 千眼
    ("h", 3, 78, "line"), ("P", 79, 91),           # 通幽
    ("h", 2, 92, "split"),                         # C 級抱朴子技能樹：
    ("h", 3, 93, "line"), ("P", 94, 108),          # 護法神
    ("h", 3, 109, "line"), ("P", 110, 123),        # 禁氣
    ("h", 3, 124, "line"), ("P", 125, 138),        # 圓光術
    ("h", 2, 139, "split"),                        # B 級抱朴子技能樹：
    ("h", 3, 140, "line"), ("P", 141, 154),        # 煉劍丸
    ("h", 3, 155, "line"), ("P", 156, 169),        # 森羅萬象
    ("h", 2, 170, "split"),                        # A 級抱朴子技能樹：
    ("h", 3, 171, "line"), ("P", 172, 185),        # 化身五五
    ("h", 3, 186, "line"), ("P", 187, 203),        # 遁入大千
]

BAOPUZI_NOTES = [
    "- 四棵技能樹與 D／C／B／A 級條目同為 `##`：原文四個「X 級抱朴子技能樹：」標題全部排在 A 級條目之後，級別條目內只用「開啓抱朴子 X 級技能樹」引用。若把技能樹降為該級的 `###`，在檔案順序上會與原文脫節，故保持同層。",
    "- 「提升 - 魔術甲冑」（p36 特性列表、p39 說明標題）原文用空格減號空格，未統一成「提升-」（對照 B 級 p27／p28 同名「魔術甲冑」）。命名差異照原文保留。",
    "- 魔術甲冑（p28–p33）與提升後的魔術甲冑（p40–p46）都有完整概念武裝規格，但由特性提供、不是獨立兌換單位，故置 `####`，不升 `##`（spec C 案例一）。兩處同名 `魔術甲冑` 並存，不合併。",
    "- p12「書視爲生命值 5* 魔導書等級的物品」、p33「向上提升1級」、p32「表現加值 .」等標點與空格異常，一律照抄未修。",
    "- p30「魔術甲冑」是一行獨立的名稱行，緊接 p31「分類：概念武裝」等欄位；`####` 標題取 p30，p31–p33／p41–p46 為其規格欄位。",
    "- 冒號兩種處理：句末分隔冒號在升標題時移除並記帳（4 個級標題 p5／p16／p22／p34 ＋ 4 個技能樹標題 p47／p92／p139／p170 ＋ 12 個特性標題 p10–p15、p20、p21、p26、p27、p38、p39）；欄位行的冒號一律原位保留不動。",
]

# =========================== 三、天之滅龍魔導書 ===========================
TIANLONG = [
    ("h", 1, 1, "line"),
    ("p", 2),                                      # 書籍導言（專業…）
    ("h", 2, 3, "split"),                          # 龍魔力：
    ("P", 4, 5),                                   # 購買規則續段／真龍力量
    ("h", 2, 6, "split"),                          # 龍脈改造擴展規則：
    ("h", 2, 7, "line"),                           # 魔術甲冑
    ("h", 3, 8, "split"), ("p", 9),                # B 級：
    ("h", 3, 10, "split"), ("p", 11),              # A 級：
    ("h", 2, 12, "line"),                          # 天之滅龍魔導書的本體：超越者夏露露
    ("P", 13, 17),                                 # 外貌／屬性／技能／特殊能力／超魔專長
    ("h", 2, 18, "split"),                         # 特有法術：
    ("P", 19, 23),                                 # D/C/B/A/S 清單行
    ("h", 3, 24, "line"), ("P", 25, 36),           # 特洛伊亞 Trojan （ D+500 ）
    ("h", 3, 37, "line"), ("P", 38, 53),           # 動力 / Vernier （ D+500 ）
    ("h", 3, 54, "line"), ("P", 55, 66),           # 天空魔法?治癒（ C+1000 ）
    ("h", 3, 67, "line"), ("P", 68, 81),           # 天龍的咆哮（ C+1000 ）
    ("h", 3, 82, "line"), ("P", 83, 95),           # 手臂 Arms （ C+1000 ）
    ("h", 3, 96, "line"), ("P", 97, 108),          # 天龍的翼擊（ B+3000 ）
    ("h", 3, 109, "line"), ("P", 110, 122),        # 護 甲 Ar mour （ B+3000 ）
    ("h", 3, 123, "line"), ("P", 124, 137),        # 照破?天空穿（ A+6000 ）
]

TIANLONG_NOTES = [
    "- p8「B 級：」、p10「A 級：」原文是獨立一行、只有級別（敘述在下一段 p9／p11），故升 `###`，冒號後無內文；這與流漿手冊那種「B 級：<同段敘述>」的寫法不同，處理也不同。",
    "- p12「天之滅龍魔導書的本體：超越者夏露露」整行作 `##`，未拆成兩層（先例：唐門「D級：唐門子弟」原字面優先）。該行含一個全形冒號，屬原文標題的一部分，未計入「移除分隔冒號」。",
    "- p37「動力」與 p38「Vernier （ D+500 ）」原文分兩行，`###` 標題只取 p37，p38 留在內文首行；其餘法術的名稱與價格寫在同一行。命名格式不一致照原文。",
    "- p20「C ：天空魔法?治癒」、p22「A ：照破?天空穿」、p23「S ：」中的 `?` 疑為原文遺失字元（應為間隔號之類），p23 冒號後無內容。全部照抄、不補字、不清空行。",
    "- p109「護 甲 Ar mour （ B+3000 ）」單字之間有異常空格（Armour 被拆成 Ar mour），照抄。",
    "- 8 個特有法術依原文出現順序並列 `###`，未按 D／C／B／A 再分組：定義段本身沒有級別標題，級別只出現在 p19–p23 的清單行。清單順序與定義段順序在此頁一致（特洛伊亞→動力→治癒→咆哮→手臂→翼擊→護甲→照破），故未重排、也未另立級別標題。",
    "- 龍魔力（p3–p5）、龍脈改造擴展規則（p6）、魔術甲冑（p7–p11）三節為純敘述，段內沒有「欄位：值」行（`### B 級`／`### A 級` 是標題不是欄位），故驗證器「無欄位」計 3（rubric B 允許純敘述節）。",
]

PAGES = [
    ("資源_魔導書_生化實驗室流漿手冊", LIUJIANG, LIUJIANG_NOTES),
    ("資源_魔導書_抱朴子", BAOPUZI, BAOPUZI_NOTES),
    ("資源_魔導書_天之滅龍魔導書", TIANLONG, TIANLONG_NOTES),
]

if __name__ == "__main__":
    for name, spec, notes in PAGES:
        build(name, spec, notes)
