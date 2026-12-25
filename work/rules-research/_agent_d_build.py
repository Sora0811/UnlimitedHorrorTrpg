# -*- coding: utf-8 -*-
"""Build the three branch/option title resources for Agent D.

Sources of truth:
- data/SCHEMA.md (output format)
- md-v2/資源/稱號/... (complete player-facing text)
- work/experiment/v6/reg/title_*.md (structure, counts, refs, prices)
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = {
    "黑印騎士": ROOT / "md-v2" / "資源" / "稱號" / "黑暗類" / "黑印騎士.md",
    "狩魔獵人": ROOT / "md-v2" / "資源" / "稱號" / "施法類" / "狩魔獵人.md",
    "聖鬥士": ROOT / "md-v2" / "資源" / "稱號" / "光明類" / "聖鬥士.md",
}
SOURCE = {
    "黑印騎士": "資源/稱號/黑暗類/黑印騎士",
    "狩魔獵人": "資源/稱號/施法類/狩魔獵人",
    "聖鬥士": "資源/稱號/光明類/聖鬥士",
}


def read(key):
    return SRC[key].read_text(encoding="utf-8").splitlines()


def clean(s):
    s = s.strip()
    s = re.sub(r"^#+\s*", "", s)
    s = re.sub(r"^[>\s]+", "", s)
    s = re.sub(r"^\*\s+", "", s)
    return s.strip()


def is_heading(s):
    return s.lstrip().startswith("#")


def range_text(L, a, b, sep="\n\n"):
    """1-based inclusive line range -> text (headings/blanks skipped)."""
    parts = []
    for ln in L[a - 1:b]:
        if not ln.strip() or is_heading(ln):
            continue
        parts.append(clean(ln))
    return sep.join(parts)


def find_line(L, text, start=0):
    for i in range(start, len(L)):
        if clean(L[i]) == text:
            return i
    raise KeyError(text)


def find_heading(L, text, start=0):
    for i in range(start, len(L)):
        if is_heading(L[i]) and clean(L[i]) == text:
            return i
    raise KeyError(text)


def grab(L, anchor, start=0):
    """Return (block_lines, next_index) after the heading whose cleaned text == anchor."""
    i = find_heading(L, anchor, start)
    out = []
    j = i + 1
    while j < len(L) and not is_heading(L[j]):
        if L[j].strip():
            out.append(clean(L[j]))
        j += 1
    return out, j


LABEL_RE = re.compile(r"^(價格|前提|需要|能耗|加成|描述|效果|特殊|分類)：(.*)$")


def split_fields(block, meta_labels):
    """Label lines -> fields.  Body lines after a meta label stay body;
    body lines after a text label (描述/效果/特殊…) continue that field."""
    fields = {}
    body = []
    cur = None
    for ln in block:
        m = LABEL_RE.match(ln)
        if m:
            cur = m.group(1)
            fields[cur] = m.group(2).strip()
            if cur in meta_labels:
                cur = None
        elif cur:
            fields[cur] = (fields[cur] + "\n\n" + ln).strip()
        else:
            body.append(ln)
    return fields, "\n\n".join(body)


def base(d, extra_sections):
    return {
        "schema": "uhtrpg-resource/1",
        "id": "title_" + d,
        "type": "稱號",
        "name": d,
        "source": SOURCE[d],
        "essence": None,
        "prerequisite": None,
        "oncePrice": None,
        "summary": "",
        "sections": extra_sections,
    }


# --------------------------------------------------------------------------
# 黑印騎士
# --------------------------------------------------------------------------

def build_heiyin():
    L = read("黑印騎士")
    summary = range_text(L, 6, 7)

    levels = [
        {"level": "D", "label": "D 級", "price": "D+1000", "pool": None, "trees": [],
         "traits": [{"name": "墮界聖印", "rank": "正負特性"}, {"name": "死之風", "rank": "無"}],
         "special": None, "text": None, "branch": None, "ref": "p4"},
        {"level": "C", "label": "C 級", "price": "C+2000", "pool": None, "trees": [],
         "traits": [{"name": "魔魂召喚", "rank": "無"}, {"name": "戰術優勢", "rank": "無"}],
         "special": None, "text": None, "branch": None, "ref": "p14"},
        {"level": "B", "label": "B 級", "price": "B+4000", "pool": None, "trees": [],
         "traits": [{"name": "魔兵集團", "rank": "無"}, {"name": "軍團戰陣", "rank": "無"}],
         "special": None, "text": None, "branch": None, "ref": "p19"},
    ]

    features = [
        {"name": "墮界聖印", "level": "D", "rank": "正負特性", "text": range_text(L, 23, 23), "ref": "p12"},
        {"name": "死之風", "level": "D", "rank": "無", "text": range_text(L, 27, 27), "ref": "p13"},
        {"name": "魔魂召喚", "level": "C", "rank": "無", "text": range_text(L, 33, 34), "ref": "p15"},
        {"name": "戰術優勢", "level": "C", "rank": "無", "text": range_text(L, 38, 39), "ref": "p17–p18"},
        {"name": "魔兵集團", "level": "B", "rank": "無", "text": range_text(L, 45, 47), "ref": "p20–p22"},
        {"name": "軍團戰陣", "level": "B", "rank": "無", "text": range_text(L, 51, 51), "ref": "p23"},
    ]

    # 魔魂 通則 + 通用命令
    soul_rules = (
        range_text(L, 59, 59) + "\n\n通用命令\n\n"
        + range_text(L, 62, 62) + "\n\n"
        + "守護：" + range_text(L, 66, 66) + "\n\n"
        + "佈陣：" + range_text(L, 70, 70)
    )

    def soul(name, a, b, specials, ref):
        stat = range_text(L, a, b, sep="\n")
        parts = [stat, "特殊動作"]
        for title, line in specials:
            parts.append(title + "：" + range_text(L, line, line))
        return {"name": name, "relation": "生成", "text": "\n\n".join(parts), "ref": ref}

    souls = [
        soul("魔魂――罪惡", 73, 79, [("墮落", 85)], "p30–p39"),
        soul("魔魂――敵意", 88, 94, [("誓仇", 100)], "p40–p49"),
        soul("魔魂――褻瀆", 103, 109, [("毀滅", 115), ("災厄", 119)], "p50–p60"),
        soul("魔魂――瑕疵", 122, 128, [("玷污", 134)], "p61–p70"),
        soul("魔魂――傲慢", 137, 143, [("藐視", 149), ("狂傲", 153)], "p71–p81"),
        soul("魔魂――憎恨", 156, 162, [("泄憤", 168)], "p82–p91"),
    ]

    shenling_rules = (
        range_text(L, 172, 172) + "\n\n"
        + "軍力：" + range_text(L, 176, 176)
    )

    shenling_matrix = {
        "kind": "matrix",
        "title": "神翎強化（軍力／攻擊／防禦）",
        "headers": ["強化", "等級", "價格", "效果"],
        "rows": [
            ["軍力", "D", "D+1000", range_text(L, 180, 180)],
            ["軍力", "C", "C+2000", range_text(L, 184, 184)],
            ["軍力", "B", "B+4000", range_text(L, 188, 188)],
            ["攻擊", "無限級", "初始 200 分，每購買一次多 +200 分",
             "攻擊有無限等級，它的初始價格是 200 分，效果是令所有魔魂的攻擊 +2DP ，每購買一次多 +200 分，使所有魔魂的攻擊再 +2DP ，每因此效果獲得 +5DP ，可以額外獲得一個自動成功（特殊的，對於褻瀆而言是將爆炸時的範圍傷害提升 1 ）。"],
            ["防禦", "無限級", "初始 200 分，每購買一次多 +200 分",
             "防禦同樣有無限等級，它的初始價格也是 200 分，效果是令所有魔魂的防禦 +2 ，每購買一次多 +200 分，使所有魔魂的防禦再 +2 ，每因此效果獲得 +5 ，可以額外獲得一個自動成功。"],
        ],
    }

    xieli_rules = L[194].strip() + L[195].strip()
    futi_rules = range_text(L, 233, 233)

    def skill(name, level, price, branch, line, ref):
        return {
            "name": name, "level": level, "price": price, "branch": branch,
            "prerequisite": None, "action": None, "cost": None, "range": None,
            "area": None, "target": None, "duration": None,
            "text": None, "effect": range_text(L, line, line), "note": None, "ref": ref,
        }

    xieli = [
        skill("罪惡――屠戮", "一級", "D+1000", "協力技", 203, "p101–p102"),
        skill("敵意――針對", "一級", "D+1000", "協力技", 207, "p101、p103"),
        skill("褻瀆――血腥", "二級", "DD+2000", "協力技", 214, "p104–p105"),
        skill("瑕疵――印記", "二級", "DD+2000", "協力技", 218, "p104、p106"),
        skill("傲慢――厄運", "三級", "C+3000", "協力技", 225, "p107–p108"),
        skill("憎恨――兇暴", "三級", "C+3000", "協力技", 229, "p107、p109"),
    ]
    futi = [
        skill("罪惡――墮印", "一級", "D+1000", "附體技", 240, "p111–p112"),
        skill("敵意――連坐", "一級", "D+1000", "附體技", 244, "p111、p113"),
        skill("褻瀆――崩潰", "二級", "DD+2000", "附體技", 251, "p114–p115"),
        skill("瑕疵――擴散", "二級", "DD+2000", "附體技", 255, "p114、p116"),
        skill("傲慢――至尊", "三級", "C+3000", "附體技", 262, "p117–p118"),
        skill("憎恨――怒火", "三級", "C+3000", "附體技", 266, "p117、p119"),
    ]

    holy_parts = [range_text(L, 269, 272, sep="\n")]
    for title, line in (("加持武裝", 276), ("刀劍限定", 280), ("救贖之道", 284), ("基督教義", 288)):
        holy_parts.append(title + "：" + range_text(L, line, line))
    holy_parts.append(
        "武器提升：" + range_text(L, 292, 292) + "\n\n"
        + range_text(L, 294, 294) + "\n" + range_text(L, 295, 295)
    )
    for title, line in (("無視黑暗", 299), ("特殊材質", 303), ("神聖祝福", 307)):
        holy_parts.append(title + "：" + range_text(L, line, line))
    holy_sword = {"name": "聖咎之劍", "relation": "裝備", "text": "\n\n".join(holy_parts), "ref": "p120–p134"}

    sections = [
        {"kind": "prose", "title": "墮氣", "text": range_text(L, 13, 19)},
        {"kind": "levels", "title": "主體等級", "rows": levels},
        {"kind": "features", "title": "特性詳述", "items": features},
        {"kind": "prose", "title": "黑印騎士技能", "text": "神翎 / 魔魂 / 戰陣"},
        {"kind": "prose", "title": "魔魂", "text": soul_rules},
        {"kind": "attachments", "title": "魔魂", "items": souls},
        {"kind": "prose", "title": "神翎", "text": shenling_rules},
        shenling_matrix,
        {"kind": "prose", "title": "協力技", "text": xieli_rules},
        {"kind": "skills", "title": "協力技", "branch": "協力技", "items": xieli},
        {"kind": "prose", "title": "附體技", "text": futi_rules},
        {"kind": "skills", "title": "附體技", "branch": "附體技", "items": futi},
        {"kind": "attachments", "title": "聖咎之劍", "items": [holy_sword]},
    ]
    data = base("黑印騎士", sections)
    data["summary"] = summary
    data["notes"] = ["原文稱號名：Schwartz Ritter（黑印騎士）。"]
    return data


# --------------------------------------------------------------------------
# 狩魔獵人
# --------------------------------------------------------------------------

HUNTER_COMMON = [
    ("適應武器", "D", "D+500", "p45–p47"),
    ("武器全能", "C", "C+1000", "p49–p51"),
    ("駕馭武器", "B", "B+2000", "p53–p55"),
    ("完美表現", "A", "A+4000", "p57–p58"),
    ("武器奧義", "AA", "A+6000", "p60–p63"),
    ("魔力放出", "AA", "A+6000", "p64–p66"),
]

HUNTER_STYLES = [
    {
        "name": "詭術師",
        "intro": "極端強化移動能力的風格，能夠做出人類幾乎無法做到的三次元空間移動、瞬間急停轉向，多次折返等動作，以高速的瞬間移動來躲避敵人攻擊的風格。",
        "note": None,
        "high": False,
        "levels": [
            ("一級", ["神速", "飛檐走壁"], "p79–p81"),
            ("二級", ["空中漫步", "短程瞬移"], "p82–p84"),
            ("三級", ["空中襲擊", "超神速"], "p85–p87"),
        ],
    },
    {
        "name": "劍聖",
        "intro": "能夠發揮出冷兵器真正的力量，對任何武器都能夠隨心所欲的掌控，即使空手也能輕易擊退敵人。",
        "note": "（注：這裏提到的關鍵技能指白刃或肉搏，視你當前攻擊方式而定）",
        "high": False,
        "levels": [
            ("一級", ["急速連擊", "疾馳奔襲", "百萬強襲", "氣衝擊"], "p91–p95"),
            ("二級", ["大十字迴旋", "穿刺之刑", "火山爆發"], "p96–p99"),
            ("三級", ["瑪卡布之舞", "颶風", "完全衝擊"], "p100–p103"),
        ],
    },
    {
        "name": "槍神",
        "intro": "以無數的子彈將敵人阻擋在外的華麗風格，善於應付各種場面。",
        "note": "（注：弓和弩不能用於使用這套技能）",
        "high": False,
        "levels": [
            ("一級", ["狂野印記", "槍林彈雨", "蓄能射擊"], "p107–p110"),
            ("二級", ["多重鎖定", "弱點狙擊"], "p111–p113"),
            ("三級", ["火力十足"], "p114–p115"),
        ],
    },
    {
        "name": "皇家衛士",
        "intro": "通過防守不斷累積優勢，最後一口氣狂攻壓倒對手的風格。",
        "note": "（注：這裏提到的關鍵技能指白刃或肉搏，視你以什麼技能格擋而定）",
        "high": False,
        "levels": [
            ("一級", ["防守反擊"], "p119–p120"),
            ("二級", ["怒氣爆發"], "p121–p122"),
            ("三級", ["終極防禦"], "p123–p124"),
        ],
    },
    {
        "name": "水銀",
        "intro": "操控時間程度的能力，不是誰也能掌握的。",
        "note": None,
        "high": True,
        "levels": [
            ("一級", ["時間加速"], "p127–p128"),
            ("二級", ["時間緩滯"], "p129–p130"),
            ("三級", ["時間凍結"], "p131–p132"),
        ],
    },
    {
        "name": "幻影",
        "intro": "操控幻覺程度的能力，不是誰也能掌握的。",
        "note": None,
        "high": True,
        "levels": [
            ("一級", ["幻影劍召喚"], "p135–p136"),
            ("二級", ["幻影劍·烈風"], "p137–p138"),
            ("三級", ["幻影劍·急襲"], "p139–p140"),
        ],
    },
]
HUNTER_PRICE = {"一級": (15, 30), "二級": (30, 60), "三級": (45, 90)}


def build_hunter():
    L = read("狩魔獵人")
    summary = "\n".join(clean(L[i]) for i in range(4, 16))  # p2–p13

    levels = [
        {"level": "D", "label": "D 級", "price": "D+1000", "pool": "魔力池", "trees": [],
         "traits": [], "special": None, "text": range_text(L, 20, 21), "branch": None, "ref": "p14–p16"},
        {"level": "C", "label": "C 級", "price": "C+2000", "pool": None, "trees": [],
         "traits": [{"name": "心眼·真", "rank": "無"}, {"name": "心眼·僞", "rank": "無"}, {"name": "黑暗屠殺", "rank": "無"}],
         "special": None, "text": range_text(L, 25, 25), "branch": None, "ref": "p17–p19"},
        {"level": "B", "label": "B 級", "price": "B+4000", "pool": None, "trees": [],
         "traits": [{"name": "黑暗屠殺", "rank": "無"}],
         "special": None, "text": range_text(L, 33, 37), "branch": None, "ref": "p20–p27"},
        {"level": "A", "label": "A 級", "price": "A+8000", "pool": None, "trees": [],
         "traits": [{"name": "黑暗屠殺", "rank": "無"}],
         "special": None, "text": range_text(L, 45, 48), "branch": None, "ref": "p28–p34"},
        {"level": "AA", "label": "AA 級", "price": "AA+12000", "pool": None, "trees": [],
         "traits": [{"name": "黑暗屠殺", "rank": "無"}],
         "special": None, "text": range_text(L, 56, 59), "branch": None, "ref": "p35–p41"},
    ]

    eye = re.search(r"他獲得技能『心眼·真』和『心眼·僞』。", L[24]).group(0)
    features = [
        {"name": "心眼·真", "level": "C", "rank": "無", "text": eye, "ref": "p18"},
        {"name": "心眼·僞", "level": "C", "rank": "無", "text": eye, "ref": "p18"},
        {"name": "黑暗屠殺", "level": "C", "rank": "無", "text": range_text(L, 29, 29), "ref": "p18–p19"},
        {"name": "黑暗屠殺", "level": "B", "rank": "無", "text": range_text(L, 41, 41), "ref": "p26–p27"},
        {"name": "黑暗屠殺", "level": "A", "rank": "無", "text": range_text(L, 52, 52), "ref": "p33–p34"},
        {"name": "黑暗屠殺", "level": "AA", "rank": "無", "text": range_text(L, 63, 63), "ref": "p40–p41"},
    ]

    # 通用技能
    common_items = []
    for name, level, price, ref in HUNTER_COMMON:
        block, _ = grab(L, name)
        fields, body = split_fields(block, {"價格", "前提", "需要"})
        common_items.append({
            "name": name, "level": level, "price": price, "branch": "共通",
            "prerequisite": fields.get("前提"),
            "action": None, "cost": None, "range": None, "area": None, "target": None,
            "duration": None, "text": body, "effect": None, "note": None, "ref": ref,
        })

    style_rules = range_text(L, 111, 119)

    matrix_rows = []
    options = []
    style_sections = []
    style_names = {st["name"] for st in HUNTER_STYLES}
    for st in HUNTER_STYLES:
        benefits = {}
        level_lines = []
        items = []
        for level, moves, ref in st["levels"]:
            normal, high = HUNTER_PRICE[level]
            price = ("%dXP" % (high if st["high"] else normal))
            benefits[level] = "、".join(moves)
            level_lines.append("%s：%s" % (level, "、".join(moves)))
            for mv in moves:
                block, _ = grab(L, mv)
                # 下一個風格的風格名/導言在原文不是標題列，不能併入上一招
                cut = next((k for k, x in enumerate(block) if x in style_names), None)
                if cut is not None:
                    block = block[:cut]
                items.append({
                    "name": mv, "level": level, "price": price, "branch": st["name"],
                    "prerequisite": None, "action": None, "cost": None, "range": None,
                    "area": None, "target": None, "duration": None,
                    "text": "\n\n".join(block), "effect": None,
                    "note": "掌握風格%s後自動掌握本級所有招式；招式無獨立價格。" % level,
                    "ref": ref,
                })
        desc = st["intro"] + (("\n" + st["note"]) if st["note"] else "")
        price_text = ("加倍（一級 30XP／二級 60XP／三級 90XP）" if st["high"]
                      else "15XP × 目標等級（一級 15XP／二級 30XP／三級 45XP）")
        matrix_rows.append([
            st["name"], desc, "；".join(level_lines), price_text,
            "訓練等級 A 級" if st["high"] else "不受限制",
        ])
        options.append({"id": st["name"], "name": st["name"], "benefits": benefits})
        style_sections.append(
            {"kind": "skills", "title": "戰鬥風格技：%s" % st["name"], "branch": st["name"], "items": items}
        )

    matrix = {
        "kind": "matrix",
        "title": "戰鬥風格一覽",
        "headers": ["風格", "說明", "等級與招式", "價格", "前提"],
        "rows": matrix_rows,
    }
    options_sec = {
        "kind": "options",
        "title": "戰鬥風格選擇",
        "choose": 1,
        "note": "六種風格皆可學習並各自提升等級；同時只能開啓一個風格技，可通過一次 20 分鐘的短休息更換。此處為單選：選定＝預覽目前開啓的風格（未選＝全部預覽）。",
        "rule": "風格技本身沒有任何效果，但你只有在開啓相應的風格技時，才能使用該風格技所屬的風格招式。你同時只能開啓一個風格技，但可以通過一次 20 分鐘的短休息來更換你的風格技。",
        "allowMulti": False,
        "options": options,
    }

    sections = [
        {"kind": "levels", "title": "主體等級", "rows": levels},
        {"kind": "features", "title": "特性詳述", "items": features},
        {"kind": "skills", "title": "通用技能", "branch": "共通", "items": common_items},
        {"kind": "prose", "title": "戰鬥風格技", "text": style_rules},
        matrix,
        options_sec,
    ] + style_sections
    data = base("狩魔獵人", sections)
    data["summary"] = summary
    return data


# --------------------------------------------------------------------------
# 聖鬥士
# --------------------------------------------------------------------------

SD_TRAITS = [
    ("D", "小宇宙", "p5"), ("D", "聖鬥士之拳", "p6"),
    ("C", "小宇宙", "p17"), ("C", "音速拳", "p18"), ("C", "星座守護", "p19"),
    ("B", "小宇宙", "p21"), ("B", "超音速拳", "p22"), ("B", "星座守護", "p23"),
    ("A", "小宇宙", "p25"), ("A", "光速拳", "p26"), ("A", "星座守護", "p27"),
    ("S", "小宇宙", "p29"), ("S", "女神之拳", "p30"), ("S", "阿西娜之守護", "p31"),
    ("S", "第八感覺醒", "p32"),
]

SD_SKILLS = [
    ("C", "仙女座――絕對防禦", "C+1000", "p71–p77"),
    ("C", "白鳥座――鑽石星塵拳", "C+1000", "p78–p83"),
    ("C", "天馬座――天馬流星拳", "C+1000", "p84–p90"),
    ("C", "天龍座――廬山升龍霸", "C+1000", "p91–p95"),
    ("C", "鳳凰座――鳳翼天翔", "C+1000", "p96–p101"),
    ("B", "天鷹座――鷹爪閃光（鷲星閃光）", "B+2000", "p104–p109"),
    ("B", "蛇夫座――雷鳴鉤爪", "B+2000", "p110–p115"),
    ("B", "獵 犬座――讀心術", "B+2000", "p116–p129"),
    ("B", "蜥蜴座――雲石旋風拳", "B+2000", "p130–p134"),
    ("B", "烏鴉座――黑色翼箭", "B+2000", "p135–p139"),
    ("B", "巨犬座――巨山碎石", "B+2000", "p140–p144"),
    ("B", "天琴座――破壞小夜曲", "B+2000", "p145–p149"),
    ("A", "白羊座――水晶牆", "A+4000", "p151–p164"),
    ("A", "白羊座――星光滅絕", "A+4000", "p165–p172"),
    ("A", "金牛座――巨型號角", "A+4000", "p173–p178"),
    ("A", "雙子座――幻朧魔皇拳", "A+4000", "p179–p185"),
    ("A", "雙子座――銀河星爆", "A+4000", "p186–p191"),
    ("A", "巨蟹座――積屍氣冥界波", "A+4000", "p192"),
    ("A", "獅子座――閃電光速拳", "A+4000", "p193–p198"),
    ("A", "處女座――血池地獄", "A+4000", "p199–p204"),
    ("A", "處女座――天舞寶輪", "A+4000", "p205–p212"),
    ("A", "天龍座 \\ 天秤座――廬山百龍霸", "A+4000", "p213–p218"),
    ("A", "天蠍座――猩紅毒針", "A+4000", "p219–p227"),
    ("A", "射手座――黃金之箭", "A+4000", "p228–p233"),
    ("A", "摩羯座――聖劍", "A+4000", "p234–p240"),
    ("A", "水瓶座――曙光女神之寬恕", "A+4000", "p241–p246"),
    ("A", "雙魚座――魔宮玫瑰", "A+4000", "p247–p257"),
    ("A", "天馬座――天馬彗星拳", "A+4000", "p258–p262"),
    ("S", "阿西娜的嘆息 Athena-Exclamation", None, "p263–p266"),
]


def build_saint():
    L = read("聖鬥士")
    summary = range_text(L, 6, 6)

    levels = [
        {"level": "D", "label": "小宇宙覺醒", "price": "D+1000", "pool": "小宇宙", "trees": [],
         "traits": [{"name": "小宇宙", "rank": "無"}, {"name": "聖鬥士之拳", "rank": "無"}],
         "special": None, "text": None, "branch": None, "ref": "p4–p15"},
        {"level": "C", "label": "青銅聖鬥士", "price": "C+2000", "pool": None, "trees": [],
         "traits": [{"name": "小宇宙", "rank": "無"}, {"name": "音速拳", "rank": "無"}, {"name": "星座守護", "rank": "無"}],
         "special": None, "text": None, "branch": None, "ref": "p16–p19"},
        {"level": "B", "label": "白銀聖鬥士", "price": "B+4000", "pool": None, "trees": [],
         "traits": [{"name": "小宇宙", "rank": "無"}, {"name": "超音速拳", "rank": "無"}, {"name": "星座守護", "rank": "無"}],
         "special": None, "text": None, "branch": None, "ref": "p20–p23"},
        {"level": "A", "label": "黃金聖鬥士", "price": "A+8000", "pool": None, "trees": [],
         "traits": [{"name": "小宇宙", "rank": "無"}, {"name": "光速拳", "rank": "無"}, {"name": "星座守護", "rank": "無"}],
         "special": None, "text": None, "branch": None, "ref": "p24–p27"},
        {"level": "S", "label": "神鬥士", "price": "S+16000", "pool": None, "trees": [],
         "traits": [{"name": "小宇宙", "rank": "無"}, {"name": "女神之拳", "rank": "無"},
                    {"name": "阿西娜之守護", "rank": "無"}, {"name": "第八感覺醒", "rank": "無"}],
         "special": None, "text": None, "branch": None, "ref": "p28–p32"},
    ]

    features = []
    cursor = 0
    for level, name, ref in SD_TRAITS:
        block, cursor = grab(L, name, cursor)
        features.append({"name": name, "level": level, "rank": "無", "text": "\n\n".join(block), "ref": ref})

    xiaoyuzhou_rules = range_text(L, 23, 30)
    plugin_rules = range_text(L, 96, 98)

    # 聖衣附加插件
    plugins = []

    def plugin_from(a, b, name, ref):
        parts = range_text(L, a, b, sep="\n")
        plugins.append({"name": name, "relation": "裝備", "text": parts, "ref": ref})

    plugin_from(103, 105, "天龍座之盾", "p38–p40")
    plugins.append({
        "name": "仙女座之鎖鏈", "relation": "裝備", "ref": "p41–p43",
        "text": "價格：DD 級 +1000\n" + range_text(L, 108, 109, sep="\n"),
    })
    plugins.append({
        "name": "鳳凰座之復活", "relation": "裝備", "ref": "p44–p46",
        "text": "價格：DD 級 +1000\n" + range_text(L, 112, 113, sep="\n"),
    })
    plugin_from(116, 118, "天琴座之琴", "p47–p49")
    plugin_from(121, 123, "英仙座之盾", "p50–p52")
    plugin_from(126, 129, "烏鴉座羽翼", "p53–p56")

    scale_parts = [range_text(L, 132, 134, sep="\n")]
    for title, line in (("天秤座圓盾", 138), ("天秤座長槍", 142), ("天秤座之劍", 146),
                        ("天秤座之拐", 150), ("天秤座雙節棍", 154)):
        scale_parts.append(title + "：" + range_text(L, line, line))
    scale_parts.append(range_text(L, 155, 155))
    plugins.append({"name": "天秤座之六武器", "relation": "裝備", "text": "\n\n".join(scale_parts), "ref": "p57–p65"})

    plugin_from(158, 161, "射手座之黃金箭", "p66–p69")

    plugin_matrix = {
        "kind": "matrix",
        "title": "聖衣附加插件一覽（八選一）",
        "headers": ["插件", "價格", "需要", "互斥"],
        "rows": [
            ["天龍座之盾", "DD+1000", "C 級以上聖鬥士稱號 青銅基座戰甲以上", "只能購買一個（八選一）"],
            ["仙女座之鎖鏈", "DD 級 +1000", "C 級以上聖鬥士稱號 青銅基座戰甲以上", "只能購買一個（八選一）"],
            ["鳳凰座之復活", "DD 級 +1000", "C 級以上聖鬥士稱號 青銅基座戰甲以上", "只能購買一個（八選一）"],
            ["天琴座之琴", "CC+2000", "B 級以上聖鬥士稱號 白銀基座戰甲以上", "只能購買一個（八選一）"],
            ["英仙座之盾", "CC+2000", "B 級以上聖鬥士稱號 白銀基座戰甲以上", "只能購買一個（八選一）"],
            ["烏鴉座羽翼", "CC+2000", "B 級以上聖鬥士稱號 白銀基座戰甲以上", "只能購買一個（八選一）"],
            ["天秤座之六武器", "BB+4000", "A 級以上聖鬥士稱號 黃金基座戰甲以上", "只能購買一個（八選一）"],
            ["射手座之黃金箭", "BB+4000", "A 級以上聖鬥士稱號 黃金基座戰甲以上", "只能購買一個（八選一）"],
        ],
    }

    # 技能
    def skill_block(name):
        i = find_heading(L, name)
        block = []
        j = i + 1
        while j < len(L) and not is_heading(L[j]):
            if L[j].strip():
                block.append(clean(L[j]))
            j += 1
        return block

    def grab_single(anchor):
        block, _ = grab(L, anchor)
        return "\n\n".join(block)

    items_by_level = {"C": [], "B": [], "A": [], "S": []}
    for level, name, price, ref in SD_SKILLS:
        if name == "阿西娜的嘆息 Athena-Exclamation":
            fields, body = split_fields([clean(L[i]) for i in range(412, 416)], set())
            item = {
                "name": name, "level": level, "price": None, "branch": None,
                "prerequisite": None, "action": None, "cost": None, "range": None,
                "area": None, "target": None, "duration": None,
                "text": fields.get("描述"), "effect": fields.get("效果"),
                "note": "特殊：" + fields.get("特殊", ""), "ref": ref,
            }
        elif name == "天馬座――天馬彗星拳":
            fields, body = split_fields([clean(L[i]) for i in range(407, 411)], {"需要", "能耗", "加成"})
            item = {
                "name": name, "level": level, "price": price, "branch": None,
                "prerequisite": fields.get("需要"), "action": None, "cost": fields.get("能耗"),
                "range": None, "area": None, "target": None, "duration": None,
                "text": fields.get("描述"), "effect": fields.get("效果"),
                "note": ("加成：" + fields["加成"]) if fields.get("加成") else None, "ref": ref,
            }
        else:
            if name == "仙女座――絕對防禦":
                # 「加成」在此技能原文作次級標題「加值」，其下數值不另起欄位名
                block = [clean(L[i]) for i in range(167, 177)
                         if L[i].strip() and not is_heading(L[i])]
                k = block.index(clean(L[172]))
                block[k] = "加成：" + block[k]
            else:
                block = skill_block(name)
            fields, body = split_fields(block, {"前提", "需要", "能耗", "加成"})
            effect = fields.get("效果")
            if body and not effect:
                effect = body
            if name == "雙魚座――魔宮玫瑰":
                extra = ["魔宮玫瑰特性"]
                for t, line in (("超自然毒素", 395), ("劇毒玫瑰", 399), ("麻痹花粉", 403)):
                    extra.append(t + "：" + range_text(L, line, line))
                extra.append(clean(L[404]))  # 特殊：你可以製造魔宮玫瑰。
                effect = effect + "\n\n" + "\n\n".join(extra)
            if name == "天蠍座――猩紅毒針":
                effect = effect + "\n\n治癒：" + grab_single("治癒")
            note = ("加成：" + fields["加成"]) if fields.get("加成") else None
            item = {
                "name": name, "level": level, "price": price, "branch": None,
                "prerequisite": fields.get("前提") or fields.get("需要"),
                "action": None, "cost": fields.get("能耗"), "range": None, "area": None,
                "target": None, "duration": None,
                "text": fields.get("描述"), "effect": effect, "note": note, "ref": ref,
            }
        items_by_level[level].append(item)

    sections = [
        {"kind": "prose", "title": "全頁特殊規則", "text": range_text(L, 7, 7)},
        {"kind": "prose", "title": "小宇宙能量", "text": xiaoyuzhou_rules},
        {"kind": "levels", "title": "主體等級", "rows": levels},
        {"kind": "features", "title": "特性詳述", "items": features},
        {"kind": "prose", "title": "聖衣附加插件", "text": plugin_rules},
        plugin_matrix,
        {"kind": "attachments", "title": "聖衣附加插件", "items": plugins},
    ]
    for level, title in (("C", "C 級技能"), ("B", "B 級技能"), ("A", "A 級技能"), ("S", "S 級技能")):
        sections.append({"kind": "skills", "title": title, "branch": None, "items": items_by_level[level]})
    data = base("聖鬥士", sections)
    data["summary"] = summary
    return data


SUMMARY = {}


def main():
    builders = {"黑印騎士": build_heiyin, "狩魔獵人": build_hunter, "聖鬥士": build_saint}
    out_dir = ROOT / "data" / "title"
    for name, fn in builders.items():
        data = fn()
        path = out_dir / ("title_" + name + ".json")
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        nlev = sum(len(s["rows"]) for s in data["sections"] if s["kind"] == "levels")
        nfeat = sum(len(s["items"]) for s in data["sections"] if s["kind"] == "features")
        nskill = sum(len(s["items"]) for s in data["sections"] if s["kind"] == "skills")
        natt = sum(len(s["items"]) for s in data["sections"] if s["kind"] == "attachments")
        nopt = sum(len(s["options"]) for s in data["sections"] if s["kind"] == "options")
        print(name, "levels=%d features=%d skills=%d attachments=%d options=%d" % (nlev, nfeat, nskill, natt, nopt))


if __name__ == "__main__":
    main()
