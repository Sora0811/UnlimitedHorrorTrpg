from pathlib import Path
names=["靈魂觸發者","植物師","死靈牧者","七曜魔法使","靈魂同行者","亞馬遜","唐門","華山氣宗","老兵傳奇","超鏈者","未來人","靈魂奏者","先祖傳承","西鬥月拳"]
for name in names:
    s=(Path(r"D:\Codex\UHTRPG rulebook\work\experiment\v6\reg")/f"title_{name}.md").read_text(encoding="utf-8")
    bad=[]; prev=None
    for i,l in enumerate(s.split("\n"),1):
        if l.startswith("|"):
            n=len(l.strip().strip("|").split("|"))
            if prev is None: prev=n
            elif n!=prev: bad.append((i,n,prev))
        else:
            prev=None
    print(name, "table_col_issues", bad[:5])
