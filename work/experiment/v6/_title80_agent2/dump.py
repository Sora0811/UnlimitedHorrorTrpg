#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, io, os
sys.path.insert(0, r'D:\Codex\UHTRPG rulebook\build')
from rule_digest import parse_blocks, parse_strays

ROOT = r'D:\Codex\UHTRPG rulebook\Resource'
OUT = r'D:\Codex\UHTRPG rulebook\work\experiment\v6\_title80_agent2'

FILES = {
 '術士': r'資源\稱號\黑暗類\術士',
 '皇家護衛': r'資源\稱號\戰士類\皇家護衛',
 '天霧辰明流': r'資源\稱號\戰士類\天霧辰明流',
 '火藥聖者': r'資源\稱號\遠程類\火藥聖者',
 '狙擊手': r'資源\稱號\遠程類\狙擊手',
 '巫女_神祝': r'資源\稱號\施法類\巫女_神祝',
 '狩魔獵人': r'資源\稱號\施法類\狩魔獵人',
 '結界師': r'資源\稱號\施法類\結界師',
 '人民英雄': r'資源\稱號\技巧類\人民英雄',
 '俠客': r'資源\稱號\刺客類\俠客',
 '刺客路線': r'資源\稱號\盧恩米德加茲冒險者\盜賊路線\刺客路線',
 '獵人': r'資源\稱號\戰士類\獵人',
 '欺詐師': r'資源\稱號\技巧類\欺詐師',
 '幻獸騎士': r'資源\稱號\戰士類\幻獸騎士',
}

for name, rel in FILES.items():
    blocks = parse_blocks(rel)
    strays = parse_strays(rel)
    lines = []
    lines.append(f'== {rel} | {len(blocks)} blocks / strays {len(strays)} ==')
    for no, off, body in blocks:
        lines.append(f'[p{no}] {body}')
    for s in strays:
        anchor, seq, pos, text = s[0], s[1], s[2], s[3]
        lines.append(f'[p{anchor}+{seq}] {text}')
    out = os.path.join(OUT, name + '.txt')
    with io.open(out, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print(name, len(blocks), len(strays))
