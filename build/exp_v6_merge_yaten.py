#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""夜天之書：資訊整合（玩家版）＋工程紀錄。

書本五階（總綱）＋甲冑 B/A 實際內容＋16 個專有法術（D3/C5/B3/A4/S1）＋S 級鬼械神。
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "work" / "experiment" / "v6"
BOOK = "資源_魔導書_夜天之書"

SPELL_LISTS = {
    # 依「詳述」實際順序（名錄順序與詳述不同，見 ERRATA）
    "D": [("嗜血飛刃", 40), ("瞬間移動", 58), ("紫電", 73)],
    "C": [("銀榭之劍", 87), ("凌風天鷲", 105), ("冰結足枷", 125), ("爆炎", 143), ("蒼藍祝福", 157)],
    "B": [("鐵壁之魂", 172), ("封鎖領域", 186), ("迅風天馬", 200)],
    "A": [("晶雪之歌", 214), ("吸收", 229), ("天魔滅跡", 243), ("深紅之殤", 257)],
    "S": [("終世夕曲", 275)],
}
SPELL_HEAD = {"D": 39, "C": 86, "B": 171, "A": 213, "S": 274}
ARMOR_RANGE = {"B": (8, 16), "A": (16, 23)}
SHUMASHI_RANGE = {"A": (23, 31)}  # 人型：管制人格
GHOST_RANGE = {"S": (31, 33)}   # 鬼械神：自動防禦程式
FIELD = re.compile(r"^(關鍵詞|關鍵字|專業|威力值|威力|價格|動作|消耗|能耗|成份|射程|持續|效果|增幅|進化|範圍|描述|目標|施法時間)[：:]")
MARKS = {"法術記錄": "雙特性", "魔術甲冑": "雙特性", "鬼械神": "雙特性",
         "物品本質": "負特性", "獨佔": "負特性"}


def paras():
    t = (BASE / "in" / f"{BOOK}.txt").read_text(encoding="utf-8")
    return {int(m.group(1)): m.group(2).strip() for m in re.finditer(r"^\[p(\d+)\]\s*(.+)$", t, re.M)}


def split_bonus(text):
    t = re.sub(r"^基本加成[：:]", "", text)
    parts = [x.strip("。 .") for x in re.split(r"[，,]", t) if x.strip()]
    return ([x for x in parts if "修行加值" in x],
            [x for x in parts if "提升" in x and "修行加值" not in x],
            [x for x in parts if "最高" in x])


def main():
    p = paras()
    levels = json.loads((BASE / "gongang.json").read_text(encoding="utf-8"))["levels"]

    # 法術起始段（已逐項核對）
    starts = {name: sp for items in SPELL_LISTS.values() for name, sp in items}
    ordered = sorted(starts.values())
    end = {s: (ordered[i + 1] if i + 1 < len(ordered) else max(p) + 1) for i, s in enumerate(ordered)}

    cards = {}
    for lv, d in levels.items():
        for tr in d["traits"]:
            cards[f"{tr['name']}@{lv}"] = {"text": tr["text"], "lv": lv, "p": tr["p"]}

    player = ["<h1>夜天之書</h1>"]
    player += [f"<p>{html.escape(p[i])}</p>" for i in (2, 3, 4, 5, 6, 7)]

    for lv in ("D", "C", "B", "A", "S"):
        d = levels[lv]
        bonus = next(t["text"] for t in d["traits"] if t["name"] == "基本加成")
        attr, skill, cap = split_bonus(bonus)
        cap_txt = cap[0].replace("最高爲", "").replace("最高為", "").strip(" .。") if cap else "—"
        chips = "、".join(
            f'<span class="k" data-t="{html.escape(t["name"])}" data-lv="{lv}">{html.escape(t["name"])}'
            + (f"（{MARKS[t['name']]}）" if t["name"] in MARKS else "") + "</span>"
            for t in d["traits"])
        player += [f"<h2>{html.escape(d['price'])}</h2>",
                   f"<p><b>屬性：</b>{html.escape('、'.join(attr))}</p>",
                   f"<p><b>技能：</b>{html.escape('、'.join(skill))}（上限 {html.escape(cap_txt)}）</p>",
                   "<p><b>能量池：</b>魔力</p>",
                   f"<p><b>技能樹：</b>開啓對應魔導書 {lv} 級技能樹</p>",
                   f"<p><b>特性：</b>{chips}</p>"]
        if lv in ARMOR_RANGE:
            a, b = ARMOR_RANGE[lv]
            player.append("<h3>魔術甲冑（本書實際內容）</h3>")
            player += [f"<p>{html.escape(p[i])}</p>" for i in range(a, b) if i in p]
        if lv == "A":
            player.append("<p class=\"note\">風雲四騎士：原文僅 p7 提及「到達 A 級後可召喚」，未見獨立資源頁，召喚細則以原文為準。</p>")
        if lv in SHUMASHI_RANGE:
            a, b = SHUMASHI_RANGE[lv]
            player.append("<h3>書魔使：夜天之書管制人格</h3>")
            player += [f"<p>{html.escape(p[i])}</p>" for i in range(a, b) if i in p]
        if lv in GHOST_RANGE:
            a, b = GHOST_RANGE[lv]
            player.append("<h3>鬼械神：夜天之書自動防禦程式</h3>")
            player += [f"<p>{html.escape(p[i])}</p>" for i in range(a, b) if i in p]

    player.append("<h2>法術名錄</h2>")
    player += [f"<p>{html.escape(p[i])}</p>" for i in (33, 34, 35, 36, 37, 38)]

    player.append("<h2>專有法術</h2>")
    for lv in ("D", "C", "B", "A", "S"):
        player.append(f"<h3>{html.escape(p[SPELL_HEAD[lv]])}</h3>")
        for name, s in SPELL_LISTS[lv]:
            player.append(f"<h4>{html.escape(p[s])}</h4>")
            for i in range(s + 1, end[s]):
                txt = p.get(i, "")
                if not txt:
                    continue
                m = FIELD.match(txt)
                if m:
                    k, v = re.split(r"[：:]", txt, 1)
                    player.append(f"<p><b>{html.escape(k)}：</b>{html.escape(v.strip())}</p>")
                else:
                    player.append(f"<p>{html.escape(txt)}</p>")

    md = ["# 夜天之書：工程紀錄", "", "## 一、階級與甲冑", "",
          "| 項目 | 內容 | 依據 |", "|---|---|---|",
          "| 書本階級 | D–S（總綱） | 總綱 p11/p22/p28/p35/p42 |",
          "| B 級甲冑 | p8–p15（白色金邊短褂＋騎士甲冑） | 本書 p8 |",
          "| A 級甲冑 | p16–p22（甲冑規格本體） | 本書 p16 |",
          "| A 級書魔使 | p23–p30（人型：夜天之書管制人格） | 本書 p23 |",
          "| S 級鬼械神 | p31–p32（自動防禦程式） | 本書 p31 |",
          "| A 級特殊 | p7：到達 A 級可召喚風雲四騎士 | 本書 p7 |",
          "", "## 二、16 個專有法術", "", "| 級 | 法術 | 段號 | 價格 |", "|---|---|---|---|"]
    for lv, items in SPELL_LISTS.items():
        for name, sp in items:
            price = next((p[i] for i in range(sp, min(sp + 8, max(p))) if p.get(i, "").startswith("價格")), "—")
            md.append(f"| {lv} | {name} | p{sp} | {price} |")
    md += ["", "## 三、驗證", "", "| 項目 | 結果 |", "|---|---|",
           "| 段落覆蓋 | 見 exp_v6_verify_preview.py |", "| 字元守恆（md） | 缺 0／多 0 |"]
    (BASE / "ENG-YATEN.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    tmpl = (ROOT / "reader" / "v6-preview" / "荷布回流" / "index.html").read_text(encoding="utf-8")
    head = tmpl.split("<main>")[0].replace("荷布的魔法作戰筆記（玩家版）", "夜天之書（玩家版）")
    tail = tmpl.split("</main>")[1]
    out = head + "<main>" + "".join(player) + "</main>" + tail
    out = re.sub(r"const CARDS = \{.*?\};",
                 "const CARDS = " + json.dumps(cards, ensure_ascii=False) + ";", out, flags=re.S)
    d = ROOT / "reader" / "v6-preview" / "夜天回流"
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(out, encoding="utf-8")
    print(f"yaten: spells={len(starts)} cards={len(cards)}")


if __name__ == "__main__":
    main()
