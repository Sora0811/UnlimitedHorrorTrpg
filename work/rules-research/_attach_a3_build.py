#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Add REG §4 attachments to the A3 title JSON files.

A3 targets 18 titles. Only an `attachments` section is inserted/changed.
Paragraph text comes verbatim from the title's source HTML via
rule_digest.parse_blocks, using the full 段號範圍 from the REG §4 table.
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

NAMES = [
    "疾風劍術", "符咒師", "符咒術", "精血養劍術", "紋章劍術", "藥師",
    "記憶獵人", "賢者", "超鏈者", "這個男人來自恐怖電影", "遊戲主播",
    "阿薩辛刺客", "青蓮劍歌", "騎士路線", "鬼畜戰士", "魔弓術",
    "魔法殺手", "魔法職人",
]


def reg_info(name: str):
    text = (REG_DIR / f"title_{name}.md").read_text(encoding="utf-8")
    src = re.search(r"^- source: (.+)$", text, re.M)
    if not src:
        raise ValueError(f"{name}: no source line")
    sec = re.search(r"(?ms)^## 4\..*?(?=^## 5\.)", text)
    if not sec:
        raise ValueError(f"{name}: no section 4")
    rows = []
    headers = None
    for line in sec.group(0).splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and cells[0] == "名稱":
            headers = cells
            continue
        if not cells or not any(cells):
            continue
        if set("".join(cells)) <= set("-: "):
            continue
        if headers is None:
            raise ValueError(f"{name}: table row before header: {line!r}")
        row = dict(zip(headers, cells))
        rname = row.get("名稱", "")
        if rname in ("", "無", "-", "—"):
            continue
        rows.append(row)
    return src.group(1).strip(), rows, headers


def parse_range(s: str):
    """'p17–p23' -> (17, 23). Only accepts a single contiguous range."""
    # Some REG cells add a note after the range, e.g. 'p38–p49（規格 p47）'.
    m = re.fullmatch(r"p(\d+)(?:\s*[–—-]\s*p?(\d+))?\s*(?:（[^（）]*）)?", s.strip())
    if not m:
        raise ValueError(f"unsupported range: {s!r}")
    a = int(m.group(1))
    b = int(m.group(2)) if m.group(2) else a
    if b < a:
        raise ValueError(f"reversed range: {s!r}")
    return a, b


def insertion_index(sections):
    for i, s in enumerate(sections):
        if s.get("kind") == "features":
            return i + 1
    for i, s in enumerate(sections):
        if s.get("kind") == "skills":
            return i
    return len(sections)


def build(name: str):
    source, rows, headers = reg_info(name)
    blocks = parse_blocks(source)
    by_no = {no: txt for no, _off, txt in blocks}
    items = []
    for row in rows:
        rng = row["段號範圍"]
        a, b = parse_range(rng)
        missing = [k for k in range(a, b + 1) if k not in by_no]
        if missing:
            raise ValueError(f"{name}/{row['名稱']}: missing paragraphs {missing}")
        text = "\n\n".join(by_no[k] for k in range(a, b + 1))
        if "§7" in text or "待裁定" in text:
            raise ValueError(f"{name}/{row['名稱']}: forbidden placeholder text")
        ref = f"p{a}" if a == b else f"p{a}–p{b}"
        items.append({
            "name": row["名稱"],
            "relation": row["關係"],
            "text": text,
            "ref": ref,
        })
    return source, rows, headers, items


def main():
    dry = "--dry" in sys.argv
    report = []
    total = 0
    for name in NAMES:
        source, rows, headers, items = build(name)
        if len(items) != len(rows):
            raise AssertionError(f"{name}: built {len(items)} != REG rows {len(rows)}")
        if not dry:
            jpath = DATA_DIR / f"title_{name}.json"
            original = json.loads(jpath.read_text(encoding="utf-8"))
            original_other = [s for s in original["sections"] if s.get("kind") != "attachments"]
            # Preserve existing top-level key order and every non-attachment value.
            data = json.loads(jpath.read_text(encoding="utf-8"))
            sections = data["sections"]
            existing = [s for s in sections if s.get("kind") == "attachments"]
            if len(existing) > 1:
                raise ValueError(f"{name}: multiple existing attachments sections")
            if existing:
                existing[0].setdefault("items", []).extend(items)
            else:
                sections.insert(insertion_index(sections), {
                    "kind": "attachments", "title": "附屬", "items": items,
                })
            if [s for s in sections if s.get("kind") != "attachments"] != original_other:
                raise AssertionError(f"{name}: non-attachment content changed")
            jpath.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            check = json.loads(jpath.read_text(encoding="utf-8"))
            n_att = sum(len(s.get("items", [])) for s in check["sections"] if s.get("kind") == "attachments")
            if n_att != len(rows):
                raise AssertionError(f"{name}: attachment count {n_att} != REG rows {len(rows)}")
        else:
            n_att = len(items)
        total += len(items)
        report.append({
            "name": name,
            "source": source,
            "headers": headers,
            "reg_count": len(rows),
            "added": len(items),
            "items": [
                {
                    "name": i["name"], "relation": i["relation"], "ref": i["ref"],
                    "chars": len(i["text"]), "preview": i["text"][:40],
                }
                for i in items
            ],
        })
        print(f"{'DRY ' if dry else 'OK '}{name}: +{len(items)} (total {n_att})")
    out = ROOT / "work" / "rules-research" / ("_attach_a3_dryrun.json" if dry else "_attach_a3_data.json")
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"files {len(report)}, attachments {total}")


if __name__ == "__main__":
    main()
