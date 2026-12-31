# -*- coding: utf-8 -*-
import json, io, glob, re, unicodedata, sys, collections
sys.path.insert(0, 'build')
import rule_digest as R

def N(s):
    return re.sub(r'\s+', '', unicodedata.normalize('NFKC', s or '')).lower()

def text_ok(val, m):
    if not val: return True
    if N(val) in m: return True
    paras = [p for p in re.split(r'\n+', val) if p.strip()]
    return bool(paras) and all(N(p) in m for p in paras)

def orig(x):
    try:
        b = R.parse_blocks(x['source'])
        st = R.parse_strays(x['source']) or []
        return N(''.join(t for _, _, t in b) + ''.join(t[3] for t in st if len(t) > 3 and isinstance(t[3], str)))
    except Exception as e:
        return None

print('=== non-verbatim price rows by type')
for d in ('title', 'xiuzhen', 'jiyi'):
    vals = collections.Counter(); rows = []
    for p in sorted(glob.glob(f'data/{d}/*.json')):
        x = json.load(io.open(p, encoding='utf-8'))
        m = orig(x)
        if m is None: continue
        for s in x['sections']:
            if s['kind'] != 'levels': continue
            for r in s['rows']:
                pr = r.get('price')
                if pr and not text_ok(pr, m):
                    vals[(str(r.get('level')), pr)] += 1
                    rows.append((x['name'], r.get('level'), r.get('label'), pr, r.get('priceDefault'), r.get('effectivePrice')))
    print('==', d, 'fails', sum(vals.values()))
    for k, c in vals.most_common(30):
        print('  ', c, k)
    print('  sample rows:', rows[:6])
    if d == 'title':
        bydoc = collections.Counter(x[0] for x in rows)
        print('  docs:', bydoc.most_common(20))

# CO指揮官 original?
for q in glob.glob('data/title/*CO*'):
    x = json.load(io.open(q, encoding='utf-8'))
    print('== CO file', q, x['name'], x['source'])
    b = R.parse_blocks(x['source'])
    print('blocks head:')
    for i, (n, p, t) in enumerate(b[:40]):
        print(' ', i, t[:110].replace('\n', ' / '))
    print('rows:')
    for s in x['sections']:
        if s['kind'] == 'levels':
            for r in s['rows']:
                print('  ', r.get('level'), r.get('label'), r.get('price'), r.get('priceDefault'), r.get('effectivePrice'))
