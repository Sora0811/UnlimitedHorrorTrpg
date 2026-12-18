#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Apply literal replacements with count checks."""
import sys, io
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\Codex\UHTRPG rulebook\work\experiment\v6\reg'

def apply(name, pairs):
    path = f'{ROOT}\\title_{name}.md'
    text = io.open(path, encoding='utf-8').read()
    for old, new, *cnt in pairs:
        want = cnt[0] if cnt else 1
        got = text.count(old)
        if got != want:
            print(f'!! {name}: expected {want} got {got} for {old[:60]!r}')
            sys.exit(1)
        text = text.replace(old, new)
    io.open(path, 'w', encoding='utf-8', newline='\n').write(text)
    print(f'ok {name}: {len(pairs)} edits')
