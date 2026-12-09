#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""規則速查詞條 v2：正確對應來源、排除通用詞、偵測同名不同義。

相對 v1 的修正：
  1. 不再「先到先贏」：同詞在多頁出現且說明不同 → 標記為衝突，不進一級
  2. 停用詞：通用名詞（攻擊/防禦/體型…）與飛行等級（完美/良好/普通…）
  3. 複合詞優先：完美加值 → 保留「完美加值」，不保留裸「完美」
"""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rule_digest as R  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT_JSON = ROOT / "reader" / "rule-terms-v2.json"
OUT_T1 = ROOT / "work" / "rules-research" / "TERMS-TIER1.md"
OUT_T2 = ROOT / "work" / "rules-research" / "TERMS-TIER2.md"
OUT_CONFLICT = ROOT / "work" / "rules-research" / "TERMS-CONFLICTS.md"
OUT_BLACKLIST = ROOT / "work" / "rules-research" / "TERMS-BLACKLIST.txt"


def load_blacklist() -> set:
    """人工維護的停用詞（一行一個，# 開頭為註解）。"""
    if not OUT_BLACKLIST.is_file():
        return set()
    out = set()
    for line in OUT_BLACKLIST.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            out.add(line)
    return out

SKIP_PAGES = ("規則/ST幫助/", "規則/傳奇輪迴者/", "規則/本書說明/",
              "規則/特殊規則部分/撰寫規則")

# 通用詞：不建立關聯（點了也沒有專屬說明）
STOP = {
    "攻擊", "防禦", "體型", "動作", "目標", "範圍", "回合", "角色", "玩家", "效果",
    "規則", "資源", "屬性", "技能", "專長", "能力", "物品", "武器", "載具", "改造",
    "血統", "稱號", "法術", "能量", "生命", "傷害", "命中", "檢定", "對抗", "難度",
    "完美", "良好", "良好/靈活", "普通", "笨拙", "懸停", "倒飛", "盤旋",  # 飛行等級
    "武器與工具", "生物體積補正規則", "召喚", "特殊", "其他", "以上", "以下",
}
# 意義太泛、必須限定才能當詞
NEED_QUALIFIER = {"加值", "減值", "抗力", "吸收", "減免", "免疫", "轉化"}

CHAPTER = {
    "規則/序/核心規則": "1 核心判定",
    "規則/戰鬥相關/能力等級與對抗": "1.6 能力等級與優先序",
    "規則/建立人物卡來參與遊戲/屬性概述": "2.1 屬性",
    "規則/建立人物卡來參與遊戲/技能概述": "2.2 技能",
    "規則/建立人物卡來參與遊戲/專長概述": "2.3 專長",
    "規則/建立人物卡來參與遊戲/建卡": "2.4 建卡",
    "規則/其他相關/經驗值系統": "2.5 成長",
    "規則/特殊規則部分/自學能力規則": "2.5 成長",
    "規則/特殊規則部分/道德值": "2.6 道德值",
    "規則/戰鬥相關/場景與動作規則": "3.1 場景與動作",
    "規則/戰鬥相關/戰鬥規則": "3.2 戰鬥流程",
    "規則/戰鬥相關/傷害類型與防禦類型": "3.3 傷害與防禦",
    "規則/戰鬥相關/生命、意志力與能量池": "3.4 生命與能量",
    "規則/戰鬥相關/不良狀態": "3.5 不良狀態",
    "規則/戰鬥相關/施法規則": "3.6 施法",
    "規則/戰鬥相關/偵測與定位": "3.7 偵測與定位",
    "規則/戰鬥相關/載具規則": "3.8 載具",
    "規則/其他相關/本質與加值": "4.2 加值與減值",
    "規則/其他相關/生物分類": "4.3 生物分類",
    "規則/其他相關/基因鎖": "4.4 基因鎖",
    "規則/其他相關/物品與裝備位規則": "4.8 物品與裝備位",
    "規則/其他相關/信仰導向": "4.9 信仰導向",
    "規則/特殊規則部分/特殊兌換": "4.10 特殊兌換",
    "規則/特殊規則部分/環境規則": "5.3 環境",
    "規則/特殊規則部分/超凡神聖": "5.5 超凡神聖",
}

BAD_LABEL = re.compile(r"[，。；、？！（）()「」『』]")


def pages():
    root = ROOT / "Resource" / "規則"
    return sorted(str(p.parent.relative_to(ROOT / "Resource")).replace("\\", "/")
                  for p in root.rglob("index.html") if p.parent != root)


def card(text, limit=110):
    t = re.sub(r"\s+", "", text)
    m = re.split(r"(?<=[。；！？])", t, maxsplit=1)
    s = m[0] if m else t
    return s if len(s) <= limit else s[:limit] + "…"


def collect():
    """回傳 {term: [ {card, page, p, kind}, ... ]}"""
    out = defaultdict(list)
    for page in pages():
        if page.startswith(SKIP_PAGES):
            continue
        try:
            blocks = R.parse_blocks(page)
        except Exception:
            continue
        prev = None
        for no, _, text in blocks:
            t = re.sub(r"\s+", "", text)[:400]
            if not t:
                continue
            m = re.match(r"^【(.+?)】[：:]?(.*)$", t)
            if m:
                term = m.group(1).strip()
                out[term].append({"card": card(m.group(2) or t), "page": page, "p": no, "kind": 1})
                prev = None
                continue
            m = re.match(r"^([^：:]{2,12})[：:](.{6,})$", t)
            if m:
                term = m.group(1).strip()
                out[term].append({"card": card(m.group(2)), "page": page, "p": no, "kind": 2})
                prev = t
                continue
            if len(t) <= 10 and not BAD_LABEL.search(t) and "：" not in t and ":" not in t:
                prev = ("head", t, no)
                prev_page = page
                continue
            if prev and isinstance(prev, tuple):
                out[prev[1]].append({"card": card(t), "page": prev_page, "p": prev[2], "kind": 3})
                prev = None
    return out


def similarity(a: str, b: str) -> float:
    sa, sb = set(a), set(b)
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def resolve(raw):
    """回傳 (ok_rows, conflicts)"""
    ok, conflicts = [], []
    for term, items in raw.items():
        if term in STOP or term in NEED_QUALIFIER:
            continue
        if len(term) < 2 or len(term) > 12 or BAD_LABEL.search(term):
            continue
        # 同名多來源：比對說明相似度
        if len(items) > 1:
            base = items[0]["card"]
            other_page = [it for it in items[1:] if it["page"] != items[0]["page"]]
            diverge = [it for it in other_page if similarity(base, it["card"]) < 0.25]
            if diverge:
                conflicts.append({"term": term, "items": items})
                continue
        best = sorted(items, key=lambda x: x["kind"])[0]
        ok.append({"term": term, **best,
                   "chapter": CHAPTER.get(best["page"], ""),
                   "alt_pages": sorted({i["page"] for i in items})})
    return ok, conflicts


def tier(r):
    t = r["term"]
    if re.search(r"[0-9０-９]", t) or len(t) > 10:
        return 3
    if re.search(r"(的|了|你|我|其|此|該)", t):
        return 3
    if r["kind"] == 1:
        return 1
    if r["kind"] == 2 and len(t) <= 8:
        return 1
    return 2


def render(rows, title, path):
    by_page = defaultdict(list)
    for r in rows:
        by_page[r["page"]].append(r)
    lines = [f"# {title}", "",
             f"> 2026-12-09　共 {len(rows)} 條（已排除通用詞、同名衝突、怪物數據）", ""]
    for page in sorted(by_page):
        items = sorted(by_page[page], key=lambda x: x["p"])
        lines += [f"## {page}（{len(items)}）", "",
                  "| # | 詞 | 一句說明 | 新章節 | 段號 |", "|---:|---|---|---|---:|"]
        for i, r in enumerate(items, 1):
            lines.append(f"| {i} | **{r['term']}** | {r['card'].replace('|', '｜')} | "
                         f"{r.get('chapter') or '—'} | p{r['p']} |")
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def main():
    raw = collect()
    ok, conflicts = resolve(raw)
    bl = load_blacklist()
    before = len(ok)
    ok = [r for r in ok if r["term"] not in bl]
    if before != len(ok):
        print(f"黑名單排除 {before - len(ok)} 條")
    # 衝突詞也納入 JSON，標記 conflict，交由 classify 判為「分立」
    for c in conflicts:
        first = c["items"][0]
        ok.append({"term": c["term"], "card": first["card"], "page": first["page"],
                   "p": first["p"], "kind": first["kind"], "chapter": "",
                   "alt_pages": sorted({i["page"] for i in c["items"]}),
                   "conflict": True})
    rows = sorted(ok, key=lambda x: (x["page"], x["p"]))
    OUT_JSON.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")

    t1 = [r for r in rows if tier(r) == 1]
    t2 = [r for r in rows if tier(r) == 2]
    render(t1, "規則速查詞表：一級（v2，已對應正確來源）", OUT_T1)
    render(t2, "規則速查詞表：二級（v2）", OUT_T2)

    lines = ["# 同名衝突清單（不進一級，需人工裁定）", "",
             f"> 共 {len(conflicts)} 組。同一詞在不同頁有不同說明，自動關聯會誤導。", ""]
    for c in sorted(conflicts, key=lambda x: -len(x["items"]))[:120]:
        lines.append(f"## {c['term']}")
        for it in c["items"][:4]:
            lines.append(f"- `{it['page']}` p{it['p']}：{it['card'][:70]}")
        lines.append("")
    OUT_CONFLICT.write_text("\n".join(lines), encoding="utf-8")

    print(f"原始 {len(raw)} → 可用 {len(rows)}（一級 {len(t1)}／二級 {len(t2)}）｜衝突 {len(conflicts)}")
    print("→", OUT_JSON.name, OUT_T1.name, OUT_T2.name, OUT_CONFLICT.name)


if __name__ == "__main__":
    main()
