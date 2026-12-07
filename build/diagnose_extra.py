#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""定位 md-v2 中「多出字元」的實際來源。

對每一頁比對（輸出 − 來源）的多重字元集，並把多出的字串定位到實際的輸出行，
再依樣態分類：
  T  頁標題重複（h1 與條目／段落重複）
  H  標題重複（同一段文字同時以標題與內文出現）
  S  結構詞殘留（級／價格等渲染補字）
  U  其他（需人工看）
"""
from __future__ import annotations

import io
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify_v5 as V  # noqa: E402

MD_MARK = re.compile(r"^[#>*`\-—–=\s]*")


def load(rel):
    units, cells = V.source_units(rel)
    md = (V.OUT / (rel + ".md")).read_text(encoding="utf-8")
    body = re.sub(r"^>\s*來源：.*$", "", md, count=1, flags=re.M)
    return units, cells, md, body


def extra_groups(src, out):
    """回傳多出的字串片段（用最長公共子串的簡化版：連續在被多出的字元集合中）。"""
    sc, oc = Counter(src), Counter(out)
    diff = oc - sc
    if not diff:
        return []
    chars = set(diff)
    groups, cur = [], []
    for ch in out:
        if ch in chars and diff.get(ch, 0) > 0:
            cur.append(ch)
            diff[ch] -= 1
        else:
            if cur:
                groups.append("".join(cur))
                cur = []
    if cur:
        groups.append("".join(cur))
    return groups


def classify(rel, title, groups, md):
    md_lines = [l for l in md.split("\n") if l.strip()]
    causes = []
    for g in groups:
        key = V.norm(g)
        if not key:
            continue
        if key in V.norm(title) or key == V.norm(title):
            causes.append(("T", g))
            continue
        hits = [l for l in md_lines if V.norm(l).startswith(key[:6]) and len(key) >= 2]
        if hits:
            causes.append(("H", g))
            continue
        causes.append(("U", g))
    return causes


def main():
    rep = json.load(io.open(Path("build/v5-verify-mdv2.json"), encoding="utf-8"))
    warn = [x for x in rep if x["status"] != "ok"]
    rows = []
    for x in warn:
        rel = x["path"]
        units, cells, md, body = load(rel)
        src = V.norm("".join(units) + "".join(cells))
        out = V.norm(body)
        groups = extra_groups(src, out)
        causes = classify(rel, rel.split("/")[-1], groups, md)
        kinds = Counter(k for k, _ in causes)
        rows.append({"path": rel, "extra": x["extra_chars"],
                     "groups": groups[:6], "kinds": dict(kinds)})

    # 統計
    kind_pages = Counter()
    for r in rows:
        for k in r["kinds"]:
            kind_pages[k] += 1
    print(f"待確認頁 {len(rows)}")
    print("分類頁數：", dict(kind_pages))
    print("\n多出樣本（前 15 頁）：")
    for r in sorted(rows, key=lambda y: -abs(y["extra"]))[:15]:
        print("  %+4d  %-42s %s" % (r["extra"], r["path"][:42], r["groups"][:3]))

    out = Path("work/quality/extra-diagnosis.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n明細 →", out)


if __name__ == "__main__":
    main()
