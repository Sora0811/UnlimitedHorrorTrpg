#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""案例結構摘要：階級標題、價格、屬性、特性、特殊 逐級列出。"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rule_digest as R  # noqa: E402

CASES = [
    "資源/改造/科技本質改造/逆生命樹程序體：機殼",
    "資源/改造/科技本質改造/人機改造/總綱",
    "資源/改造/科技本質改造/機裝體",
    "資源/改造/特異本質改造/蟲族改造/基礎基因",
    "資源/改造/特異本質改造/太陽階梯",
    "資源/改造/特異本質改造/貝薩因都",
]

LEVEL_RE = re.compile(r"^[DCBAS]{1,2}\s*級|^第[一二三四五六七八九十]+層|^第[一二三四五六七八九十]+階")
FIELDS = ("價格", "屬性", "能量池", "技能樹", "特性", "特殊", "前提")


def main():
    for rel in CASES:
        blocks = R.parse_blocks(rel)
        print(f"\n## {rel}（{len(blocks)} 段）")
        for no, off, text in blocks:
            if LEVEL_RE.match(text) and len(text) <= 22:
                print(f"\n### [p{no}] {text}")
                continue
            m = re.match(r"^(%s)[：:]\s*(.*)$" % "|".join(FIELDS), text)
            if m and len(m.group(2)) <= 90:
                print(f"  - {m.group(1)}：{m.group(2)}")
        # 兌換結構關鍵句
        print("  ※ 結構關鍵句：")
        for no, off, text in blocks:
            if re.search(r"必須全部|每級有|每種選項|只能選擇|無法同時|差價|同部位|同一部位|擇一", text):
                print(f"    [p{no}] {text[:110]}")


if __name__ == "__main__":
    main()
