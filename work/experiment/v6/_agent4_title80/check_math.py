import re
from pathlib import Path
names=["靈魂觸發者","植物師","死靈牧者","七曜魔法使","靈魂同行者","亞馬遜","唐門","華山氣宗","老兵傳奇","超鏈者","未來人","靈魂奏者","先祖傳承","西鬥月拳"]
for name in names:
    s=(Path(r"D:\Codex\UHTRPG rulebook\work\experiment\v6\reg")/f"title_{name}.md").read_text(encoding="utf-8")
    sec=s[s.find("## 6."):s.find("## 7.")]
    rows=[l for l in sec.split("\n") if l.startswith("|")][2:]
    probs=[]
    for r in rows:
        c=[x.strip() for x in r.strip().strip("|").split("|")]
        if len(c)<8: continue
        def num(x):
            m=re.search(r"([+−-]?\d+)",x.replace("＋","+").replace("－","-"))
            return int(m.group(1).replace("−","-")) if m else None
        base,add,total,names_n,slots,diff=c[1],c[2],c[3],c[4],c[5],c[6]
        if diff=="缺級": continue
        b,a,t,sl,df=num(base),num(add),num(total),num(slots),num(diff)
        calc=(b or 0)+(a or 0)
        if None not in (b,a,t,sl,df):
            if calc!=t: probs.append((c[0],"base+add",calc,t))
            if sl-t != df:
                # diff should be original slots - total
                probs.append((c[0],"diff",sl-t,df))
    print(name, "rows",len(rows), "problems", probs)
