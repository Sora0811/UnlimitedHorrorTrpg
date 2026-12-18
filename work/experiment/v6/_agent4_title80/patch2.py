from pathlib import Path
reg=Path(r"D:\Codex\UHTRPG rulebook\work\experiment\v6\reg")
# soul trigger fixes
p=reg/"title_靈魂觸發者.md"; s=p.read_text(encoding="utf-8")
s=s.replace("五分支有 A 級主體／武器但樹止於 B","六分支有 A 級主體／武器但樹止於 B")
s=s.replace("| 10 | 裁定 | p48–p496 |","| 10 | 裁定 | p48–p628 |")
s=s.replace("撞針、權杖、加農、大鐮、戰斧五個分支持有 A 級主體與武器，但技能樹最高到 B 級；原文未列 A 級技能樹（§7 #5）。","戰刀、撞針、權杖、加農、大鐮、戰斧六個分支有 A 級主體與武器，但技能樹最高到 B 級；原文未列 A 級技能樹（§7 #5）。")
s=s.replace("五分支有 A 級主體／武器但樹止於 B","六分支有 A 級主體／武器但樹止於 B")
p.write_text(s,encoding="utf-8")
# plant D diff
p=reg/"title_植物師.md"; s=p.read_text(encoding="utf-8")
s=s.replace("| D | 4 | +1（能量池：無；p6） | 5 | 3 | 4 | 0 | 不補，僅記錄 |","| D | 4 | +1（能量池：無；p6） | 5 | 3 | 4 | −1 | 不補，僅記錄 |")
p.write_text(s,encoding="utf-8")
# death hallucination
p=reg/"title_死靈牧者.md"; s=p.read_text(encoding="utf-8")
s=s.replace("召喚一隻拿破崙僕幽靈（屬性見 p218–p235）","召喚一隻僕幽靈（屬性見 p218–p235）")
p.write_text(s,encoding="utf-8")
# soul companion one-time price + note ref
p=reg/"title_靈魂同行者.md"; s=p.read_text(encoding="utf-8")
s=s.replace("| 一次性價格 | 原文無此欄 | — |","| 一次性價格 | D+1000 | 原文 p8 |")
s=s.replace("相關效果併入效果欄（§7 #4）","相關效果併入效果欄")
p.write_text(s,encoding="utf-8")
# tangmen add missing notes #1
p=reg/"title_唐門.md"; s=p.read_text(encoding="utf-8")
s=s.replace("§7 備註：\n- #2：","§7 備註：\n- #1：p6「特殊：如無特殊說明，本稱號下所提及的毒藥皆僅指分類僅有且皆有“毒藥”與“消耗品”兩項分類的物品。」\n- #2：")
p.write_text(s,encoding="utf-8")
# also fix generators used later if rerun
for fn,subs in {
 "gen_soul.py":[("五分支有 A 級主體／武器但樹止於 B","六分支有 A 級主體／武器但樹止於 B"),("p48–p496","p48–p628"),("撞針、權杖、加農、大鐮、戰斧五個分支持有 A 級主體與武器，但技能樹最高到 B 級；原文未列 A 級技能樹（§7 #5）。","戰刀、撞針、權杖、加農、大鐮、戰斧六個分支有 A 級主體與武器，但技能樹最高到 B 級；原文未列 A 級技能樹（§7 #5）。")],
 "gen_plant.py":[("| D | 4 | +1（能量池：無；p6） | 5 | 3 | 4 | 0 | 不補，僅記錄 |","| D | 4 | +1（能量池：無；p6） | 5 | 3 | 4 | −1 | 不補，僅記錄 |")],
 "gen_death.py":[("召喚一隻拿破崙僕幽靈（屬性見 p218–p235）","召喚一隻僕幽靈（屬性見 p218–p235）")],
 "gen_small2.py":[("一次性價格","一次性價格")],
}.items():
    path=reg.parent/f"_agent4_title80/{fn}"
    txt=path.read_text(encoding="utf-8")
    for a,b in subs: txt=txt.replace(a,b)
    path.write_text(txt,encoding="utf-8")
print("patched files")
