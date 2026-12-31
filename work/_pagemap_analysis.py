# -*- coding: utf-8 -*-
import json, io, glob, collections

si = json.load(io.open('reader/search-index.json', encoding='utf-8'))
docs = []
for p in glob.glob('data/*/*.json'):
    if p.replace('\\', '/').startswith('data/index/'):
        continue
    d = json.load(io.open(p, encoding='utf-8'))
    if isinstance(d, dict):
        docs.append(d)

def norm(p):
    p = (p or '').strip()
    p = p.rstrip('/')
    return p

src = {}
for d in docs:
    src.setdefault(norm(d.get('source')), []).append(d)

ps = [norm(d.get('p')) for d in si]
print('search-index entries', len(ps), 'unique p', len(set(ps)))
print('sample p', ps[:8])
matched = sum(1 for p in ps if p in src)
print('matched by source exact', matched, 'of', len(ps))
miss = [p for p in ps if p not in src]
print('miss sample', miss[:15])
# try matching by suffix etc
for m in miss[:10]:
    cand = [k for k in src if k.endswith(m.split('/')[-1])][:3]
    print('  miss', m, 'cands', cand)
print('docs with source', sum(1 for d in docs if d.get('source')))
print('docs source sample', [d.get('source') for d in docs[:5]])
# p format details
print('p with slash end', sum(1 for d in si if (d.get('p') or '').endswith('/')))
print('pages count', collections.Counter(d.get('p','').split('/')[0] for d in si))
