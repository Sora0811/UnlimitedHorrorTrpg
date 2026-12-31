# -*- coding: utf-8 -*-
import json, io, glob, re, collections, os, sys, unicodedata
sys.path.insert(0, 'build')
import rule_digest as R

def load(d):
    return [json.load(io.open(p, encoding='utf-8')) for p in sorted(glob.glob(f'data/{d}/*.json'))]

def N(s):
    return re.sub(r'\s+', '', unicodedata.normalize('NFKC', s or '')).lower()

_c = {}
def orig(x):
    k = x['id']
    if k not in _c:
        try:
            b = R.parse_blocks(x['source'])
            st = R.parse_strays(x['source']) or []
            _c[k] = N(''.join(t for _, _, t in b) + ''.join(t[3] for t in st if len(t) > 3 and isinstance(t[3], str)))
        except Exception:
            _c[k] = None
    return _c[k]

# title details
docs = load('title')
prices = collections.Counter(); price_fail = []
special_fail = []; label_fail = []; ttext_fail = []
for x in docs:
    m = orig(x)
    if m is None: continue
    fmap = {}
    for s in x['sections']:
        if s['kind'] == 'features':
            for it in s['items']:
                fmap[(it.get('branch') or None, it.get('level'), it.get('name'))] = it
    for s in x['sections']:
        if s['kind'] != 'levels': continue
        for r in s['rows']:
            if str(r.get('level')) != 'D': continue
            if r.get('price') and N(r['price']) not in m:
                prices[r['price']] += 1; price_fail.append((x['name'], r['price']))
            if r.get('special') and not all(N(p) in m for p in re.split(r'\n+', r['special']) if p.strip()) and N(r['special']) not in m:
                special_fail.append((x['name'], r['special'][:60]))
            if N(r.get('label')) not in m:
                label_fail.append((x['name'], r.get('label')))
            for t in r.get('traits') or []:
                k1 = (r.get('branch') or None, r.get('level'), t.get('name'))
                k2 = (None, r.get('level'), t.get('name'))
                it = fmap.get(k1) or fmap.get(k2)
                if it and it.get('text') and N(it['text']) not in m and not all(N(p) in m for p in re.split(r'\n+', it['text']) if p.strip()):
                    ttext_fail.append((x['name'], t['name']))
print('title D price_fail values', dict(prices), 'total', sum(prices.values()))
print('sample price_fail', price_fail[:5])
print('special_fail', len(special_fail)); [print('   ', z) for z in special_fail[:8]]
print('label_fail', len(label_fail)); [print('   ', z) for z in label_fail[:10]]
print('ttext_fail', len(ttext_fail), ttext_fail[:5])

# gaizao missing price rows
for x in load('gaizao'):
    for s in x['sections']:
        if s['kind'] == 'levels':
            for r in s['rows']:
                if r.get('level') in ('D', 'C') and not r.get('price'):
                    print('gaizao no price:', x['name'], r.get('level'), r.get('label'), '| special:', (r.get('special') or '')[:40], '| text:', (r.get('text') or '')[:40])

# title D rows price missing
cnt = sum(1 for x in docs for s in x['sections'] if s['kind'] == 'levels' for r in s['rows'] if r.get('level') == 'D' and not r.get('price'))
print('title D no price rows:', cnt)

# sample HTML check for 古典盜賊訓練
h = io.open('reader/samples/title_古典盜賊訓練.html', encoding='utf-8').read()
# D level card
i = h.find('<article class="level-card"')
card = h[i:h.find('</article>', i)]
print('\n古典盜賊訓練 D card has 大隱於市 text?', '當你身穿' in card, '| has trait name', '大隱於市' in card)
print('page has 其他特性?', '其他特性' in h, '| has 複製本級?', '複製本級' in h)
# feature text count in page
print('page occurrences of 大隱於市:', h.count('大隱於市'), '| 當你身穿:', h.count('當你身穿'))
