# -*- coding: utf-8 -*-
"""S2 自檢：補齊數量、原文保留、非技能區塊不變、玩家向用語檢查。"""
import io
import json
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'build'))
sys.path.insert(0, HERE)
import rule_digest as R  # noqa: E402
import extract as E  # noqa: E402

NAMES = E.NAMES
IDENT = ('name', 'level', 'price', 'ref', 'branch')
BAD_WORDS = ['§7', '待裁定', '原文疑誤', '原文有誤', 'QA ']


def git_head(path):
    p = subprocess.run(['git', 'show', 'HEAD:' + path], cwd=ROOT,
                       capture_output=True)
    return json.loads(p.stdout.decode('utf-8'))


def non_empty(v):
    return bool(v and str(v).strip())


lines = []
all_ok = True
for title in NAMES:
    rel = 'data/title/title_%s.json' % title
    path = os.path.join(ROOT, rel)
    cur = json.load(io.open(path, encoding='utf-8'))
    orig = git_head(rel)
    blocks = R.parse_blocks(cur['source'])
    skills_secs = [s for s in cur['sections'] if s.get('kind') == 'skills']
    items = [it for s in skills_secs for it in s['items']]
    orig_items = [it for s in orig['sections'] if s.get('kind') == 'skills'
                  for it in s['items']]
    segs = E.parse_segments(blocks, items)

    # 1) identity fields unchanged
    ident_ok = len(items) == len(orig_items)
    for a, b in zip(items, orig_items):
        for k in IDENT:
            if a.get(k) != b.get(k):
                ident_ok = False
                lines.append('  IDENT-DIFF %s %s %s: %r -> %r' % (
                    title, a.get('name'), k, b.get(k), a.get(k)))
    # 2) non-skills sections unchanged
    other_ok = [s for s in cur['sections'] if s.get('kind') != 'skills'] == \
               [s for s in orig['sections'] if s.get('kind') != 'skills']
    # 3) stats
    before_both = 0
    text_n = effect_n = both_n = still_missing = 0
    missing_names = []
    for it, oit in zip(items, orig_items):
        if not non_empty(oit.get('text')) and not non_empty(oit.get('effect')):
            before_both += 1
        if non_empty(it.get('text')):
            text_n += 1
        if non_empty(it.get('effect')):
            effect_n += 1
        if non_empty(it.get('text')) or non_empty(it.get('effect')):
            both_n += 1
        else:
            still_missing += 1
            missing_names.append(it['name'])

    # 4) original-text preservation per block
    lost = []
    for seg in segs:
        if seg is None:
            lost.append('(<skill not located>)')
            continue
        it, rest = seg
        pool = '\n'.join(str(it.get(k) or '') for k in
                         ('action', 'cost', 'range', 'area', 'target',
                          'duration', 'text', 'effect', 'note'))
        for idx, raw in rest:
            text = raw.strip()
            if idx == '__inline__':
                if text not in pool:
                    lost.append((it['name'], 'inline', text[:40]))
                continue
            if text.startswith('――'):
                if text not in (it.get('effect') or ''):
                    lost.append((it['name'], '――', text[:40]))
                continue
            label, val = E.split_label(text)
            if label == '價格':
                continue
            if label in E.SIMPLE_MAP:
                fld = E.SIMPLE_MAP[label]
                if val not in (it.get(fld) or ''):
                    lost.append((it['name'], fld, text[:40]))
            elif label in E.EFFECT_LABELS:
                if text not in (it.get('effect') or ''):
                    lost.append((it['name'], label, text[:40]))
            elif label is not None:
                line = '%s：%s' % (label, val)
                if line not in (it.get('note') or ''):
                    lost.append((it['name'], 'note:' + label, text[:40]))
            else:
                if text not in pool:
                    lost.append((it['name'], 'cont', text[:40]))
    # 5) player-facing check
    bad_hits = []
    for it in items:
        for k in ('text', 'effect', 'note'):
            v = it.get(k) or ''
            for w in BAD_WORDS:
                if w in v:
                    bad_hits.append((it['name'], k, w))
    ok = ident_ok and other_ok and not lost and not bad_hits and still_missing == 0
    all_ok = all_ok and ok
    lines.append('%-8s items=%2d 原text/effect皆null=%2d | text有值=%2d effect有值=%2d '
                 '至少一項有值=%2d 仍缺=%d | ident_ok=%s other_ok=%s lost=%d bad=%d => %s'
                 % (title, len(items), before_both, text_n, effect_n, both_n,
                    still_missing, ident_ok, other_ok, len(lost), len(bad_hits),
                    'OK' if ok else 'FAIL'))
    for x in lost[:10]:
        lines.append('    LOST %r' % (x,))
    for x in bad_hits[:10]:
        lines.append('    BAD %r' % (x,))
    if missing_names:
        lines.append('    MISSING %r' % (missing_names,))

lines.append('ALL_OK=%s' % all_ok)
out = '\n'.join(lines)
io.open(os.path.join(HERE, 'verify.txt'), 'w', encoding='utf-8').write(out)
print(out)
