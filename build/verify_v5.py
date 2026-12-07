#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5 資源書驗證：文字守恆、表格單元格、結構統計。

用法：
    python build/verify_v5.py --path 資源/瞳術/六道輪迴眼
    python build/verify_v5.py --all
"""
from __future__ import annotations

import argparse
import io
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rebuild_resources as v5  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "Resource"
OUT = ROOT / "build" / "v5-out"
import os  # noqa: E402

if os.environ.get("V5_OUT"):
    OUT = Path(os.environ["V5_OUT"])

MD_NOISE = re.compile(r"[#>*`|\-—–―－=：:\s]")


def norm(t: str) -> str:
    t = MD_NOISE.sub("", t)
    # 渲染器刻意補上的結構詞，不列入字元比對
    t = t.replace("價格", "")
    return t


def source_units(rel: str):
    """來源 → (所有文字單位, 表格單元格)。"""
    html = io.open(RES / rel / "index.html", encoding="utf-8").read()
    blocks = v5.parse_blocks(html)
    units, cells = [], []
    for kind, payload in blocks:
        if kind == "table":
            for row in payload:
                for c in row:
                    if c.strip():
                        cells.append(c)
        else:
            units.append(payload)
    return units, cells


def check(rel: str):
    src_units, cells = source_units(rel)
    md_path = OUT / (rel + ".md")
    if not md_path.is_file():
        return {"path": rel, "status": "missing_output"}
    md = md_path.read_text(encoding="utf-8")
    body = re.sub(r"^>\s*來源：.*$", "", md, count=1, flags=re.M)
    md_n = norm(body)

    # 1. 逐區塊存在性（欄位／分支拆成名稱與值分別找）
    missing = []
    for u in src_units:
        u = u.strip()
        if not u or v5.SEP_RE.match(u):
            continue
        if norm(u) in md_n:
            continue
        # 「名稱 價格」被拆成標題＋價格欄位時，只要兩部分都在就算保留
        mp = re.match(r"^(.{2,24}?)\s+([DCBAS]{1,2}\s*\+\s*\d+)\s*$", u)
        if mp and norm(mp.group(1)) in md_n and norm(mp.group(2)) in md_n:
            continue
        m = re.match(r"^([^：:]{1,14})[：:]\s*(.*)$", u)
        if m:
            lab, val = norm(m.group(1)), norm(m.group(2))
            if lab and val:
                if lab in md_n and val in md_n:
                    continue
            elif lab and lab in md_n:
                continue
        missing.append(u)

    # 2. 表格單元格
    cell_missing = [c for c in cells if norm(c) not in md_n]

    # 3. 字元多重集（抓「憑空多出」）
    #    頁標題屬結構（h1 一定有一份），比對前從兩側移除，避免標題重複被誤判
    title = rel.split("/")[-1]
    tkey = norm(title)
    src_all = norm("".join(src_units) + "".join(cells)).replace(tkey, "")
    out_all = norm(body).replace(tkey, "")
    src_c, out_c = Counter(src_all), Counter(out_all)
    extra = sum((out_c - src_c).values())
    # 渲染器刻意補上的「價格」標籤已在 norm 中排除
    n_levels = sum(1 for u in src_units if v5.level_of(u))
    n_price = 0
    for u in src_units:
        m = re.match(r"^([^：:]{1,14})[：:]\s*(.*)$", u.strip())
        if m and not v5.v4.is_field_label(m.group(1)) and v5.v4.parse_price(m.group(2))[0]:
            n_price += 1
    # 預期新增：頁標題（資料夾名），且原文沒有同名區塊時才算新增
    title = rel.split("/")[-1]
    title_extra = 0 if any(norm(u) == norm(title) for u in src_units) else len(title)
    expected_extra = 0    # 頁標題已從兩側移除，不再另計

    stats = {
        "path": rel,
        "md_chars": len(md),
        "src_units": len(src_units),
        "missing_units": len(missing),
        "missing_examples": [x[:40] for x in missing[:3]],
        "table_cells": len(cells),
        "missing_cells": len(cell_missing),
        "extra_chars": extra,
        "expected_extra": expected_extra,
        "status": "ok" if not missing and not cell_missing and abs(extra) <= 3 else "warn",
    }
    return stats


def all_pages():
    pages = []
    for dp, _, fs in __import__("os").walk(RES / "資源"):
        if "index.html" in fs:
            pages.append(str(Path(dp).relative_to(RES)).replace("\\", "/"))
    return sorted(pages)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--path")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--json", help="輸出 JSON 報告")
    args = ap.parse_args()

    targets = [args.path] if args.path else (all_pages() if args.all else [])
    if not targets:
        raise SystemExit("請給 --path 或 --all")

    results = [check(t) for t in targets]
    ok = sum(1 for r in results if r["status"] == "ok")
    print(f"檢查 {len(results)} 頁：ok {ok}，warn {len(results)-ok}")
    for r in results:
        if r["status"] != "ok":
            print(f'  [{r["status"]}] {r["path"]}  缺區塊 {r.get("missing_units",0)}'
                  f' 缺格子 {r.get("missing_cells",0)} 多出字元 {r.get("extra_chars",0)}')
            for ex in r.get("missing_examples", [])[:2]:
                print(f"      缺：{ex}")
    if args.json:
        Path(args.json).write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
        print("報告 →", args.json)
    return 0 if ok == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
