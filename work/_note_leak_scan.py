# -*- coding: utf-8 -*-
"""掃描玩家欄位中的內部註記字樣（不外露為目標）。"""
import json, io, glob, re, collections
pat = re.compile(r'（原文[^）]*）|\(原文[^)]*\)|原文\s*p\d|原文未|原文無此欄|待裁定|待確認|§|\bREG\b')
hits = collections.defaultdict(list)

def walk(o, path):
    if isinstance(o, str):
        for m in pat.finditer(o):
            hits[cur[0]].append((path, o[max(0, m.start()-20):m.end()+15]))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            walk(v, path + '[%d]' % i)
    elif isinstance(o, dict):
        for k, v in o.items():
            if k in ('notes',):
                continue
            walk(v, path + '.' + k)

files = sorted(p for p in glob.glob('data/*/*.json') if 'data/index/' not in p.replace('\\', '/'))
for p in files:
    x = json.load(io.open(p, encoding='utf-8'))
    cur = [p.replace('\\', '/')]
    walk(x, '')
byfile = collections.Counter(k for k, v in hits.items() for _ in v)
print('files with player-facing internal-note leaks:', len(byfile), '| hits', sum(byfile.values()))
for k, c in byfile.most_common(40):
    samp = hits[k][0]
    print(c, k.split('/')[-1], '|', samp[0], '|', samp[1][:80])
