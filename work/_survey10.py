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
        src = x.get('source') or ''
        try:
            b = R.parse_blocks(src)
            st = R.parse_strays(src) or []
            text = ''.join(t for _, _, t in b) + ''.join(t[3] for t in st if len(t) > 3 and isinstance(t[3], str))
            _c[k] = N(text)
        except Exception as e:
            _c[k] = None
    return _c[k]

def text_ok(val, m):
    """full substring OK or every paragraph (split \\n\\n) individually in original."""
    if not val:
        return True
    if N(val) in m:
        return True
    paras = [p for p in re.split(r'\n+', val) if p.strip()]
    return bool(paras) and all(N(p) in m for p in paras)

def check_rows(docs, lv):
    st = collections.Counter(); fails = []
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
            if s['kind'] != 'levels':
                continue
            for r in s['rows']:
                if str(r.get('level')) != lv:
                    continue
                st['units'] += 1
                st['label_n'] += 1
                if N(r.get('label')) in m: st['label_ok'] += 1
                else:
                    st['label_fail'] += 1
                    if len(fails) < 10: fails.append((x['name'], 'label', r.get('label')))
                for key in ('attributes', 'price', 'special', 'text'):
                    v = r.get(key)
                    if not v: continue
                    st[key + '_n'] += 1
                    ok = text_ok(v, m) if key in ('special', 'text') else (N(v) in m)
                    st[key + '_ok' if ok else key + '_fail'] += 1
                    if not ok and len(fails) < 12: fails.append((x['name'], key, str(v)[:50]))
                for t in r.get('traits') or []:
                    st['trait_n'] += 1
                    if N(t.get('name')) in m: st['trait_ok'] += 1
                    else: st['trait_fail'] += 1
                    k1 = (r.get('branch') or None, r.get('level'), t.get('name'))
                    k2 = (None, r.get('level'), t.get('name'))
                    it = fmap.get(k1) or fmap.get(k2)
                    if it and it.get('text'):
                        st['ttext_n'] += 1
                        if text_ok(it['text'], m): st['ttext_ok'] += 1
                        else: st['ttext_fail'] += 1
    return st, fails

for d in ('bloodline', 'gaizao', 'title'):
    st, f = check_rows(load(d), 'D'); print('==', d, 'D', dict(st)); print('   fails', f[:5])
st, f = check_rows(load('gaizao'), 'C'); print('== gaizao C', dict(st)); print('   fails', f[:5])

st = collections.Counter(); fails = []
for x in load('wupin'):
    m = orig(x)
    if m is None:
        st['no_orig'] += 1; continue
    for s in x['sections']:
        if s['kind'] != 'items': continue
        for it in s['items']:
            if str(it.get('level')) != 'D': continue
            st['units'] += 1
            for key in ('name', 'price', 'essence', 'category', 'text'):
                v = it.get(key)
                if not v: continue
                st[key + '_n'] += 1
                ok = text_ok(v, m) if key == 'text' else (N(v) in m)
                st[key + '_ok' if ok else key + '_fail'] += 1
                if not ok and len(fails) < 10: fails.append((it['name'], key, str(v)[:50]))
            for ab in it.get('abilities') or []:
                st['ab_n'] += 1
                if N(ab.get('name')) in m: st['ab_ok'] += 1
                else: st['ab_fail'] += 1
                if ab.get('text'):
                    st['abtext_n'] += 1
                    if text_ok(ab['text'], m): st['abtext_ok'] += 1
                    else: st['abtext_fail'] += 1
print('== wupin D', dict(st)); print('   fails', fails[:6])
