# -*- coding: utf-8 -*-
"""把 REG markdown 轉成「整理後閱讀版」HTML 雛形。

用法：python build/render_reg_html.py work/experiment/v6/reg/xiuzhen_體修.md
輸出：reader/v6-preview/<名稱>_整理版/index.html
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

ROOT = Path(r'D:\Codex\UHTRPG rulebook')

CSS = '''
:root{--ink:#2b2b2b;--muted:#6b6257;--line:#d9cfbd;--bg:#fbf8f1;--card:#fff;--accent:#7a5c2e}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:"Noto Sans TC","Microsoft JhengHei",system-ui,sans-serif;line-height:1.75;font-size:15px}
.wrap{max-width:960px;margin:0 auto;padding:28px 20px 80px}
header.book{border-bottom:2px solid var(--accent);margin-bottom:20px;padding-bottom:10px}
header.book h1{font-size:26px;margin:0 0 4px;color:var(--accent);letter-spacing:1px}
header.book .meta{color:var(--muted);font-size:13px}
nav.toc{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 14px;margin:14px 0 24px;font-size:14px}
nav.toc a{color:var(--accent);text-decoration:none;margin-right:14px;white-space:nowrap}
nav.toc a:hover{text-decoration:underline}
h2{font-size:20px;margin:34px 0 10px;padding:6px 10px;background:#f0e8d8;border-left:5px solid var(--accent);border-radius:4px}
h3{font-size:16px;margin:18px 0 6px;color:#4a3a20}
p{margin:8px 0}
ul,ol{margin:6px 0 10px 22px}
table{border-collapse:collapse;width:100%;margin:10px 0 16px;background:var(--card);font-size:13.5px;display:block;overflow-x:auto}
th,td{border:1px solid var(--line);padding:5px 8px;vertical-align:top;text-align:left}
th{background:#f3ecdf;font-weight:600;white-space:nowrap}
tr:nth-child(even) td{background:#faf7f1}
blockquote{margin:8px 0;padding:6px 12px;border-left:3px solid var(--line);color:var(--muted);background:#f7f3ea}
code{background:#f0ebe0;padding:1px 4px;border-radius:3px;font-size:13px}
.cat-裁定{background:#fde8e0;padding:0 4px;border-radius:3px}
'''

CATHINT = ('<p style="font-size:13px;color:#6b6257">'
           '整理後閱讀版雛形（由 R2 登錄檔自動轉換）：保留原文段號；§7 未解依類別標示，'
           '<span class="cat-裁定">裁定</span> 為待維護者決定。表格式資料以登錄檔為準。</p>')


def inline(t: str) -> str:
    t = html.escape(t)
    t = re.sub(r'`([^`]+)`', r'<code>\1</code>', t)
    t = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', t)
    return t


def convert(md: str) -> tuple[str, str]:
    lines = md.split('\n')
    out = []
    title = ''
    toc = []
    i = 0
    in_list = False

    def close_list():
        nonlocal in_list
        if in_list:
            out.append('</ul>')
            in_list = False

    while i < len(lines):
        l = lines[i].rstrip()
        if l.startswith('# ') and not title:
            title = l[2:].strip()
            out.append(f'<h1>{html.escape(title.replace("REG｜", ""))}</h1>')
            i += 1
            continue
        if l.startswith('## '):
            close_list()
            h = l[3:].strip()
            anchor = 's' + re.sub(r'\D', '', h, count=1) or f's{i}'
            toc.append((anchor, h))
            out.append(f'<h2 id="{anchor}">{html.escape(h)}</h2>')
            i += 1
            continue
        if l.startswith('### '):
            close_list()
            out.append(f'<h3>{html.escape(l[4:].strip())}</h3>')
            i += 1
            continue
        if l.startswith('|') and i + 1 < len(lines) and re.match(r'^\|[\s\-:|]+\|$', lines[i + 1].strip()):
            close_list()
            hdr = [c.strip() for c in l.strip().strip('|').split('|')]
            out.append('<table><thead><tr>' + ''.join(f'<th>{inline(c)}</th>' for c in hdr) + '</tr></thead><tbody>')
            i += 2
            while i < len(lines) and lines[i].startswith('|'):
                cells = [c.strip() for c in lines[i].strip().strip('|').split('|')]
                out.append('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in cells) + '</tr>')
                i += 1
            out.append('</tbody></table>')
            continue
        if l.startswith('- '):
            if not in_list:
                out.append('<ul>')
                in_list = True
            out.append(f'<li>{inline(l[2:])}</li>')
            i += 1
            continue
        if l.startswith('> '):
            close_list()
            out.append(f'<blockquote>{inline(l[2:])}</blockquote>')
            i += 1
            continue
        if not l.strip():
            close_list()
            i += 1
            continue
        close_list()
        out.append(f'<p>{inline(l)}</p>')
        i += 1
    close_list()
    toc_html = '<nav class="toc">目錄：' + ''.join(f'<a href="#{a}">{html.escape(t)}</a>' for a, t in toc) + '</nav>'
    body = f'<header class="book"><h1>{html.escape(title.replace("REG｜", ""))}</h1><div class="meta">整理後閱讀版雛形・R2 登錄檔轉換</div></header>' + toc_html + CATHINT + ''.join(out)
    return title, body


def main():
    f = Path(sys.argv[1])
    md = f.read_text(encoding='utf-8')
    title, body = convert(md)
    page = f'<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8"><title>{html.escape(title)}・整理後閱讀版</title><style>{CSS}</style></head><body><div class="wrap">{body}</div></body></html>'
    name = f.stem.split('_', 1)[-1]
    d = ROOT / 'reader' / 'v6-preview' / f'{name}_整理版'
    d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(page, encoding='utf-8')
    print('生成', d / 'index.html')


if __name__ == '__main__':
    main()
