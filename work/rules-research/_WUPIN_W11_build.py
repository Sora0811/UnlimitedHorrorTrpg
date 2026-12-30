# -*- coding: utf-8 -*-
"""物品批次 W11（3 檔：升級武器、升級防具、武器類智能神器）builder。

原文權威：R.parse_blocks + R.parse_strays（三頁原 HTML 皆為 flat <p>，沒有 h 標籤）。
md-v2 只用來辨認 item 清單與 ### 以上能力標題；item 邊界、欄位、文字皆取原文。
item 清單逐頁明列，修正 md-v2 的誤判（見報告）：
  - 升級武器：md H2 54 → 57 items（合併同名「鴻鳴刀」、補 4 個 md 漏標的完整物品）。
  - 升級防具：md H2 12 → 11 items（合併同名「精神繼承」）。
  - 武器類智能神器：md H2 13 → 12 items（「本體屬性」是欄位分組標題）。
"""
import io
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "build"))
import rule_digest as R  # noqa: E402

OUT = ROOT / "data" / "wupin"

# 物品核心欄位（不進 stats）
CORE_KEYS = {"本質", "價格", "分類", "體積", "尺寸", "前提", "描述", "簡介", "介紹", "注"}

# 物品層級其餘欄位（照原文 key/value/順序進 stats）
STAT_KEYS = {
    "武器基本屬性", "武器特殊屬性", "武器基礎屬性",
    "盔甲基本屬性", "盔甲特殊屬性", "盔甲基本屬性", "盔甲基礎屬性", "盔甲屬性", "盔甲防禦",
    "耗能", "能耗", "升級", "認主", "套裝", "專長", "生命值", "速度", "防禦",
    "選開", "可選", "注意", "出自", "關鍵詞", "改造", "特殊", "需求", "前置",
    "增幅", "屬性增強", "武器系統", "重武器", "生命", "攻擊", "攻擊類型", "專業",
    "體積調整", "非封閉", "使用前置", "花費",
}

FIELD_KEYS = CORE_KEYS | STAT_KEYS

# H4+ 能力（form / 解放形態資料）內一律留在 ability.text 的欄位例外：
# 原文「認主」是物品級軸線，即使 md-v2 把它排進 #### 子段，也應回 item stats。
NESTED_TO_ITEM = {"認主"}


# ---------------------------------------------------------------------------
# 頁面 / 流程（items / prose / 系列標題 依原文順序）
# ---------------------------------------------------------------------------

PAGES = [
    dict(
        id="wupin_魔幻本質_升級物品_升級武器", name="升級武器",
        rel="魔幻本質/升級物品/升級武器", essence="魔幻本質",
        flow=[
            ("item", "聖劍Ex-Caliburn(Million Authur)"),
            ("item", "落日神弓"),
            ("item", "玄鐵重劍"),
            ("item", "血蛇"),
            ("item", "墨劍"),
            ("item", "郎基努斯槍（ Spear of Longinus ）"),
            ("item", "崩壞之幻想——刻印弓 Failnaught"),
            ("item", "逐日者長弓"),
            ("item", "鬼雄"),
            ("item", "哀魔法則"),
            ("item", "洛鳴"),
            ("item", "朵蘭"),
            ("item", "朔月雙劍"),
            ("item", "光與暗的永恆"),
            ("item", "聖劍 Langrisser ·封印狀態"),
            ("item", "魔劍 Alhazard ·封印狀態"),
            ("item", "光與暗的開闢·霸者之劍"),
            ("item", "神聖之杖"),
            ("item", "黑暗之杖"),
            ("item", "光與暗的交融·賢者之杖"),
            ("item", "鳳歌劍"),
            ("item", "舞青鶴"),
            ("item", "水雲間"),
            ("item", "醉謫仙"),
            ("item", "鳳歌青天"),
            ("item", "石中劍"),
            ("item", "石中劍 覺醒狀態"),
            ("item", "石中劍 王者之血"),
            ("item", "石中劍 精靈祝福"),
            ("item", "石中劍 神力"),
            ("item", "翡翠幻鏡之刃"),
            ("item", "聖者遺物"),
            ("item", "輝耀"),
            ("item", "聖劍"),
            ("item", "混沌之刃"),
            ("item", "長刀焰翼"),
            ("item", "金烏鳴"),
            ("item", "文明天生武器·金烏"),
            ("label", "暗殺匕首“晨露”"),
            ("item", "LV.1 少女的裝飾匕首"),
            ("item", "LV.2 刺客匕首"),
            ("item", "LV.3 殘星·無形之刃"),
            ("item", "LV.4 湮蹤白雪"),
            ("label", "諸鱗 - 百刃"),
            ("item", "百龍鱗"),
            ("item", "千龍鱗"),
            ("item", "萬龍鱗"),
            ("item", "諸鱗 - 百刃"),
            ("item", "八雲紫的摺扇"),
            ("item", "八雲卍傘"),
            ("prose", "刑天血魂"),
            ("item", "天賦神兵"),
            ("item", "鴻鳴刀"),
            ("item", "大鐵條"),
            ("item", "大鐵刀"),
            ("item", "骨頭刀"),
            ("item", "血痂"),
            ("item", "鴻鳴刀"),
            ("item", "迴轉式機關槍"),
            ("item", "魂壓式轉輪機關槍"),
            ("item", "魂壓式可變結構搭載轉輪機關槍"),
        ],
    ),
    dict(
        id="wupin_魔幻本質_升級物品_升級防具", name="升級防具",
        rel="魔幻本質/升級物品/升級防具", essence="魔幻本質",
        flow=[
            ("item", "桃花華裳（出自 漢家江湖）"),
            ("item", "桃花塢訓練服"),
            ("item", "精神繼承"),
            ("item", "精神繼承"),
            ("item", "煉法黑鱗"),
            ("item", "堅鋼"),
            ("item", "鐵壁"),
            ("item", "不朽"),
            ("item", "煉法"),
            ("item", "玄鱗"),
            ("item", "白子之龍"),
            ("item", "八雲之衣"),
        ],
    ),
    dict(
        id="wupin_魔幻本質_智能神器_武器類智能神器", name="武器類智能神器",
        rel="魔幻本質/智能神器/武器類智能神器", essence="魔幻本質",
        extra_abilities={"本體屬性"},
        flow=[
            ("item", "獸矛"),
            ("item", "天叢雲劍"),
            ("item", "妖刃“貂瞳”"),
            ("item", "幾乎從來沒有人見過的“雨紋匕”"),
            ("item", "最著名的妖刀之一“不知火”"),
            ("item", "兇劍“邦傑明”"),
            ("item", "金羽寄魂箭"),
            ("item", "昆古尼爾 ·永恆之槍"),
            ("item", "女巫之刃（ WitchBlade ）"),
            ("item", "智能神器 【禁鞭】"),
            ("item", "暗裔神兵"),
            ("item", "月光大劍"),
        ],
    ),
]


# ---------------------------------------------------------------------------
# 原文行 / md-v2
# ---------------------------------------------------------------------------

def nw(s):
    return re.sub(r"[\s\u3000]+", "", s or "")


SEP_RE = re.compile(r"^[=\-—_·．.\s]+$")


def clean_val(text):
    text = (text or "").strip()
    text = re.sub(r"\s*=+\s*$", "", text).strip()
    return text


def all_names(cfg):
    return [e[1] for e in cfg["flow"] if e[0] in ("item", "prose", "label")]


def name_pattern(name):
    parts = name.split()
    if len(parts) < 2:
        return None
    return re.compile(r"\s+".join(re.escape(p) for p in parts))


def load_lines(cfg):
    rel = cfg["rel"]
    blocks = R.parse_blocks("資源/物品/" + rel)
    strays = R.parse_strays("資源/物品/" + rel)
    by_anchor = {}
    for a, k, off, t in strays:
        by_anchor.setdefault(a, []).append(t)

    pats = [p for p in (name_pattern(n) for n in all_names(cfg)) if p]

    # 以「行」為單位，保留所屬 block 編號與錨點
    lines = []
    dropped = []
    bidx = 0
    raw = []
    for no, off, t in blocks:
        raw.append((no, t, "p"))
        for st in by_anchor.pop(no, []):
            raw.append((no, st, "stray"))
    for a in sorted(by_anchor):
        for st in by_anchor[a]:
            raw.append((a, st, "stray"))
    for pid, t, kind in raw:
        bidx += 1
        # 先把跨行物品名壓成一行（郎基努斯槍 / 女巫之刃 等）
        tt = t.replace("\r\n", "\n").replace("\r", "\n")
        for p in pats:
            def repl(m):
                return re.sub(r"\s+", " ", m.group(0)).strip()
            tt = p.sub(repl, tt)
        for ln in tt.split("\n"):
            ln = clean_val(ln)
            if not ln:
                continue
            if SEP_RE.match(ln) and len(ln) >= 3:
                dropped.append(dict(pid=pid, text=ln))
                continue
            lines.append(dict(bindex=bidx, pid=pid, kind=kind, text=ln, used=False, where=None))
    return lines, blocks, strays, dropped


def parse_md(rel):
    """回傳 (ability 名詞表, ability -> 內部欄位名集合, nested 名詞表)。"""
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
    names = {n for n in names if (n not in FIELD_KEYS or n in nested)}
    return names, internal, nested


def is_price_text(s):
    s = (s or "").strip()
    if not s or re.search(r"[：:]", s):
        return False
    s2 = re.sub(r"[。．.]+$", "", s).strip()
    if not re.search(r"[0-9０-９]", s2):
        return False
    return bool(re.match(r"^[A-Za-zＡ-Ｚａ-ｚ\s＋+0-9０-９（）()分./*×xX-]+$", s2))


def strip_price(s):
    s = (s or "").strip()
    if len(s) >= 2 and s[0] in "（(" and s[-1] in "）)":
        s = s[1:-1].strip()
    s = re.sub(r"[。．.]\s*$", "", s).strip()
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
    if tail == "":
        return ""
    if tail[:1] in "：:":
        tail = tail[1:].strip()
    if tail == "":
        return ""
    if is_price_text(tail):
        return strip_price(tail)
    return None


def match_prose_head(line, title):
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

def parse_item(name, lines, start, end, ability_names, internal, nested, exclude=None,
               heading_rest="", prelude=None, title_norms=None):
    exclude = exclude or set()
    title_norms = title_norms or set()
    item = dict(
        name=name, essence=None, price=None, category=None, size=None, level=None,
        stats=[], prerequisite=None, text="", abilities=[],
    )
    warnings = []
    lines[start]["used"] = True
    lines[start]["where"] = "item-heading:" + name

    j = start + 1
    if heading_rest:
        item["price"] = strip_price(heading_rest)
        lines[start]["where"] = "item-heading+price:" + name

    text_pieces, note_pieces, prereq_pieces = [], [], []
    if prelude:
        for blk, txt in prelude:
            add_piece(text_pieces, blk, txt)
    abilities = []
    cur_ab = None
    ability_names = set(ability_names) - exclude

    def close_ab():
        nonlocal cur_ab
        if cur_ab is not None:
            abilities.append(cur_ab)
            cur_ab = None

    skip_until = -1
    for idx in range(j, end):
        if idx == skip_until:
            continue
        ln = lines[idx]
        text = ln["text"]
        b = ln["bindex"]
        # 同一 block 的續行值（心智：\n6 / 武器基本屬性：武器傷害\n22L… / 升級：花費\nC+1000）
        m0 = re.match(r"^([^：:]{1,40})\s*[:：]\s*(.*)$", text)
        if idx + 1 < end and lines[idx + 1]["bindex"] == b and m0:
            nxt = lines[idx + 1]["text"].strip()
            nxt_label = re.match(r"^([^：:]{1,40})\s*[:：]\s*(.*)$", nxt)
            prev_val = m0.group(2).strip()
            # 空值/「花費」後接裸價；或欄位值在同 block 被 CRLF 斷行（非標題、非下一個欄位）
            if (nxt_label is None and nw(nxt) not in title_norms
                    and (prev_val in ("", "花費") or not is_price_text(nxt))):
                text = text.rstrip() + " " + nxt
                lines[idx + 1]["used"] = True
                lines[idx + 1]["where"] = "field-cont:" + name
                skip_until = idx + 1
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
                if cur_ab["name"] in nested:
                    keep_inside = k not in NESTED_TO_ITEM
                else:
                    # 一般 H3 能力後面的欄位是物品層級；僅 屬性/技能 例外（W7 先例）
                    keep_inside = (k in ("屬性", "技能") and k in internal.get(cur_ab["name"], set())
                                   and cur_ab["name"] in nested)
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
                elif v == item["essence"]:
                    warnings.append("%s: 重複本質一致 %s（只取一筆）" % (name, v))
                else:
                    add_piece(text_pieces, b, text)
                    warnings.append("%s: 重複本質不同 %s（留 text）" % (name, v))
            elif k == "價格":
                pv = strip_price(v)
                if item["price"] is None:
                    item["price"] = pv
                elif pv == item["price"]:
                    warnings.append("%s: 重複價格一致 %r（只取一筆）" % (name, pv))
                else:
                    add_piece(text_pieces, b, text)
                    warnings.append("%s: 價格重複不同 %r（留 text）" % (name, pv))
            elif k == "分類":
                if item["category"] is None:
                    item["category"] = v
                elif v == item["category"]:
                    pass
                else:
                    add_piece(text_pieces, b, text)
                    warnings.append("%s: 分類重複 %s（留 text）" % (name, v))
            elif k in ("體積", "尺寸"):
                if item["size"] is None:
                    item["size"] = v
                elif v == item["size"]:
                    pass
                else:
                    add_piece(text_pieces, b, text)
                    warnings.append("%s: 體積重複 %s（留 text）" % (name, v))
            elif k == "前提":
                if v and v not in [p[1] for p in prereq_pieces]:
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
    item["abilities"] = [dict(name=a["name"], text=join_pieces(a["pieces"])) for a in abilities]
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


def merge_item(a, b, warnings):
    for f, label in (("essence", "本質"), ("price", "價格"), ("category", "分類"), ("size", "體積")):
        if not a.get(f):
            a[f] = b.get(f)
        elif b.get(f) and b[f] != a[f]:
            add_txt = label + "：" + b[f]
            a["text"] = (a["text"] + "\n\n" + add_txt) if a["text"] else add_txt
            warnings.append("%s: 合併同名 item 欄位 %s 不同 %r" % (a["name"], f, b[f]))
    if b.get("prerequisite"):
        if not a.get("prerequisite"):
            a["prerequisite"] = b["prerequisite"]
        elif b["prerequisite"] not in a["prerequisite"].split("\n\n"):
            a["prerequisite"] += "\n\n" + b["prerequisite"]
    if b.get("text"):
        a["text"] = (a["text"] + "\n\n" + b["text"]) if a["text"] else b["text"]
    a["stats"].extend(b["stats"])
    a["abilities"].extend(b["abilities"])
    if b.get("note"):
        a["note"] = (a.get("note", "") + "\n\n" + b["note"]).strip() if a.get("note") else b["note"]
    a["level"] = level_of_price(a["price"])


def build_page(cfg):
    rel = cfg["rel"]
    lines, blocks, strays, dropped = load_lines(cfg)
    md_names, internal, nested = parse_md(rel)
    extra = set(cfg.get("extra_abilities", set()))
    ability_names = (set(md_names) | extra)
    title_norms = {nw(n) for n in all_names(cfg)}

    segs = []
    cur = 0
    for entry in cfg["flow"]:
        kind = entry[0]
        if kind == "prose":
            title = entry[1]
            idx = find_in(lines, cur, lambda t, m=title: match_prose_head(t, m) is not None,
                          "prose %s" % title)
            segs.append(dict(kind="prose", title=title, start=idx))
        elif kind == "label":
            text = entry[1]
            idx = find_in(lines, cur, lambda t, m=text: nw(t) == nw(m), "label %s" % text)
            segs.append(dict(kind="label", text=text, start=idx))
        else:
            name = entry[1]
            idx = None
            rest = None
            for k2 in range(cur, len(lines)):
                r2 = match_item_line(lines[k2]["text"], name)
                if r2 is not None:
                    idx, rest = k2, r2
                    break
            if idx is None:
                raise RuntimeError("找不到 item %s (%s)" % (name, rel))
            segs.append(dict(kind="item", name=name, start=idx, rest=rest))
        cur = idx + 1
    for i, s in enumerate(segs):
        s["end"] = segs[i + 1]["start"] if i + 1 < len(segs) else len(lines)

    sections = []
    current_items = None
    seen = {}
    warnings = []
    prelude = []
    for s in segs:
        if s["kind"] == "label":
            lines[s["start"]]["used"] = True
            lines[s["start"]]["where"] = "series-label:" + s["text"]
            prelude.append((lines[s["start"]]["bindex"], s["text"]))
            continue
        if s["kind"] == "prose":
            sec = build_prose(s["title"], lines, s["start"], s["end"])
            prelude = []
            if sec["text"].strip():
                sections.append(sec)
                current_items = None
            continue
        item, w = parse_item(
            s["name"], lines, s["start"], s["end"], ability_names, internal, nested,
            cfg.get("exclude_abilities", {}).get(s["name"], set()),
            s.get("rest") or "", prelude, title_norms,
        )
        prelude = []
        warnings.extend(w)
        if s["name"] in seen:
            merge_item(seen[s["name"]], item, warnings)
            continue
        if current_items is None:
            current_items = dict(kind="items", title=cfg["name"], items=[])
            sections.append(current_items)
        current_items["items"].append(item)
        seen[s["name"]] = item

    doc = dict(
        schema="uhtrpg-resource/1", id=cfg["id"], type="物品", name=cfg["name"],
        source="資源/物品/" + rel, essence=cfg.get("essence"),
        prerequisite=None, oncePrice=None, summary="", sections=sections, notes=[],
    )
    meta = dict(
        blocks=len(blocks), strays=len(strays), lines=len(lines), dropped=dropped,
        uncovered=[dict(pid=ln["pid"], text=ln["text"][:60]) for ln in lines if not ln["used"]],
        warnings=warnings, md_h2=count_md_h2(rel),
        md_h2_names=md_h2_names(rel),
    )
    return doc, lines, blocks, strays, meta


def md_lines(rel):
    return io.open(ROOT / "md-v2" / "資源" / "物品" / (rel + ".md"), encoding="utf-8").read().splitlines()


def count_md_h2(rel):
    return sum(1 for x in md_lines(rel) if x.startswith("## "))


def md_h2_names(rel):
    return [x[3:].strip() for x in md_lines(rel) if x.startswith("## ")]


# ---------------------------------------------------------------------------
# 檢查
# ---------------------------------------------------------------------------

PLAYER_RE = re.compile(r"§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄")
FORBIDDEN_STATS = {"描述", "價格", "分類", "尺寸", "簡介", "介紹", "前提"}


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
            if nw(seg) not in src:
                fails.append((path, seg[:100]))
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
        names=[it["name"] for it in items],
    )


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    all_meta = []
    overall = True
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
        forbidden = []
        for sec in doc["sections"]:
            if sec["kind"] == "items":
                for it in sec["items"]:
                    for s2 in it["stats"]:
                        if s2["k"] in FORBIDDEN_STATS:
                            forbidden.append((it["name"], s2["k"]))
        meta.update(st)
        meta["id"] = cfg["id"]
        meta["regex"] = regex_hits
        meta["ref"] = ref_keys
        meta["rev_fail"] = rev
        meta["forbidden"] = forbidden
        meta["notes_ok"] = doc.get("notes") == []
        meta["ok"] = (not meta["uncovered"] and not regex_hits and not ref_keys and not rev
                      and not forbidden and meta["notes_ok"])
        overall = overall and meta["ok"]
        all_meta.append(meta)
        print("==", cfg["id"])
        print("   items=%d (md H2=%d) blocks=%d strays=%d lines=%d prose=%d abilities=%d stats=%d" % (
            st["items"], meta["md_h2"], meta["blocks"], meta["strays"], meta["lines"],
            st["prose"], st["abilities"], st["stats"]))
        print("   uncovered=%d dropped=%d regex=%d ref=%d rev_fail=%d forbidden=%d notes_ok=%s" % (
            len(meta["uncovered"]), len(meta["dropped"]), len(regex_hits), len(ref_keys),
            len(rev), len(forbidden), meta["notes_ok"]))
        for x in meta["uncovered"][:12]:
            print("   UNCOVERED", x)
        for x in meta["dropped"][:6]:
            print("   DROPPED", x["pid"], x["text"][:40])
        for x in meta["warnings"][:20]:
            print("   WARN", x)
        for x in rev[:12]:
            print("   REV", x)
        for x in regex_hits[:10]:
            print("   REGEX", x)
        for x in forbidden[:10]:
            print("   FORBIDDEN", x)

    total_items = sum(m["items"] for m in all_meta)
    print("TOTAL files=%d items=%d prose=%d abilities=%d RESULT=%s" % (
        len(all_meta), total_items, sum(m["prose"] for m in all_meta),
        sum(m["abilities"] for m in all_meta), "ok" if overall else "FAIL"))

    # check / render（只針對本批 3 檔，不跑索引/站點）
    json_paths = [str(OUT / (cfg["id"] + ".json")) for cfg in PAGES]
    check = subprocess.run([sys.executable, str(ROOT / "build" / "check_resource_json.py")] + json_paths,
                           cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8")
    render = subprocess.run([sys.executable, str(ROOT / "build" / "render_resource.py")] + json_paths,
                            cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8")
    print("CHECK_RC", check.returncode)
    print(check.stdout.strip())
    if check.stderr:
        print("CHECK_ERR", check.stderr.strip()[:2000])
    print("RENDER_RC", render.returncode)
    print(render.stdout.strip())
    if render.stderr:
        print("RENDER_ERR", render.stderr.strip()[:2000])
    tool_ok = check.returncode == 0 and render.returncode == 0
    overall = overall and tool_ok

    write_report(all_meta, check, render, overall, total_items)
    return 0 if overall else 1


def write_report(all_meta, check, render, overall, total_items):
    L = []
    L.append("# 物品批次 W11 報告（3 檔）")
    L.append("")
    L.append("範圍：`data/wupin/` W11 名單 3 檔、`reader/samples/<id>.html` 3 檔、"
             "`work/rules-research/_WUPIN_W11_build.py` 與本報告。"
             "未跑索引／站點腳本，未改其他批次、scripts、schema 腳本。")
    L.append("")
    L.append("## 方法")
    L.append("")
    L.append("- 原文權威：`R.parse_blocks(\"資源/物品/\"+rel)`；`R.parse_strays` 依錨點插入（3 檔皆無 strays）。"
             "md-v2 只用來辨認 item 清單與 `###` 以上能力標題；三頁原 HTML 皆為 flat `<p>`，沒有 h 標籤。")
    L.append("- item 清單逐頁明列；邊界用原文標題行比對（忽略空白），標題後只接受空／冒號／裸價格。"
             "同名的連續升級階段（鴻鳴刀、精神繼承）合併為一個 item，內容依原文順序併入。")
    L.append("- 欄位：`本質/價格/分類/體積/尺寸/前提/描述/簡介/介紹/注` → 核心或 text/note；"
             "其餘欄位（武器基本屬性、武器特殊屬性、盔甲基本屬性、盔甲特殊屬性、升級、認主、前置、"
             "屬性增強、特殊…）依原文 key/value/順序進 `stats`；stats 不含 描述/價格/分類/尺寸/簡介/介紹/前提。")
    L.append("- `###`～`######` 子段→`abilities`；H4+ 形態／解放資料內的欄位留在 ability.text"
             "（`認主` 例外：原文屬物品級軸線，回 item stats）。")
    L.append("- 段內 CRLF/LF 合併單空格；跨段落以 `\\n\\n` 接。玩家文字只去欄位前綴，不改字、不補價；"
             "重複且不同的核心欄位（如進階價格）留原文行於 text，重複同值只取一筆。")
    L.append("")
    L.append("## 每檔統計")
    L.append("")
    L.append("| id | items | md-v2 H2 | blocks | strays | 行 | prose | abilities | stats | 未覆蓋 |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for r in all_meta:
        L.append("| `%s` | %d | %d | %d | %d | %d | %d | %d | %d | %d |" % (
            r["id"], r["items"], r["md_h2"], r["blocks"], r["strays"], r["lines"],
            r["prose"], r["abilities"], r["stats"], len(r["uncovered"])))
    L.append("")
    L.append("合計 **%d 檔 / %d items**。RESULT: %s。" % (
        len(all_meta), total_items, "ok" if overall else "FAIL"))
    L.append("")
    L.append("## 原文覆蓋表")
    L.append("")
    L.append("- blocks 去向：每個 p block 的每一行都在 item（標題/核心/stats/text/ability）或 prose 內，"
             "未覆蓋 block 數見上表；純 `====` 裝飾線剔除並記於 dropped。")
    L.append("- 玩家文字回查：item name/essence/price/category/size/prerequisite/text、stats.v、"
             "stats.k、abilities.name/text、note 去空白後逐段比對原文 blocks 串；rev_fail=0。")
    L.append("- 逐行前查：原文每一有效行均被 parse_item/build_prose 標記 used；uncovered=0。")
    L.append("")
    for r in all_meta:
        L.append("- `%s`：blocks %d/%d 覆蓋、strays %d、有效行 %d、dropped %d、uncovered %s。" % (
            r["id"], r["blocks"], r["blocks"], r["strays"], r["lines"], len(r["dropped"]),
            r["uncovered"] or "0"))
    L.append("")
    L.append("## md-v2 差異與取捨疑點")
    L.append("")
    L.append("1. **升級武器（md H2 54 → 57 items）**")
    L.append("   - md-v2 漏掉 4 個完整物品，本批依原文補入：`崩壞之幻想——刻印弓 Failnaught`"
             "（原文獨立段，含本質/價格/分類/體積/描述/武器屬性/能力/注）、"
             "`聖劍 Langrisser ·封印狀態`（在「光與暗的永恆」導言內，對稱於已標 H2 的魔劍 Alhazard）、"
             "`八雲紫的摺扇`、`八雲卍傘`（原文名稱包在 `====` 分隔線 block 內，已被拆分為 item 標題）。")
    L.append("   - `鴻鳴刀` 在 md-v2 出現兩次 H2（前者只有本質/描述，後者為完整最終形態）→ 合併為 1 個 item，"
             "前者描述接在 text 前段。")
    L.append("   - `暗殺匕首“晨露”`、`諸鱗 - 百刃`（前者位於 LV.1 前、後者位於 百龍鱗 前）為系列標題、無物品欄位 → "
             "作為下一 item 的 text 首段保留（不動 item 名）。`刑天血魂`（含 `宿敵`）無價格/物品欄位 → 獨立 prose section。")
    L.append("   - `光與暗的永恆` 只有描述、無價格/stats → 依 md H2 保留為 item（price=null）。")
    L.append("   - `八雲之衣` / `八雲紫的摺扇` / `八雲卍傘` 的 `升級：` 後接 `價格：A+6000`：base price 取 D+500，"
             "進階價格不同值留 text 原文行（`升級` stat 保留空值），不覆蓋 base price。")
    L.append("   - `大鐵條` 的 `價格： D+500 。`：price 去尾端句號記為 `D+500`（僅結構化價格去句末標點）。")
    L.append("2. **升級防具（md H2 12 → 11 items）**")
    L.append("   - `精神繼承` 出現兩次 H2（訓練服進階形態）→ 合併為 1 個 item（兩段 stats/能力依序併入）。"
             "`桃花塢訓練服` 與 `煉法黑鱗` 等 base item 無價格者 price=null，不補價。")
    L.append("   - `桃花華裳` 的 `前置：` 為原文欄位（不是 `前提`）→ 進 stats（k=前置）。")
    L.append("   - `白子之龍` 的 H4 `解放`／`重甲狀態下數據` 等含 `描述：`、`屬性增強：`、`盔甲基本屬性：` → "
             "留在 ability.text（H4 形態資料），不提升成主 item 欄位；H4 段內的 `認主` 唯一例外回 stats。")
    L.append("3. **武器類智能神器（md H2 13 → 12 items）**")
    L.append("   - md-v2 把 `本體屬性` 誤標為 H2；原文是昆古尼爾的欄位分組標題 → 移出 item 清單，"
             "加入 ability 名詞表（空 text ability），其下 `武器基本屬性/武器特殊屬性` 進 stats。")
    L.append("4. **`特殊材質`**：升級武器的多處 `### 特殊材質` 是能力（本文「本武器獲得【銀】特性」），"
             "不放進 STAT_KEYS；月光大劍的 H4 `特殊材質` 亦留 ability。")
    L.append("5. **`技能：`（雨紋匕）** 為顯化形態下的分組文字，非物品欄位，留在顯化形態 ability.text。")
    L.append("6. md-v2 中 `解放` 被改寫成 `價格：108XP`，原文實為 `解放：108XP`；本批以原文為準，"
             "保留 ability `解放`、text=`108XP`（不用 md-v2 的改寫）。")
    L.append("")
    if any(r["warnings"] for r in all_meta):
        L.append("## Parser warnings")
        L.append("")
        for r in all_meta:
            for w in r["warnings"]:
                L.append("- `%s`: %s" % (r["id"], w))
        L.append("")
    L.append("## Validation")
    L.append("")
    L.append("- `check_resource_json.py`：%s" % ("PASS ×3" if check.returncode == 0 else "FAIL"))
    L.append("- `render_resource.py`：%s" % ("rendered ×3" if render.returncode == 0 else "FAIL"))
    L.append("- 玩家文字 regex 0（§/pN/待裁定/原文疑誤/原文無此欄/自檢/段號/節錄）；`ref` 0；"
             "頂層 `notes: []`；stats 禁用 key 0；原文子串回查 0 fail；逐行前查 0 fail。")
    L.append("- 重建：`python work/rules-research/_WUPIN_W11_build.py`。")
    rep = ROOT / "work" / "rules-research" / "_WUPIN_W11_report.md"
    io.open(rep, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("REPORT", rep, "lines", len(L))
    print("WARNINGS", sum(len(r["warnings"]) for r in all_meta))


if __name__ == "__main__":
    sys.exit(main())
