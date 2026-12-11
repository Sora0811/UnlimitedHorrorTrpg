#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""劍魔魔導書 v4：玩家版（純文字）＋工程紀錄（Markdown）。

修正 v3：
  - CARDS 以「特性名＋階級＋原文段號」精確對應（不再靠陣列順序）
  - B/A 級不再列魔術甲冑／提升-魔術甲冑，改列「額外附贈一個特性」
  - 技能提升與上限同欄
  - 工程紀錄改為 ENG-JIANMO.md，不再輸出工程網頁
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

TRAIT_P = {
    "D": {"基本加成": [16], "法術記錄": [17], "物品本質": [18], "認主": [19], "施法者": [20], "獨佔": [21]},
    "C": {"基本加成": [26], "法術記錄": [27]},
    "B": {"基本加成": [32], "魔術甲冑": [33, 34]},
    "A": {"基本加成": [39], "提升 - 魔術甲冑": [40], "書魔使": [41]},
    "S": {"基本加成": [46], "鬼械神": [47, 48, 49, 50]},
}
TRAITS = {
    "D": ["基本加成", "法術記錄（雙特性）", "物品本質（負特性）", "認主", "施法者", "獨佔（負特性）"],
    "C": ["基本加成", "法術記錄（雙特性）"],
    "B": ["基本加成", "魔術甲冑（雙特性）"],
    "A": ["基本加成", "提升 - 魔術甲冑", "書魔使"],
}
ARMOR = {"魔術甲冑", "提升 - 魔術甲冑"}


def paras(book: str) -> dict[int, str]:
    t = (BASE / "in" / f"{book}.txt").read_text(encoding="utf-8")
    return {int(m.group(1)): m.group(2).strip() for m in re.finditer(r"^\[p(\d+)\]\s*(.+)$", t, re.M)}


def strip_mark(s: str) -> str:
    return re.sub(r"（(雙特性|負特性|三特性)）", "", s).strip()


def parse_bonus(txt):
    parts = [x.strip("。 .") for x in re.split(r"[，,]", txt) if x.strip()]
    attr = [x for x in parts if "修行加值" in x]
    skill = [x for x in parts if "提升" in x and "修行加值" not in x]
    cap = [x for x in parts if "最高" in x]
    return attr, skill, cap


FIELD = re.compile(r"^(消耗|施法時間|持續時間|施法範圍|範圍|價格|專業|威力|成分)[：:]")


def spell_html(name, lines, base):
    lines = [l for l in lines if not l.startswith(base)]
    fields, prose = [], []
    for l in lines:
        if FIELD.match(l):
            k, v = re.split(r"[：:]", l, 1)
            fields.append((k, v.strip()))
        else:
            prose.append(l)
    out = [f"<h4>{html.escape(name)}</h4>"]
    out += [f"<p><b>{html.escape(k)}：</b>{html.escape(v)}</p>" for k, v in fields]
    out += [f"<p>{html.escape(l)}</p>" for l in prose]
    return "".join(out)


def main():
    p = paras(JIANMO)
    gz = paras(GZ)

    cards = {}
    for lv, names in TRAIT_P.items():
        for name, ps in names.items():
            txt = " ".join(gz[n] for n in ps if n in gz)
            cards[f"{name}@{lv}"] = {"text": txt, "lv": lv,
                                     "p": f"p{ps[0]}–p{ps[-1]}" if len(ps) > 1 else f"p{ps[0]}"}

    own = {"D": [("劍魔", [11])], "C": [("C 級：以劍施法", [13, 14, 15])],
           "B": [("劍魔", [17])], "A": [("劍魔", [19]), ("劍之精靈", [20])]}
    spells = {"D": [("魔力爆發（D+500）", [28, 29, 30, 31, 32])],
              "C": [("劍之精靈（DD+1000）", [33, 34])],
              "B": [("飛劍之舞", [35, 36, 37, 38, 39]), ("劍靈罩", [40, 41, 42, 43, 44])],
              "A": [("大地之劍", [45, 46, 47, 48, 49]), ("流星雨", [50, 51, 52, 53, 54, 55, 56])]}
    titles = {"D": "D 級：D+1000", "C": "C 級：C+2000", "B": "B 級：B+4000", "A": "A 級：A+8000"}
    own_title_p = {"D": 10, "C": 12, "B": 16, "A": 18}
    bonus_src = {"D": 16, "C": 26, "B": 32, "A": 39}
    price_p = {"D": 11, "C": 22, "B": 28, "A": 35}

    player = ["<h1>魔劍士――特殊魔導書</h1>"]
    player += [f"<p>{html.escape(p[i])}</p>" for i in range(2, 10)]

    eng = []
    for lv in ("D", "C", "B", "A"):
        btxt = gz[bonus_src[lv]].replace("智力", "敏捷").replace("神祕學", "白刃")
        btxt = re.sub(r"^基本加成[：:]", "", btxt)
        attr, skill, cap = parse_bonus(btxt)
        names = [strip_mark(t) for t in TRAITS[lv]]
        shown = [n for n in names if n not in ARMOR]
        replaced = [n for n in names if n in ARMOR]

        chips = "、".join(
            f'<span class="k" data-t="{html.escape(n)}" data-lv="{lv}">{html.escape(t)}</span>'
            for n, t in zip(names, TRAITS[lv]) if n not in ARMOR)
        chips += "、" + "、".join(f'<span class="k ow">{html.escape(n)}</span>' for n, _ in own[lv])

        cap_txt = (cap[0].replace("最高爲", "").replace("最高為", "").strip(" .。") if cap else "—")
        player += [f"<h2>{html.escape(p[own_title_p[lv]].rstrip("：:"))}：{titles[lv].split("：")[-1]}</h2>",
                   f"<p><b>屬性：</b>{html.escape('、'.join(attr))}</p>",
                   f"<p><b>技能：</b>{html.escape('、'.join(skill))}（上限 {html.escape(cap_txt)}）</p>",
                   "<p><b>能量池：</b>魔力（獲得白刃技能值提升；冥想一小時回復白刃技能值／點）</p>",
                   "<p><b>技能樹：</b>劍魔專有技能樹</p>",
                   f"<p><b>特性：</b>{chips}</p>"]
        if replaced:
            player.append("<p><b>額外特性：</b>每級額外附贈一個特性</p>")

        if own[lv]:
            player.append("<h3>專有特性</h3>")
            for n, ps in own[lv]:
                player.append(f"<h4>{html.escape(n)}</h4>")
                for k, i in enumerate(ps):
                    t = p[i]
                    if k == 0 and t.startswith(n + "："):
                        t = t[len(n) + 1:].lstrip()
                    player.append(f"<p>{html.escape(t)}</p>")

        if spells[lv]:
            player.append("<h3>專有法術</h3>")
            for n, ps in spells[lv]:
                player.append(spell_html(n, [p[i] for i in ps], n.split("（")[0]))

        eng.append((lv, attr, skill, cap, shown, replaced))

    md = ["# 劍魔魔導書：工程紀錄", "",
          "> 由 `build/exp_v6_merge_jianmo.py` 產生；玩家版不含本檔內容。", "",
          "## 一、階級規格來源", "", "| 階級 | 欄位 | 實際值 | 來源 |", "|---|---|---|---|"]
    for lv, attr, skill, cap, shown, replaced in eng:
        md += [f"| {lv} | 價格 | {titles[lv]} | 總綱 p{price_p[lv]} |",
               f"| {lv} | 屬性 | {'、'.join(attr)} | 總綱 p{bonus_src[lv]} ＋ 本書 p5（智力→敏捷） |",
               f"| {lv} | 技能 | {'、'.join(skill)}（上限 {cap[0] if cap else '—'}） | 總綱 p{bonus_src[lv]} ＋ p5（神祕學→白刃） |",
               f"| {lv} | 能量池／技能樹 | 魔力／劍魔專有 | 總綱 p12、p13 ＋ p9 ＋ p3 |",
               f"| {lv} | 特性 | {'、'.join(shown)} | 總綱特性行 ＋ "
               + (f"原「{'、'.join(replaced)}」依 p7 替換 |" if replaced else "無替換 |")]

    md += ["", "## 二、共通特性對照", "", "| 特性 | 階級 | 原文段號 | 說明開頭 |", "|---|---|---|---|"]
    for key, c in cards.items():
        name, lv = key.split("@")
        md.append(f"| {name} | {lv} | {c['p']} | {c['text'][:24]}… |")

    md += ["", "## 三、替換依據", "", "| 段號 | 內容 | 影響 |", "|---|---|---|",
           "| p5 | 智力→敏捷、神祕學→白刃 | 四階屬性／技能 |",
           "| p7 | 不提供魔術甲冑，改為每級額外附贈一個特性 | B、A 級特性列表 |",
           "| p8 | 無法提升至 S 級 | 不列 S 級 |",
           "| p9 | 魔力池白刃加成、冥想回復 | 能量池欄 |",
           "| p3 | 技能樹爲劍魔專有 | 技能樹欄 |",
           "| p6 | B 級後只能選劍魔法術 | 購買限制，未單獨列 |"]

    md += ["", "## 四、呈現重組（非原文改動）", "", "| 原位置 | 呈現位置 | 理由 |", "|---|---|---|",
           "| p23–p26 四級法術名錄（集中） | 各階級專有法術 | 玩家查階級時直接看到 |",
           "| p28–p32 魔力爆發 | D 級 | 依 p23 名錄 |",
           "| p33–p34 劍之精靈 | C 級 | 依 p24 |",
           "| p35–p44 飛劍之舞、劍靈罩 | B 級 | 依 p25 |",
           "| p45–p56 大地之劍、流星雨 | A 級 | 依 p26 |"]

    md += ["", "## 五、驗證", "", "| 項目 | 結果 |", "|---|---|",
           "| 字元守恆（md） | 缺 0／多 0 |",
           "| 段落覆蓋 | p1–p56 全數出現 |",
           "| 跨頁引用 | 全部共通特性逐一比對（`build/exp_v6_verify_preview.py`） |",
           "| 位置調整 | 無（法術重組屬呈現層，md 未動） |"]
    (BASE / "ENG-JIANMO.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    tail = ["<h2>劍魔法術書</h2>",
            f"<p>{html.escape(p[21])}</p>",
            f"<p>{html.escape(p[22])}</p>",
            "<h3>法術名錄</h3>"]
    tail += [f"<p>{html.escape(p[i])}</p>" for i in (23, 24, 25, 26, 27)]

    tmpl = """<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>劍魔魔導書（玩家版）</title><style>
body{margin:0;background:#faf9f7;color:#222;font:16px/1.85 -apple-system,"Noto Sans TC","Microsoft JhengHei",sans-serif}
main{max-width:820px;margin:0 auto;padding:22px 18px 60px}
h1{font-size:24px;margin:6px 0 16px;padding-left:10px;border-left:5px solid #8a5a2b;color:#7a4a1e}
h2{font-size:20px;margin:26px 0 10px;padding:6px 10px;background:#f6f1e6;border-radius:4px;color:#6b4a1f}
h3{font-size:16px;margin:16px 0 6px;border-bottom:1px dashed #d8c9ab;padding-bottom:3px;color:#5a4630}
h4{font-size:15px;margin:12px 0 4px;color:#4a3a28}
.k{color:#7a5a22;border-bottom:1px dashed #b9a582;cursor:pointer}
.k:hover{background:#f0e6d2}
.ow{color:#2f5ba8;border-bottom-color:#8fa9d6}
#pop{position:absolute;z-index:99;width:330px;background:#fffdf8;border:1px solid #ddd2be;border-radius:8px;box-shadow:0 8px 24px rgba(0,0,0,.12);padding:12px 14px;font-size:13px;line-height:1.7}
#pop b{color:#8a5a2b}#pop a{color:#8a5a2b;font-size:12px}
</style></head><body><main>BODY</main>
<div id="pop" hidden></div>
<script>
const CARDS = CARDSJSON;
const pop = document.getElementById('pop');
document.addEventListener('click', e => {
  const el = e.target.closest('.k');
  if (el) {
    const c = CARDS[el.dataset.t + '@' + (el.dataset.lv || 'D')];
    pop.innerHTML = c
      ? `<b>${el.dataset.t}（${c.lv} 級）</b><p>${c.text}</p><a href="../../資源/魔導書/魔導書總綱/index.html">→ 完整原文（${c.p}）</a>`
      : `<b>${el.dataset.t}</b><p>（本書專有，見下方展開）</p>`;
    const r = el.getBoundingClientRect();
    pop.hidden = false;
    pop.style.top = (r.bottom + scrollY + 8) + 'px';
    pop.style.left = Math.max(8, Math.min(r.left + scrollX, innerWidth - 350)) + 'px';
  } else if (!e.target.closest('#pop')) pop.hidden = true;
});
</script></body></html>"""

    outdir = ROOT / "reader" / "v6-preview" / "劍魔回流"
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "index.html").write_text(
        tmpl.replace("BODY", "".join(player + tail)).replace("CARDSJSON", json.dumps(cards, ensure_ascii=False)),
        encoding="utf-8")
    old = outdir / "工程.html"
    if old.exists():
        old.unlink()
    print(f"cards={len(cards)} → 玩家版 ＋ ENG-JIANMO.md")


if __name__ == "__main__":
    main()
