#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 semantics.json 整理成可供討論的規則補充草案（Markdown）。"""
from __future__ import annotations

import io
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "Resource"
OUT = ROOT / "work" / "rules-issues"

TAG = re.compile(r"<[^>]+>")
STYLE = re.compile(r"<(script|style)[^>]*>.*?</\1>", re.S | re.I)


def plain(html: str) -> str:
    t = STYLE.sub(" ", html)
    t = TAG.sub(" ", t)
    t = t.replace("&nbsp;", " ")
    return re.sub(r"[ \t\u3000]+", " ", t).strip()


def rule_sentences():
    """規則區所有句子 → {句子: 頁面}（供衝突候選附來源）。"""
    out = {}
    for dp, _, fs in __import__("os").walk(RES / "規則"):
        if "index.html" in fs:
            rel = str(Path(dp).relative_to(RES)).replace("\\", "/")
            txt = plain(io.open(Path(dp) / "index.html", encoding="utf-8").read())
            for s in re.split(r"(?<=[。！？；])", txt):
                s = s.strip()
                if len(s) >= 10:
                    out.setdefault(s, rel)
    return out


def main():
    data = json.load(io.open(OUT / "semantics.json", encoding="utf-8"))
    items = data["items"]
    aliases = data["aliases"]
    conflicts = data["conflicts"]
    rule_map = rule_sentences()

    by = defaultdict(list)
    for it in items:
        by[it["category"]].append(it)

    L = []
    L.append("# 2.34 規則補充草案（第一版，供討論）")
    L.append("")
    L.append("> 產生：2026-12-07　資料：`work/rules-issues/semantics.json`、`rules-scan.json`")
    L.append("> 依據：`Resource/資源/**/index.html` 與 `Resource/規則/**/index.html` 原文；未引用 3.26 內容。")
    L.append("> 本文件只整理**證據與候選分類**；每一項的「決議」欄留給維護者。")
    L.append("")
    L.append("## 一、方法與界線")
    L.append("")
    L.append("| 步驟 | 做法 |")
    L.append("|---|---|")
    L.append("| 候選抽取 | 資源頁 `【關鍵字】` 出現 ≥2 次、且規則區找不到同詞 |")
    L.append("| 機制名稱過濾 | 需含中文、長度 2–10、不是算式或純數值 |")
    L.append("| 定義判定 | 同頁出現 `關鍵字：…`、`關鍵字是指…`、`【關鍵字】` 等解釋語氣 |")
    L.append("| 分類 | 規則區有核心詞→S；≥2 頁有定義→C；1 頁→R；都沒有→U |")
    L.append("| 別名 | 資源詞與規則區詞只差 1–2 字且有包含關係 |")
    L.append("| 衝突候選 | 同一術語在規則區有多組不同數值簽章（僅為候選，需人工判定） |")
    L.append("")
    c = {k: len(v) for k, v in by.items()}
    L.append("| 類別 | 數量 | 性質 |")
    L.append("|---|---:|---|")
    L.append(f"| 跨資源共通機制（C） | {c.get('C',0)} | 多頁共用，可望統整為共通詞條 |")
    L.append(f"| 資源專屬機制（R） | {c.get('R',0)} | 單頁定義，保留在該資源即可 |")
    L.append(f"| 既有規則補充（S） | {c.get('S',0)} | 規則區有核心詞，資源頁補細節 |")
    L.append(f"| 未定義機制（U） | {c.get('U',0)} | 無任何說明，需維護者裁定 |")
    L.append(f"| 術語別名（A） | {len(aliases)} | 用詞差異，可由文字證據判定 |")
    L.append(f"| 衝突候選（X） | {len(conflicts)} | 需人工判定是否真衝突 |")
    L.append("")

    # A. 跨資源共通
    L.append("## 二、跨資源共通機制（C）")
    L.append("")
    L.append("這些機制在多個資源頁出現；若同一詞在不同頁有不同數值，應抽成共通詞條並標明適用範圍。")
    L.append("")
    L.append("| # | 機制 | 使用頁數 | 代表來源 | 原文（節錄） | 建議 |")
    L.append("|---|---|---:|---|---|---|")
    for i, it in enumerate(sorted(by.get("C", []), key=lambda x: -x["use_page_count"])[:24], 1):
        ev = it["evidence"][0] if it["evidence"] else ("", "")
        L.append("| %d | 【%s】 | %d | `%s` | %s | 抽為共通詞條，附各頁差異 |"
                 % (i, it["keyword"], it["use_page_count"], ev[0], ev[1][:70].replace("|", "｜")))
    L.append("")

    # B. 資源專屬
    L.append("## 三、資源專屬機制（R）")
    L.append("")
    L.append("只在單一資源頁出現並自帶說明；建議保留於該資源的「特殊規則」段落，不升級為全書共通詞。前十項：")
    L.append("")
    L.append("| # | 機制 | 頁數 | 來源 | 原文（節錄） |")
    L.append("|---|---|---:|---|---|")
    for i, it in enumerate(sorted(by.get("R", []), key=lambda x: -x["count"])[:10], 1):
        ev = it["evidence"][0] if it["evidence"] else ("", "")
        L.append("| %d | 【%s】 | %d | `%s` | %s |"
                 % (i, it["keyword"], it["use_page_count"], ev[0], ev[1][:70].replace("|", "｜")))
    L.append("")
    L.append(f"其餘 {max(c.get('R',0)-10,0)} 項見 `semantics.json`。")
    L.append("")

    # C. 規則補充
    L.append("## 四、既有規則的補充說明（S）")
    L.append("")
    if by.get("S"):
        L.append("| 機制 | 頁數 | 規則區相關句 | 資源頁原文 |")
        L.append("|---|---:|---|---|")
        for it in by["S"]:
            ev = it["evidence"][0] if it["evidence"] else ("", "")
            rs = it["rule_related"][0] if it["rule_related"] else ""
            L.append("| 【%s】 | %d | %s | `%s`：%s |"
                     % (it["keyword"], it["use_page_count"], rs[:60].replace("|", "｜"),
                        ev[0], ev[1][:70].replace("|", "｜")))
    else:
        L.append("本輪沒有符合條件的候選。")
    L.append("")

    # D. 未定義
    L.append("## 五、未定義機制（U）— 需維護者決策")
    L.append("")
    L.append("資源頁直接使用、但規則區與資源頁都沒有說明。這些**無法由原文自行補齊**，必須裁定。")
    L.append("")
    L.append("| # | 機制 | 頁數 | 來源 | 原文 | 待決問題 |")
    L.append("|---|---|---:|---|---|---|")
    for i, it in enumerate(by.get("U", []), 1):
        ev = it["evidence"][0] if it["evidence"] else ("", "")
        L.append("| %d | 【%s】 | %d | `%s` | %s | 是否補定義？屬世界觀用語或機制？ |"
                 % (i, it["keyword"], it["use_page_count"], ev[0], ev[1][:70].replace("|", "｜")))
    L.append("")

    # E. 別名
    L.append("## 六、術語別名（A）")
    L.append("")
    if aliases:
        L.append("| 資源用詞 | 規則區用詞 | 差異 | 建議 |")
        L.append("|---|---|---|---|")
        for a in aliases:
            L.append("| %s | %s | %s | 併入別名表或統一寫法 |"
                     % (a["resource"], a["rule"], a["reason"]))
    else:
        L.append("本輪沒有高信度別名。")
    L.append("")

    # F. 衝突候選
    L.append("## 七、實質衝突候選（X）— 需人工判定")
    L.append("")
    L.append("同一術語在規則區出現多組不同數值簽章。以下只列**定義句**（句中含有該術語且緊接冒號或定義語氣），")
    L.append("並附規則頁路徑供核對；是否真衝突由維護者判定。")
    L.append("")
    shown = 0
    for cf in conflicts:
        term = cf["term"]
        defs = []
        for s, rel in rule_map.items():
            if term in s and (term + "：" in s or term + ":" in s):
                defs.append((rel, s))
        if len(defs) < 2:
            continue
        shown += 1
        L.append(f"### {term}")
        L.append("")
        for rel, s in defs[:4]:
            L.append(f"- `{rel}`：{s[:140]}")
        L.append("")
        if shown >= 10:
            break
    if shown == 0:
        L.append("本輪沒有找到同術語的多個定義句（先前的數值簽章差異多為句子中不相關的數字，不列為衝突）。")
        L.append("")
    L.append(f"另有 {len(conflicts)} 組數值簽章差異清單，見 `semantics.json` 的 `conflicts`。")
    L.append("")

    # G. 分流
    L.append("## 八、分流：可由證據釐清 vs 需維護者決策")
    L.append("")
    L.append("| 類別 | 可由原文證據釐清 | 需維護者決策 |")
    L.append("|---|---|---|")
    L.append(f"| C 跨資源共通 | 可（各頁已有說明，只需統整） | 是否需要合併為單一詞條 |")
    L.append(f"| R 資源專屬 | 可（留在原頁） | 是否升格為共通機制 |")
    L.append(f"| S 規則補充 | 部分（資源頁有細節） | 補寫位置與效力 |")
    L.append(f"| U 未定義 | 否 | **是**（是否補定義／是否屬世界觀用語） |")
    L.append(f"| A 別名 | 可（文字差異明確） | 採用哪一種寫法 |")
    L.append(f"| X 衝突 | 部分（可列出差異） | **是**（哪個版本為準） |")
    L.append("")

    (OUT / "RULES-SUPPLEMENT-DRAFT.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("寫入", OUT / "RULES-SUPPLEMENT-DRAFT.md", len(L), "行")
    print("A/C/R/S/U 數量：", {k: c.get(k, 0) for k in "ACRSU"})


if __name__ == "__main__":
    main()
