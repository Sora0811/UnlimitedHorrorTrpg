#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""List features and options sections of a title JSON."""
import sys, io, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
name = sys.argv[1]
p = f"data/title/title_{name}.json"
d = json.load(open(p, encoding="utf-8"))
filt = sys.argv[2] if len(sys.argv) > 2 else None
for si, sec in enumerate(d.get("sections", [])):
    if sec.get("kind") == "features":
        for fi, it in enumerate(sec.get("items", [])):
            if filt and filt not in (it.get("name") or ""):
                continue
            print(f"--- sec[{si}] item[{fi}] name={it.get('name')!r} level={it.get('level')!r} rank={it.get('rank')!r} ref={it.get('ref')!r} len={len(it.get('text') or '')}")
            print(repr(it.get("text")))
    elif sec.get("kind") == "options":
        print(f"=== options sec[{si}] title={sec.get('title')!r}")
        for oi, opt in enumerate(sec.get("options", [])):
            print(f"  option[{oi}] keys={list(opt.keys())} label={opt.get('label')!r} level={opt.get('level')!r}")
            b = opt.get("benefits")
            if b:
                print("    benefits:", json.dumps(b, ensure_ascii=False)[:2000])
