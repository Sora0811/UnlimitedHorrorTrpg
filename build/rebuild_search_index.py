# -*- coding: utf-8 -*-
"""只重建 reader/search-index.json（不重建 reader 頁面）。

修 2026-12-21 CATALOG-GAP 缺口：原 make_reader_site.py 把每頁索引截成 400 字（規則 300 字），
深處技能／特性名搜不到。本腳本用同一套清潔規則但保留全文，產生 {t,p,x} 三欄。

用法：python build/rebuild_search_index.py
"""
import io
import json
import os
import re
import sys
from urllib.parse import unquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as RD  # noqa: E402

MD = os.path.join(ROOT, 'md-v2')
OUT = os.path.join(ROOT, 'reader', 'search-index.json')


def clean_md(body_md, name):
    clean = re.sub(r'^#{1,6}\s*', '', body_md, flags=re.M)
    clean = re.sub(r'^>\s*', '', clean, flags=re.M)
    clean = clean.replace('**', '').replace('', '')
    clean = re.sub(r'^\s*\|[-: |]+\|\s*$', ' ', clean, flags=re.M)
    clean = clean.replace('|', ' ')
    clean = re.sub(r'\s+', ' ', clean).strip()
    return clean


def main():
    with io.open(os.path.join(MD, 'INDEX.md'), encoding='utf-8') as f:
        index_md = f.read()
    links = re.findall(r'\[([^\]]+)\]\(([^)]+)\)', index_md)
    search = []
    for name, url in links:
        rel = unquote(url).lstrip('./')
        src = os.path.join(MD, rel)
        if not os.path.isfile(src):
            continue
        rel_noext = rel[:-3]
        with io.open(src, encoding='utf-8') as f:
            md = f.read()
        body_md = re.sub(r'^>\s*來源：.*$', '', md, flags=re.M)
        search.append({'t': name, 'p': rel_noext + '/', 'x': clean_md(body_md, name)})
    # 規則頁（64）
    rule_root = os.path.join(ROOT, 'Resource', '規則')
    rule_pages = []
    for dirpath, dirnames, filenames in os.walk(rule_root):
        if 'index.html' in filenames and os.path.abspath(dirpath) != os.path.abspath(rule_root):
            rel = os.path.relpath(dirpath, os.path.join(ROOT, 'Resource')).replace('\\', '/')
            rule_pages.append(rel)
    rule_pages.sort()
    for rel_rule in rule_pages:
        try:
            blocks = RD.parse_blocks(rel_rule)
        except Exception:
            continue
        text = ' '.join(t.strip() for _, _, t in blocks if t and t.strip())
        text = re.sub(r'\s+', ' ', text).strip()
        search.append({'t': '規則・' + rel_rule.split('/')[-1], 'p': rel_rule + '/', 'x': text})
    with io.open(OUT, 'w', encoding='utf-8') as f:
        json.dump(search, f, ensure_ascii=False)
    print('search entries', len(search), 'bytes', os.path.getsize(OUT))


if __name__ == '__main__':
    main()
