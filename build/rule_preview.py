#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""規則頁排版預覽：把「舉例」從規則句裡拆出來，獨立成區塊。

用途：讓讀者一眼分得出「這是規則」與「這是例子」。
原文不改；本工具只做呈現層轉換，輸出到 reader/rules-preview/。
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rule_digest as R  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "reader" / "rules-preview"

PAGES = [
    "規則/戰鬥相關/能力等級與對抗",
    "規則/序/核心規則",
    "規則/戰鬥相關/傷害類型與防禦類型",
    "規則/戰鬥相關/載具規則",
]

EX_RE = re.compile(r"^(例\s*\d*\s*[：:]|舉例\s*[：:]|例如[：:]?|如[：:]|比如)")

TPL = """<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — 規則頁排版預覽</title>
<style>
body{{margin:0;background:#faf9f7;color:#222;font:16px/1.9 -apple-system,"Segoe UI","Noto Sans TC","Microsoft JhengHei",sans-serif}}
.wrap{{max-width:820px;margin:0 auto;padding:28px 20px 80px}}
h1{{font-size:24px;margin:0 0 6px;border-bottom:2px solid #e4dcce;padding-bottom:8px}}
.note{{font-size:13px;color:#8a8172;margin-bottom:22px}}
.rule{{margin:12px 0}}
.ex{{margin:8px 0;background:#eef4ff;border-left:3px solid #4a7bd0;border-radius:0 6px 6px 0;font-size:14px;color:#2c3e57}}
.ex summary{{cursor:pointer;padding:7px 12px;list-style:none;display:flex;gap:8px;align-items:baseline;color:#2f5ba8;font-size:13px}}
.ex summary::-webkit-details-marker{{display:none}}
.ex summary::before{{content:"▸";font-size:11px;transition:transform .15s}}
.ex[open] summary::before{{transform:rotate(90deg)}}
.ex summary .pv{{color:#7f8fa6;font-size:12px;font-weight:400}}
.ex[open] summary{{border-bottom:1px dashed #c9d8ef}}
.exbody{{padding:8px 12px 10px;line-height:1.8}}
.tools{{display:flex;gap:8px;margin:0 0 16px}}
.tools button{{font:12px/1 inherit;padding:5px 10px;border:1px solid #d8cfc0;background:#fff;border-radius:14px;cursor:pointer;color:#6b5334}}
.tools button:hover{{background:#f3ead8}}
.tref{{background:#efe9dd;border-bottom:1px dashed #b9a582;padding:0 2px;border-radius:3px;cursor:pointer}}
.tref:hover{{background:#e6dbc6}}
.tpop{{position:absolute;z-index:99;width:290px;background:#fffdf8;border:1px solid #ddd2be;border-radius:8px;box-shadow:0 8px 24px rgba(0,0,0,.12);padding:12px 14px;font-size:12px;line-height:1.6}}
.tpop .tpclose{{position:absolute;top:2px;right:6px;border:0;background:none;font-size:16px;color:#a99b86;cursor:pointer}}
.tpop .tname{{font-weight:600;color:#8a5a2b;margin-bottom:6px;font-size:13px}}
@media(max-width:600px){{.wrap{{padding:18px 14px 60px}}h1{{font-size:20px}}}}
</style></head><body><div class="wrap">
<h1>{title}</h1>
<p class="note">規則＝正文；範例＝可折疊的藍色區塊。灰底虛線字可點開說明。</p>
<div id="tpop" class="tpop" hidden><button class="tpclose">×</button><div class="tpbody"></div></div>
<script>window.LOCAL_TERMS = {local_terms};</script>
<div class="tools"><button id="exp">展開全部範例</button><button id="col">收合全部</button></div>
{rules}
<script>
document.getElementById('exp').onclick = () => document.querySelectorAll('details.ex').forEach(d => d.open = true);
document.getElementById('col').onclick = () => document.querySelectorAll('details.ex').forEach(d => d.open = false);
</script>
</div>
<script>
(function(){{
  var pop=document.getElementById('tpop'), body=pop.querySelector('.tpbody');
  document.addEventListener('click',function(e){{
    var el=e.target.closest('.tref');
    if(el && !el.closest('#tpop')){{
      var name=el.dataset.t, v=el.dataset.v||'', d=window.LOCAL_TERMS||{{}};
      var text=d[name]||d[name.replace(/傷害$/,'')]||'';
      body.innerHTML='<div class="tname">'+name+(v?' '+v:'')+'</div>'+
        (text? '<p>'+text+'</p>' : '<p>（此詞未收錄定義）</p>');
      var r=el.getBoundingClientRect();
      pop.hidden=false;
      pop.style.top=(r.bottom+window.scrollY+8)+'px';
      pop.style.left=Math.max(8, Math.min(r.left+window.scrollX, window.innerWidth-310))+'px';
    }} else if(!e.target.closest('#tpop')) {{ pop.hidden=true; }}
  }});
  document.addEventListener('keydown',function(e){{ if(e.key==='Escape') pop.hidden=true; }});
  pop.querySelector('.tpclose').onclick=function(){{ pop.hidden=true; }};
}})();
</script>
</body></html>
"""


TERM_RE = re.compile(r"【\s*([^】\s]{1,10}?)\s*(\d{1,3})?\s*】")
PLAIN_TERMS = ["墜落傷害", "墜落物傷害"]


def mark_terms(text: str) -> str:
    """【詞】與少數裸詞（墜落傷害）標成可點。"""
    def rep(m):
        return (f'<span class="tref" data-t="{m.group(1)}" data-v="{m.group(2) or ""}">'
                f'{m.group(1)}{(" " + m.group(2)) if m.group(2) else ""}</span>')
    text = TERM_RE.sub(rep, text)
    for w in PLAIN_TERMS:
        text = text.replace(w, f'<span class="tref" data-t="{w}" data-v="">{w}</span>')
    return text


HEAD_TERMS = ["墜落 傷害", "墜落物傷害", "物理傷害", "能量傷害", "精神傷害",
              "力場傷害", "毒素傷害", "混合傷害", "純能量傷害"]


def build_local_terms() -> dict:
    """用傷害類型頁的標題＋後續說明，做本地小辭典（給規則頁 popover 用）。"""
    blocks = R.parse_blocks("規則/戰鬥相關/傷害類型與防禦類型")
    out, pending = {}, None
    for _, _, text in blocks:
        t = re.sub(r"\s+", "", text.strip())
        for w in HEAD_TERMS:
            if t == w.replace(" ", "") or t.startswith(w.replace(" ", "")):
                pending = w.replace(" ", "")
                out.setdefault(pending, "")
                break
        if pending and t != pending and not out[pending]:
            out[pending] = text.strip()[:110]
            pending = None
    return out


def build_page(rel: str, local_terms=None) -> tuple[str, int, int]:
    title = rel.split("/")[-1]
    blocks = R.parse_blocks(rel)
    parts, n_rule, n_ex = [], 0, 0
    for _, _, text in blocks:
        t = text.strip()
        if not t:
            continue
        safe = mark_terms(html.escape(t))
        if EX_RE.match(t):
            n_ex += 1
            t = EX_RE.sub('', t, count=1).lstrip(' ：:')
            safe = mark_terms(html.escape(t))
            preview = t[:24] + ('…' if len(t) > 24 else '')
            parts.append(
                f'<details class="ex"><summary>範例 {n_ex}　<span class="pv">{html.escape(preview)}</span></summary>'
                f'<div class="exbody">{safe}</div></details>')
        else:
            n_rule += 1
            parts.append(f'<p class="rule">{safe}</p>')
    out_dir = OUT / rel
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text(
        TPL.format(title=html.escape(title), rules="\n".join(parts),
                   local_terms=json.dumps(local_terms or {}, ensure_ascii=False)), encoding="utf-8")
    return rel, n_rule, n_ex


def main():
    total_r = total_e = 0
    local = build_local_terms()
    for rel in PAGES:
        rel_name, r, e = build_page(rel, local)
        total_r += r
        total_e += e
        print(f"{rel_name}: 規則 {r} 段／範例 {e} 段")
    print(f"合計 規則 {total_r}／範例 {total_e} → {OUT}")


if __name__ == "__main__":
    main()
