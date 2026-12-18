# -*- coding: utf-8 -*-
import re, sys
from pathlib import Path
ROOT=Path(r"D:\Codex\UHTRPG rulebook")
sys.path.insert(0,str(ROOT/"build"))
import rule_digest as R
items=[("靈魂觸發者","資源/稱號/戰士類/靈魂觸發者"),("植物師","資源/稱號/技巧類/植物師"),("死靈牧者","資源/稱號/施法類/死靈牧者"),("七曜魔法使","資源/稱號/施法類/七曜魔法使"),("靈魂同行者","資源/稱號/流派/其他流派/靈魂同行者"),("亞馬遜","資源/稱號/遠程類/亞馬遜"),("唐門","資源/稱號/刺客類/唐門"),("華山氣宗","資源/稱號/流派/白刃流派/華山氣宗"),("老兵傳奇","資源/稱號/遠程類/老兵傳奇"),("超鏈者","資源/稱號/流派/心智流派/超鏈者"),("未來人","資源/稱號/技巧類/未來人"),("靈魂奏者","資源/稱號/技巧類/靈魂奏者"),("先祖傳承","資源/稱號/技巧類/先祖傳承"),("西鬥月拳","資源/稱號/肉搏類/西鬥月拳")]
for name,rel in items:
    p=ROOT/"work/experiment/v6/reg"/f"title_{name}.md"
    s=p.read_text(encoding="utf-8")
    blocks=R.parse_blocks(rel); strays=R.parse_strays(rel)
    alltext="\n".join(t for _,_,t in blocks)+"\n"+"\n".join(t for _,_,_,t in strays)
    sec=s[s.find("## 3."):s.find("## 4.")]
    rows=[l for l in sec.split("\n") if l.startswith("|")]
    bad=[]
    for r in rows[2:]:
        cells=[c.strip() for c in r.strip().strip("|").split("|")]
        if len(cells)<5: continue
        quote=cells[-1]
        if quote in ("—","-","", "無") or quote.startswith("無："): continue
        # strip wrapping quote punctuation? exact must be substring
        if quote not in alltext:
            bad.append((cells[0],cells[1],quote))
    print(name, "BAD_QUOTES", len(bad))
    for b in bad: print("   ",b)
