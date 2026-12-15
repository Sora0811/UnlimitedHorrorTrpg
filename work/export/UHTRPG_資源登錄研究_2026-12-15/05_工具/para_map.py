#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""規則頁段號對照：不含空段序（§N）↔ 含空段序（pN）。

用法：python build/para_map.py 規則/特殊規則部分/撰寫規則
輸出：work/experiment/v6/PARA-MAP-<頁名>.md（前 40 列）＋ console 統計
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    rel = sys.argv[1] if len(sys.argv) > 1 else "規則/特殊規則部分/撰寫規則"
    html = (ROOT / "Resource" / rel / "index.html").read_text(encoding="utf-8", errors="replace")
    paras = re.findall(r"<P[^>]*>(.*?)</P>", html, re.S | re.I)
    rows = []
    p_no = 0
    dense = 0
    for raw in paras:
        p_no += 1
        text = re.sub(r"<[^>]+>", "", raw)
        text = re.sub(r"&nbsp;", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        if text:
            dense += 1
            rows.append((dense, p_no, text))

    out = [f"# 段號對照：{rel}", "",
           f"- `<P>` 總數：{len(paras)}",
           f"- 非空段（§序）：{len(rows)}",
           f"- 空段：{len(paras) - len(rows)}",
           "", "| §（不含空段） | p（含空段） | 文字節錄 |", "|---|---|---|"]
    for d, p, t in rows[:400]:
        out.append(f"| §{d} | p{p} | {t[:44].replace('|', '｜')} |")
    path = ROOT / "work" / "experiment" / "v6" / f"PARA-MAP-{Path(rel).name}.md"
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"{rel}: <P>={len(paras)} 非空={len(rows)} 空={len(paras)-len(rows)} → {path.name}")
    if rows:
        print(f"  首：§{rows[0][0]}=p{rows[0][1]}  末：§{rows[-1][0]}=p{rows[-1][1]}")


if __name__ == "__main__":
    main()
