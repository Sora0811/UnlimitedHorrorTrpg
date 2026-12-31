# -*- coding: utf-8 -*-
import json, io, glob, collections

def load(d):
    return [json.load(io.open(p, encoding='utf-8')) for p in sorted(glob.glob(f'data/{d}/*.json'))]

# skills structure for a title & a bloodline
for fn in ('data/title/title_古典盜賊訓練.json', 'data/bloodline/bloodline_21世紀的夜霧殺人鬼.json'):
    x = json.load(io.open(fn, encoding='utf-8'))
    print('=' * 10, x['name'], 'sections:', [(s['kind'], s.get('title')) for s in x['sections']][:12])
    for s in x['sections']:
        if s['kind'] == 'skills':
            items = s.get('items', [])
            print(' skills sec title', s.get('title'), 'n', len(items), 'keys', list(items[0].keys()) if items else None)
            for it in items[:3]:
                print('   ', {k: it.get(k) for k in ('name', 'level', 'price', 'branch', 'tree', 'keywords') if k in it})
    for s in x['sections']:
        if s['kind'] == 'attachments':
            print(' attachments', [it.get('name') for it in s['items']][:4])
            break

# count unresolved traits for title D rows
for x in load('title'):
    rows = [r for s in x['sections'] if s['kind'] == 'levels' for r in s['rows'] if str(r.get('level')) == 'D']
    if not rows:
        continue
    fmap = {}
    for s in x['sections']:
        if s['kind'] == 'features':
            for it in s['items']:
                fmap[(it.get('branch') or None, it.get('level'), it.get('name'))] = it
    for r in rows:
        for t in r.get('traits') or []:
            nm = t.get('name')
            if (r.get('branch') or None, r.get('level'), nm) not in fmap and (None, r.get('level'), nm) not in fmap:
                print('UNRESOLVED', x['name'], '|', r.get('level'), '|', nm, '| label', r.get('label'))
