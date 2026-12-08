#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 md-v2 轉成與既有入口網站共用的靜態閱讀站（reader/）。"""
from __future__ import annotations

import html
import json
import re
import shutil
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
MD = ROOT / "md-v2"
OUT = ROOT / "reader"


def inline(text: str) -> str:
    t = html.escape(text, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", t)
    t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', t)
    return t


def slug(text: str, n: int) -> str:
    s = re.sub(r"[^\w\u4e00-\u9fff]+", "-", text).strip("-")
    return f"s{n}" if not s else f"s{n}-{s[:24]}"


def md_to_html(text: str):
    lines = text.split("\n")
    out, toc = [], []
    i, in_list = 0, False
    while i < len(lines):
        s = lines[i].strip()
        if not s:
            if in_list:
                out.append("</ul>"); in_list = False
            i += 1
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", s)
        if m:
            lvl, title = len(m.group(1)), m.group(2).strip()
            sid = slug(title, len(toc) + 1)
            toc.append((lvl, title, sid))
            if in_list:
                out.append("</ul>"); in_list = False
            out.append(f'<h{lvl} id="{sid}">{inline(title)}</h{lvl}>')
            i += 1
            continue
        if re.match(r"^-{3,}$", s):
            if in_list:
                out.append("</ul>"); in_list = False
            out.append("<hr>")
            i += 1
            continue
        if s.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|?\s*$", lines[i + 1].strip()):
            header = [c.strip() for c in s.strip("|").split("|")]
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            out.append("<div class='table-wrap'><table><thead><tr>" +
                       "".join(f"<th>{inline(c)}</th>" for c in header) + "</tr></thead><tbody>")
            for r in rows:
                out.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
            out.append("</tbody></table></div>")
            continue
        if s.startswith("- "):
            if not in_list:
                out.append("<ul>"); in_list = True
            out.append(f"<li>{inline(s[2:])}</li>")
            i += 1
            continue
        if s.startswith(">"):
            if in_list:
                out.append("</ul>"); in_list = False
            body = [s.lstrip("> ").strip()]
            i += 1
            while i < len(lines) and lines[i].strip().startswith(">"):
                body.append(lines[i].strip().lstrip("> ").strip())
                i += 1
            out.append("<blockquote>" + "<br>".join(inline(x) for x in body) + "</blockquote>")
            continue
        if s.startswith("```"):
            if in_list:
                out.append("</ul>"); in_list = False
            i += 1
            code = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(lines[i]); i += 1
            i += 1
            out.append("<pre><code>" + html.escape("\n".join(code)) + "</code></pre>")
            continue
        if in_list:
            out.append("</ul>"); in_list = False
        para = [s]
        i += 1
        while (i < len(lines) and lines[i].strip()
               and not re.match(r"^(#{1,6}\s|-{3,}$|\||>\s|```|- )", lines[i].strip())):
            para.append(lines[i].strip()); i += 1
        out.append("<p>" + "<br>".join(inline(x) for x in para) + "</p>")
    if in_list:
        out.append("</ul>")
    return "\n".join(out), toc


PAGE_TPL = """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — Unlimited Horror TRPG</title>
<style>
:root{{--fg:#222;--muted:#666;--line:#e2e2e2;--bg:#fff;--accent:#8a5a2b}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--fg);font:16px/1.85 -apple-system,"Segoe UI","Noto Sans TC","Microsoft JhengHei",sans-serif;overflow-x:hidden;overflow-wrap:anywhere}}
.wrap{{max-width:860px;margin:0 auto;padding:28px 20px 80px}}
.crumb{{font-size:13px;color:var(--muted);margin-bottom:10px}}
.crumb a{{color:var(--accent);text-decoration:none}}
h1{{font-size:26px;line-height:1.4;margin:6px 0 18px;padding-bottom:8px;border-bottom:2px solid var(--line)}}
h2{{font-size:21px;margin:28px 0 10px;padding-left:10px;border-left:4px solid var(--accent)}}
h3{{font-size:18px;margin:22px 0 8px}}
h4{{font-size:16px;margin:18px 0 6px;color:#333}}
p{{margin:10px 0}}
hr{{border:0;border-top:1px dashed var(--line);margin:22px 0}}
blockquote{{margin:14px 0;padding:10px 14px;background:#faf7f2;border-left:3px solid var(--accent);color:#4a4a4a;font-size:15px}}
code{{background:#f4f4f4;padding:1px 5px;border-radius:3px;font-size:.92em}}
pre{{background:#f7f7f7;padding:12px;overflow:auto;border-radius:4px}}
.table-wrap{{overflow-x:auto;margin:14px 0}}
table{{border-collapse:collapse;width:100%;font-size:15px}}
th,td{{border:1px solid var(--line);padding:7px 10px;text-align:left;vertical-align:top}}
th{{background:#f6f3ee}}
ul{{padding-left:22px}} ul li{{margin:4px 0}}
.hint{{margin:0 0 18px;padding:10px 14px;background:#eef5ff;border:1px solid #cfe2ff;border-radius:6px;font-size:14px}}
.hint a{{color:#1b5fb0}}
.toc{{margin:18px 0 26px;padding:12px 16px;background:#fafafa;border:1px solid var(--line);border-radius:6px;font-size:14px}}
.toc b{{display:block;margin-bottom:6px}}
.toc a{{color:var(--accent);text-decoration:none;margin-right:12px;white-space:normal}}
@media (max-width:600px){{.wrap{{padding:18px 14px 60px}}h1{{font-size:22px}}h2{{font-size:19px}}.toc a{{display:inline-block;margin:0 10px 4px 0}}}}
</style>
</head>
<body>
<div class="wrap">
{crumb}
{hint}
{toc}
{body}
</div>
</body>
</html>
"""

HINTS = {
    "資源/改造/科技本質改造/逆生命樹程序體：機殼": "每級兩項是**晉級條件**，可分別購買；S 級兩項為「隱藏的機殼內核－無神論」「隱藏的機殼殺手－物質主義」。",
    "資源/改造/科技本質改造/機裝體": "區分主體改造階級／技能樹開放階級／技能價格／特性配額；射線三組件可同時持有，使用時互斥。",
    "資源/改造/科技本質改造/人機改造/總綱": "差價升級是**人機改造自身**的規則，不外推到其他改造。",
    "資源/改造/特異本質改造/蟲族改造/基礎基因": "【強化】不是獨立改造、不佔部位、不計入改造數量；數量計算**包含自身**。",
    "資源/改造/特異本質改造/太陽階梯": "買的是階級；「提升-X」是內部特性，不是獨立兌換。",
    "資源/改造/特異本質改造/貝薩因都": "進化點是專屬刻度：XP 可 1:1 轉入、不可逆；屬性花費為當前×4。",
    "資源/物品/魔幻本質/智能神器/武器類智能神器": "「意識／心智／親和」是屬性值，不是價格；本體屬性是強化下的子項。",
    "資源/血統/一次性血統/亞維": "「亞維皇族頭環」升級來源自指，屬原文問題。",
}


def page_html(title, crumb, body, hint="", toc=None):
    toc_html = ""
    if toc and len(toc) > 3:
        items = "".join(f'<a href="#{sid}">{html.escape(t)}</a>' for lvl, t, sid in toc if lvl in (2, 3))
        if items:
            toc_html = f'<nav class="toc"><b>本頁目錄</b>{items}</nav>'
    return PAGE_TPL.format(title=html.escape(title), crumb=crumb, hint=hint, toc=toc_html, body=body)


SEARCH_JS = r"""
  /* ===== 搜尋：新版資料索引 ===== */
  let SEARCH_DATA = null;
  let SEARCH_LOADING = false;

  async function loadSearchIndex() {
    if (SEARCH_DATA) return SEARCH_DATA;
    if (SEARCH_LOADING) return null;
    SEARCH_LOADING = true;
    try {
      const res = await fetch(new URL('search-index.json', BASE));
      SEARCH_DATA = await res.json();
    } catch (_) {
      SEARCH_DATA = [];
    }
    SEARCH_LOADING = false;
    return SEARCH_DATA;
  }

  function mark(text, q) {
    const i = text.toLowerCase().indexOf(q.toLowerCase());
    if (i < 0) return text;
    return text.slice(0, i) + '<mark>' + text.slice(i, i + q.length) + '</mark>' + text.slice(i + q.length);
  }

  function renderSearch(q, hits, card) {
    searchPanel.innerHTML = card || '';
    const head = document.createElement('p');
    head.id = 'search-message';
    head.className = 'tcount';
    head.textContent = q ? (hits.length ? '找到 ' + hits.length + ' 個頁面（實驗功能）' : '沒有符合的頁面') : '搜尋為實驗功能：目前僅做子字串比對，正式版另做篩查與排序';
    searchPanel.appendChild(head);
    hits.slice(0, 30).forEach((h) => {
      const a = document.createElement('a');
      a.className = 'search-hit';
      a.innerHTML = '<b>' + mark(h.t, q) + '</b><span>' + mark(String(h.x).slice(0, 80), q) + '…</span>';
      a.addEventListener('click', (ev) => {
        ev.preventDefault();
        navigate(h.p, '', 'push');
        searchPanel.hidden = true;
      });
      searchPanel.appendChild(a);
    });
  }

  /* ===== 詞條卡（三行） ===== */
  let TERMS = null;
  async function loadTerms() {
    if (TERMS) return TERMS;
    try {
      const res = await fetch(new URL('terms.json', BASE));
      TERMS = await res.json();
    } catch (_) {
      TERMS = [];
    }
    return TERMS;
  }

  function findTerm(q) {
    const m = q.match(/^(.*?)(\d{1,3})$/);
    const base = (m ? m[1] : q).trim();
    const param = m ? m[2] : '';
    if (!base) return null;
    for (const t of TERMS) if (t.term === base) return { t, param };
    for (const t of TERMS) if ((t.aka || []).includes(base)) return { t, param };
    for (const t of TERMS) if (base.length >= 2 && t.term.startsWith(base)) return { t, param: '' };
    return null;
  }

  function termCard(hit, q) {
    if (!hit) return '';
    const t = hit.t;
    const lines = [t.card].concat((t.notes || []).slice(0, 2)).filter(Boolean);
    const aka = (t.aka && t.aka.length) ? `<span class="aka">又稱 ${t.aka.join('、')}</span>` : '';
    const chips = Object.keys(t.param_values || {}).slice(0, 6)
      .map((v) => `<a class="tchip" data-q="${t.term}${v}">${t.term} ${v}</a>`).join('');
    return `<div class="tcard">
      <div class="thead"><b>${mark(t.term, q)}${hit.param ? ' ' + hit.param : ''}</b>${aka}</div>
      ${lines.map((l, i) => `<p class="${i ? 'tnote' : 'tmain'}">${l}</p>`).join('')}
      <div class="tsrc">出處 ${t.source.page}${t.source.p ? ' p' + t.source.p : ''} ｜ ${t.pages || 0} 頁使用</div>
      ${chips ? `<div class="tchips">${chips}</div>` : ''}
    </div>`;
  }

  async function runSearch(raw) {
    const q = (raw || '').trim();
    searchPanel.hidden = false;
    if (!q) { renderSearch('', []); return; }
    const data = await loadSearchIndex();
    if (data === null) { return; }
    const terms = await loadTerms();
    const hit = findTerm(q);
    const ql = q.toLowerCase();
    const base = hit ? hit.t.term : '';
    const pv = hit ? hit.param : '';
    const hits = data
      .filter((d) => {
        const hay = (d.t + ' ' + d.x).toLowerCase();
        if (pv) {
          // 參數作為子項：只留實際帶「詞 值」的頁面
          return hay.includes((base + pv).toLowerCase())
              || hay.includes((base + ' ' + pv).toLowerCase())
              || hay.includes(('【' + base + pv + '】').toLowerCase());
        }
        return hay.includes(ql) || (hit && hay.includes(base.toLowerCase()));
      })
      .sort((a, b) => (b.t.toLowerCase().includes(ql) ? 1 : 0) - (a.t.toLowerCase().includes(ql) ? 1 : 0));
    renderSearch(q, hits, termCard(hit, q));
  }
"""


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    for f in ("style.css", "dtree.js", "dtree.css"):
        shutil.copy(ROOT / "Resource" / f, OUT / f)
    # dtree 的圖示
    if (ROOT / "Resource" / "img").is_dir():
        shutil.copytree(ROOT / "Resource" / "img", OUT / "img")

    # 指南
    gbody, gtoc = md_to_html((ROOT / "RULES-READING-GUIDE.md").read_text(encoding="utf-8"))
    (OUT / "guide").mkdir()
    (OUT / "guide" / "index.html").write_text(
        page_html("規則閱讀指南", '<a href="../index.html">首頁</a> ／ 規則閱讀指南', gbody, toc=gtoc),
        encoding="utf-8")

    # 提示
    tbody, ttoc = md_to_html((MD / "閱讀提示.md").read_text(encoding="utf-8"))
    (OUT / "tips").mkdir()
    (OUT / "tips" / "index.html").write_text(
        page_html("資源頁閱讀提示", '<a href="../index.html">首頁</a> ／ 資源頁閱讀提示', tbody, toc=ttoc),
        encoding="utf-8")

    links = re.findall(r"\[([^\]]+)\]\(([^)]+)\)", (MD / "INDEX.md").read_text(encoding="utf-8"))
    search, pages = [], 0
    for name, url in links:
        rel = unquote(url).lstrip("./")
        src = MD / rel
        if not src.is_file():
            continue
        rel_noext = rel[:-3]
        md = src.read_text(encoding="utf-8")
        body_md = re.sub(r"^>\s*來源：.*$", "", md, flags=re.M)
        body, toc = md_to_html(body_md)
        depth = rel_noext.count("/")
        up = "../" * (depth + 1)
        crumb = (f'<div class="crumb"><a href="{up}index.html">首頁</a> ／ '
                 f'<a href="{up}guide/index.html">閱讀指南</a> ／ '
                 f'<a href="{up}tips/index.html">閱讀提示</a> ／ {html.escape(rel_noext)}</div>')
        hint = ""
        if rel_noext in HINTS:
            hint = (f'<div class="hint">閱讀提示：{inline(HINTS[rel_noext])} '
                    f'<a href="{up}tips/index.html">查看全部提示</a> · '
                    f'<a href="{up}guide/index.html">規則閱讀指南</a></div>')
        target = OUT / rel_noext / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(page_html(name, crumb, body, hint, toc), encoding="utf-8")
        pages += 1
        clean = re.sub(r"^#{1,6}\s*", "", body_md, flags=re.M)
        clean = re.sub(r"^>\s*", "", clean, flags=re.M)
        clean = clean.replace("**", "").replace("", "")
        clean = re.sub(r"^\s*\|[-: |]+\|\s*$", " ", clean, flags=re.M)
        clean = clean.replace("|", " ")
        clean = re.sub(r"\s+", " ", clean).strip()
        search.append({"t": name, "p": rel_noext + "/", "x": clean[:400]})

    (OUT / "search-index.json").write_text(json.dumps(search, ensure_ascii=False), encoding="utf-8")

    # 標籤資料與標籤頁（實驗中）
    tags_src = ROOT / "web" / "tags.html"
    if tags_src.is_file():
        shutil.copy(tags_src, OUT / "tags.html")
    import subprocess, sys
    for script in ("extract_tags.py", "extract_terms.py"):
        subprocess.run([sys.executable, str(ROOT / "build" / script)],
                       cwd=str(ROOT), check=False)

    tree: dict = {}
    for item in search:
        node = tree
        for seg in item["p"].strip("/").split("/")[:-1]:
            node = node.setdefault(seg, {})
        node.setdefault("__files__", []).append(item)

    lines = ['<html><head><meta charset="utf-8">',
             '<link rel="StyleSheet" href="dtree.css" type="text/css">',
             '<script type="text/javascript" src="dtree.js"></script></head><body>',
             '<div class="dtree">',
             '<p><a href="javascript: d.openAll();">open all</a> | <a href="javascript: d.closeAll();">close all</a></p>',
             '<script type="text/javascript"><!--', 'd = new dTree("d");',
             'd.add(0,-1,"無限恐怖 TRPG（新版整理）","");',
             'd.add(1,0,"規則閱讀指南","guide/");',
             'd.add(2,0,"資源頁閱讀提示","tips/");',
             'd.add(3,0,"標籤篩選（實驗中）","tags.html");',
             'd.add(4,0,"原文規則書（另開）","../Resource/index.html");']
    nid = 5

    def walk(node):
        nonlocal nid
        for key in sorted(node):
            if key == "__files__":
                for f in sorted(node[key], key=lambda x: x["t"]):
                    lines.append(f'd.add({nid},{parent_holder[0]},"{f["t"]}","{f["p"]}");')
                    nid += 1
                continue
            me = nid
            nid += 1
            lines.append(f'd.add({me},{parent_holder[0]},"{key}","");')
            prev = parent_holder[0]
            parent_holder[0] = me
            walk(node[key])
            parent_holder[0] = prev

    parent_holder = [0]
    walk(tree)
    lines += ["document.write(d);", "//--></script>", "</div></body></html>"]
    (OUT / "left.htm").write_text("\n".join(lines), encoding="utf-8")

    shell_src = (ROOT / "Resource" / "index.html").read_text(encoding="utf-8")
    shell_src = shell_src.replace('placeholder="搜尋規則書"', 'placeholder="搜尋（實驗中）"')
    (OUT / "index.html").write_text(shell_src, encoding="utf-8")

    js = (ROOT / "Resource" / "script.js").read_text(encoding="utf-8")
    js = js.replace("const DEFAULT_PAGE = '規則/本書說明/簡介/';", "const DEFAULT_PAGE = 'guide/';")
    js = js.replace("""  searchForm.addEventListener('submit', (e) => {
    e.preventDefault();
    searchMessage.textContent = '搜尋功能尚未開放。';
    searchPanel.hidden = false;
  });""", SEARCH_JS + """
  searchForm.addEventListener('submit', (e) => {
    e.preventDefault();
    runSearch(searchInput.value);
  });

  searchInput.addEventListener('input', () => {
    if (searchInput.value.trim().length >= 1) runSearch(searchInput.value);
  });

  searchPanel.addEventListener('click', (e) => {
    const chip = e.target.closest('.tchip');
    if (!chip) return;
    e.preventDefault();
    searchInput.value = chip.dataset.q;
    runSearch(chip.dataset.q);
  });

  // 可直接分享的搜尋連結：index.html?q=關鍵字
  const q0 = new URLSearchParams(location.search).get('q');
  if (q0) {
    searchInput.value = q0;
    runSearch(q0);
  }""")
    (OUT / "script.js").write_text(js, encoding="utf-8")

    css = (OUT / "style.css").read_text(encoding="utf-8")
    css += """
.search-hit{display:block;padding:8px 10px;border-bottom:1px solid #eee;text-decoration:none;color:#222}
.search-hit:hover{background:#f7f4ee}
.search-hit b{display:block;font-size:14px;color:#8a5a2b}
.search-hit span{display:block;font-size:12px;color:#666;line-height:1.5}
.search-hit mark{background:#ffe9a8;color:inherit}
.tcard{background:#fbf7f0;border:1px solid #e8dfd0;border-radius:6px;padding:10px 12px;margin-bottom:8px}
.thead{font-size:13px;margin-bottom:6px}
.thead b{font-size:14px;color:#8a5a2b}
.thead .aka{font-size:11px;color:#8a7a5a;margin-left:6px}
.tcard p{margin:3px 0;font-size:12px;line-height:1.5;color:#333;display:-webkit-box;-webkit-box-orient:vertical;overflow:hidden;-webkit-line-clamp:2}
.tcard p.tnote{-webkit-line-clamp:1}
.tcard p.tnote{color:#5a5142}
.tsrc{font-size:11px;color:#9a8f7c;margin-top:6px}
.tchips{margin-top:6px}
.tchip{display:inline-block;font-size:11px;padding:2px 8px;margin:2px 4px 0 0;background:#fff;border:1px solid #ddd3c2;border-radius:10px;color:#7a5a30;cursor:pointer}
.tchip:hover{background:#f3ead8}
.tcount{font-size:12px;color:#888;margin:6px 0}
"""
    (OUT / "style.css").write_text(css, encoding="utf-8")

    print(f"pages={pages} search={len(search)}")


if __name__ == "__main__":
    build()
