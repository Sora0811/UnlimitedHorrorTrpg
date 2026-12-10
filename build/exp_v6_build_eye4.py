#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v6 組裝器：從 in/<頁名>.txt 切片組裝 out/<頁名>.md（不改一字）。

設計原則：
- 每個輸出區塊只由「一個 pN」決定，任何 pN 恰好使用一次。
- 內容一律取原文切片，不手抄；只做兩件事：
  (1) 升標題時移除分隔冒號（可計數）
  (2) 插入 Markdown 標記與空行（可辨識）
- 檔尾附「段號對照」與「轉換記帳」。
"""
from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp_v6_plans import NOTES, PLANS  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "work" / "experiment" / "v6"

STRIP = re.compile(r"[#>*`|\-—–―－=：:\s]")


def norm(t: str) -> Counter:
    return Counter(STRIP.sub("", t))


def parse_in(name: str) -> dict[int, str]:
    """回傳 {段號: 該段全文}。每段一行；非 [pN] 開頭的行視為上一段續行。"""
    text = (BASE / "in" / f"{name}.txt").read_text(encoding="utf-8")
    paras: dict[int, str] = {}
    cur = None
    for line in text.split("\n"):
        m = re.match(r"^\[p(\d+)\]\s?(.*)$", line)
        if m:
            cur = int(m.group(1))
            assert cur not in paras, f"段號重複：p{cur}"
            paras[cur] = m.group(2)
        elif line.strip() and cur is not None:
            paras[cur] += "\n" + line
    return paras


def split_head(text: str) -> tuple[str, str]:
    """以第一個冒號（全形或半形）切開「標題：內文」。"""
    idx_f = text.find("：")
    idx_h = text.find(":")
    cands = [i for i in (idx_f, idx_h) if i >= 0]
    if not cands:
        return text, ""
    i = min(cands)
    return text[:i], text[i + 1:].lstrip("\u3000 ")


def level_of(kind: str) -> int:
    return int(kind[1])


def build(name: str, plan: list[tuple[str, int]]) -> tuple[str, dict]:
    paras = parse_in(name)
    total = len(paras)

    # ---- 斷言一：每個 pN 恰好使用一次，且覆蓋全部段號 ----
    used = [p for _, p in plan]
    dup = [p for p, c in Counter(used).items() if c > 1]
    assert not dup, f"{name}: pN 重複使用 {sorted(dup)}"
    assert sorted(used) == list(range(1, total + 1)), (
        f"{name}: 段號未覆蓋 → 缺 {sorted(set(range(1, total + 1)) - set(used))} "
        f"多 {sorted(set(used) - set(range(1, total + 1)))}"
    )
    # 斷言一之二：順序不變（輸出順序 = 原文章節順序）
    assert used == sorted(used), f"{name}: pN 順序被打亂"

    blocks: list[tuple[str, list[str]]] = []
    locs: list[tuple[str, list[int]]] = []      # (輸出位置, 段號清單)
    cur_label = "前置欄位（頁首）"
    colons_removed = 0
    hash_added = 0

    # 同屬「欄位／規格行」的連續區塊緊貼（與既有 唐門 產出一致的排版），
    # 其餘區塊之間空一行；此為純排版差異，守恆驗證會忽略空白。
    TIGHT = ("field", "line")

    for kind, p in plan:
        raw = paras[p]
        assert raw.strip(), f"{name}: p{p} 為空段"
        if kind in ("h1", "h2", "h3", "h4"):
            lv = 1 if kind == "h1" else level_of(kind)
            assert lv in (1, 2, 3, 4)
            heading = raw
            blocks.append((kind, ["#" * lv + " " + heading]))
            hash_added += lv
            cur_label = f"`{'#' * lv} {heading}`" if lv > 1 else f"`# {heading}`"
            locs.append((cur_label, [p]))
        elif kind in ("h2p", "h3p", "h4p"):
            lv = level_of(kind)
            left, right = split_head(raw)
            assert right != raw, f"{name}: p{p} 無冒號可切"
            colons_removed += 1
            blocks.append((kind, ["#" * lv + " " + left]))
            hash_added += lv
            cur_label = f"`{'#' * lv} {left}`"
            locs.append((cur_label, [p]))
            if right:
                blocks.append(("para", [right]))
        elif kind in ("field", "line", "para"):
            blocks.append((kind, [raw]))
            if locs:
                locs[-1][1].append(p)
            else:
                locs.append((cur_label, [p]))
        else:
            raise ValueError(kind)

    # ---- 斷言二：內容多重集守恆（與驗證器同一套 STRIP） ----
    parts: list[str] = []
    prev = None
    for kind, lines in blocks:
        if parts:
            sep = "\n" if (prev in TIGHT and kind in TIGHT) else "\n\n"
            parts.append(sep)
        parts.append("\n".join(lines))
        prev = kind
    body = "".join(parts)
    src = Counter()
    for t in paras.values():
        src += norm(t)
    got = norm(body)
    missing = src - got
    extra = got - src
    assert not missing, f"{name}: 缺字元 {''.join(missing.elements())!r}"
    assert not extra, f"{name}: 多字元 {''.join(extra.elements())!r}"

    # ---- 段號對照 ----
    def rng(ns: list[int]) -> str:
        ns = sorted(ns)
        out, i = [], 0
        while i < len(ns):
            j = i
            while j + 1 < len(ns) and ns[j + 1] == ns[j] + 1:
                j += 1
            out.append(f"[p{ns[i]}]" if i == j else f"[p{ns[i]}]–[p{ns[j]}]")
            i = j + 1
        return "、".join(out)

    table = ["## 段號對照", "", "| 輸出位置 | 段號 |", "|---|---|"]
    for label, ns in locs:
        table.append(f"| {label} | {rng(ns)} |")

    h_counts = {f"h{i}": len(re.findall(rf"(?m)^{'#' * i}\s", body)) for i in (1, 2, 3, 4)}

    note = [
        "## 轉換記帳",
        "",
        f"- 原文段數：{total}（全部使用一次，無重複、無遺漏）",
        f"- 新增 `#`：{hash_added} 個（h1 {h_counts['h1']}／h2 {h_counts['h2']}／h3 {h_counts['h3']}／h4 {h_counts['h4']}）",
        f"- 移除分隔冒號：{colons_removed} 個（升標題時，標題與內文之間的那一個）",
        "- 移除之其他符號：0（未刪任何原文用字、標點、異體字、錯字）",
        "- 頁名重複：`# " + name.split("_")[-1] + "` 為 `#` 標題；原文 p1 同名行已作為標題本體使用，未另刪。",
    ]

    notes = NOTES.get(name, [])
    if notes:
        note += ["", "## 待確認（spec A-6）", ""]
        note += [f"- {n}" for n in notes]

    text = body + "\n\n---\n\n" + "\n".join(table) + "\n\n" + "\n".join(note) + "\n"
    stats = {
        "page": name,
        "paras": total,
        "missing": sum(missing.values()),
        "extra": sum(extra.values()),
        **h_counts,
        "colons_removed": colons_removed,
    }
    return text, stats


def main() -> None:
    only = sys.argv[1] if len(sys.argv) > 1 else ""
    names = [n for n in PLANS if only in n]
    assert names, f"沒有符合「{only}」的頁面"
    for name in names:
        text, st = build(name, PLANS[name])
        (BASE / "out" / f"{name}.md").write_text(text, encoding="utf-8")
        print(
            f"{name.split('_')[-1]:8s} 段{st['paras']:4d}  缺{st['missing']}  多{st['extra']}  "
            f"h1/{st['h1']} h2/{st['h2']} h3/{st['h3']} h4/{st['h4']}  移除冒號{st['colons_removed']}"
        )


if __name__ == "__main__":
    main()
