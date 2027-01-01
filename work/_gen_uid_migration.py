# -*- coding: utf-8 -*-
import json, io

old = json.load(io.open('work/_items_before_m2.json', encoding='utf-8'))
new = json.load(io.open('data/index/items.json', encoding='utf-8'))
byid = {c['id']: c for c in new}
mp = {}; miss = []
for c in old:
    n = byid.get(c['id'])
    if not n:
        miss.append(c['id']); continue
    mp[c['uid']] = n['uid']
out = {'note': 'M2：2027-01-01 起卡片 uid 改為單元穩定 ID（存在 JSON 內，插入/搬移/改名不變）。此表為舊 anchor-based uid → 新 unit uid 的遷移對照；anchor 另有 feature_id_map_2026-12-31.json。', 'count': len(mp), 'missing': len(miss), 'map': mp}
io.open('data/index/uid_migration_2027-01-01.json', 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=1))
print('uid migration', len(mp), 'missing', len(miss), 'sample', list(mp.items())[:2])

# update feature_id_map uid/anchor to new
fp = 'data/index/feature_id_map_2026-12-31.json'
fm = json.load(io.open(fp, encoding='utf-8'))
n = 0
for oldid, v in fm.get('map', {}).items():
    c = byid.get(v.get('id'))
    if c:
        v['uid'] = c['uid']; v['anchor'] = c['anchor']; n += 1
fm['note'] = '2026-12-31 稱號 37 個 feature.level 由 None 補值造成的特性卡 id 變更對照；anchor/uid 不變（uid 於 2027-01-01 改為單元穩定 ID，見 uid_migration_2027-01-01.json）。'
io.open(fp, 'w', encoding='utf-8').write(json.dumps(fm, ensure_ascii=False, indent=1))
print('feature map updated', n)
