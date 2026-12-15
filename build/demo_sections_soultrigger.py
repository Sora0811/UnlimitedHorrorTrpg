#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""靈魂觸發者：分區段呈現示範（主體 + 7 個互斥分支）。

用法：python build/demo_sections_soultrigger.py
輸出：reader/v6-preview/靈魂觸發者回流/index.html ＋ 區段表 md
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
import rule_digest as R  # noqa: E402

REL = "資源/稱號/戰士類/靈魂觸發者"
SECTIONS = [
    (0, "主體（等級軸）", 1, 45, "主"),
    (1, "刀鋒（風格）", 45, 160, "分支"),
    (2, "戰刀（風格）", 160, 228, "分支"),
    (3, "撞針（風格）", 228, 307, "分支"),
    (4, "權杖（風格）", 307, 381, "分支"),
    (5, "加農（風格）", 381, 460, "分支"),
    (6, "大鐮（風格）", 460, 540, "分支"),
    (7, "戰斧（風格）", 540, 620, "分支"),
]
LV = re.compile(r"^([DCBAS]{1,2})\s*級")
PRICE = re.compile(r"[（(]\s*[A-Z]{1,2}\+\d+")


def main():
    paras = [(no, re.sub(r"\s+", " ", t).strip()) for no, _, t in R.parse_blocks(REL) if t.strip()]
    p = dict(paras)
    out = [f"<h1>{html.escape(p[1])}</h1>"]

    for idx, title, a, b, kind in SECTIONS:
        out.append(f"<h2>{html.escape(title)}</h2>")
        if kind == "分支":
            out.append('<p class="note">（與其他風格互斥，購買時擇一）</p>')
        for no in range(a, b):
            t = p.get(no)
            if not t:
                continue
            if t in ("魂力武器：", "技能樹："):
                out.append(f"<h3>{html.escape(t)}</h3>")
            elif LV.match(t) and PRICE.search(t):
                out.append(f"<h4>{html.escape(t)}</h4>")
            elif LV.match(t):
                out.append(f"<h3>{html.escape(t)}</h3>")
            elif PRICE.search(t) and len(t) < 50:
                out.append(f"<h4>{html.escape(t)}</h4>")
            else:
                out.append(f"<p>{html.escape(t)}</p>")

    tmpl = (ROOT / "reader" / "v6-preview" / "預言之子回流" / "index.html").read_text(encoding="utf-8")
    head = tmpl.split("<main>")[0].replace("預言之子（玩家版）", "靈魂觸發者（玩家版・分區段）")
    tail = tmpl.split("</main>")[1]
    page = head + "<main>" + "".join(out) + "</main>" + tail
    page = re.sub(r"const CARDS = \{.*?\};", "const CARDS = {};", page, flags=re.S)
    d = ROOT / "reader" / "v6-preview" / "靈魂觸發者回流"
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(page, encoding="utf-8")

    # 區段表
    md = ["# 靈魂觸發者：區段表", "",
          f"- 原文：`{REL}`（{len(paras)} 段）", "",
          "| # | 區段 | 類型 | 段號範圍 | 內部結構 |", "|---|---|---|---|---|"]
    for idx, title, a, b, kind in SECTIONS:
        inner = "D/C/B/A 等級軸＋技能樹" if kind == "主" else "魂力武器（D–A 形制）＋專屬技能樹"
        md.append(f"| {idx} | {title} | {kind} | p{a}–p{b-1} | {inner} |")
    md += ["", "## 互斥關係", "", "分支 1–7 為 7 選 1（原文 p7：「你需從以下幾個魂力風格中選擇一個獲得」）。", "",
           "## 待確認", "", "- 分支互斥是否影響額度", "- 武器形制 D–A 是否計入額度", "- 主體等級是否限制分支形制上限"]
    (ROOT / "work" / "experiment" / "v6" / "SECTIONS-靈魂觸發者.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"生成 {d/'index.html'}；區段 {len(SECTIONS)}")


if __name__ == "__main__":
    main()
