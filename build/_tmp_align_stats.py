# -*- coding: utf-8 -*-
"""40 份稱號 REG 的 §2 欄位填入率（任何列有實值即算 1）。"""
import io
import re
from collections import Counter

ROOT = r'D:\Codex\UHTRPG rulebook'
mf = io.open(ROOT + r'\work\experiment\v6\BATCH-TITLE-40.md', encoding='utf-8').read()
names = [m.group(1) for m in re.finditer(r'^- (.+?)｜', mf, re.M)]
EMPTY = {'原文無此欄', '無', '缺級', '—', '-', '', '原文無此欄（無）', '（無）'}
cols = ['價格', '能量池', '技能樹', '特性', '特殊', '描述']
filled = Counter()
bym = []
for n in names:
    p = ROOT + rf'\work\experiment\v6\reg\title_{n}.md'
    s = io.open(p, encoding='utf-8').read()
    sec = s[s.find('## 2.'):s.find('## 3.')]
    lines = [l for l in sec.split('\n') if l.startswith('|')]
    if not lines:
        continue
    hdr = [c.strip() for c in lines[0].strip('|').split('|')]
    rows = lines[2:]
    got = {}
    for c in cols:
        idx = next((i for i, h in enumerate(hdr) if c in h), None)
        if idx is None:
            got[c] = None
            continue
        has = False
        for r in rows:
            cells = [x.strip() for x in r.strip('|').split('|')]
            if idx < len(cells) and cells[idx] not in EMPTY:
                has = True
                break
        got[c] = has
    for c, v in got.items():
        if v:
            filled[c] += 1
    bym.append((n, got))
print('files', len(bym))
for c in cols:
    print(c, filled[c])
# 群組：有§0 / 有§2b / 一次性（type 流派）
groups = {'有§0': [], '有§2b': [], '一次性流派': [], '其他': []}
for n in names:
    s = io.open(ROOT + rf'\work\experiment\v6\reg\title_{n}.md', encoding='utf-8').read()
    if '## 0.' in s:
        groups['有§0'].append(n)
    if '## 2b' in s:
        groups['有§2b'].append(n)
    if re.search(r'- type: 流派', s):
        groups['一次性流派'].append(n)
    if n not in groups['有§0'] and n not in groups['有§2b'] and n not in groups['一次性流派']:
        groups['其他'].append(n)
for g, xs in groups.items():
    print(g, len(xs), xs[:40])
