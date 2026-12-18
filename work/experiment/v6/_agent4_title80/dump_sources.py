import sys, io, json
from pathlib import Path
root = Path(r"D:\Codex\UHTRPG rulebook")
sys.path.insert(0, str(root / "build"))
import rule_digest
items = [
("靈魂觸發者","資源/稱號/戰士類/靈魂觸發者",616),
("植物師","資源/稱號/技巧類/植物師",375),
("死靈牧者","資源/稱號/施法類/死靈牧者",250),
("七曜魔法使","資源/稱號/施法類/七曜魔法使",239),
("靈魂同行者","資源/稱號/流派/其他流派/靈魂同行者",196),
("亞馬遜","資源/稱號/遠程類/亞馬遜",161),
("唐門","資源/稱號/刺客類/唐門",150),
("華山氣宗","資源/稱號/流派/白刃流派/華山氣宗",113),
("老兵傳奇","資源/稱號/遠程類/老兵傳奇",104),
("超鏈者","資源/稱號/流派/心智流派/超鏈者",94),
("未來人","資源/稱號/技巧類/未來人",67),
("靈魂奏者","資源/稱號/技巧類/靈魂奏者",59),
("先祖傳承","資源/稱號/技巧類/先祖傳承",23),
("西鬥月拳","資源/稱號/肉搏類/西鬥月拳",12),
]
out = root / "work/experiment/v6/_agent4_title80"
summary=[]
for name, rel, expected in items:
    blocks = rule_digest.parse_blocks(rel)
    strays = rule_digest.parse_strays(rel)
    fn = out / (name + ".txt")
    with io.open(fn, "w", encoding="utf-8") as f:
        f.write(f"== {name} | {rel} | {len(blocks)} 段 | expected {expected} ==\n")
        for no, off, text in blocks:
            f.write(f"[p{no}] {text}\n")
        if strays:
            f.write(f"-- strays {len(strays)} --\n")
            for a,k,off,t in strays:
                f.write(f"[p{a}+{k}] {t}\n")
    summary.append({"name":name,"rel":rel,"blocks":len(blocks),"expected":expected,"strays":len(strays),"chars":sum(len(t) for _,_,t in blocks)})
with io.open(out/"summary.json","w",encoding="utf-8") as f:
    json.dump(summary,f,ensure_ascii=False,indent=2)
print(json.dumps(summary,ensure_ascii=False,indent=2))
