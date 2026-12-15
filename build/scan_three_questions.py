#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""三個結構問題的實地掃描（稱號全 172 頁）：
Q1 技能樹裡的 物品／被動
Q2 技能樹是否逐級分組
Q3 特性給的物品出現在哪裡
"""
from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
import rule_digest as R  # noqa: E402

LV = re.compile(r"^[DCBAS]{1,2}\s*級")
ITEM = re.compile(r"^(武器基本屬性|武器特殊屬性|盔甲基本屬性|盔甲特殊屬性|盾牌基本屬性|分類|體積)[：:]")
PASSIVE = re.compile(r"被動|常駐|不需動作|無需動作")


def main():
    root = ROOT / "Resource" / "資源" / "稱號"
    dirs = [p.parent for p in root.rglob("index.html") if p.parent != root]

    q1_items, q1_passive = Counter(), Counter()
    q2_flat, q2_grouped, q2_none = Counter(), Counter(), Counter()
    q3_trait_items = Counter()
    ex = {"item": [], "passive": [], "flat": [], "trait_item": []}

    for d in dirs:
        rel = str(d.relative_to(ROOT / "Resource")).replace("\\", "/")
        try:
            paras = [re.sub(r"\s+", " ", t).strip() for _, _, t in R.parse_blocks(rel) if t.strip()]
        except Exception:  # noqa: BLE001
            continue
        # locate skill tree section
        tree_i = None
        for i, t in enumerate(paras):
            if re.match(r"^技能樹\s*[：:]?\s*$", t):
                tree_i = i
                break
        # 特性 section (before tree) 或全頁
        body = paras
        if tree_i is not None:
            tree = paras[tree_i + 1:]
            # Q2: tree 內是否逐級分組
            lv_in_tree = [t for t in tree if LV.match(t)]
            has_named_lv = any(LV.match(t) and re.match(r"^[DCBAS]{1,2}\s*級.+", t) for t in tree)
            lv_names = [t for t in tree if LV.match(t) and len(t) <= 24]
            if lv_in_tree:
                q2_grouped[d.name] += 1
            else:
                q2_flat[d.name] += 1
                if len(ex["flat"]) < 6:
                    ex["flat"].append((d.name, " | ".join(tree[:4])[:90]))
            # Q1: item specs inside tree
            if any(ITEM.match(t) for t in tree):
                q1_items[d.name] += 1
                for t in tree:
                    if ITEM.match(t) and len(ex["item"]) < 8:
                        ex["item"].append((d.name, t[:70]))
                        break
            if any(PASSIVE.search(t) for t in tree):
                q1_passive[d.name] += 1
                for t in tree:
                    if PASSIVE.search(t) and len(ex["passive"]) < 8:
                        ex["passive"].append((d.name, t[:70]))
                        break
        else:
            q2_none[d.name] += 1

        # Q3: trait mentions giving item (特性 list line has 武器/盔甲/裝備 names) — 粗略：全頁遇到「斬魄刀」「死霸裝」等以特性名 + 物品規格段
        full = " ".join(paras)
        if re.search(r"武器基本屬性|盔甲基本屬性", full) and tree_i is not None:
            before = paras[:tree_i]
            if any(ITEM.match(t) for t in before):
                q3_trait_items[d.name] += 1
                if len(ex["trait_item"]) < 8:
                    ex["trait_item"].append(d.name)

    n = len(dirs)
    print(f"稱號頁 {n}")
    print(f"\nQ1 技能樹含物品規格：{sum(q1_items.values())} 頁；含被動描述：{sum(q1_passive.values())} 頁")
    for k, v in q1_items.most_common(10):
        print("  item:", k)
    for k, v in q1_passive.most_common(10):
        print("  passive:", k)
    print("\nQ2 樹內逐級分組:", sum(q2_grouped.values()), "｜樹內無級別行:", sum(q2_flat.values()), "｜無技能樹標題:", sum(q2_none.values()))
    print("  flat 例:", ex["flat"][:4])
    print("\nQ3 特性區(樹前)出現物品規格:", sum(q3_trait_items.values()), ex["trait_item"][:6])
    print("\n例 Q1 item:", ex["item"][:6])
    print("例 Q1 passive:", ex["passive"][:6])


if __name__ == "__main__":
    main()
