#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""死神稱號：T3 稱號本體格式示範（玩家版＋工程紀錄）。

原文結構：頁首 → D/C/B/A/AA 五階（價格、能量池、技能樹、特性）→ 四棵技能樹（含破道／縛道分類）。
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "work" / "experiment" / "v6"
REL = "資源/稱號/戰士類/死神稱號"

sys.path.insert(0, str(ROOT / "build"))
import rule_digest as R  # noqa: E402

FIELD = re.compile(r"^(關鍵詞|專業|威力|價格|動作|消耗|成份|成分|射程|持續|效果|前提|本質|描述|特性|技能樹|特殊|目標|範圍|能量池|分類|武器基本屬性|武器特殊屬性|盔甲基本屬性|盔甲特殊屬性|啓動DC|強化前提|作者|加成|對抗|豁免)")
LEVEL = re.compile(r"^([DCBAS]{1,2})級\s*(.*)$")
TREE = re.compile(r"^([DCBAS]{1,2})級死神技能樹$")
CAT = re.compile(r"^(破道類|縛道類|斬術類|白打類|步法類|鬼道類)$")


def paras():
    b = R.parse_blocks(REL)
    return [(no, re.sub(r"\s+", " ", t).strip()) for no, _, t in b if t.strip()]


def main():
    rows = paras()
    # 切段：頁首 / 階級 / 技能樹
    head, levels, trees = [], [], []
    cur = None
    for no, t in rows:
        m_level = LEVEL.match(t)
        m_tree = TREE.match(t)
        if m_tree:
            cur = {"lv": m_tree.group(1), "title": t, "items": []}
            trees.append(cur)
            continue
        if m_level:
            cur = {"lv": m_level.group(1), "title": t, "items": []}
            levels.append(cur)
            continue
        if cur is None:
            head.append((no, t))
        else:
            cur["items"].append((no, t))

    out = [f"<h1>{html.escape(rows[0][1])}</h1>"]
    out += [f"<p>{html.escape(t)}</p>" for _, t in head[1:]]

    for lv in levels:
        out.append(f"<h2>{html.escape(lv['title'])}</h2>")
        buf = []
        for no, t in lv["items"]:
            if t.startswith("描述：") or t.startswith("特殊："):
                if buf:
                    out.append("<p>" + html.escape(" ".join(buf)) + "</p>")
                    buf = []
                out.append(f"<p><b>{html.escape(t.split('：')[0])}：</b>{html.escape(t.split('：', 1)[1] if '：' in t else '')}</p>")
            elif FIELD.match(t):
                if buf:
                    out.append("<p>" + html.escape(" ".join(buf)) + "</p>")
                    buf = []
                k, _, v = t.partition("：")
                out.append(f"<p><b>{html.escape(k)}：</b>{html.escape(v.strip())}</p>")
            else:
                buf.append(t)
        if buf:
            out.append("<p>" + html.escape(" ".join(buf)) + "</p>")

    out.append("<h2>技能樹</h2>")
    for tr in trees:
        out.append(f"<h3>{html.escape(tr['title'])}</h3>")
        items = tr["items"]
        i = 0
        cat = None
        while i < len(items):
            no, t = items[i]
            if CAT.match(t):
                cat = t
                out.append(f"<h4>{html.escape(t)}</h4>")
                i += 1
                continue
            if not FIELD.match(t) and len(t) < 40:
                title = t
                i += 1
                block = []
                while i < len(items) and not (not FIELD.match(items[i][1]) and len(items[i][1]) < 40):
                    block.append(items[i][1])
                    i += 1
                out.append(f"<h5>{html.escape(title)}</h5>")
                for b in block:
                    k, _, v = b.partition("：")
                    if v:
                        out.append(f"<p><b>{html.escape(k)}：</b>{html.escape(v.strip())}</p>")
                    else:
                        out.append(f"<p>{html.escape(b)}</p>")
                continue
            out.append(f"<p>{html.escape(t)}</p>")
            i += 1

    md = ["# 死神稱號：工程紀錄", "", "## 一、結構", "",
          "| 區段 | 段數 |", "|---|---:|",
          f"| 頁首 | {len(head)} |", f"| 階級 | {len(levels)} |", f"| 技能樹 | {len(trees)} |"]
    md += ["", "## 二、階級", "", "| 階級 | 段號 |", "|---|---|"]
    for lv in levels:
        md.append(f"| {lv['title']} | p{lv['items'][0][0] if lv['items'] else '—'} |")
    md += ["", "## 三、技能樹", "", "| 樹 | 段數 |", "|---|---:|"]
    for tr in trees:
        md.append(f"| {tr['title']} | {len(tr['items'])} |")
    md += ["", "## 四、驗證", "", "| 項目 | 結果 |", "|---|---|",
           "| 段落覆蓋 | 見檢查 |", "| 錯字更正 | 另列 |"]
    (BASE / "ENG-SHENSHI.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    tmpl = (ROOT / "reader" / "v6-preview" / "荷布回流" / "index.html").read_text(encoding="utf-8")
    head_h = tmpl.split("<main>")[0].replace("荷布的魔法作戰筆記（玩家版）", "死神稱號（玩家版）")
    tail = tmpl.split("</main>")[1]
    page = head_h + "<main>" + "".join(out) + "</main>" + tail
    page = re.sub(r"const CARDS = \{.*?\};", "const CARDS = {};", page, flags=re.S)
    d = ROOT / "reader" / "v6-preview" / "死神回流"
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(page, encoding="utf-8")
    print(f"senshi: levels={len(levels)} trees={len(trees)} paras={len(rows)}")


if __name__ == "__main__":
    main()
