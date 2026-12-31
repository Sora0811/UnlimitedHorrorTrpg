# -*- coding: utf-8 -*-
import hashlib, io, os, sys, time, urllib.request, urllib.parse

base = 'https://sora0811.github.io/UnlimitedHorrorTrpg/'
files = [
    'data/index/items.json', 'data/index/page_map.json', 'data/index/feature_id_map_2026-12-31.json',
    'reader/script.js', 'reader/style.css', 'reader/index.html', 'reader/search-index.json',
    'reader/terms.json', 'reader/tags.json', 'reader/left.htm',
    'reader/samples/index.html', 'reader/samples/items_overview.html',
    'reader/samples/title_%E6%AD%BB%E7%A5%9E%E7%A8%B1%E8%99%9F.html',
    'reader/samples/title_300%E7%8E%A9%E5%AE%B6.html',
    'reader/samples/bloodline_21%E4%B8%96%E7%B4%80%E7%9A%84%E5%A4%9C%E9%9C%A7%E6%AE%BA%E4%BA%BA%E9%AC%BC.html',
    'data/title/title_%E6%AD%BB%E7%A5%9E%E7%A8%B1%E8%99%9F.json',
    'data/title/title_%E5%A5%87%E8%B9%9F%E5%8A%8D%E5%A3%AB.json',
]

def fetch(u, tries=5):
    last = None
    for i in range(tries):
        try:
            r = urllib.request.urlopen(u + ('?x=%d' % (int(time.time() * 1000) + i)), timeout=40)
            return r.read()
        except Exception as e:
            last = e; time.sleep(3)
    raise last

bad = []
for rel in files:
    local = rel.replace('%E6%AD%BB%E7%A5%9E%E7%A8%B1%E8%99%9F', '死神稱號').replace('%E7%8E%A9%E5%AE%B6', '玩家')
    local = urllib.parse.unquote(local)
    if not os.path.exists(local):
        print('LOCAL MISSING', local); bad.append(local); continue
    lb = io.open(local, 'rb').read()
    r = urllib.request.Request(base + rel, headers={'Cache-Control': 'no-cache'})
    try:
        ob = urllib.request.urlopen(r, timeout=60).read()
    except Exception as e:
        print('FETCH FAIL', rel, e); bad.append(rel); continue
    same = hashlib.sha256(lb).hexdigest() == hashlib.sha256(ob).hexdigest()
    print(('SAME ' if same else 'DIFF ') + rel + f' local={len(lb)} online={len(ob)}')
    if not same:
        bad.append(rel)
print('checked', len(files), 'bad', len(bad), bad)
