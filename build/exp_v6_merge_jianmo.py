#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""劍魔魔導書：資訊回流示範（整合版 v2）

修正 v1 的錯誤：
  - 屬性/技能逐級解析總綱的「基本加成」原文（D:智1 C:智2 B:智2 決2 A:智3 決3），再替換為敏捷/白刃
  - 共通特性不再是六項固定清單，而是各級「特性：」行實際列出的名稱
  - 甲冑（B 級「魔術甲冑」、A 級「提升-魔術甲冑」）依 p7 替換
"""
from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "work" / "experiment" / "v6"
JIANMO = "資源_魔導書_劍魔魔導書"


def paras() -> dict[str, str]:
    t = (BASE / "in" / f"{JIANMO}.txt").read_text(encoding="utf-8")
    out = {}
    for line in t.split("\n"):
        m = re.match(r"^\[p(\d+)\]\s*(.+)$", line.strip())
        if m:
            out[m.group(1)] = m.group(2).strip()
    return out


def levels() -> dict:
    md = (BASE / "out" / "資源_魔導書_魔導書總綱.md").read_text(encoding="utf-8")
    body = md.split("## 段號對照")[0]
    parts = re.split(r"(?m)^###\s+([A-S] 級[^\n]*)$", body)
    out = {}
    for i in range(1, len(parts), 2):
        head = parts[i].strip()
        chunk = parts[i + 1]
        lines = [l.strip() for l in chunk.split("\n") if l.strip() and not l.strip().startswith("#")]
        d = {"head": head, "traits": [], "prose": [], "energy": "", "skilltree": ""}
        for l in lines:
            if l.startswith("特性："):
                raw = l[3:].strip()
                names = [re.sub(r"（[^）]*）", "", x).strip() for x in re.split(r"[，、]", raw)]
                d["traits"] = [n for n in names if n]
            elif l.startswith("能量池："):
                d["energy"] = l[4:].strip()
            elif l.startswith("技能樹："):
                d["skilltree"] = l[4:].strip()
            else:
                d["prose"].append(l)
        # 基本加成句（含屬性/技能）
        bonus = next((p for p in d["prose"] if "修行加值" in p), "")
        d["bonus"] = bonus
        out[head[0]] = d
    return out


def to_jianmo(bonus: str) -> str:
    """把總綱的基本加成句，換成劍魔的實際值（智力→敏捷、神祕學→白刃）。"""
    if not bonus:
        return ""
    b = bonus.replace("智力", "敏捷").replace("神祕學", "白刃")
    return b


def main():
    p = paras()
    lv = levels()

    head = "".join(f"<p>{html.escape(p[str(i)])}</p>" for i in range(2, 10))

    own = {
        "D": [("劍魔", [11])],
        "C": [("C 級施法：以劍施法", [13, 14, 15])],
        "B": [("劍魔", [17])],
        "A": [("劍魔", [19]), ("劍之精靈", [20])],
    }
    spells = {
        "D": [("魔力爆發（D+500）", [29, 30, 31, 32])],
        "C": [("劍之精靈（DD+1000）", [34])],
        "B": [("飛劍之舞", [35, 36, 37, 38, 39]), ("劍靈罩", [40, 41, 42, 43, 44])],
        "A": [("大地之劍", [45, 46, 47, 48, 49]), ("流星雨", [50, 51, 52, 53, 54, 55, 56])],
    }
    # p7：不提供魔術甲冑，改為每級額外附贈一個特性
    ARMOR_TRAITS = {"魔術甲冑", "提升 - 魔術甲冑", "提升-魔術甲冑"}

    secs = []
    for level in ("D", "C", "B", "A"):
        d = lv[level]
        bonus = to_jianmo(d["bonus"])
        parts_b = [x.strip("。 .") for x in re.split(r"[，,]", bonus) if x.strip()]
        attr_line = "、".join(x for x in parts_b if "提升" not in x)
        skill_line = "、".join(x for x in parts_b if "提升" in x)
        traits = [t for t in d["traits"] if t not in ARMOR_TRAITS]
        replaced = [t for t in d["traits"] if t in ARMOR_TRAITS]
        own_names = [n for n, _ in own[level]]
        LINK = "<a href=\'../魔導書/index.html#資源_魔導書_魔導書總綱\'>{}</a>"
        trait_html = "、".join((LINK.format(t) if t not in own_names else t) for t in traits + own_names)

        rows = [
            ("價格", d["head"], "《魔導書總綱》"),
            ("屬性", attr_line or "（總綱未列）", "總綱＋p5（智力→敏捷）"),
            ("技能", skill_line or "（總綱未列）", "總綱＋p5（神祕學→白刃）"),
            ("能量池", "魔力（p9：獲得白刃技能值提升；冥想一小時回復白刃技能值／點）", "總綱＋p9"),
            ("技能樹", "開啓劍魔專有技能樹（p3）", "總綱＋p3"),
            ("特性", trait_html + ("；原「" + "、".join(replaced) + "」依 p7 改為每級額外附贈一個特性" if replaced else ""),
             "總綱＋p7"),
        ]
        tr = "".join(f"<tr><th>{html.escape(k)}</th><td>{v if k == '特性' else html.escape(v)}</td>"
                     f"<td class='src'>{html.escape(s)}</td></tr>" for k, v, s in rows)
        body = [f"<h2>{html.escape(d['head'])}</h2>",
                f"<table class='spec'><tr><th>項目</th><th>實際內容</th><th>來源</th></tr>{tr}</table>"]

        body.append("<h3>共通特性原文（《魔導書總綱》）</h3>")
        body.append('<p class="note">以下為總綱原文（含「智力」「神祕學」字樣）；'
                    '劍魔的實際替換值見上方表格。</p>')
        for line in d["prose"]:
            cls = "xref skip" if line in replaced else "xref"
            body.append(f'<div class="{cls}"><span class="tag">跨頁引用・{level} 級</span>'
                        f'<p>{html.escape(line)}</p></div>')

        if own[level]:
            body.append("<h3>專有特性</h3>")
            for n, ps in own[level]:
                txt = " ".join(p[str(i)] for i in ps)
                body.append(f'<div class="own"><b>{html.escape(n)}</b>'
                            f'<span class="tag">原文 p{ps[0]}–p{ps[-1]}</span><p>{html.escape(txt)}</p></div>')

        if spells[level]:
            body.append("<h3>專有法術</h3>")
            for n, ps in spells[level]:
                txt = " ".join(p[str(i)] for i in ps)
                body.append(f'<div class="own"><b>{html.escape(n)}</b>'
                            f'<span class="tag">原文 p{ps[0]}–p{ps[-1]}</span><p>{html.escape(txt)}</p></div>')
        secs.append("<section>" + "".join(body) + "</section>")

    doc = f"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>劍魔魔導書（資訊回流示範）</title><style>
body{{margin:0;background:#faf9f7;color:#222;font:16px/1.85 -apple-system,"Noto Sans TC","Microsoft JhengHei",sans-serif}}
header{{position:sticky;top:0;background:#fff;border-bottom:1px solid #e4e4e4;padding:10px 16px;z-index:9}}
header h1{{font-size:15px;margin:0;color:#8a5a2b}}
main{{max-width:860px;margin:0 auto;padding:20px}}
h1{{font-size:24px;margin:6px 0 16px;padding-left:10px;border-left:5px solid #8a5a2b;color:#7a4a1e}}
h2{{font-size:20px;margin:24px 0 10px;padding:6px 10px;background:#f6f1e6;border-radius:4px;color:#6b4a1f}}
h3{{font-size:15px;margin:16px 0 6px;color:#5a4630;border-bottom:1px dashed #d8c9ab;padding-bottom:3px}}
table.spec{{border-collapse:collapse;width:100%;font-size:14px;margin:8px 0 12px}}
table.spec th,table.spec td{{border:1px solid #e4ded2;padding:6px 9px;text-align:left;vertical-align:top}}
table.spec th{{background:#faf6ee;width:80px}}
table.spec td.src{{color:#9a8f7c;font-size:12px;width:150px}}
.xref{{background:#fdf3e3;border-left:3px solid #c98b2b;padding:6px 12px;margin:6px 0;border-radius:0 4px 4px 0;font-size:15px}}
.xref.skip{{background:#f3f3f3;border-left-color:#aaa;color:#888;text-decoration:line-through}}
.own{{background:#f2f6ff;border-left:3px solid #4a7bd0;padding:8px 12px;margin:8px 0;border-radius:0 4px 4px 0}}
.note{{font-size:12px;color:#9a8f7c;margin:2px 0 8px}}
.tag{{font-size:11px;color:#9a8f7c;margin-left:8px}}
p{{margin:6px 0}}
</style></head><body>
<header><h1>劍魔魔導書：資訊回流示範 v2（總綱＝構成資訊）</h1></header>
<main>
<h1>魔劍士――特殊魔導書</h1>
{head}
{''.join(secs)}
<p style="color:#9a8f7c;font-size:13px;margin-top:26px">p8：劍魔魔導書無法提升至 S 級。</p>
</main></body></html>"""
    out = ROOT / "reader" / "v6-preview" / "劍魔回流" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")
    print("→", out)


if __name__ == "__main__":
    main()
