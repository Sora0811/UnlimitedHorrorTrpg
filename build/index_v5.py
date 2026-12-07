#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""由 Resource/left.htm 產生 md-v2 的索引（順序與網站導航一致）。"""
from __future__ import annotations

import io
import re
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "Resource"
OUT = ROOT / "md-v2"

NODE_RE = re.compile(r'd\.add\((\d+),\s*(-?\d+),\s*"([^"]*)",\s*"([^"]*)"')


def load_tree():
    html = io.open(RES / "left.htm", encoding="utf-8").read()
    nodes = {}
    order = []
    for m in NODE_RE.finditer(html):
        nid, pid, name, url = int(m.group(1)), int(m.group(2)), m.group(3), m.group(4)
        nodes[nid] = {"id": nid, "pid": pid, "name": name, "url": url, "children": []}
        order.append(nid)
    for n in nodes.values():
        if n["pid"] in nodes:
            nodes[n["pid"]]["children"].append(n["id"])
    roots = [n for n in nodes.values() if n["pid"] not in nodes]
    return nodes, roots


def walk(nid, nodes, depth, lines):
    n = nodes[nid]
    url = n["url"].strip()
    if url.startswith("資源/"):
        rel = url.rstrip("/")
        target = quote(rel + ".md")
        lines.append("  " * max(depth - 1, 0) + f"- [{n['name']}]({target})")
    for c in n["children"]:
        walk(c, nodes, depth + 1, lines)


def main():
    nodes, roots = load_tree()
    lines = ["# 無限恐怖 TRPG 2.34 資源書（整理版）", "",
             "本目錄由 `build/rebuild_resources.py` 從 `Resource/資源/**/index.html` 產生。",
             "索引順序與網站導航一致（讀 `Resource/left.htm`）。", ""]
    for r in roots:
        walk(r["id"], nodes, 1, lines)
    OUT.mkdir(exist_ok=True)
    (OUT / "INDEX.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 連結檢查
    missing = []
    for line in lines:
        m = re.search(r"\]\(([^)]+)\)", line)
        if not m:
            continue
        from urllib.parse import unquote
        p = OUT / unquote(m.group(1))
        if not p.is_file():
            missing.append(unquote(m.group(1)))
    print(f"索引寫入 {OUT/'INDEX.md'}：連結 {sum(1 for l in lines if '](' in l)}，失效 {len(missing)}")
    for x in missing[:5]:
        print("   缺:", x)
    return 0 if not missing else 1


if __name__ == "__main__":
    sys.exit(main())
