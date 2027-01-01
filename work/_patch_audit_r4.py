# -*- coding: utf-8 -*-
import io
p = 'work/_site_audit_2027.py'
s = io.open(p, encoding='utf-8').read()

old = "            if k == 'notes': continue"
assert s.count(old) == 1
s = s.replace(old, "            if k in ('notes', 'reviewStatus'): continue")

old = "    return norm(' '.join([it.get('name') or '', it.get('summary') or '', it.get('extra') or '', it.get('kind') or '',\n                          it.get('category') or '', (it.get('level') or '') + '級' if it.get('level') else '', it.get('price') or '']))"
assert s.count(old) == 1
new = "    return norm(' '.join([it.get('name') or '', it.get('summary') or '', it.get('extra') or '', it.get('kind') or '',\n                          it.get('category') or '', (it.get('level') or '') + '級' if it.get('level') else '', it.get('price') or '',\n                          it.get('prerequisite') or '', ' '.join(it.get('flags') or [])]))"
s = s.replace(old, new)

tail = "io.open('work/rules-research/_audit_2027_raw.json', 'w', encoding='utf-8').write(json.dumps(OUT, ensure_ascii=False, indent=1))"
assert s.count(tail) == 1

add = r'''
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
        if not v.startswith(x['name']) or '價格：' not in v:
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
            ctx = content[max(0, idx - 45):idx + len(tk) + 35]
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

'''
s = s.replace(tail, add + tail)
# helper price_ord used in E3 — define before E3 block insertion
s = s.replace("sec('E3 R3 搜尋（分類/篩選/排序，Python 重現 JS 規則）')",
              "def price_ord(it):\n    import re as _re2\n    m = _re2.search(r'(AA|S|A|B|C|D)\\s*\\+?\\s*(\\d+)?', str(it.get('price') or ''), _re2.I)\n    if not m: return 999999\n    base = {'D': 600, 'C': 1200, 'B': 3600, 'A': 7200, 'AA': 10800, 'S': 14400}\n    return base.get(m.group(1).upper(), 0) + (int(m.group(2)) if m.group(2) else 0)\n\nsec('E3 R3 搜尋（分類/篩選/排序，Python 重現 JS 規則）')")
io.open(p, 'w', encoding='utf-8').write(s)
print('audit extended')
