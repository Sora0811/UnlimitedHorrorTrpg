# -*- coding: utf-8 -*-
import json, io, glob, re, unicodedata, collections, os

def load(d):
    return [json.load(io.open(p, encoding='utf-8')) for p in sorted(glob.glob(f'data/{d}/*.json'))]

def N(s):
    return re.sub(r'\s+', '', unicodedata.normalize('NFKC', s or '')).lower()

_md = {}
def md(x):
    k = x['id']
    if k not in _md:
        src = x.get('source') or ''
        p = f'md-v2/{src}.md'
        _md[k] = N(io.open(p, encoding='utf-8').read()) if os.path.exists(p) else None
    return _md[k]

# ---- skills level fields per type
for d in ('bloodline', 'gaizao', 'title'):
    lc = collections.Counter()
    for x in load(d):
        for s in x['sections']:
            if s['kind'] == 'skills':
                for it in s['items']:
                    lc[str(it.get('level'))] += 1
    print(d, 'skills level values:', lc.most_common(8))

# ---- accuracy vs md-v2 for D rows (bloodline/gaizao/title) & C rows (gaizao)
def check_rows(docs, lv):
    stats = collections.Counter()
    failures = []
    for x in docs:
        m = md(x)
        if m is None:
            continue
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
                stats['units'] += 1
                def chk(name, val, nz=True):
                    if not val:
                        stats[name + '_null'] += 1
                        return
                    stats[name + '_n'] += 1
                    if N(val) in m:
                        stats[name + '_ok'] += 1
                    else:
                        stats[name + '_fail'] += 1
                        if len(failures) < 12:
                            failures.append((x['name'], name, str(val)[:50]))
                chk('label', r.get('label'))
                chk('attributes', r.get('attributes'))
                chk('price', r.get('price'))
                chk('special', r.get('special'))
                chk('text', r.get('text'))
                for t in r.get('traits') or []:
                    stats['trait_n'] += 1
                    if N(t.get('name')) in m:
                        stats['trait_ok'] += 1
                    else:
                        stats['trait_fail'] += 1
                    k1 = (r.get('branch') or None, r.get('level'), t.get('name'))
                    k2 = (None, r.get('level'), t.get('name'))
                    it = fmap.get(k1) or fmap.get(k2)
                    if it and it.get('text'):
                        stats['ttext_n'] += 1
                        if N(it.get('text')) in m:
                            stats['ttext_ok'] += 1
                        else:
                            stats['ttext_fail'] += 1
    return stats, failures

for d in ('bloodline', 'gaizao', 'title'):
    st, fails = check_rows(load(d), 'D')
    print('\n==', d, 'D rows accuracy vs md-v2:', dict(st))
    print('  fails:', fails[:5])
st, fails = check_rows(load('gaizao'), 'C')
print('\n== gaizao C rows accuracy:', dict(st))
print('  fails:', fails[:5])

# ---- items D accuracy
st = collections.Counter()
fails = []
for x in load('wupin'):
    m = md(x)
    if m is None:
        continue
    for s in x['sections']:
        if s['kind'] != 'items':
            continue
        for it in s['items']:
            if str(it.get('level')) != 'D':
                continue
            st['units'] += 1
            def chk(name, val):
                if not val:
                    st[name + '_null'] += 1
                    return
                st[name + '_n'] += 1
                if N(val) in m:
                    st[name + '_ok'] += 1
                else:
                    st[name + '_fail'] += 1
                    if len(fails) < 10:
                        fails.append((it['name'], name, str(val)[:40]))
            chk('name', it.get('name'))
            chk('price', it.get('price'))
            chk('essence', it.get('essence'))
            chk('category', it.get('category'))
            chk('text', it.get('text'))
            for ab in it.get('abilities') or []:
                st['ab_n'] += 1
                if N(ab.get('name')) in m:
                    st['ab_ok'] += 1
                else:
                    st['ab_fail'] += 1
                if ab.get('text'):
                    st['abtext_n'] += 1
                    if N(ab.get('text')) in m:
                        st['abtext_ok'] += 1
                    else:
                        st['abtext_fail'] += 1
print('\n== wupin D items accuracy vs md-v2:', dict(st))
print('  fails:', fails[:6])
