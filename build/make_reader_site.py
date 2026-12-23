#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 md-v2 轉成與既有入口網站共用的靜態閱讀站（reader/）。"""
from __future__ import annotations

import html
import hashlib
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
.tref{{background:#efe9dd;border-bottom:1px dashed #b9a582;padding:0 3px;border-radius:3px;cursor:pointer}}
.tref:hover{{background:#e6dbc6}}
.trefhint{{font-size:12px;color:#9a917f;margin-top:28px}}
.tpop{{position:absolute;z-index:99;width:300px;background:#fffdf8;border:1px solid #ddd2be;border-radius:8px;box-shadow:0 8px 24px rgba(0,0,0,.12);padding:12px 14px}}
.tpop .tpclose{{position:absolute;top:4px;right:6px;border:0;background:none;font-size:16px;color:#a99b86;cursor:pointer}}
.tpop .tname{{font-size:14px;font-weight:600;color:#8a5a2b;margin-bottom:6px}}
.tpop p{{margin:3px 0;font-size:12px;line-height:1.55;color:#3a3a3a}}
.tpop p.tn{{color:#5a5142}}
.tpop .tsrc{{font-size:11px;color:#9a8f7c;margin-top:6px}}
.hint{{margin:0 0 18px;padding:10px 14px;background:#eef5ff;border:1px solid #cfe2ff;border-radius:6px;font-size:14px}}
.hint a{{color:#1b5fb0}}
.toc{{margin:18px 0 26px;padding:12px 16px;background:#fafafa;border:1px solid var(--line);border-radius:6px;font-size:14px}}
.toc b{{display:block;margin-bottom:6px}}
.toc a{{color:var(--accent);text-decoration:none;margin-right:12px;white-space:normal}}
.rule{{margin:10px 0}}
details.ex{{margin:8px 0;background:#eef4ff;border-left:3px solid #4a7bd0;border-radius:0 6px 6px 0}}
details.ex summary{{cursor:pointer;padding:7px 12px;list-style:none;color:#2f5ba8;font-size:13px}}
details.ex summary::-webkit-details-marker{{display:none}}
details.ex summary::before{{content:"▸";font-size:11px;margin-right:6px}}
details.ex[open] summary::before{{content:"▾"}}
details.ex summary .pv{{color:#7f8fa6;font-size:12px;font-weight:400}}
details.ex .exbody{{padding:8px 12px 10px;font-size:14px;line-height:1.8;color:#2c3e57}}
@media (max-width:600px){{.wrap{{padding:18px 14px 60px}}h1{{font-size:22px}}h2{{font-size:19px}}.toc a{{display:inline-block;margin:0 10px 4px 0}}}}
</style>
</head>
<body>
<div class="wrap">
{crumb}
{hint}
{toc}
{body}
<p class="trefhint">標有 <span class="tref">灰底字</span> 的關鍵字可點開規則卡。</p>
</div>
<div id="tpop" class="tpop" hidden>
  <button class="tpclose" aria-label="關閉">×</button>
  <div class="tpbody"></div>
</div>
<script>
(function(){{
  var terms=null,pop=document.getElementById('tpop'),body=pop.querySelector('.tpbody');
  function load(){{
    if(terms) return Promise.resolve(terms);
    return fetch(new URL('{termsurl}', location.href)).then(function(r){{return r.json();}})
      .then(function(d){{terms={{}};d.forEach(function(t){{terms[t.term]=t;}});return terms;}});
  }}
  function card(t,v){{
    var lines=[t.card].concat((t.notes||[]).slice(0,2)).filter(Boolean);
    var src='出處 '+t.source.page+(t.source.p?' p'+t.source.p:'');
    return '<div class="tname">'+t.term+(v?' '+v:'')+'</div>'+
      lines.map(function(l,i){{return '<p class="'+(i?'tn':'tm')+'">'+l+'</p>';}}).join('')+
      '<div class="tsrc">'+src+' ｜ '+(t.pages||0)+' 頁使用</div>';
  }}
  function show(el){{
    load().then(function(map){{
      var t=map[el.dataset.t]; if(!t) return;
      body.innerHTML=card(t,el.dataset.v);
      var r=el.getBoundingClientRect();
      pop.hidden=false;
      var top=r.bottom+window.scrollY+8, left=Math.min(r.left+window.scrollX, window.innerWidth-320);
      pop.style.top=top+'px'; pop.style.left=Math.max(8,left)+'px';
      el.scrollIntoView({{block:'center'}});
    }});
  }}
  document.addEventListener('click',function(e){{
    var el=e.target.closest('.tref');
    if(el && !el.closest('#tpop')){{e.preventDefault();show(el);}}
    else if(!e.target.closest('#tpop')){{pop.hidden=true;}}
  }});
  document.addEventListener('keydown',function(e){{if(e.key==='Escape')pop.hidden=true;}});
  pop.querySelector('.tpclose').onclick=function(){{pop.hidden=true;}};
  // 深連結：?t=破甲 自動開啟第一個符合的規則卡
  var want=new URLSearchParams(location.search).get('t');
  if(want){{
    var hit=document.querySelector('.tref[data-t="'+want+'"]');
    if(hit) show(hit);
  }}
}})();
</script>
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


TERM_RE = re.compile(r"【\s*([^】\s]{1,10}?)\s*(\d{1,3})?\s*】")


def mark_terms(html_body: str, terms: dict) -> tuple[str, int]:
    """【破甲 4】→ 可點的小標籤（只處理詞典裡有的詞）。"""
    n = 0

    def repl(m):
        nonlocal n
        name, val = m.group(1), m.group(2) or ""
        if name not in terms:
            return m.group(0)
        n += 1
        label = f"{name}{(' ' + val) if val else ''}"
        return (f'<span class="tref" data-t="{name}" data-v="{val}" role="button" '
                f'tabindex="0">{label}</span>')

    return TERM_RE.sub(repl, html_body), n


def page_html(title, crumb, body, hint="", toc=None, termsurl="terms.json"):
    toc_html = ""
    if toc and len(toc) > 3:
        items = "".join(f'<a href="#{sid}">{html.escape(t)}</a>' for lvl, t, sid in toc if lvl in (2, 3))
        if items:
            toc_html = f'<nav class="toc"><b>本頁目錄</b>{items}</nav>'
    return PAGE_TPL.format(title=html.escape(title), crumb=crumb, hint=hint,
                           toc=toc_html, body=body, termsurl=termsurl)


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

  let ITEM_DATA = null;
  let ITEM_LOADING = false;
  let SEARCH_KIND = '';
  let SEARCH_LAST_Q = '';
  const ACQ_LABEL = { direct: '隨資源特性', tree: '技能樹', upgrade: '提升', attached: '附屬／生成物' };

  async function loadItemIndex() {
    if (ITEM_DATA) return ITEM_DATA;
    if (ITEM_LOADING) return null;
    ITEM_LOADING = true;
    try {
      const res = await fetch(new URL('../data/index/items.json', BASE));
      ITEM_DATA = await res.json();
    } catch (_) {
      ITEM_DATA = [];
    }
    ITEM_LOADING = false;
    return ITEM_DATA;
  }

  function itemMatches(it, q) {
    const ql = q.toLowerCase();
    return (it.name || '').toLowerCase().includes(ql) || (it.summary || '').toLowerCase().includes(ql);
  }

  function renderItemHits(q, items) {
    const wrap = document.createElement('div');
    const kinds = [];
    items.forEach((it) => { if (kinds.indexOf(it.kind) < 0) kinds.push(it.kind); });
    if (items.length) {
      const bar = document.createElement('div');
      bar.className = 'item-filter';
      const mkBtn = (k, label) => {
        const b = document.createElement('button');
        b.type = 'button'; b.className = 'item-chip' + (SEARCH_KIND === k ? ' on' : '');
        b.textContent = label;
        b.addEventListener('click', () => { SEARCH_KIND = k; runSearch(SEARCH_LAST_Q); });
        return b;
      };
      bar.appendChild(mkBtn('', '全部'));
      kinds.forEach((k) => bar.appendChild(mkBtn(k, k)));
      wrap.appendChild(bar);
      const shown = items.filter((it) => !SEARCH_KIND || it.kind === SEARCH_KIND);
      const groups = {};
      shown.forEach((it) => { (groups[it.resource_id] = groups[it.resource_id] || []).push(it); });
      Object.keys(groups).forEach((rid) => {
        const g = document.createElement('div');
        g.className = 'item-group';
        const gh = document.createElement('div');
        gh.className = 'item-group-name';
        gh.textContent = rid.replace('title_', '') + '（' + groups[rid].length + '）';
        g.appendChild(gh);
        groups[rid].slice(0, 12).forEach((it) => {
          const a = document.createElement('a');
          a.className = 'item-hit'; a.target = '_blank'; a.rel = 'noopener';
          a.href = 'samples/' + String(it.resource_id || '').replace('/', '__') + '.html';
          const meta = [it.kind, it.level ? 'Lv ' + it.level : '', it.price || '', ACQ_LABEL[it.acquisition] || it.acquisition || ''].filter(Boolean);
          a.innerHTML = '<b>' + mark(it.name || '', q) + '</b>'
            + '<span class="imeta">' + meta.map((x) => '<em>' + mark(String(x), q) + '</em>').join('') + '</span>'
            + (it.prerequisite ? '<span class="ipre">前提：' + mark(String(it.prerequisite), q) + '</span>' : '')
            + (it.summary ? '<span class="isum">' + mark(String(it.summary).slice(0, 90), q) + '</span>' : '');
          g.appendChild(a);
        });
        wrap.appendChild(g);
      });
    }
    return wrap;
  }

  function mark(text, q) {
    const i = text.toLowerCase().indexOf(q.toLowerCase());
    if (i < 0) return text;
    return text.slice(0, i) + '<mark>' + text.slice(i, i + q.length) + '</mark>' + text.slice(i + q.length);
  }

  function renderSearch(q, hits, card, items) {
    searchPanel.innerHTML = card || '';
    items = items || [];
    const head = document.createElement('p');
    head.id = 'search-message';
    head.className = 'tcount';
    head.textContent = q ? ((items.length || hits.length) ? '項目 ' + items.length + ' 個、頁面 ' + hits.length + ' 個（實驗功能）' : '沒有符合的結果') : '搜尋為實驗功能：目前僅做子字串比對，正式版另做篩查與排序';
    searchPanel.appendChild(head);
    if (q && items.length) {
      const ih = document.createElement('p');
      ih.className = 'tcount';
      ih.textContent = '項目命中（名稱／摘要）';
      searchPanel.appendChild(ih);
      searchPanel.appendChild(renderItemHits(q, items));
    }
    if (q && hits.length) {
      const ph = document.createElement('p');
      ph.className = 'tcount';
      ph.textContent = '頁面全文命中';
      searchPanel.appendChild(ph);
    }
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
    const itemsAll = await loadItemIndex();
    SEARCH_LAST_Q = q;
    const kindRank = { '附屬': 0, '子資源': 0, '技能': 1, '特性': 2 };
    const itemHits = (itemsAll || []).filter((it) => itemMatches(it, q)).sort((a, b) => {
      const an = ((a.name || '').toLowerCase().includes(q.toLowerCase())) ? 0 : 1;
      const bn = ((b.name || '').toLowerCase().includes(q.toLowerCase())) ? 0 : 1;
      if (an !== bn) return an - bn;
      const ap = (a.prerequisite || '').trim() ? 1 : 0;
      const bp = (b.prerequisite || '').trim() ? 1 : 0;
      if (ap !== bp) return ap - bp;
      const ak = kindRank[a.kind] === undefined ? 9 : kindRank[a.kind];
      const bk = kindRank[b.kind] === undefined ? 9 : kindRank[b.kind];
      return ak - bk;
    });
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
    renderSearch(q, hits, termCard(hit, q), itemHits);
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

    # 先產生 tags/terms，頁面標記要用
    import subprocess, sys
    for _script in ("extract_tags.py", "extract_terms.py"):
        subprocess.run([sys.executable, str(ROOT / "build" / _script)],
                       cwd=str(ROOT), check=False)

    terms_path = OUT / "terms.json"
    TERMS = {}
    if terms_path.is_file():
        for t in json.loads(terms_path.read_text(encoding="utf-8")):
            TERMS[t["term"]] = t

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
        marked, nterms = mark_terms(body, TERMS)
        target = OUT / rel_noext / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        up2 = "../" * (depth + 1)
        target.write_text(page_html(name, crumb, marked, hint, toc,
                                    termsurl=up2 + "terms.json"), encoding="utf-8")
        pages += 1
        clean = re.sub(r"^#{1,6}\s*", "", body_md, flags=re.M)
        clean = re.sub(r"^>\s*", "", clean, flags=re.M)
        clean = clean.replace("**", "").replace("", "")
        clean = re.sub(r"^\s*\|[-: |]+\|\s*$", " ", clean, flags=re.M)
        clean = clean.replace("|", " ")
        clean = re.sub(r"\s+", " ", clean).strip()
        search.append({"t": name, "p": rel_noext + "/", "x": clean})

    # ── 規則書（64 頁）：轉成同一套閱讀器格式 ──
    EX_RE = re.compile(r"^(例\s*\d*\s*[：:]|舉例\s*[：:]|例如[：:]?|如[：:]|比如)")
    rule_root = ROOT / "Resource" / "規則"
    rule_pages = sorted(str(x.parent.relative_to(ROOT / "Resource")).replace("\\", "/")
                        for x in rule_root.rglob("index.html") if x.parent != rule_root)
    import rule_digest as RD
    for rel_rule in rule_pages:
        try:
            blocks = RD.parse_blocks(rel_rule)
        except Exception:
            continue
        parts, nex = [], 0
        for _, _, text in blocks:
            t = text.strip()
            if not t:
                continue
            safe = mark_terms(html.escape(t), TERMS)[0]
            if EX_RE.match(t):
                nex += 1
                t2 = EX_RE.sub("", t, count=1).lstrip(" ：:")
                safe = mark_terms(html.escape(t2), TERMS)[0]
                prev = t2[:24] + ("…" if len(t2) > 24 else "")
                parts.append(
                    f'<details class="ex"><summary>範例 {nex}　<span class="pv">{html.escape(prev)}</span></summary>'
                    f'<div class="exbody">{safe}</div></details>')
            else:
                parts.append(f'<p class="rule">{safe}</p>')
        depth = rel_rule.count("/")
        up = "../" * (depth + 1)
        crumb = (f'<div class="crumb"><a href="{up}index.html?page=guide/">首頁</a> ／ '
                 f'<a href="{up}index.html?page=tips/">閱讀提示</a> ／ {html.escape(rel_rule)}</div>')
        target = OUT / rel_rule / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(page_html(rel_rule.split("/")[-1], crumb, "\n".join(parts),
                                    termsurl=up + "terms.json"), encoding="utf-8")
        rule_text = re.sub(r"\s+", " ", " ".join(t.strip() for _, _, t in blocks if t and t.strip()))
        search.append({"t": "規則・" + rel_rule.split("/")[-1],
                       "p": rel_rule + "/", "x": rule_text})
    rule_count = len(rule_pages)

    (OUT / "search-index.json").write_text(json.dumps(search, ensure_ascii=False), encoding="utf-8")

    # 標籤資料與標籤頁（實驗中）
    tags_src = ROOT / "web" / "tags.html"
    if tags_src.is_file():
        shutil.copy(tags_src, OUT / "tags.html")
    import subprocess, sys
    pass

    tree: dict = {}
    for item in search:
        if item["p"].startswith("規則/"):
            continue  # 規則頁有自己的樹，不混進資源樹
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
             'd.add(1,0,"規則書（新版排版）","");',
             'd.add(2,0,"標籤篩選（實驗中）","tags.html");',
             'd.add(3,0,"資源","");',
             'd.add(4,0,"其他","");',
             'd.add(5,4,"規則閱讀指南","guide/");',
             'd.add(6,4,"資源頁閱讀提示","tips/");',
             'd.add(7,4,"原文規則書（另開）","../Resource/index.html");']
    nid = 8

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
            if key == "建立人物卡來參與遊戲":
                card_node[0] = me
            prev = parent_holder[0]
            parent_holder[0] = me
            walk(node[key])
            parent_holder[0] = prev

    parent_holder = [3]
    walk(tree)

    # 規則書子樹（掛在 id=1）：依原規則書順序；ST幫助／傳奇輪迴者歸入「其他」
    RULE_ORDER = ["本書說明", "序", "遊戲玩法", "建立人物卡來參與遊戲", "戰鬥相關",
                  "其他相關", "特殊規則部分", "關鍵字速查"]
    OTHER_CATS = ["傳奇輪迴者", "ST幫助"]
    rtree: dict = {c: {} for c in RULE_ORDER}
    r_other: dict = {c: {} for c in OTHER_CATS}
    for rel_rule in rule_pages:
        cat = rel_rule.split("/")[1]
        segs = rel_rule.split("/")[2:]
        target_tree = rtree if cat in rtree else r_other
        node = target_tree.setdefault(cat, {})
        for seg in segs[:-1]:
            node = node.setdefault(seg, {})
        node.setdefault("__files__", []).append(
            {"t": rel_rule.split("/")[-1], "p": rel_rule + "/"})

    card_node = [0]

    def walk_ordered(node):
        nonlocal nid
        for key in node:
            if key == "__files__":
                for f in sorted(node[key], key=lambda x: x["t"]):
                    lines.append(f'd.add({nid},{parent_holder[0]},"{f["t"]}","{f["p"]}");')
                    nid += 1
                continue
            me = nid
            nid += 1
            lines.append(f'd.add({me},{parent_holder[0]},"{key}","");')
            if key == "建立人物卡來參與遊戲":
                card_node[0] = me
            prev = parent_holder[0]
            parent_holder[0] = me
            walk_ordered(node[key])
            parent_holder[0] = prev

    parent_holder = [1]
    walk_ordered(rtree)

    if card_node[0]:
        me = nid
        nid += 1
        lines.append(f'd.add({me},{card_node[0]},"專長（資源）","");')
        base_holder = me
        spec_root = OUT / "資源" / "專長"
        for sub_dir in sorted(spec_root.iterdir() if spec_root.is_dir() else []):
            if not sub_dir.is_dir():
                continue
            sub = sub_dir.name
            sid = nid
            nid += 1
            lines.append(f'd.add({sid},{base_holder},"{sub}","資源/專長/{sub}/");')
    if r_other:
        me = nid
        nid += 1
        lines.append(f'd.add({me},1,"其他","");')
        prev = parent_holder[0]
        parent_holder[0] = me
        walk_ordered(r_other)
        parent_holder[0] = prev
    lines += ["document.write(d);", "//--></script>", "</div></body></html>"]
    (OUT / "left.htm").write_text("\n".join(lines), encoding="utf-8")

    shell_src = (ROOT / "Resource" / "index.html").read_text(encoding="utf-8")
    shell_src = shell_src.replace('placeholder="搜尋規則書"', 'placeholder="搜尋（實驗中）"')
    # 目錄快取破除：left.htm 一變就換版本參數
    _v = hashlib.md5((OUT / "left.htm").read_bytes()).hexdigest()[:8]
    shell_src = shell_src.replace('src="left.htm"', 'src="left.htm?v=' + _v + '"')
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
.item-filter{display:flex;flex-wrap:wrap;gap:4px;margin:4px 0 8px}
.item-chip{font-size:11px;border:1px solid #ddd3c2;background:#fff;color:#7a5a30;border-radius:10px;padding:2px 9px;cursor:pointer}
.item-chip.on{background:#8a5a2b;color:#fff;border-color:#8a5a2b}
.item-group{margin:8px 0 10px}
.item-group-name{font-size:12px;color:#8a5a2b;font-weight:700;margin:4px 0 2px;border-bottom:1px solid #eee;padding-bottom:2px}
.item-hit{display:block;padding:6px 8px;border-bottom:1px solid #f0ece2;text-decoration:none;color:#222}
.item-hit:hover{background:#f7f4ee}
.item-hit b{display:block;font-size:13px;color:#2a2a2a}
.item-hit .imeta{display:block;font-size:11px;color:#6d6353;margin-top:1px}
.item-hit .imeta em{font-style:normal;display:inline-block;background:#fbf1df;border:1px solid #ead9b8;border-radius:3px;padding:0 5px;margin-right:4px}
.item-hit .ipre{display:block;font-size:11px;color:#8a5a2b;margin-top:1px}
.item-hit .isum{display:block;font-size:11px;color:#666;line-height:1.5;margin-top:1px}
.item-hit mark{background:#ffe9a8;color:inherit}
"""
    (OUT / "style.css").write_text(css, encoding="utf-8")

    print(f"pages={pages} search={len(search)}")


if __name__ == "__main__":
    build()
