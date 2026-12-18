import sys,re,json,io
sys.path.insert(0, r"D:\Codex\UHTRPG rulebook\build")
import rule_digest as R
rel="資源/稱號/戰士類/靈魂觸發者"
b=R.parse_blocks(rel)
# branches
for i,(n,o,t) in enumerate(b):
    if t in ("刀鋒：","戰刀：","撞針：","權杖：","加農：","大鐮：","戰斧："):
        print("BRANCH",n,t)
# skills by range using cost lines
skills=[]
for i,(n,o,t) in enumerate(b):
    if t.startswith("魂力消耗："):
        prev=b[i-1]
        pname=prev[2].split("\n")[0].strip()
        # skip if prev is level? no
        cost=t.split("：",1)[1].strip()
        # find effect until next skill? immediate next usually 技能性能
        j=i+1
        effect=""
        if j<len(b) and b[j][2].startswith("技能性能："):
            effect=b[j][2].split("：",1)[1]
        # tree level by heading previously
        # gather charge block until next name/cost pattern
        k=j+1
        charge=[]
        while k<len(b) and not (k+1<len(b) and b[k+1][2].startswith("魂力消耗：")):
            tt=b[k][2]
            if tt.startswith("?") or tt.startswith("OVER") or tt.startswith("Lv") or tt.startswith("充能"):
                charge.append(tt)
            k+=1
        # price: find prior header with price after tree start within last 20? Easier find nearest preceding level header and price line
        price=""
        for q in range(i-1,max(-1,i-50),-1):
            tt=b[q][2]
            if re.match(r"^[DCBA] 級",tt):
                if "：" in tt and ("+" in tt or "D+500" in tt): price=tt.split("：",1)[1].strip(); break
                if q+1<len(b) and re.match(r"^[DCBA]\+", b[q+1][2].strip()): price=b[q+1][2].strip().split("\n")[0]; break
        if not price:
            m=re.search(r"([DCBA]\+\d+)",prev[2]); price=m.group(1) if m else ""
        # level from price prefix or nearest header
        lev=price[0] if price else "?"
        skills.append({"name":pname,"level":lev,"price":price,"cost":cost,"effect":effect,"ncharge":len([c for c in charge if c.startswith("?")]),"over":[c for c in charge if c.startswith("OVER")],"para":n,"prev":prev[0]})
print("TOTAL SKILLS",len(skills))
for s in skills:
    print(f"{s['level']} | {s['price']} | {s['name']} | cost {s['cost']} | chg {s['ncharge']} | para {s['prev']}")
    print("   EFF:",s['effect'][:120])
    print("   OVR:", (s['over'][0][:80] if s['over'] else "NONE"))
