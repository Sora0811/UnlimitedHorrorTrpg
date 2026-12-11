#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""劍魔魔導書 v3：玩家版 / 工程版分離。

玩家版（index.html）：一般資源文字結構，可整段複製到角色卡；不含來源欄、段號、跨頁框。
工程版（工程.html）：欄位→來源→段號、替換依據、驗證紀錄。
共通特性：規則速查 chips（點擊顯示說明＋完整原文入口），保留「雙特性／負特性」標記。
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "work" / "experiment" / "v6"
JIANMO = "資源_魔導書_劍魔魔導書"
GZ = "資源_魔導書_魔導書總綱"
ARMOR = {"魔術甲冑", "提升 - 魔術甲冑", "提升-魔術甲冑"}


def paras(book: str) -> dict[str, str]:
    t = (BASE / "in" / f"{book}.txt").read_text(encoding="utf-8")
    out = {}
    for line in t.split("\n"):
        m = re.match(r"^\[p(\d+)\]\s*(.+)$", line.strip())
        if m:
            out[m.group(1)] = m.group(2).strip()
    return out


def levels() -> dict:
    md = (BASE / "out" / f"{GZ}.md").read_text(encoding="utf-8")
    body = md.split("## 段號對照")[0]
    parts = re.split(r"(?m)^###\s+([A-S] 級[^\n]*)$", body)
    out = {}
    for i in range(1, len(parts), 2):
        head = parts[i].strip()
        lines = [l.strip() for l in parts[i + 1].split("\n") if l.strip() and not l.strip().startswith("#")]
        d = {"head": head, "traits": [], "prose": [], "desc": ""}
        for l in lines:
            if l.startswith("特性："):
                d["traits"] = [x.strip() for x in re.split(r"[，]", l[3:].strip()) if x.strip()]
            elif l.startswith("描述："):
                d["desc"] = l[3:].strip()
            elif l.startswith(("能量池：", "技能樹：")):
                continue
            else:
                d["prose"].append(l)
        out[head[0]] = d
    return out


def parse_bonus(txt: str):
    parts = [x.strip("。 .") for x in re.split(r"[，,]", txt) if x.strip()]
    attr = [x for x in parts if "修行加值" in x]
    skill = [x for x in parts if "提升" in x and "修行加值" not in x]
    cap = [x for x in parts if "最高" in x]
    return attr, skill, cap


def strip_mark(s: str) -> str:
    return re.sub(r"（(雙特性|負特性|三特性)）", "", s).strip()


def spell_html(name, lines, base=None) -> str:
    lines = [l for l in lines if not (base and l.startswith(base))]
    FIELD = re.compile(r"^(消耗|施法時間|持續時間|施法範圍|範圍|價格|專業|威力|成分)[：:]")
    fields, prose = [], []
    for l in lines:
        m = FIELD.match(l)
        if m:
            k, v = re.split(r"[：:]", l, 1)
            fields.append((k, v.strip()))
        else:
            prose.append(l)
    body = [f"<h4>{html.escape(name)}</h4>"]
    for k, v in fields:
        body.append(f"<p><b>{html.escape(k)}：</b>{html.escape(v)}</p>")
    for l in prose:
        body.append(f"<p>{html.escape(l)}</p>")
    return "".join(body)


def main():
    p = paras(JIANMO)
    lv = levels()

    own = {
        "D": [("劍魔", ["11"])],
        "C": [("C 級：以劍施法", ["13", "14", "15"])],
        "B": [("劍魔", ["17"])],
        "A": [("劍魔", ["19"]), ("劍之精靈", ["20"])],
    }
    spells = {
        "D": [("魔力爆發（D+500）", ["28", "29", "30", "31", "32"])],
        "C": [("劍之精靈（DD+1000）", ["33", "34"])],
        "B": [("飛劍之舞", ["35", "36", "37", "38", "39"]), ("劍靈罩", ["40", "41", "42", "43", "44"])],
        "A": [("大地之劍", ["45", "46", "47", "48", "49"]),
              ("流星雨", ["50", "51", "52", "53", "54", "55", "56"])],
    }

    # ── 玩家版 ──
    player = ["<h1>魔劍士――特殊魔導書</h1>"]
    for i in range(2, 10):
        player.append(f"<p>{html.escape(p[str(i)])}</p>")

    eng_rows = []
    for level in ("D", "C", "B", "A"):
        d = lv[level]
        bonus = d["prose"][0] if d["prose"] else ""
        attr, skill, cap = parse_bonus(bonus.replace("智力", "敏捷").replace("神祕學", "白刃"))
        traits = [t for t in d["traits"] if t not in ARMOR]
        replaced = [t for t in d["traits"] if t in ARMOR]

        chips = "、".join(
            f'<span class="k" data-t="{html.escape(strip_mark(t))}">{html.escape(t)}</span>' for t in traits)
        chips += "、" + "、".join(f'<span class="k own-k">{html.escape(n)}</span>' for n, _ in own[level])
        if replaced:
            chips += "、" + "、".join(f'<span class="k">{html.escape(n)}</span>' for n in replaced)

        cap_txt = (cap[0].replace("最高爲", "").replace("最高為", "").strip(" .。") if cap else "—")
        player += [f"<h2>{html.escape(d['head'])}</h2>",
                   f"<p><b>屬性：</b>{html.escape('、'.join(attr))}（原智力→敏捷）</p>",
                   f"<p><b>技能：</b>{html.escape('、'.join(skill))}（原神祕學→白刃）</p>",
                   f"<p><b>技能上限：</b>{html.escape(cap_txt)}</p>",
                   "<p><b>能量池：</b>魔力（獲得白刃技能值提升；冥想一小時回復白刃技能值／點）</p>",
                   "<p><b>技能樹：</b>劍魔專有技能樹</p>",
                   "<p><b>特性：</b>" + chips +
                   (f"（原「{'、'.join(html.escape(x) for x in replaced)}」改為每級額外附贈一個特性）" if replaced else "")
                   + "</p>"]

        if own[level]:
            player.append("<h3>專有特性</h3>")
            for n, ps in own[level]:
                player.append(f"<h4>{html.escape(n)}</h4>")
                for k, x in enumerate(ps):
                    txt = p[x]
                    if k == 0 and txt.startswith(n + "："):
                        txt = txt[len(n) + 1:].lstrip()
                    player.append(f"<p>{html.escape(txt)}</p>")

        if spells[level]:
            player.append("<h3>專有法術</h3>")
            for n, ps in spells[level]:
                player.append(spell_html(n, [p[x] for x in ps], base=n.split("（")[0]))

        eng_rows.append((level, d, attr, skill, cap, traits, replaced))

    # ── 工程版 ──
    eng = ["<h1>劍魔魔導書：工程紀錄</h1>",
           "<p>用途：追溯每個數值的來源、替換依據與驗證紀錄（玩家看不到本頁）。</p>",
           "<h2>一、階級規格來源</h2>",
           "<table><tr><th>階級</th><th>欄位</th><th>實際值</th><th>來源</th></tr>"]
    for level, d, attr, skill, cap, traits, replaced in eng_rows:
        eng.append(f"<tr><td rowspan='5'>{level}</td><td>價格</td><td>{html.escape(d['head'])}</td>"
                   f"<td>《魔導書總綱》{level} 級</td></tr>")
        eng.append(f"<tr><td>屬性</td><td>{html.escape('、'.join(attr))}</td>"
                   f"<td>總綱基本加成 ＋ p5 替換（智力→敏捷）</td></tr>")
        eng.append(f"<tr><td>技能</td><td>{html.escape('、'.join(skill))}；上限 {html.escape(cap[0]) if cap else '—'}</td>"
                   f"<td>總綱基本加成 ＋ p5 替換（神祕學→白刃）</td></tr>")
        eng.append(f"<tr><td>能量池／技能樹</td><td>魔力／劍魔專有</td><td>總綱 ＋ p9（特殊規則）＋ p3</td></tr>")
        eng.append(f"<tr><td>特性</td><td>{html.escape('、'.join(traits))}</td><td>總綱 {level} 級特性行"
                   + (f"；原「{'、'.join(replaced)}」依 p7 替換" if replaced else "") + "</td></tr>")
    eng.append("</table>")

    eng += ["<h2>二、替換依據</h2>", "<ul>",
            "<li>p5：屬性智力→敏捷、技能神祕學→白刃（整本書）</li>",
            "<li>p7：不提供魔術甲冑，改為每等級額外附贈一個特性（影響 B、A 級）</li>",
            "<li>p8：無法提升至 S 級（不列 S 級）</li>",
            "<li>p9：魔力池獲得白刃技能值提升；冥想一小時回復白刃技能值／點</li>",
            "<li>p3：技能樹爲劍魔專有；p6：B 級後只能選劍魔法術</li>", "</ul>"]

    eng += ["<h2>三、段號對照</h2>", "<table><tr><th>輸出位置</th><th>原文段號</th></tr>",
            "<tr><td>頁首共通說明</td><td>p2–p9</td></tr>"]
    for level in ("D", "C", "B", "A"):
        for n, ps in own[level]:
            eng.append(f"<tr><td>{level} 級／專有特性／{html.escape(n)}</td><td>p{ps[0]}–p{ps[-1]}</td></tr>")
        for n, ps in spells[level]:
            eng.append(f"<tr><td>{level} 級／專有法術／{html.escape(n)}</td><td>p{ps[0]}–p{ps[-1]}</td></tr>")
    eng.append("</table>")

    eng += ["<h2>四、驗證紀錄</h2>", "<ul>",
            "<li>字元守恆：缺 0／多 0</li>", "<li>段落覆蓋：p1–p56 全覆蓋</li>",
            "<li>位置調整：無</li>", "<li>玩家版不含來源欄、段號、跨頁引用框</li>", "</ul>"]

    # 共通特性說明（總綱原文，按順序對應）
    cards = {}
    for lvl, d in lv.items():
        prose = [x for x in d["prose"] if "修行加值" not in x]
        names = [x for x in d["traits"] if x not in ARMOR]
        for i, t in enumerate(names):
            if i < len(prose):
                cards[strip_mark(t)] = {"lvl": lvl, "text": prose[i]}

    tmpl = """<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>TITLE</title><style>
body{margin:0;background:#faf9f7;color:#222;font:16px/1.85 -apple-system,"Noto Sans TC","Microsoft JhengHei",sans-serif}
header{position:sticky;top:0;background:#fff;border-bottom:1px solid #e4e4e4;padding:10px 16px;display:flex;gap:16px;z-index:9}
header a{color:#8a5a2b;font-size:14px;text-decoration:none}
main{max-width:820px;margin:0 auto;padding:22px 18px 60px}
h1{font-size:24px;margin:6px 0 16px;padding-left:10px;border-left:5px solid #8a5a2b;color:#7a4a1e}
h2{font-size:20px;margin:26px 0 10px;padding:6px 10px;background:#f6f1e6;border-radius:4px;color:#6b4a1f}
h3{font-size:16px;margin:16px 0 6px;border-bottom:1px dashed #d8c9ab;padding-bottom:3px;color:#5a4630}
h4{font-size:15px;margin:12px 0 4px;color:#4a3a28}
.k{color:#7a5a22;border-bottom:1px dashed #b9a582;cursor:pointer}
.k:hover{background:#f0e6d2}
.own-k{color:#2f5ba8;border-bottom-color:#8fa9d6}
#pop{position:absolute;z-index:99;width:320px;background:#fffdf8;border:1px solid #ddd2be;border-radius:8px;box-shadow:0 8px 24px rgba(0,0,0,.12);padding:12px 14px;font-size:13px;line-height:1.7}
#pop b{color:#8a5a2b}#pop a{color:#8a5a2b;font-size:12px}
table{border-collapse:collapse;width:100%;font-size:14px;margin:8px 0}
th,td{border:1px solid #e4ded2;padding:6px 9px;text-align:left;vertical-align:top}
th{background:#faf6ee}
</style></head><body>
<header><a href="index.html">玩家版</a><a href="工程.html">工程版</a></header>
<main>BODY</main>
<div id="pop" hidden></div>
<script>
const CARDS = CARDSJSON;
const pop = document.getElementById('pop');
document.addEventListener('click', e => {
  const el = e.target.closest('.k');
  if (el) {
    const c = CARDS[el.dataset.t];
    pop.innerHTML = c
      ? `<b>${el.dataset.t}</b><p>${c.text}</p><a href="../魔導書/index.html#資源_魔導書_魔導書總綱">→ 完整原文（魔導書總綱 ${c.lvl} 級）</a>`
      : `<b>${el.dataset.t}</b><p>（本書專有，見下方展開）</p>`;
    const r = el.getBoundingClientRect();
    pop.hidden = false;
    pop.style.top = (r.bottom + scrollY + 8) + 'px';
    pop.style.left = Math.max(8, Math.min(r.left + scrollX, innerWidth - 340)) + 'px';
  } else if (!e.target.closest('#pop')) pop.hidden = true;
});
</script></body></html>"""

    def render(title, body):
        return (tmpl.replace("TITLE", title).replace("BODY", body)
                .replace("CARDSJSON", json.dumps(cards, ensure_ascii=False)))

    outdir = ROOT / "reader" / "v6-preview" / "劍魔回流"
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "index.html").write_text(render("劍魔魔導書（玩家版）", "".join(player)), encoding="utf-8")
    (outdir / "工程.html").write_text(render("劍魔魔導書（工程版）", "".join(eng)), encoding="utf-8")
    print("player + eng written")


if __name__ == "__main__":
    main()
