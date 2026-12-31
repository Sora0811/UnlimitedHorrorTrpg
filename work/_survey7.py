# -*- coding: utf-8 -*-
import json, io, glob, collections

def load(d):
    return [json.load(io.open(p, encoding='utf-8')) for p in sorted(glob.glob(f'data/{d}/*.json'))]

def docinfo(x):
    lvls = [r for s in x['sections'] if s['kind'] == 'levels' for r in s['rows']]
    skills = [it for s in x['sections'] if s['kind'] == 'skills' for it in s['items']]
    feats = [it for s in x['sections'] if s['kind'] == 'features' for it in s['items']]
    return lvls, skills, feats

for d in ('bloodline', 'gaizao', 'title'):
    docs = load(d)
    D = [(x, r) for x in docs for s in x['sections'] if s['kind'] == 'levels' for r in s['rows'] if str(r.get('level')) == 'D']
    C = [(x, r) for x in docs for s in x['sections'] if s['kind'] == 'levels' for r in s['rows'] if str(r.get('level')) == 'C']
    print('=' * 10, d, '| D rows', len(D), 'docs', len(set(x['id'] for x, _ in D)), '| C rows', len(C), 'docs', len(set(x['id'] for x, _ in C)))
    # prerequisites & skills
    dp = sum(1 for x, r in D if x.get('prerequisite'))
    print('  D docs with top prerequisite', len(set(x['id'] for x, r in D if x.get('prerequisite'))))
    dsk = 0
    dskdocs = 0
    for x in set(x['id'] for x, _ in D):
        pass
    # skills level D in docs that have D rows
    seendocs = set(x['id'] for x, _ in D)
    byname = {}
    for x in docs:
        if x['id'] not in seendocs:
            continue
        _, sk, _ = docinfo(x)
        ds = [it for it in sk if str(it.get('level')) == 'D']
        if ds:
            dskdocs += 1
            dsk += len(ds)
    print('  docs with D-level skills:', dskdocs, 'total D skills', dsk)
    # label completeness
    print('  D rows with label:', sum(1 for x, r in D if (r.get('label') or '').strip()), '| empty label', sum(1 for x, r in D if not (r.get('label') or '').strip()))
    # attributes
    print('  D rows with attributes:', sum(1 for x, r in D if r.get('attributes')))
    # C traits resolution
    if C:
        unresolved = 0
        refs = 0
        for x, r in C:
            fmap = set()
            for s in x['sections']:
                if s['kind'] == 'features':
                    for it in s['items']:
                        fmap.add((it.get('branch') or None, it.get('level'), it.get('name')))
            for t in r.get('traits') or []:
                refs += 1
                if (r.get('branch') or None, r.get('level'), t.get('name')) not in fmap and (None, r.get('level'), t.get('name')) not in fmap:
                    unresolved += 1
        print('  C trait refs', refs, 'unresolved', unresolved)

# bloodline D rows where trees don't match any skills section title
print('\n--- bloodline D trees vs skills titles')
nomatch = 0
tot = 0
ex = []
for x in load('bloodline'):
    sks = [(s.get('title') or '') for s in x['sections'] if s['kind'] == 'skills']
    for s in x['sections']:
        if s['kind'] == 'levels':
            for r in s['rows']:
                if str(r.get('level')) == 'D':
                    for tr in r.get('trees') or []:
                        tot += 1
                        tname = tr.replace('開啓', '').replace('開啟', '').replace('開放', '').strip()
                        if not any(tn and (tn in tr or tr in tn or tname in tn or tn in tname) for tn in sks):
                            nomatch += 1
                            if len(ex) < 6:
                                ex.append((x['name'], tr, sks))
print('tree refs', tot, 'no matching skills title', nomatch, 'e.g.', ex[:3])

# items D anomalies
print('\n--- items D with price not starting D / odd')
w = load('wupin')
for x in w:
    for s in x['sections']:
        if s['kind'] == 'items':
            for it in s['items']:
                if str(it.get('level')) == 'D':
                    p = it.get('price') or ''
                    if not p.startswith('D'):
                        print('  ', x['name'], '|', it['name'], '| price', repr(p), '| essence', it.get('essence'), '| cat', it.get('category'))
# D titles only-D docs price coverage
onlyD = []
for x in load('title'):
    lv = set(str(r.get('level')) for s in x['sections'] if s['kind'] == 'levels' for r in s['rows'])
    if lv == {'D'}:
        r = [r for s in x['sections'] if s['kind'] == 'levels' for r in s['rows']][0]
        onlyD.append((x['name'], r.get('price'), (r.get('label') or '').strip(), len([it for s in x['sections'] if s['kind'] == 'skills' for it in s['items']])))
print('\nD-only titles', len(onlyD))
for o in onlyD:
    print('  ', o)
