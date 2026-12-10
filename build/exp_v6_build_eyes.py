#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v6 瞳術 16 頁：以 Python 切片組裝 out/<頁名>.md。

每個原段落（[pN]）在組裝計畫中恰好出現一次；
輸出的標題＝把「名稱：內容」那一行的「名稱」升為標題（移除 1 個分隔冒號），
其餘文字完全照原文切片搬移（0 改字）。

用法：python build/exp_v6_build_eyes.py
"""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "work" / "experiment" / "v6"

# kind: 1=h1 頁名 / f=欄位 / 2=整行升 h2 / s=「名稱：內容」升 h2 / 3=「名稱：內容」升 h3 / p=段落
PLAN: dict[str, list[tuple[str, int]]] = {
    "資源_瞳術_永久瞳術固化": [
        ("1", 1), ("f", 2), ("f", 3), ("f", 4), ("f", 5),
        ("s", 6), ("p", 7), ("p", 8), ("p", 9), ("p", 10), ("p", 11),
    ],
    "資源_瞳術_妖精眼": [
        ("1", 1), ("f", 2), ("f", 3),
        ("p", 4), ("p", 5), ("p", 6), ("p", 7), ("p", 8), ("p", 9),
        ("f", 10),
        ("2", 11), ("f", 12), ("f", 13), ("f", 14), ("f", 15),
        ("3", 16), ("p", 17),
        ("2", 18), ("f", 19), ("f", 20), ("f", 21), ("f", 22),
        ("3", 23), ("p", 24), ("p", 25),
        ("2", 26), ("f", 27), ("f", 28), ("f", 29), ("f", 30),
        ("3", 31), ("p", 32), ("p", 33), ("p", 34),
    ],
    "資源_瞳術_見稽古之瞳": [
        ("1", 1), ("f", 2),
        ("2", 3), ("f", 4), ("f", 5), ("f", 6), ("f", 7), ("f", 8),
        ("3", 9), ("3", 10), ("3", 11),
        ("2", 12), ("f", 13), ("f", 14), ("f", 15), ("f", 16),
        ("3", 17), ("3", 18), ("3", 19),
        ("p", 20), ("p", 21), ("p", 22), ("p", 23), ("p", 24),
        ("2", 25), ("f", 26), ("f", 27), ("f", 28), ("f", 29),
        ("3", 30), ("3", 31), ("3", 32),
        ("p", 33), ("p", 34),
        ("2", 35), ("f", 36), ("f", 37), ("f", 38), ("f", 39),
        ("3", 40), ("3", 41), ("p", 42), ("3", 43),
    ],
    "資源_瞳術_金橙之瞳": [
        ("1", 1), ("f", 2), ("f", 3), ("f", 4), ("f", 5),
        ("2", 6), ("f", 7), ("f", 8), ("f", 9), ("f", 10), ("f", 11),
        ("p", 12), ("p", 13), ("p", 14),
        ("3", 15), ("3", 16), ("3", 17), ("3", 18),
        ("2", 19), ("f", 20), ("f", 21), ("f", 22), ("f", 23),
        ("3", 24), ("3", 25), ("3", 26),
        ("2", 27), ("f", 28), ("f", 29), ("f", 30),
        ("3", 31), ("3", 32), ("3", 33),
        ("2", 34), ("f", 35), ("f", 36), ("f", 37), ("f", 38),
        ("3", 39), ("3", 40), ("3", 41),
    ],
    "資源_瞳術_黑與白之瞳": [
        ("1", 1), ("f", 2), ("f", 3), ("p", 4),
        ("2", 5), ("f", 6), ("f", 7), ("f", 8), ("f", 9), ("f", 10), ("f", 11),
        ("3", 12), ("p", 13),
        ("3", 14), ("p", 15),
    ],
    "資源_瞳術_塑命瞳": [
        ("1", 1), ("f", 2), ("f", 3),
        ("2", 4), ("f", 5), ("f", 6), ("f", 7), ("f", 8), ("f", 9),
        ("3", 10), ("p", 11), ("p", 12),
        ("2", 13), ("f", 14), ("f", 15), ("f", 16), ("f", 17),
        ("3", 18), ("p", 19),
        ("2", 20), ("f", 21), ("f", 22), ("f", 23), ("f", 24),
        ("3", 25), ("p", 26),
        ("2", 27), ("f", 28), ("f", 29), ("f", 30), ("f", 31),
        ("3", 32), ("p", 33), ("p", 34),
        ("3", 35),
    ],
    "資源_瞳術_煉魂瞳": [
        ("1", 1), ("f", 2), ("f", 3),
        ("2", 4), ("f", 5), ("f", 6), ("f", 7), ("f", 8), ("f", 9),
        ("3", 10),
        ("p", 11), ("p", 12), ("p", 13), ("p", 14), ("p", 15),
        ("p", 16), ("p", 17),
        ("2", 18), ("f", 19), ("f", 20), ("f", 21), ("f", 22),
        ("3", 23),
        ("2", 24), ("f", 25), ("f", 26), ("f", 27), ("f", 28),
        ("3", 29),
    ],
    "資源_瞳術_緋紅之眼": [
        ("1", 1), ("f", 2), ("f", 3), ("f", 4), ("f", 5), ("f", 6),
        ("f", 7), ("f", 8),
        ("s", 9), ("p", 10), ("p", 11),
    ],
    "資源_瞳術_遠與近之瞳": [
        ("1", 1), ("f", 2), ("f", 3), ("p", 4),
        ("f", 5), ("f", 6), ("f", 7), ("f", 8), ("f", 9), ("f", 10),
        ("p", 11), ("p", 12),
        ("2", 13), ("f", 14), ("f", 15), ("f", 16), ("f", 17), ("f", 18),
        ("3", 19), ("p", 20), ("p", 21), ("p", 22), ("p", 23), ("p", 24),
        ("2", 25), ("f", 26), ("f", 27), ("f", 28), ("f", 29), ("f", 30),
        ("3", 31), ("p", 32), ("p", 33),
    ],
    "資源_瞳術_銀白之瞳": [
        ("1", 1), ("f", 2), ("f", 3), ("p", 4),
        ("2", 5), ("f", 6), ("f", 7), ("f", 8), ("f", 9), ("f", 10), ("f", 11),
        ("3", 12), ("p", 13),
        ("2", 14), ("f", 15), ("f", 16), ("f", 17), ("f", 18), ("f", 19),
        ("3", 20),
        ("2", 21), ("f", 22), ("f", 23), ("f", 24), ("f", 25), ("f", 26),
        ("3", 27),
        ("2", 28), ("f", 29), ("f", 30), ("f", 31), ("f", 32), ("f", 33),
        ("3", 34),
    ],
    "資源_瞳術_審判眼": [
        ("1", 1), ("f", 2), ("f", 3),
        ("2", 4), ("f", 5), ("f", 6), ("f", 7), ("f", 8), ("f", 9), ("f", 10),
        ("3", 11), ("p", 12),
        ("2", 13), ("f", 14), ("f", 15), ("f", 16), ("f", 17), ("f", 18),
        ("3", 19), ("3", 20),
        ("2", 21), ("f", 22), ("f", 23), ("f", 24), ("f", 25), ("f", 26),
        ("3", 27),
        ("2", 28), ("f", 29), ("f", 30), ("f", 31), ("f", 32), ("f", 33),
        ("3", 34), ("3", 35),
    ],
    "資源_瞳術_瞳人語": [
        ("1", 1), ("f", 2), ("f", 3), ("f", 4), ("f", 5), ("p", 6),
        ("2", 7), ("f", 8), ("f", 9), ("f", 10), ("f", 11),
        ("3", 12),
        ("p", 13), ("p", 14), ("p", 15), ("p", 16), ("p", 17),
        ("p", 18), ("p", 19), ("p", 20),
    ],
    "資源_瞳術_螺旋魔眼": [
        ("1", 1), ("f", 2), ("f", 3),
        ("2", 4), ("f", 5), ("f", 6), ("f", 7), ("f", 8), ("f", 9),
        ("3", 10), ("p", 11), ("p", 12),
        ("2", 13), ("f", 14), ("f", 15), ("f", 16), ("f", 17),
        ("3", 18),
        ("2", 19), ("f", 20), ("f", 21), ("f", 22),
        ("3", 23), ("p", 24),
    ],
    "資源_瞳術_殲滅眼": [
        ("1", 1), ("f", 2), ("f", 3), ("f", 4), ("p", 5),
        ("2", 6), ("f", 7), ("f", 8), ("f", 9), ("f", 10), ("f", 11), ("f", 12),
        ("3", 13), ("p", 14), ("p", 15),
        ("3", 16),
        ("3", 17), ("p", 18),
        ("3", 19), ("p", 20), ("p", 21), ("p", 22), ("p", 23),
    ],
    "資源_瞳術_鐳射眼": [
        ("1", 1), ("f", 2), ("f", 3), ("f", 4), ("f", 5), ("f", 6), ("f", 7),
        ("f", 8),
        ("s", 9), ("p", 10), ("p", 11), ("p", 12), ("p", 13), ("p", 14),
    ],
    "資源_瞳術_鷹眼視覺": [
        ("1", 1), ("f", 2), ("f", 3),
        ("2", 4), ("f", 5), ("f", 6), ("f", 7), ("f", 8), ("f", 9),
        ("3", 10), ("3", 11), ("3", 12), ("p", 13), ("p", 14),
        ("2", 15), ("f", 16), ("f", 17), ("f", 18), ("f", 19),
        ("3", 20), ("3", 21),
        ("2", 22), ("f", 23), ("f", 24), ("f", 25), ("f", 26),
        ("3", 27),
    ],
}

# 各頁「待確認」；None 表示無
NOTES: dict[str, str | None] = {
    "資源_瞳術_遠與近之瞳": (
        "首段（p3–p12）原文未標階級（無「D級」字樣），故不作成 `##`，"
        "而按前置欄位＋內文處理；`### 遠與近的境界` 只出現在 C級、B級下。"
        "若需可引用單元，應由維護者確認首段是否即 D 級。"
    ),
    "資源_瞳術_黑與白之瞳": (
        "特性行（p9）列有「自由屬性分配」，但原文無獨立說明段落（規格見 p7 `屬性`），"
        "故保留在 `特性：` 一行，不另立 `###`。"
    ),
    "資源_瞳術_見稽古之瞳": (
        "p20–p24（成功數表）原文以空白分欄、無表格線，故照原文逐行保留，不轉 Markdown 表格。"
    ),
}

STRIP = re.compile(r"[#>*`|\-—–―－=：:\s]")


def norm(t: str) -> Counter:
    return Counter(STRIP.sub("", t))


def parse_paras(name: str) -> tuple[dict[int, str], int]:
    raw = (BASE / "in" / f"{name}.txt").read_text(encoding="utf-8")
    m = re.search(r"(?m)^# 段落數：(\d+)\s*$", raw)
    declared = int(m.group(1)) if m else -1
    paras: dict[int, str] = {}
    for mm in re.finditer(r"(?m)^\[p(\d+)\] (.*)$", raw):
        p = int(mm.group(1))
        assert p not in paras, f"{name}: p{p} 重複"
        paras[p] = mm.group(2).rstrip()
    assert set(paras) == set(range(1, len(paras) + 1)), f"{name}: 段號不連續"
    assert len(paras) == declared, f"{name}: 宣告 {declared} 段，實得 {len(paras)} 段"
    return paras, declared


def split_head(t: str) -> tuple[str, str]:
    m = re.match(r"^([^：:]+)[：:](.+)$", t)
    assert m, f"無法切出標題：{t[:40]}"
    return m.group(1), m.group(2)


def build(name: str) -> dict:
    items = PLAN[name]
    paras, declared = parse_paras(name)
    used = Counter(p for _, p in items)

    # 斷言：每個 pN 恰好使用一次，且覆蓋全部段號
    for p in range(1, declared + 1):
        assert used[p] == 1, f"{name}: p{p} 使用 {used[p]} 次"
    assert set(used) == set(range(1, declared + 1))

    suffix = name.split("_")[-1]
    assert paras[1] == suffix, f"{name}: p1「{paras[1]}」≠ 頁名「{suffix}」"

    out: list[str] = []
    prev_field = False
    heads = Counter()
    split_removed = 0
    rows: list[list] = []          # [label, p_first, p_last]
    label: str | None = None
    front_fields: list[str] = []

    def push(text: str, is_field: bool) -> None:
        nonlocal prev_field
        if out:
            out.append("\n" if (prev_field and is_field) else "\n\n")
        out.append(text)
        prev_field = is_field

    def mark(p: int, is_front: bool = False, field: str | None = None) -> None:
        if rows and rows[-1][0] == label and rows[-1][2] == p - 1:
            rows[-1][2] = p
        else:
            rows.append([label, p, p])
        if is_front and field and field not in front_fields:
            front_fields.append(field)

    h2 = ""
    h3 = ""

    for kind, p in items:
        t = paras[p]
        if kind == "1":
            push("# " + t, False)
            heads[1] += 1
            h2 = h3 = ""
            label = "（頁名）"
            mark(p)
        elif kind == "f":
            push(t, True)
            fname = re.split(r"[：:]", t, 1)[0]
            if h2:
                label = h2
            else:
                label = "FRONT"
                mark(p, True, fname)
                continue
            mark(p)
        elif kind == "2":
            push("## " + t, False)
            heads[2] += 1
            h2 = "## " + t
            h3 = ""
            label = h2
            mark(p)
        elif kind == "s":
            nm, body = split_head(t)
            split_removed += 1
            push("## " + nm, False)
            heads[2] += 1
            h2 = "## " + nm
            h3 = ""
            label = h2
            mark(p)
            push(body, False)
        elif kind == "3":
            nm, body = split_head(t)
            split_removed += 1
            push("### " + nm, False)
            heads[3] += 1
            h3 = nm
            label = f"{h2[3:]}／### {nm}"
            mark(p)
            push(body, False)
        elif kind == "p":
            push(t, False)
            if not h2:
                label = "FRONT"
                mark(p)
            else:
                label = f"{h2[3:]}／### {h3}" if h3 else h2
                mark(p)
        else:
            raise AssertionError(kind)

    # 前置欄位合併成一列
    merged: list[list] = []
    for r in rows:
        if r[0] == "FRONT":
            if merged and merged[-1][0] == "FRONT":
                merged[-1][2] = r[2]
            else:
                merged.append(["FRONT", r[1], r[2]])
        else:
            merged.append(r)

    def pspan(a: int, b: int) -> str:
        return f"p{a}" if a == b else f"p{a}–p{b}"

    table = ["| 輸出位置 | 原文段號 |", "|---|---|"]
    for lab, a, b in merged:
        if lab == "FRONT":
            lab = "（頁首）" + "／".join(front_fields)
        table.append(f"| {lab} | {pspan(a, b)} |")

    tail = ["---", "", "## 段號對照", ""] + table + [""]
    tail.append(
        f"轉換記帳：新增標題 {sum(heads.values())} 個"
        f"（`#` {heads[1]}、`##` {heads[2]}、`###` {heads[3]}）；"
        f"移除分隔冒號 {split_removed} 個（`特性名：內容` 升標題時之「：」）；"
        f"其餘 0 改動、0 摘要、0 合併。"
    )
    note = NOTES.get(name)
    if note:
        tail += ["", "## 待確認", "", note]

    text = "".join(out) + "\n\n" + "\n".join(tail) + "\n"

    # 自我檢查：字元多重集守恆
    src = (BASE / "in" / f"{name}.txt").read_text(encoding="utf-8")
    src = re.sub(r"(?m)^\[p\d+\]\s*", "", src)
    src = re.sub(r"(?m)^#.*$", "", src)
    body = text.split("段號對照")[0]
    missing = sum((norm(src) - norm(body)).values())
    extra = sum((norm(body) - norm(src)).values())
    assert missing == 0 and extra == 0, f"{name}: 缺失 {missing} 多餘 {extra}"

    (BASE / "out" / f"{name}.md").write_text(text, encoding="utf-8")
    return {
        "name": name,
        "paras": declared,
        "missing": missing,
        "extra": extra,
        "h1": heads[1],
        "h2": heads[2],
        "h3": heads[3],
        "splits": split_removed,
    }


def main() -> None:
    print(f"{'頁面':20s}{'段數':>5s}{'缺':>4s}{'多':>4s}{'h1':>4s}{'h2':>4s}{'h3':>4s}{'冒號':>5s}")
    total = 0
    for name in PLAN:
        r = build(name)
        total += r["paras"]
        print(f"{name.split('_')[-1]:20s}{r['paras']:5d}{r['missing']:4d}{r['extra']:4d}"
              f"{r['h1']:4d}{r['h2']:4d}{r['h3']:4d}{r['splits']:5d}")
    print(f"\n共 {len(PLAN)} 頁／{total} 段，全部 0 缺失 0 多餘")


if __name__ == "__main__":
    main()
