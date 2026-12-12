#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《魔導書總綱》索引 v3：共通機制、特性完整範圍、四類替換、書本階級與甲冑分級。"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "work" / "experiment" / "v6"
GZ = "資源_魔導書_魔導書總綱"

LEVEL_P = {"D": 11, "C": 22, "B": 28, "A": 35, "S": 42}
TRAIT_LINE = {"D": 14, "C": 24, "B": 30, "A": 37, "S": 44}
DESC_P = {"D": 15, "C": 25, "B": 31, "A": 38, "S": 45}
TRAITS = {
    "D": [("基本加成", 16), ("法術記錄", 17), ("物品本質", 18), ("認主", 19), ("施法者", 20), ("獨佔", 21)],
    "C": [("基本加成", 26), ("法術記錄", 27)],
    "B": [("基本加成", 32), ("魔術甲冑", 33)],
    "A": [("基本加成", 39), ("提升 - 魔術甲冑", 40), ("書魔使", 41)],
    "S": [("基本加成", 46), ("鬼械神", 47)],
}
TRAIT_END = {("B", "魔術甲冑"): 34, ("S", "鬼械神"): 58}

BOOK_LEVEL_EXCEPTIONS = {
    "劍魔魔導書": ("D–A", "p8：劍魔魔導書無法提升至 S 級"),
}

BOOK_ARMOR = {
    "荷布的魔法作戰筆記": "B p9／A p11（知識融合／知識強化）",
    "夜天之書": "B p8–p15／A p16（甲冑規格）",
    "死靈之書": "B p4–p12／A p13（甲冑規格）",
    "火之滅龍魔導書": "B p7–p8／A p9–p10",
    "天之滅龍魔導書": "B p8–p9／A p10–p11",
    "鐵之魔龍魔導書": "B p8–p9／A p10–p11",
    "第七之書": "B p8／A p11／S p14（鬼械神分級）",
    "十三夜書": "D p6／C p8／B p10／A p12（此頁為書本階級）",
}

SWAPS = {
    "1_總綱明供": [
        {"who": "魔術甲冑（B）", "p": "p34", "text": "可放棄，以一個 B 級專有法術代替；到達 A 級時另有規定"},
    ],
    "2_各書記載": [
        {"who": "奧術神座", "p": "p7–p8", "text": "不獲贈通用法術、沒有魔術甲冑、不具有鬼械神；每級提供特殊能力，只贈一個專有法術"},
        {"who": "十三夜書", "p": "p5", "text": "不獲贈通用魔法、沒有魔術甲冑、具有特殊的鬼械神"},
        {"who": "第七之書", "p": "p7", "text": "沒有魔術甲冑，而使持有者產生永久的變化，且不能選擇放棄"},
        {"who": "劍魔魔導書", "p": "p5/p7/p8/p9", "text": "智力→敏捷、神祕學→白刃；不提供甲冑改為每級附贈特性；無法升 S 級；魔力池白刃化"},
        {"who": "火之／天之／鐵之滅龍", "p": "p3–p4", "text": "能量池轉為龍魔力；智力→風度、決心→耐力；S 級不贈送任何法術"},
        {"who": "恩至尊魔法師手札", "p": "p7", "text": "魔力能量池轉為覺悟真氣"},
        {"who": "阿爾特水晶", "p": "p16/p18", "text": "能量池：朱雀魔力（水晶契約把魔力改為朱雀魔力）"},
        {"who": "荷布的魔法作戰筆記", "p": "p7–p11", "text": "B 級甲冑→知識融合；A 級甲冑→知識強化"},
    ],
    "3_維護者裁定": [
        {"who": "封印之書 守護者／審判者", "p": "p9/p15", "text": "認定為書魔使型態（原文無「書魔使」字樣）"},
        {"who": "劍魔 D/C 專有法術", "p": "p23/p24", "text": "魔力爆發（D）、劍之精靈（C）"},
    ],
    "4_待確認": [
        {"who": "其餘 10 本", "p": "—", "text": "是否有甲冑／鬼械神／能量池／屬性替換，尚未逐本閱讀"},
    ],
}

COMMON = [
    ("魔導書三類", "p2–p8", "瘋狂的描繪／真理的記錄／技巧的延伸"),
    ("只能擁有一本", "p10", "主神空間買到的魔法書各自不同，只能擁有一本"),
    ("兌換與使用限制", "p59", "必須花費分數和支線購買，不得以 XP 購買"),
    ("能量池", "p12", "魔力（各書可替換，見替換備選）"),
    ("技能樹", "p13/23/29/36/43", "開啓對應魔導書各級技能樹"),
    ("魔術甲冑", "p33–p34", "B 級特性；概念武裝；可放棄換 B 級專有法術"),
    ("提升 - 魔術甲冑", "p40", "A 級：B 級甲冑依書提升"),
    ("書魔使", "p41", "A 級：具現真正形體（外貌依書不同）"),
    ("鬼械神", "p47–p58", "S 級；召喚 27 魔力；體積 100；維持每輪 5 魔力 1 意志"),
]


def main():
    t = (BASE / "in" / f"{GZ}.txt").read_text(encoding="utf-8")
    p = {int(m.group(1)): m.group(2).strip() for m in re.finditer(r"^\[p(\d+)\]\s*(.+)$", t, re.M)}

    data = {"levels": {}, "trait_index": {}, "swaps": SWAPS,
            "common": [{"name": n, "p": pp, "text": tx} for n, pp, tx in COMMON]}

    for lv, items in TRAITS.items():
        traits = []
        for name, start in items:
            end = TRAIT_END.get((lv, name), start)
            txt = " ".join(p.get(n, "") for n in range(start, end + 1))
            traits.append({"name": name, "p": f"p{start}" + (f"–p{end}" if end > start else ""), "text": txt})
            data["trait_index"].setdefault(name, []).append({"lv": lv, "p": start, "end": end})
        data["levels"][lv] = {"price": p[LEVEL_P[lv]], "trait_line": p[TRAIT_LINE[lv]],
                             "desc": p[DESC_P[lv]], "traits": traits}

    (BASE / "gongang.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")

    md = ["# 《魔導書總綱》索引 v3", "",
          "> 供 Agent 查表；個別魔導書的實際規格仍需閱讀原文確認。", "",
          "## 一、共通機制", "", "| 項目 | 段號 | 內容 |", "|---|---|---|"]
    for n, pp, tx in COMMON:
        md.append(f"| {n} | {pp} | {tx} |")

    md += ["", "## 二、各級規格與特性（完整範圍）", ""]
    for lv, d in data["levels"].items():
        md += [f"### {d['price']}", "", "| 特性 | 段號 | 內容（節錄） |", "|---|---|---|"]
        for tr in d["traits"]:
            md.append(f"| {tr['name']} | {tr['p']} | {tr['text'][:48].replace('|', '｜')}… |")
        md.append("")

    md += ["## 三、替換備選（四類）", ""]
    titles = {"1_總綱明供": "① 總綱明確提供", "2_各書記載": "② 個別魔導書明確記載",
              "3_維護者裁定": "③ 維護者裁定", "4_待確認": "④ 尚待確認"}
    for key, items in SWAPS.items():
        md += [f"### {titles[key]}", "", "| 對象 | 段號 | 內容 |", "|---|---|---|"]
        for it in items:
            md.append(f"| {it['who']} | {it['p']} | {it['text']} |")
        md.append("")

    md += ["## 四、書本階級與甲冑分級（重要）", "",
           "**書本階級預設 D–S（總綱五階）；原文未重複記載 ≠ 該階級不存在。**", "",
           "| 書 | 書本階級 | 依據 |", "|---|---|---|",
           "| 全部魔導書 | D–S | 總綱 p11/p22/p28/p35/p42 |"]
    for book, (lv, why) in BOOK_LEVEL_EXCEPTIONS.items():
        md.append(f"| {book} | {lv} | {why} |")
    md += ["", "### 各書「魔術甲冑」分級位置（≠ 書本階級）", "",
           "| 書 | 位置／內容 |", "|---|---|"]
    for book, txt in BOOK_ARMOR.items():
        md.append(f"| {book} | {txt} |")
    md += ["", "> 誤判提醒：曾把「B 級：」「A 級：」當成書本階級，導致 5 本書被誤記為只有 B/A 兩級。", ""]

    (BASE / "INDEX-GONGANG.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"levels={len(data['levels'])} traits={len(data['trait_index'])}")


if __name__ == "__main__":
    main()
