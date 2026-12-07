#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""階段性驗收：指定序號抽查（結構摘要＋自動旗標）。"""
from __future__ import annotations

import io
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rule_digest as R  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MD = ROOT / "md-v2"

SEQ = [17, 86, 143, 219, 287, 354, 428, 496, 573, 641, 708, 786, 853, 927, 1006]


def index_links():
    s = io.open(MD / "INDEX.md", encoding="utf-8").read()
    return re.findall(r"\[([^\]]+)\]\(([^)]+)\)", s)


def main():
    links = index_links()
    rep = {x["path"]: x for x in json.load(io.open(ROOT / "build" / "v5-verify-mdv2.json", encoding="utf-8"))}
    rows = []
    for n in SEQ:
        name, url = links[n - 1]
        rel = unquote(url).lstrip("./")
        md_path = MD / rel
        md = md_path.read_text(encoding="utf-8") if md_path.is_file() else ""
        body = re.sub(r"^> 來源：.*$", "", md, flags=re.M)
        lines = [l for l in body.split("\n") if l.strip()]
        heads = [l for l in lines if l.startswith("#")]
        fields = [l for l in lines if re.match(r"^[^：:#]{1,14}：", l)]
        tables = md.count("\n|")
        lists = sum(1 for l in lines if l.startswith("- "))
        longest = max((l for l in lines if not l.startswith("#") and not l.startswith("|")),
                      key=len, default="")
        flags = []
        if longest and len(longest) > 800:
            flags.append("超長段落")
        if fields and heads:
            pass
        v = rep.get(rel[:-3] if rel.endswith(".md") else rel, {})
        if v.get("status") != "ok":
            flags.append("驗收未過")
        if not heads or len(heads) < 2:
            flags.append("標題過少")
        rows.append({
            "seq": n, "name": name, "rel": rel, "md": str(md_path),
            "html": str((ROOT / "Resource" / rel / "index.html")),
            "paras": len(lines), "heads": len(heads), "fields": len(fields),
            "tables": tables, "lists": lists, "longest": len(longest),
            "verify": v.get("status"), "flags": flags,
        })

    for r in rows:
        print(f"[{r['seq']:>4}] {r['name']}")
        print(f"       {r['rel']}")
        print(f"       段 {r['paras']}｜標題 {r['heads']}｜欄位 {r['fields']}｜表格行 {r['tables']}｜列表 {r['lists']}｜最長段 {r['longest']}")
        if r["flags"]:
            print(f"       ⚠ {', '.join(r['flags'])}")
    out = ROOT / "work" / "quality" / "ACCEPTANCE-SPOTCHECK.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n→", out)


if __name__ == "__main__":
    main()
