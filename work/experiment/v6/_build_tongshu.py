#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""組裝 6 頁瞳術產出：切片搬字、段號覆蓋斷言、段號對照自動生成。

一字不改：所有內文皆由 in/<頁名>.txt 的 [pN] 切片直接取得，
唯一的字元轉換是「升標題時移除的標籤分隔冒號」。
"""
from __future__ import annotations

import re
from pathlib import Path

BASE = Path(r"D:\Codex\UHTRPG rulebook\work\experiment\v6")
OUT = BASE / "out"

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
    # 非連續：分成連續小段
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


def build(name: str, spec: list[tuple]) -> str:
    paras = load(name)
    n = len(paras)
    assert sorted(paras) == list(range(1, n + 1)), f"{name}：原文段號不連續"

    used: list[int] = []
    chunks: list[tuple[str, str, list[int]]] = []   # (區塊文字, 位置標籤, 段號)
    hpath: dict[int, str] = {}
    heads = {1: 0, 2: 0, 3: 0, 4: 0}
    levels: list[int] = []
    conv = 0

    def path_label(extra: str | None = None) -> str:
        parts = [hpath[k] for k in sorted(hpath)]
        if extra:
            parts.append(extra)
        return "／".join(parts)

    for b in spec:
        kind = b[0]

        if kind == "T":                     # 頁名 → #
            p = b[1]
            text = paras[p]
            used.append(p)
            hpath = {1: text}
            heads[1] += 1
            levels.append(1)
            chunks.append((f"# {text}", text, [p]))

        elif kind == "H":                   # 標題
            _, lv, p, mode = b
            text = paras[p]
            used.append(p)
            if mode == "split":
                assert "：" in text, f"{name} p{p} 無冒號可分"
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
            chunks.append((block, path_label(), [p]))

        elif kind == "F":                   # 欄位行（原樣，冒號保留）
            p = b[1]
            text = paras[p]
            used.append(p)
            m = re.match(r"^([^：]{1,14})：", text)
            chunks.append((text, path_label(m.group(1) if m else "內文"), [p]))

        elif kind == "P":                   # 敘述段落（可多段）
            ps = b[1]
            used.extend(ps)
            text = "\n\n".join(paras[p] for p in ps)
            chunks.append((text, path_label("內文"), list(ps)))

        else:
            raise AssertionError(kind)

    # 斷言：每個 pN 恰好使用一次、覆蓋全部段號
    assert len(used) == len(set(used)), f"{name}：有段號被重複使用"
    assert sorted(used) == list(range(1, n + 1)), (
        f"{name}：段號未覆蓋，缺 {sorted(set(range(1, n + 1)) - set(used))}"
    )

    # 斷言：層級不跳階
    prev = 0
    for lv in levels:
        assert lv <= prev + 1, f"{name}：標題跳階（{prev}→{lv}）"
        prev = lv

    # 段號對照（合併相鄰同位置列）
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

# ---- 火眼金睛（10 段；無 D/C/B/A 分級，一次性瞳術，單一特性） -------------
PAGES["資源_瞳術_火眼金睛"] = {
    "spec": [
        TITLE(),
        (F, 2), (F, 3), (F, 4), (F, 5), (F, 6), (F, 7),
        H(2, 8),
        (P, [9, 10]),
    ],
    "notes": """- 原文無 D／C／B／A 分級，全頁僅一個兌換單位（一次性瞳術）。`#` 為頁名，頁面層欄位（本質／屬性／價格／技能樹／特性／特殊）直接掛在 `#` 下。
- 唯一的特性「火眼金睛」有獨立說明（p8–p10 三段），故依 spec-b B-2 升為 `##`；`##` 數＝可購買單位數（1）。""",
}

# ---- 洞察之眼（37 段；D/C/B/A 四階） -------------------------------------
PAGES["資源_瞳術_洞察之眼"] = {
    "spec": [
        TITLE(),
        (F, 2), (F, 3), (F, 4), (F, 5),
        H(2, 6, "whole"),                       # D級：魔法探知
        (F, 7), (F, 8), (F, 9), (F, 10), (F, 11),
        H(3, 12), (P, [13]),
        H(2, 14, "whole"),                      # C級：奧術視覺
        (F, 15), (F, 16), (F, 17), (F, 18),
        H(3, 19), H(3, 20),
        H(2, 21, "whole"),                      # B級：高等奧術視覺
        (F, 22), (F, 23), (F, 24), (F, 25),
        H(3, 26), H(3, 27), H(3, 28), H(3, 29),
        H(2, 30, "whole"),                      # A級：真實之眼
        (F, 31), (F, 32), (F, 33), (F, 34),
        H(3, 35), H(3, 36), H(3, 37),
    ],
    "notes": """- D 級原文無「屬性」欄位（p6–p11 只有能量池／技能樹／特性／特殊／描述），照原文缺，不補。
- A 級的階級名（p30「A級：真實之眼」）與其特性名（p35「真實之眼：」）同名，屬原文用語，兩處皆照抄；階級行整行作 `##`（含冒號），特性行升 `###` 時移除分隔冒號。""",
}

# ---- 赤與藍之瞳（41 段；D/C/B/A 四階，A 級含雙特性子項） ----------------
PAGES["資源_瞳術_赤與藍之瞳"] = {
    "spec": [
        TITLE(),
        (F, 2), (F, 3), (F, 4), (F, 5),
        H(2, 6, "whole"),                       # D級
        (F, 7), (F, 8), (F, 9), (F, 10), (F, 11), (F, 12),
        H(3, 13), H(3, 14),                     # 藍眼／赤眼
        H(2, 15, "whole"),                      # C級
        (F, 16), (F, 17), (F, 18), (F, 19),
        H(3, 20), H(3, 21), H(3, 22),           # 提升-藍眼／提升-赤眼／雙瞳
        H(2, 23, "whole"),                      # B級
        (F, 24), (F, 25), (F, 26), (F, 27),
        H(3, 28), H(3, 29), H(3, 30), (P, [31, 32]),   # 提升-藍眼／提升-赤眼／停滯領域（兩種用法）
        H(2, 33, "whole"),                      # A級
        (F, 34), (F, 35), (F, 36), (F, 37),
        H(3, 38),                               # 停滯領域（提升版，原文標籤無「提升-」）
        H(3, 39),                               # 時間剝奪
        H(4, 40), H(4, 41),                     # 赤眼／藍眼（時間剝奪的雙特性）
    ],
    "notes": """- A 級特性列表（p36）作「提升-停滯領域」，但其說明段（p38）標籤作「停滯領域」，兩者不一致係原文如此，一字未改。
- C／B／A 級原文皆無「描述」段，照原文缺。
- 「時間剝奪」為雙特性，其兩種用法 p40「赤眼：」／p41「藍眼：」以 `####` 掛在 `### 時間剝奪` 之下（層級未跳階）。""",
}

# ---- 幻視瞳（49 段；描述為多段長文；B 級含能力規格區塊） -----------------
PAGES["資源_瞳術_幻視瞳"] = {
    "spec": [
        TITLE(),
        (F, 2),
        (F, 3), (P, [4, 5, 6, 7, 8, 9, 10, 11]),   # 描述：＋續段
        (F, 12),
        H(2, 13, "whole"),                      # C級（原文僅「C級」，無名稱）
        (F, 14), (F, 15), (F, 16), (F, 17),
        H(3, 18), (P, [19]),
        H(3, 20),
        H(2, 21, "whole"),                      # B級
        (F, 22), (F, 23), (F, 24), (F, 25),
        H(3, 26), H(3, 27), H(3, 28),
        H(4, 29, "whole"),                      # 幻視・虛與實的狹間（能力規格標題，無冒號）
        (F, 30), (F, 31), (F, 32), (F, 33), (F, 34), (F, 35),
        (F, 36), (F, 37),
        (P, [38, 39, 40, 41]),                  # 1.～4. 四種用法
        H(2, 42, "whole"),                      # A級
        (F, 43), (F, 44), (F, 45), (F, 46),
        H(3, 47), (F, 48),                      # 過去視＋例子
        H(3, 49),                               # 未來視
    ],
    "notes": """- p3–p11 為同一段描述的連續九個段落，以段落形式保留（不併句、不刪行）。
- B 級 p28「幻視・虛與實的狹間：」是特性的說明引句，p29 又以同名標題開啟能力規格區塊；原文兩次出現同一名稱，故 `###`（p28）與 `####`（p29）同名並存，未改名、未合併。
- p30–p35（動作／能耗／射程／目標／範圍／持續）與 p37「效果：本能力有四種用法：」皆為欄位行，原樣保留冒號；p38–p41 的「1.～4.」保留為獨立段落。
- C／B／A 級原文皆無「屬性」欄位，照原文缺。""",
}

# ---- 狂氣之瞳（52 段；四階，C 級出現兩個同名標籤） -----------------------
PAGES["資源_瞳術_狂氣之瞳"] = {
    "spec": [
        TITLE(),
        (F, 2), (F, 3), (F, 4),
        H(2, 5, "whole"),                       # D級：波的探知
        (F, 6), (F, 7), (F, 8), (F, 9), (F, 10), (F, 11),
        H(3, 12), (P, [13]), (F, 14),           # 波視覺＋選開
        H(2, 15, "whole"),                      # C級：波長改變
        (F, 16), (F, 17), (F, 18), (F, 19), (F, 20),
        H(3, 21), (P, [22, 23, 24]),            # 波改變（原文標籤，疑為波長改變）
        H(3, 25), (P, [26]),                    # 波改變（第二次同名標籤）
        H(2, 27, "whole"),                      # B級：振幅改變
        (F, 28), (F, 29), (F, 30), (F, 31), (F, 32),
        H(3, 33), (P, [34, 35, 36]),            # 波長改變
        H(3, 37), (P, [38, 39, 40, 41]),        # 振幅改變
        H(2, 42, "whole"),                      # A級：狂氣全開
        (F, 43), (F, 44), (F, 45), (F, 46), (F, 47),
        H(3, 48), (P, [49]),                    # 提升-波視覺
        H(3, 50), (P, [51, 52]),                # 相位爲正/相位爲逆
    ],
    "notes": """- p21 與 p25 的標籤原文**皆**作「波改變：」，故 C 級下出現兩個同名 `### 波改變`。依 p18 特性列表（屬性自由分配，波長改變，波改變）與 B 級 p33「波長改變」判斷，p21 疑為「波長改變」之誤植；惟依「一字不改、錯字照抄」原則**未修正**，僅於此記錄，供人工裁定。
- p41 原文「你必須分別爲兩項能力支付支付能量」重複「支付」二字，屬原文用字，照抄。
- p14「選開：」為標籤式補充規則（單句），保留為欄位行，未升標題。
- D／C／B 級原文無「能量池」欄位（僅 D 級有），A 級亦無，照原文缺。""",
}

# ---- 邪王真眼（37 段；D 級特性提供具名武器，附屬區塊） -------------------
PAGES["資源_瞳術_邪王真眼"] = {
    "spec": [
        TITLE(),
        (F, 2),
        H(2, 3, "whole"),                       # D級
        (F, 4), (F, 5), (F, 6), (F, 7), (F, 8),
        H(3, 9),                                # 隱藏於內心
        H(3, 10),                               # 爆裂吧，現實！粉碎吧，精神！消失吧，這個世界！
        H(4, 11, "whole"),                      # 漆黑澤克斯原始型第二（武器，無冒號）
        (F, 12), (F, 13), (F, 14), (F, 15),
        (F, 16), (P, [17]),
        (F, 18), (F, 19),
        (F, 20),                                # 白刃武器
        H(2, 21, "whole"),                      # C級
        (F, 22), (F, 23), (F, 24),
        H(3, 25), H(3, 26),
        H(2, 27, "whole"),                      # B級
        (F, 28), (F, 29), (F, 30),
        H(3, 31), H(3, 32),
        H(2, 33, "whole"),                      # A級
        (F, 34), (F, 35), (F, 36),
        H(3, 37),
    ],
    "notes": """- p11「漆黑澤克斯原始型第二」雖有完整武器規格（p12–p20，含本質／分類／體積／前提／描述／武器基本屬性／武器特殊屬性／白刃武器），但只在 D 級特性「爆裂吧，現實！粉碎吧，精神！消失吧，這個世界！」開啓期間存在、瞳術關閉即消失（p10），依 spec-c 案例一「附屬物品完整規格 ≠ 獨立兌換」處理為該特性下的 `####`，未升為 `##`。
- p11 為純標題行（原文無冒號），升 `####` 未移除任何字元。
- p16 為「描述：」欄位，p17 為其續段（「解放邪王真眼的力量……」），分列保留。
- C／B／A 級原文皆無「能量池」與「描述」欄位，照原文缺。""",
}


# ================================================================ 執行

def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    print(f"{'頁面':34s} {'段數':>4s} {'冒號':>4s} {'#':>3s}{'##':>4s}{'###':>5s}{'####':>6s}")
    for name, cfg in PAGES.items():
        res = build(name, cfg["spec"])
        text = render(name, res, cfg["notes"])
        (OUT / f"{name}.md").write_text(text, encoding="utf-8")
        h = res["heads"]
        print(f"{name:34s} {res['n']:4d} {res['conv']:4d} {h[1]:3d}{h[2]:4d}{h[3]:5d}{h[4]:6d}")
    print("\n全部 6 頁已寫入", OUT)


if __name__ == "__main__":
    main()
