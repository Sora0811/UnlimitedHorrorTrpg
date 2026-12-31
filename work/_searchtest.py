# -*- coding: utf-8 -*-
import json, io, re, collections

items = json.load(io.open('data/index/items.json', encoding='utf-8'))
pages = json.load(io.open('reader/search-index.json', encoding='utf-8'))
terms = json.load(io.open('reader/terms.json', encoding='utf-8'))

def find_term(q):
    m = re.match(r'^(.*?)(\d{1,3})$', q)
    base = (m.group(1) if m else q).strip()
    param = m.group(2) if m else ''
    if not base:
        return None
    for t in terms:
        if t.get('term') == base:
            return t, param
    for t in terms:
        if base in (t.get('aka') or []):
            return t, param
    for t in terms:
        if base and len(base) >= 2 and t.get('term', '').startswith(base):
            return t, ''
    return None

def search(q):
    q = q.strip()
    hit = find_term(q)
    ql = q.lower()
    ih = [it for it in items if ql in (it.get('name') or '').lower() or ql in (it.get('summary') or '').lower()]
    def key(it):
        an = 0 if ql in (it.get('name') or '').lower() else 1
        ap = 1 if (it.get('prerequisite') or '').strip() else 0
        kr = {'附屬': 0, '子資源': 0, '技能': 1, '特性': 2}.get(it.get('kind'), 9)
        return (an, ap, kr)
    ih.sort(key=key)
    base = hit[0]['term'] if hit else ''
    pv = hit[1] if hit else ''
    ph = []
    for d in pages:
        hay = ((d.get('t') or '') + ' ' + (d.get('x') or '')).lower()
        if pv:
            ok = ((base + pv).lower() in hay) or ((base + ' ' + pv).lower() in hay) or (('【' + base + pv + '】').lower() in hay)
        else:
            ok = (ql in hay) or (bool(hit) and base.lower() in hay)
        if ok:
            ph.append(d)
    ph.sort(key=lambda d: 0 if ql in (d.get('t') or '').lower() else 1)
    return ih, ph, hit

queries = ['止戈流','空氣槍','IXA變身器','暗器大師','洞察人心','袖裏乾坤','自愈','元氣','查克拉','查克拉概述','火球術','火遁','破甲','護世之兵','力場武器','魔龍皇拳','血族','萬物支配者','仙風雲體術','專長','物品','能量池','技能樹','D+1000','價格','1000分','元氣 池','元气','能量','手槍','傳奇決心','攻擊加成','增幅','仙術','D級','血統','輪迴隊','龍氣','召喚','額外攻擊','元素','傷害','防具','消耗品','特殊']
out = []
for q in queries:
    ih, ph, hit = search(q)
    kinds = collections.Counter(it.get('kind') for it in ih)
    groups = collections.Counter(it.get('resource_id') for it in ih)
    big = [(k, v) for k, v in groups.most_common(3)]
    top = [(it.get('name'), it.get('kind'), it.get('resource_id')) for it in ih[:5]]
    ptop = [(d.get('t'), d.get('p')) for d in ph[:2]]
    out.append({'q': q, 'items': len(ih), 'kinds': dict(kinds), 'groups': len(groups), 'biggest_groups': big,
                'name_hits': sum(1 for it in ih if q.lower() in (it.get('name') or '').lower()),
                'top': top, 'pages': len(ph), 'page_top': ptop, 'term': hit[0]['term'] if hit else None,
                'truncated': any(v > 12 for v in groups.values())})
io.open('work/rules-research/_searchtest_raw.json', 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=1))
for r in out:
    print(f"Q {r['q']} | items {r['items']} {r['kinds']} | groups {r['groups']} big {r['biggest_groups']} | name {r['name_hits']} | pages {r['pages']} | term {r['term']} | trunc {r['truncated']}")
    print('    top:', r['top'][:3])
