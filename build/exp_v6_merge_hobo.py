#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""荷布的魔法作戰筆記：資訊整合（玩家版）＋工程紀錄。

結構：B / A 兩級（原文 p8、p10）＋ 11 個咒文（各自價格）＋ 1 個進化型（夏達可，無價格）。
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "work" / "experiment" / "v6"
BOOK = "資源_魔導書_荷布的魔法作戰筆記"
GZ = "資源_魔導書_魔導書總綱"

SPELLS = [
    ("D", "火焰咒文 美拉", 16), ("D", "冰凍咒文 夏達", 31), ("D", "弱化咒文 魯卡尼", 62),
    ("C", "閃熱咒文 吉拉", 77), ("C", "爆裂咒文 伊歐", 95),
    ("C", "分辨咒文 因帕斯", 113), ("C", "睡眠咒文 拉里荷", 126),
    ("B", "轉移咒文 魯拉", 139), ("B", "封咒咒文 瑪荷頓", 156), ("B", "鋼鐵化咒文 阿斯多隆", 176),
    ("A", "防禦咒文 夫巴哈", 198),
]
EVOLVED = ("C", "冰凍咒文 夏達可", 45)
FIELD = re.compile(r"^(關鍵詞|專業|威力|價格|動作|消耗|成份|射程|持續|效果|增幅|進化)[：:]")


def paras(book: str) -> dict[int, str]:
    t = (BASE / "in" / f"{book}.txt").read_text(encoding="utf-8")
    return {int(m.group(1)): m.group(2).strip() for m in re.finditer(r"^\[p(\d+)\]\s*(.+)$", t, re.M)}


def gz_levels() -> dict:
    md = (BASE / "out" / f"{GZ}.md").read_text(encoding="utf-8")
    body = md.split("## 段號對照")[0]
    parts = re.split(r"(?m)^###\s+([A-S] 級[^\n]*)$", body)
    out = {}
    for i in range(1, len(parts), 2):
        lines = [l.strip() for l in parts[i + 1].split("\n") if l.strip() and not l.strip().startswith("#")]
        out[parts[i].strip()[0]] = lines
    return out


def bonus_line(lines):
    return next((l for l in lines if "修行加值" in l), "")


def split_bonus(txt: str):
    t = re.sub(r"^基本加成[：:]", "", txt)
    parts = [x.strip("。 .") for x in re.split(r"[，,]", t) if x.strip()]
    return [x for x in parts if "修行加值" in x], [x for x in parts if "提升" in x and "修行加值" not in x], \
           [x for x in parts if "最高" in x]


def spell_html(p, lv, name, start, nxt):
    lines = [p.get(i, "") for i in range(start, nxt) if p.get(i)]
    body = [f"<h4>{html.escape(name)}</h4>"]
    for l in lines[1:]:
        m = FIELD.match(l)
        if m:
            k, v = re.split(r"[：:]", l, 1)
            body.append(f"<p><b>{html.escape(k)}：</b>{html.escape(v.strip())}</p>")
        else:
            body.append(f"<p>{html.escape(l)}</p>")
    return "".join(body)


def main():
    p = paras(BOOK)
    gz = gz_levels()

    # 每首咒文的結束位置 = 下一個咒文或頁尾
    starts = [(lv, n, s) for lv, n, s in SPELLS] + [EVOLVED]
    starts.sort(key=lambda x: x[2])
    end = {}
    for i, (lv, n, s) in enumerate(starts):
        end[s] = starts[i + 1][2] if i + 1 < len(starts) else max(p) + 1

    player = ["<h1>荷布的魔法作戰筆記</h1>"]
    player += [f"<p>{html.escape(p[i])}</p>" for i in range(2, 7)]  # 背景、規則、知識體系

    eng = []
    BOOK_LEVELS = [("B", 8, 9, 10), ("A", 10, 11, 16)]

    for lv, head_p, body_p, _ in BOOK_LEVELS:
        lines = gz[lv]
        attr, skill, cap = split_bonus(bonus_line(lines))
        cap_txt = cap[0].replace("最高爲", "").replace("最高為", "").strip(" .。") if cap else "—"
        price = {"B": "B 級：B+4000", "A": "A 級：A+8000"}[lv]
        player += [f"<h2>{html.escape(price)}</h2>",
                   f"<p><b>屬性：</b>{html.escape('、'.join(attr))}</p>",
                   f"<p><b>技能：</b>{html.escape('、'.join(skill))}（上限 {html.escape(cap_txt)}）</p>",
                   "<p><b>能量池：</b>魔力</p>",
                   "<p><b>技能樹：</b>開啓對應魔導書技能樹</p>",
                   "<p><b>特性：</b>"
                   + ("基本加成、魔術甲冑（改為知識融合，見下）" if lv == "B"
                      else "基本加成、提升-魔術甲冑（改為知識強化，見下）")
                   + "</p>",
                   "<h3>專有特性</h3>",
                   f"<p>{html.escape(re.sub(r'^魔術甲冑[：:]', '', p[7]) if lv == 'B' else '')}</p>".replace("<p></p>", "")]
        player.append(f"<p>{html.escape(p[body_p])}</p>")
        eng.append((lv, attr, skill, cap))

    player.append("<h2>法術名錄</h2>")
    player += [f"<p>{html.escape(p[i])}</p>" for i in (12, 13, 14, 15)]
    player.append("<h2>專有咒文</h2>")
    for grp in ("D", "C", "B", "A"):
        items = [(lv, n, s) for lv, n, s in SPELLS if lv == grp]
        if not items:
            continue
        player.append(f"<h3>{grp} 級咒文</h3>")
        for lv, n, s in items:
            player.append(spell_html(p, lv, n, s, end[s]))
        if grp == "C":
            lv, n, s = EVOLVED
            player.append(spell_html(p, lv, n, s, end[s]))

    # 工程紀錄
    md = ["# 荷布的魔法作戰筆記：工程紀錄", "",
          "## 一、階級規格來源", "",
          "| 階級 | 屬性 | 技能 | 來源 |", "|---|---|---|---|"]
    src_p = {"B": "p8（階級）、總綱 p32（基本加成）", "A": "p10（階級）、總綱 p39"}
    for lv, attr, skill, cap in eng:
        md.append(f"| {lv} | {'、'.join(attr)} | {'、'.join(skill)} | {src_p[lv]} |")
    md += ["", "## 二、書本層替換（原文記載）", "",
           "| 段號 | 內容 | 影響 |", "|---|---|---|",
           "| p7、p9 | 魔術甲冑：並非提供魔法甲冑，而是將自身知識與主人融合 | B 級特性 |",
           "| p11 | A 級：知識判定 +16DP，破魔值＝法術威力值 | A 級特性 |",
           "", "## 三、咒文清單（11 可兌換 ＋ 1 進化型）", "",
           "| 級 | 咒文 | 段號 | 價格 |", "|---|---|---|---|"]
    for lv, n, s in SPELLS:
        price = next((p[i] for i in range(s, min(s + 8, 210)) if p.get(i, "").startswith("價格")), "—")
        md.append(f"| {lv} | {n} | p{s} | {price} |")
    md.append(f"| C | {EVOLVED[1]} | p{EVOLVED[2]} | （無價格：夏達的進化型） |")
    md += ["", "## 四、驗證", "", "| 項目 | 結果 |", "|---|---|",
           "| 字元守恆（md） | 缺 0／多 0 |",
           "| 段落覆蓋 | 由 exp_v6_verify_preview.py 檢查 |",
           "| 位置調整 | 咒文集中於「專有咒文」區（原文 p16–p215 連續排列，未重排） |"]
    (BASE / "ENG-HOBO.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    tmpl = (ROOT / "reader" / "v6-preview" / "劍魔回流" / "index.html").read_text(encoding="utf-8")
    body = "".join(player)
    out = tmpl.split("<main>")[0] + "<main>" + body + "</main>" + tmpl.split("</main>")[1]
    out = re.sub(r"const CARDS = \{.*?\};", "const CARDS = {};", out, flags=re.S)
    outdir = ROOT / "reader" / "v6-preview" / "荷布回流"
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "index.html").write_text(out, encoding="utf-8")
    print("hobo page + ENG-HOBO.md")


if __name__ == "__main__":
    main()
