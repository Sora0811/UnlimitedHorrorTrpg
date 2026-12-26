# -*- coding: utf-8 -*-
"""Verify that title JSON changes touch only the task's player-visible fields.

Compares every modified data/title/title_*.json against git HEAD.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import _clean_internal_refs_scan as S

ROOT = S.ROOT
TITLE_DIR = S.TITLE_DIR


def git_show(rel_path: str):
    out = subprocess.check_output(
        ["git", "-c", "core.quotepath=false", "show", f"HEAD:{rel_path}"],
        cwd=str(ROOT),
    )
    return json.loads(out.decode("utf-8"))


def flatten(node, path=""):
    out = {}
    if isinstance(node, dict):
        for k, v in node.items():
            out.update(flatten(v, f"{path}.{k}" if path else str(k)))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            out.update(flatten(v, f"{path}[{i}]"))
    else:
        out[path] = node
    return out


def allowed_paths(doc):
    allowed = set()

    def add(path):
        allowed.add(path)

    if "summary" in doc:
        add("summary")
    for si, sec in enumerate(doc.get("sections", []) or []):
        if not isinstance(sec, dict):
            continue
        base = f"sections[{si}]"
        kind = sec.get("kind")
        if kind == "prose" and "text" in sec:
            add(f"{base}.text")
        elif kind == "levels":
            for ri, row in enumerate(sec.get("rows", []) or []):
                if not isinstance(row, dict):
                    continue
                for f in ("text", "special", "pick", "gift"):
                    if f in row:
                        add(f"{base}.rows[{ri}].{f}")
        elif kind == "features":
            for ii, item in enumerate(sec.get("items", []) or []):
                if isinstance(item, dict) and "text" in item:
                    add(f"{base}.items[{ii}].text")
        elif kind == "skills":
            for ii, item in enumerate(sec.get("items", []) or []):
                if not isinstance(item, dict):
                    continue
                for f in ("action", "cost", "range", "area", "target", "duration", "text", "effect", "note"):
                    if f in item:
                        add(f"{base}.items[{ii}].{f}")
        elif kind == "options":
            for f in ("note", "rule"):
                if f in sec:
                    add(f"{base}.{f}")
            for oi, opt in enumerate(sec.get("options", []) or []):
                if isinstance(opt, dict) and isinstance(opt.get("benefits"), dict):
                    for bk in opt["benefits"]:
                        add(f"{base}.options[{oi}].benefits[{bk}]")
        elif kind == "attachments":
            for ii, item in enumerate(sec.get("items", []) or []):
                if isinstance(item, dict) and "text" in item:
                    add(f"{base}.items[{ii}].text")
    return allowed


def main():
    changed = subprocess.check_output(
        ["git", "-c", "core.quotepath=false", "diff", "--name-only", "HEAD", "--", "data/title"],
        cwd=str(ROOT),
    ).decode("utf-8").splitlines()
    changed = sorted(p for p in changed if p.endswith(".json") and "/title_" in p)
    bad = []
    total_changed_leaves = 0
    for rel in changed:
        cur = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        old = git_show(rel)
        allowed = allowed_paths(cur) | allowed_paths(old)
        fo = flatten(old)
        fc = flatten(cur)
        keys = set(fo) | set(fc)
        for k in sorted(keys):
            if fo.get(k, "<MISSING>") != fc.get(k, "<MISSING>"):
                total_changed_leaves += 1
                if k not in allowed:
                    bad.append((rel, k, fo.get(k), fc.get(k)))
        # structure sanity: top-level keys, sections kinds/count, items counts
        if list(old.keys()) != list(cur.keys()):
            bad.append((rel, "<top-level keys>", list(old.keys()), list(cur.keys())))
        ko = [s.get("kind") for s in old.get("sections", [])]
        kc = [s.get("kind") for s in cur.get("sections", [])]
        if ko != kc:
            bad.append((rel, "<section kinds>", ko, kc))
        for si, (so, sc) in enumerate(zip(old.get("sections", []), cur.get("sections", []))):
            for field in ("rows", "items", "options"):
                if len(so.get(field, []) or []) != len(sc.get(field, []) or []):
                    bad.append((rel, f"sections[{si}].{field}.length", len(so.get(field, []) or []), len(sc.get(field, []) or [])))
    result = {
        "changed_files": len(changed),
        "changed_leaves": total_changed_leaves,
        "outside_scope_changes": bad,
        "files": changed,
    }
    (S.WORK_DIR / "_clean_internal_refs_verify.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print("changed title files:", len(changed))
    print("changed leaves:", total_changed_leaves)
    print("outside-scope changes:", len(bad))
    for b in bad[:20]:
        print("OUTSIDE:", b)
    if bad:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
