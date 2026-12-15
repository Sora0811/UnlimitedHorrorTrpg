#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""血統／改造／瞳術 欄位普查（固定種子抽樣）。

用法：python build/type_field_survey.py 血統 [30]
輸出：work/experiment/v6/SURVEY-<類型>-FIELDS.md / .json
"""
from __future__ import annotations

import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
import rule_digest as R  # noqa: E402

TEMPLATE = {
    "血統": ["名稱", "本質", "前提", "價格", "總描述", "等級", "屬性", "能量池", "技能樹", "特性", "特殊", "描述"],
    "改造": ["名稱", "本質", "前提", "價格", "總描述", "等級", "屬性", "能量池", "技能樹", "特性", "特殊", "描述"],
    "瞳術": ["名稱", "本質", "價格", "前提", "總描述", "等級", "能量池", "技能樹", "特性", "特殊", "描述"],
}
FIELD = re.compile(r"^([\u4e00-\u9fffA-Za-z\-]{1,10})\s*[：:]")
LV = re.compile(r"^([DCBAS]{1,2})\s*級\s*(.*)$")


def main():
    typ = sys.argv[1]
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    root = ROOT / "Resource" / "資源" / typ
    allp = [p.parent for p in root.rglob("index.html") if p.parent != root]
    random.seed(20261215)
    sample = random.sample(allp, min(n, len(allp)))

    overall, head, level, skill = Counter(), Counter(), Counter(), Counter()
    level_forms = Counter()
    with_lvname = 0
    pages = {}
    for d in sample:
        rel = str(d.relative_to(ROOT / "Resource")).replace("\\", "/")
        paras = [re.sub(r"\s+", " ", t).strip() for _, _, t in R.parse_blocks(rel) if t.strip()]
        zone = "head"
        s_all, s_head, s_lvl = set(), set(), set()
        for t in paras:
            m = LV.match(t)
            if m:
                zone = "level"
                level_forms["大寫" if m.group(1).isupper() else "小寫"] += 1
                if m.group(2).strip() and not m.group(2).strip().startswith("："):
                    with_lvname += 1
            fm = FIELD.match(t)
            if fm:
                f = fm.group(1)
                s_all.add(f)
                (s_head if zone == "head" else s_lvl).add(f)
        for f in s_all:
            overall[f] += 1
        for f in s_head:
            head[f] += 1
        for f in s_lvl:
            level[f] += 1
        pages[d.name] = {"n": len(paras), "fields": sorted(s_all)}

    total = len(sample)
    lines = [f"# {typ}欄位普查", "",
             f"- 抽樣：{total} 份（全部 {len(allp)} 份，固定種子 20261215 隨機）", "",
             "## 一、欄位標籤出現率（任何位置）", "", "| 欄位 | 頁數 | 出現率 |", "|---|---:|---:|"]
    for f, c in overall.most_common(40):
        lines.append(f"| {f} | {c} | {c/total:.0%} |")

    lines += ["", "## 二、頁首 vs 等級區塊", "", "| 欄位 | 頁首 | 等級區塊 |", "|---|---:|---:|"]
    for f in sorted(set(head) | set(level), key=lambda x: -(head[x] + level[x]))[:30]:
        lines.append(f"| {f} | {head[f]} | {level[f]} |")

    lines += ["", "## 三、模板欄位對照", "",
              "| 模板欄位 | 頁數 | 判讀 |", "|---|---:|---|"]
    for f in TEMPLATE[typ]:
        c = overall.get(f, 0)
        lines.append(f"| {f} | {c} | {'普遍' if c/total >= 0.5 else '少見' if c else '未見'} |")

    extra = [f for f in overall if f not in TEMPLATE[typ]]
    lines += ["", "## 四、模板外的欄位（前 20）", "", "| 欄位 | 頁數 |", "|---|---:|"]
    for f in sorted(extra, key=lambda x: -overall[x])[:20]:
        lines.append(f"| {f} | {overall[f]} |")

    lines += ["", "## 五、級別行格式", "",
              f"- 有大寫級別的頁：{level_forms.get('大寫', 0)} 行；小寫：{level_forms.get('小寫', 0)} 行",
              f"- 級名後接自訂名稱：{with_lvname} 次", ""]

    out = ROOT / "work" / "experiment" / "v6" / f"SURVEY-{typ}-FIELDS.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    out.with_suffix(".json").write_text(json.dumps({"total": total, "fields": overall, "pages": pages},
                                                   ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{typ}: sample={total} → {out.name}")
    for f, c in overall.most_common(18):
        print(f"  {f:8} {c:3}/{total}")


if __name__ == "__main__":
    main()
