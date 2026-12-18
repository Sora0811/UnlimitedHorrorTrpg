from pathlib import Path
reg=Path(r"D:\Codex\UHTRPG rulebook\work\experiment\v6\reg")
names=["靈魂觸發者","植物師","死靈牧者","七曜魔法使","靈魂同行者","亞馬遜","唐門","華山氣宗","老兵傳奇","超鏈者","未來人","靈魂奏者","先祖傳承","西鬥月拳"]
for n in names:
    s=(reg/f"title_{n}.md").read_text(encoding="utf-8")
    sec=s[s.find("## 7."):s.find("## 8.")]
    for l in sec.split("\n"):
        if l.startswith("|"):
            c=[x.strip() for x in l.strip("|").split("|")]
            if len(c)>=6 and c[1]=="備註" and not (c[5].startswith("—")):
                print(n,c)
