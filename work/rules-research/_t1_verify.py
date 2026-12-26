#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""T1 self-check: new features[].text == original parse_blocks reconstruction."""
import io, json, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, "build")
import rule_digest
import re

# import specs from _t1_patch without running its main body is awkward; re-declare minimal checks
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
TARGETS = [
    ("阿薩辛刺客", "C", "提升-堅定不移", [(28, "提升-堅定不移：")]),
    ("原力女巫_暗夜姐妹", "C", "提升 - 原力法師", [(30, "提升 - 原力法師：")]),
    ("原力女巫_暗夜姐妹", "B", "達索米爾鍊金術", [(36, "達索米爾祕儀：")]),
    ("戰場廚師", "A", "戰場廚師的行爲準則", [(39, "戰場廚師的行爲準則：")]),
    ("魔法殺手", "C", "提升-高速", [(23, "提升-高速：")]),
    ("魔法殺手", "B", "提升-高速", [(31, "提升-高速：")]),
    ("符咒師", "C", "分支訓練", [(22, "提升-分支訓練："), (23, None), (24, None), (25, None)]),
    ("符咒師", "B", "提升-分支訓練", [(31, "提升-分支訓練："), (32, None), (33, None), (34, None)]),
    ("老惡棍", "B", "蝴蝶刀掌握", [(33, "提升-蝴蝶刀掌握：")]),
    ("獵人", "D", "怪獸殺手", [(9, "怪獸殺手：")]),
    ("調律師", "C", "火雞與農場主 - 認知", [(18, "火雞與農場主 - 認知："), (19, None)]),
    ("調律師", "A", "MWI- 使用", [(47, "MWI- 使用（提升特性：薛定諤的貓 - 使用）：")] + [(i, None) for i in range(48, 54)]),
    ("狂戰士", "C", "提升――狂暴", [(22, "狂暴："), (23, None)]),
    ("魔法職人", "B", "蓋亞之子", [(31, "蓋亞之子：")]),
]
ok = 0
for title, level, name, paras in TARGETS:
    blocks = {no: t for no, _, t in rule_digest.parse_blocks(SOURCES[title])}
    parts = []
    for no, prefix in paras:
        t = blocks[no]
        if prefix:
            assert t.startswith(prefix), (title, no, t[:40])
            t = t[len(prefix):]
        parts.append(t)
    expected = ("\n\n" if title == "符咒師" else "\n").join(parts)
    data = json.load(open(f"data/title/title_{title}.json", encoding="utf-8"))
    hits = [f for sec in data["sections"] if sec.get("kind") == "features"
            for f in sec.get("items", []) if f.get("level") == level and f.get("name") == name]
    assert len(hits) == 1, (title, level, name, len(hits))
    actual = hits[0]["text"]
    same = actual == expected
    ok += same
    print(f"{'OK ' if same else 'FAIL'} {title} {level} {name} len={len(actual)} paras={[p[0] for p in paras]}")
    if not same:
        for i, (a, e) in enumerate(zip(actual, expected)):
            if a != e:
                print("  first diff at", i, repr(actual[i:i+30]), repr(expected[i:i+30]))
                break
        print("  lens", len(actual), len(expected))
print(f"TOTAL {ok}/{len(TARGETS)} OK")
