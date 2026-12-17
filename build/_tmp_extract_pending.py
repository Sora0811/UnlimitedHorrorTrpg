# -*- coding: utf-8 -*-
"""抽取已完成四步的三類（修真17＋瞳術27新＋魔導書20）的 §7 非備註列 → PENDING-RULINGS-2026-12-17.md"""
import glob
import io
import os

ROOT = r'D:\Codex\UHTRPG rulebook'
OUT = ROOT + r'\work\experiment\v6\PENDING-RULINGS-2026-12-17.md'

groups = {
    '修真（17）': sorted(glob.glob(ROOT + r'\work\experiment\v6\reg\xiuzhen_*.md')),
    '瞳術（27 新檔）': [p for p in sorted(glob.glob(ROOT + r'\work\experiment\v6\reg\doujutsu_*.md'))
                        if 'date: 2026-12-17' in io.open(p, encoding='utf-8').read()],
    '魔導書（20 本）': [p for p in sorted(glob.glob(ROOT + r'\work\experiment\v6\reg\grimoire_*.md'))
                        if 'date: 2026-12-17' in io.open(p, encoding='utf-8').read()],
}

def cells(line):
    return [c.strip() for c in line.strip().strip('|').split('|')]

lines = ['# 合併待裁定清單（先導三類）', '',
         '日期：2026-12-16/17｜範圍：修真 17＋瞳術 27 新檔＋魔導書 20＝64 份（皆已走完 R1→R2→R2f→R3）', '',
         '本檔由 §7 六欄表自動抽出（不分類、照檔列）；分類彙整見 `CONSOLIDATED-REVIEW-2026-12-17.md`。', '']
tot = {}
for g, files in groups.items():
    cat = {}
    rows_all = []
    for p in files:
        s = io.open(p, encoding='utf-8').read()
        sec = s[s.find('## 7.'):s.find('## 8.')]
        rs = [l for l in sec.split('\n') if l.startswith('|')]
        if len(rs) < 2:
            continue
        hdr = cells(rs[0])
        # 找類別欄
        ci = next((i for i, h in enumerate(hdr) if '類別' in h), None)
        name = os.path.basename(p).split('_', 1)[-1][:-3]
        for r in rs[2:]:
            c = cells(r)
            if len(c) < 6 or ci is None or ci >= len(c):
                continue
            k = c[ci]
            cat[k] = cat.get(k, 0) + 1
            if k in ('裁定', '變體待補', '原文疑誤'):
                rows_all.append((k, name, c))
    tot[g] = cat
    lines.append(f'## {g}　分布：' + '／'.join(f'{k} {v}' for k, v in cat.items()))
    lines.append('')
    for k in ('裁定', '變體待補', '原文疑誤'):
        rs = [r for r in rows_all if r[0] == k]
        lines.append(f'### {k}（{len(rs)} 列）')
        lines.append('')
        lines.append('| 檔案 | # | 段號 | 現象 | 為何無法判定 | 需要裁定 |')
        lines.append('|---|---|---|---|---|---|')
        for _, nm, c in rs:
            # 六欄： # 類別 段號 現象 為何 需要
            v = [c[i] if i < len(c) else '' for i in (0, 2, 3, 4, 5)]
            lines.append('| ' + nm + ' | ' + ' | '.join(v) + ' |')
        lines.append('')
lines.append('## 合計分布')
for g, cat in tot.items():
    lines.append(f'- {g}: ' + '／'.join(f'{k} {v}' for k, v in cat.items()))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
print('written', OUT, 'lines', len(lines))
for g, cat in tot.items():
    print(g, cat)
