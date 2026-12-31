# -*- coding: utf-8 -*-
import json, io, glob, collections

items = json.load(io.open('data/index/items.json', encoding='utf-8'))
docs = {}
for p in glob.glob('data/*/*.json'):
    if p.replace('\\', '/').startswith('data/index/'):
        continue
    d = json.load(io.open(p, encoding='utf-8'))
    if isinstance(d, dict):
        docs[d['id']] = d
rids = set(x['resource_id'] for x in items)
print('resources with cards', len(rids), 'all docs', len(docs))
qs = ['衝擊武器', '額外攻擊', '增幅', '力場武器', '查克拉', '能量池', '輪迴隊', '戰鬥專長', '超魔專長', 'D+1000', '價格', '火球術', '元氣', '血族', '仙風雲體術', '專長', '查克拉概述', 'D級', '1級', '能量池強化']
for q in qs:
    ih = [it for it in items if q.lower() in (it.get('name') or '').lower() or q.lower() in (it.get('summary') or '').lower()]
    full = 0
    miss = collections.Counter()
    per = collections.Counter()
    full_in_item = 0
    for rid, d in docs.items():
        s = json.dumps(d, ensure_ascii=False)
        if q in s:
            full += 1
            hit_res = any(it['resource_id'] == rid for it in ih)
            if not hit_res:
                miss[rid] += 1
            for sec in d['sections']:
                for k in ('items', 'skills', 'features', 'attachments', 'rows'):
                    for it in sec.get(k, []):
                        if q in json.dumps(it, ensure_ascii=False):
                            full_in_item += 1
                            if not hit_res:
                                per[sec['kind']] += 1
    print(f'{q}: index items {len(ih)} | docs containing q {full} | docs w/o item hit {len(miss)} | missed granular {dict(per)} | e.g. {list(miss)[:4]}')
