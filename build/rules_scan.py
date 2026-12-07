#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Phase 4 前置掃描：從 2.34 資源與規則原文抓出可追溯的規則問題候選。

問題類型：
  A 未被規則書定義的機制（資源用到的【關鍵字】在規則區找不到）
  B 重複出現的共通規則（多頁逐字重複的句子）
  C 術語差異（同一概念多種寫法，供人工確認）
  D 條文衝突（同一術語在規則區有多個不同定義句）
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


def pages(section: str):
    out = []
    for dp, _, fs in __import__("os").walk(RES / section):
        if "index.html" in fs:
            rel = str(Path(dp).relative_to(RES)).replace("\\", "/")
            out.append((rel, plain(io.open(Path(dp) / "index.html", encoding="utf-8").read())))
    return sorted(out)


def sentences(text: str):
    out = []
    for p in re.split(r"(?<=[。！？；])", text):
        p = p.strip()
        if len(p) < 12:
            continue
        if re.fullmatch(r"[=\-—_·．.\s]+", p):
            continue
        out.append(p)
    return out


def main():
    rule_pages = pages("規則")
    res_pages = pages("資源")
    rule_text = norm("\n".join(t for _, t in rule_pages))

    # A. 關鍵字
    kw = Counter()
    kw_where = defaultdict(list)
    for rel, text in res_pages:
        for m in re.finditer(r"【([^】]{1,14})】", text):
            k = norm(m.group(1).strip())
            kw[k] += 1
            if len(kw_where[k]) < 3:
                kw_where[k].append(rel)
    undefined = []
    for k, c in kw.items():
        if c < 2:
            continue
        base = re.sub(r"\d+$", "", k)          # 高速12 → 高速
        base = base.replace("加骰", "加骰")
        if base and base in rule_text:
            continue
        if k in rule_text:
            continue
        undefined.append((k, c, kw_where[k]))

    # B. 重複句子
    sent_pages = defaultdict(set)
    sent_sample = {}
    for rel, text in res_pages:
        for s in sentences(text):
            key = norm(s)
            sent_pages[key].add(rel)
            sent_sample.setdefault(key, s)
    repeated = [(k, len(v), sent_sample[k], sorted(v)[:3])
                for k, v in sent_pages.items() if len(v) >= 8]
    repeated.sort(key=lambda x: -x[1])

    # C. 加值／減值術語
    bonus = Counter()
    for _, text in res_pages:
        for m in re.finditer(r"([\u4e00-\u9fa5]{2,4})(加值|減值)", text):
            base = re.sub(r"^[點的得該其此為是獲得提供增加減少再每各與和及]", "", m.group(1))
            if len(base) >= 2:
                bonus[base + m.group(2)] += 1

    # D. 規則區同一術語的多重定義
    defs = {}
    for t, _ in bonus.most_common(50):
        base = t[:-2]
        hits = [s for s in sentences(rule_text) if base in s and ("加值" in s or "減值" in s)]
        uniq = sorted({norm(h) for h in hits})
        if len(uniq) >= 2:
            defs[t] = uniq[:4]

    OUT.mkdir(parents=True, exist_ok=True)
    data = {
        "generated": "2026-12-07",
        "rule_pages": len(rule_pages),
        "resource_pages": len(res_pages),
        "undefined_keywords": [
            {"keyword": k, "count": c, "examples": e}
            for k, c, e in sorted(undefined, key=lambda x: -x[1])[:150]],
        "repeated_sentences": [
            {"text": s, "pages": n, "examples": e} for _, n, s, e in repeated[:100]],
        "bonus_terms": [{"term": t, "count": c} for t, c in bonus.most_common(50)],
        "multi_definitions": [{"term": t, "definitions": d} for t, d in defs.items()],
    }
    (OUT / "rules-scan.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")

    print(f"規則頁 {len(rule_pages)}／資源頁 {len(res_pages)}")
    print(f"A 未被定義的關鍵字：{len(undefined)} 個（≥2 次）")
    for k, c, e in sorted(undefined, key=lambda x: -x[1])[:8]:
        print(f"   {k} × {c}  e.g. {e[0]}")
    print(f"B 重複句（≥8 頁）：{len(repeated)} 條")
    for _, n, s, e in repeated[:5]:
        print(f"   [{n} 頁] {s[:48]}")
    print(f"C 加值／減值術語：{len(bonus)} 種；前 5：{[t for t, _ in bonus.most_common(5)]}")
    print(f"D 多重定義：{len(defs)} 個術語")
    for t, d in list(defs.items())[:3]:
        print(f"   {t}: {len(d)} 種說法")


if __name__ == "__main__":
    main()
