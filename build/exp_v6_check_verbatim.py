#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""一次性檢查：每一段原文是否逐字（連續子字串）出現在產出內文中。"""
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent / "work" / "experiment" / "v6"
PAGES = [
    "資源_瞳術_寫輪眼",
    "資源_瞳術_六道輪迴眼",
    "資源_瞳術_生命之眼",
    "資源_瞳術_石化魔眼",
]

for name in PAGES:
    txt = (BASE / "in" / f"{name}.txt").read_text(encoding="utf-8")
    paras: dict[int, str] = {}
    cur = None
    for line in txt.split("\n"):
        m = re.match(r"^\[p(\d+)\]\s?(.*)$", line)
        if m:
            cur = int(m.group(1))
            paras[cur] = m.group(2)
        elif line.strip() and cur is not None:
            paras[cur] += "\n" + line
    body = (BASE / "out" / f"{name}.md").read_text(encoding="utf-8").split("\n## 段號對照")[0]
    flat = re.sub(r"(?m)^#+\s", "", body).replace("\n", "")
    bad, peeled = [], []
    for p, t in sorted(paras.items()):
        raw = t.replace("\n", "")
        if raw in flat:
            continue
        # 升標題時僅移除尾端或中間那一個分隔冒號（可計數）
        if len(raw) > 1 and raw[-1] in "：:" and raw[:-1] in flat:
            peeled.append(p)
            continue
        hit = False
        for i, ch in enumerate(raw):
            if ch in "：:" and (raw[:i] + raw[i + 1:]) in flat:
                peeled.append(p)
                hit = True
                break
        if hit:
            continue
        bad.append(p)
    print(f"{name.split('_')[-1]:8s} 逐字命中 {len(paras) - len(bad) - len(peeled)}/{len(paras)}"
          f"　僅切分隔冒號 {peeled}　未命中 {bad if bad else '無'}")
    assert not bad, f"{name}: 有段落不是逐字切片"
