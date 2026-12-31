# -*- coding: utf-8 -*-
"""生成 37 張特性卡 id 變更對照表：old id（level=None→x）→ new id（level 補值）＋ uid。"""
import json, io, glob, os, re, subprocess, sys

def slug(s):
    s = re.sub(r'\s+', '', str(s))
    s = re.sub(r'[^\w\u4e00-\u9fff\-]', '', s)
    return s or 'x'

OUT = 'data/index/feature_id_map_2026-12-31.json'
mp = {}
for p in sorted(glob.glob('data/title/*.json')):
    rel = p.replace('\\', '/')
    try:
        old_raw = subprocess.run(['git', 'show', 'ebe981a3:' + rel], capture_output=True, timeout=30).stdout
        old = json.loads(old_raw.decode('utf-8'))
    except Exception as e:
        print('skip', rel, e); continue
    new = json.load(io.open(p, encoding='utf-8'))
    rid = old.get('id')
    for so, sn in zip(old.get('sections', []), new.get('sections', [])):
        if so.get('kind') != 'features' or sn.get('kind') != 'features':
            continue
        for j, (io_, in_) in enumerate(zip(so.get('items', []), sn.get('items', []))):
            if io_.get('level') in (None, '') and in_.get('level') not in (None, ''):
                oid = f"{rid}/feature/x/{slug(io_.get('name',''))}/{j}"
                nid = f"{rid}/feature/{in_.get('level')}/{slug(in_.get('name',''))}/{j}"
                # anchor: 以 name+level+branch 首見為準（同=新 level）
                mp[oid] = {'id': nid, 'name': in_.get('name')}
                mp[oid]['level'] = in_.get('level')
                mp[oid]['resource_id'] = rid
print('changed feature ids', len(mp))
# fill uid from current items.json
it = json.load(io.open('data/index/items.json', encoding='utf-8'))
byid = {c['id']: c for c in it}
for oid, v in mp.items():
    c = byid.get(v['id'])
    v['uid'] = c['uid'] if c else None
    v['anchor'] = c['anchor'] if c else None
io.open(OUT, 'w', encoding='utf-8').write(json.dumps({'note': '2026-12-31 稱號 37 個 feature.level 由 None 補值造成的特性卡 id 變更對照；anchor/uid 不變。舊 id 只在此表成立。', 'from_commit': 'ebe981a3', 'to_commit': 'e61f66a3', 'count': len(mp), 'map': mp}, ensure_ascii=False, indent=1))
print('wrote', OUT)
