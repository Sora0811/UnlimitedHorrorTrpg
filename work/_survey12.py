# -*- coding: utf-8 -*-
import json, io, glob, collections

def load(d):
    return [json.load(io.open(p, encoding='utf-8')) for p in sorted(glob.glob(f'data/{d}/*.json'))]

# unresolved trait refs globally: name exists as feature but key mismatch (level/branch), vs name nowhere
for d in ('bloodline', 'gaizao', 'title', 'jiyi', 'xiuzhen', 'doujutsu', 'grimoire'):
    docs = load(d)
    unres = 0; unres_nameexists = 0; docs_aff = set(); refs = 0
    for x in docs:
        fmap = {}
        names = set()
        for s in x['sections']:
            if s['kind'] == 'features':
                for it in s['items']:
                    fmap[(it.get('branch') or None, it.get('level'), it.get('name'))] = it
                    names.add(it.get('name'))
        for s in x['sections']:
            if s['kind'] != 'levels': continue
            for r in s['rows']:
                for t in r.get('traits') or []:
                    refs += 1
                    k1 = (r.get('branch') or None, r.get('level'), t.get('name'))
                    k2 = (None, r.get('level'), t.get('name'))
                    if k1 not in fmap and k2 not in fmap:
                        unres += 1; docs_aff.add(x['id'])
                        if t.get('name') in names:
                            unres_nameexists += 1
    print(f'{d}: trait refs {refs} | unresolved {unres} (name exists as feature {unres_nameexists}) | docs affected {len(docs_aff)}')

# title unresolved docs list
print('\n--- title docs with unresolved trait refs')
for x in load('title'):
    bad = 0
    for s in x['sections']:
        if s['kind'] == 'levels':
            for r in s['rows']:
                for t in r.get('traits') or []:
                    # check name only
                    if not any(t.get('name') == it.get('name') for s2 in x['sections'] if s2['kind'] == 'features' for it in s2['items']):
                        bad += 1
    if bad:
        print(' name-nowhere', x['name'], bad)

# skills D availability in title docs with D rows
docs = load('title')
d_docs = set(x['id'] for x in docs if any(s['kind'] == 'levels' and any(r.get('level') == 'D' for r in s['rows']) for s in x['sections']))
cdocs = set(x['id'] for x in docs if any(s['kind'] == 'levels' and any(r.get('level') == 'C' for r in s['rows']) for s in x['sections']))
def has_skill(x, lv):
    return any(it.get('level') == lv for s in x['sections'] if s['kind'] == 'skills' for it in s['items'])
print('title D docs', len(d_docs), 'with D skills', sum(1 for x in docs if x['id'] in d_docs and has_skill(x, 'D')))
print('title C docs', len(cdocs), 'with C skills', sum(1 for x in docs if x['id'] in cdocs and has_skill(x, 'C')))
for d in ('bloodline', 'gaizao'):
    ds = load(d)
    dd = set(x['id'] for x in ds if any(s['kind'] == 'levels' and any(r.get('level') == 'D' for r in s['rows']) for s in x['sections']))
    print(d, 'D docs', len(dd), 'with D skills', sum(1 for x in ds if x['id'] in dd and has_skill(x, 'D')))
