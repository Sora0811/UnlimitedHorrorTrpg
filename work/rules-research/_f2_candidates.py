# -*- coding: utf-8 -*-
import json, io, re, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R

NAMES = ['八卦掌','兵聖','十字軍路線','哈迪倫暗殺術','巫師路線','心靈塑師','時之驅魔師','植物師','槍械師','次元支配者','火藥聖者','炸彈支配者','烈焰術士','特工之路','狙擊手','疾風劍術','老兵傳奇','聖騎士','肌肉支配者','華山氣宗','遊戲主播']

def reg_rows(name):
    p = os.path.join(ROOT, 'work/experiment/v6/reg/title_%s.md' % name)
    lines = io.open(p, encoding='utf-8').read().splitlines()
    src = None; rows = []; in3 = False
    for ln in lines:
        if ln.startswith('- source: '): src = ln[len('- source: '):].strip()
        if ln.startswith('## 3.'): in3 = True; continue
        if in3 and ln.startswith('## '): break
        if in3 and ln.startswith('|'):
            cells = [c.strip() for c in ln.strip().strip('|').split('|')]
            if len(cells) < 5 or cells[0] == '級' or set(cells[0]) <= set('-:'): continue
            rows.append(cells)
    return src, rows

def pnums(ref):
    return [int(x) for x in re.findall(r'p(\d+)', ref)]

for name in NAMES:
    src, rows = reg_rows(name)
    jp = os.path.join(ROOT, 'data/title/title_%s.json' % name)
    data = json.load(io.open(jp, encoding='utf-8'))
    feats = [it for sec in data.get('sections', []) if sec.get('kind') == 'features' for it in sec.get('items', [])]
    blocks = R.parse_blocks(src)
    bmap = {n: t for n, o, t in blocks}
    print('=' * 25, name)
    for r in rows:
        lvl, nm, mark, ref, exc = r[:5]
        f = next((x for x in feats if x.get('name') == nm and x.get('text') == exc), None)
        if not f:
            continue
        print('--- CANDIDATE [%s] %s (%s) ref=%s' % (lvl, nm, mark, ref))
        print('    EXCERPT: %s' % exc)
        ns = pnums(ref)
        for n in ns:
            if n in bmap:
                print('    p%d: %s' % (n, bmap[n].replace('\n', '\\n')))
        # print following 2 blocks after last pnum
        if ns:
            last = max(ns)
            for k in range(1, 3):
                if last + k in bmap:
                    print('    p%d(+%d): %s' % (last + k, k, bmap[last + k].replace('\n', '\\n')))
    print()
