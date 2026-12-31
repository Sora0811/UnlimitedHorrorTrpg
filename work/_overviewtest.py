# -*- coding: utf-8 -*-
import json, io, re

s = io.open('reader/samples/items_overview.html', encoding='utf-8').read()
m = re.search(r'<script type="application/json" id="item-data">(.*?)</script>', s, re.S)
data = json.loads(m.group(1))
allitems = []
for d in data:
    for it in d['items']:
        allitems.append(dict(it, doc=d['name']))
print('total items', len(allitems))
qs = ['空氣槍', '衝擊武器', '力場武器', 'D+1000', '手槍', '劍', '盾牌', '魔法奇物', '藥水', '吸血鬼', '治療', '升龍', '中國', '元氣', '魔法', '隱身', 'D', '無支線', '特異本質']
for q in qs:
    ql = q.lower()
    hits = [it for it in allitems if ql in ((it.get('n') or '') + ' ' + (it.get('c') or '') + ' ' + (it.get('x') or '')).lower()]
    print(f'{q}: {len(hits)} | e.g. ' + ', '.join(x['n'] for x in hits[:4]))
