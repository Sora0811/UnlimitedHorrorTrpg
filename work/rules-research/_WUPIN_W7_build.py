# -*- coding: utf-8 -*-
"""物品批次 W7（6 檔：防具 6 頁）builder。

原文權威：R.parse_blocks + R.parse_strays（防具頁為 flat HTML，無 <h>）；
md-v2 只用來辨認 item / ### 能力標題（頁內原文本就沒有 ## 標記），
item 清單逐頁明列以避免 md-v2 的誤判（漢服、魔滅之服 物品、盔甲防禦變爲、
套裝導言、附魔條目、米爾伍德子件等）。
玩家文字全部取自 parse_blocks / parse_strays。
"""
import io
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "build"))
import rule_digest as R  # noqa: E402

OUT = ROOT / "data" / "wupin"

CORE_KEYS = {"本質", "價格", "分類", "體積", "尺寸", "前提", "描述", "簡介", "介紹", "注"}

STAT_KEYS = {
    "需求", "前置",
    "盔甲基本屬性", "盔甲特殊屬性", "盔甲基本特性", "盔甲特殊特性", "盔甲基礎屬性",
    "盔甲屬性", "盔甲防禦", "盔甲防禦變爲",
    "盾牌屬性", "盾牌特殊屬性", "盾牌基本屬性",
    "武器基本屬性", "武器特殊屬性", "武器基礎屬性",
    "耗能", "能耗", "升級", "認主", "特殊材質", "體積調整",
    "特殊", "屬性", "技能", "效果",
}

FIELD_KEYS = CORE_KEYS | STAT_KEYS

# md-v2 把這些非能力行誤標成 ###：排除於能力名詞表（由 FIELD_KEYS 覆蓋的另外自動排除）。
NON_ABILITY = {"這種甲冑看起來完全不符合邏輯"}

# ---------------------------------------------------------------------------
# 頁面 / 流程（prose / item 依原文順序）
# ---------------------------------------------------------------------------

PAGES = [
    dict(
        id="wupin_防具_特異重甲", name="特異重甲", rel="防具/特異重甲",
        flow=[
            ("prose", "重裝甲", "重裝甲："),
            ("item", "白觸發之鎧"),
            ("item", "莫尼莎的兔子裝"),
            ("item", "鑽石馬鎧"),
            ("item", "附魔 - 飛行Ⅰ"),
            ("item", "附魔 - 飛行Ⅱ"),
            ("item", "附魔 - 適應"),
            ("item", "附魔 - 機動"),
            ("item", "附魔 - 沉穩"),
            ("item", "CMC-400動力裝甲"),
            ("item", "納米生化裝"),
            ("item", "賊刀?鎧"),
            ("item", "刀斧手的制服"),
            ("item", "標準鐵血護甲"),
            ("item", "戰鬥修女動力裝甲"),
            ("item", "星際陸戰軍動力盔甲"),
            ("item", "終結者動力鎧甲"),
        ],
        extra_abilities={"力量模式", "敏捷模式", "護盾模式", "隱形模式", "盔甲", "武器"},
    ),
    dict(
        id="wupin_防具_科技盾牌", name="科技盾牌", rel="防具/科技盾牌",
        flow=[
            ("prose", "盾牌", "盾牌："),
            ("item", "堅石盾"),
            ("item", "裝甲板"),
            ("item", "力場盾"),
            ("item", "單兵防禦護盾"),
        ],
    ),
    dict(
        id="wupin_防具_科技重甲", name="科技重甲", rel="防具/科技重甲",
        flow=[
            ("prose", "重裝甲", "重裝甲："),
            ("item", "鐵馬鎧"),
            ("item", "金馬鎧"),
            ("item", "宇航服"),
            ("item", "T1 型宇航服"),
            ("item", "戰鬥動力裝甲"),
            ("item", "能量動力裝甲"),
            ("item", "高科技動力裝甲"),
            ("item", "審判庭動力裝甲"),
            ("item", "戰地醫療動力盔甲"),
            ("item", "NBC 作戰動力盔甲"),
            ("item", "C-14 “穿透型”電磁衝鋒槍"),
            ("item", "聯邦對蟲防護動力裝甲"),
            ("item", "殘障人士外骨骼套裝"),
            ("item", "“北極星”超重型動力裝甲"),
            ("item", "GANTZ 高級戰鬥服"),
            ("item", "“守護神”重型動力裝甲"),
            ("item", "全包覆式動力外骨骼裝甲-Mark1"),
            ("item", "全包覆式動力外骨骼裝甲-Mark7"),
            ("item", "全包覆式動力外骨骼裝甲-Mark45"),
            ("item", "全包覆式動力外骨骼裝甲-Mark50"),
        ],
        extra_abilities={"龜蛇模式"},
    ),
    dict(
        id="wupin_防具_魔幻盾牌", name="魔幻盾牌", rel="防具/魔幻盾牌",
        flow=[
            ("prose", "盾牌", "盾牌："),
            ("item", "硝焰盾牌"),
            ("item", "騎士盾牌"),
            ("item", "巫師盾牌"),
            ("item", "波濤之盾"),
            ("item", "獅咬之盾"),
            ("item", "玄冥"),
            ("item", "咒縛者大盾"),
            ("item", "沉默敕令盾牌"),
            ("item", "先鋒之盾"),
            ("item", "光知將軍"),
            ("item", "龍咬之盾"),
            ("item", "米爾伍德盾牌"),
            ("item", "黑薔薇之棺"),
            ("item", "帕爾修斯之盾"),
            ("item", "哈維爾大盾"),
            ("item", "羊皮盾"),
            ("item", "紅獅盾"),
        ],
        extra_abilities={"盔甲", "武器"},
    ),
    dict(
        id="wupin_防具_魔幻輕甲", name="魔幻輕甲", rel="防具/魔幻輕甲",
        flow=[
            ("prose", "魔法鎧甲", "魔法鎧甲"),
            ("prose", "輕裝甲", "輕裝甲"),
            ("item", "學徒長袍"),
            ("item", "漢服"),
            ("item", "祕銀鎖子甲"),
            ("item", "放翁袍"),
            ("item", "變形法袍"),
            ("item", "護身道袍"),
            ("item", "軟蝟甲"),
            ("item", "碧水觳紋袍"),
            ("item", "青雲杳夢甲"),
            ("item", "詩歌鎖子甲"),
            ("item", "亞瓦騎士套裝"),
            ("item", "死寒鎖甲"),
            ("item", "秋葉鎖子甲"),
            ("item", "月銀盔甲"),
            ("item", "無神祭司胸衣"),
            ("item", "桃花華裳（出自 江湖 X ）"),
            ("item", "處女之泣"),
            ("item", "達肯的瑟斯甲"),
            ("item", "大法師之袍"),
            ("item", "魔滅之服 物品"),
            ("prose", "野蠻人套裝", "野蠻人套裝"),
            ("item", "野 蠻人盔甲"),
            ("item", "野蠻人頭盔"),
            ("prose", "維京勇士套裝", "維京勇士套裝"),
            ("item", "維京勇士盔甲"),
            ("item", "維京戰士頭盔"),
            ("prose", "屠魔衛士套裝", "屠魔衛士套裝"),
            ("item", "屠魔衛士盔甲"),
            ("item", "屠魔衛士頭盔"),
            ("item", "天國鎧甲"),
            ("item", "維克納之袍"),
            ("item", "泰瑞爾的力量"),
        ],
    ),
    dict(
        id="wupin_防具_魔幻重甲", name="魔幻重甲", rel="防具/魔幻重甲",
        flow=[
            ("prose", "魔法鎧甲", "魔法鎧甲"),
            ("prose", "重裝甲", "重裝甲："),
            ("item", "蒼麟鎖甲"),
            ("item", "金絲軟甲"),
            ("item", "鐵浮屠"),
            ("item", "龍皮甲"),
            ("item", "葬士黑衣"),
            ("item", "青銅板甲"),
            ("item", "沉默守衛戰甲"),
            ("item", "海德騎士盔甲"),
            ("item", "穿山甲外衣"),
            ("item", "石妖之鎧"),
            ("item", "黑天鵝鎧甲"),
            ("item", "無畏鎧甲"),
            ("item", "哈維爾盔甲"),
            ("prose", "基座戰甲", "基座戰甲"),
            ("item", "青銅基座戰甲"),
            ("item", "白銀基 座戰甲"),
            ("item", "黃金基座戰甲"),
            ("item", "皇冠荊棘戰甲"),
            ("prose", "強化法陣", "強化法陣"),
            ("item", "泰坦胸甲"),
            ("item", "巨龍鎧甲"),
            ("item", "狂戰士鎧甲"),
            ("item", "碎瑛甲"),
            ("item", "刻薄戰甲"),
            ("item", "不屈之牆"),
        ],
        extra_abilities={"盔甲", "武器"},
    ),
]


# ---------------------------------------------------------------------------
# 原文行 / md-v2
# ---------------------------------------------------------------------------

def nw(s):
    return re.sub(r"[\s\u3000]+", "", s or "")


def clean_val(text):
    text = (text or "").strip()
    text = re.sub(r"\s*=+\s*$", "", text).strip()
    return text


SEP_RE = re.compile(r"^[=\-—_·．.\s]+$")


def load_lines(rel):
    """R.parse_blocks + R.parse_strays（stray 視為錨段尾的續文，同 block）。
    CRLF 合併單空格；<br> 分行；純分隔線略去並記錄。"""
    blocks = R.parse_blocks("資源/物品/" + rel)
    strays = R.parse_strays("資源/物品/" + rel)
    by_anchor = {}
    for a, k, off, t in strays:
        by_anchor.setdefault(a, []).append(t)
    raw = []
    for no, off, t in blocks:
        raw.append((no, t))
        for st in by_anchor.pop(no, []):
            raw.append((no, st))
    for a in sorted(by_anchor):
        for st in by_anchor[a]:
            raw.append((a, st))
    lines = []
    dropped = []
    bindex = 0
    for pid, t in raw:
        bindex += 1
        t = t.replace("\r\n", " ").replace("\r", " ")
        t = re.sub(r"[ \t\u3000]+", " ", t)
        # 魔幻重甲 沉默守衛戰甲內附的米爾伍德騎士盔甲：原文本為 CRLF 分隔，補回行界
        t = t.replace("米爾伍德騎士盔甲 本質：", "米爾伍德騎士盔甲\n本質：")
        for ln in t.split("\n"):
            ln = ln.strip()
            ln = re.sub(r"\s*=+\s*$", "", ln).strip()
            if not ln:
                continue
            if SEP_RE.match(ln):
                dropped.append(dict(pid=pid, text=ln))
                continue
            lines.append(dict(bindex=bindex, pid=pid, text=ln, used=False, where=None))
    return lines, blocks, strays, dropped


def parse_md(rel):
    """回傳 (ability 名詞表, ability -> 內部欄位名集合)。"""
    t = io.open(ROOT / "md-v2" / "資源" / "物品" / (rel + ".md"), encoding="utf-8").read()
    names = set()
    nested = set()
    internal = {}
    cur = None
    for ln in t.splitlines():
        s = ln.rstrip()
        if not s.strip():
            continue
        if s.lstrip().startswith("#"):
            depth = len(s.lstrip()) - len(s.lstrip().lstrip("#"))
            if depth >= 3:
                cur = re.sub(r"^#+\s*", "", s.strip()).strip()
                if cur == "米爾伍德騎士盔甲 本質":
                    cur = "米爾伍德騎士盔甲"
                names.add(cur)
                internal.setdefault(cur, set())
                if depth >= 4:
                    nested.add(cur)
            else:
                cur = None
            continue
        if cur is None or s.strip() == "---":
            continue
        m = re.match(r"^([^：:]{1,40})\s*[:：]\s*(.*)$", s.strip())
        if m:
            k = m.group(1).strip()
            if k in FIELD_KEYS:
                internal[cur].add(k)
    # md-v2 把「米爾伍德騎士盔甲 + 本質」併成標題，原文其實是兩個欄位/標題行。
    internal.setdefault("米爾伍德騎士盔甲", set()).add("本質")
    names -= NON_ABILITY
    # #### 巢狀子件即使欄位名撞名（如 特殊材質）仍保留為能力；一般 ### 欄位則排除。
    names = {n for n in names if (n not in FIELD_KEYS or n in nested)}
    return names, internal, nested


def is_price_text(s):
    s = (s or "").strip()
    if not s or re.search(r"[：:]", s) or not re.search(r"[0-9０-９]", s):
        return False
    return bool(re.match(r"^[A-Za-zＡ-Ｚａ-ｚ\s＋+0-9０-９（）()分./*×xX-]+$", s))


def strip_price_wrap(s):
    s = (s or "").strip()
    if len(s) >= 2 and s[0] in "（(" and s[-1] in "）)":
        s = s[1:-1].strip()
    return s


def level_of_price(price):
    if not price:
        return None
    p = price.strip()
    if "無支線" in p:
        return "無支線"
    m = re.match(r"^[（(]?\s*([A-Za-zＡ-Ｚａ-ｚ]+)\s*[＋+]", p)
    if not m:
        return None
    trans = str.maketrans(
        "ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ",
        "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz",
    )
    return m.group(1).translate(trans).upper()


def join_pieces(pieces):
    if not pieces:
        return ""
    out = pieces[0][1]
    for i in range(1, len(pieces)):
        if pieces[i][0] == pieces[i - 1][0]:
            out += " " + pieces[i][1]
        else:
            out += "\n\n" + pieces[i][1]
    return out


def add_piece(pieces, block, text):
    text = clean_val(text)
    if text == "":
        return
    pieces.append((block, text))


def match_item_line(line, name):
    """回傳標題行剩餘（'' 或裸價格）或 None。"""
    s = line.strip()
    nn = nw(name)
    ns = nw(s)
    if not ns.startswith(nn):
        return None
    i = 0
    j = 0
    while i < len(s) and j < len(nn):
        if s[i].isspace():
            i += 1
            continue
        if s[i] == nn[j]:
            i += 1
            j += 1
        else:
            return None
    tail = s[i:].strip()
    tail = re.sub(r"^[：:]\s*", "", tail).strip()
    if tail == "":
        return ""
    if is_price_text(tail):
        return tail
    return None


def match_prose_head(line, title):
    """回傳 body 字串或 None；title 行本身是段落標題，body 為冒號後同段文字。"""
    s = line.strip()
    if nw(s) == nw(title):
        return ""
    if nw(s).startswith(nw(title) + "："):
        m = re.match(r"^([^：:]*)[：:]\s*(.*)$", s)
        if m:
            return m.group(2).strip()
    return None


def find_in(lines, cur, predicate, what):
    for i in range(cur, len(lines)):
        if predicate(lines[i]["text"]):
            return i
    raise RuntimeError("找不到 %s" % what)


# ---------------------------------------------------------------------------
# 組裝
# ---------------------------------------------------------------------------

def parse_item(name, lines, start, end, ability_names, internal, nested, exclude, heading_rest=""):
    item = dict(
        name=name, essence=None, price=None, category=None, size=None, level=None,
        stats=[], prerequisite=None, text="", abilities=[],
    )
    warnings = []
    lines[start]["used"] = True
    lines[start]["where"] = "item-heading:" + name

    j = start + 1
    if heading_rest:
        item["price"] = strip_price_wrap(heading_rest)
        lines[start]["where"] = "item-heading+price:" + name
    # 標題行後同 block 的裸價格（如 無畏鎧甲 / B+6000）→ price；其後的「價格：」同值視為重複。
    if j < end and lines[j]["bindex"] == lines[start]["bindex"] and is_price_text(lines[j]["text"]):
        item["price"] = strip_price_wrap(lines[j]["text"])
        lines[j]["used"] = True
        lines[j]["where"] = "item-heading-price:" + name
        j += 1

    text_pieces = []
    note_pieces = []
    prereq_pieces = []
    abilities = []
    cur_ab = None
    ability_names = ability_names - exclude

    def close_ab():
        nonlocal cur_ab
        if cur_ab is not None:
            abilities.append(cur_ab)
            cur_ab = None

    for idx in range(j, end):
        ln = lines[idx]
        text = ln["text"]
        b = ln["bindex"]
        # 同一 block 的續行（蜂雀模式：\nC+2000 / 升級：花費\nC+1000）
        m0 = re.match(r"^([^：:]{1,40})\s*[:：]\s*(.*)$", text)
        if (idx + 1 < end and lines[idx + 1]["bindex"] == b and m0
                and (m0.group(2).strip() == "" or m0.group(2).strip() == "花費")
                and is_price_text(lines[idx + 1]["text"])):
            text = text.rstrip() + " " + lines[idx + 1]["text"].strip()
            lines[idx + 1]["used"] = True
            lines[idx + 1]["where"] = "field-cont:" + name
            idx_end_skip = idx + 1
        else:
            idx_end_skip = idx
        m = re.match(r"^([^：:]{1,40})\s*[:：]\s*(.*)$", text)

        # 能力？
        if m and m.group(1).strip() in ability_names:
            close_ab()
            cur_ab = dict(name=m.group(1).strip(), pieces=[])
            if m.group(2).strip():
                add_piece(cur_ab["pieces"], b, m.group(2))
            lines[idx]["used"] = True
            lines[idx]["where"] = "ability:%s/%s" % (name, cur_ab["name"])
            continue
        if not m and text.strip() in ability_names:
            close_ab()
            cur_ab = dict(name=text.strip(), pieces=[])
            lines[idx]["used"] = True
            lines[idx]["where"] = "ability:%s/%s" % (name, cur_ab["name"])
            continue

        if m and m.group(1).strip() in FIELD_KEYS:
            k = m.group(1).strip()
            v = clean_val(m.group(2))
            keep_inside = False
            if cur_ab is not None:
                keep_inside = k in internal.get(cur_ab["name"], set())
                # 只有 #### 巢狀子件（以及「米爾伍德騎士盔甲」這個 ### 巢狀部件）
                # 的欄位算能力內文；一般 ### 能力後的 升級/耗能/盔甲防禦/介紹 等
                # 是物品層級欄位，須回到 stats / text。
                if cur_ab["name"] not in nested and cur_ab["name"] != "米爾伍德騎士盔甲":
                    keep_inside = keep_inside and k in ("屬性", "技能")
            if cur_ab is not None and not keep_inside:
                close_ab()
            if cur_ab is not None:
                add_piece(cur_ab["pieces"], b, (k + "：" + v) if v else (k + "："))
                lines[idx]["used"] = True
                lines[idx]["where"] = "ability:%s/%s" % (name, cur_ab["name"])
                continue
            if k == "本質":
                if item["essence"] is None:
                    item["essence"] = v
                elif v and v != item["essence"]:
                    item["stats"].append(dict(k=k, v=v))
                    warnings.append("%s: 重複本質 %s" % (name, v))
            elif k == "價格":
                if item["price"] is None:
                    item["price"] = strip_price_wrap(v)
                elif v and v != item["price"]:
                    warnings.append("%s: 價格重複且不同 %r (保留 %r)" % (name, v, item["price"]))
            elif k == "分類":
                if item["category"] is None:
                    item["category"] = v
                elif v and v != item["category"]:
                    item["stats"].append(dict(k=k, v=v))
                    warnings.append("%s: 分類重複 %s" % (name, v))
            elif k in ("體積", "尺寸"):
                if item["size"] is None:
                    item["size"] = v
                elif v and v != item["size"]:
                    item["stats"].append(dict(k=k, v=v))
                    warnings.append("%s: 體積重複 %s" % (name, v))
            elif k == "前提":
                if v:
                    add_piece(prereq_pieces, b, v)
            elif k in ("描述", "簡介", "介紹"):
                add_piece(text_pieces, b, v)
            elif k == "注":
                add_piece(note_pieces, b, v)
            else:
                item["stats"].append(dict(k=k, v=v))
            lines[idx]["used"] = True
            lines[idx]["where"] = "item:" + name
            continue

        # 無欄位名正文
        s = text.strip()
        # 「盔甲防禦變爲 16/16」原文無冒號（大法師之袍）
        mdef = re.match(r"^盔甲防禦變爲\s+([0-9０-９]+\s*/\s*[0-9０-９]+)$", s)
        if mdef:
            item["stats"].append(dict(k="盔甲防禦變爲", v=mdef.group(1).strip()))
            lines[idx]["used"] = True
            lines[idx]["where"] = "item:" + name
            continue
        if cur_ab is not None:
            add_piece(cur_ab["pieces"], b, s)
            where = "ability:%s/%s" % (name, cur_ab["name"])
        else:
            add_piece(text_pieces, b, s)
            where = "item:" + name
        lines[idx]["used"] = True
        lines[idx]["where"] = where

    close_ab()
    item["text"] = join_pieces(text_pieces)
    item["prerequisite"] = join_pieces(prereq_pieces) if prereq_pieces else None
    item["abilities"] = [
        dict(name=a["name"], text=join_pieces(a["pieces"])) for a in abilities
    ]
    item["level"] = level_of_price(item["price"])
    if note_pieces:
        item["note"] = join_pieces(note_pieces)
    return item, warnings


def build_prose(title, lines, start, end):
    lines[start]["used"] = True
    lines[start]["where"] = "prose-title:" + title
    pieces = []
    body = match_prose_head(lines[start]["text"], title)
    if body:
        add_piece(pieces, lines[start]["bindex"], body)
    for i in range(start + 1, end):
        add_piece(pieces, lines[i]["bindex"], lines[i]["text"])
        lines[i]["used"] = True
        lines[i]["where"] = "prose:" + title
    return dict(kind="prose", title=title, text=join_pieces(pieces))


def build_page(cfg):
    rel = cfg["rel"]
    lines, blocks, strays, dropped = load_lines(rel)
    md_names, internal, nested = parse_md(rel)
    # find segments
    segs = []
    cur = 0
    for entry in cfg["flow"]:
        if entry[0] == "prose":
            _, title, marker = entry
            idx = find_in(lines, cur, lambda t, m=marker: match_prose_head(t, title) is not None or
                          nw(t) == nw(m), "prose %s" % marker)
            segs.append(dict(kind="prose", title=title, start=idx))
        else:
            _, name = entry
            idx = None
            rest = None
            for k2 in range(cur, len(lines)):
                r2 = match_item_line(lines[k2]["text"], name)
                if r2 is not None:
                    idx, rest = k2, r2
                    break
            if idx is None:
                raise RuntimeError("找不到 item %s" % name)
            segs.append(dict(kind="item", name=name, start=idx, rest=rest))
        cur = idx + 1
    for i, s in enumerate(segs):
        s["end"] = segs[i + 1]["start"] if i + 1 < len(segs) else len(lines)

    sections = []
    current_items = None
    warnings = []
    for s in segs:
        if s["kind"] == "prose":
            sec = build_prose(s["title"], lines, s["start"], s["end"])
            if sec["text"].strip():
                sections.append(sec)
            current_items = None
        else:
            item, w = parse_item(
                s["name"], lines, s["start"], s["end"], set(md_names) | set(cfg.get("extra_abilities", set())),
                internal, nested,
                cfg.get("exclude_abilities", {}).get(s["name"], set()), s.get("rest") or "",
            )
            warnings.extend(w)
            if current_items is None:
                current_items = dict(kind="items", title=cfg["name"], items=[])
                sections.append(current_items)
            current_items["items"].append(item)

    doc = dict(
        schema="uhtrpg-resource/1", id=cfg["id"], type="物品", name=cfg["name"],
        source="資源/物品/" + rel, essence=None, prerequisite=None, oncePrice=None,
        summary="", sections=sections, notes=[],
    )
    meta = dict(
        blocks=len(blocks), strays=len(strays), lines=len(lines),
        dropped=dropped,
        uncovered=[dict(pid=ln["pid"], text=ln["text"][:60]) for ln in lines if not ln["used"]],
        warnings=warnings,
    )
    return doc, lines, blocks, strays, meta


# ---------------------------------------------------------------------------
# 檢查
# ---------------------------------------------------------------------------

PLAYER_RE = re.compile(r"§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄")


def iter_strings(obj, path=""):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from iter_strings(v, path + "/" + str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from iter_strings(v, path + "/[%d]" % i)


def iter_keys(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield k
            yield from iter_keys(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from iter_keys(v)


SKIP_REV_SUFFIX = ("/schema", "/id", "/type", "/source", "/kind", "/level", "/summary")
SKIP_REV_KEYS = {"schema", "id", "type", "source", "kind", "summary", "level", "notes", "oncePrice", "title"}


def rev_check(doc, blocks, strays):
    src = "".join(nw(t) for _, _, t in blocks) + "".join(nw(t) for _, _, _, t in strays)
    fails = []
    for path, s in iter_strings(doc):
        leaf = path.rsplit("/", 1)[-1]
        if path == "/name" or leaf in SKIP_REV_KEYS or any(path.endswith(x) for x in SKIP_REV_SUFFIX):
            continue
        if not s.strip():
            continue
        for seg in re.split(r"\n{2,}", s):
            if not seg.strip():
                continue
            # 回查只做「去空白後子串」；正常化輸出已去欄位前綴
            if nw(seg) not in src:
                fails.append((path, seg[:100]))
    # stats 的 k（原文欄位名）；結構 key 除外
    for path, s in iter_strings(doc):
        pass
    for sec in doc["sections"]:
        if sec["kind"] == "items":
            for it in sec["items"]:
                for st in it["stats"]:
                    if nw(st["k"]) not in src:
                        fails.append(("stat.k", st["k"]))
                for ab in it["abilities"]:
                    if nw(ab["name"]) not in src:
                        fails.append(("ability.name", ab["name"]))
    return fails


def stats_of(doc):
    items = [it for s in doc["sections"] if s["kind"] == "items" for it in s["items"]]
    return dict(
        items=len(items),
        prose=sum(1 for s in doc["sections"] if s["kind"] == "prose"),
        abilities=sum(len(it.get("abilities", [])) for it in items),
        stats=sum(len(it.get("stats", [])) for it in items),
    )


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    all_meta = []
    for cfg in PAGES:
        doc, lines, blocks, strays, meta = build_page(cfg)
        path = OUT / (cfg["id"] + ".json")
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2)
            f.write("\n")
        st = stats_of(doc)
        regex_hits = [(p, m.group(0)) for p, s in iter_strings(doc) for m in PLAYER_RE.finditer(s)]
        ref_keys = [k for k in iter_keys(doc) if k == "ref"]
        rev = rev_check(doc, blocks, strays)
        meta.update(st)
        meta["id"] = cfg["id"]
        meta["regex"] = regex_hits
        meta["ref"] = ref_keys
        meta["rev_fail"] = rev
        all_meta.append(meta)
        print("==", cfg["id"])
        print("   items=%d blocks=%d strays=%d lines=%d prose=%d abilities=%d stats=%d" % (
            st["items"], meta["blocks"], meta["strays"], meta["lines"], st["prose"],
            st["abilities"], st["stats"]))
        print("   uncovered=%d dropped=%d regex=%d ref=%d rev_fail=%d" % (
            len(meta["uncovered"]), len(meta["dropped"]), len(regex_hits), len(ref_keys), len(rev)))
        for x in meta["uncovered"][:12]:
            print("   UNCOVERED", x)
        for x in meta["dropped"][:6]:
            print("   DROPPED", x["pid"], x["text"][:40])
        for x in meta["warnings"][:12]:
            print("   WARN", x)
        for x in rev[:12]:
            print("   REV", x)
        for x in regex_hits[:10]:
            print("   REGEX", x)
    print("TOTAL files=%d items=%d prose=%d abilities=%d" % (
        len(all_meta), sum(m["items"] for m in all_meta),
        sum(m["prose"] for m in all_meta), sum(m["abilities"] for m in all_meta)))


if __name__ == "__main__":
    main()
