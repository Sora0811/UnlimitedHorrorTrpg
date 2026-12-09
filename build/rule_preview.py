#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""規則頁排版預覽：把「舉例」從規則句裡拆出來，獨立成區塊。

用途：讓讀者一眼分得出「這是規則」與「這是例子」。
原文不改；本工具只做呈現層轉換，輸出到 reader/rules-preview/。
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rule_digest as R  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "reader" / "rules-preview"

PAGES = [
    "規則/戰鬥相關/能力等級與對抗",
    "規則/序/核心規則",
    "規則/戰鬥相關/傷害類型與防禦類型",
]

EX_RE = re.compile(r"^(例\s*\d*\s*[：:]|舉例\s*[：:]|例如[：:]?|如[：:]|比如)")

TPL = """<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — 規則頁排版預覽</title>
<style>
body{{margin:0;background:#faf9f7;color:#222;font:16px/1.9 -apple-system,"Segoe UI","Noto Sans TC","Microsoft JhengHei",sans-serif}}
.wrap{{max-width:820px;margin:0 auto;padding:28px 20px 80px}}
h1{{font-size:24px;margin:0 0 6px;border-bottom:2px solid #e4dcce;padding-bottom:8px}}
.note{{font-size:13px;color:#8a8172;margin-bottom:22px}}
.rule{{margin:12px 0}}
.ex{{margin:10px 0 16px;padding:10px 14px;background:#eef4ff;border-left:3px solid #4a7bd0;border-radius:0 6px 6px 0;font-size:14px;color:#2c3e57}}
.ex b{{color:#2f5ba8;font-size:12px;letter-spacing:.08em}}
@media(max-width:600px){{.wrap{{padding:18px 14px 60px}}h1{{font-size:20px}}}}
</style></head><body><div class="wrap">
<h1>{title}</h1>
<p class="note">規則＝正文；範例＝藍色區塊。原文未改，僅呈現分離。</p>
{rules}
</div></body></html>
"""


def build_page(rel: str) -> tuple[str, int, int]:
    title = rel.split("/")[-1]
    blocks = R.parse_blocks(rel)
    parts, n_rule, n_ex = [], 0, 0
    for _, _, text in blocks:
        t = text.strip()
        if not t:
            continue
        safe = html.escape(t)
        if EX_RE.match(t):
            n_ex += 1
            t = EX_RE.sub('', t, count=1).lstrip(' ：:')
            parts.append(f'<div class="ex"><b>範例</b><br>{safe}</div>')
        else:
            n_rule += 1
            parts.append(f'<p class="rule">{safe}</p>')
    out_dir = OUT / rel
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text(
        TPL.format(title=html.escape(title), rules="\n".join(parts)), encoding="utf-8")
    return rel, n_rule, n_ex


def main():
    total_r = total_e = 0
    for rel in PAGES:
        rel_name, r, e = build_page(rel)
        total_r += r
        total_e += e
        print(f"{rel_name}: 規則 {r} 段／範例 {e} 段")
    print(f"合計 規則 {total_r}／範例 {total_e} → {OUT}")


if __name__ == "__main__":
    main()
