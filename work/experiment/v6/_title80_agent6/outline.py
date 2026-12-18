#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, io, os, re, glob
OUT = r'D:\Codex\UHTRPG rulebook\work\experiment\v6\_title80_agent6'
pat = re.compile(r'(技能樹|總綱|能量池|特性：|價格：|^[DCBA]{1,2}\s*級|^[DCBA]{1,2}\+[0-9]+|^[DCBA]\s*級：|流派：|路線：|分支|^[^：]{1,14}：$|（.*選.*）|可選|特殊的|特殊：|前提：|等級)')
for f in sorted(glob.glob(os.path.join(OUT, '*.txt'))):
    if os.path.basename(f) == 'outline.txt': continue
    name = os.path.basename(f)[:-4]
    lines = io.open(f, encoding='utf-8').read().split('\n')
    print('='*20, name, lines[0])
    for l in lines[1:]:
        m = re.match(r'\[p(\d+)\]\s*(.*)', l)
        if not m: continue
        t = m.group(2)
        if pat.search(t) and len(t) < 120:
            print(f'  p{m.group(1)}: {t}')
