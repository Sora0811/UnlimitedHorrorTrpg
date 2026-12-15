#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""三類型（稱號／血統／改造）全量結構條件掃描，用來規劃覆蓋率。"""
from __future__ import annotations

import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
import rule_digest as R  # noqa: E402

TYPES = ["稱號", "血統", "改造"]
FEATURES = {
    "分區段關鍵詞": r"風格|陣營|路線|派系|分支|形態|選定一項|選擇一個|進化|型態",
    "多技能樹": r"(?:防護|武器|狂暴|通用|元素|增強|恢復|各系)技能樹",
    "技能前綴": r"^.{1,10}[·．]|之呼吸·",
    "屬性": r"^屬性[：:]",
    "能量池": r"^能量池[：:]",
    "技能樹": r"技能樹",
    "特性": r"^特性[：:]",
    "特殊": r"^特殊[：:]",
    "描述": r"^描述[：:]",
    "效果": r"^效果[：:]",
    "價格": r"^價格[：:]",
    "前提": r"^前提[：:]",
    "總描述": r"^總描述[：:]",
    "分類": r"^分類[：:]",
    "武器規格": r"^武器(?:基本|特殊)屬性[：:]",
    "盔甲規格": r"^盔甲(?:基本|特殊)屬性[：:]",
    "加值轉換": r"^加值轉換[：:]",
    "動作": r"^動作[：:]",
    "增幅": r"^增幅[：:]",
    "升級": r"^升級[：:]",
    "升階": r"^升階[：:]",
    "副作用": r"^副作用[：:]",
    "代價": r"^代價[：:]",
    "限制": r"^限制[：:]",
    "稱號": r"^稱號[：:]",
    "專業": r"^專業[：:]",
    "關鍵詞": r"^關鍵[詞字][：:]",
    "威力值": r"^威力值[：:]",
    "射程": r"^射程[：:]",
    "範圍": r"^範圍[：:]",
    "持續": r"^持續[：:]",
}
LV = re.compile(r"^[DCBAS]{1,2}\s*級")


def main():
    for typ in TYPES:
        root = ROOT / "Resource" / "資源" / typ
        dirs = sorted(p.parent for p in root.rglob("index.html") if p.parent != root)
        stats = {k: set() for k in FEATURES}
        stats["有級別行"] = set()
        stats["級名替換"] = set()
        stats["平鋪樹"] = set()
        stats["樣本數"] = set()
        examples = defaultdict(list)
        for d in dirs:
            rel = str(d.relative_to(ROOT / "Resource")).replace("\\", "/")
            try:
                paras = [re.sub(r"\s+", " ", t).strip() for _, _, t in R.parse_blocks(rel) if t.strip()]
            except Exception:  # noqa: BLE001
                continue
            name = d.name
            stats["樣本數"].add(name)
            full = "\n".join(paras)
            for k, pat in FEATURES.items():
                if re.search(pat, full, re.M):
                    stats[k].add(name)
                    if len(examples[k]) < 5:
                        examples[k].append(name)
            lvs = [t for t in paras if LV.match(t)]
            if lvs:
                stats["有級別行"].add(name)
            if any(LV.match(t) and len(t) > 4 and "：" not in t and ":" not in t for t in lvs):
                stats["級名替換"].add(name)

        n = len(stats["樣本數"])
        print(f"\n==== {typ}（{n} 頁）====")
        for k in list(FEATURES) + ["有級別行", "級名替換"]:
            c = len(stats[k])
            print(f"{k:8} {c:4}/{n}  {c/n:5.0%}  例：{'、'.join(examples[k][:3])}")


if __name__ == "__main__":
    main()
