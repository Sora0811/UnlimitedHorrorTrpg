# -*- coding: utf-8 -*-
import json, io, glob, re, collections

def load(d):
    return [json.load(io.open(p, encoding='utf-8')) for p in sorted(glob.glob(f'data/{d}/*.json'))]

# ---- bloodline price: where does it live?
bl = load('bloodline')
n_price_rows = collections.Counter()
no_price_with_once = 0
no_price_any = 0
for x in bl:
    for s in x['sections']:
        if s['kind'] == 'levels':
            for r in s['rows']:
                if str(r.get('level')) == 'D':
                    if not r.get('price'):
                        if x.get('oncePrice'):
                            no_price_with_once += 1
                        else:
                            no_price_any += 1
print('bloodline D rows price-missing: with oncePrice', no_price_with_once, 'without any', no_price_any)
# check text containing 價格 in bloodline json & original md
samples = [x for x in bl if any(str(r.get('level')) == 'D' and not r.get('price') for s in x['sections'] if s['kind'] == 'levels' for r in s['rows'])][:3]
for x in samples:
    print('\n', x['name'], 'id', x['id'], 'oncePrice', x.get('oncePrice'))
    print(' summary head:', (x.get('summary') or '')[:120].replace('\n', ' '))
    for s in x['sections']:
        if s['kind'] == 'prose':
            print('  prose:', s.get('title'), '|', (s.get('text') or '')[:100].replace('\n', ' '))
    # find 價格 in whole json
    txt = json.dumps(x, ensure_ascii=False)
    for m in re.finditer(r'.{0,30}價格.{0,30}', txt):
        print('   hit:', m.group(0))
        break

# search md-v2 bloodline for that sample
p = glob.glob('md-v2/資源/血統/**/21世紀的夜霧殺人鬼.md', recursive=True)
print('\nmd file:', p)
if p:
    t = io.open(p[0], encoding='utf-8').read()
    print(t[:1500])
    print('... has 價格:', '價格' in t)

# count md-v2 bloodline files containing 價格
n = 0
tot = 0
for f in glob.glob('md-v2/資源/血統/**/*.md', recursive=True):
    tot += 1
    t = io.open(f, encoding='utf-8').read()
    if '價格' in t:
        n += 1
print('bloodline md files with 價格:', n, '/', tot)

# how many bloodline docs have D-price rows: list a few docs with D price
w = [x['name'] for x in bl if any(str(r.get('level')) == 'D' and r.get('price') for s in x['sections'] if s['kind'] == 'levels' for r in s['rows'])]
print('docs with D price:', len(w), w[:10])
