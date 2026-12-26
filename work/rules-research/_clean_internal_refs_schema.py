# -*- coding: utf-8 -*-
"""Schema census used while planning the player-visible internal-ref cleanup."""
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TITLE_DIR = ROOT / "data" / "title"


def walk(node, path, out):
    if isinstance(node, dict):
        out["dict:" + path].update(node.keys())
        for k, v in node.items():
            walk(v, path + "." + k, out)
    elif isinstance(node, list):
        for v in node:
            walk(v, path + "[]", out)


def main():
    key_sets = defaultdict(Counter)
    counts = Counter()
    files = sorted(TITLE_DIR.glob("title_*.json"))
    for fp in files:
        d = json.loads(fp.read_text(encoding="utf-8"))
        walk(d, "", key_sets)
        # count section kinds and top-level keys
        counts["files"] += 1
        for k in d:
            counts["top." + k] += 1
        for sec in d.get("sections", []) or []:
            if isinstance(sec, dict):
                counts["sectionkind." + str(sec.get("kind"))] += 1
                for k in sec:
                    counts["section." + str(sec.get("kind")) + "." + k] += 1
    lines = []
    lines.append("== top-level keys ==")
    for k, v in sorted(counts.items()):
        if k.startswith("top.") or k.startswith("sectionkind."):
            lines.append(f"{v:5d}  {k}")
    lines.append("== section keys by kind ==")
    for k, v in sorted(counts.items()):
        if k.startswith("section."):
            lines.append(f"{v:5d}  {k}")
    lines.append("== dict key sets (path -> keys) ==")
    for path in sorted(key_sets):
        keys = key_sets[path]
        # skip huge repetitive structural paths? print all with counts
        lines.append(f"[{path}]")
        lines.append("  " + ", ".join(f"{k}({n})" for k, n in sorted(keys.items())))
    out = ROOT / "work" / "rules-research" / "_clean_internal_refs_schema.txt"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote", out, "lines", len(lines))


if __name__ == "__main__":
    main()
