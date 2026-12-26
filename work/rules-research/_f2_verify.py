# -*- coding: utf-8 -*-
import json, io, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R

NAMES = ['八卦掌','兵聖','十字軍路線','哈迪倫暗殺術','巫師路線','心靈塑師','時之驅魔師','植物師','槍械師','次元支配者','火藥聖者','炸彈支配者','烈焰術士','特工之路','狙擊手','疾風劍術','老兵傳奇','聖騎士','肌肉支配者','華山氣宗','遊戲主播']

# 原文真的只有節錄這麼短（parse_blocks 該特性詳述段無後續）
GENUINE_SHORT = {
    '八卦掌': ['柔拳', '武道'],
    '兵聖': ['武器掌控', '大師之威'],
    '十字軍路線': ['動物夥伴'],
    '哈迪倫暗殺術': ['空氣手指', '高速操作'],
    '巫師路線': ['魔力掌握'],
    '心靈塑師': ['心靈法師', '心靈抗辯'],
    '時之驅魔師': ['魔術師'],
    '植物師': ['贈送植物'],
    '槍械師': ['重武器專攻', '槍械專精'],
    '次元支配者': ['黑暗生物', '妖魔技能'],
    '火藥聖者': ['槍械掌握(D)', '弱點打擊'],
    '炸彈支配者': ['黑暗生物', '妖魔技能'],
    '烈焰術士': ['火焰法師', '焚化'],
    '特工之路': ['墜崖不死', '快速醫療'],
    '狙擊手': ['超級瞄準'],
    '疾風劍術': ['疾風劍客', '劍術大成'],
    '老兵傳奇': ['Double tap', 'Light weight'],
    '聖騎士': ['啓發', '神寵之手'],
    '肌肉支配者': ['黑暗生物'],
    '華山氣宗': ['清鋒', '狂歌'],
    '遊戲主播': ['電腦使用', '業餘主播'],
}

def reg_rows(name):
    p = os.path.join(ROOT, 'work/experiment/v6/reg/title_%s.md' % name)
    lines = io.open(p, encoding='utf-8').read().splitlines()
    rows = []; in3 = False
    for ln in lines:
        if ln.startswith('## 3.'): in3 = True; continue
        if in3 and ln.startswith('## '): break
        if in3 and ln.startswith('|'):
            cells = [c.strip() for c in ln.strip().strip('|').split('|')]
            if len(cells) < 5 or cells[0] == '級' or set(cells[0]) <= set('-:'): continue
            rows.append(cells)
    return rows

def norm_level(s):
    if not s: return '原文無此欄'
    m = re.search(r'（([A-Z]+)）$', s)
    if m: return m.group(1)
    return s

def main():
    bad = 0
    for name in NAMES:
        rows = reg_rows(name)
        d = json.load(io.open(os.path.join(ROOT, 'data/title/title_%s.json' % name), encoding='utf-8'))
        feats = [it for sec in d.get('sections', []) if sec.get('kind') == 'features' for it in sec.get('items', [])]
        remaining = []
        for f in feats:
            lv = norm_level(f.get('level'))
            match = [r for r in rows if r[1] == f.get('name') and norm_level(r[0]) == lv]
            if not match:
                match = [r for r in rows if r[1] == f.get('name')]
            if match and f.get('text') == match[0][4]:
                key = f.get('name') + (('(%s)' % lv) if lv in ('D', 'C', 'B', 'A', 'AA', 'S') and sum(1 for r in rows if r[1] == f.get('name')) > 1 else '')
                remaining.append(key)
        if sorted(remaining) != sorted(GENUINE_SHORT.get(name, [])):
            bad += 1
            print('MISMATCH', name, 'remaining=', remaining, 'expected_short=', GENUINE_SHORT.get(name))
        print('%-10s features=%2d remaining_eq_excerpt=%2d %s' % (name, len(feats), len(remaining), ' / '.join(remaining)))
    print('remaining-eq check bad files:', bad)

    # deep diff 6 patched files against git HEAD
    print('\n--- deep diff vs HEAD (only features[].text allowed) ---')
    for name, fname in [('十字軍路線','騎士修行'),('巫師路線','汲取魔力'),('時之驅魔師','月記時'),('植物師','高速拜訪'),('狙擊手','One shoot, one kill!'),('肌肉支配者','肌肉強化')]:
        rel = 'data/title/title_%s.json' % name
        old = json.loads(subprocess.run(['git', '-C', ROOT, 'show', 'HEAD:' + rel], capture_output=True).stdout.decode('utf-8'))
        new = json.load(io.open(os.path.join(ROOT, rel), encoding='utf-8'))
        diffs = []
        def walk(a, b, path):
            if type(a) != type(b):
                diffs.append(path); return
            if isinstance(a, dict):
                if list(a.keys()) != list(b.keys()):
                    diffs.append(path + ' KEYS')
                for k in a:
                    if k in b: walk(a[k], b[k], path + '.' + str(k))
            elif isinstance(a, list):
                if len(a) != len(b): diffs.append(path + ' LEN'); return
                for i, (x, y) in enumerate(zip(a, b)):
                    walk(x, y, path + '[%d]' % i)
            elif a != b:
                diffs.append(path)
        walk(old, new, '$')
        print(name, 'diffs:', diffs)
        assert all(p.endswith('.text') for p in diffs) and len(diffs) == 1, diffs

    # exact full text check for patched 6
    print('\n--- patched text == parse_blocks full text ---')
    for name, fname, src, pnums in [
        ('十字軍路線', '騎士修行', '資源/稱號/盧恩米德加茲冒險者/劍士路線/十字軍路線', [8]),
        ('巫師路線', '汲取魔力', '資源/稱號/盧恩米德加茲冒險者/法師路線/巫師路線', [16]),
        ('時之驅魔師', '月記時', '資源/稱號/施法類/時之驅魔師', [11]),
        ('植物師', '高速拜訪', '資源/稱號/技巧類/植物師', [23, 24]),
        ('狙擊手', 'One shoot, one kill!', '資源/稱號/遠程類/狙擊手', [40, 41]),
        ('肌肉支配者', '肌肉強化', '資源/稱號/流派/黑暗流派/肌肉支配者', [8]),
    ]:
        blocks = {n: t for n, o, t in R.parse_blocks(src)}
        first = blocks[pnums[0]]
        full = '\n\n'.join([first[first.find('：') + 1:]] + [blocks[n] for n in pnums[1:]])
        d = json.load(io.open(os.path.join(ROOT, 'data/title/title_%s.json' % name), encoding='utf-8'))
        got = [it['text'] for sec in d['sections'] if sec.get('kind') == 'features' for it in sec['items'] if it['name'] == fname][0]
        ok = got == full
        print(name, fname, 'OK' if ok else 'FAIL', 'len', len(got))
        assert ok

if __name__ == '__main__':
    main()
