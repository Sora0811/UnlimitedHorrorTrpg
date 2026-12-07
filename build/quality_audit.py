#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""md-v2 結構品質稽核：標題階層、分支歸屬、條目層級、表格對應。"""
from __future__ import annotations

import io
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rebuild_resources as v5  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "md-v2"


def audit_page(rel):
    html = io.open(v5.RES / rel / "index.html", encoding="utf-8").read()
    blocks = v5.parse_blocks(html)
    md = (OUT / (rel + ".md")).read_text(encoding="utf-8")
    nodes, info = v5.build_nodes(blocks, rel.split("/")[-1])

    res = {"path": rel, "entries": info["entries"], "multi": info["multi"]}

    # 標題階層：是否有跳階
    depths = [n.depth for n in nodes if n.kind == "h"]
    jumps = sum(1 for a, b in zip(depths, depths[1:]) if b - a > 1 and b > 1)
    res["heading_jumps"] = jumps
    res["max_depth"] = max(depths) if depths else 0

    # 表格：欄數一致性
    tinfo = []
    for n in nodes:
        if n.kind == "table" and n.a:
            widths = {len(r) for r in n.a}
            tinfo.append({"rows": len(n.a), "widths": sorted(widths)})
    res["tables"] = tinfo

    # 分支歸屬：特性欄列出的名稱，是否在標題中出現
    fields = [n for n in nodes if n.kind == "field" and n.a == "特性"]
    listed = []
    for f in fields:
        for name in re.split(r"[，,、]", f.b):
            name = re.sub(r"[（(][^）)]*[）)]", "", name).strip()
            name = re.sub(r"\s+", "", name)
            if len(name) >= 2 and not name.isdigit():
                listed.append(name)
    heads = {v5.norm_node if hasattr(v5, "norm_node") else n.a for n in nodes if n.kind == "h"}
    heads = {re.sub(r"\s+", "", h) for h in heads}
    matched = [x for x in listed if re.sub(r"\s+", "", x) in heads]
    res["feature_listed"] = len(listed)
    res["feature_headed"] = len(matched)
    res["feature_unmatched"] = sorted(set(listed) - set(matched))[:8]

    # 條目層級：多條目頁是否每個條目都有欄位或內容
    if info["multi"]:
        entry_heads = [i for i, n in enumerate(nodes) if n.kind == "h" and n.depth == 2]
        empty = 0
        group = 0
        for k, idx in enumerate(entry_heads):
            end = entry_heads[k + 1] if k + 1 < len(entry_heads) else len(nodes)
            body = [n for n in nodes[idx + 1:end] if n.kind in ("field", "para", "table", "h")]
            if not body:
                # 無內容的群組標題（X 級技能樹、列表、總覽）不算空條目
                if re.search(r"(技能樹|技能|列表|一覽|總覽|系列)$", nodes[idx].a.strip()):
                    group += 1
                else:
                    empty += 1
        res["empty_entries"] = empty
        res["group_headings"] = group
    else:
        res["empty_entries"] = 0
        res["group_headings"] = 0

    return res


def main():
    pages = v5.all_pages()
    rows = [audit_page(p) for p in pages]

    agg = Counter()
    for r in rows:
        agg["pages"] += 1
        agg["entries"] += r["entries"]
        agg["multi"] += 1 if r["multi"] else 0
        agg["jumps"] += 1 if r["heading_jumps"] else 0
        agg["deep"] += 1 if r["max_depth"] >= 6 else 0
        agg["tables"] += len(r["tables"])
        agg["table_bad_width"] += sum(1 for t in r["tables"] if len(t["widths"]) > 1)
        agg["feature_listed"] += r["feature_listed"]
        agg["feature_headed"] += r["feature_headed"]
        agg["empty_entries"] += r["empty_entries"]

    print("頁數", agg["pages"], "| 條目", agg["entries"], "| 多條目頁", agg["multi"])
    print("標題：跳階頁", agg["jumps"], "| 深度≥6 頁", agg["deep"])
    print("表格：", agg["tables"], "張，欄數不一致", agg["table_bad_width"])
    if agg["feature_listed"]:
        print("分支歸屬：特性列出 %d 個名稱，其中 %d 成為標題（%.0f%%）"
              % (agg["feature_listed"], agg["feature_headed"],
                 agg["feature_headed"] / agg["feature_listed"] * 100))
    print("多條目頁中沒有內容的條目：", agg["empty_entries"])

    # 列出分支未配對最多的頁
    bad = sorted([r for r in rows if r["feature_unmatched"]], key=lambda x: -len(x["feature_unmatched"]))
    print("\n特性名稱未成為標題（前 5 頁）：")
    for r in bad[:5]:
        print("  %s：%s" % (r["path"][:40], r["feature_unmatched"][:4]))

    out = ROOT / "work" / "quality" / "audit.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n明細 →", out)


if __name__ == "__main__":
    main()
