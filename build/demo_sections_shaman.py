#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""薩滿祭司：路線分支視圖（3 路線）× 4 系技能樹。"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
import rule_digest as R  # noqa: E402

REL = "資源/稱號/施法類/薩滿祭司"
ROUTES = ["元素信徒", "野外獵者", "元素醫者"]
LEVELS = [("D 級", 8, 57), ("C 級", 57, 94)]
TREES = [
    ("通用技能樹", 94, 316), ("元素系技能樹", 316, 568),
    ("增強系技能樹", 568, 912), ("恢復系技能樹", 912, 1100),
]
TREE_LV = re.compile(r"^[DCBAS]?\s*級?.*技能樹")


def main():
    paras = [(no, re.sub(r"\s+", " ", t).strip()) for no, _, t in R.parse_blocks(REL) if t.strip()]
    p = dict(paras)

    body = ['<div class="branchbar">顯示路線：<select id="bsel"><option value="*">全部</option>']
    for r in ROUTES:
        body.append(f'<option value="{r}">{r}</option>')
    body.append("</select></div>")

    def render(a, b):
        out = []
        for no in range(a, b):
            t = p.get(no)
            if not t:
                continue
            if re.match(r"^[DCBAS]{1,2}\s*級\s*[：:]?\s*$", t):
                out.append(f'<h3 data-kind="level">{html.escape(t)}</h3>')
            elif TREE_LV.match(t) and len(t) < 30:
                out.append(f'<h4 data-kind="subsection">{html.escape(t)}</h4>')
            else:
                out.append(f"<p>{html.escape(t)}</p>")
        return "".join(out)

    body.append('<section data-kind="section" data-branch="*"><h2>主體（D／C 等級軸）</h2>')
    body.append(render(1, 94))
    body.append("</section>")

    # 路線視圖：跨等級收集
    for r in ROUTES:
        entries = []
        for a, b in ((8, 57), (57, 94)):
            for no in range(a, b):
                t = p.get(no)
                if t == r:
                    # 取到下一路線或級別為止
                    j = no + 1
                    while j < b and p.get(j) not in ROUTES and not re.match(r"^[DCBAS]{1,2}\s*級", p.get(j, "")):
                        entries.append((j, p[j]))
                        j += 1
                    break
        if not entries:
            continue
        body.append(f'<section data-kind="section" data-branch="{r}"><h2>{r}（路線視圖）</h2>')
        for no, t in entries:
            body.append(f'<p><span class="pg">p{no}</span> {html.escape(t)}</p>')
        body.append("</section>")

    # 技能樹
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
    head = tmpl.split("<main>")[0].replace("靈魂觸發者（玩家版・可篩選分支）", "薩滿祭司（玩家版・路線視圖）")
    tail = tmpl.split("</main>")[1]
    page = head + "<main>" + "".join(body) + "</main>" + tail
    page = re.sub(r"const CARDS = \{.*?\};", "const CARDS = {};", page, flags=re.S)
    page = page.replace("</body>", js + "</body>")
    d = ROOT / "reader" / "v6-preview" / "薩滿祭司回流"
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(page, encoding="utf-8")
    (d / "sections.json").write_text(json.dumps({
        "resource": REL, "levels": [{"name": n, "start": a, "end": b - 1} for n, a, b in LEVELS],
        "trees": [{"name": n, "start": a, "end": b - 1} for n, a, b in TREES], "routes": ROUTES,
    }, ensure_ascii=False, indent=1), encoding="utf-8")

    plain = html.unescape(re.sub(r"\s+", "", re.sub(r"<[^>]+>", "", page.split("<main>")[1].split("</main>")[0])))
    miss = [no for no, t in paras if html.unescape(re.sub(r"\s+", "", t))[:12] not in plain]
    print(f"薩滿祭司: 段{len(paras)} 缺失{len(miss)} {miss[:5]}")


if __name__ == "__main__":
    main()
