#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""組裝 4 頁魔導書（總綱／劍魔／影靈衣／槍火之章）產出。

一字不改：所有內文皆由 in/<頁名>.txt 的 [pN] 切片直接取得；
唯一的字元轉換是「升標題時移除的標籤分隔冒號」，另外的編輯部新增只有 `#` 頁名。
斷言：每個 pN 恰用一次、全段覆蓋、層級不跳階、字元守恆（缺失 0）。
"""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

BASE = Path(r"D:\Codex\UHTRPG rulebook\work\experiment\v6")
OUT = BASE / "out"
STRIP = re.compile(r"[#>*`|\-—–―－=：:\s]")


def norm(t: str) -> Counter:
    return Counter(STRIP.sub("", t))


def src_body(name: str) -> str:
    t = (BASE / "in" / f"{name}.txt").read_text(encoding="utf-8")
    t = re.sub(r"(?m)^\[p\d+\]\s*", "", t)
    t = re.sub(r"(?m)^#.*$", "", t)
    return t


def load(name: str) -> dict[int, str]:
    t = (BASE / "in" / f"{name}.txt").read_text(encoding="utf-8")
    paras: dict[int, str] = {}
    for line in t.splitlines():
        m = re.match(r"^\[p(\d+)\]\s?(.*)$", line)
        if m:
            paras[int(m.group(1))] = m.group(2)
    return paras


def fmt_pns(pns: list[int]) -> str:
    if not pns:
        return "—"
    runs, cur = [], [pns[0]]
    for a, b in zip(pns, pns[1:]):
        if b == a + 1:
            cur.append(b)
        else:
            runs.append(cur)
            cur = [b]
    runs.append(cur)
    out = []
    for r in runs:
        out.append(f"p{r[0]}" if len(r) == 1 else f"p{r[0]}–p{r[-1]}")
    return "、".join(out)


# ---------------------------------------------------------------- spec helper
def T(name: str):
    return ("TEDIT", name)


def H(lv: int, p: int, mode: str = "split"):
    return ("H", lv, p, mode)


def F(p: int):
    return ("F", p)


def FR(a: int, b: int):
    return ("FR", a, b)


def P(*pns: int):
    return ("P", list(pns))


def L(*pns: int):
    """逐行清單：段與段之間只換行、不空行（原文為列舉行時使用）"""
    return ("L", list(pns))


def R(label: str):
    """段號對照表的分列：下一個內容區塊另起一列（不併入上一個標題的列）"""
    return ("R", label)


def build(name: str, spec: list[tuple]) -> dict:
    paras = load(name)
    n = len(paras)
    assert sorted(paras) == list(range(1, n + 1)), f"{name}：原文段號不連續"

    used: list[int] = []
    blocks: list[tuple[str, str, list[int]]] = []   # (kind, text, pns)
    rows: list[list] = []                            # [label, pns]
    hpath: dict[int, str] = {}
    heads = {1: 0, 2: 0, 3: 0, 4: 0}
    levels: list[int] = []
    conv = 0
    pending: list[str | None] = [None]

    def path_label(extra: str | None = None) -> str:
        parts = [hpath[k] for k in sorted(hpath)]
        if extra:
            parts.append(extra)
        return "／".join(parts)

    def add_row_pns(pns: list[int]) -> None:
        if pending[0] is not None:
            rows.append([path_label(pending[0]), list(pns)])
            pending[0] = None
            return
        if not rows or rows[-1][0] == "（頁名）":
            rows.append(["（頁首）", list(pns)])
            return
        rows[-1][1].extend(pns)

    for b in spec:
        kind = b[0]

        if kind == "R":
            pending[0] = b[1]
            continue

        if kind == "TEDIT":                      # 頁名 → #（編輯部新增）
            text = b[1]
            hpath = {1: text}
            heads[1] += 1
            levels.append(1)
            blocks.append(("H", f"# {text}", []))
            rows.append(["（頁名）", []])

        elif kind == "H":                        # 標題
            _, lv, p, mode = b
            text = paras[p]
            used.append(p)
            if mode == "split":
                assert "：" in text, f"{name} p{p} 無全形冒號可分"
                left, right = text.split("：", 1)
                conv += 1
            elif mode == "whole":
                left, right = text, ""
            else:
                raise AssertionError(mode)
            assert left.strip(), f"{name} p{p} 標題為空"
            for k in [k for k in hpath if k >= lv]:
                del hpath[k]
            hpath[lv] = left
            heads[lv] += 1
            levels.append(lv)
            block = "#" * lv + " " + left + (("\n\n" + right) if right else "")
            blocks.append(("H", block, [p]))
            rows.append([path_label(), [p]])
            pending[0] = None

        elif kind in ("F", "FR"):                # 欄位行（原樣，冒號保留）
            if kind == "F":
                ps = [b[1]]
            else:
                ps = list(range(b[1], b[2] + 1))
            used.extend(ps)
            text = "\n".join(paras[p] for p in ps)
            blocks.append(("F", text, ps))
            add_row_pns(ps)

        elif kind in ("P", "L"):                 # 敘述段落／逐行清單
            ps = b[1]
            used.extend(ps)
            sep = "\n" if kind == "L" else "\n\n"
            text = sep.join(paras[p] for p in ps)
            blocks.append((kind, text, ps))
            add_row_pns(ps)

        else:
            raise AssertionError(kind)

    # 斷言：每個 pN 恰用一次、覆蓋全部段號
    dup = [p for p, c in Counter(used).items() if c > 1]
    assert not dup, f"{name}：段號重複使用 {sorted(dup)}"
    cover = sorted(set(range(1, n + 1)) - set(used))
    assert not cover, f"{name}：段號未覆蓋，缺 {cover}"

    # 斷言：層級不跳階
    prev = 0
    for lv in levels:
        assert lv <= prev + 1, f"{name}：標題跳階（{prev}→{lv}）"
        prev = lv

    # 組裝內文：F 與 F 之間單換行，其餘空行
    parts: list[str] = []
    prev_kind = None
    for k, text, _ in blocks:
        if parts:
            parts.append("\n" if (k == "F" and prev_kind == "F") else "\n\n")
        parts.append(text)
        prev_kind = k
    body = "".join(parts)

    return {"body": body, "rows": rows, "n": n, "conv": conv, "heads": heads}


def render(res: dict, notes: str, balance_note: str) -> str:
    table = ["| 輸出位置 | 原文段號 |", "|---|---|"]
    for label, pns in res["rows"]:
        table.append(f"| {label} | {fmt_pns(pns)} |")
    h = res["heads"]
    return (
        res["body"]
        + "\n\n---\n\n## 段號對照\n\n"
        + "\n".join(table)
        + "\n\n## 轉換記帳\n\n"
        + f"- 移除分隔冒號（升標題）：{res['conv']} 個\n"
        + f"- 新增標題：`#` ×{h[1]}、`##` ×{h[2]}、`###` ×{h[3]}、`####` ×{h[4]}\n"
        + f"- {balance_note}\n"
        + "- 其餘字元（含異體字、錯字）皆原樣保留\n\n"
        + "## 待確認\n\n"
        + notes.strip()
        + "\n"
    )


# ================================================================ 各頁結構
PAGES: dict[str, dict] = {}

# ---------------------------------------------------------------- 魔導書總綱（59）
PAGES["資源_魔導書_魔導書總綱"] = {
    "spec": [
        T("魔導書總綱"),
        H(2, 1, "whole"),                       # 不同的魔導書
        P(2),
        H(3, 3), P(4),                          # 瘋狂的描繪
        H(3, 5), P(6),                          # 真理的記錄
        H(3, 7), P(8),                          # 技巧的延伸
        H(2, 9, "whole"),                       # 魔導書系統
        P(10),
        H(3, 11, "whole"),                      # D 級： D+1000
        F(12), F(13), F(14), F(15),
        H(4, 16),                               # 基本加成
        H(4, 17),                               # 法術記錄
        H(4, 18),                               # 物品本質
        H(4, 19),                               # 認主
        H(4, 20),                               # 施法者
        H(4, 21),                               # 獨佔
        H(3, 22, "whole"),                      # C 級： C+2000
        F(23), F(24), F(25),
        H(4, 26),                               # 基本加成
        H(4, 27),                               # 法術記錄
        H(3, 28, "whole"),                      # B 級： B+4000
        F(29), F(30), F(31),
        H(4, 32),                               # 基本加成
        H(4, 33), P(34),                        # 魔術甲冑
        H(3, 35, "whole"),                      # A 級： A+8000
        F(36), F(37), F(38),
        H(4, 39),                               # 基本加成
        H(4, 40),                               # 提升 - 魔術甲冑
        H(4, 41),                               # 書魔使
        H(3, 42, "whole"),                      # S 級： S+16000
        F(43), F(44), F(45),
        H(4, 46),                               # 基本加成
        R("（特性條文）"),
        F(47),                                  # 鬼械神：對於沒有寫明…
        H(4, 48, "whole"),                      # 鬼械神（能力規格區塊）
        P(49), P(50), P(51), P(52), P(53), P(54), P(55), P(56), P(57), P(58),
        H(2, 59),                               # 請注意
    ],
    "notes": """- 本頁是魔導書的**共通規則頁**，不是單一可購買資源：`##` 是規則區塊（「不同的魔導書」「魔導書系統」「請注意」），D–S 五階是「魔導書系統」內的同一本魔導書的升級階梯（`###`），各階中有獨立說明的特性再降一層（`####`）。依據是 p10「你從主神空間買到的魔法書都各自不同，你只能擁有一本魔法書」與 p59「魔導書必須花費分數和支線購買」——階級不是五個獨立兌換單位，故 `##` 數（3）不等於階級數（5）。
- `#` 頁名「魔導書總綱」是編輯部新增的標題行：原文全頁沒有頁標題（首段即「不同的魔導書」），故字元多重集多出 5（頁名 5 字各多計 1 次，見轉換記帳）。正文本身一字未改、未增、未刪。
- p47「鬼械神：對於沒有寫明特殊能力的魔導書，可以視爲 S 級能力是鬼械神。」與 p48「鬼械神」同名。p47 屬特性列表中的定義句，保留為欄位行（冒號保留、未拆）；p48 才是鬼械神的能力規格區塊，升為 `#### 鬼械神`。兩處同名並存，未合併也未改名。
- p59「請注意：…」是適用於所有魔導書的通用規則，原文置於頁尾；維持原位置但另立頂層 `## 請注意`，避免被誤讀為 S 級專屬。
- 各階的欄位次序照原文（D 級「描述」在「基本加成」之前），未調整為統一欄序。
- 「不同的魔導書」三類（瘋狂的描繪／真理的記錄／技巧的延伸）原文以「名稱：」引出並各帶一段說明，故升 `###` 並移除分隔冒號。""",
}

# ---------------------------------------------------------------- 劍魔魔導書（56）
PAGES["資源_魔導書_劍魔魔導書"] = {
    "spec": [
        T("劍魔魔導書"),
        H(2, 1, "whole"),                       # 魔劍士――特殊魔導書
        P(2), P(3), P(4), P(5), P(6), P(7), P(8), P(9),
        H(3, 10, "whole"),                      # D 級劍魔
        H(4, 11),                               # 劍魔：
        H(3, 12, "whole"),                      # C 級劍魔
        P(13), P(14), P(15),
        H(3, 16, "whole"),                      # B 級劍魔
        H(4, 17),                               # 劍魔：
        H(3, 18, "whole"),                      # A 級劍魔
        H(4, 19),                               # 劍魔：
        H(4, 20),                               # 劍之精靈：
        H(2, 21, "whole"),                      # 劍魔法術書
        P(22),
        L(23, 24, 25, 26),                      # 法術分級列表
        P(27),
        H(3, 28, "whole"),                      # 魔力爆發： D+500
        P(29), P(30), P(31), P(32),
        H(3, 33, "whole"),                      # 劍之精靈： DD+1000
        P(34),
        H(3, 35),                               # 飛劍之舞：
        F(36), F(37), F(38), P(39),
        H(3, 40, "whole"),                      # 劍靈罩
        F(41), F(42), F(43), P(44),
        H(3, 45, "whole"),                      # 大地之劍
        F(46), F(47), F(48), P(49),
        H(3, 50, "whole"),                      # 流星雨
        F(51), F(52), F(53), F(54), P(55), P(56),
    ],
    "notes": """- p1「魔劍士――特殊魔導書」是原文的頁內標題（資源自稱），作 `##`；其下 p2–p9 為本資源的共通規則（劍魔與劍士互斥、施法需配同等級以上的劍、屬性改敏捷／技能改白刃、B 級後只能選本法術、不提供魔術甲冑改為每級附贈特性、無法升至 S 級、魔力池以白刃計算），依 spec-b B-1 整批留在第一個階級之前，未拆散到各階。
- D／C／B／A 級劍魔為同一資源的階梯（`###`）；階級下有獨立說明的特性（「劍魔：」「劍之精靈：」）升 `####`。C 級（p13–p15）原文沒有特性標籤，三段純敘述，作段落。
- p28「魔力爆發： D+500」、p33「劍之精靈： DD+1000」的名稱與價格同在一行，依案例二「原字面優先」整行作 `###`，未拆成「名稱」＋「價格」兩個標題（標題因此含冒號與價格）。
- 「劍魔」在 D／B／A 級各出現一次（p11、p17、p19），依案例批「同名條目可以並存」各自獨立為 `####`，未合併、未改名；A 級另有 p20「劍之精靈：」，與 C 級法術同名「劍之精靈」（p24、p33），亦各自並存。
- p27「DC 兩級法術參考核心」語意不明：可能指 D、C 兩級法術的規格「參考核心（規則書）」，但後續 B／A 級法術同樣附有完整詳述，故未升為標題，保留為段落。若實指 D／C 兩級另見核心書，則「魔力爆發」「劍之精靈」兩段即為其差異條文——此判斷需人工確認。
- p23「D ：魔力爆發」、p24「C ：劍之精靈」、p25「B: 飛劍之舞，劍靈罩」（半角冒號）、p26「A: 大地之劍，流星雨」為法術分級列表，四行皆保留為段落；全形／半角冒號與空白混用係原文如此，未統一。
- 飛劍之舞、劍靈罩、大地之劍、流星雨原文**無價格行**（僅魔力爆發、劍之精靈有），照原文缺，未補。""",
}

# ---------------------------------------------------------------- 影靈衣魔導書（202）
PAGES["資源_魔導書_影靈衣魔導書"] = {
    "spec": [
        T("影靈衣魔導書"),
        P(1),                                   # 影靈衣之書（原書名行）
        H(2, 2, "whole"),                       # 書魔使
        FR(3, 7),
        P(8), P(9), P(10), P(11), P(12),
        H(2, 13, "whole"),                      # 影靈衣
        P(14), P(15),
        H(2, 16),                               # 魔術甲冑：
        H(3, 17, "whole"),                      # B 級： 魔術甲冑
        FR(18, 24),
        H(3, 25, "whole"),                      # A 級：魔術甲冑
        FR(26, 33),
        H(3, 34, "whole"),                      # S 級：鬼械神
        P(35),
        H(4, 36),                               # 影靈無雙：
        H(2, 37),                               # 法術列表：
        L(38, 39, 40, 41),
        H(3, 42, "whole"),                      # 輝劍鳥之影靈衣
        FR(43, 55),
        H(3, 56, "whole"),                      # 尤尼科之影靈衣
        FR(57, 68),
        H(4, 69, "whole"),                      # 尤尼科之槍
        FR(70, 75),
        H(3, 76, "whole"),                      # 災亡蟲之影靈衣
        FR(77, 88),
        H(4, 89, "whole"),                      # 災亡蟲之爪
        FR(90, 94),
        H(3, 95, "whole"),                      # 光槍龍之影靈衣
        FR(96, 106),
        H(4, 107, "whole"),                     # 光槍龍之劍
        FR(108, 113),
        H(3, 114, "whole"),                     # 天槍龍之影靈衣
        FR(115, 126),
        H(4, 127, "whole"),                     # 天槍龍之杖
        FR(128, 134),
        P(135), P(136), P(137), P(138), P(139),
        H(3, 140, "whole"),                     # 瓦爾基魯斯之影靈衣
        FR(141, 152),
        H(4, 153, "whole"),                     # 瓦爾基魯斯之斧
        FR(154, 159),
        H(3, 160, "whole"),                     # 三叉龍之影靈衣
        FR(161, 172),
        H(4, 173, "whole"),                     # 三叉龍之劍
        FR(174, 179),
        H(3, 180, "whole"),                     # 決戰兵器之影靈衣
        FR(181, 192),
        H(4, 193, "whole"),                     # 決戰兵器之炮
        FR(194, 200),
        P(201), P(202),
    ],
    "notes": """- p1「影靈衣之書」是原文書名行，緊接在 `#` 之下照抄保留（比照 A-3「原文另有頁名一行者照抄不刪」），未升為標題、未刪。
- p2「書魔使」為本書具現化的書魔使規格（外貌／屬性／技能／特殊能力／超魔技巧），與總綱 A 級的特性「書魔使」同名，但這裡是本頁獨立條目，故 `##`。
- p16「魔術甲冑：」是區塊標題，其下 B 級（p17）、A 級（p25）、S 級（p34「S 級：鬼械神」）三階同屬這件甲冑——p35 明言「這實際上是你魔術甲冑的升級版」，故 S 級掛在 `## 魔術甲冑` 之下，未獨立成 `##`。
- 各影靈衣的「額外裝備：」（單獨一行、無值）＋下一行物品名（p68→p69 尤尼科之槍、p88→p89 災亡蟲之爪、p106→p107 光槍龍之劍、p126→p127 天槍龍之杖、p152→p153 瓦爾基魯斯之斧、p172→p173 三叉龍之劍、p192→p193 決戰兵器之炮）雖有完整武器規格，但屬該影靈衣附贈的裝備，依案例一／案例二處理為 `####`，未升為 `##`。
- 唯一的例外是輝劍鳥之影靈衣（p54）：其武器寫在同一行「額外裝備：輝劍鳥之刃，魔幻本質，體積 2 ，分類：刀，武器傷害 5L」，依「一字不改」不拆行、不另立 `####`，保留為欄位行。**同一頁兩種寫法並存，係原文差異，未統一。**
- 光槍龍之影靈衣（p96–p106）原文**無「威力值」欄位**（其餘影靈衣皆有），照原文缺，未補。
- 「深度凍結」的補充說明在原文分成 p135–p139 五行（含「一、」「二、」兩個宣言條件），以段落保留，不升標題。
- p202「?」為原文末尾的殘留符號，照抄保留（來源檔如此）。
- 決戰兵器之影靈衣 p190「加成：無」、p183 體積 7、p197 射程「智力 *100 米」等皆照抄，未換算。""",
}

# ---------------------------------------------------------------- 槍火之章（183）
PAGES["資源_魔導書_槍火之章"] = {
    "spec": [
        T("槍火之章"),
        P(1),                                   # 魔導書：槍火之章
        P(2),
        H(2, 3),                                # 魔術甲冑：
        H(3, 4),                                # B 級：特殊的，…
        H(4, 5, "whole"),                       # 地
        FR(6, 12),
        H(4, 13, "whole"),                      # 天
        FR(14, 20),
        R("（並列說明）"),
        P(21),
        H(4, 22, "whole"),                      # 天地（步槍）
        FR(23, 29),
        H(4, 30, "whole"),                      # 天地（機槍）
        FR(31, 37),
        H(4, 38, "whole"),                      # 天地（散彈槍）
        FR(39, 45),
        P(46),
        H(3, 47),                               # A 級：現在天與地上刻有…
        P(48), P(49),
        H(2, 50, "whole"),                      # 槍火之章的本體；
        P(51),
        FR(52, 54),
        H(2, 55, "whole"),                      # 鬼械神：盤古
        FR(56, 63),
        # ---- 法術：原文 p64–p68 為分級列表，其餘四行隨該階下移（段序調整）
        H(2, 64, "whole"),                      # D 級：構造，超負荷
        H(3, 69, "whole"),                      # 構造
        FR(70, 77),
        P(78), P(79),
        L(80, 81, 82, 83, 84),                  # 各槍種可兌換的威力值效果
        H(3, 85, "whole"),                      # 超負荷
        FR(86, 93),
        P(94), F(95),
        H(2, 65, "whole"),                      # C 級：操控，同調
        H(3, 96, "whole"),                      # 操控
        FR(97, 106),
        P(107), P(108),
        H(3, 109, "whole"),                     # 同調
        FR(110, 118),
        P(119), P(120), P(121), P(122), P(123), P(124),
        H(2, 66, "whole"),                      # B 級：鐵幕領域，連鎖判定
        H(3, 125, "whole"),                     # 鐵幕領域
        FR(126, 136),
        P(137), F(138),
        H(3, 139, "whole"),                     # 連鎖判定
        FR(140, 149),
        P(150),
        H(2, 67, "whole"),                      # A 級：子彈時間
        H(3, 151, "whole"),                     # 子彈時間
        FR(152, 158),
        P(159), P(160), P(161),
        H(2, 68, "whole"),                      # S 級：小型死星
        H(3, 162, "whole"),                     # 小型死星
        FR(163, 170),
        P(171), P(172),
        FR(173, 178),
        P(179), P(180), P(181), F(182), P(183),
    ],
    "notes": """- p1「魔導書：槍火之章」是原文書名行，保留在 `#` 之下（比照 A-3：原文另有頁名一行者照抄不刪）。
- `## 魔術甲冑` 內實際提供的是槍械而非甲冑（p4 已明言「槍火之章提供的是槍械而非甲胃」）；B 級（p4）、A 級（p47）為該區塊的兩個階級（`###`）。地／天／天地雖有完整武器規格，但屬該階級提供的裝備，依案例一處理為 `####`，未升為 `##`。
- 「天地」在原文明確出現三次（p22 步槍、p30 機槍、p38 散彈槍），同名，僅以「分類」欄位區別；依案例批「同名條目可以並存」三處皆保留同名 `####`，未改名為「天地（步槍）」等。
- p50「槍火之章的本體；」以**分號**結尾（非冒號），是本體規格區塊的標題。為守「一字不改」，分號保留在標題內，未刪除（刪除會造成缺字 1）。
- p55「鬼械神：盤古」整行作 `##`（比照既有頁面「鬼械神：名」的處理），未拆成「鬼械神」＋「盤古」兩個標題。
- **段序調整（唯一一處）**：法術分級列表 p64–p68（D／C／B／A／S 五行）在原文中集中於鬼械神區塊之後、各法術詳述之前。為使每個法術歸於其所屬階級，將 p65–p68 四行隨該階下移（p64 留在原位）。字元未增刪，段號皆可由下表回溯；如審核認為應保持原段序，改回「五行為連續列表＋法術不歸階」即可。
- 連鎖判定（p139）原文**無「施展時間」欄位**（其餘法術皆有），照原文缺。另 p127／p141／p153／p164 作「威力：」而非「威力值：」，p168 作「最大操控距離 :100 米 / 每智力」（半角冒號），皆照抄。
- p161「若角色支付 1 點意志，那麼這是一個迅捷動作並可以作爲反射動作使用」原文無標籤，作段落。p172「死星的屬性：」為引出下六項的子標，保留為段落。
- p183「?」為原文末尾的殘留符號，照抄保留（來源檔如此）。""",
}


# ================================================================ 執行
def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    print(f"{'頁面':26s} {'段':>4s} {'冒':>3s} {'#':>3s}{'##':>3s}{'###':>4s}{'####':>5s} "
          f"{'缺':>3s}{'多':>3s}")
    for name, cfg in PAGES.items():
        res = build(name, cfg["spec"])
        out = res["body"]
        missing = norm(src_body(name)) - norm(out)
        extra = norm(out) - norm(src_body(name))
        assert sum(missing.values()) == 0, f"{name}：缺字 {missing.most_common(10)}"
        chars = ""
        note = "字元守恆：缺失 0、多出 0（全頁字元多重集與原文一致）"
        if extra:
            title = cfg["spec"][0][1]
            note = (f"字元守恆：缺失 0；多出 {sum(extra.values())} 字"
                    f"（`#` 頁名「{title}」整行為編輯部新增，故其 {len(title)} 字各多計 1 次）")
        text = render(res, cfg["notes"], note)
        (OUT / f"{name}.md").write_text(text, encoding="utf-8")
        h = res["heads"]
        print(f"{name:26s} {res['n']:4d} {res['conv']:3d} {h[1]:3d}{h[2]:3d}{h[3]:4d}{h[4]:5d} "
              f"{sum(missing.values()):3d}{sum(extra.values()):3d}")
    print("\n4 頁已寫入", OUT)


if __name__ == "__main__":
    main()
