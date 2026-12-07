#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""來源索引（v2）：完整索引 + 摘要索引 + 可重現統計。

輸出：
  SOURCE-INDEX.md    每頁所有小節／定義句（不再只列前 40 條）
  SUMMARY-INDEX.md   每頁一行：頁名、段數、字數、小節數、定義數
  INDEX-STATS.json   以上統計（可重跑比對）
"""
from __future__ import annotations

import io
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rule_digest as R  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "Resource"
OUT = ROOT / "work" / "rules-research"


def pages():
    out = []
    for dp, _, fs in __import__("os").walk(RES / "規則"):
        if "index.html" in fs:
            out.append(str(Path(dp).relative_to(RES)).replace("\\", "/"))
    return sorted(out)


def main():
    full = ["# 2.34 規則書完整來源索引", "",
            "> 段號＝該頁 index.html 中第 N 個 `<p>`；`@位移` 為 UTF-8 位元組位移，可回原文定位。",
            "> 本檔列出**全部**小節與定義句（v1 每頁只列 40 條的缺陷已修正）。", ""]
    summary = ["# 2.34 規則書摘要索引", "",
               "| 頁面 | 段數 | 字數 | 小節 | 定義句 |", "|---|---:|---:|---:|---:|"]
    stats = {}
    total_rows = 0

    for rel in pages():
        blocks = R.parse_blocks(rel)
        rows = []
        for no, off, text in blocks:
            short = len(text) <= 14 and not text.startswith("=")
            lab = re.match(r"^([^：:]{1,14})[：:]", text)
            if short:
                rows.append((no, off, "小節", text.strip()))
            elif lab and len(lab.group(1)) >= 2:
                rows.append((no, off, "定義", text[:46]))
        chars = sum(len(t) for _, _, t in blocks)
        stats[rel] = {"paragraphs": len(blocks), "chars": chars,
                      "sections": sum(1 for r in rows if r[2] == "小節"),
                      "definitions": sum(1 for r in rows if r[2] == "定義")}
        summary.append("| %s | %d | %d | %d | %d |" % (
            rel, len(blocks), chars, stats[rel]["sections"], stats[rel]["definitions"]))
        if not rows:
            continue
        full.append(f"## {rel}")
        full.append("")
        full.append("| 段 | 位移 | 類型 | 內容 |")
        full.append("|---:|---:|---|---|")
        for no, off, kind, text in rows:
            full.append(f"| {no} | {off} | {kind} | {text.replace('|', '｜')} |")
        full.append("")
        total_rows += len(rows)

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "SOURCE-INDEX.md").write_text("\n".join(full) + "\n", encoding="utf-8")
    (OUT / "SUMMARY-INDEX.md").write_text("\n".join(summary) + "\n", encoding="utf-8")
    (OUT / "INDEX-STATS.json").write_text(json.dumps(
        {"pages": len(stats), "indexed_rows": total_rows,
         "paragraphs": sum(v["paragraphs"] for v in stats.values()),
         "chars": sum(v["chars"] for v in stats.values()),
         "details": stats}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"頁 {len(stats)}｜段 {sum(v['paragraphs'] for v in stats.values())}｜"
          f"索引 {total_rows} 條（全部寫出）｜字 {sum(v['chars'] for v in stats.values())}")


if __name__ == "__main__":
    main()
