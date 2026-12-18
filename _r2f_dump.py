#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, io
sys.path.insert(0, r'D:\Codex\UHTRPG rulebook\build')
import rule_digest as R
sys.stdout.reconfigure(encoding='utf-8')

def dump(rel, pages):
    blocks = R.parse_blocks(rel)
    for n, off, text in blocks:
        if n in pages:
            print(f'[{n}] {text}')
    if 0 in pages:
        for anchor, seq, off, text in R.parse_strays(rel):
            print(f'[{anchor}+{seq}] {text}')

if __name__ == '__main__':
    rel = sys.argv[1]
    pages = set()
    for a in sys.argv[2:]:
        if ':' in a:
            s, e = a.split(':')
            pages.update(range(int(s), int(e) + 1))
        else:
            pages.add(int(a))
    dump(rel, pages)
