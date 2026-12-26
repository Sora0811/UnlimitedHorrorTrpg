#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dump parse_blocks for a title source path, optionally a range of p numbers."""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, "build")
import rule_digest

rel = sys.argv[1]
lo = int(sys.argv[2]) if len(sys.argv) > 2 else 0
hi = int(sys.argv[3]) if len(sys.argv) > 3 else 10**9
blocks = rule_digest.parse_blocks(rel)
print(f"== {rel} | {len(blocks)} blocks ==")
for no, off, text in blocks:
    if lo <= no <= hi:
        print(f"[p{no}] ({len(text)}) {text}")
