#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""規則語意分析：把第一輪掃描的候選分類、補上證據與適用範圍。

類別：
  R  資源專屬機制（只有一個資源頁在使用／定義）
  C  跨資源共通機制（≥2 個資源頁使用，且有用法說明）
  S  既有規則的補充說明（核心詞在規則區有定義，資源頁補細節）
  U  未定義機制（資源頁用到，但規則區與資源頁都沒有說明）
  A  術語別名（與規則區用詞只差字數／後綴）
  X  實質衝突（同一術語在規則區有不同數值簽章）
"""
from __future__ import annotations

import io
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "Resource"
OUT = ROOT / "work" / "rules-issues"

TAG = re.compile(r"<[^>]+>")
STYLE = re.compile(r"<(script|style)[^>]*>.*?</\1>", re.S | re.I)
FULL = {ord(c): ord(c) - 0xFEE0 for c in "０１２３４５６７８９ＡＢＣＤＳＥＦＧＨ"}
CJK = re.compile(r"[\u4e00-\u9fa5]")
PARAM = re.compile(r"^(?:\d+加骰|高速\d+|封閉\d+|破甲\d+|破魔\d+|傷害\d+)")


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
    return [p.strip() for p in re.split(r"(?<=[。！？；])", text) if len(p.strip()) >= 8]


def is_mechanism_name(k: str) -> bool:
    """像機制名稱：有中文、長度 2~10、不是算式或純數值。"""
    if not CJK.search(k):
        return False
    if re.search(r"[+\-=<>％%（）()]", k):
        return False
    core = re.sub(r"\d+", "", k)
    return 2 <= len(core) <= 10


def core_of(k: str) -> str:
    """取核心詞：8加骰→加骰、高速12→高速、4破魔→破魔。"""
    if PARAM.match(k):
        return re.sub(r"^\d+", "", k)
    return re.sub(r"\d+$", "", k)


def main():
    scan = json.load(io.open(OUT / "rules-scan.json", encoding="utf-8"))
    rules = pages("規則")
    res = pages("資源")
    rule_text = "\n".join(t for _, t in rules)
    rule_sents = sents(rule_text)
    page_sents = {rel: sents(t) for rel, t in res}

    items = []
    for entry in scan["undefined_keywords"]:
        k = entry["keyword"]
        if not is_mechanism_name(k):
            continue
        core = core_of(k)
        core = re.sub(r"^\d+", "", core)   # 4破魔 → 破魔
        uses, defines = [], []
        for rel, ss in page_sents.items():
            for s in ss:
                if k in s:
                    uses.append((rel, s))
                    if re.search(re.escape(k) + r"\s*[：:]\s*\S", s) or \
                       re.search(re.escape(k) + r"(是指|指的是|代表|即|的意思)", s) or \
                       re.search(r"【" + re.escape(k) + r"】", s):
                        defines.append((rel, s))
        use_pages = sorted({p for p, _ in uses})
        def_pages = sorted({p for p, _ in defines})

        rule_rel = [rs for rs in rule_sents if core in rs][:3]

        if rule_rel:
            cat = "S"
        elif len(def_pages) >= 2:
            cat = "C"
        elif len(def_pages) == 1:
            cat = "R"
        else:
            cat = "U"

        items.append({
            "keyword": k, "core": core, "count": entry["count"], "category": cat,
            "use_pages": use_pages[:5], "use_page_count": len(use_pages),
            "define_pages": def_pages[:5],
            "evidence": (defines[:2] or uses[:2]),
            "rule_related": rule_rel[:2],
        })

    # 別名：資源詞與規則詞只差字數／後綴
    rule_vocab = Counter(re.findall(r"[\u4e00-\u9fa5]{2,8}", rule_text))
    common_terms = [t for t, c in rule_vocab.items() if c >= 2 and len(t) >= 3]
    aliases = []
    for it in items:
        k = it["core"]
        if len(k) < 2:
            continue
        for t in common_terms:
            if k == t:
                continue
            if (k in t or t in k) and abs(len(k) - len(t)) <= 2:
                aliases.append({"resource": it["keyword"], "rule": t,
                                "reason": "相差 " + str(len(t) - len(k)) + " 字"})
                break
    seen = set()
    uniq = []
    for a in aliases:
        key = (a["resource"], a["rule"])
        if key not in seen:
            seen.add(key)
            uniq.append(a)

    # 衝突：多重定義且數值簽章不同
    conflicts = []
    for md in scan["multi_definitions"]:
        sigs = defaultdict(list)
        for d in md["definitions"]:
            sigs[tuple(re.findall(r"\d+", d))].append(d)
        if len(sigs) >= 2:
            conflicts.append({"term": md["term"], "variants": [
                {"numbers": list(k), "example": v[0][:160]} for k, v in sigs.items()]})

    data = {"generated": "2026-12-07", "items": items,
            "aliases": uniq, "conflicts": conflicts}
    (OUT / "semantics.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")

    c = Counter(it["category"] for it in items)
    print("合格候選", len(items), "→", {"R 資源專屬": c["R"], "C 跨資源共通": c["C"],
                                  "S 規則補充": c["S"], "U 未定義": c["U"]})
    print("別名", len(uniq), "| 數值衝突", len(conflicts))
    for label, code in (("跨資源共通", "C"), ("規則補充", "S"), ("未定義", "U"), ("資源專屬", "R")):
        print(f"\n{label}（前 6）：")
        for it in [x for x in items if x["category"] == code][:6]:
            print("  %-10s %2d 頁  e.g. %s" % (it["keyword"], it["use_page_count"],
                                               (it["use_pages"] or ["-"])[0][:40]))


if __name__ == "__main__":
    main()
