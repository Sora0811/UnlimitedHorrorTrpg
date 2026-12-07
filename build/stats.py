#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""統計单一来源：所有文件引用的資源書數字都從這裡產生。

輸出 work/quality/STATS.json，並印出摘要。
"""
from __future__ import annotations

import io
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rebuild_resources as v5  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "md-v2"

LEVEL_RE = re.compile(r"^[DCBAS]{1,3}\s*級|^第[一二三四五六七八九十百]+層|^\d+\s*(?:[~～\-]\s*\d+)?\s*級")


def main():
    st = Counter()
    for rel in v5.all_pages():
        nodes, info = v5.build_nodes(
            v5.parse_blocks(io.open(v5.RES / rel / "index.html", encoding="utf-8").read()),
            rel.split("/")[-1])
        st["pages"] += 1
        st["entries"] += info["entries"]
        st["multi_pages"] += 1 if info["multi"] else 0
        for n in nodes:
            if n.kind == "h":
                st["headings"] += 1
                if LEVEL_RE.match(n.a):
                    st["level_headings"] += 1
            elif n.kind == "table":
                st["tables"] += 1
                st["table_rows"] += len(n.a)

    # 修正驗證：純數字價格（意識：8 誤判）應為 0
    bad_price = 0
    for dp, _, fs in __import__("os").walk(OUT / "資源"):
        for f in fs:
            if not f.endswith(".md"):
                continue
            for line in io.open(Path(dp) / f, encoding="utf-8"):
                if re.match(r"^價格：\s*\d+\s*$", line.strip()):
                    bad_price += 1

    stats = {
        "generated": "2026-12-07",
        "pages": st["pages"],
        "entries": st["entries"],
        "multi_pages": st["multi_pages"],
        "single_pages": st["pages"] - st["multi_pages"],
        "headings": st["headings"],
        "level_headings": st["level_headings"],
        "tables": st["tables"],
        "table_rows": st["table_rows"],
        "pure_number_price_lines": bad_price,
    }
    out = ROOT / "work" / "quality" / "STATS.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(stats, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
