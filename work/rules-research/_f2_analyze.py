# -*- coding: utf-8 -*-
import json, io, re, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R

NAMES = ['八卦掌','兵聖','十字軍路線','哈迪倫暗殺術','巫師路線','心靈塑師','時之驅魔師','植物師','槍械師','次元支配者','火藥聖者','炸彈支配者','烈焰術士','特工之路','狙擊手','疾風劍術','老兵傳奇','聖騎士','肌肉支配者','華山氣宗','遊戲主播']

def reg_rows(name):
    p = os.path.join(ROOT, 'work/experiment/v6/reg/title_%s.md' % name)
    lines = io.open(p, encoding='utf-8').read().splitlines()
    src = None
    rows = []
    in3 = False
    for ln in lines:
        if ln.startswith('- source: '):
            src = ln[len('- source: '):].strip()
        if ln.startswith('## 3.'):
            in3 = True
            continue
        if in3 and ln.startswith('## '):
            break
        if in3 and ln.startswith('|'):
            cells = [c.strip() for c in ln.strip().strip('|').split('|')]
            if len(cells) < 5:
                continue
            if cells[0] in ('級',) or set(cells[0]) <= set('-:'):
                continue
            rows.append(cells)
    return src, rows

def main():
    for name in NAMES:
        src, rows = reg_rows(name)
        jp = os.path.join(ROOT, 'data/title/title_%s.json' % name)
        data = json.load(io.open(jp, encoding='utf-8'))
        feats = []
        for sec in data.get('sections', []):
            if sec.get('kind') == 'features':
                for it in sec.get('items', []):
                    feats.append(it)
        print('=' * 20, name, '| src:', src)
        print('REG rows:', len(rows), ' JSON features:', len(feats))
        for r in rows:
            lvl, nm, mark, ref, exc = r[:5]
            print('  REG [%s] %s (%s) ref=%s len=%d :: %s' % (lvl, nm, mark, ref, len(exc), exc))
        for f in feats:
            t = f.get('text', '')
            match = [r for r in rows if r[1] == f.get('name')]
            if match:
                exc = match[0][4]
                state = 'FALLBACK' if t == exc else ('FULL?' if len(t) > 0 else 'EMPTY')
            else:
                state = 'NO-REG-NAME'
            print('  JSON [%s] %s rank=%s ref=%s len=%d %s :: %s' % (f.get('level'), f.get('name'), f.get('rank'), f.get('ref'), len(t), state, t[:100].replace('\n', '\\n')))
        print()

if __name__ == '__main__':
    main()
