import json, io, sys, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
for pat in ["data/title/title_*使.json", "data/title/title_*稱號.json"]:
    for f in glob.glob(pat):
        d = json.load(open(f, encoding="utf-8"))
        print("#####", f)
        for sec in d.get("sections", []):
            if sec.get("kind") == "skills":
                for it in sec["items"]:
                    print("----", it["name"], "| note:", repr(it.get("note")))
                    for k in ("text", "effect"):
                        print(" ", k, "=", repr(it.get(k))[:900])
