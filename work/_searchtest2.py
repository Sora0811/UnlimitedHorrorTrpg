# -*- coding: utf-8 -*-
import json, io, re, collections

items = json.load(io.open('data/index/items.json', encoding='utf-8'))
pages = json.load(io.open('reader/search-index.json', encoding='utf-8'))
pmap = json.load(io.open('data/index/page_map.json', encoding='utf-8'))
pairs = io.open('work/_s2t_pairs.txt', encoding='utf-8').read().strip()
S2T = {pairs[i]: pairs[i+1] for i in range(0, len(pairs), 2)}

def norm(s):
    s = (s or '').lower()
    return ''.join(S2T.get(ch, ch) for ch in s)

def item_hay(it):
    parts = [it.get('name') or '', it.get('summary') or '', it.get('extra') or '', it.get('kind') or '',
             it.get('category') or '', (it.get('level') or '') + '級' if it.get('level') else '', it.get('price') or '']
    return norm(' '.join(parts))

def search(q):
    tks = [t for t in norm(q).split() if t]
    ih = [it for it in items if all(t in item_hay(it) for t in tks)]
    ph = [d for d in pages if all(t in norm((d.get('t') or '') + ' ' + (d.get('x') or '')) for t in tks)]
    return ih, ph

qs = ['查克拉概述', '衝擊武器', '力場武器', 'D+1000', 'D級', '專長', '超魔專長', '輪迴隊', '元氣 池', '元气', '能量', '傷害', '空氣槍', '暗器大師', '袖裏乾坤', '破甲', '進階', '火球術', '元素', '召喚', '副作用', '能量池', '仙風雲體術', '鋼鐵意志', '心法']
for q in qs:
    ih, ph = search(q)
    kc = collections.Counter(it['kind'] for it in ih)
    top = [(it['name'], it['kind'], it.get('anchor')) for it in ih[:4]]
    print(f'{q}: items {len(ih)} {dict(kc)} | pages {len(ph)} | top {top}')
