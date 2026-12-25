import json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
for n in ["哈迪倫暗殺術", "九劍宗師"]:
    d = json.load(io.open("data/title/title_%s.json" % n, encoding="utf-8"))
    for s in d["sections"]:
        if s["kind"] == "skills":
            for it in s["items"]:
                print("=====", n, "|", it["name"])
                for k in ("action", "cost", "range", "area", "target", "duration", "text", "effect", "note"):
                    v = it.get(k)
                    if v is not None:
                        print(" ", k, ":", json.dumps(v, ensure_ascii=False)[:600])
