#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""規則書閱讀輔助：把一頁拆成編號段落，可控制每段截斷長度。

用法：
  python build/rule_digest.py 規則/序/核心規則            # 每段 120 字
  python build/rule_digest.py 規則/序/核心規則 0          # 全文
  python build/rule_digest.py --labels 規則/屬性概述      # 只列標籤
"""
from __future__ import annotations

import argparse
import io
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "Resource"


def paragraphs(rel):
    html = io.open(RES / rel / "index.html", encoding="utf-8").read()
    body = re.split(r"(?i)</head>", html, 1)[-1]
    out = []
    for seg in re.split(r"(?i)</p\s*>", body):
        t = re.sub(r"<[^>]+>", " ", seg)
        t = t.replace("&nbsp;", " ").replace("&amp;", "&")
        t = re.sub(r"\s+", " ", t).strip()
        if t and not re.fullmatch(r"[=\-—_·．.\s]+", t):
            out.append(t)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("limit", nargs="?", type=int, default=120)
    ap.add_argument("--labels", action="store_true")
    args = ap.parse_args()

    ps = paragraphs(args.path)
    print(f"== {args.path} | {len(ps)} 段 ==")
    for i, p in enumerate(ps, 1):
        if args.labels:
            m = re.match(r"^([^：:]{1,14})[：:]", p)
            if not m:
                continue
            print(f"{i:3d} [{m.group(1)}] {p[:args.limit]}")
        else:
            print(f"{i:3d} {p[:args.limit] if args.limit else p}")


if __name__ == "__main__":
    main()
