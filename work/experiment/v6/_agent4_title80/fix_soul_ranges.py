# -*- coding: utf-8 -*-
import re, sys
from pathlib import Path
ROOT=Path(r"D:\Codex\UHTRPG rulebook")
sys.path.insert(0,str(ROOT/"build"))
import rule_digest as R
rel="資源/稱號/戰士類/靈魂觸發者"
blocks=R.parse_blocks(rel)
texts={n:t for n,_,t in blocks}
# collect skill starts from current table name order: locate by source name paragraph followed by 魂力消耗
skill_starts=[]
for i,(n,_,t) in enumerate(blocks):
    if i+1<len(blocks) and blocks[i+1][2].startswith("魂力消耗："):
        # skip if this paragraph is not a skill name? The only preceding name to a cost
        skill_starts.append((t.split("\n")[0].strip(), n))
# barriers: level headers, branch headings, next skill names
branch_heads={"刀鋒：","戰刀：","撞針：","權杖：","加農：","大鐮：","戰斧："}
barrier_positions=set()
for n,_,t in blocks:
    if re.match(r"^[DCBA] 級", t) or t in branch_heads or t == "技能樹：":
        barrier_positions.add(n)
for name,n in skill_starts:
    barrier_positions.add(n)
# map name -> start
starts={name:n for name,n in skill_starts}
# branch ends from known
branch_end={"刀鋒":159,"戰刀":227,"撞針":306,"權杖":380,"加農":459,"大鐮":539,"戰斧":616}
# calculate end for each name
ranges={}
for name,start in skill_starts:
    later=[p for p in barrier_positions if p>start]
    if later:
        end=min(later)-1
        # if barrier is next branch heading, end is last paragraph of previous branch
    else:
        end=616
    # cap by branch end based on start
    for b,e in branch_end.items():
        pass
    # branch by start ranges
    bs=[(45,159),(160,227),(228,306),(307,380),(381,459),(460,539),(540,616)]
    b_end=next(e for s,e in bs if s<=start<=e)
    end=min(end,b_end)
    ranges[name]=(start,end)

p=ROOT/"work/experiment/v6/reg/title_靈魂觸發者.md"
lines=p.read_text(encoding="utf-8").split("\n")
out=[]; changed=[]; insec=False; curbranch=None
for l in lines:
    if l.startswith("### ") and l.endswith("技能樹"):
        curbranch=l[4:-4].strip()
    if l.startswith("| "):
        cells=[c.strip() for c in l.strip().strip("|").split("|")]
        if len(cells)==13 and cells[0] in ranges and cells[12]=="無":
            s,e=ranges[cells[0]]
            new=f"p{s}" + (f"–p{e}" if e!=s else "")
            if cells[11]!=new:
                changed.append((cells[0],cells[11],new))
                cells[11]=new
                l="| " + " | ".join(cells) + " |"
    out.append(l)
p.write_text("\n".join(out),encoding="utf-8")
print("changed ranges",len(changed))
for c in changed[:8]: print(c)
