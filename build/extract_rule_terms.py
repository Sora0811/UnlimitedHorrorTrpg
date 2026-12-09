#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""從規則區抽出「可當速查詞條」的定義，輸出 reader/rule-terms.json（備用，尚未接 UI）。

三種來源：
  A 【X】：說明        → 物品關鍵字、關鍵字速查
  B X：說明（短標籤）  → 專用名詞、傷害類型、能力等級的免疫清單
  C 短標題＋後續說明   → 墜落 傷害、精神傷害、物體、載具封閉…
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rule_digest as R  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "reader" / "rule-terms.json"

SKIP_HEAD = re.compile(r"^(例|如|注|特殊|玩法|價格|屬性|前提|分類|描述|效果|目標|範圍|持續|動作)")
BAD_LABEL = re.compile(r"[，。；、？！（）()「」『』]")


def rule_pages():
    root = ROOT / "Resource" / "規則"
    return sorted(str(p.parent.relative_to(ROOT / "Resource")).replace("\\", "/")
                  for p in root.rglob("index.html") if p.parent != root)


def first_sentence(t: str, limit=110) -> str:
    t = re.sub(r"\s+", "", t)
    m = re.split(r"(?<=[。；！？])", t, maxsplit=1)
    s = m[0] if m else t
    return s if len(s) <= limit else s[:limit] + "…"


def main():
    found = {}

    def add(term, text, page, no, kind):
        term = term.strip()
        if not term or len(term) > 14 or BAD_LABEL.search(term):
            return
        if SKIP_HEAD.match(term):
            return
        cur = found.get(term)
        # 同一詞：A > B > C，先到先贏
        if cur and cur["kind"] <= kind:
            return
        found[term] = {"term": term, "card": first_sentence(text), "kind": kind,
                       "source": {"page": page, "p": no}}

    for page in rule_pages():
        try:
            blocks = R.parse_blocks(page)
        except Exception:
            continue
        prev = None
        for no, _, text in blocks:
            t = re.sub(r"\s+", "", text)[:400]
            if not t:
                continue
            m = re.match(r"^【(.+?)】[：:]?(.*)$", t)
            if m:
                add(m.group(1), m.group(2) or t, page, no, 1)
                prev = None
                continue
            m = re.match(r"^([^：:]{2,12})[：:](.{6,})$", t)
            if m:
                add(m.group(1), m.group(2), page, no, 2)
                prev = t
                continue
            # C：短標題（≤10 字、無標點、無冒號），下一段才是說明
            if len(t) <= 10 and not BAD_LABEL.search(t) and not re.search(r"[：:]", t):
                prev = ("head", t, no)
                continue
            if prev and isinstance(prev, tuple) and prev[0] == "head":
                add(prev[1], t, page, prev[2], 3)
                prev = None

    rows = sorted(found.values(), key=lambda x: (x["kind"], x["term"]))
    OUT.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")

    by_kind = Counter(r["kind"] for r in rows)
    by_page = Counter(r["source"]["page"] for r in rows)
    print(f"詞條 {len(rows)}｜A【】{by_kind[1]}／B 冒號 {by_kind[2]}／C 標題 {by_kind[3]}")
    print("來源前 8:")
    for pg, n in by_page.most_common(8):
        print(f"  {pg}  {n}")
    print("→", OUT)


if __name__ == "__main__":
    main()
