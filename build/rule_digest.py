#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""規則書閱讀工具（v2）：段落解析、HTML 位置溯源、截斷狀態透明。

用法：
  python build/rule_digest.py 規則/序/核心規則              # 全文（預設不截斷）
  python build/rule_digest.py 規則/序/核心規則 --limit 80   # 截斷，並標示 [截斷]
  python build/rule_digest.py 規則/序/核心規則 --p 12       # 只看第 12 段（附前後文）
  python build/rule_digest.py 規則/序/核心規則 --labels     # 只列標籤句

輸出每段格式：
  [p12 @3456] 內文…          ← @3456 為該 <p> 在 index.html 中的位元組位移
  p12 若被截斷，會顯示 [截斷 34/210 字]
"""
from __future__ import annotations

import argparse
import io
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "Resource"


def parse_blocks(rel):
    """回傳 [(序號, html 位移, 文字)]；位移可回到原始 HTML 定位。"""
    path = RES / rel / "index.html"
    raw = io.open(path, "rb").read()
    html = raw.decode("utf-8", "replace")
    blocks = []
    for m in re.finditer(r"(?is)<p[^>]*>(.*?)</p\s*>", html):
        body = m.group(1)
        text = re.sub(r"(?is)<br\s*/?>", "\n", body)
        text = re.sub(r"(?is)<[^>]+>", " ", text)
        text = (text.replace("&nbsp;", " ").replace("&amp;", "&")
                    .replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"'))
        text = re.sub(r"[ \t\u3000]+", " ", text).strip()
        if not text or re.fullmatch(r"[=\-—_·．.\s]+", text):
            continue
        # 位元組位移（以 UTF-8 編碼計算，供精確溯源）
        offset = len(html[:m.start()].encode("utf-8"))
        blocks.append((len(blocks) + 1, offset, text))
    return blocks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--limit", type=int, default=0, help="每段最大字數；0=全文")
    ap.add_argument("--p", type=int, help="只顯示第 N 段（附前後各 1 段）")
    ap.add_argument("--context", type=int, default=1, help="搭配 --p 的前後段數")
    ap.add_argument("--labels", action="store_true")
    args = ap.parse_args()

    blocks = parse_blocks(args.path)
    total_chars = sum(len(t) for _, _, t in blocks)
    print(f"== {args.path} | {len(blocks)} 段 / {total_chars} 字 ==")

    sel = blocks
    if args.p:
        sel = [b for b in blocks if abs(b[0] - args.p) <= args.context]

    shown = 0
    for no, off, text in sel:
        if args.labels:
            m = re.match(r"^([^：:]{1,14})[：:]", text)
            if not m:
                continue
            body = text
        else:
            body = text
        if args.limit and len(body) > args.limit:
            print(f"[p{no} @{off}] {body[:args.limit]}  [截斷 {args.limit}/{len(body)} 字]")
        else:
            print(f"[p{no} @{off}] {body}")
        shown += 1
    if shown and shown < len(sel):
        print(f"… 共 {len(sel)} 段，已顯示 {shown} 段（--labels 過濾）")


if __name__ == "__main__":
    main()
