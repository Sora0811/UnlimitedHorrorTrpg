# -*- coding: utf-8 -*-
"""Scan / report player-visible internal references in title JSON files.

Scope (exactly, per task):
  summary
  levels rows: text / special / pick / gift
  features items: text
  skills items: action / cost / range / area / target / duration / text / effect / note
  options section: note / rule ; each option's benefits[*]
  attachments items: text
  prose section: text

Only these fields are read for hits.  Nothing else is touched by the cleanup script.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter, OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TITLE_DIR = ROOT / "data" / "title"
WORK_DIR = ROOT / "work" / "rules-research"

# Strict regex requested in the task (plus 依T3 from the trace list).
STRICT_RE = re.compile(
    r"§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|"
    r"自檢|段號|節錄|R\d{2}|M-\d+|依T3"
)

# Broader markers used only for human review / dump metadata, not for PASS/FAIL.
REVIEW_RE = re.compile(
    r"原文|原書|原典|REG|QA|待|疑|誤|欄名|段落|節錄|依T|規則書|頁碼|見下|暫略|未具名|"
    r"次／兩次|混用|自檢|段號|R\d{2}|M-\d+|§|p\d{1,3}"
)

LEVEL_FIELDS = ("text", "special", "pick", "gift")
SKILL_FIELDS = (
    "action",
    "cost",
    "range",
    "area",
    "target",
    "duration",
    "text",
    "effect",
    "note",
)


def iter_player_fields(doc):
    """Yield (field_key, path, value) for every in-scope player-visible field."""
    summary = doc.get("summary")
    if isinstance(summary, str):
        yield "summary", "summary", summary
    elif summary is not None:
        yield "summary", "summary", summary

    for si, sec in enumerate(doc.get("sections", []) or []):
        if not isinstance(sec, dict):
            continue
        kind = sec.get("kind")
        base = f"sections[{si}]"
        if kind == "prose":
            yield "prose.text", f"{base}.text", sec.get("text")
        elif kind == "levels":
            for ri, row in enumerate(sec.get("rows", []) or []):
                if not isinstance(row, dict):
                    continue
                for f in LEVEL_FIELDS:
                    if f in row:
                        yield f"levels.{f}", f"{base}.rows[{ri}].{f}", row.get(f)
        elif kind == "features":
            for ii, item in enumerate(sec.get("items", []) or []):
                if isinstance(item, dict) and "text" in item:
                    yield "features.text", f"{base}.items[{ii}].text", item.get("text")
        elif kind == "skills":
            for ii, item in enumerate(sec.get("items", []) or []):
                if not isinstance(item, dict):
                    continue
                for f in SKILL_FIELDS:
                    if f in item:
                        yield f"skills.{f}", f"{base}.items[{ii}].{f}", item.get(f)
        elif kind == "options":
            for f in ("note", "rule"):
                if f in sec:
                    yield f"options.{f}", f"{base}.{f}", sec.get(f)
            for oi, opt in enumerate(sec.get("options", []) or []):
                if not isinstance(opt, dict):
                    continue
                benefits = opt.get("benefits")
                if isinstance(benefits, dict):
                    for bk, bv in benefits.items():
                        yield "options.benefits", f"{base}.options[{oi}].benefits[{bk!r}]", bv
                elif isinstance(benefits, list):
                    for bi, bv in enumerate(benefits):
                        yield "options.benefits", f"{base}.options[{oi}].benefits[{bi}]", bv
        elif kind == "attachments":
            for ii, item in enumerate(sec.get("items", []) or []):
                if isinstance(item, dict) and "text" in item:
                    yield "attachments.text", f"{base}.items[{ii}].text", item.get("text")


def iter_strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for v in value:
            yield from iter_strings(v)
    elif isinstance(value, dict):
        for v in value.values():
            yield from iter_strings(v)


def hard_page_only(value: str) -> bool:
    """True when the field is nothing but page refs/markers (no rule words)."""
    if not isinstance(value, str):
        return False
    s = value.strip()
    if not s:
        return False
    # Remove page refs, section refs, punctuation/quotes/brackets/whitespace.
    t = re.sub(r"(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])", "", s)
    t = re.sub(r"p\d{1,3}\s*[–—~-]\s*p?\d{1,3}", "", t)
    t = re.sub(r"§\s*\d+(?:\s*#\s*\d+)?", "", t)
    t = re.sub(r"[\s\u3000，,。．、；;：:（）()\[\]【】「」『』“”\"'‘’—–\-+＋/／|｜、·•]+", "", t)
    return t == "" or t in {"原文", "見", "無", "無此欄"}


def scan(verbose: bool = False):
    files = sorted(TITLE_DIR.glob("title_*.json"))
    entries = []
    before = Counter()
    hits_fields = Counter()
    files_with_hits = set()
    for fp in files:
        doc = json.loads(fp.read_text(encoding="utf-8"))
        for key, path, val in iter_player_fields(doc):
            for s in iter_strings(val):
                ms = list(STRICT_RE.finditer(s))
                if ms:
                    entries.append(
                        {
                            "file": fp.name,
                            "key": key,
                            "path": path,
                            "value": s,
                            "markers": [m.group(0) for m in ms],
                            "page_only": hard_page_only(s),
                            "review_markers": [
                                m.group(0) for m in REVIEW_RE.finditer(s)
                            ],
                        }
                    )
                    before[key] += len(ms)
                    hits_fields[key] += 1
                    files_with_hits.add(fp.name)
    result = {
        "files_scanned": len(files),
        "files_with_hits": len(files_with_hits),
        "hit_fields": sum(hits_fields.values()),
        "hit_count": sum(before.values()),
        "hit_count_by_key": dict(before),
        "hit_fields_by_key": dict(hits_fields),
        "entries": entries,
    }
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="_clean_internal_refs_before.json")
    ap.add_argument("--md", default="_clean_internal_refs_dump.md")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()
    res = scan()
    out = WORK_DIR / args.out
    out.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = [
        "# Internal-reference scan dump (player-visible fields only)",
        "",
        f"- files scanned: {res['files_scanned']}",
        f"- files with hits: {res['files_with_hits']}",
        f"- hit fields: {res['hit_fields']}",
        f"- total regex matches: {res['hit_count']}",
        "",
        "## Hit count by field (`total matches` / `fields`)",
        "",
        "| field | matches | fields |",
        "|---|---:|---:|",
    ]
    for k in sorted(res["hit_count_by_key"]):
        md.append(
            f"| {k} | {res['hit_count_by_key'][k]} | {res['hit_fields_by_key'].get(k, 0)} |"
        )
    md += ["", "## Hits (all)", ""]
    for i, e in enumerate(res["entries"], 1):
        md.append(f"### {i}. {e['file']} — `{e['path']}` ({e['key']})")
        md.append("")
        md.append("MARKERS: " + ", ".join(e["markers"]) + ("  [PAGE-ONLY]" if e["page_only"] else ""))
        md.append("")
        md.append("```text")
        md.append(str(e["value"]))
        md.append("```")
        md.append("")
    (WORK_DIR / args.md).write_text("\n".join(md) + "\n", encoding="utf-8")
    if not args.quiet:
        print(json.dumps({k: res[k] for k in ("files_scanned", "files_with_hits", "hit_fields", "hit_count", "hit_count_by_key", "hit_fields_by_key")}, ensure_ascii=False, indent=2))
        print("wrote", out)
        print("wrote", WORK_DIR / args.md)


if __name__ == "__main__":
    main()
