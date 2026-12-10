#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v6 實驗：抽出 16 頁 + 血族的原始文字，供代理閱讀；並提供驗證器。

目錄：
  work/experiment/v6/in/   原文（每段一行，附段號）
  work/experiment/v6/out/  代理產出（每個頁面一個 .md）
  work/experiment/v6/spec.md  目標格式
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rule_digest as R  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "work" / "experiment" / "v6"

PAGES = [
    "資源/技藝/其他能力/六法聚合法",
    "資源/能量池/元氣",
    "資源/血統/一次性血統/亞維",
    "資源/瞳術/六道輪迴眼",
    "資源/專長/互動系專長",
    "資源/物品/物品附魔與改造/材質改造",
    "資源/改造/特異本質改造/One·for·All",
    "資源/改造/特異本質改造/X戰警系列/死侍",
    "資源/稱號/光明類/福音傳道者",
    "資源/稱號/刺客類/唐門",
    "資源/魔導書/恩至尊魔法師手札",
    "資源/物品/物品附魔與改造/物品改造",
    "資源/能量池/內力/內力心法",
    "資源/血統/一次性血統/使徒系列",
    "資源/修真/三生命運紫闕天書",
    "資源/技藝/其他能力/一次性能力合集",
    "資源/血統/黑暗生物/血族",
]


def dump(rel: str) -> tuple[int, int]:
    blocks = R.parse_blocks(rel)
    name = rel.replace("/", "_")
    lines = [f"# 原文：{rel}", f"# 段落數：{len(blocks)}", ""]
    for no, _, text in blocks:
        t = re.sub(r"\s+", " ", text).strip()
        if t:
            lines.append(f"[p{no}] {t}")
    (BASE / "in" / f"{name}.txt").write_text("\n".join(lines), encoding="utf-8")
    return len(blocks), sum(len(l) for l in lines)


def main():
    for sub in ("in", "out"):
        (BASE / sub).mkdir(parents=True, exist_ok=True)
    rows = []
    for rel in PAGES:
        n, chars = dump(rel)
        rows.append({"page": rel, "paras": n, "chars": chars})
        print(f"{n:5d} 段 {chars:7d} 字  {rel.split('/')[-1]}")
    (BASE / "index.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print("→", BASE)


if __name__ == "__main__":
    main()
