# -*- coding: utf-8 -*-
import json, io, glob, collections

# 1) union of keys per context
top = collections.Counter(); rowk = collections.Counter(); featk = collections.Counter(); skillk = collections.Counter()
itemk = collections.Counter(); optk = collections.Counter(); seck = collections.Counter()
for p in glob.glob('data/*/*.json'):
    if 'data/index/' in p.replace('\\', '/'):
        continue
    x = json.load(io.open(p, encoding='utf-8'))
    top.update(x.keys())
    for s in x.get('sections', []):
        seck.update(s.keys())
        if s['kind'] == 'levels':
            for r in s.get('rows', []):
                rowk.update(r.keys())
        elif s['kind'] == 'features':
            for it in s.get('items', []):
                featk.update(it.keys())
        elif s['kind'] == 'skills':
            for it in s.get('items', []):
                skillk.update(it.keys())
        elif s['kind'] == 'items':
            for it in s.get('items', []):
                itemk.update(it.keys())
        elif s['kind'] == 'options':
            for o in s.get('options', []):
                optk.update(o.keys())
print('TOP:', dict(top))
print('SECTION KEYS:', dict(seck))
print('ROW KEYS:', dict(rowk))
print('FEATURE KEYS:', dict(featk))
print('SKILL KEYS:', dict(skillk))
print('ITEM KEYS:', dict(itemk))
print('OPTION KEYS:', dict(optk))

# 2) special-ish fields / status flags
for pat in ('review', 'status', 'qa', '待裁定', '待確認', '審核'):
    hits = []
    for p in glob.glob('data/*/*.json'):
        if 'data/index/' in p.replace('\\', '/'):
            continue
        s = io.open(p, encoding='utf-8').read()
        if pat in s:
            hits.append(p.replace('\\', '/').split('/')[-1])
    print(pat, len(hits), hits[:8])

# 3) rows with prerequisite
rows_pre = []
for p in glob.glob('data/*/*.json'):
    if 'data/index/' in p.replace('\\', '/'):
        continue
    x = json.load(io.open(p, encoding='utf-8'))
    for s in x.get('sections', []):
        if s['kind'] == 'levels':
            for r in s.get('rows', []):
                if r.get('prerequisite'):
                    rows_pre.append((x['name'], r.get('level'), str(r.get('prerequisite'))[:80]))
print('rows with prerequisite:', len(rows_pre), rows_pre[:20])

# 4) pick/gift/replaces/level_preview usage
for k in ('pick', 'gift', 'replaces'):
    c = 0; ex = []
    for p in glob.glob('data/*/*.json'):
        if 'data/index/' in p.replace('\\', '/'):
            continue
        x = json.load(io.open(p, encoding='utf-8'))
        for s in x.get('sections', []):
            for arrk in ('items', 'rows'):
                for it in s.get(arrk, []) or []:
                    if isinstance(it, dict) and it.get(k):
                        c += 1
                        if len(ex) < 4: ex.append((x['name'], it.get('name') or it.get('label'), it.get('level')))
    print(k, c, ex)
lp = []
for p in glob.glob('data/*/*.json'):
    if 'data/index/' in p.replace('\\', '/'):
        continue
    x = json.load(io.open(p, encoding='utf-8'))
    if x.get('level_preview'):
        lp.append(x['name'])
    for s in x.get('sections', []):
        if s.get('level_preview'):
            lp.append(x['name'] + ':sec')
print('level_preview:', lp)
