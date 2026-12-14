#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""比對兩份 REG 紀錄的一致性（同頁不同代理）。

用法：python build/reg_compare.py A.md B.md
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

SEC = re.compile(r"^##\s*(\d)\.")


def sections(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    out, cur = {}, None
    for line in text.split("\n"):
        m = SEC.match(line.strip())
        if m:
            cur = m.group(1)
            out[cur] = []
        elif cur:
            out[cur].append(line)
    return {k: "\n".join(v).strip() for k, v in out.items()}


def tables(md: str) -> list[list[str]]:
    rows = []
    for line in md.split("\n"):
        s = line.strip()
        if s.startswith("|") and not re.match(r"^\|[\s\-:|]+\|$", s):
            cells = [c.strip() for c in s.strip("|").split("|")]
            rows.append(cells)
    return rows


def norm(s: str) -> str:
    s = re.sub(r"\s+", "", s)
    s = re.sub(r"[（(](雙|負|三|四|八)?特性[）)]", "", s)
    return s


def main():
    a, b = Path(sys.argv[1]), Path(sys.argv[2])
    sa, sb = sections(a), sections(b)
    print(f"== 比對 {a.name} ↔ {b.name}")
    for sec in sorted(set(sa) | set(sb)):
        ta, tb = tables(sa.get(sec, "")), tables(sb.get(sec, ""))
        ra = {tuple(norm(c) for c in row[:4]) for row in ta if len(row) >= 2}
        rb = {tuple(norm(c) for c in row[:4]) for row in tb if len(row) >= 2}
        only_a = ra - rb
        only_b = rb - ra
        same = len(ra & rb)
        print(f"§{sec}: A={len(ra)} 行, B={len(rb)} 行, 相同={same}, 僅A={len(only_a)}, 僅B={len(only_b)}")
        for r in list(only_a)[:4]:
            print("   僅A:", " | ".join(r)[:110])
        for r in list(only_b)[:4]:
            print("   僅B:", " | ".join(r)[:110])

    # 段號覆蓋比較
    pa = {int(x) for x in re.findall(r"p(\d+)", a.read_text(encoding="utf-8"))}
    pb = {int(x) for x in re.findall(r"p(\d+)", b.read_text(encoding="utf-8"))}
    print(f"\n段號引用：A={len(pa)} B={len(pb)} 交集={len(pa & pb)} "
          f"僅A={sorted(pa - pb)[:10]} 僅B={sorted(pb - pa)[:10]}")


if __name__ == "__main__":
    main()
