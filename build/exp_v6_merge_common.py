#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""魔導書共通資訊回流：把《魔導書總綱》的階級骨架，接到個別魔導書。

輸出：
  work/experiment/v6/out_merged/<書>.md   （原文＋回流區塊）
  reader/v6-preview/魔導書回流/index.html （單頁預覽，標示跨頁引用）
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "work" / "experiment" / "v6"
OUT_MD = BASE / "out_merged"

BOOKS = ["資源_魔導書_劍魔魔導書", "資源_魔導書_夜天之書"]

# 個別書的實際適用（依原文，不套用五階）
LEVEL_FILTER = {
    "資源_魔導書_劍魔魔導書": (["D", "C", "B", "A"],
        ["劍魔魔導書無法提升至S級（p8）"],
        ["劍魔魔導書不提供魔術甲冑，改為每等級額外附贈一個特性（p7）"]),
}
COMMON = {"基本加成", "法術記錄", "物品本質", "認主", "施法者", "獨佔"}


def level_blocks(text: str):
    """從總綱抽出 D/C/B/A/S 各級：標題、欄位、特性說明。"""
    body = text.split("## 段號對照")[0]
    parts = re.split(r"(?m)^###\s+([A-S] 級[^\n]*)$", body)
    out = {}
    for i in range(1, len(parts), 2):
        head = parts[i].strip()
        chunk = parts[i + 1]
        level = head[0]
        fields, traits = [], []
        for line in chunk.split("\n"):
            s = line.strip()
            if not s:
                continue
            m = re.match(r"^(基本加成|法術記錄|物品本質|認主|施法者|獨佔)[：:]\s*(.*)$", s)
            if m:
                traits.append((m.group(1), m.group(2)))
            elif re.match(r"^[^\s#]{1,8}[：:]", s):
                fields.append(s)
            elif not s.startswith("#"):
                fields.append(s)
        out[level] = {"head": head, "fields": fields, "traits": traits}
    return out


def merge(book: str, levels: dict) -> str:
    src = (BASE / "out" / f"{book}.md").read_text(encoding="utf-8")
    title = re.search(r"(?m)^#\s+(.+)$", src).group(1)
    body = src.split("## 段號對照")[0]

    allowed, notes, exceptions = LEVEL_FILTER.get(book, (["D", "C", "B", "A", "S"], [], []))
    blocks = []
    if notes or exceptions:
        rows = ["## 本書的適用範圍", ""]
        for n in notes + exceptions:
            rows += [f"- {n}", ""]
        blocks.append("\n".join(rows))
    for lv in ("D", "C", "B", "A", "S"):
        if lv not in allowed:
            continue
        if lv not in levels:
            continue
        d = levels[lv]
        rows = [f"## {d['head']}", "",
                f"> 跨頁引用：《魔導書總綱》§魔導書系統 {lv} 級（本頁原文未載，依總綱回流）", ""]
        for f in d["fields"]:
            rows.append(f)
            rows.append("")
        if d["traits"]:
            names = "、".join(n for n, _ in d["traits"])
            rows += [f"特性：{names}", ""]
            for n, v in d["traits"]:
                rows += [f"### {n}", "", v, ""]
        blocks.append("\n".join(rows))

    merged = (body.rstrip() + "\n\n---\n\n"
              + "## 階級規格（依《魔導書總綱》回流）\n\n"
              + "\n".join(blocks))
    merged += """

## 段號對照

| 輸出位置 | 來源 |
|---|---|
| 本頁內容 | 資源頁原文 |
| 階級規格（D–S） | 《魔導書總綱》§魔導書系統（跨頁引用，非本頁原文） |
"""
    OUT_MD.mkdir(parents=True, exist_ok=True)
    (OUT_MD / f"{book}.md").write_text(merged, encoding="utf-8")
    return title, merged


def md_to_html(md: str) -> str:
    out, lines, i = [], md.split("\n"), 0
    while i < len(lines):
        s = lines[i].rstrip()
        if not s:
            i += 1
            continue
        if s.strip() == "---":
            i += 1
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", s)
        if m:
            lv = len(m.group(1)) + 1  # 頁名為 h2，內文自 h3 起
            out.append(f"<h{lv}>{html.escape(m.group(2))}</h{lv}>")
            i += 1
            continue
        if s.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip().lstrip("> ").strip())
                i += 1
            inner = "<br>".join(html.escape(b) for b in buf)
            cls = ' class="xref"' if "跨頁引用" in buf[0] else ""
            out.append(f"<blockquote{cls}>{inner}</blockquote>")
            continue
        if s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            out.append("<table>")
            for ri, r in enumerate(rows):
                if re.match(r"^[-: ]+$", "".join(r)):
                    continue
                tag = "th" if ri == 0 else "td"
                out.append("<tr>" + "".join(f"<{tag}>{html.escape(c)}</{tag}>" for c in r) + "</tr>")
            out.append("</table>")
            continue
        out.append(f"<p>{html.escape(s)}</p>")
        i += 1
    return "\n".join(out)


def main():
    gz = (BASE / "out" / "資源_魔導書_魔導書總綱.md").read_text(encoding="utf-8")
    levels = level_blocks(gz)

    sections = []
    for book in BOOKS:
        title, merged = merge(book, levels)
        body_md = merged.split("## 段號對照")[0]
        body_md = re.sub(r'(?m)^#\s+.*$', '', body_md, count=1)
        sections.append(f'<section><h2>{html.escape(title)}</h2>{md_to_html(body_md)}</section>')

    doc = f"""<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>魔導書資訊回流預覽</title>
<style>
body{{margin:0;background:#faf9f7;color:#222;font:16px/1.85 -apple-system,"Noto Sans TC","Microsoft JhengHei",sans-serif}}
header{{position:sticky;top:0;background:#fff;border-bottom:1px solid #e4e4e4;padding:10px 16px;z-index:9}}
header h1{{font-size:16px;margin:0;color:#8a5a2b}}
main{{max-width:920px;margin:0 auto;padding:20px}}
section{{background:#fff;border:1px solid #e8e2d6;border-radius:8px;padding:16px 18px;margin-bottom:24px}}
h2{{font-size:21px;margin:6px 0 14px;padding-left:9px;border-left:4px solid #8a5a2b}}
h3{{font-size:18px;margin:18px 0 8px;padding-left:8px;border-left:3px solid #c9a96a;background:#fdfaf4}}
h4{{font-size:16px;margin:14px 0 6px;color:#5a4630}}
h5{{font-size:15px;margin:12px 0 4px;color:#6b5a45}}
blockquote{{margin:10px 0;padding:8px 12px;background:#eef4ff;border-left:3px solid #4a7bd0;font-size:14px;color:#2c3e57}}
blockquote.xref{{background:#fdf3e3;border-left-color:#c98b2b;color:#7a5a22}}
table{{border-collapse:collapse;width:100%;font-size:14px;margin:10px 0}}
th,td{{border:1px solid #e4e4e4;padding:6px 8px;text-align:left}}
p{{margin:9px 0}}
</style></head><body>
<header><h1>魔導書資訊回流預覽：階級骨架來自《魔導書總綱》，其餘為各書原文</h1></header>
<main>
<p style="color:#666;font-size:14px">橘色框＝跨頁引用（來源：《魔導書總綱》）。黑色內文＝該書原文。</p>
{''.join(sections)}
</main></body></html>"""
    out = ROOT / "reader" / "v6-preview" / "魔導書回流" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")
    print("levels:", list(levels), "→", out)


if __name__ == "__main__":
    main()
