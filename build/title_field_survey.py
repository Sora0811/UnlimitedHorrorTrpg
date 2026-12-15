#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""稱號頁欄位普查：抽樣 30 份，統計欄位標籤、級別行格式，對照撰寫規則稱號模板。

用法：python build/title_field_survey.py [樣本數]
輸出：work/experiment/v6/SURVEY-TITLE-FIELDS.md
"""
from __future__ import annotations

import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
import rule_digest as R  # noqa: E402

TITLE_ROOT = ROOT / "Resource" / "資源" / "稱號"

# 撰寫規則 稱號模板（p143–p157）的等級區塊欄位
TEMPLATE_FIELDS = ["名稱", "本質", "前提", "價格", "總描述", "等級", "能量池", "技能樹", "特性", "特殊", "描述"]
# 非欄位但常見的敘述性標籤
KNOWN_OTHER = {"作者", "相關專業", "分類", "類型", "等級", "稱號"}


def pages():
    out = []
    for p in sorted(TITLE_ROOT.rglob("index.html")):
        if p.parent == TITLE_ROOT:
            continue
        rel = str(p.parent.relative_to(ROOT / "Resource")).replace("\\", "/")
        out.append((rel, p.parent.name))
    return out


def main():
    n_target = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    allp = pages()
    random.seed(20261215)
    sample = random.sample(allp, min(n_target, len(allp)))

    field_docs = Counter()
    zone_docs = defaultdict(Counter)
    field_examples = {}
    level_pat = Counter()
    has_level_name = 0
    per_page = {}
    errs = []

    for rel, name in sample:
        try:
            blocks = R.parse_blocks(rel)
        except Exception as e:  # noqa: BLE001
            errs.append((rel, str(e)[:60]))
            continue
        paras = [re.sub(r"\s+", " ", t).strip() for _, _, t in blocks if t.strip()]
        found = set()
        zones = set()
        zone = "head"
        lv_re = re.compile(r"^[DCBASdcbas]{1,2}\s*級")
        for t in paras:
            if zone == "head" and lv_re.match(t):
                zone = "level"
            if lv_re.match(t) and zone == "level":
                zone = "level"
            if re.match(r"^技能樹\s*[：:]?\s*$", t) or t == "技能樹":
                zone = "tree"
            m = re.match(r"^([\u4e00-\u9fffA-Za-z]{1,6})\s*[：:]\s*(.*)$", t)
            if m:
                zones.add((zone, m.group(1)))
        found_level = []
        for t in paras:
            m = re.match(r"^([\u4e00-\u9fffA-Za-z]{1,6})\s*[：:]\s*(.*)$", t)
            if m:
                f = m.group(1)
                if f in TEMPLATE_FIELDS or f in KNOWN_OTHER or f in ("屬性", "效果", "技能", "招式", "等級", "稱號等級", "能量值", "代價", "限制", "強化"):
                    found.add(f)
                    field_examples.setdefault(f, (name, t[:40]))
            # 級別行
            lv = re.match(r"^([DCBASdcbas]{1,2})\s*級\s*(.*)$", t)
            if lv:
                found_level.append(lv.group(1))
                rest = lv.group(2).strip()
                if rest and not rest.startswith(("：", ":")):
                    has_level_name += 1
        for f in found:
            field_docs[f] += 1
        seen = set()
        for z, f in zones:
            if (z, f) not in seen:
                seen.add((z, f))
                zone_docs[z][f] += 1
        per_page[name] = {"fields": sorted(found), "levels": found_level}
        if found_level:
            level_pat[found_level[0].isupper()] += 1

    total = len(per_page)
    lines = ["# 稱號頁欄位普查", "",
             f"- 抽樣：{total} 份（全部 {len(allp)} 份，固定種子 20261215 隨機）",
             f"- 解析失敗：{len(errs)}", "",
             "## 一、欄位標籤出現率", "",
             "| 欄位 | 出現頁數 | 出現率 | 例子 |", "|---|---:|---:|---|"]
    for f, c in field_docs.most_common():
        ex = field_examples.get(f, ("", ""))[1]
        lines.append(f"| {f} | {c} | {c/total:.0%} | {ex} |")

    lines += ["", "## 二、撰寫規則稱號模板欄位對照", "",
              "| 模板欄位 | 出現在幾頁 | 判讀 |", "|---|---:|---|"]
    for f in TEMPLATE_FIELDS:
        c = field_docs.get(f, 0)
        verdict = "普遍" if c / total >= 0.5 else "少見" if c else "未見"
        lines.append(f"| {f} | {c} | {verdict} |")

    lines += ["", "## 三、級別行格式", "",
              "| 項目 | 值 |", "|---|---|",
              f"| 有大寫級別（D級）的頁 | {level_pat.get(True, 0)} |",
              f"| 有小寫級別（d級）的頁 | {level_pat.get(False, 0)} |",
              f"| 級名後有自訂等級名（如「D級 學徒」）的頁 | {has_level_name} |"]

    extra = [f for f in field_docs if f not in TEMPLATE_FIELDS]
    lines += ["", "## 四、模板外的欄位", "",
              "| 欄位 | 頁數 |", "|---|---:|"]
    for f in sorted(extra, key=lambda x: -field_docs[x]):
        lines.append(f"| {f} | {field_docs[f]} |")

    lines += ["", "## 四之2、分區欄位（頁首／等級區塊／技能樹）", ""]
    for z in ("head", "level", "tree"):
        lines.append(f"### {z}")
        lines.append("")
        lines.append("| 欄位 | 頁數 |")
        lines.append("|---|---:|")
        for f, c in zone_docs[z].most_common():
            lines.append(f"| {f} | {c} |")
        lines.append("")
    lines += ["", "## 五、樣本明細", "",
              "| 稱號 | 欄位 | 級別 |", "|---|---|---|"]
    for rel, name in sample:
        info = per_page.get(name, {"fields": [], "levels": []})
        lines.append(f"| {name} | {'、'.join(info['fields'])} | {'/'.join(info['levels'])} |")

    out = ROOT / "work" / "experiment" / "v6" / "SURVEY-TITLE-FIELDS.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out.with_suffix(".json")).write_text(json.dumps(
        {"total": total, "fields": field_docs, "pages": per_page}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"sample={total} fields={len(field_docs)} → {out.name}")
    for f, c in field_docs.most_common(25):
        print(f"  {f:8} {c:3}/{total}")


if __name__ == "__main__":
    main()
