#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v6 切片組裝器：資源_魔導書_封印之書 / 資源_魔導書_奧術神座

原則：每個 [pN] 恰用一次、全覆蓋；正文一字不改（只移除升標題時的分隔冒號）。
"""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
IN = BASE / "in"
OUT = BASE / "out"


def load(name: str):
    text = (IN / f"{name}.txt").read_text(encoding="utf-8")
    paras: dict[int, str] = {}
    order: list[int] = []
    for line in text.splitlines():
        m = re.match(r"^\[p(\d+)\]\s*(.*)$", line)
        if m:
            n = int(m.group(1))
            if n in paras:
                raise SystemExit(f"重複段號 [p{n}]")
            paras[n] = m.group(2)
            order.append(n)
    if order != list(range(1, len(order) + 1)):
        raise SystemExit(f"段號不連續：{order[:10]}...")
    return paras, order


def build(name: str, entries: list[dict], appendix: str) -> str:
    paras, order = load(name)
    used: Counter[int] = Counter()
    out: list[str] = []
    rows: list[tuple[str | None, list[int]]] = []
    removed_colons = 0

    for e in entries:
        lvl = e.get("h")
        body = list(e.get("p", []))
        if lvl:
            src = e["from"]
            txt = paras[src]
            used[src] += 1
            if txt.endswith("："):
                txt = txt[:-1]
                removed_colons += 1
            head = "#" * lvl + " " + txt
            out.append(head)
            out.append("")
            rows.append((head, [src] + body))
        else:
            rows.append((None, body))
        for n in body:
            used[n] += 1
            out.append(paras[n])
        if body:
            out.append("")

    # 斷言：恰用一次、全覆蓋
    missing = [n for n in order if used[n] == 0]
    dup = [n for n in order if used[n] > 1]
    extra = [n for n in used if n not in paras]
    assert not missing, f"缺段：{missing}"
    assert not dup, f"重複使用：{dup}"
    assert not extra, f"不存在的段號：{extra}"
    assert sum(used.values()) == len(order)

    n_h = Counter()
    for line in out:
        m = re.match(r"^(#{1,4}) ", line)
        if m:
            n_h[len(m.group(1))] += 1

    # ---- 段號對照 ----
    tbl = ["## 段號對照", "", "| 輸出位置 | 段號 |", "|---|---|"]
    for head, pns in rows:
        if not pns:
            continue
        if head is None:
            raise SystemExit("前置段落必須掛在某個標題下")
        rng = f"[p{pns[0]}]" if len(pns) == 1 else f"[p{pns[0]}]–[p{pns[-1]}]"
        tbl.append(f"| `{head}` | {rng} |")
    tbl.append("")

    led = [
        "## 轉換記帳",
        "",
        f"- 原文段數：{len(order)}（每段恰用一次，無重複、無遺漏）",
        f"- 新增 `#`：{sum(n_h.values())} 個（h1 {n_h[1]}／h2 {n_h[2]}／h3 {n_h[3]}／h4 {n_h[4]}）",
        f"- 移除分隔冒號：{removed_colons} 個（升標題時，標題行尾的那一個「：」）",
        "- 移除之其他符號：0（未刪任何原文用字、標點、異體字、錯字；`[ ]`『』“”「」等原樣保留）",
        "- 新增之編輯文字：僅段號對照／轉換記帳／待確認三節與 Markdown 標題符號，正文無新增字句",
        "",
        "",
    ]

    return "\n".join(out).rstrip("\n") + "\n\n---\n\n" + "\n".join(tbl) + "\n" + "\n".join(led) + appendix


# =====================================================================
# 頁一：資源_魔導書_封印之書
# =====================================================================

CARD_RANGES_SEAL = [
    (25, 32), (33, 40), (41, 48), (49, 57), (58, 65), (66, 74), (75, 83),
    (84, 91), (92, 99), (100, 107), (108, 116), (117, 124), (125, 132),
    (133, 140), (141, 148), (149, 156), (157, 164), (165, 172), (173, 180),
    (181, 188), (189, 196), (197, 204), (205, 212), (213, 220), (221, 228),
    (229, 237), (238, 247), (248, 255), (256, 263), (264, 271), (272, 279),
    (280, 287), (288, 295), (296, 303), (304, 311), (312, 319), (320, 328),
    (329, 337), (338, 348),
]


def entries_seal() -> list[dict]:
    es: list[dict] = [
        {"h": 1, "from": 1, "p": [2, 3]},          # 封印之書 ＋ 前置說明
        {"h": 2, "from": 4},                         # [ 魔法甲冑 ]
        {"h": 3, "from": 5, "p": [6]},               # B 級：
        {"h": 3, "from": 7, "p": [8]},               # A 級：
        {"h": 2, "from": 9, "p": [10, 11, 12, 13, 14]},   # [ 守護者 ] 可魯貝洛斯的本體：
        {"h": 2, "from": 15, "p": list(range(16, 23))},   # [ 審判者 ] 月
        {"h": 2, "from": 23, "p": [24]},             # 特有法術 ＋ 通則
    ]
    for a, b in CARD_RANGES_SEAL:
        es.append({"h": 3, "from": a, "p": list(range(a + 1, b + 1))})
    return es


APPENDIX_SEAL = """## 待確認（spec A-6）

- **p280 名稱行多出「A+6000」**：原文為「A+6000 暗牌 THE DARK 黑桃三」，與次行「價格：A+6000」重複，疑為原文誤植（價格誤入名稱行）。依 A-1 照抄未改，`###` 標題保留原字面 `A+6000 暗牌 THE DARK 黑桃三`，供人工複核。
- **p132「召喚失之精靈」**：本牌為「矢牌 THE ARROW」，p125 標題作「矢牌」，效果卻作「失之精靈」，疑為「矢」之錯字。照抄，未改。
- **p9「[ 守護者 ] 可魯貝洛斯的本體：」與 p15「[ 審判者 ] 月**：兩者皆附完整規格（屬性／技能／物品／特殊能力），但原文未載「守護者」的召喚代價；p22 僅明言「消耗 27 點能量召喚審判者」。兩者是否為獨立兌換單位，原文未明言，故仍隸屬本頁之下（`##`），未升為獨立頁面。
- **p14「【守護者和你共享一個牌庫】」** 為單行規則，無標題、無後續說明，依從屬留在「守護者」內文，未另造標題。
- **p24「沒有特殊說明，都是標準動作。所有精靈，一場景只能召喚一次。」** 為「特有法術」之通則。p55（劍牌）、p72（盾牌）、p81（力牌）、p114（鬥牌）另標「動作：迅捷動作」，與通則並存，照抄未整合。
- **p48 跳牌效果句尾「3 點 DP ，持續一個場景。」** 與前句「增加等同於你威力值的 DP 加值」語意重疊，疑為原文殘句。照抄，未刪。
- **p237「增幅：」與 p246／p247「注：」** 為所屬牌的附屬規則，留在該牌內文（段落），未升 `####`。
- **p17／p19 以「，」代替「：」**（「屬性，力量 36 …」「特殊，白刃 15」），非分隔冒號，原樣保留，未改為欄位。
- **p320「冰天雪地黑桃 Q」、p280「A+6000 暗牌…」** 之命名格式與其餘牌（「X牌 THE XXX 花色點數」）不一致，屬原文資料差異，`###` 各自照原字面，未統一命名（參 spec C 案例批 #10）。
"""


# =====================================================================
# 頁二：資源_魔導書_奧術神座
# =====================================================================

CARD_RANGES_ARCANA = [
    (45, 64), (65, 79), (80, 99), (100, 112), (113, 128),
    (129, 142), (143, 160), (161, 175), (176, 198), (199, 221),
]


def entries_arcana() -> list[dict]:
    es: list[dict] = [
        {"h": 1, "from": 1, "p": list(range(2, 9))},      # 奧術神座 ＋ 前置（本質／專業／描述／特殊）
        {"h": 2, "from": 9, "p": [10, 11]},               # D級：
        {"h": 2, "from": 12, "p": [13, 14]},              # C級：
        {"h": 2, "from": 15, "p": [16, 17]},              # B級：
        {"h": 2, "from": 18, "p": [19, 20]},              # A級：
        {"h": 2, "from": 21},                             # 超魔專長：
        {"h": 3, "from": 22},                             # 一階超魔專長：
        {"h": 4, "from": 23, "p": list(range(24, 28))},   # 波與粒的二象性
        {"h": 3, "from": 28},                             # 三階超魔專長：
        {"h": 4, "from": 29, "p": list(range(30, 39))},   # 不確定之手
        {"h": 2, "from": 39, "p": list(range(40, 45))},   # 專有法術：＋各級清單
    ]
    for a, b in CARD_RANGES_ARCANA:
        es.append({"h": 3, "from": a, "p": list(range(a + 1, b + 1))})
    return es


APPENDIX_ARCANA = """## 待確認（spec A-6）

- **p10／p13／p16／p19「描述：“…」只有前引號，未閉合**（D 級 p10 作「描述：“這個階段你還處於“知其然不知其所以然”的狀態。」）。照抄，未補引號。
- **p154「路西恩?伊文斯」** 以半形 `?` 夾在譯名中間（p155 同），疑為「·」之轉檔遺失。照抄，未改。
- **p191「簡單的說，，質量就是能量」** 連續兩個逗號，疑為原文誤植。照抄，未改。
- **p217「“這個魔法太變態了！」** 缺下引號且無收尾，p218 接「By-某條觀看到這道法術初見殺的三階傳奇雜魚」。照抄，未補。
- **p27「該超魔專長可用以滿足購買二階超魔專長的前提」**，但本頁僅列「一階超魔專長」與「三階超魔專長」，未載二階。是否另有二階專長未收入本頁，原文未明言 → 待確認。
- **p30 不確定之手「前提：需求S級《奧術神座》魔導書」** 而「價格：B+2000」，前提支線高於價格支線，是否為原文設計（高階專長低價）無法自本頁判定。照抄，未改。
- **p40–p44 各級專有法術清單**（「D級：蝙蝠的尖叫，教授的共鳴之手」等五行）與其後十個 `###` 法術同名重複。清單本身為原文所有，非本魚新增，故保留；`###` 為編輯標題。依 spec C 案例批「同名條目可以並存」，未刪清單。
- **p22／p28「一階超魔專長：」「三階超魔專長：」** 為專長的分階群組，`###` 之下各專長再降 `####`（共 4 層，未超過 B-4 上限）。
- **p91「描述：」之後緊接 p92 論文名、p93–p96 引文與敘述、p97 效果**，中間無標題；p187「描述：」後同理（p188–p197）。皆留在所屬法術內文，未硬造標題。
- **p99／p128／p160 等「研發：」「該效果持續時間…」「施展本法術所需的材料…」** 屬所屬法術之附屬段落，留內文，未升 `####`。
"""


def main():
    a = build("資源_魔導書_封印之書", entries_seal(), APPENDIX_SEAL)
    (OUT / "資源_魔導書_封印之書.md").write_text(a, encoding="utf-8")
    b = build("資源_魔導書_奧術神座", entries_arcana(), APPENDIX_ARCANA)
    (OUT / "資源_魔導書_奧術神座.md").write_text(b, encoding="utf-8")
    print("OK 封印之書", len(a), "bytes")
    print("OK 奧術神座", len(b), "bytes")


if __name__ == "__main__":
    main()
