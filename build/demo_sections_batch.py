#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""分區段批次示範：CO指揮官、超頻連線者、戰士。

每個頁面依區段切分；分支型區段附「顯示分支」切換（?branch=）。
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
import rule_digest as R  # noqa: E402

# (輸出資料夾, 原文路徑, 主體範圍, [(區段名, 起, 迄, 是否分支)])
CONFIGS = [
    ("CO指揮官回流", "資源/稱號/技巧類/CO指揮官", (1, 22), [
        ("紅色恆星", 22, 38, True), ("藍色月亮", 38, 46, True), ("黃色彗星", 46, 55, True),
        ("綠色大地", 55, 63, True), ("黑洞軍團", 63, 75, True),
    ]),
    ("超頻連線者回流", "資源/稱號/技巧類/超頻連線者（Burst Linker）", (1, 35), [
        ("特殊物品", 35, 42, False), ("對戰虛擬角色強化樹", 42, 324, False),
    ]),
    ("戰士回流", "資源/稱號/戰士類/戰士", (1, 64), [
        ("戰士通用技能樹", 64, 136, True), ("防護戰技能樹", 136, 198, True),
        ("武器戰技能樹", 198, 251, True), ("狂暴戰技能樹", 251, 314, True),
    ]),
]
LV = re.compile(r"^([DCBAS]{1,2})\s*級")
PRICE = re.compile(r"[（(]\s*[A-Z]{1,2}\+\d+")


def render(p, a, b):
    out = []
    for no in range(a, b):
        t = p.get(no)
        if not t:
            continue
        if re.match(r"^[\u4e00-\u9fff]{1,10}技能樹[：:]$", t) or t in ("共通：", "特殊物品：", "對戰虛擬角色強化樹："):
            out.append(f'<h3 data-kind="subsection">{html.escape(t)}</h3>')
        elif LV.match(t) and len(t) < 30:
            out.append(f'<h4 data-kind="level">{html.escape(t)}</h4>')
        elif PRICE.search(t) and len(t) < 60:
            out.append(f'<h5 data-kind="entry">{html.escape(t)}</h5>')
        else:
            out.append(f"<p>{html.escape(t)}</p>")
    return "".join(out)


def build(folder: str, rel: str, main_rng, sections):
    paras = [(no, re.sub(r"\s+", " ", t).strip()) for no, _, t in R.parse_blocks(rel) if t.strip()]
    p = dict(paras)
    branches = [s for s in sections if s[3]]
    body = []
    if branches:
        if folder.startswith("CO"):
            body.append('<p class="note">CO 風格數量上限：D 級 2（同陣營）／C 級 3（2 陣營）／B 級 4（3 陣營）／A 級 5（4 陣營）／AA 無限；同一時間只有 1 個風格起效，A 級可用迅捷動作切換。以下為全部風格，可用上方選單分類顯示。</p>')
        body.append('<div class="branchbar">顯示分支：<select id="bsel"><option value="*">全部</option>')
        for name, *_rest in branches:
            body.append(f'<option value="{html.escape(name)}">{html.escape(name)}</option>')
        body.append("</select></div>")
    body.append('<section data-kind="section" data-branch="*"><h2>主體（等級軸）</h2>')
    body.append(render(p, *main_rng))
    body.append("</section>")
    is_co = folder.startswith("CO")
    for name, a, b, is_branch in sections:
        attr = f' data-branch="{html.escape(name)}"' if is_branch else ' data-branch="*"'
        if is_co:
            attr += f' data-faction="{html.escape(name)}"'
        badge = f'<span class="faction">陣營</span>' if is_co else ''
        body.append(f'<section data-kind="section"{attr}><h2>{badge}{html.escape(name)}</h2>')
        body.append(render(p, a, b))
        body.append("</section>")

    js = """
<script>
(function(){
  const sel=document.getElementById('bsel'); if(!sel) return;
  const secs=[...document.querySelectorAll('section[data-kind=section]')];
  const q=new URLSearchParams(location.search).get('branch'); if(q) sel.value=q;
  function apply(){const v=sel.value;secs.forEach(s=>{const b=s.dataset.branch;s.hidden=!(b==='*'||v==='*'||b===v);});}
  sel.addEventListener('change',apply); apply();
})();
</script>"""

    tmpl = (ROOT / "reader" / "v6-preview" / "靈魂觸發者回流" / "index.html").read_text(encoding="utf-8")
    head = tmpl.split("<main>")[0].replace("靈魂觸發者（玩家版・可篩選分支）", f"{folder.replace('回流','')}（玩家版・分區段）")
    tail = tmpl.split("</main>")[1]
    page = head + "<main>" + "".join(body) + "</main>" + tail
    page = re.sub(r"const CARDS = \{.*?\};", "const CARDS = {};", page, flags=re.S)
    page = page.replace("</body>", js + "</body>")
    d = ROOT / "reader" / "v6-preview" / folder
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(page, encoding="utf-8")
    import json
    idx = {"resource": rel, "sections": [
        {"name": name, "start": a, "end": b - 1, "branch": bool(is_branch)}
        for name, a, b, is_branch in sections]}
    idx["main"] = {"start": main_rng[0], "end": main_rng[1] - 1}
    (d / "sections.json").write_text(json.dumps(idx, ensure_ascii=False, indent=1), encoding="utf-8")

    plain = html.unescape(re.sub(r"\s+", "", re.sub(r"<[^>]+>", "", page.split("<main>")[1].split("</main>")[0])))
    miss = [no for no, t in paras if html.unescape(re.sub(r"\s+", "", t))[:12] not in plain]
    print(f"{folder}: 段{len(paras)} 缺失{len(miss)} {miss[:5]}")
    return miss


def main():
    for cfg in CONFIGS:
        build(*cfg)


if __name__ == "__main__":
    main()
