# -*- coding: utf-8 -*-
import json, io, glob, re, collections, os

def load(d):
    out = []
    for p in sorted(glob.glob(f'data/{d}/*.json')):
        x = json.load(io.open(p, encoding='utf-8'))
        out.append(x)
    return out

def md_text(x):
    src = x.get('source') or ''
    for cand in (f'md-v2/{src}.md', f'md-v2/{src}'):
        if os.path.exists(cand):
            return io.open(cand, encoding='utf-8').read()
    return None

for d, levels in (('bloodline', ['D']), ('gaizao', ['D', 'C']), ('title', ['D'])):
    docs = load(d)
    print('=' * 12, d)
    missing_md = 0
    hcounts = {lv: 0 for lv in levels}
    json_rows = {lv: 0 for lv in levels}
    price_json = {lv: 0 for lv in levels}
    price_md = {lv: 0 for lv in levels}
    mismatch_mdjson = []
    for x in docs:
        t = md_text(x)
        if t is None:
            missing_md += 1
            continue
        for lv in levels:
            # md headings
            heads = re.findall(rf'^##\s+{lv}\s*級', t, re.M)
            hcounts[lv] += len(heads)
            jrows = [r for s in x['sections'] if s['kind'] == 'levels' for r in s['rows'] if str(r.get('level')) == lv]
            json_rows[lv] += len(jrows)
            for r in jrows:
                if r.get('price'):
                    price_json[lv] += 1
            if len(heads) != len(jrows):
                mismatch_mdjson.append((x['name'], lv, len(heads), len(jrows)))
        # price in md level sections: crude: for each lv heading, slice until next ## heading
        for lv in levels:
            parts = re.split(rf'^##\s+{lv}\s*級.*$', t, flags=re.M)
            # parts[1:] are after each heading; take content until next '## '
            for seg in parts[1:]:
                seg = re.split(r'^## ', seg, maxsplit=1, flags=re.M)[0]
                if '價格' in seg:
                    price_md[lv] += 1
    print(' missing md', missing_md, '| md headings', hcounts, '| json rows', json_rows, '| mismatch docs/lv', len(mismatch_mdjson))
    print(' price in json rows', price_json, '| md D/C sections containing 價格', price_md)
    for m in mismatch_mdjson[:12]:
        print('   MISMATCH', m)

# items D
w = load('wupin')
dit = []
for x in w:
    for s in x['sections']:
        if s['kind'] == 'items':
            for it in s['items']:
                if str(it.get('level')) == 'D':
                    dit.append((x, it))
print('\nitems D:', len(dit), 'docs', len(set(x['id'] for x, _ in dit)))
for k in ('price', 'essence', 'category', 'size', 'text', 'prerequisite'):
    print(' ', k, sum(1 for _, it in dit if it.get(k)))
print(' abilities>0', sum(1 for _, it in dit if it.get('abilities')), '| stats>0', sum(1 for _, it in dit if it.get('stats')), '| note', sum(1 for _, it in dit if it.get('note')))
# price starts with D
print(' price startswith D', sum(1 for _, it in dit if (it.get('price') or '').startswith('D')))
print(' price other', collections.Counter((it.get('price') or '')[:2] for _, it in dit).most_common(10))
# level contains D
lc = collections.Counter()
for x in w:
    for s in x['sections']:
        if s['kind'] == 'items':
            for it in s['items']:
                lc[str(it.get('level'))] += 1
print('all levels', lc.most_common(15))
