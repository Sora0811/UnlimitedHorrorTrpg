# -*- coding: utf-8 -*-
import io, json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R

NAMES = ['武僧路線', '戰場廚師', '京都神鳴流', '心靈塑師', '次元支配者']
out = []
for n in NAMES:
    d = json.load(io.open(os.path.join(ROOT, 'data', 'title', 'title_%s.json' % n), encoding='utf-8'))
    out.append('=' * 20 + ' ' + n + ' source=' + d['source'])
    b = R.parse_blocks(d['source'])
    # page anchor scan
    raw = io.open(os.path.join(ROOT, 'Resource', d['source'], 'index.html'), 'rb').read().decode('utf-8', 'replace')
    ids = re.findall(r'(?:id|name)\s*=\s*["\']([^"\']*p\d+[^"\']*)["\']', raw, flags=re.I)
    out.append('anchors sample: %r' % ids[:20])
    for i, off, t in b:
        out.append('%03d|%s' % (i, t.replace('\n', '\\n')))
    out.append('')
io.open(os.path.join(os.path.dirname(__file__), 'blocks.txt'), 'w', encoding='utf-8').write('\n'.join(out))
print('written', len(out))
