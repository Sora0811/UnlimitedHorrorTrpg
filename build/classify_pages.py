#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 1,019 頁資源分成三類：
  1 正確分解（結構可用）
  2 已拆但有內容問題（可定位的異常）
  3 拆不出來（散文塊／無欄位／單一條目）
輸出：work/quality/PAGE-TRIAGE.md ＋ PAGE-TRIAGE.json
"""
from __future__ import annotations

import io
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rebuild_resources as V5  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MD = ROOT / "md-v2"
OUT_MD = ROOT / "work" / "quality" / "PAGE-TRIAGE.md"
OUT_JSON = ROOT / "work" / "quality" / "PAGE-TRIAGE.json"


def features(nodes, info):
    hs = [n for n in nodes if n.kind == "h"]
    fs = [n for n in nodes if n.kind == "field"]
    ps = [n for n in nodes if n.kind == "para"]
    anomalies = []

    # a) 標題像描述
    for h in hs:
        t = str(h.a)
        if len(t) > 30:
            anomalies.append("長標題（>30 字）")
        if re.search(r"[。！？]$", t):
            anomalies.append("標題以句末標點結尾")
        if re.search(r"[，、；]", t) and len(t) > 12:
            anomalies.append("標題含逗號（疑似描述）")
        if t.startswith(("只允許", "如果", "當你", "你可以", "此類")):
            anomalies.append("標題像句子")

    # b) 條目層（depth==2）底下沒有欄位
    idx = {id(h): i for i, h in enumerate(nodes)}
    for h in hs:
        if getattr(h, "depth", 0) != 2:
            continue
        i = idx[id(h)]
        ok = False
        for n in nodes[i + 1:]:
            if n.kind == "h":
                break
            if n.kind == "field":
                ok = True
                break
        if not ok:
            anomalies.append(f"條目無欄位：{str(h.a)[:12]}")

    # c) 欄位在標題之前（孤島）
    first_h = next((i for i, n in enumerate(nodes) if n.kind == "h"), None)
    if first_h is not None:
        for n in nodes[:first_h]:
            if n.kind == "field":
                anomalies.append("欄位在標題前")
                break

    # d) 深度過深
    deep = any(getattr(h, "depth", 0) >= 6 for h in hs)

    return {
        "h": len(hs), "f": len(fs), "p": len(ps),
        "entries": info.get("entries", 0),
        "longest": max((len(str(n.a)) for n in ps), default=0),
        "deep": deep,
        "anoms": sorted(set(anomalies)),
    }


def classify(f):
    # 高欄位卻幾乎沒有條目 → 結構失效（複雜頁常態）
    if f["f"] >= 80 and f["entries"] <= 1:
        return 2
    if not f["anoms"]:
        if f["entries"] >= 2 or (f["f"] >= 3 and f["h"] >= 2):
            return 1
    # 3：完全沒有欄位且是散文塊
    if f["f"] == 0 and f["longest"] > 120:
        return 3
    if f["h"] <= 1 and f["f"] <= 1 and f["longest"] > 200:
        return 3
    if f["anoms"]:
        return 2
    return 3


def main():
    rows = []
    for f in sorted(MD.rglob("*.md")):
        if f.name in ("README.md", "INDEX.md", "閱讀提示.md", "待確認清單.md"):
            continue
        rel = str(f.relative_to(MD)).replace("\\", "/")[:-3]
        html = (V5.RES / rel / "index.html").read_text(encoding="utf-8")
        blocks = V5.parse_blocks(html)
        nodes, info = V5.build_nodes(blocks, f.stem)
        ft = features(nodes, info)
        rows.append({"page": rel, **ft})

    for r in rows:
        r["class"] = classify(r)

    OUT_JSON.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    c = Counter(r["class"] for r in rows)
    anom = Counter(a.split("：")[0] for r in rows for a in r["anoms"])

    L = ["# 資源頁三分清點", "",
         "> 2026-12-10　1,019 頁；分類器：`build/classify_pages.py`", "",
         "| 類 | 數量 | 定義 |", "|---|---:|---|",
         f"| 1 正確分解 | {c[1]} | 無異常且有多條目／多欄位 |",
         f"| 2 已拆但有問題 | {c[2]} | 有結構但偵測到異常 |",
         f"| 3 拆不出來 | {c[3]} | 無欄位散文塊、單一標題長文 |", "",
         "## 異常型態分布", "", "| 型態 | 頁數 |", "|---|---:|"]
    for k, v in anom.most_common():
        L.append(f"| {k} | {v} |")

    for cls, title in [(3, "第 3 類：拆不出來"), (2, "第 2 類：已拆但有問題")]:
        items = [r for r in rows if r["class"] == cls]
        L += ["", f"## {title}（{len(items)}）", "",
              "| # | 頁面 | 標題 | 欄位 | 條目 | 最長段 | 異常 |", "|---:|---|---:|---:|---:|---:|---|"]
        for i, r in enumerate(sorted(items, key=lambda x: -x["longest"])[:120], 1):
            L.append(f"| {i} | `{r['page']}` | {r['h']} | {r['f']} | {r['entries']} | "
                     f"{r['longest']} | {'、'.join(r['anoms'][:3])} |")
        if len(items) > 120:
            L.append(f"| … | 其餘 {len(items)-120} 頁見 JSON | | | | | |")

    OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(dict(c))
    print("異常型態:", dict(anom.most_common(6)))
    print("→", OUT_MD.name, OUT_JSON.name)


if __name__ == "__main__":
    main()
