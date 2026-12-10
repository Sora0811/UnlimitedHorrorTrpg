#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""抽樣 16 頁（依複雜度分層），比對整理稿與原文的欄位／數值／條目差異。

比對項：
  - 欄位標籤多重集（X： 的 X）
  - 數值多重集（含 D+500、4DP、8L 等）
  - 標題數 vs 原文「名稱」候選數
  - 段落數
"""
from __future__ import annotations

import io
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rule_digest as R  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MD = ROOT / "md-v2"
TRIAGE = ROOT / "work" / "quality" / "PAGE-TRIAGE.json"

LABEL = re.compile(r"^([^\s：:]{1,10})[：:]", re.M)
NUM = re.compile(r"\d+(?:\.\d+)?")


def md_text(rel: str) -> str:
    return (MD / (rel + ".md")).read_text(encoding="utf-8")


def src_text(rel: str) -> str:
    return "\n".join(t for _, _, t in R.parse_blocks(rel))


def stats(text: str):
    labels = Counter(m.group(1) for m in LABEL.finditer(text))
    nums = Counter(NUM.findall(text))
    heads = len(re.findall(r"(?m)^#{1,6}\s", text))
    return labels, nums, heads


def main():
    rows = json.loads(TRIAGE.read_text(encoding="utf-8"))
    good = [r for r in rows if r["class"] == 1]
    good.sort(key=lambda r: r["f"])  # 依欄位數（複雜度）

    # 分層抽：低 / 中 / 高 複雜度各 5~6 頁
    n = len(good)
    idxs = [0, 1, 2, n // 8, n // 8 + 1, n // 4, n // 4 + 1, n // 2,
            n // 2 + 1, 3 * n // 4, 3 * n // 4 + 1, n - 3, n - 2, n - 1, n // 3, 2 * n // 3]
    picked = []
    seen = set()
    for i in idxs:
        if 0 <= i < n and i not in seen:
            seen.add(i)
            picked.append(good[i])
    picked = picked[:16]

    out = []
    for r in picked:
        rel = r["page"]
        m = md_text(rel)
        s = src_text(rel)
        ml, mn, mh = stats(m)
        sl, sn, sh = stats(s)
        # 只看有意義的欄位標籤（出現 1 次以上、非雜訊）
        m_labels = {k for k, v in ml.items() if v >= 1}
        s_labels = {k for k, v in sl.items() if v >= 1}
        miss_l = sorted(s_labels - m_labels)
        extra_l = sorted(m_labels - s_labels)
        miss_n = sorted(set(sn) - set(mn))
        out.append({
            "page": rel,
            "fields": r["f"], "entries": r["entries"], "longest": r["longest"],
            "heads": mh, "src_paras": len(R.parse_blocks(rel)),
            "miss_labels": miss_l[:8], "extra_labels": extra_l[:8],
            "miss_nums": miss_n[:10],
        })

    # 輸出 Markdown
    L = ["# 一類頁語意抽驗（16 頁，依複雜度分層）", "",
         "> 2026-12-10　比對：`md-v2` 整理稿 vs `Resource` 原文段落",
         "> 判讀：欄位標籤缺失＝該欄位在整理稿中沒出現；數值缺失＝原文數字沒進整理稿", ""]
    for i, o in enumerate(out, 1):
        L += [f"## {i}. `{o['page']}`", "",
              f"- 原文段落 {o['src_paras']}｜整理稿標題 {o['heads']}｜欄位 {o['fields']}｜條目 {o['entries']}",
              f"- 原文有、整理稿沒有的欄位：{'、'.join(o['miss_labels']) or '無'}",
              f"- 整理稿多出的欄位：{'、'.join(o['extra_labels']) or '無'}",
              f"- 缺失數值（前 10）：{'、'.join(o['miss_nums']) or '無'}", ""]
    path = ROOT / "work" / "quality" / "SEMANTIC-CHECK-16.md"
    path.write_text("\n".join(L), encoding="utf-8")
    print("picked:", len(out))
    for o in out:
        print(f"  {o['page'].split('/')[-1][:14]:16s} 段{o['src_paras']:3d} 標題{o['heads']:3d} "
              f"缺欄位{len(o['miss_labels']):2d} 缺數值{len(o['miss_nums']):2d}")
    print("→", path.name)


if __name__ == "__main__":
    main()
