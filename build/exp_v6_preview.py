#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 v6 產出（目前瞳術）做成單一預覽頁：含關鍵字搜尋與規則小窗。

輸出 reader/v6-preview/index.html（自帶搜尋，不需要伺服器）。
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "work" / "experiment" / "v6"
import sys
CAT = sys.argv[1] if len(sys.argv) > 1 else "瞳術"
OUT = ROOT / "reader" / "v6-preview" / CAT / "index.html"


def md_to_html(md: str) -> str:
    out, i = [], 0
    lines = md.split("\n")
    while i < len(lines):
        s = lines[i].rstrip()
        if not s:
            i += 1
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", s)
        if m:
            lvl = len(m.group(1))
            out.append(f"<h{lvl}>{html.escape(m.group(2))}</h{hvl}>" if False else
                       f"<h{lvl}>{html.escape(m.group(2))}</h{lvl}>")
            i += 1
            continue
        if s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            if len(rows) >= 1:
                out.append("<table>")
                for ri, r in enumerate(rows):
                    if re.match(r"^[-: ]+$", "".join(r)):
                        continue
                    tag = "th" if ri == 0 else "td"
                    out.append("<tr>" + "".join(f"<{tag}>{html.escape(c)}</{tag}>" for c in r) + "</tr>")
                out.append("</table>")
            continue
        if s.startswith(">"):
            block = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                block.append(lines[i].strip().lstrip("> ").strip())
                i += 1
            out.append("<blockquote>" + "<br>".join(mark(x) for x in block) + "</blockquote>")
            continue
        if s.startswith(("- ", "* ")):
            items = []
            while i < len(lines) and lines[i].strip().startswith(("- ", "* ")):
                items.append(lines[i].strip()[2:])
                i += 1
            out.append("<ul>" + "".join(f"<li>{mark(x)}</li>" for x in items) + "</ul>")
            continue
        out.append(f"<p>{mark(s)}</p>")
        i += 1
    return "\n".join(out)


def mark(text: str) -> str:
    t = html.escape(text)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"【\s*([^】\s]{1,10}?)\s*(\d{1,3})?\s*】",
               lambda m: (f'<span class="tref" data-t="{m.group(1)}" data-v="{m.group(2) or ""}">'
                          f'【{m.group(1)}{(" " + m.group(2)) if m.group(2) else ""}】</span>'), t)
    return t


def main():
    pages = []
    for f in sorted((BASE / "out").glob(f"資源_{CAT}_*.md")):
        md = f.read_text(encoding="utf-8")
        name = f.stem.replace(f"資源_{CAT}_", "")
        body = md.split("## 段號對照")[0]
        body = re.sub(r"(?m)^#\s+.*\n?", "", body, count=1)
        pages.append({"name": name, "html": md_to_html(body),
                      "text": re.sub(r"\s+", " ", re.sub(r"[#>*|]", "", body))})

    terms = json.loads((ROOT / "reader" / "terms.json").read_text(encoding="utf-8"))
    tmap = {t["term"]: t for t in terms}

    cards = {k: {"term": t["term"], "card": t["card"],
                 "notes": (t.get("notes") or [])[:2],
                 "src": t["source"]["page"] + (f" p{t['source']['p']}" if t["source"].get("p") else ""),
                 "url": "../../" + t["source"]["page"] + "/"}
             for k, t in tmap.items()}

    html_doc = f"""<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>v6 預覽：{CAT}</title>
<style>
body{{margin:0;background:#faf9f7;color:#222;font:16px/1.85 -apple-system,"Noto Sans TC","Microsoft JhengHei",sans-serif}}
header{{position:sticky;top:0;background:#fff;border-bottom:1px solid #e4e4e4;padding:10px 16px;display:flex;gap:12px;align-items:center;z-index:9}}
header h1{{font-size:16px;margin:0;color:#8a5a2b}}
#q{{flex:1;padding:7px 10px;border:1px solid #ddd;border-radius:6px;font-size:14px}}
#cnt{{font-size:12px;color:#888}}
main{{max-width:900px;margin:0 auto;padding:20px}}
section{{background:#fff;border:1px solid #e8e2d6;border-radius:8px;padding:16px 18px;margin-bottom:16px}}
section.hide{{display:none}}
section > h2:first-of-type{{font-size:23px;margin:4px 0 14px;padding-left:10px;border-left:5px solid #8a5a2b;color:#7a4a1e}}
section h2:not(:first-of-type){{font-size:19px;margin:16px 0 8px;padding-left:9px;border-left:4px solid #c9a96a;background:#fdfaf4}}
section h3{{font-size:17px}}
section h4{{font-size:15px;color:#555}}
h3{{font-size:17px;margin:14px 0 6px}}
h4{{font-size:15px;margin:12px 0 4px;color:#444}}
blockquote{{margin:10px 0;padding:8px 12px;background:#eef4ff;border-left:3px solid #4a7bd0;font-size:14px;color:#2c3e57}}
table{{border-collapse:collapse;width:100%;font-size:14px;margin:8px 0}}
th,td{{border:1px solid #e4e4e4;padding:6px 8px;text-align:left}}
.tref{{background:#efe9dd;border-bottom:1px dashed #b9a582;padding:0 2px;cursor:pointer;border-radius:3px}}
.tref:hover{{background:#e6dbc6}}
#pop{{position:absolute;z-index:99;width:300px;background:#fffdf8;border:1px solid #ddd2be;border-radius:8px;box-shadow:0 8px 24px rgba(0,0,0,.12);padding:12px 14px;font-size:12px;line-height:1.6}}
#pop b{{color:#8a5a2b;font-size:13px}}
#pop .src{{color:#9a8f7c;font-size:11px;margin-top:5px}}
</style></head><body>
<header><h1>v6 預覽：{CAT}</h1><input id="q" placeholder="搜尋條目／內文（例如：寫輪眼、輪墓、破甲）"><span id="cnt"></span></header>
<main id="list"></main>
<div id="pop" hidden></div>
<script>
const PAGES = {json.dumps(pages, ensure_ascii=False)};
const CARDS = {json.dumps(cards, ensure_ascii=False)};
const list = document.getElementById('list');
list.innerHTML = PAGES.map(p => `<section data-t="${{p.text.toLowerCase()}}"><h2>${{p.name}}</h2>${{p.html}}</section>`).join('');
const q = document.getElementById('q'), cnt = document.getElementById('cnt');
function filter() {{
  const v = q.value.trim().toLowerCase();
  let n = 0;
  document.querySelectorAll('section').forEach(s => {{
    const show = !v || s.dataset.t.includes(v);
    s.classList.toggle('hide', !show);
    if (show) n++;
  }});
  cnt.textContent = v ? `命中 ${{n}} 頁` : `共 ${{PAGES.length}} 頁`;
}}
q.addEventListener('input', filter); filter();
const pop = document.getElementById('pop');
document.addEventListener('click', e => {{
  const el = e.target.closest('.tref');
  if (el && !el.closest('#pop')) {{
    const t = CARDS[el.dataset.t];
    pop.innerHTML = t ? `<b>${{t.term}}${{el.dataset.v ? ' ' + el.dataset.v : ''}}</b><p>${{t.card}}</p>` +
      (t.notes.length ? `<p>${{t.notes.join('<br>')}}</p>` : '') + `<div class="src">${{t.src}}</div>` +
        (t.url ? `<div style="margin-top:6px"><a href="${{encodeURI(t.url)}}" style="color:#8a5a2b">→ 進入完整規則</a></div>` : '')
      : `<b>${{el.dataset.t}}</b><p>（此詞未在詞典中）</p>`;
    const r = el.getBoundingClientRect();
    pop.hidden = false;
    pop.style.top = (r.bottom + scrollY + 8) + 'px';
    pop.style.left = Math.max(8, Math.min(r.left + scrollX, innerWidth - 320)) + 'px';
  }} else if (!e.target.closest('#pop')) pop.hidden = true;
}});
document.addEventListener('keydown', e => {{ if (e.key === 'Escape') pop.hidden = true; }});
</script></body></html>"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html_doc, encoding="utf-8")
    print(f"preview: {len(pages)} 頁 → {OUT}")


if __name__ == "__main__":
    main()
