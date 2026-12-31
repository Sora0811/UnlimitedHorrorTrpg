# -*- coding: utf-8 -*-
import urllib.request, json, time

base = 'https://sora0811.github.io/UnlimitedHorrorTrpg/'

def get(p):
    u = base + p + ('?x=%d' % int(time.time() * 1000))
    last = None
    for i in range(8):
        try:
            return urllib.request.urlopen(u, timeout=30).read().decode('utf-8')
        except Exception as e:
            last = e
            print('retry', p, i, e)
            time.sleep(4)
    raise SystemExit('FAIL ' + p + ' ' + str(last))

it = json.loads(get('data/index/items.json'))
print('online items cards', len(it),
      '| uid filled', sum(1 for c in it if c.get('uid')),
      '| lv anchors', sum(1 for c in it if (c.get('anchor') or '').startswith('lv-')),
      '| with anchor', sum(1 for c in it if c.get('anchor')))
print('uid unique:', len(set(c.get('uid') for c in it)) == len(it))

x = json.loads(get('data/title/title_%E5%A5%87%E8%B9%9F%E5%8A%8D%E5%A3%AB.json'))
f = [f for s in x['sections'] if s['kind'] == 'features' for f in s['items'] if f['name'] == '百戰之軀'][0]
print('奇蹟劍士 百戰之軀 has #####:', '#####' in f['text'], '| len', len(f['text']))

y = json.loads(get('data/title/title_%E6%AD%BB%E7%A5%9E%E7%A8%B1%E8%99%9F.json'))
print('死神稱號 source:', y['source'], '| oncePrice:', y.get('oncePrice'))
print('死神 no 原文未具名:', '原文未具名' not in json.dumps(y, ensure_ascii=False))

t = json.loads(get('data/title/title_%E4%B8%80%E6%8B%B3%E8%B6%85%E4%BA%BA.json'))
r = [r for s in t['sections'] if s['kind'] == 'levels' for r in s['rows']][0]
print('一拳超人 D: price', r.get('price'), 'default', r.get('priceDefault'), 'eff', r.get('effectivePrice'), 'src', r.get('priceSource'))

co = json.loads(get('data/title/title_CO%E6%8C%87%E6%8F%AE%E5%AE%98.json'))
rows = [r for s in co['sections'] if s['kind'] == 'levels' for r in s['rows']]
print('CO D–A price:', [r.get('price') for r in rows if r.get('level') == 'D–A'][:1], '| src', [r.get('priceSource') for r in rows if r.get('level') == 'D–A'][:1])

m = json.loads(get('data/index/feature_id_map_2026-12-31.json'))
print('id map count', m.get('count'), '| entries', len(m.get('map', {})))

h = get('reader/samples/index.html')
print('samples index lead:', h[h.find('player') if False else h.find('玩家向樣張'):h.find('玩家向樣張') + 120].replace('\n', ' ')[:120])
# 壞連結修好：找含 '__' 的 card href
import re
print('samples index has __ links:', '__' in h)
