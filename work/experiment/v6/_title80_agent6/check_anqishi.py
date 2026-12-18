# -*- coding: utf-8 -*-
import io, re, sys
sys.path.insert(0, r'D:\Codex\UHTRPG rulebook\build')
from rule_digest import parse_blocks
REG = r'D:\Codex\UHTRPG rulebook\work\experiment\v6\reg\title_暗器使.md'
rel = '資源/稱號/戰士類/暗器使'
reg = io.open(REG, encoding='utf-8').read()
reg_n = re.sub(r'\s+', ' ', reg)
blocks = parse_blocks(rel)
paras = {n: re.sub(r'\s+', ' ', t).strip() for n, _, t in blocks}
# check every paragraph content of skill trees appears in REG
missing = []
for n in range(47, 427):
    t = paras[n]
    # strip leading label up to first colon
    val = re.sub(r'^[^：]{1,8}：', '', t).strip()
    if val and val not in reg_n:
        missing.append((n, t[:50]))
print('missing skill-tree paragraph contents:', len(missing))
for x in missing[:20]:
    print('  ', x)
# check feature detail ranges manually
checks = [
    ('例無虛發', [20]),
    ('投擲武器製造', [21]),
    ('暗器精通', [22, 23]),
    ('精準投擲', [24]),
    ('提升-暗器精通', [30]),
    ('巨形投擲', [31, 32, 33, 34, 35, 36]),
    ('霧夜的殺人鬼', [43, 44]),
    ('投擲訓練', [45]),
    ('飛行道具增強', [46]),
]
for name, ps in checks:
    joined = ' '.join(paras[p] for p in ps)
    print(name, 'OK' if name in joined else 'MISSING')
print('source blocks', len(blocks), 'strays', end=' ')
from rule_digest import parse_strays
print(len(parse_strays(rel)))
