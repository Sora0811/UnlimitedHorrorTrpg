#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""通用整合器：用模板規則自動處理資源頁（試點用）。

用法：python build/exp_v6_auto.py grimoire 資源_魔導書_第七之書
     python build/exp_v6_auto.py title    資源_稱號_戰士類_獵人稱號
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "work" / "experiment" / "v6"
sys.path.insert(0, str(ROOT / "build"))
import rule_digest as R  # noqa: E402

FIELD = re.compile(r"^(關鍵詞|關鍵字|專業|威力值|威力|價格|動作|消耗|能耗|花費|成份|成分|射程|持續|持續時間|效果|前提|本質|描述|特性|技能樹|特殊|目標|範圍|能量池|分類|武器基本屬性|武器特殊屬性|盔甲基本屬性|盔甲特殊屬性|啓動DC|強化前提|作者|加成|對抗|豁免|施展時間|激活時間|準備時間|開閉時間|移植時間|專有|總描述)")
LEVEL = re.compile(r"^([DCBAS]{1,2})級\s*(.*)$")
TREE = re.compile(r"^([DCBAS]{1,2})級.*技能樹$")
SPELL_HEAD = re.compile(r"^([DCBAS]{1,2})\s*級(法術|專有法術)[：:]?")
CAT = re.compile(r"^(破道類|縛道類|斬術類|白打類|步法類|鬼道類|召喚術系列|元素系魔法|防禦系魔法|特殊魔法)$")


def paras(rel: str):
    b = R.parse_blocks(rel)
    return [(no, re.sub(r"\s+", " ", t).strip()) for no, _, t in b if t.strip()]


def is_title(t: str) -> bool:
    return (not LEVEL.match(t) and not FIELD.match(t) and 2 <= len(t) <= 40
            and not t.startswith("[" ) and not re.match(r"^[0-9０-９]", t))


def render_field(t: str) -> str:
    k, sep, v = t.partition("：")
    if sep:
        return f"<p><b>{html.escape(k)}：</b>{html.escape(v.strip())}</p>"
    return f"<p>{html.escape(t)}</p>"


# ── 魔導書 ──
def grimoire(rel: str):
    rows = paras(rel)
    levels = json.loads((BASE / "gongang.json").read_text(encoding="utf-8"))["levels"]
    MARKS = {"法術記錄": "雙特性", "魔術甲冑": "雙特性", "鬼械神": "雙特性",
             "物品本質": "負特性", "獨佔": "負特性"}

    # 找書本特有區段
    def find_start(keys):
        for i, (no, t) in enumerate(rows):
            if any(t.startswith(k) for k in keys):
                return i
        return None

    idx_armor = find_start(("魔術甲冑", "B級魔術甲冑", "B 級魔術甲冑"))
    idx_body = find_start(("人型：", "本體：")) or find_start(("AL.AZIF",))
    idx_ghost = find_start(("鬼械神：", "鬼械神——"))
    idx_spell = find_start(("法術：", "專有法術：", "特有法術：", "法術名錄"))

    bounds = [i for i in (idx_armor, idx_body, idx_ghost, idx_spell) if i]
    def seg(start, nxt_keys):
        if start is None:
            return []
        end = len(rows)
        for i in range(start + 1, len(rows)):
            if any(rows[i][1].startswith(k) for k in nxt_keys):
                end = i
                break
        return rows[start:end]

    armor = seg(idx_armor, ("人型：", "本體：", "鬼械神", "法術：", "專有法術：", "特有法術："))
    body = seg(idx_body, ("鬼械神", "法術：", "專有法術：", "特有法術："))
    ghost = seg(idx_ghost, ("法術：", "專有法術：", "特有法術：", "法術名錄"))
    spellpart = rows[idx_spell:] if idx_spell else []

    out = [f"<h1>{html.escape(rows[0][1])}</h1>"]
    for no, t in rows[1:(min(bounds) if bounds else 8)]:
        out.append(render_field(t))

    for lv in ("D", "C", "B", "A", "S"):
        d = levels[lv]
        out.append(f"<h2>{html.escape(d['price'])}</h2>")
        if lv == "D":
            en = next((f for f in d.get("energy", []) if False), None)
            out.append("<p><b>能量池：</b>魔力</p>")
        out.append(f"<p><b>技能樹：</b>開啓對應魔導書 {lv} 級技能樹</p>")
        chips = "、".join(f'<span class="k" data-t="{html.escape(t["name"])}" data-lv="{lv}">'
                          f'{html.escape(t["name"])}{"（" + MARKS[t["name"]] + "）" if t["name"] in MARKS else ""}</span>'
                          for t in d["traits"])
        out.append(f"<p><b>特性：</b>{chips}</p>")
        out.append(f"<p><b>描述：</b>{html.escape(d['desc'].replace('描述：', '', 1))}</p>")
        bonus = next(t["text"] for t in d["traits"] if t["name"] == "基本加成")
        out.append(f"<p><b>基本加成：</b>{html.escape(bonus.replace('基本加成：', '', 1))}</p>")
        if lv == "B" and armor:
            out.append("<h3>魔術甲冑（本書實際內容）</h3>")
            out += [render_field(t) for _, t in armor[1:]]
        if lv == "A" and body:
            out.append("<h3>書魔使（本書實際內容）</h3>")
            out += [render_field(t) for _, t in body[1:]]
        if lv == "S" and ghost:
            out.append("<h3>鬼械神（本書實際內容）</h3>")
            out += [render_field(t) for _, t in ghost[1:]]

    if spellpart:
        out.append("<h2>法術</h2>")
        for i, (no, t) in enumerate(spellpart):
            m = SPELL_HEAD.match(t)
            if m:
                out.append(f"<h3>{html.escape(t)}</h3>")
            elif is_title(t) and i + 1 < len(spellpart) and FIELD.match(spellpart[i + 1][1]):
                out.append(f"<h4>{html.escape(t)}</h4>")
            elif CAT.match(t):
                out.append(f"<h4>{html.escape(t)}</h4>")
            else:
                out.append(render_field(t))
    return out, rows


# ── 稱號 ──
def title(rel: str):
    rows = paras(rel)
    out = [f"<h1>{html.escape(rows[0][1])}</h1>"]
    i = 0
    while i < len(rows) and not LEVEL.match(rows[i][1]) and not TREE.match(rows[i][1]):
        out.append(render_field(rows[i][1]))
        i += 1
    while i < len(rows):
        no, t = rows[i]
        if TREE.match(t):
            out.append(f"<h2>{html.escape(t)}</h2>")
            i += 1
            while i < len(rows) and not TREE.match(rows[i][1]) and not LEVEL.match(rows[i][1]):
                t2 = rows[i][1]
                if CAT.match(t2):
                    out.append(f"<h3>{html.escape(t2)}</h3>")
                elif is_title(t2):
                    out.append(f"<h4>{html.escape(t2)}</h4>")
                else:
                    out.append(render_field(t2))
                i += 1
            continue
        if LEVEL.match(t):
            out.append(f"<h2>{html.escape(t)}</h2>")
            i += 1
            while i < len(rows) and not LEVEL.match(rows[i][1]) and not TREE.match(rows[i][1]):
                out.append(render_field(rows[i][1]))
                i += 1
            continue
        out.append(render_field(t))
        i += 1
    return out, rows


def main():
    kind, rel = sys.argv[1], sys.argv[2]
    fn = grimoire if kind == "grimoire" else title
    out, rows = fn(rel)
    name = rel.split("/")[-1]
    tmpl = (ROOT / "reader" / "v6-preview" / "荷布回流" / "index.html").read_text(encoding="utf-8")
    head = tmpl.split("<main>")[0].replace("荷布的魔法作戰筆記（玩家版）", f"{name}（玩家版）")
    tail = tmpl.split("</main>")[1]
    page = head + "<main>" + "".join(out) + "</main>" + tail
    page = re.sub(r"const CARDS = \{.*?\};", "const CARDS = {};", page, flags=re.S)
    d = ROOT / "reader" / "v6-preview" / f"自動_{name}"
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(page, encoding="utf-8")

    # 覆蓋率
    plain = html.unescape(re.sub(r"\s+", "", re.sub(r"<[^>]+>", "", page.split("<main>")[1].split("</main>")[0])))
    miss = []
    for no, t in rows:
        t2 = html.unescape(re.sub(r"\s+", "", t))
        if t2[:12] in plain:
            continue
        m = re.match(r"^([^：:]{2,16})[：:](.*)$", t2)
        if m and re.sub(r"\s+", "", m.group(2))[:10] in plain:
            continue
        if len(t2) <= 16 and t2.rstrip("：:") in plain:
            continue
        miss.append(no)

    md = [f"# {name}：自動整合紀錄", "", "| 項目 | 值 |", "|---|---|",
          f"| 來源 | `{rel}` |", f"| 段數 | {len(rows)} |",
          f"| 覆蓋缺失 | {len(miss)} |", f"| 缺失段號 | {miss[:20]} |",
          "", "## 模板差異註記", "",
          "| 項目 | 原文 | 模板預期 | 處置 |", "|---|---|---|---|",
          "| 特性數 | 見原文 | 撰寫規則（稱號 D/C/B/A=4、AA=7） | **不補**，僅記錄 |"]
    (BASE / f"AUTO-{name}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"{name}: 段{len(rows)} 缺失{len(miss)} → {d}")


if __name__ == "__main__":
    main()
