# -*- coding: utf-8 -*-
import json, io, glob, sys, re
sys.path.insert(0, 'build')
import rule_digest as R

def dump(fn, kws, maxb=60):
    x = json.load(io.open(fn, encoding='utf-8'))
    print('=' * 10, x['name'], '|', x['source'])
    b = R.parse_blocks(x['source'])
    full = '\n'.join(t for _, _, t in b)
    for kw in kws:
        idx = [m.start() for m in re.finditer(re.escape(kw), full)]
        print('  kw', kw, 'hits', len(idx))
        for i in idx[:2]:
            print('    ', full[max(0, i - 50):i + 70].replace('\n', ' / '))
    for s in x['sections']:
        if s['kind'] == 'levels':
            for r in s['rows'][:6]:
                print('   row', r.get('level'), repr(r.get('label'))[:30], 'price', repr(r.get('price')), 'def', r.get('priceDefault'), 'eff', r.get('effectivePrice'))

dump('data/title/title_CO指揮官.json', ['D+500', 'DD+1000', 'B+3000', '價格'])
for f in ('data/xiuzhen/xiuzhen_北辰斬仙雷法.json', 'data/xiuzhen/xiuzhen_大鵬逍遙訣.json'):
    dump(f, ['7XP', '7 XP', 'XP', '價格'])
dump('data/jiyi/jiyi_杯弓蛇影箭.json', ['+1000', 'D+1000', 'D 級'])
