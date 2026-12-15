#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""批次驗收 reg/*.md：§節齊備性、段號覆蓋、格數、未解數。

用法：python build/reg_batch.py [目錄]
"""
from __future__ import annotations

import re
from pathlib import Path

REQUIRED = {
    "grimoire": "1234567",
    "title": "123567",
    "spell": "1357",
    "technique": "1357",
    "bloodline": "123467",
    "item": "1367",
    "specialty": "1367",
    "vehicle": "1367",
}
SEC = re.compile(r"^##\s*(\d)\.")


def analyze(path: Path):
    text = path.read_text(encoding="utf-8")
    secs = {}
    cur = None
    for line in text.split("\n"):
        m = SEC.match(line.strip())
        if m:
            cur = m.group(1)
            secs[cur] = []
        elif cur:
            secs[cur].append(line)

    pref = path.stem.split("_")[0]
    need = REQUIRED.get(pref, "12")
    missing = [s for s in need if s not in secs or not "".join(secs[s]).strip()]

    # 只算「原文段號」：排除「撰寫規則 pN／總綱 pN」的引用
    clean = re.sub(r"(撰寫規則|總綱)\s*p\d+(\s*[–\-~～]\s*p?\d+)?", "", text)
    clean = clean.replace("§", "p")
    nums = set()
    for a, b in re.findall(r"p(\d+)\s*[–\-~～]\s*p?(\d+)", clean):
        a, b = int(a), int(b)
        if a <= b and b - a < 3000:
            nums.update(range(a, b + 1))
    for n in re.findall(r"p(\d+)", clean):
        nums.add(int(n))

    m7 = re.search(r"## 7\..*?(?=\n## |\Z)", text, re.S)
    lines7 = [l for l in (m7.group(0).split("\n") if m7 else []) if l.strip().startswith(("|", "-"))]
    lines7 = [l for l in lines7 if "---" not in l and "#" not in l]
    unresolved = max(len(lines7) - (1 if m7 else 0), 0)

    weight = 0
    m3 = re.search(r"## 3\..*?(?=\n## |\Z)", text, re.S)
    if m3:
        W = {"雙特性": 2, "三特性": 3, "四特性": 4, "八特性": 8,
             "雙負特性": 0, "負特性": 0, "正負特性": 1, "三正一負特性": 3}
        for row in [l for l in m3.group(0).split("\n") if l.strip().startswith("|")]:
            cells = [c.strip() for c in row.strip().strip("|").split("|")]
            if len(cells) < 3:
                continue
            mark = cells[2]
            hit = next((v for k, v in W.items() if k in mark), 1)
            weight += hit

    return {
        "file": path.name, "type": pref, "sections": "".join(sorted(secs)),
        "missing": "".join(missing) or "-",
        "para_max": max(nums) if nums else 0, "para_n": len(nums),
        "slots": weight, "unresolved": max(unresolved, 0),
    }


def main():
    root = Path("work/experiment/v6/reg")
    rows = [analyze(p) for p in sorted(root.glob("*.md")) if p.name != "README.md"]
    print(f"{'檔案':38} {'型':10} {'節':8} {'缺節':5} {'段上限':>6} {'引用':>5} {'正格':>4} {'未解':>4}")
    for r in rows:
        print(f"{r['file'][:36]:38} {r['type']:10} {r['sections']:8} {r['missing']:5} "
              f"{r['para_max']:6} {r['para_n']:5} {r['slots']:4} {r['unresolved']:4}")


if __name__ == "__main__":
    main()
