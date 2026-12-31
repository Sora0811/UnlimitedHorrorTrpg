# -*- coding: utf-8 -*-
import json, io, glob, re, unicodedata, sys, os
sys.path.insert(0, 'build')
import rule_digest as R

def N(s):
    return re.sub(r'\s+', '', unicodedata.normalize('NFKC', s or '')).lower()

def text_ok(val, m):
    if not val: return True
    if N(val) in m: return True
    paras = [p for p in re.split(r'\n+', val) if p.strip()]
    return bool(paras) and all(N(p) in m for p in paras)

auto = json.load(io.open('work/_special_fix_map.json', encoding='utf-8'))
auto = {k.replace('\\', '/'): v for k, v in auto.items()}

applied = 0; left = []
for p in sorted(glob.glob('data/title/*.json')):
    x = json.load(io.open(p, encoding='utf-8'))
    try:
        blocks = R.parse_blocks(x['source'])
    except Exception:
        continue
    st = R.parse_strays(x['source']) or []
    m = N(''.join(t for _, _, t in blocks) + ''.join(t[3] for t in st if len(t) > 3 and isinstance(t[3], str)))
    rows = [r for s in x['sections'] if s['kind'] == 'levels' for r in s['rows']]
    keyp = p.replace('\\', '/')
    amap = auto.get(keyp, {})
    changed = False
    for ri, r in enumerate(rows):
        sp = r.get('special')
        if not sp or text_ok(sp, m):
            continue
        if str(ri) in amap:
            v = amap[str(ri)]
            if text_ok(v, m):
                r['special'] = v
                applied += 1
                changed = True
                continue
        left.append((os.path.basename(p), r.get('level'), r.get('label'), sp[:60]))
    if changed:
        io.open(p, 'w', encoding='utf-8').write(json.dumps(x, ensure_ascii=False, indent=1))
print('applied', applied, 'left', left)
