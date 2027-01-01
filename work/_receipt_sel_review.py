# -*- coding: utf-8 -*-
import json, io, glob, re, collections

sel_forms = collections.Counter(); sel_docs = []
rev_docs = []
for p in glob.glob('data/*/*.json'):
    if 'data/index/' in p.replace('\\', '/'):
        continue
    x = json.load(io.open(p, encoding='utf-8'))
    hits = []
    for s in x.get('sections', []):
        if s['kind'] == 'prose':
            t = s.get('text') or ''
            title = s.get('title') or ''
            if title == '選開':
                sel_forms['prose-title-選開'] += 1
                hits.append(title + ': ' + t[:80])
            elif '選開' in t:
                sel_forms['prose-contains'] += 1
                for line in re.split(r'\n+', t):
                    if '選開' in line:
                        hits.append(line[:100])
        elif s['kind'] == 'levels':
            for r in s['rows']:
                for k in ('special', 'text'):
                    v = r.get(k) or ''
                    if '選開' in v:
                        sel_forms['row-' + k] += 1
                        hits.append(r.get('level') + ' ' + k + ': ' + v[:80])
    if hits:
        sel_docs.append((x['name'], len(hits), hits[:2]))
print('選開 forms:', dict(sel_forms))
print('docs with 選開:', len(sel_docs))
for d in sel_docs[:25]:
    print('  ', d[0], '|', d[2][0][:90] if d[2] else '')

print('\n--- review-ish docs')
for p in glob.glob('data/*/*.json'):
    if 'data/index/' in p.replace('\\', '/'):
        continue
    x = json.load(io.open(p, encoding='utf-8'))
    txts = []
    for s in x.get('sections', []):
        if s['kind'] == 'prose':
            txts.append((s.get('title'), s.get('text') or ''))
    for title, t in txts:
        for kw in ('未經', '未經審', '審覈', '審核', '展覽', '建議不開放', '待定', '待確認', '待裁定'):
            if kw in t:
                i = t.find(kw)
                rev_docs.append((x['name'], title, kw, t[max(0, i - 30):i + 40].replace('\n', ' ')))
                break
for r in rev_docs[:40]:
    print('  ', r)
print('count', len(rev_docs))
