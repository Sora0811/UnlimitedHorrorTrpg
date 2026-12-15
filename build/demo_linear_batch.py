#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""簡單格式（線性、無分區段）批次示範頁：稱號 2 份＋血統 2 份。

特徵：無分支、無多棵技能樹，直接輸出原文段落。
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
import rule_digest as R  # noqa: E402

PAGES = [
    ("二天一流回流", "資源/稱號/戰士類/二天一流", "稱號"),
    ("巫師路線回流", "資源/稱號/盧恩米德加茲冒險者/法師路線/巫師路線", "稱號"),
    ("光之戰士回流", "資源/血統/人類/特異本質/光之戰士", "血統"),
    ("炎之律者回流", "資源/血統/非人類/魔幻本質/其他生物/律者血統/第七律者，炎之律者", "血統"),
]
LV = re.compile(r"^[DCBAS]{1,2}\s*級")


def build(folder: str, rel: str, typ: str):
    paras = [(no, re.sub(r"\s+", " ", t).strip()) for no, _, t in R.parse_blocks(rel) if t.strip()]
    body = ['<section data-kind="section" data-branch="*"><h2>主體（等級軸）</h2>']
    for no, t in paras:
        if no == 1:
            body.append(f'<h3 class="entry">{html.escape(t)}</h3>')
        elif LV.match(t):
            body.append(f'<h4 data-kind="level">{html.escape(t)}</h4>')
        else:
            body.append(f"<p>{html.escape(t)}</p>")
    body.append("</section>")

    tmpl = (ROOT / "reader" / "v6-preview" / "靈魂觸發者回流" / "index.html").read_text(encoding="utf-8")
    head = tmpl.split("<main>")[0].replace("靈魂觸發者（玩家版・可篩選分支）", f"{folder.replace('回流', '')}（玩家版）")
    tail = tmpl.split("</main>")[1]
    page = head + "<main>" + "".join(body) + "</main>" + tail
    page = re.sub(r"const CARDS = \{.*?\};", "const CARDS = {};", page, flags=re.S)
    d = ROOT / "reader" / "v6-preview" / folder
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(page, encoding="utf-8")
    (d / "sections.json").write_text(json.dumps(
        {"resource": rel, "type": typ, "main": {"start": 1, "end": paras[-1][0]},
         "sections": [], "note": "線性格式，無分區段"}, ensure_ascii=False, indent=1), encoding="utf-8")

    plain = html.unescape(re.sub(r"\s+", "", re.sub(r"<[^>]+>", "", page.split("<main>")[1].split("</main>")[0])))
    miss = [no for no, t in paras if html.unescape(re.sub(r"\s+", "", t))[:12] not in plain]
    print(f"{folder}: 段{len(paras)} 缺失{len(miss)}")


if __name__ == "__main__":
    for cfg in PAGES:
        build(*cfg)
