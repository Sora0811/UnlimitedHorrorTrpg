# -*- coding: utf-8 -*-
import json, io, glob, collections

def load(d):
    out = []
    for p in sorted(glob.glob(f'data/{d}/*.json')):
        out.append(json.load(io.open(p, encoding='utf-8')))
    return out

for d in ('bloodline', 'gaizao', 'title'):
    docs = load(d)
    print('=' * 16, d)
    for lv in ('D', 'C'):
        rows = []
        for x in docs:
            for s in x['sections']:
                if s['kind'] == 'levels':
                    for r in s['rows']:
                        if str(r.get('level')) == lv:
                            rows.append((x, r))
        n = len(rows)
        price = sum(1 for _, r in rows if r.get('price'))
        pool = sum(1 for _, r in rows if r.get('pool'))
        trees = sum(1 for _, r in rows if r.get('trees'))
        traits = sum(1 for _, r in rows if r.get('traits'))
        text = sum(1 for _, r in rows if (r.get('text') or '').strip())
        special = sum(1 for _, r in rows if r.get('special'))
        anyinfo = sum(1 for _, r in rows if r.get('price') or r.get('traits') or (r.get('text') or '').strip() or r.get('special') or r.get('pool') or r.get('trees') or r.get('attributes'))
        print(f'  level {lv}: rows {n} | price {price} | pool {pool} | trees {trees} | traits {traits} | text {text} | special {special} | any {anyinfo}')
        # trait resolution for D rows
        if lv == 'D':
            # build feature map per doc
            unresolved = 0
            total_traits = 0
            for x, r in rows:
                fmap = {}
                for s in x['sections']:
                    if s['kind'] == 'features':
                        for it in s['items']:
                            fmap[(it.get('branch') or None, it.get('level'), it.get('name'))] = it
                for t in r.get('traits') or []:
                    total_traits += 1
                    k1 = (r.get('branch') or None, r.get('level'), t.get('name'))
                    k2 = (None, r.get('level'), t.get('name'))
                    if k1 not in fmap and k2 not in fmap:
                        unresolved += 1
            print(f'    D rows trait refs {total_traits}, unresolved in features {unresolved}')
    # docs with D row price empty
    dwp = 0
    dtotal = 0
    for x in docs:
        for s in x['sections']:
            if s['kind'] == 'levels':
                for r in s['rows']:
                    if str(r.get('level')) == 'D':
                        dtotal += 1
                        if not r.get('price'):
                            dwp += 1
    print(f'  D rows total {dtotal} price-missing {dwp}')

# sample bloodline json top-level
x = json.load(io.open('data/bloodline/bloodline_21世紀的夜霧殺人鬼.json', encoding='utf-8'))
print('\nsample bloodline top-level:', {k: x[k] for k in ('id', 'type', 'name', 'essence', 'prerequisite', 'oncePrice', 'summary') if k in x})
for s in x['sections']:
    if s['kind'] == 'levels':
        r = s['rows'][0]
        print('D row full:', json.dumps(r, ensure_ascii=False)[:600])
    if s['kind'] == 'features':
        print('feature0:', json.dumps(s['items'][0], ensure_ascii=False)[:400])
        break

# sample title D row
x = json.load(io.open('data/title/title_古典盜賊訓練.json', encoding='utf-8'))
print('\nsample title top-level:', {k: x[k] for k in ('id', 'type', 'name', 'essence', 'prerequisite', 'oncePrice', 'summary') if k in x})
for s in x['sections']:
    if s['kind'] == 'levels':
        print('levels rows:', [(r.get('level'), r.get('label'), r.get('price'), [t.get('name') for t in (r.get('traits') or [])][:3], len(r.get('text') or '')) for r in s['rows']])

# items level distribution
w = load('wupin')
lv = collections.Counter()
for x in w:
    for s in x['sections']:
        if s['kind'] == 'items':
            for it in s['items']:
                lv[str(it.get('level'))] += 1
print('\nwupin item level counts:', lv.most_common(12))
