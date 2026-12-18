from pathlib import Path
import re
s=Path(r"D:\Codex\UHTRPG rulebook\work\experiment\v6\reg\title_靈魂觸發者.md").read_text(encoding="utf-8")
for b in ["刀鋒","戰刀","撞針","權杖","加農","大鐮","戰斧"]:
    m=re.search(rf"### {b}技能樹\n\n(.*?)(?=\n### |\n備註：)", s, re.S)
    rows=[l for l in m.group(1).split("\n") if l.startswith("|")][2:]
    print(b,len(rows))
# all §5 rows total
sec=s[s.find("## 5."):s.find("## 6.")]
print("total rows", len([l for l in sec.split("\n") if l.startswith("|") and not l.startswith("|---") and not l.startswith("| 名稱")]))
