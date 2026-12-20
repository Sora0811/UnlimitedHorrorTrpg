# -*- coding: utf-8 -*-
"""把全部 title_*.md 的 §6 收斂為「特性記錄（僅記錄，不核銷）」。

- 保留：子標題（### …）與各子表的 前綴欄（區段／路線等）＋級｜特性格｜能量池｜技能樹｜原文名稱數
- 移除：模板基礎／實際合計／差異／處置 欄位、合計／小計列、舊備註
- 重寫標準備註（只記錄、不核銷）
"""
import glob
import io
import re

ROOT = r'D:\Codex\UHTRPG rulebook'
FILES = sorted(glob.glob(ROOT + r'\work\experiment\v6\reg\title_*.md'))

NEWCOL = ['級', '特性格', '能量池', '技能樹', '原文名稱數']
NOTES = [
    '',
    '備註：',
    '- 特性格＝§3 特性正格合計（依原文標記；**僅記錄、不核銷**，不列模板、不算差異、不做超額或不足處置）。',
    '- 能量池／技能樹：1＝該級原文有（欄位或描述；池名與樹名見 §2），0＝無。**僅記錄，不計入特性格**。',
    '- 非池刻度視作能量池變體規則，不計特性；缺級照記，不補。',
    '- 原文明寫之其他加項照原文記於 §3／§7。',
    '',
]


def is_sep(line):
    s = line.replace('|', '').replace(' ', '')
    return bool(s) and set(s) <= set('-:')


def parse_cells(line):
    return [c.strip() for c in line.strip().strip('|').split('|')]


def convert():
    report = []
    for p in FILES:
        s = io.open(p, encoding='utf-8').read()
        i = s.find('## 6.')
        j = s.find('## 7.')
        if i < 0 or j < 0:
            report.append(('NO6', p))
            continue
        sec = s[i:j]
        lines = sec.split('\n')
        out = ['## 6. 特性記錄（僅記錄，不核銷）', '']
        ntab = 0
        idx = 1
        while idx < len(lines):
            line = lines[idx]
            # sub heading
            if line.startswith('### '):
                out.append(line.rstrip())
                out.append('')
                idx += 1
                continue
            if line.startswith('|') and ('特性格' in line):
                hdr = parse_cells(line)
                if '級' not in hdr:
                    idx += 1
                    continue
                li = hdr.index('級')
                prefix = hdr[:li]  # columns before 級 (區段/路線...)
                try:
                    ic = hdr.index('特性格')
                    ip = hdr.index('能量池')
                    it = hdr.index('技能樹')
                    inm = hdr.index('原文名稱數')
                except ValueError:
                    idx += 1
                    continue
                out.append('| ' + ' | '.join(prefix + NEWCOL) + ' |')
                out.append('|' + '|'.join(['---'] * (len(prefix) + len(NEWCOL))) + '|')
                idx += 1
                # separator
                if idx < len(lines) and lines[idx].startswith('|') and is_sep(lines[idx]):
                    idx += 1
                nrows = 0
                while idx < len(lines) and lines[idx].startswith('|'):
                    row = lines[idx]
                    if is_sep(row):
                        idx += 1
                        continue
                    c = parse_cells(row)
                    if len(c) <= max(li, ic, ip, it, inm):
                        idx += 1
                        continue
                    lvl = c[li]
                    if '合計' in lvl or '小計' in lvl:
                        idx += 1
                        continue
                    vals = prefix + [c[li], c[ic], c[ip], c[it], c[inm]]
                    out.append('| ' + ' | '.join(vals) + ' |')
                    nrows += 1
                    idx += 1
                ntab += 1
                out.append('')
                continue
            idx += 1
        if ntab == 0:
            report.append(('NOTAB', p))
            continue
        # 去掉尾端多餘空行，加標準備註
        while out and out[-1] == '':
            out.pop()
        out += NOTES
        newsec = '\n'.join(out) + '\n'
        s2 = s[:i] + newsec + s[j:]
        io.open(p, 'w', encoding='utf-8').write(s2)
        report.append(('OK', p, ntab))
    ok = sum(1 for r in report if r[0] == 'OK')
    bad = [r for r in report if r[0] != 'OK']
    print('converted', ok, 'files; bad', len(bad))
    for b in bad[:20]:
        print(b)
    print('tables', sum(r[2] for r in report if r[0] == 'OK'))


if __name__ == '__main__':
    convert()
