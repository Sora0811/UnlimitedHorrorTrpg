# -*- coding: utf-8 -*-
"""整體檢查（2027-01-01）：資料 / 索引 / 樣張 / 連結 / 閱讀器 / 搜尋。唯讀，輸出摘要（可存 JSON）。"""
import json, io, glob, re, os, sys, collections, unicodedata
sys.path.insert(0, 'build')
import check_resource_json as C
import rule_digest as R

OUT = {}
def sec(name):
    print('\n=== ' + name)

def N(s):
    return re.sub(r'\s+', '', unicodedata.normalize('NFKC', s or '')).lower()

def text_ok(val, m):
    if not val: return True
    if N(val) in m: return True
    paras = [p for p in re.split(r'\n+', val) if p.strip()]
    return bool(paras) and all(N(p) in m for p in paras)

# ---------- A. 資料 ----------
sec('A1 docs / schema / check_resource_json / source')
files = sorted(p for p in glob.glob('data/*/*.json') if 'data/index/' not in p.replace('\\', '/'))
docs = {}
bad_check = []; bad_schema = []; bad_source = []
for p in files:
    x = json.load(io.open(p, encoding='utf-8'))
    docs[x['id']] = x
    errs, _ = C.check(p)
    if errs:
        bad_check.append((p, errs[:3]))
    if x.get('schema') != 'uhtrpg-resource/1':
        bad_schema.append(p)
    try:
        R.parse_blocks(x.get('source') or '')
    except Exception as e:
        bad_source.append((x['name'], x.get('source'), type(e).__name__))
print('docs', len(files), 'unique ids', len(docs), '| check bad', len(bad_check), '| schema bad', len(bad_schema),
      '| source parse fail', len(bad_source), bad_source[:5])
print('types', dict(collections.Counter(x.get('type') for x in docs.values())))
OUT['docs'] = len(docs); OUT['check_bad'] = len(bad_check); OUT['source_bad'] = bad_source

sec('A2 單元數')
units = collections.Counter(); rows_total = 0; trait_refs = 0; unresolved = []; ps = collections.Counter(); eff_ok = 0
for x in docs.values():
    fmap = {}
    for s in x.get('sections', []):
        k = s.get('kind'); units[k] += 1
        if k == 'features':
            for it in s.get('items', []):
                fmap[(it.get('branch') or None, it.get('level'), it.get('name'))] = it
        if k == 'levels':
            rows_total += len(s.get('rows', []))
        if k == 'skills': units['skill_items'] += len(s.get('items', []))
        if k == 'features': units['feature_items'] += len(s.get('items', []))
        if k == 'items': units['item_items'] += len(s.get('items', []))
        if k == 'attachments': units['attach_items'] += len(s.get('items', []))
    for s in x.get('sections', []):
        if s.get('kind') == 'levels':
            for r in s['rows']:
                ps[r.get('priceSource')] += 1
                if r.get('effectivePrice') == (r.get('price') or r.get('priceDefault')):
                    eff_ok += 1
                for t in r.get('traits') or []:
                    trait_refs += 1
                    k1 = (r.get('branch') or None, r.get('level'), t.get('name'))
                    k2 = (None, r.get('level'), t.get('name'))
                    if k1 not in fmap and k2 not in fmap:
                        unresolved.append((x['name'], r.get('level'), t.get('name')))
print('sections', dict(units), '| level rows', rows_total)
print('priceSource', dict(ps), '| effectivePrice==price||default', eff_ok, '/', rows_total)
print('trait refs', trait_refs, 'unresolved', len(unresolved), unresolved[:6])
OUT['units'] = dict(units); OUT['priceSource'] = dict(ps); OUT['unresolved'] = unresolved

sec('A3 文字 vs 原文（抽欄位）')
fail = collections.Counter(); okc = collections.Counter(); examples = collections.defaultdict(list)
for x in docs.values():
    try:
        b = R.parse_blocks(x['source']); st = R.parse_strays(x['source']) or []
        m = N(''.join(t for _, _, t in b) + ''.join(t[3] for t in st if len(t) > 3 and isinstance(t[3], str)))
    except Exception:
        continue
    fmap = {}
    for s in x.get('sections', []):
        if s.get('kind') == 'features':
            for it in s.get('items', []):
                fmap[(it.get('branch') or None, it.get('level'), it.get('name'))] = it
    for s in x.get('sections', []):
        if s.get('kind') != 'levels': continue
        for r in s['rows']:
            for key in ('label', 'attributes', 'price', 'special', 'text'):
                v = r.get(key)
                if not v: continue
                ok = text_ok(v, m) if key in ('special', 'text') else (N(v) in m)
                tag = x.get('type') + '.' + key
                if ok: okc[tag] += 1
                else:
                    fail[tag] += 1
                    if len(examples[tag]) < 3: examples[tag].append((x['name'], str(v)[:40]))
            for t in r.get('traits') or []:
                if not (N(t.get('name')) in m):
                    fail[x.get('type') + '.trait'] += 1
                k1 = (r.get('branch') or None, r.get('level'), t.get('name')); k2 = (None, r.get('level'), t.get('name'))
                it = fmap.get(k1) or fmap.get(k2)
                if it and it.get('text'):
                    if text_ok(it['text'], m): okc[x.get('type') + '.ttext'] += 1
                    else:
                        fail[x.get('type') + '.ttext'] += 1
print('fails:', dict(fail))
for k in list(fail)[:14]:
    print('  ', k, 'e.g.', examples.get(k))
OUT['text_fail'] = dict(fail)

sec('A4 內部註記外洩 / notes')
pat = re.compile(r'（原文[^）]*）|\(原文[^)]*\)|原文\s*p\d|原文未|原文無此欄|待裁定|待確認|§|\bREG\b')
leak = collections.Counter(); notes_docs = []
def walk(o, f):
    if isinstance(o, str):
        n = len(pat.findall(o))
        if n: leak[f] += n
    elif isinstance(o, list):
        for v in o: walk(v, f)
    elif isinstance(o, dict):
        for k, v in o.items():
            if k in ('notes', 'reviewStatus'): continue
            walk(v, f)
for x in docs.values():
    if x.get('notes'): notes_docs.append(x['name'])
    walk(x, x['name'])
print('docs with notes', len(notes_docs), '| player-field internal-note leak docs', len(leak), 'hits', sum(leak.values()))
print('  top', leak.most_common(10))
OUT['notes_docs'] = len(notes_docs); OUT['leak'] = dict(leak)

# ---------- B. 索引 ----------
sec('B1 items.json')
items = json.load(io.open('data/index/items.json', encoding='utf-8'))
uids = [c.get('uid') for c in items]
ids = [c['id'] for c in items]
print('cards', len(items), '| uid missing', sum(1 for u in uids if not u), 'uid unique', len(set(uids)) == len(uids),
      '| id unique', len(set(ids)) == len(ids))
print('kinds', dict(collections.Counter(c['kind'] for c in items)))
hc = {}
def html(rid):
    if rid not in hc:
        p = os.path.join('reader', 'samples', rid.replace('/', '__') + '.html')
        hc[rid] = io.open(p, encoding='utf-8').read() if os.path.exists(p) else None
    return hc[rid]
miss = []; anch = 0; lv = 0
for c in items:
    a = c.get('anchor')
    if not a: continue
    anch += 1
    if a.startswith('lv-'): lv += 1
    h = html(c['resource_id'])
    if h is None or f'id="{a}"' not in h:
        miss.append((c['id'], a))
print('anchored cards', anch, '| lv-', lv, '| missing in samples', len(miss), miss[:5])
OUT['cards'] = len(items); OUT['anchored'] = anch; OUT['lv'] = lv; OUT['anchor_miss'] = len(miss)

sec('B2 page_map / feature_id_map')
pm = json.load(io.open('data/index/page_map.json', encoding='utf-8'))
badpm = [k for k, v in pm.items() if v not in docs]
print('page_map', len(pm), '| targets not a doc', len(badpm))
fm = json.load(io.open('data/index/feature_id_map_2026-12-31.json', encoding='utf-8'))
byid = {c['id']: c for c in items}
fbad = [k for k, v in fm.get('map', {}).items() if v.get('id') not in byid or (byid[v['id']].get('anchor') != v.get('anchor'))]
print('feature_id_map', fm.get('count'), 'entries', len(fm.get('map', {})), 'bad', len(fbad))
OUT['page_map'] = len(pm); OUT['fmap'] = len(fm.get('map', {}))

# ---------- C. 樣張 ----------
sec('C1 samples / embed parity')
exp = set(d['id'].replace('/', '__') + '.html' for d in docs.values())
have = set(os.path.basename(p) for p in glob.glob('reader/samples/*.html')) - {'index.html', 'items_overview.html'}
print('expected samples', len(exp), 'have', len(have), 'missing', len(exp - have), 'orphan', len(have - exp), list(have - exp)[:5])
emb_ok = 0; emb_bad = []; emb_none = []
for rid, x in docs.items():
    fn = os.path.join('reader/samples', rid.replace('/', '__') + '.html')
    h = io.open(fn, encoding='utf-8').read()
    mm = re.search(r'<script type="application/json" id="uhtrpg-resource">(.*?)</script>', h, re.S)
    if not mm:
        emb_none.append(rid); continue
    try:
        e = json.loads(mm.group(1))
    except Exception as ex:
        emb_bad.append((rid, 'parse')); continue
    if e == x: emb_ok += 1
    else: emb_bad.append((rid, 'diff'))
print('embed parity ok', emb_ok, '| bad', len(emb_bad), emb_bad[:5], '| none', len(emb_none))
OUT['embed_ok'] = emb_ok; OUT['embed_bad'] = len(emb_bad); OUT['embed_none'] = len(emb_none)

sec('C2 samples/index.html')
si = io.open('reader/samples/index.html', encoding='utf-8').read()
links = re.findall(r'href="([^"]+\.html)"', si)
missing = [l for l in links if not os.path.exists('reader/samples/' + l)]
cards = len(re.findall(r'<a class="card"', si))
print('links', len(links), 'unique', len(set(links)), 'missing', len(missing), missing[:5], '| cards', cards)
OUT['samples_index_links'] = len(links); OUT['samples_index_missing'] = len(missing); OUT['samples_index_cards'] = cards

sec('C3 overview anchors & left.htm')
ov = io.open('reader/samples/items_overview.html', encoding='utf-8').read()
mm = re.search(r'<script type="application/json" id="item-data">(.*?)</script>', ov, re.S)
data = json.loads(mm.group(1))
obad = 0; otot = 0
for d in data:
    h = html(d['id'])
    for it in d['items']:
        otot += 1
        if not h or f'id="{it["a"]}"' not in h:
            obad += 1
print('overview docs', len(data), 'items', otot, 'bad anchors', obad)
lh = io.open('reader/left.htm', encoding='utf-8').read()
ladd = re.findall(r'd\.add\(\d+,\d+,"([^"]*)","([^"]*)"\)', lh)
lmiss = [t for t in ladd if t[1] and not t[1].startswith('javascript') and not os.path.exists(os.path.join('reader', t[1].split('#')[0]))]
print('left.htm entries', len(ladd), 'with target', sum(1 for t in ladd if t[1]), 'missing targets', len(lmiss), lmiss[:6])
OUT['overview_items'] = otot; OUT['overview_bad'] = obad; OUT['left_missing'] = len(lmiss)

# ---------- D. 閱讀器 ----------
sec('D1 search-index / terms / tags')
sj = json.load(io.open('reader/search-index.json', encoding='utf-8'))
mapped = sum(1 for e in sj if e['p'].rstrip('/') in pm)
unm = [e['p'] for e in sj if e['p'].rstrip('/') not in pm]
print('search-index pages', len(sj), '| mapped to sample via page_map', mapped, '| unmapped', len(unm))
print('  unmapped prefixes', dict(collections.Counter('/'.join(p.split('/')[:2]) for p in unm).most_common(8)))
tj = json.load(io.open('reader/terms.json', encoding='utf-8'))
tg = json.load(io.open('reader/tags.json', encoding='utf-8'))
print('terms', len(tj), '| tags', len(tg))
OUT['search_pages'] = len(sj); OUT['mapped'] = mapped; OUT['unmapped'] = len(unm)

sec('D2 search simulation')
pairs = io.open('work/_s2t_pairs.txt', encoding='utf-8').read().strip()
S2T = {pairs[i]: pairs[i + 1] for i in range(0, len(pairs), 2)}
def norm(s):
    s = (s or '').lower(); return ''.join(S2T.get(c, c) for c in s)
def hay(it):
    return norm(' '.join([it.get('name') or '', it.get('summary') or '', it.get('extra') or '', it.get('kind') or '',
                          it.get('category') or '', (it.get('level') or '') + '級' if it.get('level') else '', it.get('price') or '',
                          it.get('prerequisite') or '', ' '.join(it.get('flags') or [])]))
qs = ['D級 血統', 'D級 改造', 'D級 稱號', 'D級 物品', '衝擊武器', '查克拉', '袖裏乾坤', '元氣', '專長', 'D+600', '冲击武器']
res = {}
for q in qs:
    tks = [t for t in norm(q).split() if t]
    hits = [it for it in items if all(t in hay(it) for t in tks)]
    res[q] = len(hits)
    print(' ', q, '->', len(hits))
OUT['search'] = res


# ---------- E. R1 limits / R2 copy / R3 search / M2 uid ----------
sec('E1 R1 限制/選開/審核（資料、頁面、索引）')
sel_docs = [x for x in docs.values() if x.get('selectionRules')]
rev_docs = [x for x in docs.values() if x.get('reviewStatus')]
cust_docs = [x for x in docs.values() if any(s.get('kind') == 'levels' and any('自訂' in str(r.get('level')) for r in s.get('rows', [])) for s in x.get('sections', []))]
print('selectionRules docs', len(sel_docs), '| review docs', len(rev_docs), '| custom-level docs', len(cust_docs))
for nm, must in (('荒古聖體', ['選開', '待確認', '自訂層', '購買前提']), ('Vendread', ['選開'])):
    h = html(next(d['id'] for d in docs.values() if d['name'] == nm))
    print(' ', nm, {k: (k in h) for k in must})
# 購買前提 in copy-data & index
h = html(next(d['id'] for d in docs.values() if d['name'] == '荒古聖體'))
mm = re.search(r'<script type="application/json" id="copy-data">(.*?)</script>', h, re.S)
cd = json.loads(mm.group(1))
bkey = [k for k, v in cd.items() if '購買前提' in v]
print('荒古 copy-data levels with 購買前提:', len(bkey), '| copy has 選開/審核:', any('選開規則' in v for v in cd.values()), any('審核狀態' in v for v in cd.values()))
lv_cards = [c for c in items if c['kind'] == '血統' and c['resource_id'] == 'bloodline_荒古聖體']
print('荒古 level cards', len(lv_cards), '| flags sample', lv_cards[2].get('flags'), '| B prereq in card:', bool(lv_cards[2].get('prerequisite')))
dupflag = [c['uid'] for c in items if len(c.get('flags') or []) != len(set(c.get('flags') or []))]
print('cards with duplicate flags:', len(dupflag), '| 自訂層 cards:', sum(1 for c in items if '自訂層' in (c.get('flags') or [])))
rowpre = sum(1 for x in docs.values() for s in x.get('sections', []) if s.get('kind') == 'levels' for r in s.get('rows', []) if r.get('prerequisite'))
print('levels rows with prerequisite:', rowpre, '| custom rows:', sum(1 for x in docs.values() for s in x.get('sections', []) if s.get('kind') == 'levels' for r in s.get('rows', []) if '自訂' in str(r.get('level'))))
OUT['r1'] = {'sel_docs': len(sel_docs), 'rev_docs': len(rev_docs), 'cust_docs': len(cust_docs), 'angu_copy_b': len(bkey)}

sec('E2 R2 複製（copy-data / preview-data）')
miss_copy = []; bad_copy = []; ncopy = 0; lvids = 0
for rid, x in docs.items():
    h = html(rid)
    ids = re.findall(r'<article class="level-card" id="(lv-\d+-\d+)"', h)
    lvids += len(ids)
    mm = re.search(r'<script type="application/json" id="copy-data">(.*?)</script>', h, re.S)
    if not mm:
        miss_copy.append(rid); continue
    try:
        cdd = json.loads(mm.group(1))
    except Exception:
        bad_copy.append(rid); continue
    for k in ids:
        ncopy += 1
        v = cdd.get(k, '')
        if not v.startswith(x['name']) or '價格：' not in v or '\\n' in v or '\n' not in v:
            bad_copy.append((rid, k))
print('level cards', lvids, '| copy texts', ncopy, '| no copy-data docs', len(miss_copy), '| bad', len(bad_copy), bad_copy[:4])
h = html('title_太陽階梯')
mm = re.search(r'<script type="application/json" id="preview-data">(.*?)</script>', h, re.S)
pd = json.loads(mm.group(1)) if mm else {}
cc = (pd.get('C') or {}).get('copy', '')
print('太陽階梯 preview levels', list(pd), '| C copy has 3點:', '支付3點能量' in cc, '| C copy has D-old 支付1點:', '支付1點' in cc,
      '| C copy has 光合作用變爲呼吸作用:', '光合作用變爲呼吸作用' in cc, '| C html has <del>:', '<del>' in (pd.get('C') or {}).get('html', ''))
h = html('title_CO指揮官')
mm = re.search(r'<script type="application/json" id="preview-data">(.*?)</script>', h, re.S)
pd2 = json.loads(mm.group(1)) if mm else {}
print('CO preview levels', list(pd2), '| has matrix table:', '<table' in (pd2.get('D') or {}).get('html', ''))
OUT['r2'] = {'lv_cards': lvids, 'bad_copy': len(bad_copy)}

LEVEL_ORDER = ['D', 'C', 'B', 'A', 'AA', 'S']
def price_ord(it):
    import re as _re2
    m = _re2.search(r'(AA|S|A|B|C|D)\s*\+?\s*(\d+)?', str(it.get('price') or ''), _re2.I)
    if not m: return 999999
    base = {'D': 600, 'C': 1200, 'B': 3600, 'A': 7200, 'AA': 10800, 'S': 14400}
    return base.get(m.group(1).upper(), 0) + (int(m.group(2)) if m.group(2) else 0)

sec('E3 R3 搜尋（分類/篩選/排序，Python 重現 JS 規則）')
def hitrole(it, q):
    tks = [t for t in norm(q).split() if t and not re.match(r'^(aa|s|a|b|c|d|dd|cc|bb|cd|bc|ab)級$|^(aa|s|a|b|c|d)\+?\d*$', t) and t not in ('血統','改造','稱號','物品','技能','特性','專長','技藝','瞳術','修真','魔導書','能量池','子資源','附屬')]
    if not tks:
        return ''
    content = norm('\n'.join([it.get('name') or '', it.get('summary') or '', it.get('extra') or '', it.get('prerequisite') or '']))
    import re as _re
    REST = _re.compile(r'失效|無效|不能|無法|不可|失去|取消|移除|免疫|壓制|阻止|禁止|抑制|抵消|抵抗|豁免|無視|不再')
    UP = _re.compile(r'提升|增加|再獲得|再增加|加成|強化')
    COND = _re.compile(r'若|如果|已有|擁有|當你|每次|同時|只要')
    GET = _re.compile(r'獲得|得到|賦予|提供|給予|使你|使目標|受.*影響')
    rank = {'': 0, 'mention': 0, 'get': 1, 'upgrade': 2, 'restrict': 3}
    role = ''
    for tk in tks:
        idx = 0
        n = 0
        while n < 40:
            idx = content.find(tk, idx)
            if idx < 0:
                break
            n += 1
            b4 = content[:idx]
            mStart = max([b4.rfind(ch) for ch in ('。', '！', '？', '!', '?', '；', ';', '\n')])
            a4 = idx + len(tk)
            ends = [content.find(ch, a4) for ch in ('。', '！', '？', '!', '?', '；', ';', '\n')]
            ends = [e for e in ends if e >= 0]
            mEnd = min(ends) if ends else len(content)
            ctx = content[mStart + 1:mEnd + 1]
            r = ''
            if REST.search(ctx): r = 'restrict'
            elif UP.search(ctx) and COND.search(ctx): r = 'upgrade'
            elif GET.search(ctx): r = 'get'
            if rank[r] > rank[role]: role = r
            if role == 'restrict': break
            idx += len(tk) or 1
        if role == 'restrict': break
    if not role:
        nm = norm(it.get('name') or '')
        if any(nm == tk or nm.split('（')[0].split('(')[0] == tk for tk in tks):
            role = 'get'
    return role or 'mention'

def find_item(name):
    return next(it for it in items if it.get('name') == name)

for nm, exp in (('納米維修機器人', 'get'), ('高強度仿生陶瓷', 'upgrade'), ('提升-劇毒君王', 'restrict'), ('快速醫療', 'get'), ('自動維修', 'get')):
    its = [it for it in items if it.get('name') == nm]
    rs = [hitrole(it, '快速醫療') for it in its]
    print(' ', nm, rs[:3], 'expected', exp, [r == exp for r in rs[:2]])
# 篩選/排序：快速醫療命中，依規則排序
q = '快速醫療'
tks = [t for t in norm(q).split() if t]
hits = [it for it in items if all(t in hay(it) for t in tks)]
print(' 快速醫療 hits', len(hits), '| role counts', dict(collections.Counter(hitrole(it, q) or 'mention' for it in hits)))
kd = collections.Counter(it['kind'] for it in hits)
print('  kinds', dict(kd.most_common(6)))
print('  first 5 sorted (no-prereq, 物品→能力, 低級, 低價):', [(x['kind'], x['name'], x['level'], x['price']) for x in sorted(hits, key=lambda it: (1 if (it.get('prerequisite') or '').strip() else 0, 0 if it['kind'] in ('物品','附屬','子資源') else (1 if it['kind'] in ('技能','特性') else 2), LEVEL_ORDER.index(it['level']) if it.get('level') in LEVEL_ORDER else 90, price_ord(it), it['name']))[:5]])
OUT['r3_hits'] = len(hits)

sec('E4 M2 uid（單元穩定 ID）')
unit_uids = set()
for x in docs.values():
    for s in x.get('sections', []):
        for key in ('rows', 'items'):
            for it in s.get(key, []) or []:
                if isinstance(it, dict) and it.get('uid'):
                    unit_uids.add(it['uid'])
cu = [c.get('uid') for c in items]
print('unit uids', len(unit_uids), '| cards', len(cu), '| missing', sum(1 for u in cu if not u), '| unique', len(set(cu)) == len(cu),
      '| cards whose uid is unit uid:', sum(1 for c in items if c.get('uid') in unit_uids))
print('uid prefixes', dict(collections.Counter(c['uid'].split('#')[1][:1] for c in items)))
print('migration file exists:', os.path.exists('data/index/uid_migration_2027-01-01.json'))
OUT['uids'] = len(unit_uids)

io.open('work/rules-research/_audit_2027_raw.json', 'w', encoding='utf-8').write(json.dumps(OUT, ensure_ascii=False, indent=1))
print('\nwritten _audit_2027_raw.json')
