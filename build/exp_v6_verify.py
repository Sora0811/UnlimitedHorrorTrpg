#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v6 驗證器：比對代理產出與原文的字元守恆、結構完整度。

用法：python build/exp_v6_verify.py [頁面關鍵字]
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "work" / "experiment" / "v6"

STRIP = re.compile(r"[#>*`|\-—–―－=：:\s]")


def norm(t: str) -> Counter:
    return Counter(STRIP.sub("", t))


def src_body(name: str) -> str:
    t = (BASE / "in" / f"{name}.txt").read_text(encoding="utf-8")
    t = re.sub(r"(?m)^\[p\d+\]\s*", "", t)
    t = re.sub(r"(?m)^#.*$", "", t)
    return t


def check(name: str) -> dict:
    src = norm(src_body(name))
    out_p = BASE / "out" / f"{name}.md"
    if not out_p.is_file():
        return {"name": name, "missing_file": True}
    full = out_p.read_text(encoding="utf-8")
    has_map = "段號對照" in full
    # 去掉附錄（標題列整行）再比對內容
    out_text = full.split(chr(10) + "## 段號對照")[0]
    out = norm(out_text)

    missing = src - out
    extra = out - src

    h = {f"h{i}": len(re.findall(rf"(?m)^{'#' * i}\s", out_text)) for i in (1, 2, 3, 4)}
    fields = len(re.findall(r"(?m)^[^\s#|>-][^：:\n]{0,12}[：:]", out_text))

    # 每個 h2 底下是否有欄位
    blocks = re.split(r"(?m)^##\s", out_text)[1:]
    no_field = sum(1 for b in blocks if not re.search(r"(?m)^[^\s#|>-][^：:\n]{0,12}[：:]", b))

    return {
        "name": name,
        "src_chars": sum(src.values()),
        "out_chars": sum(out.values()),
        "missing": sum(missing.values()),
        "extra": sum(extra.values()),
        "missing_top": "".join(k for k, _ in missing.most_common(20)),
        "extra_top": "".join(k for k, _ in extra.most_common(20)),
        **h,
        "fields": fields,
        "h2_no_field": no_field,
        "has_map": has_map,
    }


def main():
    kw = sys.argv[1] if len(sys.argv) > 1 else ""
    names = [p.stem for p in (BASE / "in").glob("*.txt") if kw in p.stem]
    rows = [check(n) for n in sorted(names)]
    rows = [r for r in rows if not r.get("missing_file")]
    if not rows:
        print("沒有可驗證的產出")
        return
    print(f"{'頁面':22s} {'原文':>7s} {'產出':>7s} {'缺':>5s} {'多':>5s} "
          f"{'h1':>3s}{'h2':>4s}{'h3':>4s} {'無欄位':>5s} {'對照':>4s}")
    for r in rows:
        print(f"{r['name'].split('_')[-1][:20]:22s} {r['src_chars']:7d} {r['out_chars']:7d} "
              f"{r['missing']:5d} {r['extra']:5d} {r['h1']:3d}{r['h2']:4d}{r['h3']:4d} "
              f"{r['h2_no_field']:5d} {'Y' if r['has_map'] else 'N':>4s}")
    (BASE / "verify.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
