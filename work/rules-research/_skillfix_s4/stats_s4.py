import io, json, os, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"D:\Codex\UHTRPG rulebook"
FILES = ["八卦掌", "琴絃師", "獵人", "疾風劍術", "名偵探"]
for fname in FILES:
    new = json.load(io.open(os.path.join(ROOT, "data/title", f"title_{fname}.json"), encoding="utf-8"))
    old = json.load(io.open(os.path.join(ROOT, "work/rules-research/_skillfix_s4/backup", f"title_{fname}.json"), encoding="utf-8"))
    old_items = {it["name"]: it for s in old["sections"] if s["kind"] == "skills" for it in s["items"]}
    print("###", fname)
    per_field = {}
    for s in new["sections"]:
        if s["kind"] != "skills":
            continue
        for it in s["items"]:
            oit = old_items[it["name"]]
            changed = []
            for k, v in it.items():
                if oit.get(k) in (None, "") and v not in (None, ""):
                    changed.append(k)
                    per_field[k] = per_field.get(k, 0) + 1
            if changed:
                print(" -", it["name"], ":", ", ".join(changed))
    print("   counts:", json.dumps(per_field, ensure_ascii=False))
