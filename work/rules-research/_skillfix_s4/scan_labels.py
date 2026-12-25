import json, io, sys, glob, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
labels = ["被動效果：", "被動：", "研發：", "特殊：", "增幅：", "前提："]
counts = {}
for f in glob.glob("data/title/title_*.json"):
    try:
        d = json.load(io.open(f, encoding="utf-8"))
    except Exception:
        continue
    for s in d.get("sections", []):
        if s.get("kind") != "skills":
            continue
        for it in s.get("items", []):
            for k in ("effect", "note", "text"):
                v = it.get(k)
                if not v:
                    continue
                for lab in labels:
                    if lab in v:
                        counts[(lab, k)] = counts.get((lab, k), 0) + 1
                        if counts[(lab, k)] <= 4:
                            print(lab, "|", k, "|", it["name"], "|", v[:160].replace("\n", "\\n"))
print(counts)
