#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""組裝 3 頁魔導書產出：切片搬字、段號覆蓋斷言、段號對照自動生成。

一字不改：所有內文皆由 in/<頁名>.txt 的 [pN] 切片直接取得，
唯一的字元轉換是「升標題時移除的標籤分隔冒號」。
"""
from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

BASE = Path(r"D:\Codex\UHTRPG rulebook\work\experiment\v6")
OUT = BASE / "out"

STRIP = re.compile(r"[#>*`|\-—–―－=：:\s]")


def norm(t: str) -> Counter:
    return Counter(STRIP.sub("", t))


# ---------------------------------------------------------------- 原文載入


def load(name: str) -> dict[int, str]:
    t = (BASE / "in" / f"{name}.txt").read_text(encoding="utf-8")
    paras: dict[int, str] = {}
    for line in t.splitlines():
        m = re.match(r"^\[p(\d+)\]\s?(.*)$", line)
        if m:
            paras[int(m.group(1))] = m.group(2)
    return paras


# ---------------------------------------------------------------- 組裝


def fmt_pns(pns: list[int]) -> str:
    if not pns:
        return ""
    if pns == list(range(pns[0], pns[-1] + 1)):
        return f"p{pns[0]}" if len(pns) == 1 else f"p{pns[0]}–p{pns[-1]}"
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


def build(name: str, spec: list[tuple]) -> dict:
    paras = load(name)
    n = len(paras)
    assert sorted(paras) == list(range(1, n + 1)), f"{name}：原文段號不連續"

    used: list[int] = []
    chunks: list[tuple[str, str, list[int]]] = []
    hpath: dict[int, str] = {}
    heads = {1: 0, 2: 0, 3: 0, 4: 0}
    levels: list[int] = []
    conv = 0

    def path_label(extra: str | None = None) -> str:
        """對照表用的短位置標籤：最深一層標題／欄位名（頁名層不再重複）。"""
        deep_lv = max(hpath) if hpath else 1
        deep = hpath[deep_lv]
        parts = [] if deep_lv == 1 else [deep]
        if extra:
            parts.append(extra)
        return "／".join(parts) if parts else "（頁首）"

    for b in spec:
        kind = b[0]

        if kind == "T":
            p = b[1]
            text = paras[p]
            used.append(p)
            hpath = {1: text}
            heads[1] += 1
            levels.append(1)
            chunks.append((f"# {text}", text, [p]))

        elif kind == "H":
            _, lv, p, mode = b
            text = paras[p]
            used.append(p)
            if mode == "split":
                assert "：" in text, f"{name} p{p} 無冒號可分"
                left, right = text.split("：", 1)
                right = right.lstrip()      # 冒號後的排版空白（非內容；比照既有頁面處置）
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
            chunks.append((block, "#" * lv + " " + left, [p]))

        elif kind == "F":
            p = b[1]
            text = paras[p]
            used.append(p)
            m = re.match(r"^([^：]{1,14})：", text)
            chunks.append((text, path_label(m.group(1) if m else "內文"), [p]))

        elif kind == "P":
            ps = b[1]
            used.extend(ps)
            text = "\n\n".join(paras[p] for p in ps)
            chunks.append((text, path_label("內文"), list(ps)))

        else:
            raise AssertionError(kind)

    assert len(used) == len(set(used)), (
        f"{name}：段號被重複使用 {sorted(k for k in set(used) if used.count(k) > 1)}"
    )
    assert sorted(used) == list(range(1, n + 1)), (
        f"{name}：段號未覆蓋，缺 {sorted(set(range(1, n + 1)) - set(used))}"
    )

    prev = 0
    for lv in levels:
        assert lv <= prev + 1, f"{name}：標題跳階（{prev}→{lv}）"
        prev = lv

    rows: list[tuple[str, list[int]]] = []
    for _, label, pns in chunks:
        if rows and rows[-1][0] == label:
            rows[-1][1].extend(pns)
        else:
            rows.append((label, list(pns)))

    return {
        "body": "\n\n".join(c[0] for c in chunks),
        "rows": rows,
        "n": n,
        "conv": conv,
        "heads": heads,
    }


def render(name: str, res: dict, notes: str) -> str:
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
        + "- 其餘字元（含異體字、錯字）皆原樣保留\n\n"
        + "## 待確認\n\n"
        + notes.strip()
        + "\n"
    )


# ================================================================ 各頁結構
TITLE = lambda: ("T", 1)
F = "F"
P = "P"


def H(lv, p, mode="split"):
    return ("H", lv, p, mode)


PAGES: dict[str, dict] = {}

# ---- 十三夜書（155 段；D/C/B/A 四階＋鬼械神＋十三夜禮法術） ----------------
PAGES["資源_魔導書_十三夜書"] = {
    "spec": [
        TITLE(),
        (P, [2]), (P, [3]), (P, [4]), (P, [5]),      # 頁首：英文引文／別名／實際形象／購買特殊規則
        H(2, 6), (F, 7),                             # D 級
        H(2, 8), (F, 9),                             # C 級
        H(2, 10), (F, 11),                           # B 級
        H(2, 12), (F, 13),                           # A 級
        H(2, 14, "whole"),                           # 鬼械神—— Jack-o'-lantern（傑克南瓜）
        (P, [15]), (P, [16]), (P, [17]), (P, [18]), (P, [19]),
        H(2, 20),                                    # 法術
        (F, 21), (F, 22), (F, 23), (F, 24), (F, 25),  # 各級法術名錄／「D 級：」分組行
        H(3, 26), *[(F, p) for p in range(27, 37)],   # 第二夜禮
        H(3, 37), *[(F, p) for p in range(38, 48)], (P, [48]),   # 第三夜禮
        H(3, 49), *[(F, p) for p in range(50, 61)],   # 第四夜禮
        H(3, 61), *[(F, p) for p in range(62, 72)], (P, [72]), (P, [73]),   # 第五夜禮
        H(3, 74), *[(F, p) for p in range(75, 84)], (P, [84]),   # 第六夜禮
        H(3, 85), *[(F, p) for p in range(86, 94)],   # 第七夜禮
        H(3, 94), *[(F, p) for p in range(95, 105)],  # 第八夜禮
        H(3, 105), *[(F, p) for p in range(106, 116)],  # 第九夜禮（含增幅）
        H(3, 116), *[(F, p) for p in range(117, 127)],  # 第十夜禮（含增幅）
        H(3, 127), *[(F, p) for p in range(128, 137)],  # 第十一夜禮
        H(3, 137), *[(F, p) for p in range(138, 147)],  # 第十二夜禮（含增幅）
        H(3, 147), *[(F, p) for p in range(148, 156)],  # 第十三夜禮
    ],
    "notes": """- p1 原文作「【十三夜書】」。`#` 的標題文字直接取自 p1 全文（含【】原字元），以維持字元守恆；未另造乾淨頁名，以免產生「缺失」。
- p2（英文引文）、p3（別名）、p4（實際形象）、p5（購買時的特殊規則）皆不屬於任何單一等級或法術，依 spec-b B-1 置於第一個條目之前的頁首區。
- p6／p8／p10／p12 為魔導書四級（D／C／B／A），故升 `##`；p7／p9／p11／p13 是各級唯一的效果段，作該級內文。
- p14「鬼械神—— Jack-o'-lantern （傑克南瓜）」是與四級並列的另一個資源身分區塊（p15–p19 為其專屬說明），升 `##`。
- p20「法術：」為章節標題，升 `## 法術`；p21–p24 各級名錄與 p25「D 級：」皆照原文保留為欄位行（故段號對照表會出現兩列「法術／D 級」，分別對應 p21 名錄與 p25 分組行，非重複）。**p25 未升標題**：原文僅出現這一次「D 級：」，若升為 `### D 級`，其後的第六夜禮（C+1000）～第十三夜禮（A+6000）會被誤納入 D 級之下；為保持從屬忠實，改以「第 N 夜禮」各自成 `###`，等級資訊仍留在各標題原字面（如「第六夜禮—— 6 Corpses Caroling （六個死人齊聲唱）」＋內文價格 C+1000）。
- 十三夜禮標題由 `[pN]` 以第一個「：」切分：標題取「第 N 夜禮—— 英文名 （中文名）」，價格（D+500／C+1000／B+3000／A+6000）落為該節第一行內文。全書第一夜禮即 p4 的萬能骷匙（書本本體形象），故具獨立規格的法術為第二～第十三夜禮，共 12 道。
- 全頁字元轉換僅此一種：移除 17 個分隔冒號（4 個等級行「D／C／B／A 級：」＋「法術：」＋12 個夜禮標題）。""",
}

# ---- 第七之書（154 段；B/A/S 三階＋鬼械神伊甸＋六道專有法術） -------------
PAGES["資源_魔導書_第七之書"] = {
    "spec": [
        TITLE(),
        (P, [2]),                                    # 頁首描述
        (F, 3),                                      # 人型：書魔使
        (P, [4]), (P, [5]), (P, [6]),                # 書魔使的外觀／性格／屬性技能
        (F, 7),                                      # 魔術甲冑：沒有魔術甲冑…
        H(2, 8), (P, [9]), (P, [10]),                # B 級
        H(2, 11), (P, [12]), (P, [13]),              # A 級
        H(2, 14, "whole"),                           # S 級：鬼械神『伊甸』
        *[(F, p) for p in range(15, 29)],            # 伊甸武器規格 p15–p28
        H(2, 29, "whole"),                           # 專有法術
        *[(F, p) for p in range(30, 35)],            # D／C／B／A／S 法術名錄
        H(3, 35, "whole"), *[(F, p) for p in range(36, 49)],  # 鋼之破滅
        H(3, 49, "whole"), *[(F, p) for p in range(50, 63)],  # 持劍召喚
        H(3, 63, "whole"), *[(F, p) for p in range(64, 79)],  # 漆黑空翼
        H(3, 79, "whole"), *[(F, p) for p in range(80, 96)],  # 奈落紅蓮
        H(3, 96, "whole"), *[(F, p) for p in range(97, 112)],  # 緋龍咆轟
        H(3, 112, "whole"), *[(F, p) for p in range(113, 125)],  # 黑暗旌旗（法術）
        H(4, 125, "whole"),                          # 黑暗旌旗（旗幟本體規格）
        *[(F, p) for p in range(126, 131)],
        H(3, 131, "whole"),                          # 僞神降臨
        *[(F, p) for p in range(132, 143)],
        (P, [143]), (P, [144]), (P, [145]), (P, [146]),  # 屬性／技能替代值
        (P, [147]),                                  # 除此之外，你還得到下列好處：
        (P, [148]), (P, [149]), (P, [150]), (P, [151]), (P, [152]),  # 五項好處
        (P, [153]), (P, [154]),                      # 使用次數限制／固有結界
    ],
    "notes": """- p1 原文作「第七之書《 The Master of Seventh 》」，`#` 標題文字直接取自 p1 全文（含英譯書名），未另造頁名。
- p3「人型：書魔使」與 p7「魔術甲冑：沒有魔術甲冑…」為頁面層欄位（不屬任何單一等級），保留欄位形式掛在 `#` 下；p4–p6 三段是「書魔使」的專屬說明，緊接其後。
- p8「B 級：」與 p11「A 級：」右側為空，故以「：」切分升 `##`（移除 2 個分隔冒號）；p14「S 級：鬼械神『伊甸』」若切分會把鬼械神名降為內文，故整行作 `##`（不計入轉換）。
- p14 之後 p15–p28 為伊甸的完整武器規格（本質／分類／體積／前提／描述／武器基本屬性／武器特殊屬性＋七項具名特性）。伊甸是 S 級鬼械神本身，不是獨立兌換單位，故規格留在 `##` 級內文，不另升 `###`（spec-c 案例一：有完整規格 ≠ 可單獨兌換）。
- p29「專有法術」原文無冒號，整行作 `##`；p30–p34 為 D～S 各級法術名錄，保留 `D ：` 等原字面（含全角空格）。
- p125「黑暗旌旗」是法術 p124「效果：…該旗幟擁有以下數據：」所引出的**旗幟本體**規格標題，與 `### 黑暗旌旗`（法術）同名但層級不同，依 spec-b B-4 以 `####` 掛在法術之下；同名並存係原文如此，未改名（比照 spec-c 對「同名條目可以並存」的處置）。
- p143–p145（力量／敏捷…三行九宮格屬性）與 p146（技能替代值）原文無「X：Y」欄位格式，作段落保留；p148–p152 以「・」開頭的五項好處亦作段落保留。""",
}

# ---- 鐵之魔龍魔導書（140 段；魔術甲冑＋本體＋特有法術） -------------------
PAGES["資源_魔導書_鐵之魔龍魔導書"] = {
    "spec": [
        TITLE(),
        (P, [2]),                                    # 由鐵龍梅達利卡納撰寫…
        (F, 3),                                      # 龍魔力：
        (P, [4]),                                    # 同時，鐵之滅龍魔導書在購買和升級時…
        (P, [5]),                                    # 滅龍魔法是一種非常特殊的魔法…
        (F, 6),                                      # 龍脈改造擴展規則：
        H(2, 7, "whole"),                            # 魔術甲冑
        H(3, 8), (P, [9]),                           # B 級
        H(3, 10), (P, [11]),                         # A 級
        H(2, 12, "whole"),                           # 鐵之滅龍魔導書的本體：超越者潘薩利亞
        *[(F, p) for p in range(13, 19)],            # 外貌／屬性／技能／特殊能力／特有魔法／超魔專長
        H(2, 19),                                    # 特有法術
        *[(F, p) for p in range(20, 25)],            # D／C／B／A／S 法術名錄
        H(3, 25, "whole"), *[(F, p) for p in range(26, 45)],   # 鐵龍之劍
        H(3, 45, "whole"), *[(F, p) for p in range(46, 57)],   # 鐵龍鋼牙
        H(3, 57, "whole"), *[(F, p) for p in range(58, 71)],   # 鐵龍咆哮
        H(3, 71, "whole"), (F, 72), (F, 73), (F, 74), (F, 75), (F, 76),
        (F, 77), (F, 78), (F, 79),
        (P, [80]), (P, [81]), (F, 82), (F, 83),      # 鐵龍鋼鱗（p80–p81 無欄位標籤）
        H(3, 84, "whole"), *[(F, p) for p in range(85, 106)],  # 鐵龍槍 - 鬼薪
        H(3, 106, "whole"), *[(F, p) for p in range(107, 118)],  # 鐵龍鋼拳
        H(3, 118, "whole"), *[(F, p) for p in range(119, 141)],  # 業魔 - 鐵神劍
    ],
    "notes": """- **頁名與原文不一致**：檔名／頁名為「鐵之魔龍魔導書」，p1 原文作「鐵之滅龍魔導書」，p4 亦作「鐵之滅龍魔導書」（與同系列「火之滅龍魔導書」一致）。依「原文一字不改」原則，`#` 標題取 p1 原字面「鐵之滅龍魔導書」，未改成檔名用語，待人工裁定是否為檔名誤植。
- p3「龍魔力：」、p6「龍脈改造擴展規則：」為頁面層欄位（跨等級的規則擴充），留在 `#` 下的頁首區，未併入 `## 魔術甲冑`。
- p7「魔術甲冑」原文無冒號，整行作 `##`；其下 p8「B 級：」、p10「A 級：」以「：」切分為 `###`（移除 2 個分隔冒號），p9／p11 為該級內文。
- p12「鐵之滅龍魔導書的本體：超越者潘薩利亞」整行作 `##`（若切分會把本體名「超越者潘薩利亞」降為內文）；p13–p18 為其規格欄位。
- p19「特有法術：」升 `##`（右側為空）；p20–p24 為 D～S 各級法術名錄（p24「S 級：」右側為空，照原文保留空值）。七道法術各自成 `###`，其標題行原文作「鐵龍之劍（ D+500 ）」——**無分隔冒號**，故整行作標題，未移除任何字元。
- 全頁字元轉換僅升標題移除的分隔冒號 3 個（p8「B 級：」、p10「A 級：」、p19「特有法術：」）；冒號後的排版空白不計入內容（驗證器去空白比對）。
- 鐵龍槍 - 鬼薪與業魔 - 鐵神劍在法術內另有一段以「本質：／分類：／描述：／武器基本屬性：…」描述的武器規格（p95–p103、p130–p139），原文**沒有**為該武器另立標題行，故不硬造 `####`，保留為該法術下的欄位（spec-b B-5），從屬關係仍可從「其擁有以下數據：」（p94／p129）辨識。
- 鐵龍鋼鱗 p80–p81 為無「X：Y」標籤的二段敘述，作段落保留。""",
}


# ================================================================ 執行


def charcheck(name: str, body: str) -> tuple[int, int]:
    src_t = (BASE / "in" / f"{name}.txt").read_text(encoding="utf-8")
    src_t = re.sub(r"(?m)^\[p\d+\]\s*", "", src_t)
    src_t = re.sub(r"(?m)^#.*$", "", src_t)
    src, out = norm(src_t), norm(body)
    return sum((src - out).values()), sum((out - src).values())


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    bad = 0
    print(f"{'頁面':30s} {'段數':>4s} {'冒號':>4s} {'缺':>3s}{'多':>3s} {'#':>2s}{'##':>3s}{'###':>4s}{'####':>5s}")
    for name, cfg in PAGES.items():
        res = build(name, cfg["spec"])
        text = render(name, res, cfg["notes"])
        miss, extra = charcheck(name, res["body"])
        if miss or extra:
            bad += 1
        (OUT / f"{name}.md").write_text(text, encoding="utf-8")
        h = res["heads"]
        print(f"{name:30s} {res['n']:4d} {res['conv']:4d} {miss:3d}{extra:3d} "
              f"{h[1]:2d}{h[2]:3d}{h[3]:4d}{h[4]:5d}")
    print("\n全部 3 頁已寫入", OUT)
    if bad:
        sys.exit(f"有 {bad} 頁字元不守恆")


if __name__ == "__main__":
    main()
