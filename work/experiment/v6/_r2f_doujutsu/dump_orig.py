#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R2f 臨時工具：傾印 27 份瞳術原文段落到 _orig_dump.txt。"""
import io
import sys
from pathlib import Path

ROOT = Path(r"D:\Codex\UHTRPG rulebook")
sys.path.insert(0, str(ROOT / "build"))
import rule_digest as R  # noqa: E402

NAMES = [
    "寫輪眼", "六道輪迴眼", "狂氣之瞳", "見稽古之瞳", "金橙之瞳", "邪王真眼", "塑命瞳",
    "妖精眼", "銀白之瞳", "煉魂瞳", "鷹眼視覺", "殲滅眼", "黑與白之瞳", "看破之眼",
    "直死魔眼", "白眼", "幻視瞳", "赤與藍之瞳", "洞察之眼", "石化魔眼", "審判眼",
    "生命之眼", "遠與近之瞳", "超視", "螺旋魔眼", "瞳人語", "緋紅之眼",
]

OUT = Path(__file__).with_name("_orig_dump.txt")
lines = []
for name in NAMES:
    rel = f"資源/瞳術/{name}"
    blocks = R.parse_blocks(rel)
    strays = R.parse_strays(rel)
    lines.append(f"\n===== {name} || 段數 {len(blocks)} || 游離 {len(strays)} =====")
    for no, off, text in blocks:
        lines.append(f"[p{no}] {text}")
    for a, k, off, text in strays:
        lines.append(f"[p{a}+{k}] {text}")
OUT.write_text("\n".join(lines), encoding="utf-8")
print("wrote", OUT, "blocks", sum(1 for l in lines if l.startswith("[p")))
