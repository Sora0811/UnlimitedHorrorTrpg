# -*- coding: utf-8 -*-
import json, io, glob, re, unicodedata, collections, sys
sys.path.insert(0, 'build')
import rule_digest as R

def load(d):
    return [json.load(io.open(p, encoding='utf-8')) for p in sorted(glob.glob(f'data/{d}/*.json'))]

def N(s):
    return re.sub(r'\s+', '', unicodedata.normalize('NFKC', s or '')).lower()

_c = {}
def orig(x):
    k = x['id']
    if k not in _c:
        try:
            b = R.parse_blocks(x['source'])
            st = R.parse_strays(x['source']) or []
            _c[k] = N(''.join(t for _, _, t in b) + ''.join(t[3] for t in st if len(t) > 3 and isinstance(t[3], str)))
        except Exception:
            _c[k] = None
    return _c[k]

def text_ok(val, m):
    if not val: return True
    if N(val) in m: return True
    paras = [p for p in re.split(r'\n+', val) if p.strip()]
    return bool(paras) and all(N(p) in m for p in paras)

for d in ('bloodline', 'gaizao', 'title', 'xiuzhen', 'doujutsu', 'grimoire', 'jiyi'):
    docs = load(d)
    st = collections.Counter(); fails = collections.defaultdict(list)
    for x in docs:
        m = orig(x)
        if m is None:
            st['no_orig'] += 1; continue
        fmap = {}
        for s in x['sections']:
            if s['kind'] == 'features':
                for it in s['items']:
                    fmap[(it.get('branch') or None, it.get('level'), it.get('name'))] = it
        for s in x['sections']:
            if s['kind'] != 'levels': continue
            for r in s['rows']:
                st['rows'] += 1
                for key in ('label', 'attributes', 'price', 'special', 'text'):
                    v = r.get(key)
                    if not v: continue
                    st[key + '_n'] += 1
                    ok = text_ok(v, m) if key in ('special', 'text') else (N(v) in m)
                    if not ok:
                        st[key + '_fail'] += 1
                        if len(fails[key]) < 40: fails[key].append((x['name'], r.get('level'), str(v)[:70]))
                for t in r.get('traits') or []:
                    st['trait_n'] += 1
                    if N(t.get('name')) in m: st['trait_ok'] += 1
                    else:
                        st['trait_fail'] += 1
                        fails['trait'].append((x['name'], r.get('level'), t.get('name')))
                    k1 = (r.get('branch') or None, r.get('level'), t.get('name'))
                    k2 = (None, r.get('level'), t.get('name'))
                    it = fmap.get(k1) or fmap.get(k2)
                    if it and it.get('text'):
                        st['ttext_n'] += 1
                        if text_ok(it['text'], m): st['ttext_ok'] += 1
                        else:
                            st['ttext_fail'] += 1
                            fails['ttext'].append((x['name'], r.get('level'), t.get('name')))
    print('==', d, dict(st))
    if st.get('special_fail') or st.get('text_fail') or st.get('label_fail') or st.get('attributes_fail') or st.get('ttext_fail'):
        for k, v in fails.items():
            if v: print('   ', k, len(v), v[:6])
