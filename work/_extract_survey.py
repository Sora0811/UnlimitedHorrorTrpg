# -*- coding: utf-8 -*-
import json, io, glob, collections, os

def load_dir(d):
    out = []
    for p in sorted(glob.glob(f'data/{d}/*.json')):
        x = json.load(io.open(p, encoding='utf-8'))
        x['_file'] = os.path.basename(p)
        out.append(x)
    return out

for d in ('bloodline', 'gaizao', 'title', 'wupin'):
    docs = load_dir(d)
    print('=' * 20, d, len(docs), 'docs')
    # levels structure
    kinds = collections.Counter()
    for x in docs:
        for s in x['sections']:
            kinds[s['kind']] += 1
    print('section kinds', dict(kinds))
    # doc with levels rows
    lvcount = collections.Counter()
    docs_with = collections.Counter()
    sets = collections.Counter()
    for x in docs:
        lv = []
        for s in x['sections']:
            if s['kind'] == 'levels':
                for r in s['rows']:
                    lv.append(str(r.get('level')))
        sets[tuple(sorted(set(lv)))] += 1
        for l in set(lv):
            docs_with[l] += 1
    print('level values -> docs:', dict(sorted(docs_with.items())))
    print('top level-sets:', sets.most_common(12))

# Details for D-only titles & D&C gaizao
print('\n--- title docs whose levels == only D')
for x in load_dir('title'):
    lv = [str(r.get('level')) for s in x['sections'] if s['kind'] == 'levels' for r in s['rows']]
    if lv and set(lv) == {'D'}:
        print(' ', x['id'], x['name'], '|', x.get('source'))
print('\n--- gaizao docs with D and C')
cnt = 0
for x in load_dir('gaizao'):
    lv = set(str(r.get('level')) for s in x['sections'] if s['kind'] == 'levels' for r in s['rows'])
    if 'D' in lv and 'C' in lv:
        cnt += 1
print('count', cnt)
print('\n--- sample bloodline stills (D row)')
for x in load_dir('bloodline')[:2]:
    for s in x['sections']:
        if s['kind'] == 'levels':
            for r in s['rows']:
                print(x['name'], '| row level', r.get('level'), '| keys', list(r.keys()), '| price', r.get('price'), '| traits', [t.get('name') for t in (r.get('traits') or [])][:5], '| text len', len(r.get('text') or ''))
            break
print('\n--- sample gaizao levels (D/C rows)')
n = 0
for x in load_dir('gaizao'):
    rows = [r for s in x['sections'] if s['kind'] == 'levels' for r in s['rows']]
    if {str(r.get('level')) for r in rows} >= {'D', 'C'}:
        for r in rows[:4]:
            print(x['name'], '|', r.get('level'), '|', r.get('label'), '|', r.get('price'), '|', list(r.keys()))
        n += 1
        if n >= 2: break
