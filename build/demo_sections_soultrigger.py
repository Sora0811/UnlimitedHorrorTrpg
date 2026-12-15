#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""靈魂觸發者：分區段＋互斥分支篩選示範。

主體固定顯示；7 個風格分支可切換（預設全部），亦可用 ?branch=刀鋒 指定。
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
import rule_digest as R  # noqa: E402

REL = "資源/稱號/戰士類/靈魂觸發者"
MAIN = (1, 45)
BRANCHES = [
    ("刀鋒", 45, 160), ("戰刀", 160, 228), ("撞針", 228, 307), ("權杖", 307, 381),
    ("加農", 381, 460), ("大鐮", 460, 540), ("戰斧", 540, 620),
]
LV = re.compile(r"^([DCBAS]{1,2})\s*級")
PRICE = re.compile(r"[（(]\s*[A-Z]{1,2}\+\d+")


def render_range(p, a, b, branch: str | None = None) -> str:
    out = []
    in_weapon = False
    for no in range(a, b):
        t = p.get(no)
        if not t:
            continue
        if t in ("魂力武器：",):
            out.append(f'<h3 data-kind="subsection">{html.escape(t)}</h3>')
            in_weapon = True
            continue
        if t == "技能樹：":
            out.append(f'<h3 data-kind="subsection">{html.escape(t)}</h3>')
            in_weapon = False
            continue
        if LV.match(t) and PRICE.search(t):
            out.append(f'<h4 data-kind="level">{html.escape(t)}</h4>')
        elif LV.match(t):
            out.append(f'<h4 data-kind="level">{html.escape(t)}</h4>')
        elif PRICE.search(t) and len(t) < 60:
            out.append(f'<h5 data-kind="entry">{html.escape(t)}</h5>')
        else:
            out.append(f"<p>{html.escape(t)}</p>")
    return "".join(out)


def main():
    paras = [(no, re.sub(r"\s+", " ", t).strip()) for no, _, t in R.parse_blocks(REL) if t.strip()]
    p = dict(paras)
    body = ['<div class="branchbar">顯示分支：<select id="bsel">',
            '<option value="*">全部（互斥分支會一併列出）</option>']
    for name, _, _ in BRANCHES:
        body.append(f'<option value="{html.escape(name)}">{html.escape(name)}</option>')
    body.append("</select></div>")

    body.append('<section data-kind="section" data-branch="*"><h2>主體（等級軸）</h2>')
    body.append(render_range(p, *MAIN))
    body.append("</section>")

    for name, a, b in BRANCHES:
        body.append(f'<section data-kind="section" data-branch="{html.escape(name)}">')
        body.append(f"<h2>{html.escape(name)}（風格・7 選 1）</h2>")
        body.append(render_range(p, a, b, name))
        body.append("</section>")

    js = """
<script>
(function(){
  const sel = document.getElementById('bsel');
  const sections = [...document.querySelectorAll('section[data-kind=section]')];
  const q = new URLSearchParams(location.search).get('branch');
  if (q) sel.value = q;
  function apply(){
    const v = sel.value;
    sections.forEach(s => {
      const b = s.dataset.branch;
      s.hidden = !(b === '*' || v === '*' || b === v);
    });
  }
  sel.addEventListener('change', apply);
  apply();
})();
</script>"""

    tmpl = (ROOT / "reader" / "v6-preview" / "預言之子回流" / "index.html").read_text(encoding="utf-8")
    head = tmpl.split("<main>")[0].replace("預言之子（玩家版）", "靈魂觸發者（玩家版・可篩選分支）")
    head = head.replace("</style>", """#bsel{padding:4px 8px;font-size:14px}
.branchbar{background:#f6f1e6;border:1px solid #e0d3bb;border-radius:6px;padding:8px 12px;margin:8px 0 16px;font-size:14px}
</style>""")
    tail = tmpl.split("</main>")[1]
    page = head + "<main>" + "".join(body) + "</main>" + tail
    page = re.sub(r"const CARDS = \{.*?\};", "const CARDS = {};", page, flags=re.S)
    page = page.replace("</body>", js + "</body>")
    d = ROOT / "reader" / "v6-preview" / "靈魂觸發者回流"
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(page, encoding="utf-8")

    print("生成", d / "index.html")


if __name__ == "__main__":
    main()
