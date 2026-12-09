#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把規則速查候選詞分成六類：保留／更名／合併／分立／排除／待研究。

輸出：
  reader/rule-terms-v2.json（加 disposition / reason）
  work/rules-research/TERMS-CLASSIFIED.md（六張表）
"""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "reader" / "rule-terms-v2.json"
OUT_MD = ROOT / "work" / "rules-research" / "TERMS-CLASSIFIED.md"

USAGE_PAT = re.compile(r"^(使用|視爲|视为|如果|當|若|以|將|把)")
SUFFIX_PAT = re.compile(r"(時|後|前|的話)$")
SELF_EVIDENT = re.compile(r"^(你|人物|角色)?(不會|無法|免疫|不受)")
SEE_PAT = re.compile(r"(詳見|見第|參見|見「|見 )")
EXCLUDE_CARD = re.compile(r"^[（(]|^注|^例|^\*|^特殊：")

RENAME_MAP = {
    "使用手槍進行槍械攻擊": "手槍攻擊用法",
    "使用步槍進行槍械攻擊": "步槍攻擊用法",
    "使用機槍進行槍械攻擊": "機槍攻擊用法",
    "使用弩進行槍械攻擊": "弩攻擊用法",
    "使用炮進行槍械攻擊": "炮攻擊用法",
    "速度改變爲定值": "速度定值",
    "視爲XX提升": "視爲提升",
    "生物體積補正規則": "體積補正",
}


def classify(r):
    term, card = r["term"], r["card"]
    alt = r.get("alt_pages") or []

    # 1) 衝突偵測已標記的 → 分立
    if r.get("conflict"):
        return "分立", "同名不同義（跨頁說明不一致）"

    # 2) 排除：不是規則文字
    if re.search(r"[0-9０-９]", term):
        return "排除", "數字開頭／殘句"
    if len(term) < 2 or len(card) < 6:
        return "排除", "抽取殘缺"
    if EXCLUDE_CARD.match(card) or card.endswith("：") or card.endswith(":"):
        return "排除", "非定義文字（註記／舉例殘段）"
    if r["kind"] == 2 and term.endswith(("爲", "是", "的")):
        return "排除", "句子殘片"

    # 3) 排除：其實是規則，但不需要獨立說明（自明型）
    if SELF_EVIDENT.match(card):
        return "排除", "自明型（條目本身已說明，不需速查）"

    # 4) 更名：名稱不完整或不恰當
    if USAGE_PAT.match(term) or term in RENAME_MAP:
        return "更名", f"建議改為「{RENAME_MAP.get(term, '⋯')}」"
    if "XX" in term or "xx" in term:
        return "更名", "含佔位符，名稱不完整"
    if SUFFIX_PAT.search(term):
        return "更名", "以條件詞結尾，應改為名詞"
    if len(term) > 8 and r["kind"] == 2:
        return "更名", "名稱過長，屬句子型標籤"

    # 5) 待研究：定義不詳／有歧義
    if SEE_PAT.search(card):
        return "待研究", "說明指向其他頁面，需追查"
    if len(card) < 12:
        return "待研究", "說明過短，無法判斷"
    if term in {"加值", "減值", "抗力", "吸收", "減免", "免疫", "轉化"}:
        return "待研究", "泛稱，需限定語境"

    # 6) 合併：同一規則散在多章節（多頁但說明相似）
    if len(alt) > 1:
        return "合併", f"出現於 {len(alt)} 頁：{', '.join(p.split('/')[-1] for p in alt[:3])}"

    return "保留", "有明確定義的規則術語"


def main():
    rows = json.loads(SRC.read_text(encoding="utf-8"))
    for r in rows:
        d, why = classify(r)
        r["disposition"] = d
        r["reason"] = why
    SRC.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")

    groups = defaultdict(list)
    for r in rows:
        groups[r["disposition"]].append(r)
    order = ["保留", "更名", "合併", "分立", "排除", "待研究"]
    titles = {
        "保留": "有明確定義的規則術語",
        "更名": "名稱不完整或不恰當（附建議）",
        "合併": "同一規則分散在不同章節",
        "分立": "同名但不同規則含義",
        "排除": "非規則術語或錯誤抽取",
        "待研究": "定義不詳／矛盾／歧義",
    }
    lines = ["# 規則速查詞條：六類處置明細", "",
             "> 2026-12-09　來源：`reader/rule-terms-v2.json`（977 條）",
             "> 六類：保留／更名／合併／分立／排除／待研究", "",
             "## 總覽", "",
             "| 處置 | 數量 | 說明 |", "|---|---:|---|"]
    for k in order:
        lines.append(f"| **{k}** | {len(groups[k])} | {titles[k]} |")
    lines.append("")

    for k in order:
        items = sorted(groups[k], key=lambda x: (x["page"], x["p"]))
        lines += [f"## {k}（{len(items)}）", "", f"> {titles[k]}", "",
                  "| # | 詞 | 一句說明 | 來源 | 判斷理由 |",
                  "|---:|---|---|---|---|"]
        for i, r in enumerate(items[:250], 1):
            src = f"{r['page'].split('/')[-1]} p{r['p']}"
            lines.append(f"| {i} | **{r['term']}** | {r['card'][:40].replace('|','｜')} | {src} | {r['reason']} |")
        if len(items) > 250:
            lines.append(f"| … | 其餘 {len(items)-250} 條見 JSON | | | |")
        lines.append("")
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")

    print(dict(Counter(r["disposition"] for r in rows)))
    print("→", OUT_MD.name)


if __name__ == "__main__":
    main()
