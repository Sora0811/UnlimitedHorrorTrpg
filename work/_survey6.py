# -*- coding: utf-8 -*-
import json, io, glob, collections

docs = []
for p in glob.glob('data/*/*.json'):
    if p.replace('\\', '/').startswith('data/index/'):
        continue
    d = json.load(io.open(p, encoding='utf-8'))
    if isinstance(d, dict):
        docs.append(d)

# top-level keys
kc = collections.Counter()
for d in docs:
    kc.update(d.keys())
print('docs', len(docs))
print('top-level keys:', dict(kc))

units = collections.Counter()
chars = collections.Counter()
rows_total = 0
rows_price = 0
rows_preq = 0
row_trait_refs = 0
unresolved = 0
item_abilities = 0
matrix_rows = 0
matrix_secs = 0
skill_price = 0
skill_total = 0
item_price = 0
item_total = 0
feature_total = 0
feature_text = 0
attach_total = 0
prose_secs = 0
prose_chars = 0
text_chars = collections.Counter()
once_price = 0
prereq_docs = 0
for d in docs:
    if d.get('oncePrice'):
        once_price += 1
    if d.get('prerequisite'):
        prereq_docs += 1
    # feature keys for resolution
    fmap = set()
    for s in d.get('sections', []):
        if s.get('kind') == 'features':
            for it in s.get('items', []):
                fmap.add((it.get('branch') or None, it.get('level'), it.get('name')))
    for s in d.get('sections', []):
        k = s.get('kind')
        units[k] += 1
        if k == 'levels':
            for r in s.get('rows', []):
                rows_total += 1
                if r.get('price'):
                    rows_price += 1
                if r.get('prerequisite'):
                    rows_preq += 1
                text_chars['level_row_text'] += len(r.get('text') or '') + len(r.get('special') or '') + len(json.dumps(r.get('traits') or [], ensure_ascii=False))
                for t in r.get('traits') or []:
                    row_trait_refs += 1
                    if (r.get('branch') or None, r.get('level'), t.get('name')) not in fmap and (None, r.get('level'), t.get('name')) not in fmap:
                        unresolved += 1
        elif k == 'features':
            for it in s.get('items', []):
                feature_total += 1
                if it.get('text'):
                    feature_text += 1
                text_chars['feature_text'] += len(it.get('text') or '')
        elif k == 'skills':
            for it in s.get('items', []):
                skill_total += 1
                if it.get('price'):
                    skill_price += 1
                text_chars['skill_text'] += len(it.get('text') or '') + len(it.get('effect') or '')
        elif k == 'items':
            for it in s.get('items', []):
                item_total += 1
                if it.get('price'):
                    item_price += 1
                item_abilities += len(it.get('abilities') or [])
                text_chars['item_text'] += len(it.get('text') or '') + sum(len(a.get('text') or '') for a in (it.get('abilities') or []))
        elif k == 'attachments':
            attach_total += len(s.get('items', []))
            for it in s.get('items', []):
                text_chars['attachment_text'] += len(it.get('text') or '')
        elif k == 'prose':
            prose_secs += 1
            prose_chars += len(s.get('text') or '')
        elif k == 'matrix':
            matrix_secs += 1
            matrix_rows += len(s.get('rows', []))
            for r in s.get('rows', []):
                text_chars['matrix'] += sum(len(str(c)) for c in r)

print('units', dict(units))
print('levels rows', rows_total, 'with price', rows_price, 'with prerequisite', rows_preq, '| trait refs', row_trait_refs, 'unresolved', unresolved)
print('features', feature_total, 'with text', feature_text)
print('skills', skill_total, 'with price', skill_price)
print('items', item_total, 'with price', item_price, 'abilities', item_abilities)
print('attachments', attach_total, '| prose sections', prose_secs, 'chars', prose_chars)
print('matrix sections', matrix_secs, 'rows', matrix_rows)
print('oncePrice docs', once_price, 'prerequisite docs', prereq_docs)
print('text chars by kind', dict(text_chars))
