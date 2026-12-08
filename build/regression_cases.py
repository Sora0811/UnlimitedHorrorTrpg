#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""六案例定向回歸：結構與內容檢查（可重跑）。"""
from __future__ import annotations

import io
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MD = ROOT / "md-v2"

CASES = {
    "機殼": {
        "path": "資源/改造/科技本質改造/逆生命樹程序體：機殼.md",
        "checks": [
            ("五個階級標題", lambda t: all(f"## {x} 級" in t for x in "DCBAS")),
            ("S 級兩項強化", lambda t: "## S 級" in t and "### 隱藏的機殼內核－無神論" in t
                                   and "### 隱藏的機殼殺手－物質主義" in t),
            ("S 級內部特性", lambda t: "#### 人工大腦" in t and "#### 堅固意志" in t),
            ("晉級條件原文", lambda t: "必須全部強化才能進行下一級強化" in t),
            ("D 級雙強化", lambda t: "### 機殼工具－醜惡" in t and "### 機殼彙編器－不安定" in t),
            ("骰表為列表", lambda t: "- 1 ：血統" in t),
        ],
    },
    "機裝體": {
        "path": "資源/改造/科技本質改造/機裝體.md",
        "checks": [
            ("主體階級", lambda t: "## D級人機改造" in t and "## C級人機改造" in t),
            ("技能樹節點", lambda t: "微型核聚變引擎" in t and "價格：B+2000" in t and "氫電引擎" in t),
            ("技能價格獨立", lambda t: "## 鈦合金零件" in t and "價格：D+500" in t),
            ("重複購買規則", lambda t: "可多次購買，上限爲5" in t),
            ("特性分行", lambda t: "### 產能" in t and "### 電力強化" in t and "電力瞬移" in t),
            ("組件使用限制", lambda t: "無法同時使用" in t and "移動動作進行切換" in t),
        ],
    },
    "蟲族基因": {
        "path": "資源/改造/特異本質改造/蟲族改造/基礎基因.md",
        "checks": [
            ("格式欄位", lambda t: "顯性植入：" in t and "隱性植入：" in t and "部位：腿部" in t),
            ("強化不計數", lambda t: "強化類改造不被計入其中" in t),
            ("同部位限制", lambda t: "在同一個部位，你只能選擇一種改造" in t),
            ("條目成立", lambda t: "## 迅足" in t and "## 甲殼" in t),
            ("先決條件", lambda t: "先決條件：迅足" in t),
        ],
    },
    "太陽階梯": {
        "path": "資源/改造/特異本質改造/太陽階梯.md",
        "checks": [
            ("階級主體", lambda t: "## D級" in t and "## S級" in t),
            ("提升- 特性", lambda t: "### 提升-二類生命" in t and "### 提升-血肉根鬚" in t),
            ("前提", lambda t: "耐力4以上，醫學技能4以上" in t),
            ("負特性", lambda t: "血肉共生（雙負特性）" in t),
        ],
    },
    "貝薩因都": {
        "path": "資源/改造/特異本質改造/貝薩因都.md",
        "checks": [
            ("進化點屬性", lambda t: "消耗的進化點爲當前屬性*4" in t),
            ("技能樹只吃進化點", lambda t: "只能消耗進化點進行購買" in t),
            ("心靈負擔", lambda t: "永久丟失1點決心" in t),
            ("唯一性", lambda t: "只會存在一名貝薩因都" in t),
            ("禁洗點", lambda t: "無法再使用洗點系統" in t),
        ],
    },
    "人機改造": {
        "path": "資源/改造/科技本質改造/人機改造/總綱.md",
        "checks": [
            ("差價升級", lambda t: "補全差價升級" in t and "只需要花費DD+500" in t),
            ("同部位一次", lambda t: "同部位只能改造一次" in t),
            ("能源上限", lambda t: "會佔用能源上限" in t),
            ("超載替換", lambda t: "新的會替換掉舊有的" in t),
        ],
    },

    "複查案例（技能樹與選項）": {
        "path": "資源/稱號/戰士類/華山劍派.md",
        "checks": [
            ("技能樹標題在條目之上", lambda t: "### D級華山武功技能樹" in t),
            ("技能掛在技能樹下", lambda t: "#### 鐵線劍式" in t and "#### 希夷劍法" in t),
        ],
    },
    "複查案例（選項子項）": {
        "path": "資源/血統/黑暗生物/妖怪/大聖妖族.md",
        "checks": [
            ("選項為標題", lambda t: "#### 妖族·力量型" in t and "#### 妖族·敏捷型" in t),
            ("子項在其後（不反轉）", lambda t: t.index("妖族·力量型") < t.index("本相類型")),
        ],
    },
    "複查案例（欄位分離）": {
        "path": "資源/物品/科技本質/C級系列武器/C級其他武器.md",
        "checks": [
            ("功耗與重武器分開成段", lambda t: re.search(r"類移動作。\n\n重武器：", t) is not None),
        ],
    },
}


def main():
    total = ok = 0
    for name, spec in CASES.items():
        text = (MD / spec["path"]).read_text(encoding="utf-8")
        print(f"\n== {name} ==")
        for label, fn in spec["checks"]:
            total += 1
            try:
                good = fn(text)
            except Exception as exc:      # noqa: BLE001
                good = False
                label += f"（{exc}）"
            ok += good
            print(("  ✓ " if good else "  ✗ ") + label)
    print(f"\n回歸：{ok}/{total} 通過")


if __name__ == "__main__":
    main()
