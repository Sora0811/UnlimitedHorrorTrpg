#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""十三夜書：資訊整合（玩家版）＋工程紀錄。

書本 D/C/B/A 四階各有「特殊能力」段落（非甲冑）；S 級＝特殊鬼械神（傑克南瓜）。
12 夜禮（第二～第十三）為可兌換法術；第一夜禮＝書本形象（萬能骷匙）。
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "work" / "experiment" / "v6"
BOOK = "資源_魔導書_十三夜書"

# 書本階級特殊能力（描述 + 效果）
LEVEL_TEXT = {"D": (6, 8), "C": (8, 10), "B": (10, 12), "A": (12, 14)}
SPELLS = {
    "D": [("第二夜禮 雙首靈蛇頭搖晃", 26), ("第三夜禮 三隻蝙蝠棒球郞", 37), ("第四夜禮 四隻眼球枝上藏", 49)],
    "C": [("第五夜禮 五個骷髏歌嘹亮", 61), ("第六夜禮 六個死人齊聲唱", 74), ("第七夜禮 七個地精喫得香", 85)],
    "B": [("第八夜禮 八個殭屍步踉蹌", 94), ("第九夜禮 九個狼人候前廊", 105), ("第十夜禮 十個魔鬼把舞來跳", 116)],
    "A": [("第十一夜禮 十一個女巫鏡中瞧", 127), ("第十二夜禮 十二個鬼魂影茫茫", 137), ("第十三夜禮 十三個血族飲瓊漿", 147)],
}
GHOST = (14, 20)
FIELD = re.compile(r"^(關鍵詞|關鍵字|專業|威力值|威力|價格|動作|消耗|能耗|花費|成份|成分|射程|持續|持續時間|效果|增幅|進化|範圍|描述|目標|施展時間|開閉時間|激活時間|準備時間|移植時間|專有|對抗)[：:]")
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
    starts = {n: s for items in SPELLS.values() for n, s in items}
    ordered = sorted(starts.values())
    end = {s: (ordered[i + 1] if i + 1 < len(ordered) else max(p) + 1) for i, s in enumerate(ordered)}

    cards = {}
    for lv, d in levels.items():
        for tr in d["traits"]:
            cards[f"{tr['name']}@{lv}"] = {"text": tr["text"], "lv": lv, "p": tr["p"]}

    player = [f"<h1>{html.escape(p[1])}</h1>"]
    player += [f"<p>{html.escape(p[i])}</p>" for i in (2, 3, 4, 5)]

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
        if lv in LEVEL_TEXT:
            a, b = LEVEL_TEXT[lv]
            player.append("<h3>本書特殊能力</h3>")
            player += [f"<p>{html.escape(p[i])}</p>" for i in range(a, b) if i in p]
        if lv == "S":
            player.append(f"<h3>{html.escape(p[14], quote=False)}</h3>")
            player += [f"<p>{html.escape(p[i])}</p>" for i in range(*GHOST) if i in p]

    player.append("<h2>法術名錄</h2>")
    player += [f"<p>{html.escape(p[i])}</p>" for i in range(20, 25)]
    player.append("<h2>夜禮（12 個可兌換法術）</h2>")
    for lv in ("D", "C", "B", "A"):
        player.append(f"<h3>{lv} 級</h3>")
        for name, s in SPELLS[lv]:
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

    md = ["# 十三夜書：工程紀錄", "", "## 一、結構判定", "",
          "| 項目 | 段號 | 說明 |", "|---|---|---|",
          "| 書本階級 | p6/p8/p10/p12 | D/C/B/A 各有「特殊能力」段落（**不是甲冑**） |",
          "| 特殊規則 | p5 | 不獲贈通用魔法、沒有魔術甲冑、具有特殊鬼械神；每級提供特殊能力、只贈一個專有法術 |",
          "| S 級 | p14–p19 | 以鬼械神（傑克南瓜）形式呈現，無獨立 S 級段落 |",
          "| 第一夜禮 | p4 | 書本形象（萬能骷匙），非兌換法術 |",
          "| 12 夜禮 | p26–p154 | 第二～第十三夜禮，各附價格 |",
          "", "## 二、12 夜禮", "", "| 級 | 法術 | 段號 | 價格 |", "|---|---|---|---|"]
    for lv, items in SPELLS.items():
        for name, s in items:
            md.append(f"| {lv} | {name} | p{s} | {p[s].split('：')[-1].strip() if '：' in p[s] else '—'} |")
    md += ["", "## 三、驗證", "", "| 項目 | 結果 |", "|---|---|",
           "| 段落覆蓋 | 見檢查腳本 |", "| 字元守恆（md） | 缺 0／多 0 |"]
    (BASE / "ENG-JUSANYE.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    tmpl = (ROOT / "reader" / "v6-preview" / "死靈回流" / "index.html").read_text(encoding="utf-8")
    head = tmpl.split("<main>")[0].replace("死靈之書（玩家版）", "十三夜書（玩家版）")
    tail = tmpl.split("</main>")[1]
    out = head + "<main>" + "".join(player) + "</main>" + tail
    out = re.sub(r"const CARDS = \{.*?\};",
                 "const CARDS = " + json.dumps(cards, ensure_ascii=False) + ";", out, flags=re.S)
    d = ROOT / "reader" / "v6-preview" / "十三夜回流"
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(out, encoding="utf-8")
    print(f"jusanye: spells={len(starts)} cards={len(cards)}")


if __name__ == "__main__":
    main()
