#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""規則書批次閱讀（v2）：預設全文，不丟任何段落；只「標記」範例。

用法：
  python build/read_rules.py 規則/戰鬥相關/不良狀態              # 全文，範例加 [範例] 標記
  python build/read_rules.py 規則/戰鬥相關/不良狀態 --skip-examples
  python build/read_rules.py 規則/戰鬥相關/不良狀態 --limit 80   # 截斷並標示
  python build/read_rules.py 規則/戰鬥相關/不良狀態 --topics     # 只列小節標題

設計原則：
  - 不因開頭是「玩家」「ST：」就丟掉段落（那可能夾帶規則），只標記不刪除。
  - 任何截斷都會顯示 [截斷 a/b]。
  - 檔尾印出「段落數 / 字數 / 標記數」，讓讀者知道有沒有漏看。
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rule_digest as R  # noqa: E402

DIALOGUE = re.compile(r"^(ST|ST\s*[：:]|玩家|[^\s：:]{1,6}\s*[（(]玩家|例|舉例|範例|如：)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--skip-examples", action="store_true")
    ap.add_argument("--topics", action="store_true")
    args = ap.parse_args()

    blocks = R.parse_blocks(args.path)
    total = sum(len(t) for _, _, t in blocks)
    marked = sum(1 for _, _, t in blocks if DIALOGUE.match(t))
    print(f"== {args.path} | {len(blocks)} 段 / {total} 字 | 範例標記 {marked} 段 ==")

    if args.topics:
        for no, off, text in blocks:
            if len(text) <= 14 and not text.startswith("="):
                print(f"[p{no}] {text}")
        return

    for no, off, text in blocks:
        flag = DIALOGUE.match(text)
        if flag and args.skip_examples:
            continue
        tag = "[範例] " if flag else ""
        if args.limit and len(text) > args.limit:
            print(f"[p{no}] {tag}{text[:args.limit]}  [截斷 {args.limit}/{len(text)} 字]")
        else:
            print(f"[p{no}] {tag}{text}")


if __name__ == "__main__":
    main()
