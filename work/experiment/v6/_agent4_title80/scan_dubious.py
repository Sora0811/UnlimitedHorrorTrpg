from pathlib import Path
import re
reg=Path(r"D:\Codex\UHTRPG rulebook\work\experiment\v6\reg")
names=["靈魂觸發者","植物師","死靈牧者","七曜魔法使","靈魂同行者","亞馬遜","唐門","華山氣宗","老兵傳奇","超鏈者","未來人","靈魂奏者","先祖傳承","西鬥月拳"]
for n in names:
    s=(reg/f"title_{n}.md").read_text(encoding="utf-8")
    for pat in ["拿破崙","待定","五分支","TODO","TBD"]:
        if pat in s:
            print(n, pat, [l for l in s.split("\n") if pat in l][:3])
