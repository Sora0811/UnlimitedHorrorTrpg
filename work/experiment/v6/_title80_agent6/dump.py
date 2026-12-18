#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, io, os
sys.path.insert(0, r'D:\Codex\UHTRPG rulebook\build')
from rule_digest import parse_blocks, parse_strays

ROOT = r'D:\Codex\UHTRPG rulebook\Resource'
OUT = r'D:\Codex\UHTRPG rulebook\work\experiment\v6\_title80_agent6'

FILES = {
 '暗器使': r'資源\稱號\戰士類\暗器使',
 '魔法職人': r'資源\稱號\施法類\魔法職人',
 '藥師': r'資源\稱號\流派\心智流派\藥師',
 '福音傳道者': r'資源\稱號\光明類\福音傳道者',
 '人狩': r'資源\稱號\黑暗類\人狩',
 '魔弓術': r'資源\稱號\流派\遠程流派\魔弓術',
 '魔法殺手': r'資源\稱號\刺客類\魔法殺手',
 '符咒術': r'資源\稱號\流派\心智流派\符咒術',
 '紋章劍術': r'資源\稱號\施法類\紋章劍術',
 '島田忍術': r'資源\稱號\戰士類\島田忍術',
 '人偶使': r'資源\稱號\施法類\人偶使',
 '肌肉支配者': r'資源\稱號\流派\黑暗流派\肌肉支配者',
 '馴獸師': r'資源\稱號\技巧類\馴獸師',
 '業務員': r'資源\稱號\技巧類\業務員',
 '你是那樣拉風的男人': r'資源\稱號\技巧類\你是那樣拉風的男人',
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
