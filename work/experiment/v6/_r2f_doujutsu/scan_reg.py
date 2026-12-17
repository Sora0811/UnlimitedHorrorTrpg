#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R2f 臨時工具：列出 27 份 REG 的 §2／§6 列首與 §7 列數。"""
import re
from pathlib import Path

REG = Path(r"D:\Codex\UHTRPG rulebook\work\experiment\v6\reg")
NAMES = [
    "寫輪眼", "六道輪迴眼", "狂氣之瞳", "見稽古之瞳", "金橙之瞳", "邪王真眼", "塑命瞳",
    "妖精眼", "銀白之瞳", "煉魂瞳", "鷹眼視覺", "殲滅眼", "黑與白之瞳", "看破之眼",
    "直死魔眼", "白眼", "幻視瞳", "赤與藍之瞳", "洞察之眼", "石化魔眼", "審判眼",
    "生命之眼", "遠與近之瞳", "超視", "螺旋魔眼", "瞳人語", "緋紅之眼",
]


def section(text, no):
    m = re.search(rf"^## {no}\. .*?(?=^## \d+\. |\Z)", text, re.M | re.S)
    return m.group(0) if m else ""


def rows(sec):
    out = []
    for line in sec.splitlines():
        if line.startswith("|") and not re.match(r"^\|\s*-+", line):
            cells = [c.strip() for c in line.strip("|").split("|")]
            out.append(cells)
    return out


for name in NAMES:
    p = REG / f"doujutsu_{name}.md"
    t = p.read_text(encoding="utf-8")
    s2 = rows(section(t, 2))
    s6 = rows(section(t, 6))
    s7 = rows(section(t, 7))
    lv2 = [r[0] for r in s2[2:]]
    lv6 = [r[0] for r in s6[2:]]
    print(f"{name}: §2 列首={lv2}")
    print(f"    §6 列首={lv6} ; §7 rows={len(s7[2:])}")
