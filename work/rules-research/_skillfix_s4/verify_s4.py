import io, json, os, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"D:\Codex\UHTRPG rulebook"
sys.path.insert(0, os.path.join(ROOT, "build"))
import rule_digest as R

FILES = [
    ("八卦掌", "資源/稱號/流派/肉搏流派/八卦掌", {
        "八卦掌・暗勁入體": (16, 26), "八卦掌・點穴法": (27, 38), "八卦劈空掌": (39, 48),
        "八卦掌・點穴法進階": (49, 65), "八卦掌・迴天": (66, 78), "八卦六十四掌": (79, None)}),
    ("琴絃師", "資源/稱號/戰士類/琴絃師", {
        "靜默之舞": (56, 66), "死神之網": (68, 72), "死亡演奏": (73, 79),
        "靜默之踏": (81, 94), "靜默舞踏": (95, 108), "病蜘蛛": (109, None)}),
    ("獵人", "資源/稱號/戰士類/獵人", {
        "血與刀": (55, 56), "嗜血屠戮": (57, 58), "老練獵人": (59, 60),
        "詭術兵器": (61, 62), "火與血": (63, None)}),
    ("疾風劍術", "資源/稱號/流派/白刃流派/疾風劍術", {
        "斬鋼閃": (17, 27), "踏前斬": (28, 37), "風之障壁": (38, 49), "狂風絕息斬": (50, None)}),
    ("名偵探", "資源/稱號/技巧類/名偵探", {"偵探智慧": (3, 5)}),
]
KEEP = ["name", "level", "price", "ref", "branch", "prerequisite", "produces", "action", "cost",
        "range", "area", "target", "duration"]
LABELS = ["動作", "能耗", "消耗", "射程", "範圍", "目標", "持續", "描述", "效果", "價格",
          "前提", "特殊", "研發", "被動效果", "被動", "啞穴", "睡穴", "麻穴"]

total_filled = 0
for fname, source, items in FILES:
    new = json.load(io.open(os.path.join(ROOT, "data/title", f"title_{fname}.json"), encoding="utf-8"))
    old = json.load(io.open(os.path.join(ROOT, "work/rules-research/_skillfix_s4/backup", f"title_{fname}.json"), encoding="utf-8"))
    blocks = R.parse_blocks(source)
    new_items = [it for s in new["sections"] if s["kind"] == "skills" for it in s["items"]]
    old_items = [it for s in old["sections"] if s["kind"] == "skills" for it in s["items"]]
    old_map = {it["name"]: it for it in old_items}
    filled_items = 0
    missing = 0
    for name, (a, b) in items.items():
        it = next(x for x in new_items if x["name"] == name)
        oit = old_map[name]
        for k in KEEP:
            if it.get(k) != oit.get(k):
                print(f"!! {fname}/{name}: key {k} changed: {oit.get(k)!r} -> {it.get(k)!r}")
        if oit.get("text") in (None, "") and oit.get("effect") in (None, ""):
            filled_items += 1
            if it.get("text") in (None, "") and it.get("effect") in (None, ""):
                missing += 1
                print(f"!! still empty: {fname}/{name}")
        # coverage check
        joined = "\n".join(v for k, v in it.items() if isinstance(v, str) and k in
                           ("text", "effect", "note", "action", "cost", "range", "area", "target", "duration"))
        for i in range(a, b if b is not None else len(blocks)):
            raw = blocks[i][2].strip()
            label = None
            for lab in LABELS:
                if raw.startswith(lab + "：") or raw.startswith(lab + ":"):
                    label = lab
                    break
            if label in ("動作", "能耗", "消耗", "射程", "範圍", "目標", "持續", "描述", "效果"):
                body = raw[len(label) + 1:].strip()
                ok = body in joined
            elif label in ("前提", "特殊", "研發"):
                ok = raw in joined
            else:
                ok = raw in joined or (label is not None and raw in joined)
            if not ok:
                print(f"!! content missing {fname}/{name} block {i}: {raw[:60]!r}")
        print(f"{fname}/{name}: text={'Y' if it.get('text') else '-'} effect={'Y' if it.get('effect') else '-'} note={'Y' if it.get('note') else '-'}")
    # untouched items check
    for oit in old_items:
        if oit["name"] in items:
            continue
        it = next(x for x in new_items if x["name"] == oit["name"])
        if it != oit:
            print(f"!! untouched item changed: {fname}/{oit['name']}")
    print(f">>> {fname}: filled_items={filled_items} missing={missing}")
    total_filled += filled_items
print("TOTAL FILLED ITEMS:", total_filled)
