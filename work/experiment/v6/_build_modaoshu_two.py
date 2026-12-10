#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v6 施作：魔導書 2 頁（阿爾特水晶／荷布的魔法作戰筆記）

以原文段落切片組裝，斷言每個 [pN] 恰用一次、全覆蓋、且維持原順序。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent


def load(name: str) -> dict[int, str]:
    t = (BASE / "in" / f"{name}.txt").read_text(encoding="utf-8")
    paras: dict[int, str] = {}
    for line in t.splitlines():
        m = re.match(r"^\[p(\d+)\] ?(.*)$", line)
        if m:
            paras[int(m.group(1))] = m.group(2)
    return paras


# ---- 規格 DSL -------------------------------------------------------------
# ("H", lvl, p)  首個「：」前升標題，其後為內容（內容接續成欄位區塊）
# ("HK", lvl, p) 整行升標題（僅去行尾「：」），保留原字面（如「名稱：X」）
# ("F", p)      欄位／條列行，逐行黏接
# ("P", p)      敘述段落，獨立成段
def H(lvl, p):
    return ("H", lvl, p)


def HK(lvl, p):
    return ("HK", lvl, p)


def Frange(a, b=None):
    if b is None:
        return [("F", a)]
    return [("F", n) for n in range(a, b + 1)]


def Prange(a, b=None):
    if b is None:
        return [("P", a)]
    return [("P", n) for n in range(a, b + 1)]


def S(*parts):
    out = []
    for x in parts:
        out.extend(x if isinstance(x, list) else [x])
    return out


# ---- 頁一：阿爾特水晶 ------------------------------------------------------
S1 = S(
    H(1, 1),
    Frange(2, 3),
    Prange(4, 15),
    Frange(16, 17),
    H(2, 18), H(2, 19),          # 水晶契約、靈魂抽取（頁級特性，各有獨立說明）
    H(2, 21),                     # 魔術甲冑
    Prange(20),                   # p20 為購買／升級時不得放棄魔術甲冑的限制，置於本節之首
    H(3, 22), H(3, 23),
    H(2, 24),                     # 阿爾特水晶的 本體
    H(2, 25),
    H(3, 26), Prange(27, 29),
    H(3, 30),
    H(3, 31), Frange(32, 34),
    H(3, 35), Frange(36, 40),
    H(2, 41), Frange(42, 45),
    H(2, 46), Prange(47),
    H(3, 48), Prange(49),
    H(4, 50), Frange(51, 54),
    H(4, 55), Frange(56, 59),
    H(4, 60), Frange(61, 64),
    H(4, 65), Frange(66, 69),
    H(3, 70), Frange(71, 82),
    H(3, 83), Frange(84, 95),
    H(3, 96), Frange(97, 108),
    H(3, 109), Frange(110, 120),
    H(3, 121), Frange(122, 132),
    H(2, 133),
    H(3, 134), Frange(135, 146),
    Frange(147),
    H(4, 148), Frange(149),
    H(4, 150), Frange(151),
    H(4, 152), Frange(153),
    H(3, 154), Frange(155, 166),
    Frange(167),
    H(4, 168), Frange(169),
    H(4, 170), Frange(171),
    H(4, 172), Frange(173),
    H(3, 174), Frange(175, 186),
    Frange(187),
    H(4, 188), Frange(189),
    H(4, 190), Frange(191),
    H(4, 192), Frange(193),
    H(3, 194), Frange(195, 206),
    Frange(207),
    H(4, 208), Frange(209),
    H(4, 210), Frange(211),
    H(4, 212), Frange(213),
    H(3, 214), Frange(215, 226),
    Frange(227),
    H(4, 228), Frange(229, 230),
    H(4, 231), Frange(232, 233),
    H(4, 234), Frange(235, 236),
    H(3, 237), Frange(238, 251),
    H(2, 252),
    Prange(253),
    H(3, 254), Frange(255, 266),
    H(3, 267), Frange(268, 280),
    H(3, 281), Frange(282, 293),
)

# ---- 頁二：荷布的魔法作戰筆記 ----------------------------------------------
S2 = S(
    H(1, 1),
    Prange(2),
    H(2, 3), Prange(4, 5),        # 規則
    H(2, 6),                      # 知識體系
    H(2, 7),                      # 魔術甲冑
    H(3, 8), Prange(9),
    H(3, 10), Prange(11),
    Frange(12, 15),               # D/C/B/A 級法術索引（原文頁級清單）
    HK(2, 16), Frange(17, 26), Prange(27), Frange(28, 30),
    HK(2, 31), Frange(32, 41), Prange(42), Frange(43, 44),
    HK(2, 45), Frange(46, 56), Prange(57, 59), Frange(60, 61),
    H(2, 62), Frange(63, 73), Prange(74), Frange(75, 76),
    HK(2, 77), Frange(78, 88), Prange(89, 91), Frange(92, 94),
    HK(2, 95), Frange(96, 106), Prange(107, 109), Frange(110, 112),
    H(2, 113), Frange(114, 124), Prange(125),
    H(2, 126), Frange(127, 138),
    H(2, 139), Frange(140, 151), Prange(152, 154), Frange(155),
    H(2, 156), Frange(157, 167), Prange(168, 173), Frange(174, 175),
    H(2, 176), Frange(177, 187), Prange(188), Frange(189, 194),
    Prange(195), Frange(196, 197),
    H(2, 198), Frange(199, 209), Prange(210, 215),
)

FULLWIDTH = "："


def build(spec, paras):
    """回傳 (blocks, ledger)：blocks 為 (kind, lines) 串列。"""
    items = []          # 展開後：("head", lvl, text) / ("line", text) / ("para", text)
    ledger = {"head": 0, "colon": 0, "space": 0, "levels": {}}

    for it in spec:
        kind = it[0]
        if kind in ("H", "HK"):
            lvl, pnum = it[1], it[2]
            text = paras[pnum]
            if kind == "H":
                if FULLWIDTH in text:
                    head, _, tail = text.partition(FULLWIDTH)
                    ledger["colon"] += 1
                    head_raw = head
                    tail_raw = tail
                    head = head.rstrip()
                    tail = tail.lstrip()
                    ledger["space"] += len(head_raw) - len(head) + len(tail_raw) - len(tail)
                    items.append(("head", lvl, head))
                    if tail:
                        items.append(("line", tail))
                else:
                    items.append(("head", lvl, text.rstrip()))
            else:  # HK
                t = text
                if t.endswith(FULLWIDTH):
                    t = t[:-1]
                    ledger["colon"] += 1
                items.append(("head", lvl, t.rstrip()))
            ledger["head"] += 1
            ledger["levels"][lvl] = ledger["levels"].get(lvl, 0) + 1
        elif kind == "F":
            items.append(("line", paras[it[1]]))
        elif kind == "P":
            items.append(("para", paras[it[1]]))
        else:
            raise ValueError(kind)

    blocks = []
    for kind, *rest in items:
        if kind == "head":
            blocks.append(["head", ["#" * rest[0] + " " + rest[1]]])
        elif kind == "line":
            if blocks and blocks[-1][0] == "field":
                blocks[-1][1].append(rest[0])
            else:
                blocks.append(["field", [rest[0]]])
        else:
            blocks.append(["para", [rest[0]]])
    return blocks, ledger


def render(blocks):
    return "\n\n".join("\n".join(b[1]) for b in blocks) + "\n"


def make_map(spec, paras):
    """依規格產出段號對照列：標題對自己那段，其餘收斂為區間。"""
    rows = []
    pending = []

    def flush():
        nonlocal pending
        if not pending:
            return
        if len(pending) == 1:
            span = f"p{pending[0]}"
        else:
            span = f"p{pending[0]}–p{pending[-1]}"
        rows.append(("（條目內容）", span))
        pending = []

    for it in spec:
        if it[0] in ("H", "HK"):
            flush()
            pnum = it[2]
            text = paras[pnum]
            if it[0] == "H" and FULLWIDTH in text:
                label = text.partition(FULLWIDTH)[0].rstrip()
            else:
                label = text[:-1] if text.endswith(FULLWIDTH) else text
            rows.append(("#" * it[1] + " " + label, f"p{pnum}"))
        else:
            pending.append(it[1])
    flush()
    return rows


def emit(name, spec, footer, order_exc=()):
    paras = load(name)
    total = max(paras)
    used = [it[2] if it[0] in ("H", "HK") else it[1] for it in spec]
    assert len(used) == len(set(used)), "有段落重複使用"
    assert set(used) == set(range(1, total + 1)), (
        f"未全覆蓋：缺 {sorted(set(range(1, total + 1)) - set(used))} "
        f"多 {sorted(set(used) - set(range(1, total + 1)))}"
    )
    moved = [p for p in used if p in order_exc]
    rest = [p for p in used if p not in order_exc]
    assert rest == sorted(rest), "段落順序被更動（僅允許已宣告的移動段）"
    assert sorted(moved) == sorted(order_exc), "宣告的移動段未出現"
    assert len(used) == total, f"段落數不符：{len(used)} vs {total}"

    blocks, ledger = build(spec, paras)
    body = render(blocks)

    rows = make_map(spec, paras)
    # 段號對照自身也要覆蓋全部段落
    mapped = []
    for _, span in rows:
        if span.startswith("p"):
            a = int(span.split("–p")[0][1:])
            b = int(span.split("–p")[1]) if "–p" in span else a
            mapped.extend(range(a, b + 1))
    assert sorted(mapped) == list(range(1, total + 1)), "段號對照未完整覆蓋"

    h2 = ledger["levels"].get(2, 0)
    h3 = ledger["levels"].get(3, 0)
    h4 = ledger["levels"].get(4, 0)

    out = body + "\n---\n\n## 段號對照\n\n| 輸出位置 | 原文段號 |\n|---|---|\n"
    out += "\n".join(f"| {label} | {span} |" for label, span in rows)
    out += "\n\n" + footer.format(head=ledger["head"], colon=ledger["colon"],
                                  space=ledger["space"], h2=h2, h3=h3, h4=h4,
                                  total=total)
    (BASE / "out" / f"{name}.md").write_text(out, encoding="utf-8", newline="\n")
    print(f"{name}: 段 {total}｜標題 {ledger['head']}（##{h2} ###{h3} ####{h4}）"
          f"｜移除冒號 {ledger['colon']}｜行內空白 {ledger['space']}")


FOOT1 = """## 轉換記帳

| 項目 | 數量 |
|---|---|
| 原文段數 | {total} |
| 段號對照覆蓋 | {total}／{total} |
| 升為標題（新增 `#` 標記） | {head}（`##` {h2}、`###` {h3}、`####` {h4}） |
| 移除結構分隔冒號「：」 | {colon} |
| 標題與內容分行時移除的行內空白 | {space} |
| 段落位置調整（文字未改） | p20 一段（移至 `## 魔術甲冑` 之首） |
| 移除原文文字 | 0 |

## 待確認

1. **p20 位置**：原文「同時，阿爾特水晶在購買和升級時，你無法在B級，A級時放棄魔術甲冑。」排在「靈魂抽取」段之後、「魔術甲冑：」標題之前。其內容是購買／升級時不得放棄魔術甲冑的限制，不屬於靈魂抽取，故置於 `## 魔術甲冑` 之首；僅調整位置，文字一字未改，並見段號對照（p21 標題、p20 內容）。
2. p24 原文以單一段落連寫「阿爾特水晶的 本體：Military Operation Organization/Guildance Logistics Expert　外貌：…屬性：…技能：…特殊：…特殊能力：…超魔技巧：…」，未拆為獨立欄位，全段照原文保留在 `## 阿爾特水晶的 本體` 之下（僅移除升標題處的 1 個冒號）。
3. p22「B級 ： 紅色的全身收腰披風…」原文「B級」與內容之間有全角冒號及空格，升為 `### B級` 時移除該冒號與行內空白（已記帳）。
4. p172「終級壁障」、p192「終級防護」用「終級」，p234 作「終極閃避」，原文用字不一，照抄未統一。
5. p210 與 p212 皆作「高級康復」（前者標為升至 B 級、後者標為升至 A 級），疑原文誤植，兩處同名條目並存，照抄（依案例批共性結論：同名條目可並存）。
6. p231「高級閃避：升級至A級時」用「升級」而非「升階」，照抄。
7. p31「魔力效率：」帶冒號，p35「威力」不帶冒號，兩者同為 `###`，原文形式不一致，未統一。
8. p133「防禦系魔法」、p252「特殊魔法」原文無冒號；p253 內文稱「特殊系魔法大多爲…」，與標題「特殊魔法」不一致，照抄。
9. p237「自動復生」位於原文「防禦系魔法」（p133–p251）範圍內，但性質為復活法術、且 p42–p45 法術列表將其列於 A 級；原文未另立分類，故依原位置置於 `## 防禦系魔法` 之下，未另升 `##`。
10. p42–p45 法術列表含「初級康復」（p194 有完整條目），但 p147–p153 的「初級治癒」升階鏈與 p214「初級迴避」皆未列入該列表，原文如此，照抄。
11. p14「其中一個就是是朱雀領盧布盧姆」有「就是是」疊字；p42 起法術名用「○○」圓圈符號，皆照抄。
12. p71「【關鍵字：火/水/光】」的屬性與 p47「購買時需選擇一個前綴（火焰/凍結/閃電）」的選項不完全對應，原文如此，照抄並列待確認。
"""

FOOT2 = """## 轉換記帳

| 項目 | 數量 |
|---|---|
| 原文段數 | {total} |
| 段號對照覆蓋 | {total}／{total} |
| 升為標題（新增 `#` 標記） | {head}（`##` {h2}、`###` {h3}、`####` {h4}） |
| 移除結構分隔冒號「：」 | {colon} |
| 標題與內容分行時移除的行內空白 | {space} |
| 移除原文文字 | 0 |

## 待確認

1. 5 個法術（火焰咒文 美拉、冰凍咒文 夏達、冰凍咒文 夏達可、閃熱咒文 吉拉、爆裂咒文 伊歐）原文以「名稱：X」開頭，其餘 7 個法術僅有法術名而無「名稱：」前綴。為避免刪字，「名稱：」隨原字面保留在標題內，未統一命名（依案例批第 10 項：命名差異多為資料差異）。
2. p6「何布的魔法筆記中記錄了…」作「何布」，頁名與 p2 作「荷布」，原文用字不一，照抄。
3. p14「封咒咒文 馬荷頓」與 p156「封咒咒文 瑪荷頓」用字不同（馬／瑪），照抄；另 p76 進化為「咒文 魯卡南」與原「弱化咒文 魯卡尼」名稱不同，p44 進化為「冰凍咒文 夏達可」而 p45 另有完整「冰凍咒文 夏達可」條目，皆照抄。
4. p12–p15 的「D 級法術／C 級法術／B 級法術／A 級法術」四行是原文頁級索引，原文未給予群組標題；為避免新增原文所無字元，未另立 `##`，依原位置置於 `## 魔術甲冑` 之後、第一個法術之前。
5. p169 段落將「三、」接在「二、」段落末尾（未獨立成行），未拆為獨立條目，照抄。
6. p63「專業：生命、、變化」有連續頓號，照抄。
7. p189–p194、p196–p197 原文以「* 」開頭的條列，保留原符號與行首結構。
8. p2「作爲龍之謎世界最有傳奇色彩的魔法師之一」中的「龍之謎」為原文用語，照抄未改。
9. p4「這是一本由羊皮紙精製成的書藉」、p5「較好辯認的字跡」「書藉的內文」等用字（藉／辯）照抄。
"""

if __name__ == "__main__":
    emit("資源_魔導書_阿爾特水晶-ALTOCRYSTARIUM", S1, FOOT1, order_exc=(20,))
    emit("資源_魔導書_荷布的魔法作戰筆記", S2, FOOT2)
