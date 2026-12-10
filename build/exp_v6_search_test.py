#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""瞳術 v6 驗收：格式／關鍵字搜尋／規則小窗 三項走通測試。

用法：python build/exp_v6_search_test.py
輸出：work/experiment/v6/TEST-RESULT.md
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "work" / "experiment" / "v6"
OUT = BASE / "out"
import sys
CAT = sys.argv[1] if len(sys.argv) > 1 else "瞳術"

QUERIES_BY_CAT = {
    "瞳術": ["寫輪眼", "六道輪迴眼", "白眼", "直死魔眼", "十字眼",
              "瞳術", "萬花筒", "輪墓", "破甲", "高速"],
    "魔導書": ["魔導書", "法術", "施法", "專業", "威力值",
                "能耗", "價格", "咒文", "爆裂", "治癒"],
}
QUERIES = QUERIES_BY_CAT.get(CAT, QUERIES_BY_CAT["瞳術"])


def load_pages():
    pages = {}
    for f in sorted(OUT.glob(f"資源_{CAT}_*.md")):
        text = f.read_text(encoding="utf-8")
        title = re.search(r"(?m)^#\s+(.+)$", text)
        entries = re.findall(r"(?m)^#{2,3}\s+(.+)$", text)
        body = text.split("段號對照")[0]
        pages[f.stem.replace(f"資源_{CAT}_", "")] = {
            "title": title.group(1).strip() if title else f.stem,
            "entries": [e.strip() for e in entries],
            "text": body,
        }
    return pages


def search(pages, q):
    hits = []
    for name, p in pages.items():
        hay = (p["title"] + " " + " ".join(p["entries"]) + " " + p["text"])
        if q in hay:
            where = []
            if q in p["title"]:
                where.append("標題")
            if any(q in e for e in p["entries"]):
                where.append("條目")
            if q in p["text"]:
                where.append("內文")
            hits.append((name, where))
    return hits


def main():
    pages = load_pages()
    terms = json.loads((ROOT / "reader" / "terms.json").read_text(encoding="utf-8"))
    term_names = {t["term"] for t in terms}

    L = ["# 瞳術 v6：走通測試", "",
         f"> 頁面數：{len(pages)}｜查詢 {len(QUERIES)} 條", "",
         "## 一、關鍵字搜尋", "", "| 查詢 | 命中頁數 | 命中頁（前 3） | 判定 |", "|---|---:|---|---|"]
    ok = 0
    for q in QUERIES:
        hits = search(pages, q)
        if hits:
            ok += 1
        names = "、".join(h[0] for h in hits[:3])
        L.append(f"| {q} | {len(hits)} | {names or '—'} | {'✓' if hits else '✗'} |")

    L += ["", "## 二、規則小窗可插入性", "",
          "> 檢查 v6 產出裡的【關鍵字】是否都在詞典（terms.json）中", "",
          "| 頁面 | 【】標籤數 | 可在詞典查到 | 查不到 |", "|---|---:|---:|---|"]
    tot = hit = 0
    for name, p in pages.items():
        tags = set(re.findall(r"【([^】]{1,10})】", p["text"]))
        known = {t for t in tags if t.split(" ")[0] in term_names}
        miss = tags - known
        tot += len(tags)
        hit += len(known)
        if tags:
            L.append(f"| {name} | {len(tags)} | {len(known)} | {'、'.join(sorted(miss)) or '—'} |")

    L += ["", "## 三、結構統計", "", "| 頁面 | ## | ### |", "|---|---:|---:|"]
    for name, p in pages.items():
        h2 = len(re.findall(r"(?m)^##\s", p["text"]))
        h3 = len(re.findall(r"(?m)^###\s", p["text"]))
        L.append(f"| {name} | {h2} | {h3} |")

    L += ["", "## 四、總結", "",
          f"- 查詢命中：{ok}/{len(QUERIES)}",
          f"- 【】標籤可在詞典查到：{hit}/{tot}" if tot else "- 無標籤",
          ]

    (BASE / f"TEST-RESULT-{CAT}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"pages={len(pages)} queries={len(QUERIES)} hit={ok} tags={hit}/{tot}")
    print(f"→ TEST-RESULT-{CAT}.md")


if __name__ == "__main__":
    main()
