#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v6 資源結構化轉寫：5 個瞳術頁。

規則：不手抄。所有輸出文字皆由 in/<頁名>.txt 的 [pN] 切片組裝，
斷言「每個 pN 恰好使用一次、且覆蓋全部段號」。

用法：python build/_v6_eyes_5pages.py <頁名>   # 例：資源_瞳術_白眼
      python build/_v6_eyes_5pages.py --all
"""
from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "work" / "experiment" / "v6"
IN = BASE / "in"
OUT = BASE / "out"
STRIP = re.compile(r"[#>*`|\-—–―－=：:\s]")

# ---------------------------------------------------------------- 版面定義
# ("h1", n) / ("h", level, n) : 由 pN 升標題（冒號前的字面即標題，冒號後為內文）
# ("f", n)                   : 欄位行（與相鄰 f/g 以單換行黏成一群）
# ("g", n)                   : 同 f，但語意上是黏附行（如數值列）
# ("p", n)                   : 獨立段落

L = {}

L["資源_瞳術_看破之眼"] = [
    ("h1", 1),
    ("f", 2), ("f", 3), ("f", 4), ("f", 5), ("f", 6), ("f", 7),
    ("p", 8), ("p", 9),
    ("h", 2, 10),
]

L["資源_瞳術_超視"] = [
    ("h1", 1), ("f", 2),
    ("h", 2, 3), ("f", 4), ("f", 5), ("f", 6), ("f", 7), ("f", 8), ("h", 3, 9),
    ("h", 2, 10), ("f", 11), ("f", 12), ("f", 13), ("f", 14), ("h", 3, 15),
    ("h", 2, 16), ("f", 17), ("f", 18), ("f", 19), ("f", 20), ("h", 3, 21),
    ("h", 2, 22), ("f", 23), ("f", 24), ("f", 25), ("f", 26), ("h", 3, 27), ("p", 28),
]

L["資源_瞳術_十字眼"] = [
    ("h1", 1), ("f", 2),
    ("p", 3), ("p", 4), ("p", 5), ("p", 6), ("p", 7), ("p", 8), ("p", 9),
    ("p", 10), ("p", 11), ("p", 12),
    # D級
    ("h", 2, 13), ("f", 14), ("f", 15), ("f", 16), ("f", 17), ("f", 18),
    ("h", 3, 19), ("p", 20),
    # C級
    ("h", 2, 21), ("f", 22), ("f", 23), ("f", 24), ("f", 25), ("f", 26),
    ("h", 3, 27),
    # B級
    ("h", 2, 28), ("f", 29), ("f", 30), ("f", 31), ("f", 32),
    ("h", 3, 33), ("p", 34),
    # A級
    ("h", 2, 35), ("f", 36), ("f", 37), ("f", 38), ("f", 39),
    ("h", 3, 40),
    # D級十字眼技能樹
    ("h", 2, 41),
    ("h", 3, 42), ("f", 43), ("f", 44), ("f", 45), ("f", 46),
    ("h", 3, 47), ("f", 48), ("f", 49), ("f", 50), ("f", 51),
    ("h", 3, 52), ("f", 53), ("f", 54), ("f", 55), ("f", 56), ("f", 57),
    ("h", 3, 58), ("f", 59), ("f", 60), ("f", 61), ("f", 62), ("f", 63),
    ("f", 64), ("f", 65), ("f", 66), ("f", 67),
    # C級技能樹
    ("h", 2, 68),
    ("h", 3, 69), ("f", 70), ("f", 71), ("f", 72), ("f", 73),
    ("h", 3, 74), ("f", 75), ("f", 76), ("f", 77), ("f", 78), ("f", 79),
    ("f", 80), ("f", 81), ("f", 82), ("p", 83),
    ("h", 3, 84), ("f", 85), ("f", 86), ("f", 87), ("f", 88), ("f", 89),
    ("f", 90), ("f", 91), ("f", 92), ("f", 93), ("p", 94), ("p", 95),
    # B級技能樹
    ("h", 2, 96),
    ("h", 3, 97), ("f", 98), ("f", 99), ("f", 100), ("f", 101),
]

L["資源_瞳術_白眼"] = [
    ("h1", 1), ("f", 2), ("p", 3), ("f", 4),
    # D級
    ("h", 2, 5), ("f", 6), ("f", 7), ("f", 8), ("f", 9), ("f", 10),
    ("h", 3, 11), ("h", 3, 12), ("p", 13),
    # C級
    ("h", 2, 14), ("f", 15), ("f", 16), ("f", 17), ("f", 18),
    ("h", 3, 19), ("p", 20), ("p", 21),
    # B級
    ("h", 2, 22), ("f", 23), ("f", 24), ("f", 25), ("f", 26),
    ("h", 3, 27), ("p", 28), ("p", 29),
    # A級
    ("h", 2, 30), ("f", 31), ("f", 32), ("f", 33), ("f", 34),
    ("h", 3, 35), ("p", 36), ("p", 37),
    ("h", 3, 38), ("p", 39),
    # 月之魔像（能力所提供的召喚物，完整規格但隸屬於該特性）
    ("h", 4, 40),
    ("f", 41), ("g", 42), ("g", 43), ("g", 44),
    ("f", 45), ("g", 46), ("g", 47),
    ("f", 48), ("f", 49), ("f", 50), ("f", 51), ("f", 52), ("f", 53), ("f", 54),
]

L["資源_瞳術_直死魔眼"] = [
    ("h1", 1), ("f", 2), ("p", 3), ("p", 4), ("p", 5), ("f", 6),
    ("p", 7), ("p", 8), ("p", 9), ("p", 10), ("p", 11), ("p", 12),
    ("p", 13), ("p", 14), ("p", 15),
    # D級
    ("h", 2, 16), ("f", 17), ("f", 18), ("f", 19), ("f", 20), ("f", 21),
    ("h", 3, 22), ("p", 23), ("p", 24), ("p", 25),
    # C級
    ("h", 2, 26), ("f", 27), ("f", 28), ("f", 29), ("f", 30),
    ("h", 3, 31), ("p", 32), ("p", 33), ("p", 34), ("p", 35),
    # B級
    ("h", 2, 36), ("f", 37), ("f", 38), ("f", 39), ("f", 40),
    ("h", 3, 41), ("p", 42), ("p", 43), ("p", 44), ("p", 45), ("p", 46),
    # A級
    ("h", 2, 47), ("f", 48), ("f", 49), ("f", 50), ("f", 51),
    ("h", 3, 52), ("p", 53), ("p", 54), ("p", 55), ("p", 56), ("p", 57),
    ("p", 58), ("p", 59),
    # S級
    ("h", 2, 60), ("f", 61), ("f", 62), ("f", 63), ("f", 64),
    ("h", 3, 65), ("p", 66), ("p", 67), ("p", 68), ("p", 69), ("p", 70),
    ("p", 71), ("p", 72), ("p", 73), ("p", 74),
]


# ---------------------------------------------------------------- 解析原文
def parse(name: str) -> tuple[dict[int, str], list[int]]:
    text = (IN / f"{name}.txt").read_text(encoding="utf-8")
    paras: dict[int, str] = {}
    order: list[int] = []
    for line in text.splitlines():
        m = re.match(r"^\[p(\d+)\]\s?(.*)$", line)
        if m:
            n = int(m.group(1))
            paras[n] = m.group(2)
            order.append(n)
    return paras, order


def src_norm(name: str) -> Counter:
    t = (IN / f"{name}.txt").read_text(encoding="utf-8")
    t = re.sub(r"(?m)^\[p\d+\]\s*", "", t)
    t = re.sub(r"(?m)^#.*$", "", t)
    return Counter(STRIP.sub("", t))


# ---------------------------------------------------------------- 組裝
def build(name: str) -> str:
    paras, order = parse(name)
    layout = L[name]
    used: Counter = Counter()
    colon_dropped: list[tuple[int, str]] = []

    body: list[str] = []
    field_buf: list[str] = []
    sections: list[dict] = []  # {"label","head_pn","content":[pn...]}
    cur: dict | None = None

    def flush_fields() -> None:
        nonlocal field_buf
        if field_buf:
            body.append("\n".join(field_buf))
            field_buf = []

    for item in layout:
        kind = item[0]
        if kind in ("h1", "h"):
            flush_fields()
            level = 1 if kind == "h1" else item[1]
            n = item[1] if kind == "h1" else item[2]
            text = paras[n]
            used[n] += 1
            i = text.find("：")
            if i == -1:
                head, rest = text, ""
            else:
                head, rest = text[:i], text[i + 1:]
                colon_dropped.append((n, "："))
            hl = "#" * level + " " + head.strip()
            body.append(hl)
            cur = {"label": hl, "head_pn": n, "content": []}
            sections.append(cur)
            if rest.strip():
                body.append(rest.strip())
        elif kind in ("f", "g"):
            n = item[1]
            used[n] += 1
            field_buf.append(paras[n].strip())
            cur["content"].append(n)  # type: ignore[index]
        elif kind == "p":
            flush_fields()
            n = item[1]
            used[n] += 1
            body.append(paras[n].strip())
            cur["content"].append(n)  # type: ignore[index]
        else:  # pragma: no cover
            raise ValueError(kind)
    flush_fields()

    # ---- 斷言：每段恰好使用一次，且覆蓋全部段號
    dup = [n for n, c in used.items() if c != 1]
    miss = [n for n in order if n not in used]
    extra = [n for n in used if n not in order]
    assert not dup, f"{name}: 重複使用 {sorted(dup)}"
    assert not miss, f"{name}: 未使用 {sorted(miss)}"
    assert not extra, f"{name}: 不存在的段號 {sorted(extra)}"
    assert len(used) == len(order), f"{name}: 段數不符"

    # ---- 段號對照
    toc = ["---", "", "## 段號對照", "", "| 輸出位置 | 原文段號 |", "|---|---|"]

    def rng(ns: list[int]) -> str:
        if not ns:
            return "—"
        lo, hi = min(ns), max(ns)
        return f"p{lo}" if lo == hi else f"p{lo}–p{hi}"

    for s in sections:
        label = s["label"]
        if label.startswith("# "):
            label = label + "（頁名）"
            clabel = "（頁首）前置欄位與描述"
        else:
            clabel = "（條目內容）"
        toc.append(f"| {label} | {rng([s['head_pn']])} |")
        if s["content"]:
            toc.append(f"| {clabel} | {rng(s['content'])} |")

    md = "\n\n".join(body) + "\n\n" + "\n".join(toc) + "\n"

    # ---- 自檢：字元多重集
    src = src_norm(name)
    got = Counter(STRIP.sub("", md.split("段號對照")[0]))
    missing = src - got
    extra_c = got - src
    assert not missing, f"{name}: 缺字 {dict(missing)}"
    print(f"  ✓ {name}: {len(order)} 段全數使用一次；缺字={sum(missing.values())} "
          f"多字={sum(extra_c.values())}；升標題移除冒號={len(colon_dropped)} 個"
          f"（p{[n for n, _ in colon_dropped]}）")
    return md


def main() -> None:
    args = sys.argv[1:]
    if not args:
        print("用法：python build/_v6_eyes_5pages.py <頁名>|--all")
        return
    names = list(L) if args[0] == "--all" else [a for a in args]
    for name in names:
        if name not in L:
            print(f"  × 未知頁名：{name}")
            continue
        md = build(name)
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / f"{name}.md").write_text(md, encoding="utf-8")
        print(f"  → 已寫入 out/{name}.md（{len(md)} 字元）")


if __name__ == "__main__":
    main()
