from pathlib import Path
import re
reg=Path(r"D:\Codex\UHTRPG rulebook\work\experiment\v6\reg")
names=["靈魂觸發者","植物師","死靈牧者","七曜魔法使","靈魂同行者","亞馬遜","唐門","華山氣宗","老兵傳奇","超鏈者","未來人","靈魂奏者","先祖傳承","西鬥月拳"]
for n in names:
    s=(reg/f"title_{n}.md").read_text(encoding="utf-8")
    sec=s[s.find("## 3."):s.find("## 4.")]
    rows=[l for l in sec.split("\n") if l.startswith("|")][2:]
    pos=neg=0; namesn=0
    for r in rows:
        c=[x.strip() for x in r.strip().strip("|").split("|")]
        if len(c)<5 or c[1].startswith("無（"): continue
        m=c[2]; namesn+=1
        if m=='正負特性': pos+=1; neg+=1
        elif m=='負特性': neg+=1
        elif m.endswith('特性') and m[0] in '一二三四五六七八九雙':
            trans={'一':1,'二':2,'雙':2,'三':3,'四':4,'五':5,'六':6,'七':7,'八':8,'九':9}
            pos+=trans[m[0]]
        elif m=='無': pos+=1
        else: print('unknown marker',n,m)
    sec7=s[s.find("## 7."):s.find("## 8.")]
    n7=len([l for l in sec7.split("\n") if l.startswith("|")])-2
    typ=re.search(r'- type: (\S+)',s).group(1)
    print(f"{n}\ttype={typ}\t§3_names={namesn}\tpos={pos}\tneg={neg}\t§7={n7}")


