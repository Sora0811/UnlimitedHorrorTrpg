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
.ex{{margin:8px 0;background:#eef4ff;border-left:3px solid #4a7bd0;border-radius:0 6px 6px 0;font-size:14px;color:#2c3e57}}
.ex summary{{cursor:pointer;padding:7px 12px;list-style:none;display:flex;gap:8px;align-items:baseline;color:#2f5ba8;font-size:13px}}
.ex summary::-webkit-details-marker{{display:none}}
.ex summary::before{{content:"▸";font-size:11px;transition:transform .15s}}
.ex[open] summary::before{{transform:rotate(90deg)}}
.ex summary .pv{{color:#7f8fa6;font-size:12px;font-weight:400}}
.ex[open] summary{{border-bottom:1px dashed #c9d8ef}}
.exbody{{padding:8px 12px 10px;line-height:1.8}}
.tools{{display:flex;gap:8px;margin:0 0 16px}}
.tools button{{font:12px/1 inherit;padding:5px 10px;border:1px solid #d8cfc0;background:#fff;border-radius:14px;cursor:pointer;color:#6b5334}}
.tools button:hover{{background:#f3ead8}}
@media(max-width:600px){{.wrap{{padding:18px 14px 60px}}h1{{font-size:20px}}}}
</style></head><body><div class="wrap">
<h1>{title}</h1>
<p class="note">規則＝正文；範例＝可折疊的藍色區塊。原文未改，僅呈現分離。</p>
<div class="tools"><button id="exp">展開全部範例</button><button id="col">收合全部</button></div>
{rules}
<script>
document.getElementById('exp').onclick = () => document.querySelectorAll('details.ex').forEach(d => d.open = true);
document.getElementById('col').onclick = () => document.querySelectorAll('details.ex').forEach(d => d.open = false);
</script>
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
            safe = html.escape(t)
            preview = t[:24] + ('…' if len(t) > 24 else '')
            parts.append(
                f'<details class="ex"><summary>範例 {n_ex}　<span class="pv">{html.escape(preview)}</span></summary>'
                f'<div class="exbody">{safe}</div></details>')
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
