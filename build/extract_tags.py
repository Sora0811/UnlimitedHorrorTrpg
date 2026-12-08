#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""從 md-v2 抽取可篩選的標籤（面向），輸出 reader/tags.json 與統計。

面向：
  分類   資源/改造/科技本質改造/... 的路徑層級
  本質   本質：科技本質 / 魔幻本質 / 特異本質 / 自然本質
  階級   D/C/B/A/S 級（標題或價格支線）
  價格   價格：D+500（支線＋分數）
  特性   特性：a、b
  分類標記 分類：【改造】【插件】
  關鍵字 內文出現 ≥2 次的【X】
"""
from __future__ import annotations

import io
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MD = ROOT / "md-v2"
OUT = ROOT / "reader" / "tags.json"

GRADE = ["D", "DD", "C", "CC", "B", "BB", "A", "AA", "S"]


def main():
    links = re.findall(r"\[([^\]]+)\]\(([^)]+)\)", (MD / "INDEX.md").read_text(encoding="utf-8"))
    from urllib.parse import unquote
    rows = []
    for name, url in links:
        rel = unquote(url).lstrip("./")
        src = MD / rel
        if not src.is_file():
            continue
        text = src.read_text(encoding="utf-8")
        path = rel[:-3]
        parts = path.split("/")
        cats = parts[1:] if parts[0] == "資源" else parts

        m_ess = re.search(r"本質[：:]\s*([^\n　 ]+)", text)
        ess = (m_ess.group(1) if m_ess else "").strip("、，,。")
        for short, full in (("特異", "特異本質"), ("自然", "自然本質"),
                            ("科技", "科技本質"), ("魔幻", "魔幻本質")):
            if ess == short:
                ess = full
        essence = type("X", (), {"group": staticmethod(lambda i: ess)})()
        price = re.search(r"價格[：:]\s*([A-Z]{1,2}\s*\+?\s*\d+|\d+\s*[xX]?[pP])", text)
        # 階級只看「本頁提供的」：價格支線＋二級標題（## D 級）
        g_price = {m.group(1) for m in re.finditer(r"價格[：:]\s*(D{1,2}|C{1,2}|B{1,2}|A{1,2}|S)\s*\+", text)}
        g_head = {m.group(1) for m in re.finditer(r"(?m)^##\s*(D{1,2}|C{1,2}|B{1,2}|A{1,2}|S)\s*級", text)}
        grades = sorted(g_price | g_head, key=GRADE.index)
        feats = []
        for m in re.finditer(r"特性[：:]\s*([^\n]+)", text):
            for f in re.split(r"[，,、]", m.group(1)):
                f = f.strip()
                f = re.sub(r"[（(][^）)]*[）)]", "", f).strip()
                if 2 <= len(f) <= 12 and f not in feats:
                    feats.append(f)
        tags = re.findall(r"【([^】\n]{1,8})】", text)
        kw = [k for k, c in Counter(tags).most_common(6) if c >= 2]
        marks = re.findall(r"分類[：:]\s*(【[^】]+】)", text)

        rows.append({
            "n": name, "p": path + "/",
            "cats": cats, "essence": essence.group(1) if essence else "",
            "grades": grades, "price": price.group(1).replace(" ", "") if price else "",
            "feats": feats[:8], "kw": kw,
            "marks": [m.strip("【】") for m in marks],
        })

    OUT.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")

    def facet(key):
        c = Counter()
        for r in rows:
            v = r[key]
            if isinstance(v, list):
                c.update(v)
            elif v:
                c[v] += 1
        return c.most_common(12)

    print("頁數", len(rows))
    print("本質:", facet("essence"))
    print("階級:", facet("grades"))
    print("頂層分類:", Counter(r["cats"][0] for r in rows if r["cats"]).most_common(12))
    print("第二大類:", Counter(r["cats"][1] for r in rows if len(r["cats"]) > 1).most_common(8))
    print("特性(前 10):", Counter(x for r in rows for x in r["feats"]).most_common(10))
    print("關鍵字(前 10):", Counter(x for r in rows for x in r["kw"]).most_common(10))
    print("→", OUT)


if __name__ == "__main__":
    main()
