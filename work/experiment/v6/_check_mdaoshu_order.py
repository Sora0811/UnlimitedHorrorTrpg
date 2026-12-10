#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""強檢查（順序也驗）：把 out 的正文按行攤平、去掉 # 標記與空行，
應與原文 [p1]..[pN] 逐字串接結果完全相同——不只多重集相等，順序也必須一致。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

BASE = Path(r"D:\Codex\UHTRPG rulebook\work\experiment\v6")
NAMES = [
    "資源_魔導書_生化實驗室流漿手冊",
    "資源_魔導書_抱朴子",
    "資源_魔導書_天之滅龍魔導書",
]

ok = True
for name in NAMES:
    src_lines = []
    for line in (BASE / "in" / f"{name}.txt").read_text(encoding="utf-8").split("\n"):
        m = re.match(r"^\[p(\d+)\]\s*(.*)$", line)
        if m:
            src_lines.append(m.group(2).rstrip())
    src = "".join(src_lines)

    full = (BASE / "out" / f"{name}.md").read_text(encoding="utf-8")
    body = full.split("\n## 段號對照")[0]
    got_lines = []
    for line in body.split("\n"):
        if not line.strip():
            continue
        if line.startswith("#"):
            got_lines.append(re.sub(r"^#+\s*", "", line))
        else:
            got_lines.append(line)
    got = "".join(got_lines)

    same = src == got
    print(f"{name}: 逐字串接相同={same}  src={len(src)}字 / out={len(got)}字")
    if not same:
        ok = False
        for i, (a, b) in enumerate(zip(src, got)):
            if a != b:
                print(f"  首個差異 @{i}: src={src[i-30:i+30]!r} / out={got[i-30:i+30]!r}")
                break

# 標題層級不跳階
for name in NAMES:
    body = (BASE / "out" / f"{name}.md").read_text(encoding="utf-8").split("\n## 段號對照")[0]
    lv = [len(m.group(1)) for m in re.finditer(r"(?m)^(#+)\s", body)]
    seen, bad = 1, []
    for i, L in enumerate(lv):
        if L > seen + 1:
            bad.append((i, L))
        seen = max(seen, L)
    print(f"{name}: h1 數={lv.count(1)} 層級序列 OK={not bad} {bad if bad else ''}")

sys.exit(0 if ok else 1)
