from pathlib import Path
p=Path(r"D:\Codex\UHTRPG rulebook\work\experiment\v6\_agent4_title80\regbuild.py")
s=p.read_text(encoding="utf-8")
old='''        for p in s5_parts:
            if isinstance(p, tuple) and len(p) == 3 and isinstance(p[1], list):
                L += [f"### {p[0]}", "", table(p[1], p[2]), ""]
            else:
                L += [p.strip(), ""] if isinstance(p,str) else []
'''
new='''        for p in s5_parts:
            if isinstance(p, tuple) and len(p) == 3 and isinstance(p[1], list):
                L += [f"### {p[0]}", "", table(p[1], p[2]), ""]
            elif isinstance(p, tuple) and len(p) == 2 and isinstance(p[0], list):
                L += [table(p[0], p[1]), ""]
            elif isinstance(p, str):
                L += [p.strip(), ""]
'''
assert old in s
s=s.replace(old,new)
p.write_text(s,encoding="utf-8")

# fix gen_small1 arithmetic
p=Path(r"D:\Codex\UHTRPG rulebook\work\experiment\v6\_agent4_title80\gen_small1.py")
s=p.read_text(encoding="utf-8")
s=s.replace('("D","4","+1（能量池：無；p6）","5","2","6","+1","不補，僅記錄")','("D","4","+1（能量池：無；p6）","5","2","5","0","不補，僅記錄")')
s=s.replace('("合計（D–A）","16","+1","17","5","15","−2","不補，僅記錄")','("合計（D–A）","16","+1","17","5","14","−3","不補，僅記錄")')
s=s.replace('("D","4","+1（能量池：無；p9）","5","2","6","+1","不補，僅記錄")','("D","4","+1（能量池：無；p9）","5","2","5","0","不補，僅記錄")')
p.write_text(s,encoding="utf-8")

# fix gen_small4 pending word
p=Path(r"D:\Codex\UHTRPG rulebook\work\experiment\v6\_agent4_title80\gen_small4.py")
s=p.read_text(encoding="utf-8")
s=s.replace('是否以負抵正待定','是否以負抵正未明')
p.write_text(s,encoding="utf-8")
print('patched')
