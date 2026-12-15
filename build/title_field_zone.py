#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""稱號頁分區欄位頻率（頁首／等級區塊／技能樹），30 份樣本。"""
from __future__ import annotations

import random
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
import rule_digest as R  # noqa: E402

LV = re.compile(r"^[DCBASdcbas]{1,2}\s*級")
FIELD = re.compile(r"^([\u4e00-\u9fffA-Za-z]{1,6})\s*[：:]")

TEMPLATE_LEVEL = ["價格", "能量池", "技能樹", "特性", "特殊", "描述"]
KNOWN = set(TEMPLATE_LEVEL) | {"名稱", "本質", "前提", "總描述", "屬性", "效果", "分類", "限制", "稱號", "動作", "能耗", "射程", "持續", "目標", "範圍", "增幅", "研發", "升級"}


def main():
    root = ROOT / "Resource" / "資源" / "稱號"
    allp = [p.parent for p in root.rglob("index.html") if p.parent != root]
    random.seed(20261215)
    sample = random.sample(allp, 30)

    zone_counts = {"head": Counter(), "level": Counter(), "tree": Counter()}
    zone_pages = {"head": 0, "level": 0, "tree": 0}
    per = {}
    for d in sample:
        rel = str(d.relative_to(ROOT / "Resource")).replace("\\", "/")
        paras = [re.sub(r"\s+", " ", t).strip() for _, _, t in R.parse_blocks(rel) if t.strip()]
        zone = "head"
        seen = {"head": set(), "level": set(), "tree": set()}
        for t in paras:
            if zone == "head" and LV.match(t):
                zone = "level"
            if zone == "level" and re.match(r"^技能樹\s*[：:]?\s*$", t):
                zone = "tree"
                continue
            m = FIELD.match(t)
            if m and m.group(1) in KNOWN:
                seen[zone].add(m.group(1))
        for z in ("head", "level", "tree"):
            if seen[z]:
                zone_pages[z] += 1
            for f in seen[z]:
                zone_counts[z][f] += 1
        per[d.name] = {z: sorted(seen[z]) for z in seen}

    print(f"樣本 {len(sample)}")
    for z in ("head", "level", "tree"):
        print(f"\n== {z}（有標籤的頁數 {zone_pages[z]}）")
        for f, n in zone_counts[z].most_common():
            print(f"  {f:6} {n:3}/{len(sample)}")

    # 模板欄位 vs 實際
    print("\n== 模板等級欄位出現率（任何區）")
    for f in TEMPLATE_LEVEL:
        n = sum(zone_counts[z][f] for z in zone_counts)
        print(f"  {f:6} {n:3}")


if __name__ == "__main__":
    main()
