#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""魔導書頁欄位普查：全部 21 本（不含總綱），統計欄位標籤。

用法：python build/grimoire_field_survey.py
輸出：work/experiment/v6/SURVEY-GRIMOIRE-FIELDS.md / .json
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
import rule_digest as R  # noqa: E402

GZ = ROOT / "Resource" / "資源" / "魔導書"
# 總綱已知欄位
TEMPLATE = ["能量池", "技能樹", "特性", "描述", "基本加成", "法術記錄", "物品本質", "認主", "施法者", "獨佔",
            "魔術甲冑", "提升-魔術甲冑", "書魔使", "鬼械神", "價格", "名稱", "作者", "相關專業", "本質"]
# 法術欄位（技能）
SPELL = ["關鍵詞", "關鍵字", "專業", "威力值", "威力", "價格", "動作", "消耗", "能耗", "成份", "成分",
         "射程", "目標", "範圍", "持續", "描述", "效果", "增幅", "進化", "研發", "升級"]
FIELD = re.compile(r"^([\u4e00-\u9fffA-Za-z\-]{1,10})\s*[：:]")
LV = re.compile(r"^[DCBAS]{1,2}\s*級")


def main():
    dirs = sorted(d for d in GZ.iterdir() if d.is_dir())
    overall = Counter()
    level_fields = Counter()
    head_fields = Counter()
    spell_fields = Counter()
    per = {}
    for d in dirs:
        rel = str(d.relative_to(ROOT / "Resource")).replace("\\", "/")
        paras = [re.sub(r"\s+", " ", t).strip() for _, _, t in R.parse_blocks(rel) if t.strip()]
        seen_all, seen_head, seen_level, seen_spell = set(), set(), set(), set()
        zone = "head"
        for t in paras:
            if LV.match(t):
                zone = "level"
            m = FIELD.match(t)
            if m:
                f = m.group(1)
                seen_all.add(f)
                if zone == "head":
                    seen_head.add(f)
                else:
                    seen_level.add(f)
                if f in SPELL:
                    seen_spell.add(f)
        for f in seen_all:
            overall[f] += 1
        for f in seen_head:
            head_fields[f] += 1
        for f in seen_level:
            level_fields[f] += 1
        for f in seen_spell:
            spell_fields[f] += 1
        per[d.name] = {"chars": sum(len(t) for t in paras), "n": len(paras),
                       "fields": sorted(seen_all), "spell_fields": sorted(seen_spell)}

    total = len(dirs)
    lines = ["# 魔導書欄位普查", "",
             f"- 抽樣：全部 {total} 本魔導書頁（不含總綱）", "",
             "## 一、欄位標籤出現率（任何位置）", "",
             "| 欄位 | 頁數 | 出現率 |", "|---|---:|---:|"]
    for f, c in overall.most_common():
        lines.append(f"| {f} | {c} | {c/total:.0%} |")

    lines += ["", "## 二、頁首 vs 等級區塊", "",
              "| 欄位 | 頁首 | 等級區塊 |", "|---|---:|---:|"]
    for f in sorted(set(head_fields) | set(level_fields), key=lambda x: -(head_fields[x] + level_fields[x])):
        if head_fields[f] or level_fields[f]:
            lines.append(f"| {f} | {head_fields[f]} | {level_fields[f]} |")

    lines += ["", "## 三、法術欄位（技能條目）", "",
              "| 欄位 | 頁數 |", "|---|---:|"]
    for f, c in spell_fields.most_common():
        lines.append(f"| {f} | {c} |")

    lines += ["", "## 四、總綱模板欄位對照", "",
              "| 總綱欄位 | 頁數 | 判讀 |", "|---|---:|---|"]
    for f in TEMPLATE:
        c = overall.get(f, 0)
        lines.append(f"| {f} | {c} | {'普遍' if c/total>=0.5 else '少見' if c else '未見'} |")

    lines += ["", "## 五、樣本明細", "",
              "| 書 | 段數 | 字數 |", "|---|---:|---:|"]
    for name, info in per.items():
        lines.append(f"| {name} | {info['n']} | {info['chars']} |")

    out = ROOT / "work" / "experiment" / "v6" / "SURVEY-GRIMOIRE-FIELDS.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out.with_suffix(".json")).write_text(json.dumps(per, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"books={total} fields={len(overall)} → {out.name}")
    for f, c in overall.most_common(30):
        print(f"  {f:10} {c:3}/{total}")


if __name__ == "__main__":
    main()
