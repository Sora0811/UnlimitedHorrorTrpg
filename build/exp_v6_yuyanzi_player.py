#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""預言之子（稱號）玩家版：由原文段落直接生成，不改字。"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
import rule_digest as R  # noqa: E402


def main():
    rel = "資源/稱號/技巧類/預言之子"
    b = R.parse_blocks(rel)
    p = {no: re.sub(r"\s+", " ", t).strip() for no, _, t in b if t.strip()}

    out = [f"<h1>{html.escape(p[1])}</h1>", f"<p>{html.escape(p[2])}</p>"]

    # 三級：級名段 + 內容
    levels = [("D", 3, 7), ("C", 7, 12), ("B", 12, 16)]
    for lv, a, bnd in levels:
        out.append(f"<h2>{html.escape(p[a])}</h2>")
        for i in range(a + 1, bnd):
            if i in p:
                out.append(f"<p>{html.escape(p[i])}</p>")

    out.append(f"<h2>{html.escape(p[16])}</h2>")
    # d 級技能 p17–p25 / c 級 p26–p30 / b 級 p31–p36
    groups = [("d 級", 17, 26), ("c 級", 26, 31), ("b 級", 31, 37)]
    for title, a, bnd in groups:
        out.append(f"<h3>{html.escape(p[a])}</h3>")
        i = a + 1
        while i < bnd:
            t = p.get(i, "")
            # 技能名＋價格行（含「， D+600」或「 1000」）
            m = re.match(r"^(.+?)[，,]?\s*([A-Z]{1,2}\+\d+|\d+)$", t)
            if m:
                out.append(f"<h4>{html.escape(t)}</h4>")
            elif i + 1 <= bnd and "::" not in t:
                out.append(f"<p>{html.escape(t)}</p>")
            i += 1

    tmpl = (ROOT / "reader" / "v6-preview" / "劍魔回流" / "index.html").read_text(encoding="utf-8")
    head = tmpl.split("<main>")[0].replace("劍魔魔導書（玩家版）", "預言之子（玩家版）")
    tail = tmpl.split("</main>")[1]
    page = head + "<main>" + "".join(out) + "</main>" + tail
    page = re.sub(r"const CARDS = \{.*?\};", "const CARDS = {};", page, flags=re.S)
    d = ROOT / "reader" / "v6-preview" / "預言之子回流"
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(page, encoding="utf-8")
    print("生成", d / "index.html")


if __name__ == "__main__":
    main()
