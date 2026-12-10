#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v6 組裝器：以切片方式把 in/<頁名>.txt 轉成 out/<頁名>.md。

硬規則：
  - 只用原文段落切片，不改一字
  - 升標題時只移除「段落尾端（或標題後）的那一個分隔冒號」
  - 每個 pN 恰用一次、全覆蓋、順序不遞減（斷言）
  - 輸出前先做字元多重集守恆自檢（與 build/exp_v6_verify.py 同一套 norm）
"""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent          # work/experiment/v6
STRIP = re.compile(r"[#>*`|\-—–―－=：:\s]")
COLONS = "：:"


def norm(t: str) -> Counter:
    return Counter(STRIP.sub("", t))


def load(name: str):
    raw = (BASE / "in" / f"{name}.txt").read_text(encoding="utf-8")
    paras: dict[int, str] = {}
    order: list[int] = []
    for line in raw.splitlines():
        m = re.match(r"^\[p(\d+)\]\s?(.*)$", line)
        if not m:
            continue
        n = int(m.group(1))
        assert n not in paras, f"p{n} 重複出現於原文"
        paras[n] = m.group(2)
        order.append(n)
    assert order == list(range(1, len(order) + 1)), "原文段號不連續"
    return paras, order, raw


def strip_tail_colon(s: str):
    if s and s[-1] in COLONS:
        return s[:-1], True
    return s, False


def split_head(s: str):
    """把「標題：內文」切成兩半（只用第一個全形冒號）。"""
    i = s.find("：")
    assert i > 0, "hs 需要一個全形冒號"
    return s[:i], s[i + 1:], True


def build(name: str, spec, title_note: str, confirm_notes: list[str]):
    paras, order, raw = load(name)
    total = len(order)
    blocks: list[tuple[str, str, int]] = []     # (kind, text, pnum)
    used: list[int] = []
    colons = 0
    heads = {"h1": 0, "h2": 0, "h3": 0, "h4": 0}

    for item in spec:
        kind = item[0]
        if kind == "b" and len(item) == 3:
            for p in range(item[1], item[2] + 1):
                blocks.append(("b", paras[p], p))
                used.append(p)
            continue

        p = item[1]
        assert p in paras, f"{name}: p{p} 不存在"
        text = paras[p]
        used.append(p)

        if kind == "b":
            blocks.append(("b", text, p))
        elif kind == "h1":
            body, removed = strip_tail_colon(text)
            colons += removed
            blocks.append(("h1", body, p))
            heads["h1"] += 1
        elif kind in ("h2", "h3", "h4"):
            body, removed = strip_tail_colon(text)
            colons += removed
            blocks.append((kind, body, p))
            heads[kind] += 1
        elif kind in ("hs3", "hs4"):             # 「標題：內文」→ hN + 內文
            lvl = kind[-1]
            head, body, removed = split_head(text)
            colons += removed
            blocks.append((f"h{lvl}", head, p))
            heads[f"h{lvl}"] += 1
            blocks.append(("b", body, p))
        else:
            raise AssertionError(f"未知 kind: {kind}")

    # ---- 斷言：恰用一次、全覆蓋、順序不遞減 ----
    assert len(used) == len(set(used)), "有段落被重複使用"
    assert set(used) == set(range(1, total + 1)), \
        f"未全覆蓋：缺 {sorted(set(range(1, total + 1)) - set(used))}"
    assert used == sorted(used), "段落順序遞減"
    assert len(used) == total, f"使用段數 {len(used)} != 原文 {total}"
    assert heads["h1"] == 1, "h1 必須恰好一個"

    # ---- 組裝本體 ----
    prefixes = {"h1": "# ", "h2": "## ", "h3": "### ", "h4": "#### "}
    lines = [prefixes.get(k, "") + t for k, t, _ in blocks]
    body_md = "\n\n".join(lines) + "\n"

    # ---- 斷言：字元守恆自檢 ----
    src = norm(re.sub(r"(?m)^\[p\d+\]\s*", "", re.sub(r"(?m)^#.*$", "", raw)))
    out = norm(body_md)
    missing, extra = src - out, out - src
    assert not missing, f"缺字：{sorted(missing.items())}"
    assert not extra, f"多字：{sorted(extra.items())}"

    # ---- 段號對照（依標題切塊）----
    rows: list[list] = []
    for kind, text, p in blocks:
        if kind != "b":
            rows.append([prefixes[kind] + text, p, p])
        elif rows:
            rows[-1][2] = max(rows[-1][2], p)
        else:
            rows.append(["（頁首）", p, p])

    def rng(lo: int, hi: int) -> str:
        return f"[{lo}]" if lo == hi else f"[{lo}]–[{hi}]"

    mapping = "\n".join(f"| `{lab}` | {rng(lo, hi)} |" for lab, lo, hi in rows)

    head_total = sum(heads.values())
    appendix = (
        "---\n\n## 段號對照\n\n"
        "| 輸出位置 | 段號 |\n|---|---|\n"
        f"{mapping}\n\n"
        "## 轉換記帳\n\n"
        f"- 原文段數：{total}（全部使用一次，無重複、無遺漏、順序不遞減）\n"
        f"- 新增 `#`：{head_total} 個（h1 {heads['h1']}／h2 {heads['h2']}／"
        f"h3 {heads['h3']}／h4 {heads['h4']}）\n"
        f"- 移除分隔冒號：{colons} 個（升標題時，標題與內文之間的那一個）\n"
        "- 移除之其他符號：0（未刪任何原文用字、標點、異體字、錯字、空格）\n"
        "- 新增之其他字元：0（標題文字全部取自原段落，未自創名稱）\n"
        f"- 頁名處理：{title_note}\n\n"
        "## 待確認（spec A-6）\n\n"
        + "\n".join(f"- {c}" for c in confirm_notes)
        + "\n"
    )

    out_path = BASE / "out" / f"{name}.md"
    out_path.write_text(body_md + "\n" + appendix, encoding="utf-8")
    print(f"寫入 {out_path.name}｜段 {total}｜h1 {heads['h1']} h2 {heads['h2']} "
          f"h3 {heads['h3']} h4 {heads['h4']}｜移除冒號 {colons}")
    return mapping, heads, total, colons
