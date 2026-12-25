# -*- coding: utf-8 -*-
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R

NAMES = ['哈迪倫暗殺術', '二天一流', '老惡棍', '華山劍派', '預言之子']
ALLOWED = {'action', 'cost', 'range', 'area', 'target', 'duration', 'text', 'effect', 'note'}
REPORT = io.open(os.path.join(ROOT, 'work', 'rules-research', '_skillfix_s3', 'verify.txt'), 'w', encoding='utf-8')


def w(s):
    REPORT.write(s + '\n')


def skills(d):
    return [s for s in d['sections'] if s.get('kind') == 'skills'][0]


def strip_ws(s):
    return re.sub(r'\s+', '', s or '')


total = {'items': 0, 'text': 0, 'effect': 0, 'atleast': 0, 'both': 0, 'neither': 0}
for n in NAMES:
    new = json.load(io.open(os.path.join(ROOT, 'data', 'title', 'title_%s.json' % n), encoding='utf-8'))
    old = json.load(io.open(os.path.join(ROOT, 'work', 'rules-research', '_skillfix_s3', 'orig', 'title_%s.json' % n), encoding='utf-8'))
    # top-level identical
    for k in new:
        if k == 'sections':
            continue
        assert new[k] == old[k], (n, k)
    src = '\n'.join(t for _, _, t in R.parse_blocks(new['source']))
    src_flat = strip_ws(src)
    ns, os_ = skills(new)['items'], skills(old)['items']
    assert len(ns) == len(os_)
    t = e = both = atleast = neither = 0
    fields_filled = set()
    problems = []
    for a, b in zip(ns, os_):
        # unchanged invariants
        for k in ('name', 'level', 'price', 'ref', 'branch'):
            assert a.get(k) == b.get(k), (n, a['name'], k, a.get(k), b.get(k))
        for k in set(a) | set(b):
            if k in ALLOWED:
                continue
            assert a.get(k) == b.get(k), (n, a['name'], k, a.get(k), b.get(k))
        if a.get('text'):
            t += 1
            fields_filled.add('text')
        if a.get('effect'):
            e += 1
            fields_filled.add('effect')
        if a.get('text') and a.get('effect'):
            both += 1
        if a.get('text') or a.get('effect'):
            atleast += 1
        else:
            neither += 1
            problems.append('no text/effect: ' + a['name'])
        for k in ALLOWED:
            if a.get(k) and a.get(k) != b.get(k):
                fields_filled.add(k)
            # verbatim check for text/effect: every non-empty line must be found in source (whitespace-insensitive)
        for k in ('text', 'effect'):
            v = a.get(k)
            if not v:
                continue
            for line in v.split('\n'):
                lf = strip_ws(line)
                if lf and lf not in src_flat:
                    problems.append('%s.%s line not in source: %r' % (a['name'], k, line[:40]))
    w('## %s | items=%d | text=%d effect=%d both=%d at-least-one=%d neither=%d' % (n, len(ns), t, e, both, atleast, neither))
    w('   filled fields: %s' % '、'.join(sorted(fields_filled)))
    for p in problems:
        w('   PROBLEM ' + p)
    total['items'] += len(ns); total['text'] += t; total['effect'] += e
    total['atleast'] += atleast; total['both'] += both; total['neither'] += neither

w('TOTAL items=%d text=%d effect=%d at-least-one=%d both=%d neither=%d' % (
    total['items'], total['text'], total['effect'], total['atleast'], total['both'], total['neither']))
REPORT.close()
print(io.open(os.path.join(ROOT, 'work', 'rules-research', '_skillfix_s3', 'verify.txt'), encoding='utf-8').read())
