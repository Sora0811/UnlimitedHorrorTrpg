import json, io, sys, glob, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
n = 0
for f in glob.glob("data/title/title_*.json"):
    try:
        d = json.load(io.open(f, encoding="utf-8"))
    except Exception:
        continue
    for s in d.get("sections", []):
        if s.get("kind") != "skills":
            continue
        for it in s.get("items", []):
            lv = it.get("level") or ""
            if re.match(r"^\d+\s*級$", lv) and (it.get("text") or it.get("effect")):
                n += 1
                if n <= 25:
                    print(f.split("title_")[-1], "|", it["name"], "|", lv, "| text:", bool(it.get("text")), "| effect:", (it.get("effect") or "")[:80].replace("\n", "\\n"))
print("total", n)
