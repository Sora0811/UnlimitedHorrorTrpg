#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""REG 紀錄自動驗收：段號覆蓋、標記格數、名稱-價格同段。

用法：python build/reg_check.py <reg.md> [原文段數]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

WEIGHT = [
    (r"（?三正一負特性）?", (3, 1)),
    (r"（?雙負特性）?", (0, 2)),
    (r"（?正負特性）?", (1, 1)),
    (r"（?八特性）?", (8, 0)),
    (r"（?四特性）?", (4, 0)),
    (r"（?三特性）?", (3, 0)),
    (r"（?負特性）?", (0, 1)),
    (r"（?雙特性）?", (2, 0)),
]


def slots(text: str) -> tuple[int, int]:
    pos = neg = 0
    for pat, (p, n) in WEIGHT:
        hits = len(re.findall(pat, text))
        if hits:
            pos += p * hits
            neg += n * hits
    return pos, neg


def main():
    path = Path(sys.argv[1])
    text = path.read_text(encoding="utf-8")

    # 段號覆蓋
    nums: set[int] = set()
    for a, b in re.findall(r"[p§](\d+)\s*[–\-~～]\s*[p§]?(\d+)", text):
        a, b = int(a), int(b)
        if a <= b and b - a < 2000:
            nums.update(range(a, b + 1))
    for n in re.findall(r"[p§](\d+)", text):
        nums.add(int(n))

    total = int(sys.argv[2]) if len(sys.argv) > 2 else max(nums) if nums else 0
    missing = [i for i in range(1, total + 1) if i not in nums] if total else []
    print(f"段號：引用 {len(nums)} 個；上限 {total}；缺 {len(missing)}"
          + (f" → {missing[:15]}" if missing else ""))

    # 標記格數：優先解析 §3 表格的標記欄，其次退回文字
    pos = neg = 0
    named = 0
    m3 = re.search(r"## 3\..*?(?=\n## |\Z)", text, re.S)
    if m3:
        rows = [l for l in m3.group(0).split("\n") if l.strip().startswith("|") and "---" not in l]
        for r in rows[1:]:
            cells = [c.strip() for c in r.strip().strip("|").split("|")]
            if len(cells) >= 3:
                named += 1
                p_, n_ = slots(cells[2])
                if (p_, n_) == (0, 0):
                    p_ = 1
                pos += p_
                neg += n_
    else:
        for b in re.findall(r"(?:特性[：:])(.{0,400})", text):
            p_, n_ = slots(b)
            pos += p_
            neg += n_
    print(f"特性：名稱 {named}；格數 正 {pos}／負 {neg}")

    # 名稱-價格同段（§5 表格）
    m = re.search(r"## 5\..*?(?=\n## |\Z)", text, re.S)
    if m:
        rows = [l for l in m.group(0).split("\n") if l.strip().startswith("|")]
        has_price = sum(1 for r in rows if re.search(r"\+?\d+|D\+|C\+|B\+|A\+|S\+|無", r))
        print(f"§5 表格行 {len(rows)}；含價格/無 標記 {has_price}")

    # 未解
    m7 = re.search(r"## 7\..*?(?=\n## |\Z)", text, re.S)
    if m7:
        items = re.findall(r"(?m)^\s*(?:[-|]\s*)?\d*", m7.group(0))
        rows = [l for l in m7.group(0).split("\n") if l.strip().startswith(("|", "-"))]
        print(f"§7 未解條目：{len(rows)}")


if __name__ == "__main__":
    main()
