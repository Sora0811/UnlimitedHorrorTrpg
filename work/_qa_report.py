# -*- coding: utf-8 -*-
import json, io, glob, os
fall = {}; unmatched = {}; empty_text = []; nosum = []; srcnot = []; allfeat = 0
for p in sorted(glob.glob('data/title/title_*.json')):
    d = json.load(io.open(p, encoding='utf-8')); nm = d['name']
    if d.get('type') != '稱號':
        continue
    if not d.get('summary'):
        nosum.append(nm)
    if not str(d.get('source', '')).startswith('資源/'):
        srcnot.append((nm, d.get('source')))
    feats = [i for s in d.get('sections', []) if s['kind'] == 'features' for i in s['items']]
    allfeat += len(feats)
    rp = f'work/experiment/v6/reg/title_{nm}.md'
    s = io.open(rp, encoding='utf-8').read() if os.path.exists(rp) else ''
    ex = {}
    if s:
        i3 = s.find('## 3.'); i4 = s.find('## 4.')
        for l in s[i3:i4].split('\n'):
            if l.startswith('|'):
                c = [x.strip() for x in l.strip('|').split('|')]
                if len(c) >= 5 and c[0] not in ('級', '') and c[1] not in ('無', '—'):
                    ex[(c[0], c[1])] = c[4]
    fb = []
    for it in feats:
        if not it.get('text', '').strip():
            empty_text.append((nm, it.get('level'), it['name']))
        e = ex.get((it.get('level') or '', it['name']))
        if e is None:
            e = next((v for (k, n2), v in ex.items() if n2 == it['name']), None)
        if e is not None and it.get('text', '').strip() == e.strip():
            fb.append(it['name'])
    if fb:
        fall[nm] = fb
    lv = set()
    for s2 in d.get('sections', []):
        if s2['kind'] == 'levels':
            for r in s2['rows']:
                for t in r.get('traits', []):
                    lv.add((r['level'], t['name']))
    fk = {(i.get('level'), i['name']) for i in feats}
    m = [(l, n) for (l, n) in lv if (l, n) not in fk]
    u = [(l, n) for (l, n) in fk if (l, n) not in lv]
    if m or u:
        unmatched[nm] = (m, u)
print('titles', len(glob.glob('data/title/title_*.json')))
print('fallback titles', len(fall), 'items', sum(len(v) for v in fall.values()), '/', allfeat)
print('empty text', len(empty_text), empty_text[:10])
print('nosummary', len(nosum), nosum[:15])
print('src not 資源/', len(srcnot), srcnot[:10])
print('unmatched titles', len(unmatched), 'items', sum(len(m) + len(u) for m, u in unmatched.values()))
print('--- FALLTOP')
for k, v in sorted(fall.items(), key=lambda x: -len(x[1]))[:25]:
    print(f'{k}\t{len(v)}\t{v[:3]}')
print('--- FALL ALL')
for k, v in sorted(fall.items(), key=lambda x: -len(x[1])):
    print(f'{k}\t{len(v)}')
print('--- UNMATCH')
for k, (m, u) in sorted(unmatched.items(), key=lambda x: -(len(x[1][0]) + len(x[1][1]))):
    print(f'{k}\tmissing {len(m)}\tunused {len(u)}\t{m[:2]}\t{u[:2]}')
print('--- OPTIONS')
for p in sorted(glob.glob('data/title/title_*.json')):
    d = json.load(io.open(p, encoding='utf-8'))
    for o in [s for s in d.get('sections', []) if s['kind'] == 'options']:
        keys = set()
        for x in o.get('options', []):
            keys |= set((x.get('benefits') or {}).keys())
        print(f"{d['name']}\tallowMulti={o.get('allowMulti')}\t{len(o.get('options', []))}選\tkeys={sorted(keys)}")
