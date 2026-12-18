from pathlib import Path
names=["靈魂觸發者","植物師","死靈牧者","七曜魔法使","靈魂同行者","亞馬遜","唐門","華山氣宗","老兵傳奇","超鏈者","未來人","靈魂奏者","先祖傳承","西鬥月拳"]
for name in names:
    s=(Path(r"D:\Codex\UHTRPG rulebook\work\experiment\v6\reg")/f"title_{name}.md").read_text(encoding="utf-8")
    sec=s[s.find("## 3."):s.find("## 4.")]
    rows=[l for l in sec.split("\n") if l.startswith("|")][2:]
    bad=[]
    for r in rows:
        cells=[c.strip() for c in r.strip().strip("|").split("|")]
        if len(cells)>=5:
            q=cells[-1]
            if q not in ("—","-",""):
                if len(q)>40: bad.append((len(q),q))
    print(name, "rows", len(rows), "long", bad)
