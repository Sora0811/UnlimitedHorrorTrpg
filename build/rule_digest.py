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


def parse_strays(rel):
    """回傳不在任何 <p>…</p> 內的 HTML 游離文字：[(錨段號, 子序, 字元位移, 文字), ...]。

    子段號寫作 p{錨}+{子序}；錨段號為該游離文字之前最後一個 <p> 的段號（0 = 在第一個 <p> 之前）。
    游離文字以 <br> 及區塊收尾標籤切成多行，每行一個片段。
    """
    path = RES / rel / "index.html"
    raw = io.open(path, "rb").read()
    html = raw.decode("utf-8", "replace")
    spans = [(m.start(), m.end()) for m in re.finditer(r"(?is)<p[^>]*>(.*?)</p\s*>", html)]
    # 有效段落（與 parse_blocks 同編號）：只用於錨定段號
    valid = []
    for m in re.finditer(r"(?is)<p[^>]*>(.*?)</p\s*>", html):
        body = m.group(1)
        text = re.sub(r"(?is)<br\s*/?>", "\n", body)
        text = re.sub(r"(?is)<[^>]+>", " ", text)
        text = (text.replace("&nbsp;", " ").replace("&amp;", "&")
                    .replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"'))
        text = re.sub(r"[ \t\u3000]+", " ", text).strip()
        if not text or re.fullmatch(r"[=\-—_·．.\s]+", text):
            continue
        valid.append((len(valid) + 1, m.start()))
    head_end = html.lower().find("</head>")
    body_start = html.lower().find("<body")
    start0 = max(head_end + 7, body_start if body_start >= 0 else 0)
    covered = [False] * len(html)
    for a, b in spans:
        for k in range(a, b):
            covered[k] = True
    # 取游離區間
    gaps = []
    pos = start0
    for a, b in spans:
        if a > pos:
            gaps.append((pos, a))
        pos = max(pos, b)
    if pos < len(html):
        gaps.append((pos, len(html)))
    out = []
    cnt = {}  # 同一錨段的子序號跨 gap 累加（修：同錨多段游離不再都叫 pN+1）
    for ga, gb in gaps:
        seg = "".join(html[k] if (k < len(covered) and not covered[k]) else " " for k in range(ga, gb))
        seg = re.sub(r"(?is)<(script|style|title)[^>]*>.*?</\1>", "", seg)
        # 去掉標籤但保留換行
        seg = re.sub(r"(?is)<br\s*/?>", "\n", seg)
        seg = re.sub(r"(?is)</(div|td|tr|p|li|h[1-6])\s*>", "\n", seg)
        seg = re.sub(r"(?is)<[^>]+>", " ", seg)
        seg = (seg.replace("&nbsp;", " ").replace("&amp;", "&")
                   .replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"'))
        anchor = max([n for n, a in valid if a < ga], default=0)
        k = cnt.get(anchor, 0)
        for line in seg.split("\n"):
            line = re.sub(r"[ \t\u3000]+", " ", line).strip()
            if not line or re.fullmatch(r"[=\-—_·．.\s]+", line):
                continue
            k += 1
            cnt[anchor] = k
            out.append((anchor, k, ga, line))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--strays", action="store_true", help="另列 HTML 游離文字（子段號 pN+k）")
    ap.add_argument("--limit", type=int, default=0, help="每段最大字數；0=全文")
    ap.add_argument("--p", type=int, help="只顯示第 N 段（附前後各 1 段）")
    ap.add_argument("--context", type=int, default=1, help="搭配 --p 的前後段數")
    ap.add_argument("--labels", action="store_true")
    args = ap.parse_args()

    blocks = parse_blocks(args.path)
    total_chars = sum(len(t) for _, _, t in blocks)
    print(f"== {args.path} | {len(blocks)} 段 / {total_chars} 字 ==")
    if args.strays:
        strays = parse_strays(args.path)
        print(f"-- HTML 游離文字 {len(strays)} 段（子段號 pN+k）--")
        for a, k, off, t in strays:
            print(f"[p{a}+{k}] {t}")
        print("-- end --")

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
