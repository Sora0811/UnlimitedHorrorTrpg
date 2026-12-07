#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""規則語意分析 v2。

v1 的誤判（本輪修正）：
  1. 資源條目名（【南拳北腿】等）被當成未定義機制
  2. 物品分類（【暗器】【紙牌】）與流派名被當成機制
  3. 數值描述（4破魔、高速5）被當成術語
  4. 規則定義與「免疫／無視該規則」的能力被當成衝突

改進：先判斷「它是不是條目名／分類／數值」，再判斷語意角色；
衝突只在「同術語的多個定義句」成立，並另行標記例外條文。
"""
from __future__ import annotations

import io
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "Resource"
MD = ROOT / "md-v2"
OUT = ROOT / "work" / "rules-issues"

TAG = re.compile(r"<[^>]+>")
STYLE = re.compile(r"<(script|style)[^>]*>.*?</\1>", re.S | re.I)
FULL = {ord(c): ord(c) - 0xFEE0 for c in "０１２３４５６７８９ＡＢＣＤＳＥＦＧＨ"}
CJK = re.compile(r"[\u4e00-\u9fa5]")
EXCEPTION_WORDS = ("免疫", "無視", "不受", "例外", "不受影響", "抵抗")


def norm(t: str) -> str:
    t = t.translate(FULL)
    t = re.sub(r"(?<=[\u4e00-\u9fa5])\s+(?=[\u4e00-\u9fa5])", "", t)
    t = re.sub(r"(?<=[0-9])\s+(?=[\u4e00-\u9fa5])", "", t)
    t = re.sub(r"(?<=[\u4e00-\u9fa5])\s+(?=[0-9])", "", t)
    return t


def plain(html: str) -> str:
    t = STYLE.sub(" ", html)
    t = TAG.sub(" ", t)
    t = t.replace("&nbsp;", " ").replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    t = re.sub(r"[ \t\u3000]+", " ", t).strip()
    return norm(t)


def pages(section):
    out = []
    for dp, _, fs in __import__("os").walk(RES / section):
        if "index.html" in fs:
            rel = str(Path(dp).relative_to(RES)).replace("\\", "/")
            out.append((rel, plain(io.open(Path(dp) / "index.html", encoding="utf-8").read())))
    return sorted(out)


def sents(text):
    return [p.strip() for p in re.split(r"(?<=[。！？；])", text) if len(p.strip()) >= 6]


def headings_index():
    """md-v2 的所有標題 → 出現在哪些頁（用於判斷「這是條目名」）。"""
    idx = defaultdict(set)
    for dp, _, fs in __import__("os").walk(MD / "資源"):
        for f in fs:
            if not f.endswith(".md"):
                continue
            rel = str((Path(dp) / f).relative_to(MD).with_suffix("")).replace("\\", "/")
            for line in io.open(Path(dp) / f, encoding="utf-8"):
                m = re.match(r"^#{1,6}\s+(.+?)\s*$", line)
                if m:
                    idx[norm(m.group(1))].add(rel)
    return idx


def main():
    scan = json.load(io.open(OUT / "rules-scan.json", encoding="utf-8"))
    rules = pages("規則")
    res = pages("資源")
    rule_text = "\n".join(t for _, t in rules)
    rule_sents = sents(rule_text)
    page_sents = {rel: sents(t) for rel, t in res}
    head_idx = headings_index()

    items = []
    for entry in scan["undefined_keywords"]:
        k = entry["keyword"]
        core = re.sub(r"^\d+", "", re.sub(r"\d+$", "", k))
        if not CJK.search(core) or len(core) < 2:
            continue

        occ = []          # (page, sentence)
        for rel, ss in page_sents.items():
            for s in ss:
                if k in s:
                    occ.append((rel, s))
        if not occ:
            continue
        use_pages = sorted({p for p, _ in occ})

        # 1) 資源條目名？（同字串是某頁的標題）
        as_heading = sorted(head_idx.get(norm(k), set()))
        # 2) 物品分類？（出現在「分類：」之後）
        cat_ctx = sum(1 for _, s in occ if re.search(r"分類[：:]\s*[^\s，。]*" + re.escape(k), s))
        # 3) 數值描述？（純數字開頭或含數字）
        numeric = bool(re.match(r"^\d", k)) and not re.search(r"加骰|加值|減值|抗性|等級", k)

        # 4) 定義句
        defines = [(p, s) for p, s in occ
                   if re.search(re.escape(k) + r"\s*[：:]\s*\S", s)
                   or re.search(re.escape(k) + r"(是指|指的是|代表|即|的意思)", s)]
        rule_rel = [rs for rs in rule_sents if core in rs][:3]

        if as_heading or cat_ctx >= max(1, len(occ) // 2):
            cat = "N"   # 資源名稱／物品分類，不是機制
        elif numeric:
            cat = "V"   # 數值描述
        elif rule_rel:
            cat = "S"
        elif len({p for p, _ in defines}) >= 2:
            cat = "C"
        elif defines:
            cat = "R"
        else:
            # 頁內若已有同名的欄位式定義（價格／描述／效果）→ 視為條目自述
            selfdef = [p for p, s in occ if re.search(re.escape(k) + r"[^。]{0,30}(價格|描述|效果)[：:]", s)]
            cat = "R" if selfdef else "U"

        items.append({
            "keyword": k, "core": core, "count": entry["count"], "category": cat,
            "use_page_count": len(use_pages), "use_pages": use_pages[:5],
            "as_heading": as_heading[:3], "category_context": cat_ctx,
            "evidence": (defines[:2] or occ[:2]),
            "rule_related": rule_rel[:2],
        })

    # 衝突：只認「術語：…」形式的定義句，且排除分隔線與例外敘述
    conflicts = []
    for md in scan["multi_definitions"]:
        term = md["term"]
        defs = []
        for rel, t in rules:
            for s in sents(t):
                if re.search(re.escape(term) + r"\s*[：:]\s*\S", s):
                    defs.append((rel, s))
        defs = [(r, s) for r, s in defs if not re.fullmatch(r"[=\-—_·．.\s]+", s)]
        if len({norm(s) for _, s in defs}) < 2:
            continue
        has_exc = any(any(w in s for w in EXCEPTION_WORDS) for _, s in defs)
        conflicts.append({"term": term, "kind": "例外條文" if has_exc else "定義差異",
                          "definitions": [{"source": r, "text": s[:180]} for r, s in defs[:4]]})

    data = {"generated": "2026-12-07", "version": 2, "items": items, "conflicts": conflicts}
    (OUT / "semantics-v2.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")

    c = Counter(it["category"] for it in items)
    print("候選", len(items), "→", {k: c[k] for k in "NVR CSU".replace(" ", "")})
    print("衝突候選", len(conflicts), "（例外條文", sum(1 for x in conflicts if x["kind"] == "例外條文"), "）")


if __name__ == "__main__":
    main()
