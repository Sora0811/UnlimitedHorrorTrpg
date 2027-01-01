# -*- coding: utf-8 -*-
import json, io, glob, re, collections, sys
sys.path.insert(0, 'build')
import rule_digest as R

# 1) prose titles & docs mentioning 選開/審核/待確認 etc
pt = collections.Counter(); docs_special = collections.defaultdict(list)
kw = ('選開', '審覈', '審核', '未經', '不開放', '展覽', '待確認', '自訂', '待定', '建議不開放')
for p in glob.glob('data/*/*.json'):
    if 'data/index/' in p.replace('\\', '/'):
        continue
    x = json.load(io.open(p, encoding='utf-8'))
    for s in x.get('sections', []):
        if s['kind'] == 'prose':
            pt[s.get('title') or ''] += 1
    s = json.dumps(x, ensure_ascii=False)
    for k in kw:
        if k in s:
            docs_special[k].append(x['name'])
print('prose titles top:', pt.most_common(30))
for k in kw:
    print(k, len(docs_special[k]), docs_special[k][:12])

# 2) 自訂層 / 非標準 level values
lv = collections.Counter()
for p in glob.glob('data/*/*.json'):
    if 'data/index/' in p.replace('\\', '/'):
        continue
    x = json.load(io.open(p, encoding='utf-8'))
    for s in x.get('sections', []):
        if s['kind'] == 'levels':
            for r in s['rows']:
                lv[str(r.get('level'))] += 1
print('nonstandard levels:', {k: v for k, v in lv.items() if k not in ('D', 'C', 'B', 'A', 'AA', 'S')})

# 3) original 前提 / 選開 / 審核 occurrence within levels (sample check: how many rows have top-level prerequisite vs original "前提")
has_pre_doc = sum(1 for p in glob.glob('data/*/*.json') if 'data/index/' not in p.replace('\\', '/') and json.load(io.open(p, encoding='utf-8')).get('prerequisite'))
print('docs with top prerequisite:', has_pre_doc)

# 4) docs whose original contains 前提： in a level section but row.prerequisite missing -> candidate list
cand = []
for p in glob.glob('data/*/*.json'):
    if 'data/index/' in p.replace('\\', '/'):
        continue
    x = json.load(io.open(p, encoding='utf-8'))
    if not any(s['kind'] == 'levels' for s in x.get('sections', [])):
        continue
    try:
        b = R.parse_blocks(x['source'])
    except Exception:
        continue
    full = '\n'.join(t for _, _, t in b)
    hits = re.findall(r'(?m)^\s*前提[：:][^\n]{0,80}', full)
    if hits:
        rows = [r for s in x['sections'] if s['kind'] == 'levels' for r in s['rows']]
        rowpre = [r for r in rows if r.get('prerequisite')]
        cand.append((x['name'], x.get('type'), len(hits), len(rowpre), hits[0][:60]))
print('docs with 前提 in original:', len(cand), '| docs rowpre>0:', sum(1 for c in cand if c[3] > 0))
print('docs with 前提 but no rowpre:', sum(1 for c in cand if c[3] == 0), [c[0] for c in cand if c[3] == 0][:30])
