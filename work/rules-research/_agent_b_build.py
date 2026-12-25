# -*- coding: utf-8 -*-
"""Build the three branch/option title resources for Agent B.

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
TITLE_DIR = ROOT / "data" / "title"
SRC = {
    "舞者": ROOT / "md-v2" / "資源" / "稱號" / "技巧類" / "舞者.md",
    "術士": ROOT / "md-v2" / "資源" / "稱號" / "黑暗類" / "術士.md",
    "聖騎士": ROOT / "md-v2" / "資源" / "稱號" / "光明類" / "聖騎士.md",
}


def read_lines(path):
    return path.read_text(encoding="utf-8").splitlines()


def norm(s):
    s = s.strip()
    s = re.sub(r"^[#>\s]+", "", s)
    s = re.sub(r"^\*+", "", s)
    s = re.sub(r"\*+$", "", s)
    return s.strip()


def strip_md(s):
    s = norm(s)
    return s


def join_text(parts, sep="\n\n"):
    out = []
    for p in parts:
        p = strip_md(p)
        if p and not re.fullmatch(r"[=\-—_·．.\s]+", p):
            out.append(p)
    return sep.join(out)


def between(lines, start1, end1, sep="\n\n"):
    """1-based inclusive line range -> text."""
    return join_text(lines[start1 - 1:end1], sep)


def drop_prefix(text, prefix):
    if text and text.startswith(prefix):
        return text[len(prefix):].lstrip()
    return text


def find_anchor(lines, cursor, anchors):
    """Find an ordered list of exact (markdown-stripped) anchor lines."""
    return find_anchor_span(lines, cursor, anchors)[1]


def find_anchor_span(lines, cursor, anchors):
    """Return (first_anchor_idx, last_anchor_idx) for an ordered anchor list."""
    first = None
    for a in anchors:
        found = None
        for i in range(cursor, len(lines)):
            if norm(lines[i]) == a:
                found = i
                break
        if found is None:
            raise ValueError(f"anchor not found: {a!r} from cursor {cursor}")
        if first is None:
            first = found
        cursor = found + 1
    return first, cursor - 1


def extract_range_after(lines, heading_idx, stop_prefixes=()):
    """Collect text after a heading until the next markdown heading / stop prefix."""
    out = []
    for raw in lines[heading_idx + 1:]:
        s = raw.strip()
        if s.startswith("#"):
            break
        if any(s.startswith(p) for p in stop_prefixes):
            break
        out.append(raw)
    return join_text(out, "\n")


LABELS = {
    "價格": "price",
    "動作": "action",
    "能耗": "cost",
    "射程": "range",
    "目標": "target",
    "範圍": "area",
    "持續": "duration",
    "描述": "text",
    "效果": "effect",
    "需要": "prerequisite",
    "加成": "benefit",
    "威力值": "power",
    "法力消耗": "cost",
    "花費": "cost",
    "法術成分": "components",
    "成分": "components",
    "成份": "components",
    "專業": "profession",
    "施法時間": "action",
    "施展時間": "action",
    "花費時間": "action",
    "距離": "range",
    "持續時間": "duration",
    "關鍵字": "keywords",
    "關鍵詞": "keywords",
    "材料": "material",
    "特殊": "special",
    "對抗": "opposition",
    "專有": "exclusive",
    "前提": "prerequisite",
}
LABEL_NAMES = sorted(LABELS, key=len, reverse=True)
LABEL_RE = re.compile(r"^(" + "|".join(map(re.escape, LABEL_NAMES)) + r")\s*[：:]\s*(.*)$")

EXTRA_FIELDS = [
    ("power", "威力值"),
    ("profession", "專業"),
    ("components", "法術成分"),
    ("keywords", "關鍵字"),
    ("material", "材料"),
    ("special", "特殊"),
    ("opposition", "對抗"),
    ("exclusive", "專有"),
]


NARRATIVE_FIELDS = {"text", "effect"}


def parse_skill(lines, start, end):
    """Parse one skill slice. start is the line after its title, end exclusive."""
    fields = {}
    order = []
    current = None
    awaiting_value = False
    for raw in lines[start:end]:
        s = raw.strip()
        if not s:
            if current in NARRATIVE_FIELDS and fields.get(current) and fields[current][-1] != "":
                fields[current].append("")
            continue
        # A label can itself be a markdown heading (e.g. "### 法力消耗").
        if s.startswith("#"):
            heading_label = norm(s)
            if heading_label in LABELS:
                s = heading_label
            else:
                # Section headings (e.g. next level/family) carry no skill content.
                continue
        m = LABEL_RE.match(s)
        if not m and s in LABELS:
            m = (s, s, "")
        if m:
            label = m.group(1) if hasattr(m, "group") else m[1]
            value = m.group(2) if hasattr(m, "group") else m[2]
            key = LABELS[label]
            if key == "price":
                continue
            if key not in fields:
                fields[key] = []
                order.append(key)
            current = key
            awaiting_value = (value == "")
            fields[key].append(value)
            continue
        if current in NARRATIVE_FIELDS:
            fields[current].append(s)
        elif awaiting_value:
            fields[current][-1] = (fields[current][-1] + s).strip()
            awaiting_value = False
        else:
            # Unlabelled prose after a metadata line is the rules body.
            current = "effect"
            fields.setdefault(current, [])
            order.append(current)
            fields[current].append(s)

    def get(key):
        vals = fields.get(key)
        if not vals:
            return None
        text = "\n".join(vals)
        text = re.sub(r"\n{3,}", "\n\n", text).strip()
        return text or None

    result = {k: get(k) for k in [
        "price", "action", "cost", "range", "area", "target", "duration",
        "text", "effect", "prerequisite", "benefit", "power", "profession",
        "components", "keywords", "material", "special", "opposition", "exclusive",
    ]}
    # Source occasionally prints "效果：無" and then continues in an unlabelled
    # body paragraph. Keep the body as the effect, not a leading "無".
    ef = result.get("effect")
    if ef and "\n" in ef:
        first, rest = ef.split("\n", 1)
        if first.strip() in ("無", "有") and rest.strip():
            ef = rest.lstrip()
            result["effect"] = ef
    return result


def assemble_note(result, include_prereq=True):
    bits = []
    for key, label in EXTRA_FIELDS:
        if result.get(key):
            bits.append(f"{label}：{result[key]}")
    if include_prereq and result.get("prerequisite"):
        bits.append(f"需要：{result['prerequisite']}")
    if result.get("benefit"):
        bits.append(f"加成：{result['benefit']}")
    return "\n".join(bits) if bits else None


def parse_skill_items(lines, metas, include_prereq=True):
    """Metas: name, level, price, branch, ref, [anchors]."""
    title_idxs = []
    starts = []
    cursor = 0
    for m in metas:
        anchors = m.get("anchors") or [m["name"]]
        first, last = find_anchor_span(lines, cursor, anchors)
        title_idxs.append(first)
        starts.append(last + 1)
        cursor = last + 1

    items = []
    for i, m in enumerate(metas):
        end = title_idxs[i + 1] if i + 1 < len(starts) else len(lines)
        r = parse_skill(lines, starts[i], end)
        name = m["name"]
        # 靈魂石's source line places the whole effect after "持續：整輪 ".
        if name == "靈魂石":
            body = None
            for raw in lines[starts[i]:end]:
                s = raw.strip()
                if s.startswith("持續：整輪 "):
                    body = s.split("持續：整輪 ", 1)[1]
                    break
            if body:
                r["duration"] = "整輪"
                r["effect"] = body
        entry = {
            "name": name,
            "level": m["level"],
            "price": m["price"],
            "branch": m["branch"],
            "prerequisite": r.get("prerequisite"),
            "action": r.get("action"),
            "cost": r.get("cost"),
            "range": r.get("range"),
            "area": r.get("area"),
            "target": r.get("target"),
            "duration": r.get("duration"),
            "text": r.get("text"),
            "effect": r.get("effect"),
            "note": assemble_note(r, include_prereq=include_prereq),
            "ref": m["ref"],
        }
        items.append(entry)
    return items


def build_dancer():
    lines = read_lines(SRC["舞者"])
    source = "資源/稱號/技巧類/舞者"
    summary = drop_prefix(between(lines, 6, 14, "\n\n"), "描述：")
    fullpage = drop_prefix(between(lines, 16, 17, "\n\n"), "特殊：")

    feat_specs = [
        ("羅襪生塵", "D", "雙特性", "p16、p21"),
        ("北方有佳人", "D", "無", "p16、p22"),
        ("絕世而獨立", "C", "雙特性", "p24、p35"),
        ("一顧傾人城", "B", "無", "p37、p43"),
        ("再顧傾人國", "B", "無", "p37、p44"),
    ]
    features = []
    cursor = 0
    for name, level, rank, ref in feat_specs:
        idx = find_anchor(lines, cursor, [name])
        cursor = idx + 1
        features.append({
            "name": name, "level": level, "rank": rank,
            "text": extract_range_after(lines, idx),
            "ref": ref,
        })

    levels = [
        {
            "level": "D", "label": "D 級", "price": "D+1000", "pool": "無",
            "trees": ["D級舞者技能樹"],
            "traits": [{"name": "羅襪生塵", "rank": "雙特性"},
                       {"name": "北方有佳人", "rank": "無"}],
            "special": "無能量池，額外獲得1個特性。",
            "text": drop_prefix(between(lines, 24, 25), "描述："), "branch": None,
        },
        {
            "level": "C", "label": "C 級", "price": "C+2000", "pool": None,
            "trees": ["C級舞者技能樹"],
            "traits": [{"name": "絕世而獨立", "rank": "雙特性"}],
            "special": None,
            "text": drop_prefix(between(lines, 38, 46), "描述："), "branch": None,
        },
        {
            "level": "B", "label": "B 級", "price": "B+4000", "pool": None,
            "trees": ["B級舞者技能樹"],
            "traits": [{"name": "一顧傾人城", "rank": "無"},
                       {"name": "再顧傾人國", "rank": "無"}],
            "special": None,
            "text": between(lines, 56, 58), "branch": None,
        },
    ]

    common_meta = [
        dict(name="舞的基礎", level="D", price="D+500", branch="通用技能樹", ref="p46–p50"),
        dict(name="完美旋轉", level="C", price="C+1000", branch="通用技能樹", ref="p52–p61"),
    ]
    blade_meta = [
        ("弗裏茨科之舞", "D", "D+1000", "p63–p74"),
        ("幻影之舞", "D", "D+1000", "p75–p85"),
        ("小甜甜圓周", "D", "D+500", "p86–p97"),
        ("希尼亞迴旋", "D", "D+500", "p98–p108"),
        ("黃昏獵人", "C", "C+1000", "p110–p120"),
        ("螺旋衝擊", "C", "C+1000", "p121–p132"),
        ("迷霧之舞", "C", "C+2000", "p133–p143"),
        ("九天之舞", "B", "B+4000", "p145–p159"),
        ("傲慢狂風", "B", "B+2000", "p160–p171"),
        ("璀璨星光", "B", "B+2000", "p172–p184"),
    ]
    spirit_meta = [
        ("絕望針", "D", "D+500", "p186–p196"),
        ("鬼魂尖叫", "D", "D+500", "p197–p207"),
        ("靈魂之風", "D", "D+500", "p208–p218"),
        ("陰暗之魂", "C", "C+1000", "p220–p233"),
        ("幽靈之爪", "C", "C+1000", "p234–p247"),
        ("科茲污點", "C", "C+1000", "p248–p257"),
        ("詛咒人偶", "C", "C+1000", "p258–p267"),
        ("靈魂之門", "B", "B+4000", "p269–p282"),
        ("閃電之爪", "B", "B+2000", "p283–p293"),
        ("靈魂之紙", "B", "B+2000", "p294–p308"),
        ("束縛之爪", "B", "B+2000", "p309–p323"),
        ("復仇之手", "B", "B+4000", "p324–p335"),
    ]
    all_meta = (
        common_meta
        + [dict(name=n, level=lv, price=pr, branch="刀鋒舞者", ref=rf) for n, lv, pr, rf in blade_meta]
        + [dict(name=n, level=lv, price=pr, branch="魔靈舞者", ref=rf) for n, lv, pr, rf in spirit_meta]
    )
    all_items = parse_skill_items(lines, all_meta)
    common_items = [it for it in all_items if it["branch"] == "通用技能樹"]
    blade_items = [it for it in all_items if it["branch"] == "刀鋒舞者"]
    spirit_items = [it for it in all_items if it["branch"] == "魔靈舞者"]

    # The second 描述 label on 科茲污點 is the actual rules text. Put it in effect.
    for it in spirit_items:
        if it["name"] == "科茲污點" and it.get("text"):
            marker = "對目標進行一次近戰白刃攻擊檢定"
            if marker in it["text"]:
                flavor, rules = it["text"].split(marker, 1)
                it["text"] = flavor.strip() or None
                it["effect"] = (marker + rules).strip()

    def skill_item_by_name(items, name):
        return next(it for it in items if it["name"] == name)

    # Attachments: generated entities. Text is drawn from the corresponding skill.
    curse = skill_item_by_name(spirit_items, "詛咒人偶")
    door = skill_item_by_name(spirit_items, "靈魂之門")
    ghost_text = ""
    if door.get("effect"):
        # extract the sentences that describe 女鬼
        m = re.search(r"你每回合行動開始時都會有一隻女鬼.*", door["effect"], re.S)
        if m:
            ghost_text = m.group(0)
    attachments = [
        {"name": "人偶", "relation": "生成", "text": curse.get("effect") or "", "ref": "p266–p267"},
        {"name": "女鬼", "relation": "生成", "text": ghost_text, "ref": "p280–p282"},
        {"name": "地獄之門", "relation": "生成",
         "text": "在你正前方召喚一座體積6的地獄之門，這扇門在當前回合便會發揮效果，你每回合行動開始時都會有一隻女鬼出現在門中，女鬼每輪擁有一個移動動作和標準動作，但只能用來進行移動和攻擊，女鬼在你回合結束後行動。",
         "ref": "p269、p278、p280"},
    ]

    data = {
        "schema": "uhtrpg-resource/1",
        "id": "title_舞者",
        "type": "稱號",
        "name": "舞者",
        "source": source,
        "essence": "魔幻本質",
        "prerequisite": None,
        "oncePrice": None,
        "summary": summary,
        "sections": [
            {"kind": "prose", "title": "全頁特殊規則", "text": fullpage},
            {
                "kind": "matrix",
                "title": "路線→技能樹開啓矩陣",
                "headers": ["路線", "通用技能樹", "專屬技能樹", "互斥"],
                "rows": [
                    ["刀鋒舞者", "D、C", "刀鋒舞者 D／C／B", "與魔靈舞者互斥，2 選 1，選定後不可更改"],
                    ["魔靈舞者", "D、C", "魔靈舞者 D／C／B", "與刀鋒舞者互斥，2 選 1，選定後不可更改"],
                ],
            },
            {"kind": "levels", "title": "主體等級", "rows": levels},
            {"kind": "features", "title": "特性詳述", "items": features},
            {"kind": "skills", "title": "通用技能樹", "branch": "通用技能樹", "items": common_items},
            {"kind": "skills", "title": "刀鋒舞者技能樹", "branch": "刀鋒舞者", "items": blade_items},
            {"kind": "skills", "title": "魔靈舞者技能樹", "branch": "魔靈舞者", "items": spirit_items},
            {"kind": "attachments", "title": "附屬", "items": attachments},
        ],
    }
    return data


def build_warlock():
    lines = read_lines(SRC["術士"])
    source = "資源/稱號/黑暗類/術士"
    summary = between(lines, 5, 5)
    page_rules = "暗影能量\n\n" + between(lines, 9, 9) + "\n\n靈魂碎片\n\n" + between(lines, 13, 13)
    summon_rules = "召喚限制\n\n" + between(lines, 90, 90) + "\n\n躲閃\n\n" + between(lines, 94, 94)
    rule = between(lines, 17, 17)

    feat_specs = [
        ("C", "痛苦天賦", "痛苦系", "p12"),
        ("C", "惡魔天賦", "惡魔系", "p13"),
        ("C", "毀滅天賦", "毀滅系", "p14"),
        ("B", "痛苦天賦", "痛苦系", "p17"),
        ("B", "惡魔天賦", "惡魔系", "p18"),
        ("B", "毀滅天賦", "毀滅系", "p19"),
        ("A", "痛苦天賦", "痛苦系", "p22"),
        ("A", "惡魔天賦", "惡魔系", "p23"),
        ("A", "毀滅天賦", "毀滅系", "p24"),
        ("AA", "痛苦天賦", "痛苦系", "p27"),
        ("AA", "惡魔天賦", "惡魔系", "p28"),
        ("AA", "毀滅天賦", "毀滅系", "p29"),
    ]
    features = []
    cursor = 0
    feat_text = {}
    for level, name, branch, ref in feat_specs:
        idx = find_anchor(lines, cursor, [name])
        cursor = idx + 1
        text = extract_range_after(lines, idx)
        feat_text[(level, branch)] = text
        features.append({"name": name, "level": level, "rank": "無", "text": text, "ref": ref})

    levels = [
        {"level": "D", "label": "D 級", "price": "D+1000", "pool": None,
         "trees": ["D級術士技能樹"], "traits": [], "special": None,
         "text": between(lines, 17, 20), "branch": None},
    ]
    level_info = [
        ("C", "C 級", "C+2000", "C級術士技能樹", 24, "p10–p14"),
        ("B", "B 級", "B+4000", "B級術士技能樹", 40, "p15–p19"),
        ("A", "A 級", "A+8000", "A級術士技能樹", 56, "p20–p24"),
        ("AA", "AA 級", "AA+12000", None, 72, "p25–p29"),
    ]
    for level, label, price, tree, text_line, _ref in level_info:
        levels.append({
            "level": level, "label": label, "price": price, "pool": None,
            "trees": [tree] if tree else [], "traits": [], "special": None,
            "text": between(lines, text_line, text_line), "branch": None,
        })
        for branch, fname in (("痛苦系", "痛苦天賦"), ("惡魔系", "惡魔天賦"), ("毀滅系", "毀滅天賦")):
            levels.append({
                "level": level, "label": f"{level} 級・{branch}", "price": None, "pool": None,
                "trees": [], "traits": [{"name": fname, "rank": "無"}], "special": None,
                "text": None, "branch": branch,
            })

    common_meta = [
        ("暗影防護結界", "D", "D+500", "p249–p257"),
        ("魔息術", "D", "D+500", "p258–p267"),
        ("偵測潛行", "D", "D+500", "p268–p276"),
        ("吸取靈魂", "D", "D+500", "p277–p285"),
        ("生命分流", "D", "D+500", "p286–p300"),
        ("製造生命石", "C", "C+1000", "p302–p310"),
        ("惡魔之力", "B", "B+2000", "p312–p314"),
        ("惡魔之血", "A", "A+4000", "p316–p322"),
        ("惡魔之魂", "AA", "A+6000", "p324–p334"),
    ]
    pain_meta = [
        ("恐懼術", "D", "D+500", "p337–p345"),
        ("虛弱詛咒", "D", "D+500", "p346–p355"),
        ("腐蝕術", "C", "C+1000", "p357–p366"),
        ("吸取生命", "C", "C+1000", "p367–p375"),
        ("吸取魔力", "C", "C+1000", "p376–p384"),
        ("語言詛咒", "C", "C+1000", "p385–p393"),
        ("元素詛咒", "C", "C+1000", "p394–p402"),
        ("痛苦詛咒", "B", "B+3000", "p404–p412"),
        ("恐懼嚎叫", "B", "B+3000", "p413–p421"),
        ("死亡纏繞", "B", "B+3000", "p422–p431"),
        ("痛苦無邊", "B", "B+3000", "p432–p440"),
        ("鬼影纏身", "A", "A+5000", "p442–p450"),
        ("腐蝕之種", "A", "A+5000", "p451–p459"),
        ("厄運詛咒", "A", "A+5000", "p460–p467"),
    ]
    demon_meta = [
        ("生命通道", "D", "D+500", "p470–p481"),
        ("製作法術石", "D", "D+500", "p482–p491"),
        ("製造火焰石", "D", "D+500", "p492–p501"),
        ("惡魔韌性", "D", "D+500", "p502–p510"),
        ("召喚儀式", "C", "C+1000", "p512–p522"),
        ("邪甲術", "C", "C+1000", "p523–p532"),
        ("魔甲術", "C", "C+1000", "p533–p541"),
        ("靈魂石", "C", "C+1000", "p542–p549"),
        ("邪能活力", "B", "B+3000", "p551–p560"),
        ("魔石大師", "B", "B+3000", "p561–p568"),
        ("惡魔法陣：召喚", "B", "B+3000", "p569–p577"),
        ("惡魔法陣：傳送", "B", "B+3000", "p578–p587"),
        ("黑暗契約", "B", "B+3000", "p588–p596"),
        ("放逐術", "B", "B+3000", "p597–p605"),
        ("靈魂連接", "A", "A+5000", "p607–p616"),
        ("奴役惡魔", "A", "A+5000", "p617–p624"),
        ("特殊契約：惡魔契約", "A", "A+5000", "p625–p626"),
    ]
    destro_meta = [
        ("暗影箭", "D", "D+500", "p629–p637"),
        ("虛空防護", "D", "D+500", "p638–p644"),
        ("灼熱之痛", "D", "D+500", "p645–p655"),
        ("獻祭", "C", "C+1000", "p657–p666"),
        ("燃盡", "C", "C+1000", "p667–p676"),
        ("暗影灼燒", "C", "C+1000", "p677–p685"),
        ("火焰之雨", "C", "C+1000", "p686–p697"),
        ("點燃", "B", "B+3000", "p699–p707"),
        ("暗影烈焰", "B", "B+3000", "p708–p716"),
        ("靈魂榨取", "B", "B+3000", "p717–p719"),
        ("靈魂之火", "A", "A+5000", "p721–p731"),
        ("混亂箭", "A", "A+5000", "p732–p740"),
        ("地獄烈焰", "A", "A+5000", "p741–p749"),
        ("暗影之怒", "A", "A+5000", "p750–p758"),
    ]

    def mk_meta(items, branch):
        out = []
        for name, level, price, ref in items:
            d = dict(name=name, level=level, price=price, branch=branch, ref=ref)
            if name == "惡魔法陣：召喚":
                d["anchors"] = ["惡魔法陣", "召喚"]
            elif name == "惡魔法陣：傳送":
                d["anchors"] = ["惡魔法陣", "傳送"]
            elif name == "特殊契約：惡魔契約":
                d["anchors"] = ["特殊契約", "惡魔契約"]
            out.append(d)
        return out

    all_meta = (
        mk_meta(common_meta, "共通")
        + mk_meta(pain_meta, "痛苦系")
        + mk_meta(demon_meta, "惡魔系")
        + mk_meta(destro_meta, "毀滅系")
    )
    all_items = parse_skill_items(lines, all_meta)
    common_items = [it for it in all_items if it["branch"] == "共通"]
    pain_items = [it for it in all_items if it["branch"] == "痛苦系"]
    demon_items = [it for it in all_items if it["branch"] == "惡魔系"]
    destro_items = [it for it in all_items if it["branch"] == "毀滅系"]

    # Keep the in-skill headings that are actual rule text (the parser treats
    # markdown headings as section boundaries by default).
    for it in common_items:
        if it["name"] == "惡魔之血" and it.get("effect"):
            it["effect"] = it["effect"].replace(
                "解放血脈蘊藏的力量", "同時，你獲得了惡魔變身的能力\n\n解放血脈蘊藏的力量", 1
            ).replace(
                "人物的基礎陸地移動速度", "惡魔獵手\n\n人物的基礎陸地移動速度", 1
            )
        if it["name"] == "惡魔之魂" and it.get("effect"):
            it["effect"] = it["effect"].replace(
                "可以召喚來自惡魔強大的武器", "惡魔獵手\n\n可以召喚來自惡魔強大的武器", 1
            ).replace(
                "分類：刀 傷害類型", "艾辛諾斯雙刃 (\n\n專業：彎刀\n\n分類：刀 傷害類型", 1
            )

    # Attachment blocks: summon rulebook stats/skills for each demon.
    def clean_block(start1, end1):
        out = []
        i = start1 - 1
        while i < end1:
            s = strip_md(lines[i])
            i += 1
            if not s:
                continue
            if s in ("法力消耗", "花費時間") and i < end1:
                nxt = strip_md(lines[i])
                if nxt and re.fullmatch(r"[0-9]+|整輪動作|標準動作|迅捷動作|反射動作|移動動作", nxt):
                    s = f"{s}：{nxt}"
                    i += 1
            out.append(s)
        return "\n".join(out)

    attachments = [
        {"name": "小鬼", "relation": "生成", "text": clean_block(97, 156), "ref": "p34–p71"},
        {"name": "虛空行者", "relation": "生成", "text": clean_block(158, 233), "ref": "p72–p115"},
        {"name": "魅魔", "relation": "生成", "text": clean_block(235, 316), "ref": "p116–p160"},
        {"name": "地獄犬", "relation": "生成", "text": clean_block(318, 386), "ref": "p161–p206"},
        {"name": "地獄火", "relation": "生成", "text": clean_block(388, 418), "ref": "p207–p223"},
        {"name": "惡魔守衛", "relation": "生成", "text": clean_block(420, 456), "ref": "p224–p246"},
        {"name": "惡魔之鞭", "relation": "裝備", "text": clean_block(308, 315), "ref": "p156–p160"},
        {"name": "狂戰之斧「培爾賽爾」", "relation": "裝備", "text": clean_block(445, 446), "ref": "p241–p242"},
        {"name": "盔甲", "relation": "裝備", "text": clean_block(448, 449), "ref": "p243–p244"},
    ]

    options = []
    for branch, dprefix, fname, option_name in [
        ("痛苦系", "痛苦天賦", "痛苦天賦", "痛苦系"),
        ("惡魔系", "惡魔天賦", "惡魔天賦", "惡魔系"),
        ("毀滅系", "毀滅天賦", "毀滅天賦", "毀滅系"),
    ]:
        benefits = {"D": "獲得該天賦中的一個 D 級法術。"}
        for lv in ("C", "B", "A", "AA"):
            benefits[lv] = feat_text[(lv, branch)]
        options.append({"id": branch, "name": option_name, "benefits": benefits})

    data = {
        "schema": "uhtrpg-resource/1",
        "id": "title_術士",
        "type": "稱號",
        "name": "術士",
        "source": source,
        "essence": None,
        "prerequisite": None,
        "oncePrice": None,
        "summary": summary,
        "sections": [
            {"kind": "prose", "title": "暗影能量與靈魂碎片", "text": page_rules},
            {"kind": "prose", "title": "術士召喚惡魔", "text": summon_rules},
            {"kind": "levels", "title": "主體等級", "rows": levels},
            {"kind": "features", "title": "特性詳述", "items": features},
            {"kind": "options", "title": "天賦選擇", "choose": 1,
             "note": "D 級時於痛苦系、惡魔系、毀滅系中選定一系，選定後不可更改；三系法術僅顯示所選分支（全部＝自由預覽）。",
             "rule": rule, "allowMulti": False, "options": options},
            {"kind": "skills", "title": "通用法術", "branch": "共通", "items": common_items},
            {"kind": "skills", "title": "痛苦系法術", "branch": "痛苦系", "items": pain_items},
            {"kind": "skills", "title": "惡魔系法術", "branch": "惡魔系", "items": demon_items},
            {"kind": "skills", "title": "毀滅系法術", "branch": "毀滅系", "items": destro_items},
            {"kind": "attachments", "title": "召喚惡魔與裝備", "items": attachments},
        ],
    }
    return data


def build_paladin():
    lines = read_lines(SRC["聖騎士"])
    source = "資源/稱號/光明類/聖騎士"
    summary = between(lines, 5, 13, "\n")

    feat_specs = [
        ("D", "皇冠雄獅", "p27"),
        ("D", "薔薇十字", "p28"),
        ("D", "白銀之手", "p29"),
        ("C", "神聖之盾", "p35"),
        ("C", "聖療術", "p37"),
        ("C", "祝福之刃", "p39"),
        ("C", "定罪", "p40"),
        ("B", "熾熱防禦者", "p45"),
        ("B", "啓發", "p47"),
        ("B", "辯護", "p49"),
        ("B", "定罪", "p50"),
        ("A", "神聖壁壘", "p55"),
        ("A", "神寵之手", "p57"),
        ("A", "征伐", "p59"),
        ("A", "定罪", "p60"),
        ("AA", "鋼猛之韌", "p65"),
        ("AA", "神佑精神", "p67"),
        ("AA", "戰爭藝術", "p69"),
        ("AA", "定罪", "p71"),
    ]
    features = []
    cursor = 0
    for level, name, ref in feat_specs:
        idx = find_anchor(lines, cursor, [name])
        cursor = idx + 1
        text = extract_range_after(lines, idx, stop_prefixes=("玩家獲得", "擁有聖騎士稱號的人物"))
        features.append({"name": name, "level": level, "rank": "無", "text": text, "ref": ref})

    # Common rows carry cost/tree and the shared 定罪; branch rows carry the
    # path-specific ability for that level (only when a real branch feature exists).
    level_specs = [
        ("D", "D 級", "D+1000", [33, 47], [], [
            ("皇冠雄獅", "皇冠雄獅"), ("薔薇十字", "薔薇十字"), ("白銀之手", "白銀之手")]),
        ("C", "C 級", "C+2000", [51, 80], [{"name": "定罪", "rank": "無"}], [
            ("皇冠雄獅", "神聖之盾"), ("薔薇十字", "聖療術"), ("白銀之手", "祝福之刃")]),
        ("B", "B 級", "B+4000", [84, 113], [{"name": "定罪", "rank": "無"}], [
            ("皇冠雄獅", "熾熱防禦者"), ("薔薇十字", "啓發"), ("白銀之手", "辯護")]),
        ("A", "A 級", "A+8000", [117, 146], [{"name": "定罪", "rank": "無"}], [
            ("皇冠雄獅", "神聖壁壘"), ("薔薇十字", "神寵之手"), ("白銀之手", "征伐")]),
        ("AA", "AA 級", "AA+12000", [150, 179], [{"name": "定罪", "rank": "無"}], [
            ("皇冠雄獅", "鋼猛之韌"), ("薔薇十字", "神佑精神"), ("白銀之手", "戰爭藝術")]),
    ]
    levels = []
    for level, label, price, text_lines, common_traits, branches in level_specs:
        levels.append({
            "level": level, "label": label, "price": price, "pool": None,
            "trees": [], "traits": common_traits, "special": None,
            "text": join_text([lines[n - 1] for n in text_lines]), "branch": None,
        })
        for branch, fname in branches:
            levels.append({
                "level": level, "label": f"{label}・{branch}", "price": None, "pool": None,
                "trees": [], "traits": [{"name": fname, "rank": "無"}], "special": None,
                "text": None, "branch": branch,
            })

    matrix = {
        "kind": "matrix",
        "title": "騎士道路線矩陣",
        "headers": ["騎士道", "D 能力", "C 能力", "B 能力", "A 能力", "AA 能力", "優勢技能樹", "劣勢技能樹"],
        "rows": [
            ["皇冠雄獅", "皇冠雄獅", "神聖之盾＋定罪", "熾熱防禦者＋定罪", "神聖壁壘＋定罪", "鋼猛之韌＋定罪", "守護", "祝福"],
            ["薔薇十字", "薔薇十字", "聖療術＋定罪", "啓發＋定罪", "神寵之手＋定罪", "神佑精神＋定罪", "祝福", "狂熱"],
            ["白銀之手", "白銀之手", "祝福之刃＋定罪", "辯護＋定罪", "征伐＋定罪", "戰爭藝術＋定罪", "狂熱", "守護"],
        ],
    }

    common_meta = [
        ("神恩", "D", "D+500", "p82–p84"),
        ("聖潔意志", "D", "D+500", "p85–p86"),
        ("清算", "B", "B+2000", "p88–p89"),
        ("復仇", "A", "A+6000", "p91–p92"),
        ("信仰守護", "A", "A+6000", "p93–p94"),
        ("神之恩寵", "AA", "A+8000", "p96–p97"),
    ]
    guard_meta = [
        ("崇高犧牲", "C", "DD+1000", "p100–p103"),
        ("神聖護甲", "C", "DD+1000", "p104–p107"),
        ("守護者祝福", "C", "DD+1000", "p108–p111"),
        ("盾牌格擋", "C", "DD+1000", "p112–p115"),
        ("盾牌壁壘", "B", "CC+2000", "p117–p120"),
        ("神聖護衛者", "B", "CC+2000", "p121–p124"),
        ("聖光守護", "B", "CC+2000", "p125–p128"),
        ("守護者之盾", "A", "BB+4000", "p130–p133"),
        ("捨命護衛", "A", "BB+4000", "p134–p137"),
        ("最終壁壘", "AA", "A+10000", "p139–p142"),
    ]
    bless_meta = [
        ("聖愈之風", "C", "DD+1000", "p145–p148"),
        ("榮譽祝福", "C", "DD+1000", "p149–p152"),
        ("神恩眷顧", "C", "DD+1000", "p153–p156"),
        ("神聖光芒", "C", "DD+1000", "p157–p160"),
        ("天籟之音", "B", "CC+2000", "p162–p165"),
        ("拯救之手", "B", "CC+2000", "p166–p169"),
        ("光之復仇", "B", "CC+2000", "p170–p173"),
        ("生命源泉", "A", "BB+4000", "p175–p178"),
        ("天堂諧音", "A", "BB+4000", "p179–p182"),
        ("犧牲之手", "AA", "A+10000", "p184–p187"),
    ]
    zeal_meta = [
        ("十字軍福音", "C", "DD+1000", "p190–p193"),
        ("崩擊", "C", "DD+1000", "p194–p197"),
        ("閃耀之刃", "C", "DD+1000", "p198–p201"),
        ("狂熱之心", "C", "DD+1000", "p202–p205"),
        ("聖潔怒火", "B", "CC+2000", "p207–p210"),
        ("懺悔之眼", "B", "CC+2000", "p211–p214"),
        ("十字軍審判", "B", "CC+2000", "p215–p218"),
        ("神力澎湃", "A", "BB+4000", "p220–p223"),
        ("正義追擊", "A", "BB+4000", "p224–p227"),
        ("神聖風暴", "AA", "A+10000", "p229–p232"),
    ]

    def mk(items, branch):
        return [dict(name=n, level=lv, price=pr, branch=branch, ref=rf) for n, lv, pr, rf in items]

    all_meta = (
        mk(common_meta, "通用技能樹")
        + mk(guard_meta, "守護系")
        + mk(bless_meta, "祝福系")
        + mk(zeal_meta, "狂熱系")
    )
    all_items = parse_skill_items(lines, all_meta)
    common_items = [it for it in all_items if it["branch"] == "通用技能樹"]
    guard_items = [it for it in all_items if it["branch"] == "守護系"]
    bless_items = [it for it in all_items if it["branch"] == "祝福系"]
    zeal_items = [it for it in all_items if it["branch"] == "狂熱系"]

    data = {
        "schema": "uhtrpg-resource/1",
        "id": "title_聖騎士",
        "type": "稱號",
        "name": "聖騎士",
        "source": source,
        "essence": None,
        "prerequisite": None,
        "oncePrice": None,
        "summary": summary,
        "sections": [
            {"kind": "prose", "title": "虔誠", "text": between(lines, 17, 29)},
            {"kind": "prose", "title": "全頁限制", "text": between(lines, 46, 46)},
            {"kind": "levels", "title": "主體等級", "rows": levels},
            {"kind": "features", "title": "特性詳述", "items": features},
            matrix,
            {"kind": "prose", "title": "技能樹總則", "text": between(lines, 185, 190)},
            {"kind": "skills", "title": "通用技能樹", "branch": "通用技能樹", "items": common_items},
            {"kind": "skills", "title": "守護系技能樹", "branch": "守護系", "items": guard_items},
            {"kind": "skills", "title": "祝福系技能樹", "branch": "祝福系", "items": bless_items},
            {"kind": "skills", "title": "狂熱系技能樹", "branch": "狂熱系", "items": zeal_items},
        ],
    }
    return data


def main():
    builders = {"舞者": build_dancer, "術士": build_warlock, "聖騎士": build_paladin}
    for name, fn in builders.items():
        data = fn()
        out = TITLE_DIR / f"title_{name}.json"
        out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        secs = data["sections"]
        nlevels = sum(len(s.get("rows", [])) for s in secs if s["kind"] == "levels")
        nfeat = sum(len(s.get("items", [])) for s in secs if s["kind"] == "features")
        nskill = sum(len(s.get("items", [])) for s in secs if s["kind"] == "skills")
        print(f"wrote {out} levels={nlevels} features={nfeat} skills={nskill}")

    # quick internal consistency checks
    for name, fn in builders.items():
        d = fn()
        featmap = {(it["level"], it["name"]): it for s in d["sections"] if s["kind"] == "features" for it in s["items"]}
        for s in d["sections"]:
            if s["kind"] != "levels":
                continue
            for row in s["rows"]:
                for tr in row["traits"]:
                    if (row["level"], tr["name"]) not in featmap:
                        print(f"WARN {name}: missing feature for {row['level']} {tr['name']}")


if __name__ == "__main__":
    main()
