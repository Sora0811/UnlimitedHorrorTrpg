# -*- coding: utf-8 -*-
import io, os, sys, json
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R

NAMES = sys.argv[1:] or ['八卦掌','兵聖','十字軍路線','哈迪倫暗殺術','巫師路線','心靈塑師','時之驅魔師','植物師','槍械師','次元支配者','火藥聖者','炸彈支配者','烈焰術士','特工之路','狙擊手','疾風劍術','老兵傳奇','聖騎士','肌肉支配者','華山氣宗','遊戲主播']

def reg_source(name):
    p = os.path.join(ROOT, 'work/experiment/v6/reg/title_%s.md' % name)
    for ln in io.open(p, encoding='utf-8'):
        if ln.startswith('- source: '):
            return ln[len('- source: '):].strip()

for name in NAMES:
    src = reg_source(name)
    print('=' * 30, name, '|', src)
    try:
        blocks = R.parse_blocks(src)
    except Exception as e:
        print('  PARSE ERROR:', e)
        continue
    for num, off, text in blocks:
        print('p%d [%d] %s' % (num, len(text), text.replace('\n', '\\n')))
    print()
