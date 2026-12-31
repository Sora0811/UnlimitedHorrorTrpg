# -*- coding: utf-8 -*-
import urllib.request, json, time

base = 'https://sora0811.github.io/UnlimitedHorrorTrpg/'

def get(p):
    u = base + p + ('?x=%d' % int(time.time() * 1000))
    last = None
    for i in range(8):
        try:
            r = urllib.request.urlopen(u, timeout=30)
            return r.read().decode('utf-8')
        except Exception as e:
            last = e
            print('retry', p, i, e)
            time.sleep(4)
    raise SystemExit('FAIL ' + p + ' ' + str(last))

it = json.loads(get('data/index/items.json'))
print('online items cards', len(it), 'lv anchors', sum(1 for c in it if (c.get('anchor') or '').startswith('lv-')), 'with anchor', sum(1 for c in it if c.get('anchor')))
s = get('reader/script.js')
print('script kindRank has 血統:', "\u2018血統\u2019" in s or "'血統': 1" in s)
h = get('reader/samples/title_%E5%8F%A4%E5%85%B8%E7%9B%9C%E8%B3%8A%E8%A8%93%E7%B7%B4.html')
print('sample lv-0-0:', 'id="lv-0-0"' in h, '| 大隱於市 text in page:', '當你身穿' in h)
h2 = get('reader/samples/bloodline_21%E4%B8%96%E7%B4%80%E7%9A%84%E5%A4%9C%E9%9C%A7%E6%AE%BA%E4%BA%BA%E9%AC%BC.html')
print('bloodline sample 預設價:', '（預設價）' in h2)
x = json.loads(get('data/title/title_FLAG.json'))
rows = [r for sec in x['sections'] if sec['kind'] == 'levels' for r in sec['rows']]
print('FLAG D special:', rows[0].get('special')[:40])
print('FLAG feature levels:', [(f['name'], f.get('level')) for sec in x['sections'] if sec['kind'] == 'features' for f in sec['items'][:3]])
y = json.loads(get('data/bloodline/bloodline_21%E4%B8%96%E7%B4%80%E7%9A%84%E5%A4%9C%E9%9C%A7%E6%AE%BA%E4%BA%BA%E9%AC%BC.json'))
r0 = [r for sec in y['sections'] if sec['kind'] == 'levels' for r in sec['rows']][0]
print('bloodline D price/default/effective:', r0.get('price'), r0.get('priceDefault'), r0.get('effectivePrice'))
