# -*- coding: utf-8 -*-
import json, io, glob, collections

docs = []
for p in glob.glob('data/*/*.json'):
    if p.replace('\\', '/').startswith('data/index/'):
        continue
    d = json.load(io.open(p, encoding='utf-8'))
    if isinstance(d, dict):
        docs.append(d)

types = collections.Counter(d.get('type') for d in docs)
print('types', dict(types))

# features in levels vs leftover; duplicate trait names across levels
feat_used = 0
feat_left = 0
dup_key_docs = 0
feat_in_multi = 0
for d in docs:
    secs = d.get('sections') or []
    fsec = [(i, s) for i, s in enumerate(secs) if s.get('kind') == 'features']
    if not fsec:
        continue
    # keys
    keycnt = collections.Counter()
    for i, s in fsec:
        for k, it in enumerate(s.get('items', [])):
            keycnt[(it.get('branch') or None, it.get('level'), it.get('name'))] += 1
    if any(v > 1 for v in keycnt.values()):
        dup_key_docs += 1
    # used keys per render code
    used = set()
    for s in secs:
        if s.get('kind') == 'levels':
            for r in s.get('rows', []):
                for t in r.get('traits') or []:
                    k = (r.get('branch') or None, r.get('level'), t.get('name'))
                    if k in keycnt:
                        used.add(k)
                    elif (None, r.get('level'), t.get('name')) in keycnt:
                        used.add((None, r.get('level'), t.get('name')))
    for i, s in fsec:
        for it in s.get('items', []):
            k = (it.get('branch') or None, it.get('level'), it.get('name'))
            if k in used:
                feat_used += 1
            else:
                feat_left += 1
print('features used in levels', feat_used, 'leftover', feat_left, 'docs with dup keys', dup_key_docs)

# kinds of sections by type
sec_kinds = collections.defaultdict(collections.Counter)
for d in docs:
    for s in d.get('sections') or []:
        sec_kinds[d.get('type')][s.get('kind')] += 1
for t, c in sec_kinds.items():
    print(t, dict(c))

# sample source values
for t in ('稱號', '能量池', '物品', '專長', '技藝', '子資源'):
    ex = [d.get('source') for d in docs if d.get('type') == t][:3]
    print(t, ex)
