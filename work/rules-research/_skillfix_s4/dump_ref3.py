import json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
d = json.load(io.open("data/title/title_哈迪倫暗殺術.json", encoding="utf-8"))
for s in d["sections"]:
    if s["kind"] == "skills":
        for it in s["items"][:6]:
            print("=====", it["name"])
            for k in ("action", "cost", "range", "area", "target", "duration", "text", "effect", "note"):
                v = it.get(k)
                print(" ", k, ":", json.dumps(v, ensure_ascii=False)[:900] if v is not None else None)
