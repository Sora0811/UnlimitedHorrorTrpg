#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《魔導書總綱》索引：各級特性、段號、原文、替換備選。

輸出：
  work/experiment/v6/INDEX-GONGANG.md   （人看）
  work/experiment/v6/gongang.json       （腳本用）
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "work" / "experiment" / "v6"
GZ = "資源_魔導書_魔導書總綱"

# 各級「特性」行 與 特性→段號（逐項核對原文）
LEVELS = {
    "D": {"p": 11, "trait_line": 14, "desc": 15,
          "traits": {"基本加成": [16], "法術記錄": [17], "物品本質": [18],
                     "認主": [19], "施法者": [20], "獨佔": [21]}},
    "C": {"p": 22, "trait_line": 24, "desc": 25,
          "traits": {"基本加成": [26], "法術記錄": [27]}},
    "B": {"p": 28, "trait_line": 30, "desc": 31,
          "traits": {"基本加成": [32], "魔術甲冑": [33, 34]}},
    "A": {"p": 35, "trait_line": 37, "desc": 38,
          "traits": {"基本加成": [39], "提升 - 魔術甲冑": [40], "書魔使": [41]}},
    "S": {"p": 42, "trait_line": 44, "desc": 45,
          "traits": {"基本加成": [46], "鬼械神": [47, 48, 49, 50]}},
}

# 替換備選（原文依據）
SWAPS = [
    {"target": "魔術甲冑（B 級）", "p": "p34",
     "option": "可放棄，以一個 B 級專有法術代替；但魔導書達到 A 級時…",
     "books": {"劍魔魔導書": "p7：不提供魔術甲冑，改為每級額外附贈一個特性"}},
    {"target": "提升 - 魔術甲冑（A 級）", "p": "p40",
     "option": "依各書魔術甲冑不同而提升",
     "books": {"劍魔魔導書": "p7 已替換，故 A 級亦無提升版"}},
    {"target": "書魔使（A 級）", "p": "p41",
     "option": "具現出真正的形體（各書外貌不同）",
     "books": {"封印之書": "守護者／審判者為其書魔使型態（維護者裁定）",
               "奧術神座": "原文：不具有鬼械神（p 見該頁）"}},
    {"target": "鬼械神（S 級）", "p": "p47",
     "option": "可視為 S 級能力；部分書可召喚（27 魔力）",
     "books": {"十三夜書": "具有特殊的鬼械神",
               "奧術神座": "不具有鬼械神"}},
    {"target": "能量池：魔力", "p": "p12",
     "option": "預設魔力",
     "books": {"阿爾特水晶": "能量池：朱雀魔力"}},
    {"target": "屬性：智力＋決心", "p": "p16/26/32/39/46",
     "option": "預設智力、決心",
     "books": {"劍魔魔導書": "p5：智力→敏捷",
               "火之滅龍魔導書": "屬性全替換成風度；決心→耐力",
               "恩至尊魔法師手札": "屬性全替換成決心",
               "阿爾特水晶": "屬性全替換成感知",
               "鐵之魔龍／天之滅龍": "同滅龍系列（屬性全替換）"}},
    {"target": "技能：神祕學", "p": "p16/26/32/39/46",
     "option": "預設神祕學提升",
     "books": {"劍魔魔導書": "p5：神祕學→白刃"}},
]


def main():
    p = {}
    t = (BASE / "in" / f"{GZ}.txt").read_text(encoding="utf-8")
    for m in re.finditer(r"^\[p(\d+)\]\s*(.+)$", t, re.M):
        p[int(m.group(1))] = m.group(2).strip()

    data = {"levels": {}, "trait_index": {}, "swaps": SWAPS}
    problems = []

    for lv, cfg in LEVELS.items():
        traits = []
        for name, ps in cfg["traits"].items():
            txt = " ".join(p[n] for n in ps if n in p)
            if not txt.startswith(name):
                problems.append(f"{lv} {name} 段號不符（實際：{txt[:12]}）")
            traits.append({"name": name, "p": [f"p{n}" for n in ps], "text": txt})
            data["trait_index"].setdefault(name, []).append({"lv": lv, "p": ps})
        data["levels"][lv] = {
            "price": p[cfg["p"]],
            "trait_line": p[cfg["trait_line"]],
            "desc": p[cfg["desc"]],
            "traits": traits,
        }

    (BASE / "gongang.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")

    md = ["# 《魔導書總綱》索引", "",
          "> 用途：各本魔導書加工時查表（分級規格、特性段號、替換備選）。", ""]
    if problems:
        md += ["**段號核對異常**：", ""] + [f"- {x}" for x in problems] + [""]

    for lv, d in data["levels"].items():
        md += [f"## {d['price']}", "",
               f"- 特性行（p{LEVELS[lv]['trait_line']}）：{d['trait_line']}",
               f"- 描述（p{LEVELS[lv]['desc']}）：{d['desc'][:40]}…", "",
               "| 特性 | 段號 | 說明開頭 |", "|---|---|---|"]
        for tr in d["traits"]:
            md.append(f"| {tr['name']} | {'、'.join(tr['p'])} | {tr['text'][:34]}… |")
        md.append("")

    md += ["## 特性索引（同名跨級）", "", "| 特性 | 出現級別 |", "|---|---|"]
    for name, occ in data["trait_index"].items():
        md.append(f"| {name} | {'、'.join(o['lv'] for o in occ)} |")

    md += ["", "## 替換備選", "", "| 目標 | 依據 | 備選／各書實際 | 書 |", "|---|---|---|---|"]
    for s in SWAPS:
        books = "；".join(f"{k}：{v}" for k, v in s["books"].items())
        md.append(f"| {s['target']} | {s['p']} | {s['option']} | {books} |")

    md += ["", "## 各書已知差異與處理順序", "",
           "| 書 | 已確認差異 | 來源 | 建議批次 |", "|---|---|---|---|",
           "| 劍魔魔導書 | 無甲冑、無 S 級、屬性→敏捷、技能→白刃、魔力池特殊 | p3/p5/p6/p7/p8/p9 | ✅ 已完成 |",
           "| 夜天之書 | 一般規格（無特殊替換） | — | 第 1 批 |",
           "| 死靈之書 | 鬼械神：艾恩；特有法術 | p28/p34 | 第 1 批 |",
           "| 十三夜書 | 沒有魔術甲冑、特殊鬼械神 | p1–p6 | 第 1 批 |",
           "| 第七之書 | 魔術甲冑：沒有（改為永久變化） | p7 | 第 1 批 |",
           "| 荷布的魔法作戰筆記 | 一般規格＋12 咒文 | — | 第 1 批 |",
           "| 奧術神座 | 沒有魔術甲冑、不具有鬼械神 | p10–p19 | 第 2 批 |",
           "| 封印之書 | 守護者／審判者＝書魔使；39 張牌 | p9/p15/p22 | 第 2 批 |",
           "| 阿爾特水晶 | 能量池：朱雀魔力、屬性→感知 | p4 | 第 2 批 |",
           "| 火之／鐵之／天之滅龍 | 僅 B/A 級、屬性全替換 | p4–p11 | 第 2 批 |",
           "| 恩至尊魔法師手札 | 屬性全替換成決心 | p2–p9 | 第 2 批 |",
           "| 其餘 8 本 | 待逐本確認 | — | 第 3 批 |", ""]

    (BASE / "INDEX-GONGANG.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"levels={len(data['levels'])} traits={len(data['trait_index'])} problems={len(problems)}")
    for x in problems:
        print("  !", x)


if __name__ == "__main__":
    main()
