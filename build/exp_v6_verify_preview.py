#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""驗證劍魔玩家版：段落覆蓋、跨頁引用內容、工程註記殘留、純文字複製模擬。"""
from __future__ import annotations

import html as H
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "work" / "experiment" / "v6"
PAGE = ROOT / "reader" / "v6-preview" / "劍魔回流" / "index.html"
JIANMO = "資源_魔導書_劍魔魔導書"
GZ = "資源_魔導書_魔導書總綱"


def paras(book: str) -> dict[int, str]:
    t = (BASE / "in" / f"{book}.txt").read_text(encoding="utf-8")
    return {int(m.group(1)): m.group(2).strip() for m in re.finditer(r"^\[p(\d+)\]\s*(.+)$", t, re.M)}


def text_of(html_text: str, keep_lines: bool = False) -> str:
    t = re.sub(r"<script.*?</script>", "", html_text, flags=re.S)
    t = re.sub(r"<[^>]+>", "", t)
    if keep_lines:
        return re.sub(r"[ \t]+", " ", re.sub(r"\n{3,}", "\n\n", t)).strip()
    return re.sub(r"\s+", "", t)


def main():
    page = PAGE.read_text(encoding="utf-8")
    body = page.split("<main>")[1].split("</main>")[0]
    plain = text_of(body)
    ok = True

    # 1) 段落覆蓋
    src = paras(JIANMO)
    miss = []
    for no, txt in src.items():
        t = re.sub(r"\s+", "", txt)
        probe = t[:18]
        if probe in plain:
            continue
        # 「名稱：說明」→ 比對冒號後內容
        m = re.match(r"^([^：:]{2,12})[：:](.*)$", t)
        if m and re.sub(r"\s+", "", m.group(2))[:14] in plain:
            continue
        # 純名稱行 → 名稱應以標題形式存在
        if len(t) <= 12 and t.rstrip("：:") in plain:
            continue
        miss.append(no)
    print(f"[段落覆蓋] 缺 {len(miss)} 段：{miss[:12]}")
    ok &= not miss

    # 2) 跨頁引用：逐項比對 CARDS 與總綱原文
    cards = json.loads(re.search(r"const CARDS = (\{.*?\});", page, re.S).group(1))
    gz = paras(GZ)
    bad = []
    for key, c in cards.items():
        name, lv = key.split("@")
        probe = re.sub(r"\s+", "", c["text"])[:16]
        if probe not in re.sub(r"\s+", "", "".join(gz.values())):
            bad.append(key)
        if name not in c["text"]:
            bad.append(key + "(名稱不符)")
    print(f"[跨頁引用] 比對 {len(cards)} 項，異常 {len(bad)}：{bad[:6]}")
    ok &= not bad

    # 3) 工程註記殘留
    leak = [k for k in ("跨頁引用", "段號", "來源", "《魔導書總綱》", "p16", "總綱 p")]
    found = {k: plain.count(k) for k in leak if plain.count(k)}
    print(f"[工程註記] {found or '無殘留'}")
    ok &= not found

    # 4) B/A 不應出現魔術甲冑
    print(f"[特性替換] 魔術甲冑出現 {plain.count('魔術甲冑')} 次（應為 1，只在『額外特性』說明）")

    # 5) 純文字複製模擬（D 級）
    m = re.search(r"<h2>D 級[^<]*</h2>(.*?)(?=<h2>)", body, re.S)
    seg = m.group(1)
    seg = re.sub(r"<(h3|h4)[^>]*>", r"\n## ", seg)
    seg = re.sub(r"<p>", "\n", seg)
    copy = text_of(seg, keep_lines=True)
    print("\n[複製模擬 D 級]\n" + copy[:420])
    print("\n結果:", "PASS" if ok else "FAIL")


if __name__ == "__main__":
    main()
