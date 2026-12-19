# -*- coding: utf-8 -*-
"""全部六欄 REG 的非備註 §7 列 → PENDING-RULINGS-2026-12-18.md"""
import glob
import io
import os
from collections import defaultdict

ROOT = r'D:\Codex\UHTRPG rulebook'
OUT = ROOT + r'\work\experiment\v6\PENDING-RULINGS-2026-12-18.md'
pref_name = {'title': '稱號', 'xiuzhen': '修真', 'doujutsu': '瞳術', 'grimoire': '魔導書', 'bloodline': '血統'}
cat_key = ['裁定', '變體待補', '原文疑誤']
lines = ['# 合併待處理清單（2026-12-18）', '',
         '全部六欄 REG（稱號 88、修真 17、瞳術 30、魔導書 21、血統 7）的 §7 非備註列，按類型×類別列出。',
         '「備註」列不列；原文各檔 §7 為準。', '']
grand = defaultdict(int)
for pre in ('title', 'xiuzhen', 'doujutsu', 'grimoire', 'bloodline'):
    files = sorted(glob.glob(ROOT + rf'\work\experiment\v6\reg\{pre}_*.md'))
    rows = {k: [] for k in cat_key}
    counts = defaultdict(int)
    for p in files:
        s = io.open(p, encoding='utf-8').read()
        sec = s[s.find('## 7.'):s.find('## 8.')]
        if '## 7.' not in s:
            continue
        hdr = [l for l in sec.split('\n') if l.startswith('|')]
        if not hdr:
            continue
        hc = [x.strip() for x in hdr[0].strip('|').split('|')]
        if len(hc) != 6 or '類別' not in hc[1]:
            continue
        nm = os.path.basename(p)[len(pre) + 1:-3]
        for r in hdr[2:]:
            c = [x.strip() for x in r.strip('|').split('|')]
            if len(c) < 6 or not c[0].isdigit():
                continue
            k = c[1]
            counts[k] += 1
            grand[k] += 1
            if k in rows:
                rows[k].append((nm, c))
    lines.append(f'## {pref_name[pre]}：裁定 {counts["裁定"]}／原文疑誤 {counts["原文疑誤"]}／變體待補 {counts["變體待補"]}／備註 {counts["備註"]}')
    lines.append('')
    for k in cat_key:
        lines.append(f'### {pref_name[pre]}・{k}（{len(rows[k])}）')
        lines.append('')
        lines.append('| 檔 | # | 段號 | 現象 | 為何無法判定 | 需要裁定 |')
        lines.append('|---|---|---|---|---|---|')
        for nm, c in rows[k]:
            v = [c[0], c[2], c[3], c[4], c[5]]
            v = [x.replace('|', '／') for x in v]
            lines.append('| ' + nm + ' | ' + ' | '.join(v) + ' |')
        lines.append('')
lines.append('## 合計：' + '／'.join(f'{k} {grand[k]}' for k in ('裁定', '原文疑誤', '變體待補')))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
print('written', OUT, dict(grand))
