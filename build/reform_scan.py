#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""改造類資源結構掃描：候選清單、階級數、強化數、兌換關係標記。"""
from __future__ import annotations

import io
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rule_digest as R  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "Resource"
OUT = ROOT / "work" / "rules-research"

LEVEL_RE = re.compile(r"^[DCBAS]{1,2}\s*級|^第[一二三四五六七八九十]+層")
PRICE_RE = re.compile(r"[DCBAS]{1,2}\s*\+\s*\d+|\d+\s*[xX]?[pP]")
FIELD_RE = re.compile(r"^(本質|價格|分類|前提|描述|屬性|特性|特殊|能量池|技能樹|體積)[：:]")

MARKERS = {
    "全部": r"必須全部|全部強化|均需|都要",
    "擇一": r"擇一|二選一|只能選擇其中|選擇其中一|只可選擇",
    "前提依賴": r"前提[：:][^。；]{0,40}(強化|改造|需|擁有)",
    "進階/升級": r"升級|進階|晉級|下一級",
    "差價": r"差價|補全差價",
    "互斥": r"不能同時|無法同時|互斥|不可並存",
    "累計": r"累計|每有|數量|改造數",
}


def pages():
    out = []
    for dp, _, fs in __import__("os").walk(RES / "資源" / "改造"):
        if "index.html" in fs:
            out.append(str(Path(dp).relative_to(RES)).replace("\\", "/"))
    return sorted(out)


def main():
    rows = []
    for rel in pages():
        blocks = R.parse_blocks(rel)
        texts = [t for _, _, t in blocks]
        levels = [t for t in texts if LEVEL_RE.match(t) and len(t) <= 14]
        fields = [t for t in texts if FIELD_RE.match(t)]
        prices = sorted({p for t in texts for p in PRICE_RE.findall(t)})
        marks = {k: sum(1 for t in texts if re.search(v, t)) for k, v in MARKERS.items()}
        # 條目：名稱型段落 + 下一段是欄位
        entries = 0
        for i, t in enumerate(texts):
            if (i + 1 < len(texts) and FIELD_RE.match(texts[i + 1])
                    and len(t) <= 30 and not FIELD_RE.match(t) and not LEVEL_RE.match(t)):
                entries += 1
        rows.append({
            "path": rel, "paragraphs": len(blocks),
            "chars": sum(len(t) for t in texts),
            "levels": len(levels), "level_titles": levels,
            "entries": entries, "prices": prices,
            "markers": {k: v for k, v in marks.items() if v},
        })

    rows.sort(key=lambda r: -r["entries"])
    out = OUT / "REFORM-CANDIDATES.json"
    out.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")

    print(f"改造資源 {len(rows)} 頁\n")
    print(f"{'條目':>4} {'級':>2} {'段':>4}  路徑 / 標記")
    for r in rows:
        if r["entries"] >= 2 or r["levels"] >= 2 or r["markers"]:
            m = ",".join(f"{k}×{v}" for k, v in r["markers"].items())[:44]
            print(f"{r['entries']:>4} {r['levels']:>2} {r['paragraphs']:>4}  {r['path'][3:]}  {m}")
    print(f"\n→ {out}")


if __name__ == "__main__":
    main()
