# -*- coding: utf-8 -*-
import json, io, glob, sys, re
sys.path.insert(0, 'build')
import rule_digest as R

cases = [('title_奇蹟劍士.json', '百戰之軀'), ('title_小刀使.json', '看破'), ('title_華山劍派.json', '因材施教'),
         ('title_記憶獵人.json', '記憶超載'), ('title_遊戲主播.json', '專業眼光'), ('title_阿薩辛刺客.json', '死亡切割')]
for fn, name in cases:
    x = json.load(io.open('data/title/' + fn, encoding='utf-8'))
    it = [f for s in x['sections'] if s['kind'] == 'features' for f in s['items'] if f['name'] == name][0]
    print('=' * 20, x['name'], '|', name, '| level', it.get('level'))
    print('JSON TEXT:', repr(it['text']))
    b = R.parse_blocks(x['source'])
    # find blocks starting with name：
    hits = []
    for i, (n, p, t) in enumerate(b):
        ts = t.strip()
        if re.match(r'^\s*' + re.escape(name) + r'\s*[：:]', ts):
            hits.append(i)
    print('orig blocks starting name: hits', hits[:5])
    for hi in hits[:2]:
        print('  -- context from', hi)
        for k in range(max(0, hi - 2), min(len(b), hi + 8)):
            print('   ', k, '|', b[k][2][:170].replace('\n', ' / '))
