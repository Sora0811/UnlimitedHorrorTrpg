# -*- coding: utf-8 -*-
import json, io, os, re, collections

items = json.load(io.open('data/index/items.json', encoding='utf-8'))
html_cache = {}
def load(rid):
    if rid not in html_cache:
        p = os.path.join('reader', 'samples', rid.replace('/', '__') + '.html')
        html_cache[rid] = io.open(p, encoding='utf-8').read() if os.path.exists(p) else None
    return html_cache[rid]

total = 0
miss = []
nokind = collections.Counter()
for c in items:
    a = c.get('anchor')
    if not a:
        continue
    total += 1
    h = load(c['resource_id'])
    if h is None or f'id="{a}"' not in h:
        miss.append((c['id'], c['name'], c['kind'], c['resource_id'], a))
print('cards with anchor', total, 'missing anchors', len(miss))
for m in miss[:20]:
    print('  MISS', m)
print('by kind total:', dict(collections.Counter(c['kind'] for c in items if c.get('anchor'))))
# duplicate ids per page?
dup = 0
for rid, h in html_cache.items():
    if not h:
        continue
    ids = re.findall(r'id="([^"]+)"', h)
    c = collections.Counter(ids)
    for k, v in c.items():
        if v > 1 and not k.startswith('uhtrpg') and k not in ('toast',):
            dup += 1
            print('DUP', rid, k, v)
print('dup ids', dup)
# overview anchors
ov = io.open('reader/samples/items_overview.html', encoding='utf-8').read()
m = re.search(r'<script type="application/json" id="item-data">(.*?)</script>', ov, re.S)
data = json.loads(m.group(1))
bad = 0
tot = 0
for d in data:
    h = load(d['id'])
    for it in d['items']:
        tot += 1
        if not h or f'id="{it["a"]}"' not in h:
            bad += 1
print('overview item anchors', tot, 'bad', bad)
