# -*- coding: utf-8 -*-
"""uhtrpg-resource/1 JSON → 玩家閱讀版 HTML（自帶樣式、可離線開）。
用法：python build/render_resource.py data/title/xxx.json [...]
輸出：reader/samples/<id>.html
"""
import html
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, 'reader', 'samples')


def esc(v):
    return html.escape('' if v is None else str(v))


def paras(text):
    if not text:
        return ''
    ps = [p.strip() for p in str(text).replace('\r', '').split('\n') if p.strip()]
    return ''.join(f'<p>{esc(p)}</p>' for p in ps) if len(ps) > 1 else f'<p>{esc(ps[0])}</p>' if ps else ''


def child_links(it):
    kids = it.get('children') or []
    if not kids:
        return ''
    parts = []
    for k in kids:
        if isinstance(k, str):
            cid, name = k, k
        else:
            cid, name = k.get('id', ''), k.get('name', k.get('id', ''))
        if not cid:
            continue
        parts.append(f'<a class="child-link" href="{esc(str(cid).replace("/", "__"))}.html">→ 子資料來源：{esc(name)}</a>')
    if not parts:
        return ''
    return '<div class="trait-children">' + ' '.join(parts) + '</div>'


def chip(label, value=None, kind=''):
    v = esc(value) if value is not None else esc(label)
    return f'<span class="chip {kind}">{v}</span>'


def render_tree_features(items):
    """技能樹特性（features.tree）：依樹分組，排在技能樹區之前。"""
    out = ['<section id="tree-traits" class="block"><h2>技能樹特性</h2>']
    groups = {}
    for it in items:
        groups.setdefault(it.get('tree') or '技能樹', []).append(it)
    order = ['D', 'C', 'B', 'A', 'AA', 'S']

    def tkey(t):
        m = re.match(r'^(AA|S|A|B|C|D)', t)
        return order.index(m.group(1)) if m else 99
    for tree in sorted(groups, key=tkey):
        out.append(f'<h3 class="branch-h">{esc(tree)}</h3><div class="features">')
        for it in groups[tree]:
            rk = it.get('rank') or ''
            rk_html = '' if (not rk or rk == '無') else f' <span class="rank">{esc(rk)}</span>'
            lv = f'<span class="lv-mini">{esc(it.get("level"))}</span>' if it.get('level') else ''
            ref = f'<span class="ref">{esc(it["ref"])}</span>' if it.get('ref') else ''
            idattr = f' id="{esc(it["_a"])}"' if it.get('_a') else ''
            out.append(f'<article class="feature"{idattr}>')
            out.append(f'<h3>{lv}{esc(it.get("name",""))}{rk_html}{ref}</h3>')
            out.append(f'<div class="ftext">{paras(it.get("text",""))}</div>')
            out.append('</article>')
        out.append('</div>')
    out.append('</section>')
    return '\n'.join(out)


def render_levels(sec, featmap=None, opt_all=None, feat_anchor=None, used_anchors=None, featname=None):
    featmap = featmap or {}
    opt_all = opt_all or {}
    feat_anchor = feat_anchor or {}
    used_anchors = used_anchors if used_anchors is not None else set()
    featname = featname or {}
    sid = sec.get('_i', 0)
    out = [f'<section id="sec-{abs(hash(sec.get("title","")))}" class="block"><h2>{esc(sec.get("title", "等級"))}</h2><div class="levels">']
    for j, r in enumerate(sec.get('rows', [])):
        badge = r.get('level') or ''
        label = r.get('label') or ''
        price = r.get('price')
        out.append(f'<article class="level-card" id="lv-{sid}-{j}" data-branch="{esc(r.get("branch") or "")}">')
        out.append(f'<div class="lv-head"><span class="lv-badge">{esc(badge)}</span>')
        if label and label not in (badge, f'{badge} 級', f'{badge}級'):
            out.append(f'<span class="lv-label">{esc(label)}</span>')
        if price:
            out.append(f'<span class="price">{esc(price)}</span>')
        elif r.get('effectivePrice'):
            out.append(f'<span class="price price-rule" title="原文未標此級價格；依規則預設價">{esc(r["effectivePrice"])}<small>（預設價）</small></span>')
        out.append('<button class="copy" type="button" onclick="copyCard(this)">複製本級</button></div>')
        if r.get('branch'):
            out.append(f'<div class="lv-branch">{esc(r["branch"])}</div>')
        marks = []
        if r.get('pool'):
            marks.append(f'<span class="mark pool">能量池：{esc(r["pool"])}</span>')
        if r.get('trees'):
            for t in r['trees']:
                marks.append(f'<span class="mark tree">技能樹：{esc(t)}</span>')
        if r.get('attributes'):
            marks.append(f'<span class="mark attr">屬性：{esc(r["attributes"])}</span>')
        if r.get('bonus'):
            marks.append(f'<span class="mark bonus">基本加成：{esc(r["bonus"])}</span>')
        if marks:
            out.append('<div class="marks">' + ''.join(marks) + '</div>')
        tr = r.get('traits') or []
        if tr:
            out.append('<div class="trait-blocks">')
            for t in tr:
                nm = t.get('name', '')
                k1 = (r.get('branch') or None, r.get('level'), nm)
                k2 = (None, r.get('level'), nm)
                it = featmap.get(k1) or featmap.get(k2) or {}
                matched = k1 if k1 in featmap else (k2 if k2 in featmap else None)
                if not it and featname.get(nm):
                    it = featname[nm]
                    matched = (it.get('branch') or None, it.get('level'), nm)
                anchor = feat_anchor.get(matched) if matched else None
                id_attr = ''
                if anchor and anchor not in used_anchors:
                    used_anchors.add(anchor)
                    id_attr = f' id="{anchor}"'
                rk = it.get('rank') or t.get('rank') or ''
                rk_html = '' if (not rk or rk == '無') else f'<span class="rank">{esc(rk)}</span>'
                out.append(f'<div class="tb"{id_attr} data-trait="{esc(nm)}" data-level="{esc(r.get("level") or "")}">')
                out.append(f'<div class="tb-name">{esc(nm)}{rk_html}</div>')
                txt = it.get('text')
                if txt:
                    out.append(f'<div class="tb-text">{paras(txt)}</div>')
                lvkey = r.get('level') or ''
                pre = ''
                if opt_all:
                    om = opt_all.get(nm) or {}
                    pre = ''.join(paras(x) for x in om.get(lvkey, []))
                out.append(f'<div class="tb-choice" data-choice-level="{esc(lvkey)}" data-trait="{esc(nm)}">{pre}</div>')
                out.append(child_links(it))
                out.append('</div>')
            out.append('</div>')
        if r.get('pick') or r.get('gift'):
            parts = []
            if r.get('gift'):
                parts.append('贈送：' + str(r['gift']))
            if r.get('pick'):
                parts.append('擇招：' + str(r['pick']))
            out.append('<div class="special">' + paras('\n\n'.join(parts)) + '</div>')
        elif r.get('special'):
            sp = str(r['special'])
            if '\n' in sp:
                out.append('<div class="special">' + paras(sp) + '</div>')
            else:
                out.append(f'<p class="special"><b>特殊：</b>{esc(sp)}</p>')
        if r.get('text'):
            out.append(f'<div class="lv-text">{paras(r["text"])}</div>')
        out.append('</article>')
    out.append('</div></section>')
    return '\n'.join(out)


def render_features(sec):
    out = [f'<section class="block"><h2>{esc(sec.get("title", "特性"))}</h2><div class="features">']
    for it in sec.get('items', []):
        rk = it.get('rank') or ''
        rk_html = '' if (not rk or rk == '無') else f' <span class="rank">{esc(rk)}</span>'
        lv = f'<span class="lv-mini">{esc(it.get("level"))}</span>' if it.get('level') else ''
        ref = f'<span class="ref">{esc(it["ref"])}</span>' if it.get('ref') else ''
        idattr = f' id="{esc(it["_a"])}"' if it.get('_a') else ''
        out.append(f'<article class="feature"{idattr}>')
        out.append(f'<h3>{lv}{esc(it.get("name",""))}{rk_html}{ref}</h3>')
        out.append(f'<div class="ftext">{paras(it.get("text",""))}</div>')
        out.append(child_links(it))
        out.append('</article>')
    out.append('</div></section>')
    return '\n'.join(out)


def render_skills(sec):
    items = sec.get('items', [])
    sid = sec.get('_i', 0)
    pos = {id(it): j for j, it in enumerate(items)}
    out = [f'<section class="block"><h2>{esc(sec.get("title", "技能"))}</h2>']

    def card(it, br):
        price = f'<span class="price">{esc(it["price"])}</span>' if it.get('price') else ''
        lines = [f'<article class="skill" id="k-{sid}-{pos[id(it)]}" data-branch="{esc(br)}">',
                 f'<h4>{esc(it.get("name",""))}{price}</h4>']
        meta = []
        for lab, key in (('動作', 'action'), ('消耗', 'cost'), ('啓動DC', 'dc'), ('射程', 'range'),
                         ('範圍', 'area'), ('目標', 'target'), ('持續', 'duration'),
                         ('威力值', 'power'), ('專業', 'profession'), ('成分', 'components'),
                         ('關鍵詞', 'keywords'), ('對抗', 'opposed')):
            if it.get(key):
                meta.append(f'<span><b>{lab}</b>{esc(it[key])}</span>')
        if meta:
            lines.append('<div class="smeta">' + ''.join(meta) + '</div>')
        body = []
        if it.get('text'):
            body.append(paras(it['text']))
        if it.get('effect'):
            body.append(f'<div class="effect">{paras(it["effect"])}</div>')
        if body:
            lines.append(''.join(body))
        if it.get('note'):
            lines.append(f'<p class="snote">{esc(it["note"])}</p>')
        lines.append('</article>')
        return '\n'.join(lines)

    group_by = sec.get('group_by') or 'branch'
    if group_by == 'level':
        # 先依等級（D→S）分組，再依 branch（流派）分組（例：九劍宗師 九派武術）
        level_order = sec.get('level_order') or ['D', 'C', 'B', 'A', 'AA', 'S']

        def lkey(l):
            return level_order.index(l) if l in level_order else 99
        by_lv = {}
        for it in items:
            by_lv.setdefault(it.get('level') or '', []).append(it)
        branch_order = []
        for s in sec.get('branch_order') or []:
            if s not in branch_order:
                branch_order.append(s)
        for it in items:
            b = it.get('branch') or ''
            if b and b not in branch_order:
                branch_order.append(b)
        for lv in sorted(by_lv, key=lkey):
            out.append(f'<div class="skill-level-group" data-level="{esc(lv)}">')
            if lv:
                out.append(f'<div class="skill-lv">{esc(lv)}</div>')
            sub = {}
            for it in by_lv[lv]:
                br = it.get('branch') or ''
                sub.setdefault(br, []).append(it)
            for br in sorted(sub, key=lambda b: branch_order.index(b) if b in branch_order else 999):
                out.append(f'<div class="skill-branch" data-branch="{esc(br)}">')
                if br:
                    out.append(f'<h3 class="branch-h sub">{esc(br)}</h3>')
                out.append('<div class="skills">')
                for it in sub[br]:
                    out.append(card(it, br))
                out.append('</div>')
                out.append('</div>')
            out.append('</div>')
        out.append('</section>')
        return '\n'.join(out)
    # 預設：先 branch（流派／技能樹）再 level
    groups = {}
    for it in items:
        br = it.get('branch') or sec.get('branch') or ''
        groups.setdefault(br, {}).setdefault(it.get('level') or '', []).append(it)
    for br in groups:
        out.append(f'<div class="skill-branch" data-branch="{esc(br)}">')
        if br:
            out.append(f'<h3 class="branch-h">{esc(br)}</h3>')
        for lv in groups[br]:
            if lv:
                out.append(f'<div class="skill-lv">{esc(lv)}</div>')
            out.append('<div class="skills">')
            for it in groups[br][lv]:
                out.append(card(it, br))
            out.append('</div>')
        out.append('</div>')
    out.append('</section>')
    return '\n'.join(out)


def render_items(sec):
    out = [f'<section class="block"><h2>{esc(sec.get("title", "物品"))}</h2><div class="items">']
    for j, it in enumerate(sec.get('items', [])):
        out.append(f'<article class="item-card" id="item-{sec.get("_i", 0)}-{j}">')
        out.append('<div class="item-head">')
        out.append(f'<h3>{esc(it.get("name",""))}</h3>')
        if it.get('essence'):
            out.append(f'<span class="ibadge ib-ess">{esc(it["essence"])}</span>')
        if it.get('category'):
            out.append(f'<span class="ibadge">{esc(it["category"])}</span>')
        if it.get('level'):
            out.append(f'<span class="ibadge ib-lv">{esc(it["level"])}</span>')
        if it.get('size'):
            out.append(f'<span class="isize">體積 {esc(it["size"])}</span>')
        if it.get('price'):
            out.append(f'<span class="price">{esc(it["price"])}</span>')
        out.append('</div>')
        stats = it.get('stats') or []
        if stats:
            out.append('<div class="imeta">' + ''.join(
                f'<span><b>{esc(str(s.get("k","")))}</b>{esc(str(s.get("v","")))}</span>' for s in stats) + '</div>')
        if it.get('text'):
            out.append(f'<div class="itext">{paras(it["text"])}</div>')
        if it.get('prerequisite'):
            out.append(f'<p class="snote"><b>前提：</b>{esc(it["prerequisite"])}</p>')
        ab = it.get('abilities') or []
        if ab:
            out.append('<div class="iabs">')
            for a in ab:
                out.append(f'<div class="iabil"><b>{esc(a.get("name",""))}</b><div>{paras(a.get("text",""))}</div></div>')
            out.append('</div>')
        if it.get('note'):
            out.append(f'<p class="snote">{esc(it["note"])}</p>')
        out.append('</article>')
    out.append('</div></section>')
    return '\n'.join(out)


def render_attachments(sec):
    out = [f'<section class="block"><h2>{esc(sec.get("title", "附屬"))}</h2><div class="features">']
    sid = sec.get('_i', 0)
    for j, it in enumerate(sec.get('items', [])):
        rel = f'<span class="rank">{esc(it["relation"])}</span>' if it.get('relation') else ''
        ref = f'<span class="ref">{esc(it["ref"])}</span>' if it.get('ref') else ''
        out.append(f'<article class="feature" id="a-{sid}-{j}"><h3>{esc(it.get("name",""))}{rel}{ref}</h3><div class="ftext">{paras(it.get("text",""))}</div></article>')
    out.append('</div></section>')
    return '\n'.join(out)


def render_matrix(sec):
    out = [f'<section class="block"><h2>{esc(sec.get("title", "表"))}</h2><div class="tablewrap"><table><thead><tr>']
    for h in sec.get('headers', []):
        out.append(f'<th>{esc(h)}</th>')
    out.append('</tr></thead><tbody>')
    for r in sec.get('rows', []):
        out.append('<tr>' + ''.join(f'<td>{esc(c)}</td>' for c in r) + '</tr>')
    out.append('</tbody></table></div></section>')
    return '\n'.join(out)


def render_prose(sec):
    title = f'<h2>{esc(sec["title"])}</h2>' if sec.get('title') else ''
    return f'<section class="block">{title}<div class="prose">{paras(sec.get("text",""))}</div></section>'


def render_children(sec):
    out = [f'<section class="block"><h2>{esc(sec.get("title", "子資料來源"))}</h2><div class="children">']
    for it in sec.get('items', []):
        href = esc(str(it.get('id', '')).replace('/', '__') + '.html')
        rel = f'<span class="rank">{esc(it["relation"])}</span>' if it.get('relation') else ''
        ref = f'<span class="ref">{esc(it["ref"])}</span>' if it.get('ref') else ''
        out.append(f'<a class="child-card" href="{href}"><span class="child-name">{esc(it.get("name", ""))}</span>{rel}{ref}<span class="child-go">前往 →</span></a>')
    out.append('</div></section>')
    return '\n'.join(out)


def render_level_preview(cfg):
    levels = cfg.get('levels') or ['D', 'C', 'B', 'A', 'AA', 'S']
    out = [f'<section id="lvl-preview" class="block preview-board"><h2>{esc(cfg.get("title", "選級預覽"))}</h2>']
    if cfg.get('note'):
        out.append(f'<p class="opt-note">{esc(cfg["note"])}</p>')
    out.append('<div class="lvl-pre-bar">')
    for lv in levels:
        out.append(f'<button type="button" class="lvl-pre-btn" data-level="{esc(lv)}" onclick="showLevel(this.dataset.level)">{esc(lv)}</button>')
    out.append('<button type="button" class="opt-clear" onclick="copyPreview()">複製此級</button></div>')
    out.append('<div class="lvl-pre-body" id="lvl-pre-body"></div>')
    out.append('<div class="opt-status" id="lvl-pre-status"></div></section>')
    return '\n'.join(out)


def render_options(sec):
    title = esc(sec.get('title', '選項'))
    out = [f'<section class="block options-board"><h2>{title}</h2>']
    if sec.get('note'):
        out.append(f'<p class="opt-note">{esc(sec["note"])}</p>')
    if sec.get('rule'):
        out.append(f'<p class="opt-rule">原文：{esc(sec["rule"])}</p>')
    multi = bool(sec.get('allowMulti'))
    itype = 'checkbox' if multi else 'radio'
    if not multi:
        out.append('<p class="opt-hint">（互斥選項：只能選一項）</p>')
    out.append('<div class="opt-bar">')
    for o in sec.get('options', []):
        out.append(f'<label class="opt-choice"><input type="{itype}" name="uhtrpg-option" value="{esc(o.get("id",""))}" onchange="applyChoice()"> {esc(o.get("name",""))}</label>')
    out.append('<button class="opt-clear" type="button" onclick="clearChoice()">清除選擇（全部）</button>')
    out.append('</div><div class="opt-status" id="opt-status">目前顯示：全部（自由預覽）</div>')
    if not sec.get('traits'):
        out.append('<div class="opt-result" id="opt-result"></div>')
    out.append('</section>')
    return '\n'.join(out)


CSS = r'''
:root{--ink:#1c1916;--muted:#6b6258;--paper:#f7f1e5;--card:#fffdf7;--line:#d9cfbc;--accent:#8c2f21;--gold:#b8862b;--blue:#2f5d7c;}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--paper);color:var(--ink);font-family:"Noto Serif TC","Source Han Serif TC","Songti TC","Microsoft JhengHei",serif;line-height:1.85;font-size:16.5px;background-image:radial-gradient(rgba(140,47,33,.03) 1px,transparent 1px);background-size:6px 6px}
main{max-width:880px;margin:0 auto;padding:48px 28px 90px}
header.kicker{letter-spacing:.35em;font-size:.78rem;color:var(--accent);text-transform:uppercase;margin-bottom:6px}
h1{font-size:2.5rem;line-height:1.25;margin:0 0 10px;letter-spacing:.04em}
h1::after{content:"";display:block;width:72px;height:3px;background:var(--accent);margin-top:14px}
.meta{display:flex;flex-wrap:wrap;gap:8px 18px;margin:18px 0 6px;font-size:.92rem;color:var(--muted)}
.meta b{color:var(--ink);font-weight:600;margin-right:6px}
.summary{margin:18px 0 8px;padding:16px 20px;border-left:3px solid var(--gold);background:linear-gradient(90deg,rgba(184,134,43,.08),transparent 70%)}
.summary p{margin:.45em 0}
nav.toc{margin:26px 0 8px;font-size:.88rem;color:var(--muted);display:flex;flex-wrap:wrap;gap:6px 16px}
nav.toc a{color:var(--muted);text-decoration:none;border-bottom:1px dotted var(--line)}
section.block{margin:46px 0 0}
h2{font-size:1.45rem;letter-spacing:.08em;margin:0 0 16px;padding-bottom:8px;border-bottom:1px solid var(--line)}
h2::before{content:"◆";color:var(--accent);font-size:.7em;margin-right:10px;vertical-align:middle}
.levels{display:flex;flex-direction:column;gap:14px}
.level-card{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:16px 22px;box-shadow:0 1px 0 rgba(0,0,0,.03)}
.lv-head{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
.lv-badge{display:inline-flex;align-items:center;justify-content:center;min-width:44px;height:44px;padding:0 10px;border-radius:50%;background:var(--accent);color:#fff;font-size:1.05rem;letter-spacing:.02em;font-weight:700}
.lv-label{font-size:1.12rem;font-weight:700;letter-spacing:.03em}
.price{margin-left:auto;font-family:Georgia,"Times New Roman",serif;font-size:1rem;font-weight:700;color:var(--accent);background:#fbf1df;border:1px solid #e8d3a9;border-radius:999px;padding:2px 14px;white-space:nowrap}
.price-rule{background:#f4f4f2;border-color:#d8d8d3;color:#6b6b66;font-weight:600}
.price-rule small{font-size:.72rem;font-weight:400;margin-left:2px}
.lv-branch{font-size:.85rem;color:var(--muted);margin-top:4px}
.marks{margin-top:10px;display:flex;flex-wrap:wrap;gap:8px}
.mark{font-size:.86rem;padding:2px 10px;border-radius:3px;background:#edf2f4;border:1px solid #cfdde3;color:var(--blue)}
.mark.tree{background:#eef5ee;border-color:#cfdfcf;color:#3b5a38}
ul.traits{margin:10px 0 2px;padding:0;list-style:none;display:flex;flex-wrap:wrap;gap:6px 14px}
ul.traits li{font-weight:600}
.rank{display:inline-block;font-size:.74rem;font-weight:600;color:var(--accent);border:1px solid #dcb2a8;background:#fbeeea;border-radius:3px;padding:0 7px;margin-left:8px;vertical-align:1px}
.special,.lv-text{margin:10px 0 0;font-size:.95rem}
.features{display:flex;flex-direction:column;gap:16px}
.feature h3{margin:0 0 6px;font-size:1.08rem;letter-spacing:.02em}
.lv-mini{display:inline-block;font-size:.74rem;color:#fff;background:var(--accent);border-radius:3px;padding:0 7px;margin-right:8px;vertical-align:1px;font-weight:400}
.ref{float:right;font-size:.74rem;color:#a59a8b;font-weight:400;font-family:Georgia,serif;letter-spacing:.02em}
.ftext p{margin:.35em 0}
.branch-h{margin:26px 0 6px;font-size:1.12rem;letter-spacing:.06em;color:var(--accent);border-left:4px solid var(--accent);padding-left:10px}
.skill-lv{font-size:.82rem;letter-spacing:.25em;color:var(--muted);margin:16px 0 6px;border-bottom:1px dashed var(--line);padding-bottom:3px}
.skills{display:flex;flex-direction:column;gap:10px}
.skill{background:var(--card);border:1px solid var(--line);border-left:3px solid var(--gold);border-radius:4px;padding:10px 16px}
.skill h4{margin:0 0 4px;font-size:1.03rem;letter-spacing:.02em}
.skill h4 .price{font-size:.82rem;padding:0 10px;margin-left:10px;vertical-align:1px}
.smeta{display:flex;flex-wrap:wrap;gap:2px 16px;font-size:.84rem;color:var(--muted);margin:2px 0 4px}
.smeta b{color:var(--ink);font-weight:600;margin-right:5px}
.skill p{margin:.3em 0;font-size:.95rem}
.effect{margin:.2em 0}
.snote{color:var(--muted);font-size:.86rem}
.tablewrap{overflow-x:auto}
table{border-collapse:collapse;width:100%;background:var(--card);font-size:.92rem}
th,td{border:1px solid var(--line);padding:7px 10px;text-align:left;vertical-align:top}
th{background:#f0e6d2;letter-spacing:.05em}
.prose p{margin:.5em 0}
footer{margin-top:70px;padding-top:16px;border-top:1px solid var(--line);color:var(--muted);font-size:.8rem;display:flex;justify-content:space-between;flex-wrap:wrap;gap:6px}
@media print{body{background:#fff}main{padding:0}.level-card,.skill,.feature{break-inside:avoid}}
@media (max-width:620px){h1{font-size:2rem}main{padding:28px 16px 60px}.price{margin-left:0}}
.trait-blocks{margin-top:12px;border-top:1px dashed var(--line);padding-top:8px;display:flex;flex-direction:column;gap:10px}
.tb-name{font-weight:700;font-size:1.02rem;letter-spacing:.01em}
.tb-text{margin-top:2px;font-size:.95rem}
.tb-text p{margin:.3em 0}
.copy{margin-left:auto;font-size:.78rem;cursor:pointer;border:1px solid var(--line);background:#fff;color:var(--muted);border-radius:4px;padding:3px 10px;font-family:inherit;line-height:1.6}
.copy:hover{border-color:var(--accent);color:var(--accent)}
.toast{position:fixed;bottom:24px;left:50%;transform:translateX(-50%);background:#1c1916;color:#fff;padding:8px 18px;border-radius:4px;font-size:.85rem;opacity:0;transition:opacity .2s;pointer-events:none;z-index:99}
.toast.show{opacity:.92}
@media print{.copy{display:none}}
.parent-link{font-size:.85rem;color:var(--muted);margin:0 0 6px}
.parent-link a{color:var(--accent);text-decoration:none;border-bottom:1px solid rgba(140,47,33,.3)}
.rel-pill{display:inline-block;font-size:.72rem;border:1px solid #dcb2a8;background:#fbeeea;color:var(--accent);border-radius:3px;padding:0 7px;margin-left:6px}
.children{display:flex;flex-direction:column;gap:8px}
.child-card{display:flex;align-items:center;gap:10px;background:var(--card);border:1px solid var(--line);border-left:3px solid var(--accent);border-radius:4px;padding:9px 14px;color:var(--ink);text-decoration:none}
.child-card:hover{border-color:var(--accent);background:#fff}
.child-name{font-weight:700;font-size:1.02rem}
.child-go{margin-left:auto;font-size:.8rem;color:var(--muted)}
.child-card .ref{float:none;margin-left:auto}
.trait-children{margin-top:5px;font-size:.86rem}
.trait-children a.child-link{color:var(--accent);text-decoration:none;border-bottom:1px solid rgba(140,47,33,.35);padding-bottom:1px}
.trait-children a.child-link:hover{border-bottom-color:var(--accent)}
.tb-choice p{margin:.28em 0}
.tb-choice.chosen{background:#fbf1df;border-left:3px solid var(--gold);padding:4px 10px;border-radius:3px;margin-top:4px}
.opt-note{font-size:.9rem;color:var(--muted);margin:0 0 10px}
.opt-rule{font-size:.86rem;color:var(--muted);background:#fff;border-left:3px solid var(--line);padding:6px 12px;margin:0 0 10px}
.opt-hint{font-size:.82rem;color:var(--muted);margin:0 0 6px}
.opt-result{margin-top:10px}
.opt-item{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:8px 14px;margin:6px 0}
.opt-item h4{margin:2px 0 4px;font-size:.95rem;color:var(--accent)}
.opt-result .ob{margin:4px 0;font-size:.92rem}
.opt-result .ob-key{display:inline-block;font-size:.78rem;background:#fff;border:1px solid var(--line);border-radius:4px;padding:0 6px;margin-right:6px;color:var(--muted)}
.opt-result .ob p{display:inline;margin:0}
.opt-result .ob p+p{display:block}
.opt-bar{display:flex;flex-wrap:wrap;gap:8px 18px;margin:4px 0 8px}
.opt-choice{cursor:pointer;font-size:.95rem;display:inline-flex;align-items:center;gap:5px;background:var(--card);border:1px solid var(--line);border-radius:999px;padding:3px 14px}
.opt-choice:hover{border-color:var(--accent)}
.opt-status{font-size:.85rem;color:var(--accent);margin-top:4px}
.opt-clear{font-size:.8rem;border:1px solid var(--line);background:#fff;color:var(--muted);border-radius:999px;padding:3px 14px;cursor:pointer;font-family:inherit}
.opt-clear:hover{border-color:var(--accent);color:var(--accent)}
.branch-bar{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:18px 0 4px;font-size:.9rem}
.bb-label{color:var(--muted)}
.bb-btn{font-size:.85rem;border:1px solid var(--line);background:#fff;color:var(--muted);border-radius:999px;padding:2px 12px;cursor:pointer;font-family:inherit}
.bb-btn:hover{border-color:var(--accent);color:var(--accent)}
.bb-btn.on{background:var(--accent);color:#fff;border-color:var(--accent)}
.bb-status{margin-left:6px;font-size:.8rem;color:var(--muted)}
.skill-level-group{margin-bottom:8px}
.branch-h.sub{font-size:.95rem;margin:8px 0 3px;color:var(--muted);border-bottom:none}
.preview-board{background:linear-gradient(180deg,rgba(184,134,43,.10),rgba(255,253,247,.6));border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:6px;padding:14px 20px;margin-top:20px}
.preview-board h2{border-bottom:none;margin-bottom:6px;padding-bottom:0}
.lvl-pre-bar{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:4px 0 8px}
.lvl-pre-btn{font-size:.85rem;border:1px solid var(--line);background:#fff;color:var(--muted);border-radius:999px;padding:2px 12px;cursor:pointer;font-family:inherit}
.lvl-pre-btn:hover{border-color:var(--accent);color:var(--accent)}
.lvl-pre-btn.on{background:var(--accent);color:#fff;border-color:var(--accent)}
.pv-ver{margin:8px 0;padding:6px 10px;border-left:3px solid var(--line);background:var(--card);border-radius:4px}
.pv-ver h4{margin:0 0 2px;font-size:.88rem;color:var(--muted)}
.pv-tag{font-size:.76rem;margin-left:4px;font-weight:normal}
.pv-ver.pv-current{border-left-color:var(--accent)}
.pv-text p{margin:.3em 0}
del{color:#b3261e;text-decoration:line-through;text-decoration-thickness:1px}
.pv-table{border-collapse:collapse;width:100%;font-size:.85rem;margin:4px 0 10px}
.pv-table th,.pv-table td{border:1px solid var(--line);padding:4px 6px;text-align:left;vertical-align:top}
.pv-table th{background:rgba(184,134,43,.12)}
.options-board{background:linear-gradient(180deg,rgba(184,134,43,.10),rgba(255,253,247,.6));border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:6px;padding:14px 20px;margin-top:26px}
.options-board h2{border-bottom:none;margin-bottom:6px;padding-bottom:0}
.tb-choice:empty{display:none}
.items{display:flex;flex-direction:column;gap:14px}
.item-card{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:14px 20px;box-shadow:0 1px 0 rgba(0,0,0,.03)}
.item-head{display:flex;align-items:center;flex-wrap:wrap;gap:6px 10px}
.item-head h3{margin:0;font-size:1.14rem;letter-spacing:.02em}
.ibadge{display:inline-block;font-size:.74rem;border:1px solid #cfdde3;background:#edf2f4;color:var(--blue);border-radius:3px;padding:0 7px;vertical-align:1px}
.ibadge.ib-ess{border-color:#dcb2a8;background:#fbeeea;color:var(--accent)}
.ibadge.ib-lv{border-color:#e8d3a9;background:#fbf1df;color:var(--accent);font-weight:700}
.isize{font-size:.82rem;color:var(--muted)}
.imeta{display:flex;flex-wrap:wrap;gap:2px 16px;font-size:.86rem;color:var(--muted);margin:6px 0 2px}
.imeta b{color:var(--ink);font-weight:600;margin-right:5px}
.itext{margin-top:4px}
.itext p{margin:.35em 0;font-size:.95rem}
.iabs{margin-top:8px;border-top:1px dashed var(--line);padding-top:6px;display:flex;flex-direction:column;gap:8px}
.iabil b{font-size:.98rem;letter-spacing:.01em}
.iabil div{font-size:.93rem}
.iabil p{margin:.25em 0}
'''


def render(d):
    out = []
    out.append('<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8">')
    out.append('<meta name="viewport" content="width=device-width,initial-scale=1">')
    out.append(f'<title>{esc(d.get("name"))} — UHTRPG 資源</title>')
    out.append(f'<script type="application/json" id="uhtrpg-resource">{json.dumps(d, ensure_ascii=False)}</script>')
    out.append(f'<style>{CSS}</style></head><body><main>')
    out.append(f'<header><div class="kicker">{esc(d.get("type",""))}</div>')
    if d.get('parent'):
        pname = d.get('parent_name') or d.get('parent', '')
        prel = f' <span class="rel-pill">{esc(d.get("relation", ""))}</span>' if d.get('relation') else ''
        out.append(f'<div class="parent-link">子資料來源 · <a href="{esc(str(d["parent"]).replace("/", "__"))}.html">← {esc(pname)}</a>{prel}</div>')
    out.append(f'<h1>{esc(d.get("name",""))}</h1>')
    meta = []
    if d.get('essence'):
        meta.append(f'<span><b>本質</b>{esc(d["essence"])}</span>')
    if d.get('prerequisite'):
        meta.append(f'<span><b>前提</b>{esc(d["prerequisite"])}</span>')
    if d.get('oncePrice'):
        meta.append(f'<span><b>取得價格</b>{esc(d["oncePrice"])}</span>')
    if meta:
        out.append('<div class="meta">' + ''.join(meta) + '</div>')
    if d.get('summary'):
        out.append('<div class="summary">' + paras(d['summary']) + '</div>')
    out.append('</header>')
    secs = d.get('sections') or []
    # 特性全文 lookup：(branch, level, name) → feature item（branch 可為 None）
    featmap = {}
    feat_key_anchor = {}
    feat_item_anchor = {}
    featname = {}
    featname_cnt = {}
    for si, s in enumerate(secs):
        if s.get('kind') == 'features':
            for j, it in enumerate(s.get('items', [])):
                key = (it.get('branch') or None, it.get('level'), it.get('name'))
                featmap.setdefault(key, it)
                feat_key_anchor.setdefault(key, f'f-{si}-{j}')
                feat_item_anchor[id(it)] = f'f-{si}-{j}'
                nm = it.get('name')
                featname_cnt[nm] = featname_cnt.get(nm, 0) + 1
                featname[nm] = it
    featname = {k: v for k, v in featname.items() if featname_cnt.get(k) == 1}
    used_keys = set()
    for s in secs:
        if s.get('kind') == 'levels':
            for r in s.get('rows', []):
                for t in r.get('traits') or []:
                    k = (r.get('branch') or None, r.get('level'), t.get('name'))
                    if k in featmap:
                        used_keys.add(k)
                    elif (None, r.get('level'), t.get('name')) in featmap:
                        used_keys.add((None, r.get('level'), t.get('name')))
    leftover = [it for s in secs if s.get('kind') == 'features' for it in s.get('items', [])
                if (it.get('branch') or None, it.get('level'), it.get('name')) not in used_keys]
    tree_leftover = [dict(it, _a=feat_item_anchor.get(id(it))) for it in leftover if it.get('tree')]
    other_leftover = [dict(it, _a=feat_item_anchor.get(id(it))) for it in leftover if not it.get('tree')]
    # options benefits：trait → level → [texts]（options.traits 未指定時相容舊資料：只目標「呼吸法」）
    opt_all = {}
    for s in secs:
        if s.get('kind') == 'options':
            for tname in (s.get('traits') or ['呼吸法']):
                d = opt_all.setdefault(tname, {})
                for o in s.get('options', []):
                    for lv, txt in (o.get('benefits') or {}).items():
                        d.setdefault(lv, []).append(txt)
    options_sec = next((s for s in secs if s.get('kind') == 'options'), None)
    preview_cfg = d.get('level_preview') or None
    # TOC
    anchors = []
    opt_anchor_done = False
    pre_anchor_done = False
    for i, s in enumerate(secs):
        if s.get('kind') in ('features', 'options'):
            continue
        if s.get('kind') == 'levels' and options_sec is not None and not opt_anchor_done:
            anchors.append(f'<a href="#opts-board">{esc(options_sec.get("title", "選項"))}</a>')
            opt_anchor_done = True
        if s.get('kind') == 'levels' and preview_cfg is not None and not pre_anchor_done:
            anchors.append(f'<a href="#lvl-preview">{esc(preview_cfg.get("title", "選級預覽"))}</a>')
            pre_anchor_done = True
        if s.get('title'):
            anchors.append(f'<a href="#s{i}">{esc(s["title"])}</a>')
    if options_sec is not None and not opt_anchor_done:
        anchors.append(f'<a href="#opts-board">{esc(options_sec.get("title", "選項"))}</a>')
    if tree_leftover:
        anchors.append('<a href="#tree-traits">技能樹特性</a>')
    if other_leftover:
        anchors.append('<a href="#extra-features">其他特性</a>')
    if anchors:
        out.append('<nav class="toc">' + ' '.join(anchors) + '</nav>')
    fns = {'levels': render_levels, 'features': render_features, 'skills': render_skills,
           'attachments': render_attachments, 'matrix': render_matrix, 'prose': render_prose,
           'children': render_children, 'options': render_options, 'items': render_items}
    branch_vals = []
    for s in secs:
        if s.get('kind') == 'levels':
            for r in s.get('rows', []):
                b = r.get('branch')
                if b and b not in branch_vals:
                    branch_vals.append(b)
    options_rendered = False
    preview_rendered = False
    branch_bar_rendered = False
    tree_rendered = False
    used_feat_anchors = set()
    for i, s in enumerate(secs):
        if s.get('kind') in ('features', 'options'):
            continue
        if s.get('kind') == 'levels' and options_sec is not None and not options_rendered:
            ob = render_options(options_sec)
            out.append(ob.replace('<section ', '<section id="opts-board" ', 1))
            options_rendered = True
        if s.get('kind') == 'levels' and preview_cfg is not None and not preview_rendered:
            out.append(render_level_preview(preview_cfg))
            preview_rendered = True
        if s.get('kind') == 'levels' and len(branch_vals) > 1 and not branch_bar_rendered:
            bb = ['<div class="branch-bar" id="branch-bar"><span class="bb-label">分支：</span>',
                  '<button type="button" class="bb-btn on" data-b="" onclick="setBranch(this.dataset.b)">全部</button>']
            for bv in branch_vals:
                bb.append(f'<button type="button" class="bb-btn" data-b="{esc(bv)}" onclick="setBranch(this.dataset.b)">{esc(bv)}</button>')
            bb.append('<span class="bb-status" id="branch-status">目前顯示：全部分支</span></div>')
            out.append(''.join(bb))
            branch_bar_rendered = True
        if s.get('kind') == 'skills' and tree_leftover and not tree_rendered:
            out.append(render_tree_features(tree_leftover))
            tree_rendered = True
        if s.get('kind') == 'levels':
            html_s = render_levels(dict(s, _i=i), featmap, opt_all, feat_key_anchor, used_feat_anchors, featname)
        elif s.get('kind') == 'items':
            html_s = render_items(dict(s, _i=i))
        elif s.get('kind') in ('skills', 'attachments'):
            html_s = fns[s['kind']](dict(s, _i=i))
        else:
            html_s = fns[s['kind']](s)
        # inject anchor id
        html_s = html_s.replace('<section ', f'<section id="s{i}" ', 1)
        out.append(html_s)
    if tree_leftover and not tree_rendered:
        out.append(render_tree_features(tree_leftover))
        tree_rendered = True
    if other_leftover:
        html_s = render_features({'kind': 'features', 'title': '其他特性', 'items': other_leftover})
        html_s = html_s.replace('<section ', '<section id="extra-features" ', 1)
        out.append(html_s)
    out.append(f'<footer><span>來源：{esc(d.get("source",""))}</span><span>UHTRPG 資源資料 v1</span></footer>')
    out.append('</main><div id="toast" class="toast"></div>')
    out.append('''<script>
function copyCard(btn){
  var card = btn.closest('.level-card');
  var clone = card.cloneNode(true);
  clone.querySelectorAll('button').forEach(function(b){ b.remove(); });
  var text = clone.innerText.replace(/\\n{3,}/g, '\\n\\n').trim();
  function done(){ var t = document.getElementById('toast'); if(!t) return; t.textContent = '已複製本級內容'; t.classList.add('show'); setTimeout(function(){ t.classList.remove('show'); }, 1400); }
  function fallback(){ var ta = document.createElement('textarea'); ta.value = text; ta.style.position='fixed'; ta.style.opacity='0'; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); done(); } catch(e) {} document.body.removeChild(ta); }
  if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(text).then(done, fallback); } else { fallback(); }
}
</script>''')
    out.append('''<script>
(function(){
  var RES = JSON.parse(document.getElementById('uhtrpg-resource').textContent);
  var OPT = null;
  RES.sections.forEach(function(s){ if (s.kind === 'options') OPT = s; });
  function escHtml(s){ return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;'); }
  function pHtml(t){ return String(t || '').split(/\\n+/).filter(Boolean).map(function(x){ return '<p>' + escHtml(x) + '</p>'; }).join(''); }
  var BRANCH_SCHOOLS = {};
  RES.sections.forEach(function(s){
    if (s.kind === 'levels') (s.rows || []).forEach(function(r){
      if (r.branch && r.schools && r.schools.length) BRANCH_SCHOOLS[r.branch] = r.schools;
    });
  });
  window.setBranch = function(b){
    document.querySelectorAll('.level-card').forEach(function(card){
      var b0 = card.getAttribute('data-branch') || '';
      card.style.display = (!b || b0 === '' || b0 === b) ? '' : 'none';
    });
    if (Object.keys(BRANCH_SCHOOLS).length) {
      document.querySelectorAll('.skill-branch').forEach(function(w){
        var br = w.getAttribute('data-branch') || '';
        var allowed = b ? BRANCH_SCHOOLS[b] : null;
        if (!allowed) { w.style.display = ''; }
        else { w.style.display = (br === '' || br === '共通' || allowed.indexOf(br) >= 0) ? '' : 'none'; }
      });
      document.querySelectorAll('.skill-level-group').forEach(function(g){
        var vis = Array.prototype.some.call(g.querySelectorAll('.skill-branch'), function(w){ return w.style.display !== 'none'; });
        g.style.display = vis ? '' : 'none';
      });
    }
    document.querySelectorAll('.bb-btn').forEach(function(btn){ btn.classList.toggle('on', (btn.getAttribute('data-b') || '') === (b || '')); });
    var st = document.getElementById('branch-status');
    if (st) st.textContent = b ? ('目前顯示：' + b + '（其他分支隱藏）') : '目前顯示：全部分支';
  };
  if (!OPT) return;
  window.applyChoice = function(){
    var ids = [];
    document.querySelectorAll('input[name="uhtrpg-option"]:checked').forEach(function(cb){ ids.push(cb.value); });
    var styles = OPT.options.filter(function(o){ return ids.indexOf(o.id) >= 0; });
    var targets = OPT.traits || ['呼吸法'];
    document.querySelectorAll('.tb-choice').forEach(function(el){
      if (targets.indexOf(el.getAttribute('data-trait')) < 0) return;
      var lv = el.getAttribute('data-choice-level');
      if (styles.length) { el.innerHTML = styles.map(function(o){ return pHtml(o.benefits[lv] || ''); }).join(''); el.className = 'tb-choice chosen'; }
      else { el.innerHTML = OPT.options.map(function(o){ return pHtml(o.benefits[lv] || ''); }).join(''); el.className = 'tb-choice'; }
    });
    document.querySelectorAll('.skill-branch').forEach(function(w){
      var br = w.getAttribute('data-branch') || '';
      if (!styles.length || br === '' || br === '共通') { w.style.display = ''; }
      else { w.style.display = styles.some(function(o){ return o.name === br; }) ? '' : 'none'; }
    });
    var res = document.getElementById('opt-result');
    if (res) {
      var show = styles.length ? styles : OPT.options;
      res.innerHTML = show.map(function(o){
        var bh = Object.keys(o.benefits || {}).map(function(k){
          return '<div class="ob"><span class="ob-key">' + escHtml(k) + '</span>' + pHtml(o.benefits[k] || '') + '</div>';
        }).join('');
        return '<div class="opt-item"><h4>' + escHtml(o.name) + '</h4>' + bh + '</div>';
      }).join('');
    }
    var st = document.getElementById('opt-status');
    if (st) st.textContent = styles.length ? ('目前顯示：' + styles.map(function(o){ return o.name; }).join('、') + '（已選 ' + styles.length + ' 種；僅預覽，不代表規則並存）') : '目前顯示：全部（自由預覽）';
  };
  window.clearChoice = function(){
    document.querySelectorAll('input[name="uhtrpg-option"]').forEach(function(cb){ cb.checked = false; });
    window.applyChoice();
  };
  window.applyChoice();
})();
</script>''')
    out.append('''<script>
(function(){
  var RES = JSON.parse(document.getElementById('uhtrpg-resource').textContent);
  var CFG = RES.level_preview;
  if (!CFG) return;
  var LEVELS = CFG.levels || ['D','C','B','A','AA','S'];
  var CUR = LEVELS[0] || '';
  function ix(l){ var i = LEVELS.indexOf(l); return i < 0 ? 99 : i; }
  function eh(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;'); }
  function para(t){ return String(t || '').split(/\\n+/).filter(Boolean).map(function(x){ return '<p>' + eh(x) + '</p>'; }).join(''); }
  function strikePara(t, list){
    var out = eh(t);
    (list || []).forEach(function(s){
      var e = eh(s);
      if (e && out.indexOf(e) >= 0) out = out.split(e).join('<del>' + e + '</del>');
    });
    return out;
  }
  function allFeats(){
    var a = [];
    (RES.sections || []).forEach(function(s){ if (s.kind === 'features') a = a.concat(s.items || []); });
    return a;
  }
  function renderTraits(lv){
    var maxIx = ix(lv);
    var fs = allFeats().filter(function(f){ return ix(f.level) <= maxIx; });
    var order = []; var groups = {};
    fs.forEach(function(f){
      var nm = f.name || '';
      var base = nm.replace(/^提升[-—–－]\\s*/, '');
      if (!groups[base]) { groups[base] = []; order.push(base); }
      groups[base].push(f);
    });
    var html = [];
    order.forEach(function(base){
      var vs = groups[base].sort(function(a,b){ return ix(a.level) - ix(b.level); });
      var isChain = vs.length > 1 && vs.some(function(f){ return /^提升[-—–－]/.test(f.name || ''); });
      if (isChain) {
        vs.forEach(function(f, i){
          var later = vs.slice(i + 1);
          var strikes = [];
          later.forEach(function(g){ (g.replaces || []).forEach(function(x){ strikes.push(x); }); });
          var cur = (i === vs.length - 1);
          var ps = String(f.text || '').split(/\\n+/).filter(Boolean).map(function(x){ return '<p>' + strikePara(x, strikes) + '</p>'; }).join('');
          html.push('<div class="pv-ver' + (cur ? ' pv-current' : '') + '"><h4>' + eh((f.level || '') + ' ' + (f.name || '')) + '<span class="pv-tag">' + (cur ? '（現行）' : '（舊版）') + '</span></h4><div class="pv-text">' + ps + '</div></div>');
        });
      } else {
        var f = vs[vs.length - 1];
        html.push('<div class="pv-ver pv-current"><h4>' + eh((f.level || '') + ' ' + (f.name || '')) + '</h4><div class="pv-text">' + para(f.text) + '</div></div>');
      }
    });
    return html.join('');
  }
  function renderMatrix(lv){
    var html = [];
    var mat = null;
    (RES.sections || []).forEach(function(s){ if (s.kind === 'matrix' && s.headers && String(s.headers[0]).indexOf('等級') >= 0 && !mat) mat = s; });
    if (mat) {
      var row = null;
      (mat.rows || []).forEach(function(r){ if (String(r[0]) === String(lv)) row = r; });
      if (row) {
        html.push('<table class="pv-table"><thead><tr>' + mat.headers.map(function(h){ return '<th>' + eh(h) + '</th>'; }).join('') + '</tr></thead><tbody><tr>' + row.map(function(c){ return '<td>' + eh(c) + '</td>'; }).join('') + '</tr></tbody></table>');
      }
    }
    (RES.sections || []).forEach(function(s){
      if (s.kind !== 'levels') return;
      (s.rows || []).forEach(function(r){
        if (r.text && ix(r.level) <= ix(lv) && ix(r.level) < 99) {
          html.push('<div class="pv-ver pv-current"><h4>' + eh((r.label || r.level) + '') + '</h4><div class="pv-text">' + para(r.text) + '</div></div>');
        }
      });
    });
    return html.join('');
  }
  window.showLevel = function(lv){
    if (LEVELS.indexOf(lv) < 0) return;
    CUR = lv;
    var body = document.getElementById('lvl-pre-body');
    body.innerHTML = ((CFG.mode || 'traits') === 'matrix') ? renderMatrix(lv) : renderTraits(lv);
    document.querySelectorAll('.lvl-pre-btn').forEach(function(b){ b.classList.toggle('on', b.getAttribute('data-level') === lv); });
    var st = document.getElementById('lvl-pre-status');
    if (st) st.textContent = '目前檢視：' + lv + ' 級（列出本級以上已取得的內容；紅色刪除線為已被替換的舊句段）';
  };
  window.copyPreview = function(){
    var body = document.getElementById('lvl-pre-body');
    if (!body) return;
    var clone = body.cloneNode(true);
    clone.querySelectorAll('del').forEach(function(d){ d.parentNode.removeChild(d); });
    clone.querySelectorAll('.pv-tag').forEach(function(d){ d.parentNode.removeChild(d); });
    clone.style.position = 'absolute'; clone.style.left = '-9999px'; clone.style.top = '0';
    document.body.appendChild(clone);
    var text = (clone.innerText || clone.textContent || '').replace(/\\n{3,}/g, '\\n\\n').trim();
    document.body.removeChild(clone);
    var pre = (RES.name || '') + '（' + CUR + ' 級）\\n\\n';
    text = pre + text;
    function done(){ var st = document.getElementById('lvl-pre-status'); if (st) st.textContent = '已複製 ' + CUR + ' 級（' + text.length + ' 字）'; }
    function fallback(){ var ta = document.createElement('textarea'); ta.value = text; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); } catch(e){} document.body.removeChild(ta); done(); }
    if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(text).then(done, fallback); } else { fallback(); }
  };
  window.showLevel(CUR);
})();
</script>''')
    out.append('</body></html>')
    return '\n'.join(out)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for p in sys.argv[1:]:
        d = json.load(open(p, encoding='utf-8'))
        out = os.path.join(OUT_DIR, str(d['id']).replace('/', '__') + '.html')
        io.open(out, 'w', encoding='utf-8').write(render(d))
        print('rendered', out, len(render(d)), 'chars')


if __name__ == '__main__':
    main()
