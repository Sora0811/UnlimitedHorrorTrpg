# -*- coding: utf-8 -*-
import json, io, glob, re, unicodedata, sys
sys.path.insert(0, 'build')
import rule_digest as R

def N(s):
    return re.sub(r'\s+', '', unicodedata.normalize('NFKC', s or '')).lower()

def text_ok(val, m):
    if not val: return True
    if N(val) in m: return True
    paras = [p for p in re.split(r'\n+', val) if p.strip()]
    return bool(paras) and all(N(p) in m for p in paras)

out = []
for p in sorted(glob.glob('data/title/*.json')):
    x = json.load(io.open(p, encoding='utf-8'))
    try:
        blocks = R.parse_blocks(x['source'])
    except Exception:
        continue
    st = R.parse_strays(x['source']) or []
    m = N(''.join(t for _, _, t in blocks) + ''.join(t[3] for t in st if len(t) > 3 and isinstance(t[3], str)))
    rows = [r for s in x['sections'] if s['kind'] == 'levels' for r in s['rows']]
    bad = [r for r in rows if r.get('special') and not text_ok(r['special'], m)]
    if not bad:
        continue
    out.append('=' * 12 + ' ' + p + ' | ' + x['name'])
    for r in bad:
        out.append(f"  ROW level={r.get('level')} label={r.get('label')!r}")
        out.append(f"    JSON special: {r.get('special')!r}")
        # find heading block containing label or level heading
        cand = []
        lab = (r.get('label') or '').strip()
        for i, (bn, pos, t) in enumerate(blocks):
            ts = t.strip()
            if lab and lab in ts:
                cand.append(i)
        if not cand:
            for i, (bn, pos, t) in enumerate(blocks):
                ts = t.strip()
                if re.match(r'^' + re.escape(str(r.get('level'))) + r'\s*[級：:]', ts):
                    cand.append(i)
        for ci in cand[:2]:
            out.append(f'    heading[{ci}]: {blocks[ci][2][:80]!r}')
            for k in range(ci + 1, min(ci + 10, len(blocks))):
                tt = blocks[k][2]
                if any(r2.get('label') and r2['label'] in tt and r2 is not r for r2 in rows):
                    break
                out.append(f'      [{k}] {tt[:120]!r}')
io.open('work/_special_dump.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('cases', len([l for l in out if l.startswith('====')]))
