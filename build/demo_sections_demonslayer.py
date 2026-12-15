#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""鬼滅之刃：分支跨等級／跨技能樹的「分支視圖」示範。

結構：
  主體（p1–p82，等級 D/C/B/A）
  技能樹四棵（D p83、C p275、B p433、A p597）
  呼吸法分支（8 個）：各分支的級別內容＋跨樹招式，以 data-branch 標記可篩選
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

REL = "資源/稱號/戰士類/鬼滅之刃"
TREES = [("D 級技能樹", 83, 275), ("C 級技能樹", 275, 433), ("B 級技能樹", 433, 597), ("A 級技能樹", 597, 660)]
BREATHS = ["水之呼吸", "炎之呼吸", "音之呼吸", "霞之呼吸", "雷之呼吸", "獸之呼吸", "蟲之呼吸", "戀之呼吸"]


def main():
    paras = [(no, re.sub(r"\s+", " ", t).strip()) for no, _, t in R.parse_blocks(REL) if t.strip()]
    p = dict(paras)
    body = ['<div class="branchbar">顯示呼吸法：<select id="bsel"><option value="*">全部</option>']
    for b in BREATHS:
        body.append(f'<option value="{b}">{b}</option>')
    body.append("</select></div>")

    def render(a, b):
        out = []
        for no in range(a, b):
            t = p.get(no)
            if not t:
                continue
            if re.match(r"^[DCBAS]{1,2}\s*級", t) and len(t) < 22:
                out.append(f'<h3 data-kind="level">{html.escape(t)}</h3>')
            else:
                out.append(f"<p>{html.escape(t)}</p>")
        return "".join(out)

    body.append('<section data-kind="section" data-branch="*"><h2>主體（等級軸）</h2>')
    body.append(render(1, 83))
    body.append("</section>")

    # 呼吸法分支視圖
    for b in BREATHS:
        entries = [(no, t) for no, t in paras if t.startswith(b + "：") or t.startswith(b + "·")]
        if not entries:
            continue
        body.append(f'<section data-kind="section" data-branch="{b}"><h2>{b}（分支視圖）</h2>')
        body.append(f'<p class="note">本分支原文散布在：{len(entries)} 個段落（含各等級內容與招式）</p>')
        for no, t in entries:
            if t.startswith(b + "·"):
                body.append(f'<h4 data-kind="entry">{html.escape(t)}　<span class="pg">p{no}</span></h4>')
            else:
                body.append(f'<p><span class="pg">p{no}</span> {html.escape(t)}</p>')
        body.append("</section>")

    # 技能樹原貌
    for name, a, b_ in TREES:
        body.append(f'<section data-kind="section" data-branch="*"><h2>{name}</h2>')
        body.append(render(a, b_))
        body.append("</section>")

    js = """
<script>
(function(){
  const sel=document.getElementById('bsel'); if(!sel) return;
  const secs=[...document.querySelectorAll('section[data-kind=section]')];
  function apply(){const v=sel.value;secs.forEach(s=>{const b=s.dataset.branch;s.hidden=!(b==='*'||v==='*'||b===v);});}
  sel.addEventListener('change',apply); apply();
})();
</script>"""

    tmpl = (ROOT / "reader" / "v6-preview" / "靈魂觸發者回流" / "index.html").read_text(encoding="utf-8")
    head = tmpl.split("<main>")[0].replace("靈魂觸發者（玩家版・可篩選分支）", "鬼滅之刃（玩家版・分支視圖）")
    tail = tmpl.split("</main>")[1]
    page = head + "<main>" + "".join(body) + "</main>" + tail
    page = re.sub(r"const CARDS = \{.*?\};", "const CARDS = {};", page, flags=re.S)
    page = page.replace("</body>", js + "</body>")
    d = ROOT / "reader" / "v6-preview" / "鬼滅之刃回流"
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(page, encoding="utf-8")
    (d / "sections.json").write_text(json.dumps({
        "resource": REL,
        "main": {"start": 1, "end": 82},
        "trees": [{"name": n, "start": a, "end": b - 1} for n, a, b in TREES],
        "branches": BREATHS,
    }, ensure_ascii=False, indent=1), encoding="utf-8")

    plain = html.unescape(re.sub(r"\s+", "", re.sub(r"<[^>]+>", "", page.split("<main>")[1].split("</main>")[0])))
    miss = [no for no, t in paras if html.unescape(re.sub(r"\s+", "", t))[:12] not in plain]
    print(f"鬼滅之刃: 段{len(paras)} 缺失{len(miss)} {miss[:6]}")


if __name__ == "__main__":
    main()
