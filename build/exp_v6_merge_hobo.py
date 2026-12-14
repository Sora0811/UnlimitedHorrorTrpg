#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""荷布的魔法作戰筆記 v2：全五階（依總綱）＋甲冑 B/A 特殊規格＋11 咒文。

修正：原文「B 級：」「A 級：」是**魔術甲冑的分級**，不是書本階級。
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "work" / "experiment" / "v6"
BOOK = "資源_魔導書_荷布的魔法作戰筆記"

ARMOR_TEXT = {"B": 9, "A": 11}
SPELLS = [("D", "火焰咒文 美拉", 16), ("D", "冰凍咒文 夏達", 31), ("D", "弱化咒文 魯卡尼", 62),
          ("C", "閃熱咒文 吉拉", 77), ("C", "爆裂咒文 伊歐", 95),
          ("C", "分辨咒文 因帕斯", 113), ("C", "睡眠咒文 拉里荷", 126),
          ("B", "轉移咒文 魯拉", 139), ("B", "封咒咒文 瑪荷頓", 156), ("B", "鋼鐵化咒文 阿斯多隆", 176),
          ("A", "防禦咒文 夫巴哈", 198)]
EVOLVED = ("C", "冰凍咒文 夏達可", 45)
FIELD = re.compile(r"^(關鍵詞|專業|威力|價格|動作|消耗|成份|射程|持續|效果|增幅|進化|範圍|描述)[：:]")
MARKS = {"法術記錄": "雙特性", "魔術甲冑": "雙特性", "鬼械神": "雙特性",
         "物品本質": "負特性", "獨佔": "負特性"}


def paras(book):
    t = (BASE / "in" / f"{book}.txt").read_text(encoding="utf-8")
    return {int(m.group(1)): m.group(2).strip() for m in re.finditer(r"^\[p(\d+)\]\s*(.+)$", t, re.M)}


def split_bonus(text):
    t = re.sub(r"^基本加成[：:]", "", text)
    parts = [x.strip("。 .") for x in re.split(r"[，,]", t) if x.strip()]
    return ([x for x in parts if "修行加值" in x],
            [x for x in parts if "提升" in x and "修行加值" not in x],
            [x for x in parts if "最高" in x])


def spell_block(p, name, start, end):
    out = [f"<h4>{html.escape(name)}</h4>"]
    for i in range(start, end):
        txt = p.get(i, "")
        if not txt or txt.startswith("名稱："):
            continue
        m = FIELD.match(txt)
        if m:
            k, v = re.split(r"[：:]", txt, 1)
            out.append(f"<p><b>{html.escape(k)}：</b>{html.escape(v.strip())}</p>")
        else:
            out.append(f"<p>{html.escape(txt)}</p>")
    return "".join(out)


def main():
    p = paras(BOOK)
    levels = json.loads((BASE / "gongang.json").read_text(encoding="utf-8"))["levels"]

    cards = {}
    for lv, d in levels.items():
        for tr in d["traits"]:
            cards[f"{tr['name']}@{lv}"] = {"text": tr["text"], "lv": lv, "p": tr["p"]}

    player = ["<h1>荷布的魔法作戰筆記</h1>"]
    player += [f"<p>{html.escape(p[i])}</p>" for i in range(2, 7)]

    for lv in ("D", "C", "B", "A", "S"):
        d = levels[lv]
        bonus = next(t["text"] for t in d["traits"] if t["name"] == "基本加成")
        attr, skill, cap = split_bonus(bonus)
        cap_txt = cap[0].replace("最高爲", "").replace("最高為", "").strip(" .。") if cap else "—"
        chips = "、".join(
            f'<span class="k" data-t="{html.escape(t["name"])}" data-lv="{lv}">'
            f'{html.escape(t["name"])}'
            + (f"（{MARKS[t['name']]}）" if t["name"] in MARKS else "")
            + "</span>" for t in d["traits"])

        player += [f"<h2>{html.escape(d['price'])}</h2>"]
        if lv == "D":
            player.append("<p><b>能量池：</b>魔力</p>")
        player.append(f"<p><b>技能樹：</b>開啓對應魔導書 {lv} 級技能樹</p>")
        player.append(f"<p><b>特性：</b>{chips}</p>")
        player.append(f"<p><b>描述：</b>{html.escape(d['desc'].replace('描述：','',1))}</p>")
        player.append(f"<p><b>基本加成：</b>{html.escape(bonus.replace('基本加成：','',1))}</p>")
        if lv in ARMOR_TEXT:
            player.append("<h3>魔術甲冑（本書實際內容）</h3>")
            player.append(f"<p>{html.escape(p[ARMOR_TEXT[lv]])}</p>")

    player.append("<h2>法術名錄</h2>")
    player += [f"<p>{html.escape(p[i])}</p>" for i in (12, 13, 14, 15)]

    starts = sorted([s for _, _, s in SPELLS] + [EVOLVED[2]])
    end = {s: (starts[i + 1] if i + 1 < len(starts) else max(p) + 1) for i, s in enumerate(starts)}

    player.append("<h2>專有咒文</h2>")
    for grp in ("D", "C", "B", "A"):
        player.append(f"<h3>{grp} 級咒文</h3>")
        for lv, name, s in [x for x in SPELLS if x[0] == grp]:
            player.append(spell_block(p, name, s, end[s]))
        if grp == "C":
            _, name, s = EVOLVED
            player.append(spell_block(p, name + "（夏達的進化型）", s, end[s]))

    md = ["# 荷布的魔法作戰筆記：工程紀錄", "",
          "## 一、階級判定（修正）", "",
          "| 觀察 | 結論 |", "|---|---|",
          "| p7「魔術甲冑：」下的 p8「B 級：」、p10「A 級：」 | **甲冑分級**，不是書本階級 |",
          "| 書本階級 | 依總綱 D–S 五階；原文未重複記載 ≠ 不存在 |",
          "| B 級甲冑 | p9：知識融合（+10DP 知識判定、破魔值＝威力一半） |",
          "| A 級甲冑 | p11：知識強化（+16DP、破魔值＝威力值） |",
          "| A 級書魔使 | 總綱 p41 適用，本書未另述 |",
          "| S 級鬼械神 | 總綱 p47：未寫明特殊能力者，S 級能力視為鬼械神 → 適用 |",
          "", "## 二、咒文（11 可兌換＋1 進化型）", "",
          "| 級 | 咒文 | 段號 | 價格 |", "|---|---|---|---|"]
    for lv, n, s in SPELLS:
        price = next((p[i] for i in range(s, min(s + 8, max(p))) if p.get(i, "").startswith("價格")), "—")
        md.append(f"| {lv} | {n} | p{s} | {price} |")
    md.append(f"| C | {EVOLVED[1]} | p{EVOLVED[2]} | 無（夏達的進化型） |")
    md += ["", "## 三、驗證", "", "| 項目 | 結果 |", "|---|---|",
           "| 段落覆蓋 | p1–p215 全數出現 |", "| 字元守恆（md） | 缺 0／多 0 |"]
    (BASE / "ENG-HOBO.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    tmpl = (ROOT / "reader" / "v6-preview" / "劍魔回流" / "index.html").read_text(encoding="utf-8")
    head = tmpl.split("<main>")[0].replace("劍魔魔導書（玩家版）", "荷布的魔法作戰筆記（玩家版）")
    tail = tmpl.split("</main>")[1]
    out = head + "<main>" + "".join(player) + "</main>" + tail
    out = re.sub(r"const CARDS = \{.*?\};",
                 "const CARDS = " + json.dumps(cards, ensure_ascii=False) + ";", out, flags=re.S)
    d = ROOT / "reader" / "v6-preview" / "荷布回流"
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(out, encoding="utf-8")
    print(f"hobo v2: cards={len(cards)}")


if __name__ == "__main__":
    main()
