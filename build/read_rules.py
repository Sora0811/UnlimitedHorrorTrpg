#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""規則書批次閱讀：過濾範例段，輸出規則文字。

用法：python build/read_rules.py 規則/戰鬥相關/生命、意志力與能量池 [limit]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rule_digest as R  # noqa: E402

EXAMPLE_START = ("例：", "舉例", "如：", "ST：", "玩家", "（本段", "例如", "假定")


def main():
    path = sys.argv[1]
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 85
    ps = R.paragraphs(path)
    print(f"== {path} | {len(ps)} 段 ==")
    for i, p in enumerate(ps, 1):
        if p.startswith(EXAMPLE_START):
            continue
        if p.startswith("="):
            continue
        print(f"{i:3d} {p[:limit]}")


if __name__ == "__main__":
    main()
