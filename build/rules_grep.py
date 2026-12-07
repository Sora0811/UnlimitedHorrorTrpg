#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""關鍵字檢索（研究線索用）：完整命中、上下文、來源定位。

用法：
  python build/rules_grep.py 數據點數
  python build/rules_grep.py 數據點數 --scope 資源 --context 2
  python build/rules_grep.py 武學推演 --all-hits --json out.json
  python build/rules_grep.py 白刃等級數 --pages

輸出每筆：頁面 ｜ 段號 @位移 ｜ 上下文（前後各 N 段）｜ 命中句全文。
本工具只提供檢索結果，不判定類別；類別由研究者在完整閱讀後決定。
"""
from __future__ import annotations

import argparse
import io
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rule_digest as R  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "Resource"


def pages(scope):
    out = []
    for section in scope:
        base = RES / section
        if not base.is_dir():
            continue
        for dp, _, fs in __import__("os").walk(base):
            if "index.html" in fs:
                out.append(str(Path(dp).relative_to(RES)).replace("\\", "/"))
    return sorted(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("keyword")
    ap.add_argument("--scope", nargs="+", default=["規則", "資源"])
    ap.add_argument("--context", type=int, default=1, help="前後段數")
    ap.add_argument("--limit-pages", type=int, default=0)
    ap.add_argument("--json")
    ap.add_argument("--pages", action="store_true")
    args = ap.parse_args()

    hits = []
    for rel in pages(args.scope):
        blocks = R.parse_blocks(rel)
        for idx, (no, off, text) in enumerate(blocks):
            if args.keyword not in text:
                continue
            ctx = blocks[max(0, idx - args.context): idx + args.context + 1]
            hits.append({"page": rel, "paragraph": no, "offset": off,
                         "text": text,
                         "context": [{"paragraph": c[0], "text": c[2]} for c in ctx]})

    by_page = {}
    for h in hits:
        by_page.setdefault(h["page"], []).append(h)

    if args.pages:
        for p, hs in by_page.items():
            print(f"{len(hs):3d}  {p}")
        print(f"\n命中 {len(hits)} 處，分布 {len(by_page)} 頁")
    else:
        for p, hs in list(by_page.items())[: args.limit_pages or None]:
            print(f"\n=== {p}（{len(hs)} 處）===")
            for h in hs:
                print(f"[p{h['paragraph']} @{h['offset']}] {h['text']}")
                for c in h["context"]:
                    if c["paragraph"] != h["paragraph"]:
                        print(f"    · p{c['paragraph']}: {c['text'][:80]}")
        print(f"\n命中 {len(hits)} 處，分布 {len(by_page)} 頁（--pages 看清單）")

    if args.json:
        Path(args.json).write_text(json.dumps(hits, ensure_ascii=False, indent=1), encoding="utf-8")
        print("→", args.json)


if __name__ == "__main__":
    main()
