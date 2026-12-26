#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Add REG §4 attachments to A1 title JSON files.

Only inserts/extends an `attachments` section. Existing top-level fields and
existing sections are left untouched (same values, same order).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "build"))
from rule_digest import parse_blocks  # noqa: E402

REG_DIR = ROOT / "work" / "experiment" / "v6" / "reg"
DATA_DIR = ROOT / "data" / "title"

# (REG name, REG relation, ref, inclusive source paragraph range)
ATTACH = {
    "300玩家": [
        ("眼位（技能生成的眼）", "生成", "p116–p119", (116, 119)),
        ("瓦斯氣罐", "裝備", "p409–p415", (409, 415)),
        ("闡釋者（裝逼者）", "裝備", "p417–p446", (417, 446)),
    ],
    "neo的傘劍術": [
        ("neo的洋傘", "裝備", "p15–p32", (15, 32)),
    ],
    "一拳超人": [
        ("光頭披風服", "裝備", "p10–p16", (10, 16)),
    ],
    "七曜魔法使": [
        ("七曜符卡", "生成", "p32–p34", (32, 34)),
    ],
    "人偶使": [
        ("持械人偶", "生成", "p43–p47", (43, 47)),
        ("魔彈人偶", "生成", "p49–p51", (49, 51)),
        ("魔炮人偶", "生成", "p53–p55", (53, 55)),
        ("爆彈人偶", "生成", "p57–p59", (57, 59)),
    ],
    "人民英雄": [
        ("紅旗", "生成", "p90–p101", (90, 101)),
    ],
    "代行者": [
        ("黑鍵（魔力凝聚劍身）", "生成", "p24–p27", (24, 27)),
        ("黑鍵特製劍柄", "裝備", "p26", (26, 26)),
    ],
    "仿術": [
        ("魂印", "生成", "p5–p15", (5, 15)),
        ("魂玉", "裝備", "p16–p26", (16, 26)),
    ],
    "信息員": [
        ("自衛程序的手槍", "生成", "p54–p58", (54, 58)),
        ("個人防火牆", "生成", "p110–p112", (110, 112)),
        ("公用防火牆護盾", "生成", "p215–p217", (215, 217)),
    ],
    "十字軍路線": [
        ("神賜坐騎", "生成", "p7", (7, 7)),
    ],
    "南鬥聖拳": [
        ("短矛", "生成", "p239", (239, 239)),
    ],
    "原力女巫_暗夜姐妹": [
        ("生命之水", "生成", "p24–p29", (24, 29)),
    ],
    "古典盜賊訓練": [
        ("化屍水", "裝備", "p14–p21", (14, 21)),
    ],
    "名詠式": [
        ("馱精", "生成", "p27–p29", (27, 29)),
        ("精鳥", "生成", "p36–p38", (36, 38)),
        ("赤巖像", "生成", "p44–p46", (44, 46)),
        ("冰狼", "生成", "p52–p55", (52, 55)),
        ("精命", "生成", "p62–p63", (62, 63)),
        ("獅子王 - 亂紅蓮", "生成", "p69–p72", (69, 72)),
        ("人魚公主 - 娜米", "生成", "p77–p83", (77, 83)),
        ("黎明神鳥", "生成", "p99–p101", (99, 101)),
        ("遨遊神龍", "生成", "p114–p116", (114, 116)),
    ],
    "哈迪倫暗殺術": [
        ("真空渦輪", "生成", "p71–p72", (71, 72)),
    ],
    "嗑藥士兵": [
        ("針劑頸環", "裝備", "p25–p38", (25, 38)),
        ("提神劑", "生成", "p40–p46", (40, 46)),
        ("安撫劑", "生成", "p47–p53", (47, 53)),
        ("亢奮劑", "生成", "p54–p58", (54, 58)),
        ("抑鬱劑", "生成", "p59–p65", (59, 65)),
        ("戰鬥藥劑", "生成", "p66–p73", (66, 73)),
        ("忍耐藥劑", "生成", "p74–p80", (74, 80)),
        ("活躍藥劑", "生成", "p81–p87", (81, 87)),
        ("生命藥劑", "生成", "p88–p97", (88, 97)),
    ],
    "夢境殺手_不死屠夫": [
        ("噩夢手爪", "生成", "p43–p55", (43, 55)),
        ("傑森的恐怖假面", "生成", "p57–p72", (57, 72)),
        ("傑森的連殺砍刀", "裝備", "p87–p97", (87, 97)),
    ],
    "太吾傳人": [
        ("伏虞劍柄", "生成", "p41–p42", (41, 42)),
    ],
}


def reg_info(name: str):
    text = (REG_DIR / f"title_{name}.md").read_text(encoding="utf-8")
    src = re.search(r"^- source: (.+)$", text, re.M)
    if not src:
        raise ValueError(f"{name}: no source line")
    sec = re.search(r"(?ms)^## 4\..*?(?=^## 5\.)", text)
    if not sec:
        raise ValueError(f"{name}: no section 4")
    rows = []
    for line in sec.group(0).splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2 or cells[0] in ("名稱", "") or set(cells[0]) <= set("-: "):
            continue
        rows.append((cells[0], cells[1]))
    return src.group(1).strip(), rows


def insertion_index(sections, kind):
    if kind == "features":
        for i, s in enumerate(sections):
            if s.get("kind") == "features":
                return i + 1
    if kind == "skills":
        for i, s in enumerate(sections):
            if s.get("kind") == "skills":
                return i
    return len(sections)


def main():
    report = []
    total = 0
    for name, specs in ATTACH.items():
        source, reg_rows = reg_info(name)
        reg_names = [r[0] for r in reg_rows]
        got_names = [s[0] for s in specs]
        if reg_names != got_names:
            raise ValueError(f"{name}: REG names {reg_names!r} != mapping {got_names!r}")
        for (n, rel, _ref, _r), (rn, rr) in zip(specs, reg_rows):
            if rel != rr:
                raise ValueError(f"{name}/{n}: REG relation {rr!r} != mapping {rel!r}")

        blocks = parse_blocks(source)
        by_no = {no: txt for no, _off, txt in blocks}
        items = []
        for item_name, relation, ref, (a, b) in specs:
            missing = [k for k in range(a, b + 1) if k not in by_no]
            if missing:
                raise ValueError(f"{name}/{item_name}: missing source paragraphs {missing}")
            text = "\n\n".join(by_no[k] for k in range(a, b + 1)).replace("\r", "")
            if "§7" in text or "待裁定" in text:
                raise ValueError(f"{name}/{item_name}: forbidden placeholder text")
            items.append({
                "name": item_name,
                "relation": relation,
                "text": text,
                "ref": ref,
            })

        jpath = DATA_DIR / f"title_{name}.json"
        data = json.loads(jpath.read_text(encoding="utf-8"))
        sections = data["sections"]
        existing = [s for s in sections if s.get("kind") == "attachments"]
        if len(existing) > 1:
            raise ValueError(f"{name}: multiple existing attachments sections")
        if existing:
            existing[0].setdefault("items", []).extend(items)
        else:
            sec = {"kind": "attachments", "title": "附屬", "items": items}
            idx = insertion_index(sections, "features")
            # features wins if present; otherwise insert before first skills.
            if not any(s.get("kind") == "features" for s in sections):
                idx = insertion_index(sections, "skills")
            sections.insert(idx, sec)

        jpath.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        n_att = sum(len(s.get("items", [])) for s in sections if s.get("kind") == "attachments")
        if n_att != len(reg_rows):
            raise ValueError(f"{name}: attachment count {n_att} != REG rows {len(reg_rows)}")
        total += n_att
        report.append({
            "name": name,
            "source": source,
            "reg_count": len(reg_rows),
            "added": len(items),
            "total": n_att,
            "items": [
                {"name": i["name"], "relation": i["relation"], "ref": i["ref"]}
                for i in items
            ],
        })
        print(f"OK {name}: +{len(items)} (total {n_att})")

    out = ROOT / "work" / "rules-research" / "_attach_a1_data.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"files {len(report)}, attachments {total}")


if __name__ == "__main__":
    main()
