# -*- coding: utf-8 -*-
import json, io, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R

# (title, feature name, source path, detail paragraph numbers in parse_blocks)
PATCHES = [
    ('十字軍路線', '騎士修行', '資源/稱號/盧恩米德加茲冒險者/劍士路線/十字軍路線', [8]),
    ('巫師路線', '汲取魔力', '資源/稱號/盧恩米德加茲冒險者/法師路線/巫師路線', [16]),
    ('時之驅魔師', '月記時', '資源/稱號/施法類/時之驅魔師', [11]),
    ('植物師', '高速拜訪', '資源/稱號/技巧類/植物師', [23, 24]),
    ('狙擊手', 'One shoot, one kill!', '資源/稱號/遠程類/狙擊手', [40, 41]),
    ('肌肉支配者', '肌肉強化', '資源/稱號/流派/黑暗流派/肌肉支配者', [8]),
]

def strip_name_prefix(t):
    # 段落開頭是原文標題（可能含換行）＋冒號；去掉標題與冒號
    for sep in ('：', ':'):
        i = t.find(sep)
        if i != -1 and i < 40:
            return t[i + 1:].lstrip()
    raise ValueError('no colon prefix: %r' % t[:60])

def main(apply):
    for title, fname, src, pnums in PATCHES:
        blocks = {n: t for n, o, t in R.parse_blocks(src)}
        parts = []
        for k, n in enumerate(pnums):
            t = blocks[n]
            if k == 0:
                t = strip_name_prefix(t)
            parts.append(t)
        full = '\n\n'.join(parts)
        jp = os.path.join(ROOT, 'data/title/title_%s.json' % title)
        raw = io.open(jp, 'rb').read()
        data = json.loads(raw.decode('utf-8'))
        hit = 0
        for sec in data.get('sections', []):
            if sec.get('kind') != 'features':
                continue
            for it in sec.get('items', []):
                if it.get('name') == fname:
                    print('=== %s / %s' % (title, fname))
                    print('OLD:', repr(it['text']))
                    print('NEW:', repr(full))
                    if apply:
                        it['text'] = full
                    hit += 1
        if hit != 1:
            raise SystemExit('expected 1 item for %s / %s, got %d' % (title, fname, hit))
        if apply:
            out = json.dumps(data, ensure_ascii=False, indent=2)
            if b'\r\n' in raw:
                out = out.replace('\n', '\r\n')
            if raw.endswith(b'\n'):
                out += '\r\n' if raw.endswith(b'\r\n') else '\n'
            io.open(jp, 'wb').write(out.encode('utf-8'))
            print('WROTE', jp)

if __name__ == '__main__':
    main('--apply' in sys.argv)
