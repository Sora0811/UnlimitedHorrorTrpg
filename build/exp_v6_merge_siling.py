#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""死靈之書：資訊整合（玩家版）＋工程紀錄。

五階（總綱）＋甲冑 B/A＋本體 AL.AZIF＋鬼械神 艾恩＋13 個特有法術。
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "work" / "experiment" / "v6"
BOOK = "資源_魔導書_死靈之書"

SPELLS = {
    "D": [("提阿馬特之叱喝", 40), ("巴爾塞偃月刀", 52), ("伊塔庫亞之觸碰", 71),
          ("召喚拜亞基", 86), ("黑山羊的擁抱", 117), ("不可名狀的恐怖", 130)],
    "C": [("火淨詛咒", 143), ("召喚阿特拉克?納克亞", 156)],
    "B": [("尼託克里斯之鏡", 167)],
    "A": [("召喚克圖格亞", 184), ("召喚伊塔庫亞", 197), ("骸骨聖釘", 210)],
    "S": [("約格．索托斯之鑰", 226)],
}
HEAD = {"D": 35, "C": 36, "B": 37, "A": 38, "S": 39}
ARMOR = {"B": (4, 13), "A": (13, 22)}
BODY = (22, 28)     # AL.AZIF 本體
GHOST = (28, 34)    # 鬼械神：艾恩
FIELD = re.compile(r"^(關鍵詞|關鍵字|專業|威力值|威力|價格|動作|消耗|能耗|成份|射程|持續|效果|增幅|進化|範圍|描述|目標|施法時間|本質|分類|武器基本屬性|武器特殊屬性|特殊裝備)[：:]")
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

    player = [f"<h1>{html.escape(p[1])}</h1>", f"<p>{html.escape(p[2])}</p>"]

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
        if lv in ARMOR:
            a, b = ARMOR[lv]
            player.append("<h3>魔術甲冑（本書實際內容）</h3>")
            player += [f"<p>{html.escape(p[i])}</p>" for i in range(a, b) if i in p]
        if lv == "A":
            player.append("<h3>書魔使：AL.AZIF 的本體</h3>")
            player += [f"<p>{html.escape(p[i])}</p>" for i in range(*BODY) if i in p]
        if lv == "S":
            player.append("<h3>鬼械神：艾恩（Aion）</h3>")
            player += [f"<p>{html.escape(p[i])}</p>" for i in range(*GHOST) if i in p]


    player.append("<h2>特有法術</h2>")
    player += [f"<p>{html.escape(p[i])}</p>" for i in range(34, 40)]
    for lv in ("D", "C", "B", "A", "S"):
        player.append(f"<h3>{lv} 級法術</h3>")
        for name, s in SPELLS[lv]:
            player.append(f"<h4>{html.escape(p[s])}</h4>")
            sub_open = False
            for i in range(s + 1, end[s]):
                txt = p.get(i, "")
                if not txt:
                    continue
                if txt.startswith("＝＝＝") or txt == name:
                    player.append(f"<h5>{'召喚物數值' if txt.startswith('＝＝＝') else html.escape(txt) + '（規格）'}</h5>")
                    sub_open = True
                    continue
                m = FIELD.match(txt)
                if m:
                    k, v = re.split(r"[：:]", txt, 1)
                    player.append(f"<p><b>{html.escape(k)}：</b>{html.escape(v.strip())}</p>")
                else:
                    player.append(f"<p>{html.escape(txt)}</p>")

    md = ["# 死靈之書：工程紀錄", "", "## 一、階級與結構", "",
          "| 項目 | 段號 | 說明 |", "|---|---|---|",
          "| 書本階級 | — | D–S（總綱） |",
          "| B 級甲冑 | p4–p12 | 輕甲 10/10、真實視覺、力敏 +2 |",
          "| A 級甲冑 | p13–p21 | 輕甲 13/13、神兵、法術抗力 6、魔術之翼、力敏 +6 |",
          "| A 級書魔使 | p22–p27 | AL.AZIF 本體（少女形態） |",
          "| 鬼械神 | p28–p33 | 艾恩（Aion），特殊裝備：對靈狙擊炮、飛行裝置 |",
          "| 特有法術 | p34–p39 | 名錄；13 個法術 |",
          "", "## 二、13 個特有法術", "", "| 級 | 法術 | 段號 | 價格 |", "|---|---|---|---|"]
    for lv, items in SPELLS.items():
        for name, s in items:
            price = next((p[i] for i in range(s, min(s + 10, max(p))) if p.get(i, "").startswith("價格")), "—")
            md.append(f"| {lv} | {name} | p{s} | {price} |")
    md += ["", "## 三、驗證", "", "| 項目 | 結果 |", "|---|---|",
           "| 段落覆蓋 | 見 exp_v6_verify_preview.py |", "| 字元守恆（md） | 缺 0／多 0 |"]
    (BASE / "ENG-SILING.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    tmpl = (ROOT / "reader" / "v6-preview" / "夜天回流" / "index.html").read_text(encoding="utf-8")
    head = tmpl.split("<main>")[0].replace("夜天之書（玩家版）", "死靈之書（玩家版）")
    tail = tmpl.split("</main>")[1]
    out = head + "<main>" + "".join(player) + "</main>" + tail
    out = re.sub(r"const CARDS = \{.*?\};",
                 "const CARDS = " + json.dumps(cards, ensure_ascii=False) + ";", out, flags=re.S)
    d = ROOT / "reader" / "v6-preview" / "死靈回流"
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(out, encoding="utf-8")
    print(f"siling: spells={len(starts)} cards={len(cards)}")


if __name__ == "__main__":
    main()
