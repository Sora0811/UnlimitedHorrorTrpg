#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, re, io
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\Codex\UHTRPG rulebook\work\experiment\v6\reg'

FILES = ['獵人稱號','遊戲主播','拔刀師','阿薩辛刺客','烈焰術士','時之驅魔師','夢境殺手_不死屠夫','槍械師','魔法工程師']

def load(name):
    return io.open(f'{ROOT}\\title_{name}.md', encoding='utf-8').read().splitlines()

def strip_cells(line):
    return [c.strip() for c in line.strip().strip('|').split('|')]

def scan(name, apply=False):
    lines = load(name)
    in5 = False
    hdr = None
    count = 0
    details = []
    for i, line in enumerate(lines):
        if line.startswith('## 5.'):
            in5 = True; continue
        if in5 and line.startswith('## '):
            break
        if not in5:
            continue
        if line.startswith('| 名稱 |'):
            hdr = strip_cells(line)
            continue
        if hdr and line.startswith('|') and not line.startswith('|---'):
            cells = strip_cells(line)
            if '效果' not in hdr or len(cells) != len(hdr):
                continue
            idx = hdr.index('效果')
            skill = cells[0]
            eff = cells[idx]
            # candidate: ends with skill name with optional whitespace between
            tail = eff[-len(skill):] if len(eff) >= len(skill) else ''
            if tail == skill and len(eff) > len(skill) and eff[-len(skill)-1] in ' 。！？；.”」）) ':
                # require whitespace or punctuation before name
                sep = eff[-len(skill)-1]
                if sep == ' ':
                    count += 1
                    details.append((i+1, skill, eff[-(len(skill)+20):]))
                    if apply:
                        cells[idx] = eff[:-(len(skill)+1)].rstrip()
                        lines[i] = '| ' + ' | '.join(cells) + ' |'
    return count, details, lines

if __name__ == '__main__':
    apply = '--apply' in sys.argv
    total = 0
    for n in FILES:
        c, d, lines = scan(n, apply)
        total += c
        print(n, c)
        for x in d:
            print('   ', x)
        if apply and c:
            io.open(f'{ROOT}\\title_{n}.md', 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
    print('TOTAL', total)
