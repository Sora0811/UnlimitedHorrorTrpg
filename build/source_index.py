#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""產生規則書來源索引：每頁的段落編號 → 標籤／小節／首句，供報告引用。"""
from __future__ import annotations

import io
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rule_digest as R  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "work" / "rules-research"


def main():
    pages = []
    for dp, _, fs in __import__("os").walk(ROOT / "Resource" / "規則"):
        if "index.html" in fs:
            rel = str(Path(dp).relative_to(ROOT / "Resource")).replace("\\", "/")
            pages.append(rel)
    pages.sort()

    lines = ["# 2.34 規則書來源索引", "",
             "> 段落編號對應 `Resource/<路徑>/index.html` 的第 N 個 `<p>` 區塊（由 `build/rule_digest.py` 解析）。",
             "> 只列出「定義型」「小節型」段落；一般敘述與範例不列。", ""]
    total = 0
    for rel in pages:
        ps = R.paragraphs(rel)
        rows = []
        for i, p in enumerate(ps, 1):
            short = len(p) <= 14 and not p.startswith("=")
            lab = re.match(r"^([^：:]{1,14})[：:]", p)
            if short:
                rows.append((i, "小節", p.strip()))
            elif lab and len(lab.group(1)) >= 2:
                rows.append((i, "定義", p[:40]))
        if not rows:
            continue
        total += len(rows)
        lines.append(f"## {rel}（{len(ps)} 段，索引 {len(rows)} 條）")
        lines.append("")
        lines.append("| 段 | 類型 | 內容 |")
        lines.append("|---:|---|---|")
        for i, kind, text in rows[:40]:
            lines.append(f"| {i} | {kind} | {text.replace('|', '｜')} |")
        if len(rows) > 40:
            lines.append(f"| … | | 其餘 {len(rows)-40} 條略 |")
        lines.append("")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "SOURCE-INDEX.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"索引 {len(pages)} 頁、{total} 條 → {OUT/'SOURCE-INDEX.md'}")


if __name__ == "__main__":
    main()
