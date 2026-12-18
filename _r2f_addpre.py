#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, io
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\Codex\UHTRPG rulebook\work\experiment\v6\reg'
FILES = ['法師稱號','遊戲主播','阿薩辛刺客','烈焰術士','時之驅魔師','魔法工程師']

def cells(line):
    return [c.strip() for c in line.strip().strip('|').split('|')]

for name in FILES:
    path = f'{ROOT}\\title_{name}.md'
    lines = io.open(path, encoding='utf-8').read().splitlines()
    in5 = False
    hdr = None
    n = 0
    for i, line in enumerate(lines):
        if line.startswith('## 5.'):
            in5 = True; continue
        if in5 and line.startswith('## '):
            break
        if not in5:
            continue
        if line.startswith('| 名稱 |'):
            hdr = cells(line)
            assert '前提' not in hdr, name
            idx = hdr.index('價格') + 1
            hdr.insert(idx, '前提')
            lines[i] = '| ' + ' | '.join(hdr) + ' |'
            continue
        if hdr and line.startswith('|---'):
            c = cells(line)
            c.insert(idx, '---')
            lines[i] = '|' + '|'.join(c) + '|'
            continue
        if hdr and line.startswith('|'):
            c = cells(line)
            assert len(c) == len(hdr) - 1, (name, i, len(c), len(hdr))
            c.insert(idx, '原文無此欄')
            lines[i] = '| ' + ' | '.join(c) + ' |'
            n += 1
    io.open(path, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
    print(name, 'rows', n, 'idx', idx)
