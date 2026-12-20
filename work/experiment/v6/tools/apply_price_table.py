# -*- coding: utf-8 -*-
"""本體價格依撰寫規則價表登錄（2026-12-20 維護者指示）。

- 稱號／流派：D+1000／C+2000／B+4000／A+8000／AA+12000／S+16000
- 僅處理：§2 表「價格」欄為「原文無此欄」的標準等級列 → 填標準價
- 標準等級列原值非標準價（且不含 XP 等特殊標記）→ 改標準價，於 §2 備註記原值（原文疑誤候選）
- 其他（一次性流派頁首價、自訂軸、含 XP 的複合價）不動
"""
import glob
import io
import re

ROOT = r'D:\Codex\UHTRPG rulebook'
STD = {'D': 'D+1000', 'C': 'C+2000', 'B': 'B+4000', 'A': 'A+8000', 'AA': 'AA+12000', 'S': 'S+16000'}


def grade(lbl):
    t = lbl.strip()
    m = re.match(r'^(AA|S|A|B|C|D)\s*級?$', t)
    if m:
        return m.group(1)
    m = re.search(r'（(AA|S|A|B|C|D)）', t) or re.search(r'\((AA|S|A|B|C|D)\)', t)
    if m:
        return m.group(1)
    return None


def cells(line):
    return [c.strip() for c in line.strip().strip('|').split('|')]


def set_cells(line, arr):
    return '| ' + ' | '.join(arr) + ' |'


def process():
    changed_missing = 0
    changed_anom = []
    files_changed = 0
    for p in sorted(glob.glob(ROOT + r'\work\experiment\v6\reg\title_*.md')):
        s = io.open(p, encoding='utf-8').read()
        name = p.split('title_')[-1][:-3]
        lines = s.split('\n')
        # find §2 span（只到 2b/2c 等子節之前，只處理主階級表）
        try:
            i2 = next(i for i, l in enumerate(lines) if l.startswith('## 2.') or l.startswith('## 2 '))
        except StopIteration:
            continue
        i3 = None
        for k in range(i2 + 1, len(lines)):
            l = lines[k]
            if l.startswith('## '):
                # stop at any next section (2b/2c/3)
                i3 = k
                break
        if i3 is None:
            continue
        notes = []
        changed_missing_file = 0
        i = i2 + 1
        in_table = False
        hdr = None
        iL = iP = None
        while i < i3:
            line = lines[i]
            if line.startswith('|'):
                c = cells(line)
                joined = ' '.join(c)
                if any(h.strip() == '價格' for h in c) and any(('級' in h or '等級' in h) for h in c):
                    # header (exact 價格 header cell + 級/等級 cell)
                    hdr = c
                    iL = next(k for k, h in enumerate(c) if ('級' in h or '等級' in h))
                    iP = next(k for k, h in enumerate(c) if h.strip() == '價格')
                    in_table = True
                    i += 1
                    continue
                if in_table:
                    # separator?
                    if set(line.replace('|', '').replace(' ', '')) <= set('-:'):
                        i += 1
                        continue
                    if len(c) > max(iL, iP):
                        lvl, pr = c[iL], c[iP]
                        if '缺級' not in lvl and pr != '缺級':
                            g = grade(lvl)
                            if g:
                                if pr == '原文無此欄':
                                    c[iP] = STD[g]
                                    lines[i] = set_cells(line, c)
                                    changed_missing += 1
                                    changed_missing_file += 1
                                elif pr != STD[g] and 'XP' not in pr:
                                    old = pr
                                    c[iP] = STD[g]
                                    lines[i] = set_cells(line, c)
                                    changed_anom.append((name, lvl, old, STD[g]))
                                    notes.append(f'- 原文價格作「{old}」（{lvl}）；依撰寫規則價表登錄為 {STD[g]}，原值列原文疑誤候選。')
            else:
                in_table = False
                hdr = None
            i += 1
        new = '\n'.join(lines)
        # add notes before ## 3.
        add = []
        if changed_missing_file:
            add.append('- 原文未列本體價格之等級，依撰寫規則價表登錄（稱號／流派：D+1000／C+2000／B+4000／A+8000／AA+12000／S+16000）。')
        add += notes
        if add:
            pos = new.find('\n## 3.')
            # ensure section ends with newline
            new = new[:pos] + '\n' + '\n'.join(add) + new[pos:]
        if add or name in [x[0] for x in changed_anom]:
            pass
        if add:
            io.open(p, 'w', encoding='utf-8').write(new)
            files_changed += 1
    print('missing price cells filled:', changed_missing)
    print('anomalies normalised:', len(changed_anom))
    for a in changed_anom:
        print('  ', a)
    print('files changed:', files_changed)


if __name__ == '__main__':
    process()
