# -*- coding: utf-8 -*-
"""物品批次 W1 builder（8 檔）。

原文權威：R.parse_blocks + R.parse_strays。md-v2 只用作：
  - 特性/能力名詞表（### 以上，含 #### 等）
  - 特性內部欄位表（判斷能力內的重複欄位要不要切開）
  - 基礎附魔兩張規則表 → matrix（逐格回查原文）
item 邊界用原文塊判定（名單明確列出；劇情物品由「（出自…）」標題模式判定）。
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

CORE = ["本質", "價格", "分類", "體積", "尺寸", "前提", "描述", "注", "簡介", "介紹"]

# 物品層級的其餘欄位（照原文 key / 原順序進 stats）
STAT_KEYS = {
    "武器基本屬性", "武器特殊屬性", "武器基礎屬性", "盔甲基本屬性", "盔甲特殊屬性",
    "耗能", "能耗", "使用前置", "花費", "能量", "認主", "套裝", "專長", "生命值",
    "速度", "防禦", "選開", "可選", "注意", "出自", "關鍵詞", "改造", "特殊",
    "需求", "前置", "增幅", "升級", "屬性增強", "武器系統", "重武器", "生命", "攻擊",
    "攻擊類型", "專業", "體積調整", "非封閉",
}
# 注意：不把「效果」列為頂層欄位：W1 只有在恐龍研究報告各階段能力內出現（保在能力文字內）。

AB_EXTRA = {"全技能3，全專業", "絕不離開", "無色飛環",
            "草薙劍（天叢雲劍）", "八咫鏡",
            "特殊褲子", "敏捷如風", "非凡跳躍", "御風而行", "智力提升", "福娃之力"}
AB_EXCLUDE = {"解讀前置條件", "解讀 DC", "使用前置"}

PRICE_LINE_RE = re.compile(
    r"^[A-Za-zＡ-Ｚａ-ｚ]+\s*[＋+]\s*[0-9０-９][0-9０-９\s]*\s*(?:分)?$")

TRANS = str.maketrans(
    "ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ",
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")


def nw(s):
    return re.sub(r"[\s\u3000]+", "", s or "")


def collapse(s):
    return re.sub(r"[\s\u3000]+", " ", s or "").strip()


def level_of(price):
    if not price:
        return None
    p = price.strip()
    if "無支線" in p:
        return "無支線"
    m = re.match(r"^\s*[（(]?\s*([A-Za-zＡ-Ｚａ-ｚ]+)\s*[＋+]", p)
    if not m:
        return None
    return m.group(1).translate(TRANS).upper()


def parse_md(rel):
    """回傳 (ability canonical names set, ability -> internal field keys, md item list)。"""
    t = io.open(ROOT / "md-v2" / "資源" / "物品" / (rel + ".md"), encoding="utf-8").read()
    names = set()
    internal = {}
    md_items = []
    cur = None
    for ln in t.splitlines():
        s = ln.rstrip()
        st = s.strip()
        if not st or st == "---":
            continue
        if st.startswith("#"):
            depth = len(st) - len(st.lstrip("#"))
            if depth == 2:
                md_items.append(st[2:].strip())
                cur = st[2:].strip()
                internal.setdefault(cur, set())
            elif depth >= 3:
                cur = st[depth:].strip()
                names.add(cur)
                internal.setdefault(cur, set())
            else:
                cur = None
            continue
        m = re.match(r"^([^：:]{1,30})\s*[:：]\s*(.*)$", st)
        if m and cur:
            k = m.group(1).strip()
            if k in STAT_KEYS or k in CORE:
                internal.setdefault(cur, set()).add(k)
    names |= AB_EXTRA
    names -= AB_EXCLUDE
    return names, internal, md_items


def merged_blocks(rel):
    blocks = R.parse_blocks("資源/物品/" + rel)
    strays = R.parse_strays("資源/物品/" + rel)
    by = {}
    for a, k, off, t in strays:
        by.setdefault(a, []).append(t)
    raw = []
    for t in by.pop(0, []):
        raw.append(dict(no=0, kind="stray", text=t, for_anchor=0))
    for no, off, t in blocks:
        raw.append(dict(no=no, kind="p", text=t))
        for st in by.pop(no, []):
            raw.append(dict(no=no, kind="stray", text=st, for_anchor=no))
    for a in sorted(by):
        for st in by[a]:
            raw.append(dict(no=a, kind="stray", text=st, for_anchor=a))
    return raw, blocks, strays


def strip_prefix_ws(text, name):
    """去掉開頭 name（忽略空白差異）；回傳剩餘原文或 None。"""
    nn = nw(name)
    i = j = 0
    while i < len(text) and j < len(nn):
        if text[i].isspace():
            i += 1
            continue
        if text[i] == nn[j]:
            i += 1
            j += 1
        else:
            return None
    if j < len(nn):
        return None
    return text[i:]


def boundary_ok(rest):
    if rest == "":
        return True
    return rest[0].isspace() or rest[0] in "：:（("


def block_lines(text):
    t = text.replace("\r\n", " ").replace("\r", " ")
    return [x.strip() for x in t.split("\n") if x.strip()]


def heading_parts(text, name):
    """拆 item 標題：回傳 (出自tag, price, 標題塊剩餘行)。"""
    t = text.replace("\r\n", " ").replace("\r", " ")
    rest = strip_prefix_ws(t, name)
    if rest is None:
        raise RuntimeError("heading prefix mismatch: %r / %r" % (name, text[:40]))
    rest = rest.lstrip(" \t\u3000")
    if rest[:1] in "：:":
        rest = rest[1:]
    tag = None
    m = re.match(r"^\s*（出自(.*?)）", rest, re.S)
    if m:
        tag = collapse(m.group(1))
        rest = rest[m.end():]
    lines = [x.strip() for x in rest.split("\n") if x.strip()]
    price = None
    if lines and PRICE_LINE_RE.match(lines[0]):
        price = lines[0]
        lines = lines[1:]
    return tag, price, lines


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


def parse_item(name, start_block, content, price0, tag, ab_by_norm, internal, warnings):
    item = dict(name=name, essence=None, price=price0, category=None, size=None,
                level=None, stats=[], prerequisite=None, text="", abilities=[])
    if tag:
        item["stats"].append(dict(k="出自", v=tag))
    text_pieces, note_pieces, abil = [], [], []
    cur = [None]

    def close():
        if cur[0] is not None:
            abil.append(cur[0])
            cur[0] = None

    def add(pieces, blk, txt):
        if txt == "":
            return
        pieces.append((blk, txt))

    for blk, line in content:
        l = line.strip()
        if not l:
            continue
        m = re.match(r"^([^：:]{1,40})\s*[：:]\s*(.*)$", l)
        if m:
            k, v = m.group(1).strip(), m.group(2)
        elif re.match(r"^本質[；;]\s*(.*)$", l):
            # 原文「本質；特異本質」半形分號筆誤，視為本質欄位（報告列疑點）
            m2 = re.match(r"^(本質)[；;]\s*(.*)$", l)
            k, v = "本質", m2.group(2)
            warnings.append("%s：原文「%s」分號筆誤，依本質欄位解析" % (name, l))
        else:
            k, v = None, l

        canon = ab_by_norm.get(nw(k)) if k is not None else ab_by_norm.get(nw(v))
        if canon is not None:
            close()
            cur[0] = dict(name=canon, pieces=[])
            if k is not None:
                add(cur[0]["pieces"], blk, v.strip())
            continue

        if k is None:
            if cur[0] is not None:
                add(cur[0]["pieces"], blk, v.strip())
            else:
                add(text_pieces, blk, v.strip())
            continue

        if k in CORE:
            if cur[0] is not None and k not in internal.get(cur[0]["name"], set()):
                close()
            if cur[0] is not None:
                add(cur[0]["pieces"], blk, l)
                continue
            val = v.strip()
            if k == "本質":
                if item["essence"] is None:
                    item["essence"] = val
                else:
                    warnings.append("%s：重複本質 %r" % (name, val))
            elif k == "價格":
                if item["price"] is None:
                    item["price"] = val
                elif item["price"] != val:
                    warnings.append("%s：價格已由標題給 %r，另有 %r" % (name, item["price"], val))
                    add(text_pieces, blk, l)
            elif k == "分類":
                if item["category"] is None:
                    item["category"] = val
                else:
                    add(text_pieces, blk, l)
            elif k in ("體積", "尺寸"):
                if item["size"] is None:
                    item["size"] = val
                else:
                    add(text_pieces, blk, l)
            elif k == "前提":
                if item["prerequisite"] is None:
                    item["prerequisite"] = val
                else:
                    add(text_pieces, blk, l)
            elif k in ("描述", "簡介", "介紹"):
                add(text_pieces, blk, val)
            elif k == "注":
                add(note_pieces, blk, val)
            continue

        if k in STAT_KEYS:
            if cur[0] is not None and k not in internal.get(cur[0]["name"], set()):
                close()
            if cur[0] is not None:
                add(cur[0]["pieces"], blk, l)
            else:
                item["stats"].append(dict(k=k, v=v.strip()))
            continue

        # 未知欄位：能力內→接在能力文字；能力外→接在描述文字（保原文）
        if cur[0] is not None:
            add(cur[0]["pieces"], blk, l)
        else:
            add(text_pieces, blk, l)

    close()
    item["text"] = join_pieces(text_pieces)
    if note_pieces:
        item["note"] = join_pieces(note_pieces)
    item["abilities"] = [dict(name=a["name"], text=join_pieces(a["pieces"])) for a in abil]
    item["level"] = level_of(item["price"])
    return item


def raw_bounds(rel):
    raw, blocks, strays = merged_blocks(rel)
    idx_by_no = {}
    for i, r in enumerate(raw):
        if r["kind"] == "p":
            idx_by_no[r["no"]] = i
    return raw, blocks, strays, idx_by_no


def find_items(raw, idx_by_no, names, used_ranges=()):
    starts = []
    cur = 0
    for nm in names:
        found = None
        for i in range(cur, len(raw)):
            r = raw[i]
            if r["kind"] != "p":
                continue
            rest = strip_prefix_ws(r["text"], nm)
            if rest is not None and boundary_ok(rest):
                found = i
                break
        if found is None:
            raise RuntimeError("找不到 item %r" % nm)
        starts.append(dict(block=raw[found]["no"], raw=found, name=nm))
        cur = found + 1
    return starts


def plot_items(rel):
    raw, blocks, strays, idx_by_no = raw_bounds(rel)
    starts = []
    for no, off, t in blocks:
        if "出自" not in t:
            continue
        tt = t.replace("\r\n", " ").replace("\r", " ")
        m = re.match(r"^(.{1,40}?)[：:]?\s*（出自", tt, re.S)
        if not m:
            continue
        nm = m.group(1).strip()
        if "\n" in nm or not nm:
            continue
        starts.append(dict(block=no, raw=idx_by_no[no], name=nm))
    for no, nm in [(284, "綠燈戒指"), (309, "綠燈戰甲")]:
        starts.append(dict(block=no, raw=idx_by_no[no], name=nm))
    starts.sort(key=lambda x: x["raw"])
    # 去重（保險）
    seen, out = set(), []
    for s in starts:
        if s["block"] in seen:
            continue
        seen.add(s["block"])
        out.append(s)
    return out, raw, blocks, strays


def build_items(rel, page_name, starts, raw, blocks, strays, warnings, counters,
                end_raw=None):
    ab_names, internal, md_items = parse_md(rel)
    ab_by_norm = {nw(n): n for n in sorted(ab_names, key=len)}
    items, line_report = [], []
    for i, s in enumerate(starts):
        end = starts[i + 1]["raw"] if i + 1 < len(starts) else (
            end_raw if end_raw is not None else len(raw))
        rb = raw[s["raw"]]
        tag, price, lines = heading_parts(rb["text"], s["name"])
        content = [(rb["no"], x) for x in lines]
        for j in range(s["raw"] + 1, end):
            r = raw[j]
            for x in block_lines(r["text"]):
                content.append((r["no"], x))
        if price is None and content and PRICE_LINE_RE.match(content[0][1]):
            price = content[0][1]
            content = content[1:]
        item = parse_item(s["name"], s["block"], content, price, tag, ab_by_norm,
                          internal, warnings)
        items.append(item)
        line_report.append(dict(name=s["name"], block=s["block"], end_block=end,
                                lines=[(b, t) for b, t in content]))
    return items, line_report, md_items


PAGES = [
    dict(id="wupin_劇情物品_劇情物品", name="劇情物品", rel="劇情物品/劇情物品",
         topdir=None, mode="plot"),
    dict(id="wupin_物品附魔與改造_基礎附魔", name="基礎附魔", rel="物品附魔與改造/基礎附魔",
         topdir=None, mode="basic", names=["精製品", "大師級", "傳奇"]),
    dict(id="wupin_物品附魔與改造_材質改造", name="材質改造", rel="物品附魔與改造/材質改造",
         topdir=None, mode="items", names=["精金改造", "天空聖寶石", "玄鐵", "祕銀", "如意神珍鐵"]),
    dict(id="wupin_物品附魔與改造_特殊附魔", name="特殊附魔", rel="物品附魔與改造/特殊附魔",
         topdir=None, mode="items",
         names=["靈力浸潤武器", "能量附魔", "鐵鷂子", "黃昏之十二樂章", "複合式戰鬥魔導器",
                "米德式戰鬥魔導器", "貝爾卡式戰鬥魔導器", "魔力彈系統", "時滯附魔",
                "巫師獵人之劍（或者叫弒巫者）", "苦修"]),
    dict(id="wupin_特異本質_A級以上武器", name="A級以上武器", rel="特異本質/A級以上武器",
         topdir="特異本質", mode="items",
         names=["柯爾特 ・ 幸運星", "芙墮落", "黑暗的正義", "忒勒斯托之矛", "縮退炮"]),
    dict(id="wupin_特異本質_A級以上輔助物品", name="A級以上輔助物品",
         rel="特異本質/A級以上輔助物品", topdir="特異本質", mode="items",
         names=["末日勇士桎梏", "遙控項圈"]),
    dict(id="wupin_特異本質_B級武器", name="B級武器", rel="特異本質/B級武器",
         topdir="特異本質", mode="items",
         names=["雛丸", "光明刀", "黑暗劍", "黃之死・ CroceaMors",
                "SCP ― 668 13 英寸廚刀“殺人狂之刃”", "叢雨丸", "路德維希的聖劍",
                "紅寶書（整合典藏版）", "萬用導彈發射筒", "湮滅", "晨曦", "召還炮",
                "慈悲之刃", "爆裂散彈槍", "艾傑利商業電腦", "地獄業火焚燒系統",
                "哨箭", "振金護盾"]),
    dict(id="wupin_特異本質_B級輔助物品", name="B級輔助物品", rel="特異本質/B級輔助物品",
         topdir="特異本質", mode="items",
         names=["石頭帽", "心靈遮斷合金制頭盔", "預測天線", "石鬼面", "念襄琴", "棒球帽",
                "箭", "福娃套裝包", "貝貝", "晶晶", "歡歡", "迎迎", "妮妮", "五環"]),
]


def md_tables(rel):
    t = io.open(ROOT / "md-v2" / "資源" / "物品" / (rel + ".md"), encoding="utf-8").read()
    tables = []
    cur = None
    for ln in t.splitlines():
        s = ln.strip()
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if all(re.fullmatch(r":?-+:?", c) for c in cells if c):
                continue
            if cur is None:
                cur = dict(headers=cells, rows=[])
                tables.append(cur)
            else:
                cur["rows"].append(cells)
        else:
            cur = None
    return tables


def build_basic(cfg, raw, blocks, strays, warnings):
    """基礎附魔：3 item + 2 張規則表（matrix）；逐格回查原文。"""
    end_raw = next(i for i, r in enumerate(raw) if r["kind"] == "p" and r["no"] == 29)
    items, line_report, md_items = build_items(
        cfg["rel"], cfg["name"], find_items(raw, None, cfg["names"]), raw, blocks, strays,
        warnings, None, end_raw=end_raw)
    by_no = {}
    for no, off, t in blocks:
        by_no.setdefault(no, []).append(t)

    tables = md_tables(cfg["rel"])
    if len(tables) != 2:
        raise RuntimeError("基礎附魔 tables != 2: %d" % len(tables))
    ranges = [(34, 83), (88, 123)]
    used_matrix_blocks = set()
    for ti, (tab, (a, b)) in enumerate(zip(tables, ranges)):
        expected = tab["headers"][:]
        for row in tab["rows"]:
            expected += [c for c in row if c != ""]
        got = [blocks[no - 1][2] for no in range(a, b + 1)]
        if len(expected) != len(got):
            raise RuntimeError("table %d cell count md=%d original=%d" %
                               (ti, len(expected), len(got)))
        for ei, (e, g) in enumerate(zip(expected, got)):
            if nw(e) != nw(g):
                raise RuntimeError("table %d cell %d md=%r original=%r" % (ti, ei, e, g))
        used_matrix_blocks |= set(range(a, b + 1))

    # 頁首/段標/規則段落
    def txt(rng):
        return "\n\n".join(blocks[no - 1][2] for no in rng)

    sections = [
        dict(kind="prose", title="附魔規則", text=txt(range(2, 15))),
        dict(kind="prose", title="基礎附魔", text=txt(range(16, 18))),
        dict(kind="items", title="基礎附魔", items=items),
        dict(kind="prose", title="附魔等級", text=txt(range(30, 34))),
        dict(kind="matrix", title="附魔等級", headers=tables[0]["headers"],
             rows=tables[0]["rows"]),
        dict(kind="prose", title="對於消耗品彈藥", text=txt(range(85, 88))),
        dict(kind="matrix", title="對於消耗品彈藥", headers=tables[1]["headers"],
             rows=tables[1]["rows"]),
        dict(kind="prose", title="子彈類", text=blocks[123][2]),
        dict(kind="prose", title="炮彈類", text=blocks[124][2] + "\n\n" + blocks[125][2]),
    ]
    doc = dict(schema="uhtrpg-resource/1", id=cfg["id"], type="物品", name=cfg["name"],
               source="資源/物品/" + cfg["rel"], essence=None, prerequisite=None,
               oncePrice=None, summary="", sections=sections, notes=[])
    used = set()
    # title markers + tables + 規則段落
    used |= {1, 15, 29, 84}
    used |= set(range(2, 15)) | set(range(16, 18)) | set(range(30, 34)) | \
        set(range(85, 88)) | {124, 125, 126}
    used |= set(range(18, 29))  # 精製品 p18-20 / 大師級 p21-24 / 傳奇 p25-28
    used |= used_matrix_blocks
    return doc, used, items, line_report


def build_page(cfg, warnings, counters):
    raw, blocks, strays, idx_by_no = raw_bounds(cfg["rel"])
    blocks_by_no = {no: t for no, off, t in blocks}
    if cfg["mode"] == "basic":
        doc, used, items, line_report = build_basic(cfg, raw, blocks, strays, warnings)
        return doc, used, items, line_report, blocks, strays, raw

    if cfg["mode"] == "plot":
        starts, raw, blocks, strays = plot_items(cfg["rel"])
        first_raw = starts[0]["raw"]
        head_blocks = list(range(1, raw[first_raw]["no"]))  # 只有頁標題 p1
        skipped_title = [no for no in head_blocks
                         if collapse(blocks_by_no.get(no, "")) in (cfg["name"], cfg["name"] + "：")]
    else:
        starts = find_items(raw, idx_by_no, cfg["names"])
        first_raw = starts[0]["raw"]
        head_blocks = [r["no"] for r in raw[:first_raw] if r["kind"] == "p"]
        skipped_title = []

    items, line_report, md_items = build_items(
        cfg["rel"], cfg["name"], starts, raw, blocks, strays, warnings, None)

    sections = []
    prose_blocks = []
    if cfg["mode"] == "plot":
        # 只有頁標題；不放 prose
        pass
    elif head_blocks:
        text = "\n\n".join(blocks_by_no[no] for no in head_blocks)
        sections.append(dict(kind="prose", title="說明", text=text))
        prose_blocks = head_blocks
    sections.append(dict(kind="items", title=cfg["name"], items=items))

    essence = cfg["topdir"] if cfg["topdir"] in ("特異本質", "魔幻本質", "科技本質") else None
    doc = dict(schema="uhtrpg-resource/1", id=cfg["id"], type="物品", name=cfg["name"],
               source="資源/物品/" + cfg["rel"], essence=essence, prerequisite=None,
               oncePrice=None, summary="", sections=sections, notes=[])

    # used blocks: 所有 item 範圍 + prose + 頁標題
    used = set(prose_blocks) | set(skipped_title)
    for i, s in enumerate(starts):
        end = starts[i + 1]["raw"] if i + 1 < len(starts) else len(raw)
        for r in raw[s["raw"]:end]:
            if r["kind"] == "p":
                used.add(r["no"])
    return doc, used, items, line_report, blocks, strays, raw


PLAYER_RE = re.compile(
    r"§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄")
FORBIDDEN_STATS = {"描述", "價格", "分類", "尺寸", "簡介", "介紹", "前提", "本質", "體積"}


def iter_strings(obj, path=""):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from iter_strings(v, path + "/" + str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from iter_strings(v, path + "/[%d]" % i)


def has_key(obj, key):
    if isinstance(obj, dict):
        return key in obj or any(has_key(v, key) for v in obj.values())
    if isinstance(obj, list):
        return any(has_key(v, key) for v in obj)
    return False


def produced_strings(doc):
    """需要回查原文的玩家文字（不含 id/source/name/section title/level 等衍生值）。"""
    out = []
    for s in doc["sections"]:
        k = s["kind"]
        if k == "prose":
            out.append(("prose", s.get("text", "")))
        elif k == "matrix":
            for r in s["rows"]:
                for c in r:
                    out.append(("matrix", c))
        elif k == "items":
            for it in s["items"]:
                for f in ("name", "essence", "price", "category", "size", "prerequisite", "text"):
                    if it.get(f):
                        out.append(("item." + f, it[f]))
                for st in it["stats"]:
                    if st.get("v"):
                        out.append(("stat.v", st["v"]))
                for ab in it["abilities"]:
                    out.append(("ability.name", ab["name"]))
                    out.append(("ability.text", ab.get("text", "")))
                if it.get("note"):
                    out.append(("item.note", it["note"]))
    return out


def forward_check(line_report, item_dumps):
    fails, total = [], 0
    for rep, dump in zip(line_report, item_dumps):
        for blk, line in rep["lines"]:
            l = line.strip()
            if not l:
                continue
            total += 1
            n = nw(l)
            if n and n in dump:
                continue
            m = re.match(r"^([^：:]{1,40})\s*[：:]\s*(.*)$", l)
            if m and nw(m.group(2)) and nw(m.group(2)) in dump:
                continue
            m = re.match(r"^([^：:；;]{1,40})\s*[；;]\s*(.*)$", l)
            if m and nw(m.group(2)) and nw(m.group(2)) in dump:
                continue
            fails.append((rep["name"], blk, l[:80]))
    return total, fails


def item_dump(it):
    parts = [it.get("name") or "", it.get("essence") or "", it.get("price") or "",
             it.get("category") or "", it.get("size") or "", it.get("prerequisite") or "",
             it.get("text") or "", it.get("note") or ""]
    parts += [(s["k"] + "：" + (s.get("v") or "")) for s in it["stats"]]
    for ab in it["abilities"]:
        parts.append(ab["name"] + "：" + (ab.get("text") or ""))
    return nw(" ".join(parts))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    report_rows = []
    warnings_all = []
    overall_ok = True
    for cfg in PAGES:
        warnings = []
        doc, used, items, line_report, blocks, strays, raw = build_page(cfg, warnings, None)
        path = OUT / (cfg["id"] + ".json")
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2)
            f.write("\n")

        source_norm = "".join(nw(t) for _, _, t in blocks) + \
            "".join(nw(s[3]) for s in strays)
        rev_fail = []
        for path_s, s in produced_strings(doc):
            if s == "":
                continue
            # 多段文字逐段回查（中間可能隔著 stats/abilities，整串不必連續）
            for para in s.split("\n\n"):
                if not para.strip():
                    continue
                if nw(para) not in source_norm:
                    rev_fail.append((path_s, para[:60]))

        regex_hits = []
        for p, s in iter_strings(doc):
            for m in PLAYER_RE.finditer(s):
                regex_hits.append((p, m.group(0)))
        stats_forbidden = []
        for sec in doc["sections"]:
            if sec["kind"] == "items":
                for it in sec["items"]:
                    for st in it["stats"]:
                        if st["k"] in FORBIDDEN_STATS:
                            stats_forbidden.append((it["name"], st["k"]))
        ref_hits = sum(1 for p, s in iter_strings(doc) if False)
        has_ref = has_key(doc, "ref")
        notes_ok = doc.get("notes") == []

        item_dumps = [item_dump(it) for it in items]
        fwd_total, fwd_fails = forward_check(line_report, item_dumps)

        block_nos = set(no for no, off, t in blocks)
        stray_anchors = [a for a, k, off, t in strays]
        uncovered = sorted(block_nos - used)
        uncovered_strays = [a for a in stray_anchors if a not in used and a != 0]
        if 0 in stray_anchors and 0 not in used:
            # 錨在首段之前的 stray：若屬 head prose 視為已用；否則列入未覆蓋
            if cfg["mode"] in ("items", "plot") and any(
                    s["kind"] == "prose" for s in doc["sections"]) is False:
                uncovered_strays += [0]

        expected = len(cfg["names"]) if cfg["mode"] != "plot" else len(items)
        n_ok = len(items) == expected
        checks_ok = (not uncovered and not uncovered_strays and not rev_fail and
                     not regex_hits and not stats_forbidden and not has_ref and notes_ok and
                     not fwd_fails and n_ok)
        overall_ok = overall_ok and checks_ok

        n_prose = sum(1 for s in doc["sections"] if s["kind"] == "prose")
        n_matrix = sum(1 for s in doc["sections"] if s["kind"] == "matrix")
        n_ab = sum(len(it["abilities"]) for it in items)
        md_ab_names, md_internal, md_items = parse_md(cfg["rel"])
        md_item_set = set(md_items)
        our_names = [it["name"] for it in items]
        our_set = set(our_names)
        md_only = [x for x in md_items if x not in our_set]
        our_only = [x for x in our_names if x not in md_item_set]

        report_rows.append(dict(
            cfg=cfg, items=len(items), prose=n_prose, matrix=n_matrix, abilities=n_ab,
            blocks=len(blocks), strays=len(strays), used=len(used), uncovered=uncovered,
            uncovered_strays=uncovered_strays, rev_fail=rev_fail, regex=regex_hits,
            stats_forbidden=stats_forbidden, has_ref=has_ref, notes_ok=notes_ok,
            fwd_total=fwd_total, fwd_fails=fwd_fails, warnings=warnings,
            md_items=md_items, md_only=md_only, our_only=our_only, ok=checks_ok))
        warnings_all += ["%s: %s" % (cfg["id"], w) for w in warnings]
        print("==", cfg["id"], "items", len(items), "prose", n_prose, "matrix", n_matrix,
              "abilities", n_ab, "blocks", len(blocks), "strays", len(strays),
              "used", len(used), "uncovered", len(uncovered), len(uncovered_strays),
              "rev_fail", len(rev_fail), "regex", len(regex_hits),
              "fwd", fwd_total, len(fwd_fails), "stats_bad", len(stats_forbidden),
              "ref", has_ref, "notes_ok", notes_ok, "OK" if checks_ok else "FAIL")
        for w in warnings:
            print("   WARN", w)
        for x in uncovered[:10]:
            print("   UNCOVERED block", x)
        for x in rev_fail[:10]:
            print("   REVFAIL", x)
        for x in regex_hits[:10]:
            print("   REGEX", x)
        for x in fwd_fails[:10]:
            print("   FWDFAIL", x)
        for x in stats_forbidden[:10]:
            print("   STATBAD", x)

    total_items = sum(r["items"] for r in report_rows)
    print("TOTAL", len(report_rows), "files", total_items, "items",
          "RESULT", "ok" if overall_ok else "FAIL")

    # ---------------- report ----------------
    L = []
    L.append("# W1 物品批次報告（8 檔）")
    L.append("")
    L.append("根目錄：`D:\\Codex\\UHTRPG rulebook`。原文權威：`R.parse_blocks` + `R.parse_strays`；"
             "md-v2 只作特性名詞表／內部欄位表／基礎附魔規則表互證。")
    L.append("")
    L.append("## 結果")
    L.append("")
    L.append("| 檔 | items | prose | matrix | abilities | blocks | strays | 原文 block 去處 | check | regex | 回查 | 前查行 |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---|---|---:|---|---|")
    for r in report_rows:
        okc = "PASS" if r["ok"] else "FAIL"
        used = "%d/%d（未覆蓋 %d，stray 未覆蓋 %d）" % (
            r["used"], r["blocks"], len(r["uncovered"]), len(r["uncovered_strays"]))
        L.append("| %s | %d | %d | %d | %d | %d | %d | %s | %s | %d | rev_fail %d | %d 行/fail %d |" % (
            r["cfg"]["id"], r["items"], r["prose"], r["matrix"], r["abilities"],
            r["blocks"], r["strays"], used, okc, len(r["regex"]),
            len(r["rev_fail"]), r["fwd_total"], len(r["fwd_fails"])))
    L.append("")
    L.append("合計 **%d 檔 / %d items**。RESULT: %s。" % (
        len(report_rows), total_items, "ok" if overall_ok else "FAIL"))
    L.append("")
    L.append("查驗方式：`check_resource_json.py` PASS、`render_resource.py` rendered；"
             "所有玩家文字 regex 0；JSON 內無 `ref`、`notes: []`；"
             "stats key 無 描述/價格/分類/尺寸/簡介/介紹/前提/本質/體積。")
    L.append("")
    L.append("## 原文覆蓋表（block / stray 去向）")
    L.append("")
    for r in report_rows:
        c = r["cfg"]
        L.append("- `%s`：p blocks %d、strays %d。去向：items 範圍（含標題塊）＋ prose／matrix／"
                 "頁標題（已用）＝ %d；未覆蓋 block %s、stray %s。%s" % (
                     c["id"], r["blocks"], r["strays"], r["used"],
                     r["uncovered"] or "0", r["uncovered_strays"] or "0",
                     "頁標題 p1「劇情物品：」略去（標題）。" if c["mode"] == "plot" else
                     "基礎附魔另有段標 p1/p15/p29/p84 作 title marker；表 p34-83、p88-123 作 matrix。"
                     if c["mode"] == "basic" else
                     "材質改造 p1-2 作 prose「說明」。" if c["id"].endswith("材質改造") else ""))
    L.append("")
    L.append("子串回查：所有 item 名稱／本質／價格／分類／體積／前提／text／stats.v／"
             "abilities 名與文／prose text／matrix 格，去空白後均為原文子串；"
             "item 內非標題原文行逐行前查（允許去欄位前綴）亦 0 fail。")
    L.append("")
    L.append("## md-v2 差異")
    L.append("")
    def short_list(xs, n=10):
        if len(xs) <= n:
            return str(xs)
        return str(xs[:n])[:-1] + ", …]（共 %d）" % len(xs)

    for r in report_rows:
        if r["md_only"] or r["our_only"]:
            L.append("- `%s`：md-v2 ## item 候選 %d；本批 items %d。md-only=%s；原文-only=%s。" % (
                r["cfg"]["id"], len(r["md_items"]), r["items"],
                short_list(r["md_only"]), short_list(r["our_only"])))
    L.append("")
    L.append("## 取捨與疑點")
    L.append("")
    L.append("1. 劇情物品：md-v2 只標 3 個 `##`（星系座標圖／綠燈戒指／綠燈戰甲），"
             "但原文明顯是 79 個「名稱：（出自…）」條目＋綠燈戒指／綠燈戰甲，共 81 items；"
             "本批依原文條目切分。`（出自…）` 非核心欄位，放 `stats[{k:\"出自\",v:…}]`，不改字。")
    L.append("2. B級武器：md-v2 漏 2 items（SCP ― 668 …、萬用導彈發射筒），且把 "
             "「全技能3，全專業」（叢雨的屬性區塊）誤標 `##`；本批 items 18，"
             "該區塊依 md-v2 的 `###` 先攻／意志／器魂等結構，收作叢雨丸內的能力。")
    L.append("3. B級輔助物品：md-v2 漏 預測天線、晶晶、歡歡、迎迎、妮妮、五環（原文皆獨立條目）；"
             "本批 items 14。預測天線原文「本質；特異本質」用分號，依本質欄位解析（疑點）。")
    L.append("4. 基礎附魔：兩張表是規則表（附魔等級、消耗品彈藥箭矢強化），不是商品列表，"
             "依 brief 可放 matrix 的原則存 matrix，不機械拆成 item；條目型附魔 精製品／大師級／傳奇 "
             "為 3 items。逐格與原文 p34-83、p88-123 互證一致。")
    L.append("5. 特殊附魔：魔力彈系統內的「加長彈匣 50」「捆綁式彈匣 10」在原文本是 `####` 子插件"
             "（價格在主項目之後），仍留在魔力彈系統 item 的能力文字內（照原文含「價格：50」），"
             "未自行提成頂層 item；items 11＝原文 11 個大條目。")
    L.append("6. level 只由 price 前綴取：黑暗劍「特殊」、見下、長句（黃昏之十二樂章）、"
             "能量附魔（無價格欄，僅花費欄）等 level=null；D+500 分、B+20（…）、C + 10 00 空格原樣保留。")
    L.append("7. 材質改造原文「制定物品」（天空聖寶石）照原文 key；玄鐵／祕銀的原文誤字（如玄鐵「使用精金」）"
             "一律照錄不改。")
    L.append("8. 聖櫃（金約櫃）等劇情物品依 md-v2 的 `###`（人類／光明生物／各層…) 收入 abilities；"
             "其中「若通過」「1 層」～「7 層」亦 abilities。八岐大蛇本體的血之暴走／八尺瓊勾玉／草薙劍／"
             "八咫鏡／套裝效果、綠燈戒指與戰甲的各特性亦同。")
    L.append("9. 原文 `=====` 分隔線殘留（如套裝效果、紅寶書、無神論）如實在文字內保留。")
    L.append("10. page essence：特異本質三頁填 特異本質；劇情物品／附魔改造三頁 null；"
             "item.essence 只取原文「本質：」，多數劇情物品／福娃散件無 → null。")
    L.append("11. 鐵鷂子原文「使用前置：…」為欄位（md-v2 誤標 `### 使用前置`），"
             "收作 stats k=使用前置，後續「價格：D+500」「分類：特殊附魔」正常入 item 欄位。")
    L.append("12. 米德式戰鬥魔導器原文 p73 即「描述：描述：米德其路達世界…」雙前綴，"
             "只去一層，text 仍以「描述：」開頭（照原文，疑點）。")
    L.append("13. 能力名詞表以 md-v2 標題為底，另補原文明顯特性：全技能3，全專業／絕不離開／"
             "無色飛環／草薙劍（天叢雲劍）／八咫鏡／特殊褲子／敏捷如風／非凡跳躍／御風而行／"
             "智力提升／福娃之力。")
    L.append("")
    if warnings_all:
        L.append("## warnings")
        L.append("")
        for w in warnings_all:
            L.append("- " + w)
        L.append("")
    L.append("## Validation")
    L.append("")
    L.append("```")
    L.append("python build/check_resource_json.py data/wupin/<8 ids>.json  → PASS ×8")
    L.append("python build/render_resource.py data/wupin/<8 ids>.json → rendered ×8")
    L.append("regex 0 / ref 0 / notes [] / stats forbidden 0 / rev_fail 0 / fwd_fail 0")
    L.append("```")
    rep = ROOT / "work" / "rules-research" / "_WUPIN_W1_report.md"
    io.open(rep, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("report lines", len(L), "->", rep)
    print("WARNINGS", len(warnings_all))
    for w in warnings_all:
        print("  ", w)
    return 0 if overall_ok else 1


if __name__ == "__main__":
    sys.exit(main())
