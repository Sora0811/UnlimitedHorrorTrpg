# -*- coding: utf-8 -*-
"""剩餘 4 項：① price 非原文（稱號 236）＋priceSource；② 6 個 feature text 回原文；
③ 死神稱號 source/oncePrice/pool/假特性；④（另由 index uid 處理）。"""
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

def blocks_of(x):
    return R.parse_blocks(x['source'])

def orig_norm(x):
    try:
        b = blocks_of(x)
        st = R.parse_strays(x['source']) or []
        return N(''.join(t for _, _, t in b) + ''.join(t[3] for t in st if len(t) > 3 and isinstance(t[3], str))), b
    except Exception:
        return None, None

# ---------- ③ 死神稱號 ----------
p = 'data/title/title_死神稱號.json'
x = json.load(io.open(p, encoding='utf-8'))
x['source'] = '資源/稱號/戰士類/死神稱號'
if x.get('oncePrice') and '原文' in str(x.get('oncePrice')):
    x['oncePrice'] = None
for s in x['sections']:
    if s['kind'] == 'levels':
        for r in s['rows']:
            if r.get('pool') and 'D 級已開' in str(r.get('pool')):
                r['pool'] = None
            tr = r.get('traits') or []
            r['traits'] = [t for t in tr if '原文未具名' not in str(t.get('name'))]
    if s['kind'] == 'features':
        s['items'] = [it for it in s['items'] if '原文未具名' not in str(it.get('name'))]
io.open(p, 'w', encoding='utf-8').write(json.dumps(x, ensure_ascii=False, indent=1))
print('fixed 死神稱號: source/oncePrice/pool/extra trait removed')

# ---------- ② 6 個 feature text ----------
FEAT_FIX = {
    ('title_奇蹟劍士.json', '百戰之軀'): (8, 9),
    ('title_小刀使.json', '看破'): (19, 25),
    ('title_華山劍派.json', '因材施教'): (13, 17),
    ('title_記憶獵人.json', '記憶超載'): (21, 22),
    ('title_遊戲主播.json', '專業眼光'): (11, 15),
    ('title_阿薩辛刺客.json', '死亡切割'): (43, 50),
}
for fn, name in FEAT_FIX:
    p = 'data/title/' + fn
    x = json.load(io.open(p, encoding='utf-8'))
    b = blocks_of(x)
    lo, hi = FEAT_FIX[(fn, name)]
    seg = [t.strip() for (_, _, t) in b[lo:hi]]
    m = re.match(r'^\s*' + re.escape(name) + r'\s*[：:]\s*', seg[0])
    assert m, (fn, name, seg[0][:40])
    first = seg[0][m.end():].strip()
    text = '\n\n'.join([first] + seg[1:])
    hit = 0
    for s in x['sections']:
        if s['kind'] == 'features':
            for it in s['items']:
                if it['name'] == name:
                    it['text'] = text
                    hit += 1
    assert hit == 1, (fn, name, hit)
    io.open(p, 'w', encoding='utf-8').write(json.dumps(x, ensure_ascii=False, indent=1))
    print('feature text fixed:', x['name'], name, 'len', len(text), '| first:', repr(text[:40]))

# ---------- ① title price ----------
# CO verbatim phrase from original
co = json.load(io.open('data/title/title_CO指揮官.json', encoding='utf-8'))
b = blocks_of(co)
co_phrase = None
for _, _, t in b:
    ts = t.strip()
    if '購買價格按等級依次爲' in ts:
        i = ts.find('：', ts.find('購買價格按等級依次爲'))
        # take from after colon up to end of block
        co_phrase = ts[i + 1:].strip()
        break
print('CO phrase verbatim:', repr(co_phrase))
assert co_phrase and 'D+500' in co_phrase and 'B+3000' in co_phrase

title_changed = {'to_null': 0, 'co_verbatim': 0, 'other': []}
for p in sorted(glob.glob('data/title/*.json')):
    x = json.load(io.open(p, encoding='utf-8'))
    m, _ = orig_norm(x)
    if m is None:
        print('no orig', p); continue
    changed = False
    for s in x['sections']:
        if s['kind'] != 'levels': continue
        for r in s['rows']:
            pr = r.get('price')
            if not pr or text_ok(pr, m):
                continue
            if r.get('priceDefault') and pr == r.get('priceDefault'):
                r['price'] = None; title_changed['to_null'] += 1; changed = True
            elif x['name'] == 'CO指揮官' and str(r.get('level')) == 'D–A' and 'D+500' in pr and 'B+3000' in pr:
                r['price'] = co_phrase; title_changed['co_verbatim'] += 1; changed = True
            else:
                title_changed['other'].append((x['name'], r.get('level'), pr))
    if changed:
        io.open(p, 'w', encoding='utf-8').write(json.dumps(x, ensure_ascii=False, indent=1))
print('title price changes:', title_changed['to_null'], title_changed['co_verbatim'], 'other', title_changed['other'][:10])

# ---------- priceSource（全部 levels rows） ----------
cnt = {}
for p in sorted(glob.glob('data/*/*.json')):
    if p.replace('\\', '/').startswith('data/index/'):
        continue
    x = json.load(io.open(p, encoding='utf-8'))
    if not isinstance(x, dict) or 'sections' not in x:
        continue
    has_levels = any(s.get('kind') == 'levels' for s in x.get('sections', []))
    if not has_levels:
        continue
    m, _ = orig_norm(x)
    for s in x['sections']:
        if s.get('kind') != 'levels':
            continue
        for r in s['rows']:
            pr = r.get('price')
            if pr:
                src = '原文' if (m is not None and text_ok(pr, m)) else '整理'
            elif r.get('priceDefault'):
                src = '規則預設'
            else:
                src = None
            r['priceSource'] = src
            cnt[src] = cnt.get(src, 0) + 1
            r['effectivePrice'] = pr if pr else r.get('priceDefault')
    io.open(p, 'w', encoding='utf-8').write(json.dumps(x, ensure_ascii=False, indent=1))
print('priceSource counts:', cnt)
