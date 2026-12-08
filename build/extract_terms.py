#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""整合規則書的關鍵字／名詞定義，並找出「資源在用、規則沒定義」的缺口。

輸出：
  reader/terms.json         詞條（詞名、參數、三行卡、補充、來源、使用頁數、參數分布）
  work/rules-research/TERMS-GAP.md   落差報告
"""
from __future__ import annotations

import io
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rule_digest as R  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MD = ROOT / "md-v2"
OUT_JSON = ROOT / "reader" / "terms.json"
OUT_MD = ROOT / "work" / "rules-research" / "TERMS-GAP.md"

KW_PAGE = "規則/關鍵字速查/物品關鍵字"
GLOSSARY = "規則/關鍵字速查/專用名詞"
COMBAT = ["規則/戰鬥相關/傷害類型與防禦類型", "規則/戰鬥相關/能力等級與對抗",
          "規則/其他相關/物品與裝備位規則"]


def clean(t: str) -> str:
    t = re.sub(r"\s+", " ", t).strip()
    return t


def first_sentence(t: str, limit: int = 90) -> str:
    m = re.split(r"(?<=[。；！？])", t, maxsplit=1)
    s = m[0] if m else t
    return s if len(s) <= limit else s[:limit].rstrip() + "…"


def parse_item_keywords():
    """44 個關鍵字 + 各自的補充段（到下一個關鍵字之前）。"""
    blocks = R.parse_blocks(KW_PAGE)
    terms = []
    cur = None
    for no, off, text in blocks:
        text = clean(text)
        m = re.match(r"^【(.+?)】[：:]\s*(.*)$", text)
        if m:
            name = clean(m.group(1))
            cur = {"term": re.sub(r"\s*X\s*$", "", name).strip(),
                   "raw": name,
                   "param": "數值" if re.search(r"\bX\b|X$", name) else "",
                   "body": clean(m.group(2)),
                   "notes": [], "source": {"page": KW_PAGE, "p": no}}
            terms.append(cur)
        elif cur is not None and text and not re.match(r"^(物品關鍵字一覽|本列表|這些名詞|例：|這種情況下)", text):
            cur["notes"].append(text)
    return terms


def parse_glossary():
    blocks = R.parse_blocks(GLOSSARY)
    out = []
    for no, off, text in blocks:
        text = clean(text)
        m = re.match(r"^([^：:]{2,12})[：:]\s*(.+)$", text)
        if not m:
            continue
        label = m.group(1).strip()
        if re.search(r"[，。；]", label):
            continue
        out.append({"term": label, "raw": label, "param": "",
                    "body": clean(m.group(2)), "notes": [],
                    "source": {"page": GLOSSARY, "p": no}})
    return out


def parse_numbered_terms(page):
    """【神器】／【神兵】這類：標題段＋後續「1. 2. 3.」條列。"""
    out = []
    cur = None
    for no, off, text in R.parse_blocks(page):
        text = clean(text)
        m = re.match(r"^【(.+?)】\s*$", text)
        if m:
            cur = {"term": clean(m.group(1)), "raw": clean(m.group(1)), "param": "",
                   "body": "", "notes": [], "source": {"page": page, "p": no}}
            out.append(cur)
            continue
        if cur is None:
            continue
        m2 = re.match(r"^\d+\s*[.、]\s*(.+)$", text)
        if m2:
            cur["notes"].append(clean(m2.group(1)))
        elif text and not cur["body"]:
            cur["body"] = text
    for t in out:
        if t["notes"]:
            t["body"] = t["notes"][0]
            t["notes"] = t["notes"][1:]
    return out


def parse_colon_page(page, max_label=12):
    out = []
    for no, off, text in R.parse_blocks(page):
        text = clean(text)
        m = re.match(r"^([^：:]{2,12})[：:]\s*(.{4,})$", text)
        if not m:
            continue
        label = m.group(1).strip()
        if re.search(r"[，。；、]", label) or label.startswith("例"):
            continue
        out.append({"term": label, "raw": label, "param": "",
                    "body": clean(m.group(2)), "notes": [],
                    "source": {"page": page, "p": no}})
    return out


def scan_usage():
    """資源頁裡實際出現的【X】與【X 數字】。"""
    usage = Counter()
    params = defaultdict(Counter)
    pages = defaultdict(set)
    for f in MD.rglob("*.md"):
        if f.name in ("README.md", "INDEX.md", "閱讀提示.md", "待確認清單.md"):
            continue
        text = f.read_text(encoding="utf-8")
        rel = str(f.relative_to(MD)).replace("\\", "/")[:-3]
        for m in re.finditer(r"【\s*([^】\s]{1,10}?)\s*(\d{1,3})?\s*】", text):
            name = m.group(1).strip()
            usage[name] += 1
            pages[name].add(rel)
            if m.group(2):
                params[name][m.group(2)] += 1
    return usage, params, pages


def main():
    terms = parse_item_keywords()
    glossary = parse_glossary()
    combat = []
    for pg in COMBAT:
        combat += parse_colon_page(pg)
    combat += parse_numbered_terms("規則/其他相關/物品與裝備位規則")
    usage, params, pages = scan_usage()

    ALIAS = {
        "高速優勢": "高速", "光明": "神聖", "黑暗": "褻瀆",
        "無限子彈": "無限彈藥", "暈眩": "眩暈", "投擲武器": "輕投擲武器",
        "重武器投擲": "重投擲武器", "長形武器": "長柄武器",
        "光": "光明", "暗": "黑暗",
    }
    defined = ({t["term"] for t in terms} | {g["term"] for g in glossary}
               | {c["term"] for c in combat} | set(ALIAS))

    # 補上使用量與參數分布
    for t in terms + glossary + combat:
        n = pages.get(t["term"], set())
        t["pages"] = len(n)
        t["param_values"] = dict(params.get(t["term"], Counter()).most_common(8))
        t["card"] = first_sentence(t["body"])
        t["notes"] = [clean(x) for x in t["notes"]][:3]

    # 別名與元素群組
    ALIASES = {
        "高速優勢": "高速", "光明": "神聖", "黑暗": "褻瀆",
        "無限子彈": "無限彈藥", "暈眩": "眩暈", "投擲武器": "輕投擲武器",
        "重武器投擲": "重投擲武器", "長形武器": "長柄武器",
        "光": "神聖", "暗": "褻瀆",
    }
    ELEMENTS = {
        "火": "火焰", "火焰": "火焰", "火屬性": "火焰",
        "水": "水流", "冰": "冰凍", "寒": "冰凍",
        "風": "風壓", "雷": "雷電", "電": "雷電",
        "土": "土石", "酸": "酸液", "毒": "毒素",
        "空間": "空間", "時間": "時間", "力場": "力場",
    }

    # 合併同名（物品關鍵字優先）
    merged = {}
    for t in combat + glossary + terms:
        merged.setdefault(t["term"], t)
    out = sorted(merged.values(), key=lambda x: -x.get("pages", 0))

    # 反向別名：每個詞掛上它的 aka
    rev = {}
    for alias, canon in ALIASES.items():
        rev.setdefault(canon, []).append(alias)
    for t in out:
        t["aka"] = sorted(rev.get(t["term"], []))
        if t["term"] in ELEMENTS.values():
            t["group"] = "元素"
        elif t.get("implicit"):
            t["group"] = "材質"
        elif t["source"]["page"].startswith("規則/關鍵字速查/物品關鍵字"):
            t["group"] = "物品關鍵字"
        else:
            t["group"] = "名詞"

    # 元素別名也掛到元素詞條（若已有定義）
    for alias, canon in ELEMENTS.items():
        for t in out:
            if t["term"] == canon and alias not in t["aka"]:
                t["aka"].append(alias)

    # 材質（隱性描述）：材質名散落在物品描述中，可能不帶【】
    MATERIALS = ["精金", "秘銀", "玄鐵", "寒鐵", "銀", "黃金", "龍骨", "星辰鐵", "隕鐵", "血鋼"]
    mat = Counter()
    mat_src = {}
    mat_pages = defaultdict(set)
    for f in MD.rglob("*.md"):
        if f.name in ("README.md", "INDEX.md", "閱讀提示.md", "待確認清單.md"):
            continue
        text = f.read_text(encoding="utf-8")
        rel = str(f.relative_to(MD)).replace("\\", "/")[:-3]
        for name in MATERIALS:
            if name in text:
                mat[name] += text.count(name)
                mat_pages[name].add(rel)
                mat_src.setdefault(name, rel)
    for name, n in mat.most_common(12):
        out.append({"term": name, "raw": name, "param": "", "implicit": True,
                    "card": "材質（隱性）：效果寫在攜帶此材質的物品描述裡；此詞條只做索引，不重複定義。",
                    "notes": [], "source": {"page": mat_src[name], "p": 0},
                    "pages": len(mat_pages[name]),
                    "param_values": {}})

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

    # 缺口
    missing = [(k, pages[k].__len__()) for k in usage
               if k not in defined and ALIAS.get(k, k) not in defined]
    missing.sort(key=lambda x: -x[1])
    unused = [t for t in terms if t.get("pages", 0) == 0]

    L = ["# 詞條整合與落差報告", "",
         "> 2026-12-08　來源：`規則/關鍵字速查/物品關鍵字`（44）、`專用名詞`（%d）、md-v2 資源頁" % len(glossary),
         "", "## 一、整合結果", "",
         "| 項目 | 數量 |", "|---|---:|",
         f"| 物品關鍵字 | {len(terms)} |",
         f"| 專用名詞 | {len(glossary)} |",
         f"| 合併後詞條 | {len(out)} |",
         f"| 資源頁出現的不同【標籤】 | {len(usage)} |",
         "", "## 二、資源在用、規則書沒定義（缺口，依使用頁數排序）", "",
         "| # | 標籤 | 使用頁數 |", "|---:|---|---:|"]
    for i, (k, n) in enumerate(missing[:40], 1):
        L.append(f"| {i} | 【{k}】 | {n} |")
    if len(missing) > 40:
        L.append(f"| … | 其餘 {len(missing)-40} 項 | |")
    L += ["", "## 三、規則書有定義、資源幾乎沒用（反向缺口）", "",
          "| 詞條 | 參數 | 使用頁數 |", "|---|---|---:|"]
    for t in unused:
        L.append(f"| {t['raw']} | {t['param'] or '—'} | 0 |")
    L += ["", "## 四、常用詞與參數", "",
          "| 詞條 | 使用頁數 | 參數分布 |", "|---|---:|---|"]
    for t in out[:20]:
        if t.get("pages"):
            vals = "、".join(f"{k}:{v}" for k, v in list(t["param_values"].items())[:5]) or "—"
            L.append(f"| {t['raw']} | {t['pages']} | {vals} |")
    L.append("")
    OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8")

    print(f"詞條 {len(out)}｜資源標籤 {len(usage)}｜缺口 {len(missing)}｜未使用 {len(unused)}")
    print("→", OUT_JSON)
    print("→", OUT_MD)


if __name__ == "__main__":
    main()
