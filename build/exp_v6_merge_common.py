#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""魔導書共通資訊回流 v2：依各書實際規格替換，不無條件套五階。

裁定（2026-12-11）：
  - 不提供甲冑者，回流區塊不保留甲冑敘述，改列「實際差異」
  - 能量池非「魔力」者，改用該書的能量池
  - 無法升至 S 級者，不列 S 級
"""
from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "work" / "experiment" / "v6"
OUT_MD = BASE / "out_merged"

ALL = ["D", "C", "B", "A", "S"]

OVERRIDES = {
    "資源_魔導書_劍魔魔導書": {
        "levels": ["D", "C", "B", "A"],
        "notes": ["不提供魔術甲冑，改為每等級額外附贈一個特性（p7）",
                  "無法提升至 S 級（p8）",
                  "專有法術：D 級魔力爆發、C 級劍之精靈（p23–p24）"],
    },
    "資源_魔導書_十三夜書": {"notes": ["沒有魔術甲冑，且具有特殊的鬼械神"]},
    "資源_魔導書_奧術神座": {"notes": ["沒有魔術甲冑，且不具有鬼械神"]},
    "資源_魔導書_第七之書": {"notes": ["魔術甲冑：沒有魔術甲冑，而是使持有者產生永久的變化"]},
    "資源_魔導書_火之滅龍魔導書": {
        "levels": ["B", "A"],
        "notes": ["屬性全都替換成相同數值的風度屬性；決心屬性替換成相同數值的耐力屬性"],
    },
    "資源_魔導書_鐵之魔龍魔導書": {"levels": ["B", "A"], "notes": ["屬性全都替換（同火之滅龍系列）"]},
    "資源_魔導書_天之滅龍魔導書": {"levels": ["B", "A"], "notes": ["屬性全都替換（同系列）"]},
    "資源_魔導書_恩至尊魔法師手札": {"notes": ["屬性全都替換成相同數值的決心屬性"]},
    "資源_魔導書_阿爾特水晶-ALTOCRYSTARIUM": {
        "energy": "朱雀魔力",
        "notes": ["屬性全都替換成相同數值的感知屬性"],
    },
}


def levels_from(common_md: str) -> dict:
    body = common_md.split("## 段號對照")[0]
    parts = re.split(r"(?m)^###\s+([A-S] 級[^\n]*)$", body)
    out = {}
    for i in range(1, len(parts), 2):
        head = parts[i].strip()
        chunk = parts[i + 1]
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
            elif not s.startswith("###"):
                fields.append(s)
        out[head[0]] = {"head": head, "fields": fields, "traits": traits}
    return out


def build(book: str, levels: dict) -> tuple[str, str]:
    src = (BASE / "out" / f"{book}.md").read_text(encoding="utf-8")
    title = re.search(r"(?m)^#\s+(.+)$", src).group(1)
    cfgs = OVERRIDES.get(book, {})
    allowed = cfgs.get("levels", ALL)
    energy = cfgs.get("energy")
    body = src.split("## 段號對照")[0].rstrip()
    body = re.sub(r"(?m)^#\s+.*$", "", body, count=1)

    blocks = ["## 階級規格（依《魔導書總綱》回流）", ""]
    if cfgs.get("notes"):
        blocks += ["### 本書的實際差異", ""]
        blocks += [f"- {n}" for n in cfgs["notes"]]
        blocks.append("")

    for lv in ALL:
        if lv not in allowed or lv not in levels:
            continue
        d = levels[lv]
        blocks += [f"## {d['head']}", "",
                   f"> 跨頁引用：《魔導書總綱》§魔導書系統 {lv} 級（文字同總綱，本頁未載）", ""]
        for f in d["fields"]:
            if energy and f.startswith("能量池："):
                f = f"能量池：{energy}"
            blocks += [f, ""]
        if d["traits"]:
            blocks += ["特性：" + "、".join(n for n, _ in d["traits"]), ""]
            for n, v in d["traits"]:
                blocks += [f"### {n}", "", v, ""]

    merged = body + "\n\n---\n\n" + "\n".join(blocks) + """

## 段號對照

| 輸出位置 | 來源 |
|---|---|
| 本頁內容 | 資源頁原文 |
| 階級規格 | 《魔導書總綱》§魔導書系統（跨頁引用） |
"""
    OUT_MD.mkdir(parents=True, exist_ok=True)
    (OUT_MD / f"{book}.md").write_text(merged, encoding="utf-8")
    return title, merged


def md_to_html(md: str) -> str:
    out, lines, i = [], md.split("\n"), 0
    while i < len(lines):
        s = lines[i].rstrip()
        if not s or s.strip() == "---":
            i += 1
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", s)
        if m:
            lv = min(len(m.group(1)) + 1, 6)
            out.append(f"<h{lv}>{html.escape(m.group(2))}</h{lv}>")
            i += 1
            continue
        if s.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip().lstrip("> ").strip())
                i += 1
            cls = ' class="xref"' if "跨頁引用" in buf[0] else ""
            out.append(f'<blockquote{cls}>' + "<br>".join(html.escape(b) for b in buf) + "</blockquote>")
            continue
        if s.startswith("- "):
            items = []
            while i < len(lines) and lines[i].strip().startswith("- "):
                items.append(html.escape(lines[i].strip()[2:]))
                i += 1
            out.append("<ul>" + "".join(f"<li>{x}</li>" for x in items) + "</ul>")
            continue
        out.append(f"<p>{html.escape(s)}</p>")
        i += 1
    return "\n".join(out)


def main():
    gz = (BASE / "out" / "資源_魔導書_魔導書總綱.md").read_text(encoding="utf-8")
    levels = levels_from(gz)
    books = [p.stem for p in sorted((BASE / "out").glob("資源_魔導書_*.md")) if "總綱" not in p.stem]

    secs, nav = [], []
    for book in books:
        title, merged = build(book, levels)
        secs.append(f'<section id="{html.escape(book)}"><h2>{html.escape(title)}</h2>'
                    f'{md_to_html(merged.split("## 段號對照")[0])}</section>')
        nav.append(f'<a href="#{html.escape(book)}">{html.escape(title)}</a>')

    doc = f"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>魔導書資訊回流預覽</title><style>
body{{margin:0;background:#faf9f7;color:#222;font:16px/1.85 -apple-system,"Noto Sans TC","Microsoft JhengHei",sans-serif}}
header{{position:sticky;top:0;background:#fff;border-bottom:1px solid #e4e4e4;padding:10px 16px;z-index:9}}
header h1{{font-size:16px;margin:0;color:#8a5a2b}}
#nav{{max-width:940px;margin:0 auto;padding:10px 16px;font-size:13px;line-height:2}}
#nav a{{display:inline-block;margin-right:12px;color:#7a5a22}}
main{{max-width:940px;margin:0 auto;padding:6px 16px 40px}}
section{{background:#fff;border:1px solid #e8e2d6;border-radius:8px;padding:16px 18px;margin-bottom:22px}}
section>h2{{font-size:23px;margin:4px 0 14px;padding-left:10px;border-left:5px solid #8a5a2b;color:#7a4a1e}}
section h2:not(:first-of-type){{font-size:19px;margin:16px 0 8px;padding-left:9px;border-left:4px solid #c9a96a;background:#fdfaf4}}
section h3{{font-size:16px;margin:10px 0 5px;color:#5a4630;background:#f6f1e6;padding:4px 8px;border-radius:3px;display:inline-block}}
blockquote{{margin:10px 0;padding:8px 12px;background:#eef4ff;border-left:3px solid #4a7bd0;font-size:14px;color:#2c3e57}}
blockquote.xref{{background:#fdf3e3;border-left-color:#c98b2b;color:#7a5a22}}
p{{margin:9px 0}}ul{{margin:8px 0 8px 22px}}
</style></head><body>
<header><h1>魔導書資訊回流預覽（20 本＋總綱）</h1></header>
<div id="nav">{''.join(nav)}</div>
<main>
<p style="color:#666;font-size:14px">橘色框＝跨頁引用（《魔導書總綱》）；黑色＝該書原文；每本書開頭有「本書的實際差異」。</p>
{''.join(secs)}
</main></body></html>"""
    out = ROOT / "reader" / "v6-preview" / "魔導書回流" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")
    print(f"books={len(books)} → {out}")


if __name__ == "__main__":
    main()
