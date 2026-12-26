#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ANOMALY T1: fix misplaced features[].text (10 files) from original parse_blocks.

Usage: python work/rules-research/_t1_patch.py [--apply]
"""
import io, json, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, "build")
import rule_digest

APPLY = "--apply" in sys.argv

SOURCES = {
    "阿薩辛刺客": "資源/稱號/刺客類/阿薩辛刺客",
    "原力女巫_暗夜姐妹": "資源/稱號/施法類/原力女巫_暗夜姐妹",
    "戰場廚師": "資源/稱號/黑暗類/戰場廚師",
    "魔法殺手": "資源/稱號/刺客類/魔法殺手",
    "符咒師": "資源/稱號/技巧類/符咒師",
    "老惡棍": "資源/稱號/刺客類/老惡棍",
    "獵人": "資源/稱號/戰士類/獵人",
    "調律師": "資源/稱號/技巧類/調律師",
    "狂戰士": "資源/稱號/戰士類/狂戰士",
    "魔法職人": "資源/稱號/施法類/魔法職人",
}

def strip_prefix(text, prefix, pno):
    if not text.startswith(prefix):
        raise SystemExit(f"p{pno}: prefix mismatch: {prefix!r} vs {text[:60]!r}")
    return text[len(prefix):]

# (title, level, feature name, builder(blocks) -> list of paragraph texts)
SPECS = [
    ("阿薩辛刺客", "C", "提升-堅定不移",
     lambda b: [strip_prefix(b[28], "提升-堅定不移：", 28)]),
    ("原力女巫_暗夜姐妹", "C", "提升 - 原力法師",
     lambda b: [strip_prefix(b[30], "提升 - 原力法師：", 30)]),
    ("原力女巫_暗夜姐妹", "B", "達索米爾鍊金術",
     lambda b: [strip_prefix(b[36], "達索米爾祕儀：", 36)]),
    ("戰場廚師", "A", "戰場廚師的行爲準則",
     lambda b: [strip_prefix(b[39], "戰場廚師的行爲準則：", 39)]),
    ("魔法殺手", "C", "提升-高速",
     lambda b: [strip_prefix(b[23], "提升-高速：", 23)]),
    ("魔法殺手", "B", "提升-高速",
     lambda b: [strip_prefix(b[31], "提升-高速：", 31)]),
    ("符咒師", "C", "分支訓練",
     lambda b: [strip_prefix(b[22], "提升-分支訓練：", 22), b[23], b[24], b[25]]),
    ("符咒師", "B", "提升-分支訓練",
     lambda b: [strip_prefix(b[31], "提升-分支訓練：", 31), b[32], b[33], b[34]]),
    ("老惡棍", "B", "蝴蝶刀掌握",
     lambda b: [strip_prefix(b[33], "提升-蝴蝶刀掌握：", 33)]),
    ("獵人", "D", "怪獸殺手",
     lambda b: [strip_prefix(b[9], "怪獸殺手：", 9)]),
    ("調律師", "C", "火雞與農場主 - 認知",
     lambda b: [strip_prefix(b[18], "火雞與農場主 - 認知：", 18), b[19]]),
    ("調律師", "A", "MWI- 使用",
     lambda b: [strip_prefix(b[47], "MWI- 使用（提升特性：薛定諤的貓 - 使用）：", 47)]
               + [b[i] for i in range(48, 54)]),
    ("狂戰士", "C", "提升――狂暴",
     lambda b: [strip_prefix(b[22], "狂暴：", 22), b[23]]),
    ("魔法職人", "B", "蓋亞之子",
     lambda b: [strip_prefix(b[31], "蓋亞之子：", 31)]),
]

# 段間連接符：符咒師 D 級同名特性逐株列舉用 "\n\n"，C/B 沿用同檔同特性慣例；其餘沿用 "\n"
SEPS = {"符咒師": "\n\n"}

by_file = {}
for title, level, name, fn in SPECS:
    by_file.setdefault(title, []).append((level, name, fn))

for title, items in by_file.items():
    path = f"data/title/title_{title}.json"
    raw = open(path, "rb").read()
    txt = raw.decode("utf-8")
    nl = "\r\n" if "\r\n" in txt else "\n"
    data = json.loads(txt)
    blocks = {no: t for no, _, t in rule_digest.parse_blocks(SOURCES[title])}
    feats = []
    for sec in data.get("sections", []):
        if sec.get("kind") == "features":
            feats += sec.get("items", [])
    changed = 0
    for level, name, fn in items:
        hits = [f for f in feats if f.get("level") == level and f.get("name") == name]
        if len(hits) != 1:
            raise SystemExit(f"{title} {level} {name}: hits={len(hits)}")
        new_text = SEPS.get(title, "\n").join(fn(blocks))
        it = hits[0]
        old = it.get("text")
        print(f"[{title}] {level} {name}: {len(old)} -> {len(new_text)}")
        if old != new_text:
            print("   OLD:", repr(old[:80]))
            print("   NEW:", repr(new_text[:80]), "..." if len(new_text) > 80 else "")
            it["text"] = new_text
            changed += 1
    out = json.dumps(data, ensure_ascii=False, indent=2)
    if nl == "\r\n":
        out = out.replace("\n", "\r\n")
    if raw.endswith(b"\n"):
        out += nl
    out_b = out.encode("utf-8")
    if out_b == raw:
        print(f"== {title}: no change")
    elif APPLY:
        open(path, "wb").write(out_b)
        print(f"== {title}: WRITTEN ({changed} text fields changed)")
    else:
        print(f"== {title}: DRY-RUN would change {changed} field(s)")
