#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 rule-terms.json 依品質分級輸出成可審閱的 Markdown（一級／二級）。"""
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "reader" / "rule-terms.json"
OUTDIR = ROOT / "work" / "rules-research"


def tier(r):
    t = r["term"]
    if re.search(r"[0-9０-９]", t) or len(t) > 10:
        return 3
    if re.search(r"(的|了|你|我|其|此|該)", t):
        return 3
    if r["kind"] == 1:
        return 1
    if r["kind"] == 2 and len(t) <= 8:
        return 1
    if r["kind"] == 2:
        return 2
    return 2


def render(rows, title, path):
    by_page = {}
    for r in rows:
        by_page.setdefault(r["source"]["page"], []).append(r)
    lines = [f"# {title}", "",
             f"> 2026-12-09　共 {len(rows)} 條，依來源頁分組",
             "> 用途：之後接規則速查小窗時的待審清單（勾掉不要的即可）", ""]
    for page in sorted(by_page):
        items = sorted(by_page[page], key=lambda x: x["source"]["p"])
        lines += [f"## {page}（{len(items)}）", "",
                  "| # | 詞 | 一句說明 | 段號 |", "|---:|---|---|---:|"]
        for i, r in enumerate(items, 1):
            card = r["card"].replace("|", "｜")
            if len(card) > 60:
                card = card[:60] + "…"
            lines.append(f"| {i} | **{r['term']}** | {card} | p{r['source']['p']} |")
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")
    print(f"{path.name}: {len(rows)} 條 / {len(by_page)} 頁")


def main():
    rows = json.loads(SRC.read_text(encoding="utf-8"))
    # 排除怪物數據與趣味頁（不是規則詞）
    SKIP = ("規則/ST幫助/", "規則/傳奇輪迴者/", "規則/本書說明/")
    before = len(rows)
    rows = [r for r in rows if not r["source"]["page"].startswith(SKIP)]
    print(f"排除怪物/趣味/書說明：{before - len(rows)} 條")
    t1 = [r for r in rows if tier(r) == 1]
    t2 = [r for r in rows if tier(r) == 2]
    render(t1, "規則速查詞表：一級（可直接上小窗）", OUTDIR / "TERMS-TIER1.md")
    render(t2, "規則速查詞表：二級（需人工篩）", OUTDIR / "TERMS-TIER2.md")
    print("分級統計:", dict(Counter(tier(r) for r in rows)))


if __name__ == "__main__":
    main()
