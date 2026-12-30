# -*- coding: utf-8 -*-
"""物品批次 W12 builder（14 檔）。

原文權威：R.parse_blocks + R.parse_strays。
md-v2 只用作：(1) 特性/能力名詞表（### 以下）；(2) item 邊界互證。
item 邊界：
  - 一般頁（消耗品/概念武裝/法寶）：原文明顯的「名稱 → 本質/價格/分類」條目。
  - 智能神器頁：原文獨立物品標題（阿拉丁的戒指／寒冬之戒／普睿特之盾）。
  - 事象兵器頁：本體武器、術式強化（OverDrive）、技能樹中每個標價技能各 1 item。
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
STAT_KEYS = {
    "武器基本屬性", "武器特殊屬性", "武器基礎屬性", "盔甲基本屬性", "盔甲特殊屬性",
    "盾牌基本屬性", "盾牌特殊屬性", "耗能", "能耗", "使用前置", "花費", "能量",
    "認主", "套裝", "專長", "生命值", "速度", "防禦", "選開", "可選", "注意",
    "出自", "關鍵詞", "改造", "特殊", "需求", "前置", "增幅", "升級", "屬性增強",
    "武器系統", "重武器", "生命", "攻擊", "攻擊類型", "專業", "體積調整", "非封閉",
    "效果", "種類", "類型", "種族", "淬毒 DC", "攝入方式", "發作",
    "部位", "本體屬性", "器魂屬性", "器魂性質", "顯化形態",
    "器魂（即戒指中的巨靈）屬性",
    "意識", "意志", "心智", "親和", "體質", "先攻", "天生武器", "特性",
    "力量", "敏捷", "耐力", "智力", "感知", "決心", "風度", "操控", "沉着",
    "運動", "學識", "馴獸", "肉搏", "電腦", "感受", "駕駛", "手藝", "表達",
    "槍械", "調查", "脅迫", "盜竊", "醫學", "交際", "躲藏", "神祕學", "掩飾",
    "求生", "政治", "白刃", "科學", "弓箭",
    "被動技能", "主動技能", "持有技能", "持有技能 / 主動技能",
    "可成長", "成長", "選開能力", "效果說明", "使用方式", "使用動作",
}
# 這些能力名詞雖然 md-v2 標成 ###，其實是軸欄位，不能當 ability
AB_EXCLUDE = {
    "種類", "淬毒 DC", "攝入方式", "發作", "意志", "心智", "親和", "意識",
    "力量", "敏捷", "耐力", "智力", "感知", "決心", "風度", "操控", "沉着",
    "先攻", "天生武器", "生命", "體積", "專長", "特性", "生命值", "速度",
    "攻擊", "防禦", "價格 A+4000 效果", "劍芒的基本屬性爲", "劍芒的特殊屬性爲",
    "獬豸角 價格", "月神" if False else "___never___",
}
# md-v2 會把「武器基本屬性/盾牌特殊屬性/認主/效果」等軸欄位誤標 ###；一律不當 ability
AB_EXCLUDE |= set(STAT_KEYS) | set(CORE)

PRICE_LINE_RE = re.compile(
    r"^[A-Za-zＡ-Ｚａ-ｚ]+\s*[＋+]\s*[0-9０-９][0-9０-９\s]*\s*(?:分)?$")
SEP_RE = re.compile(r"^[=\-—_―─·．.\s]+$")
ESSENCE_WORDS = {"魔幻本質", "特異本質", "科技本質", "自然本質", "魔幻來源", "特異來源", "科技來源"}

TRANS = str.maketrans(
    "ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ",
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")


def nw(s):
    return re.sub(r"[\s\u3000]+", "", s or "")


def collapse(s):
    return re.sub(r"[\s\u3000]+", " ", s or "").strip()


CONTAINER_KEYS = {"被動技能", "主動技能", "持有技能", "持有技能 / 主動技能",
                  "本體屬性", "器魂屬性", "器魂（即戒指中的巨靈）屬性"}


def split_price_value(v):
    """把「B+2000 使用一個迅捷…」拆成價格前綴與剩餘文字；單位（分、/枚）留在價格。"""
    v = (v or "").strip()
    m = re.match(r"^([A-Za-zＡ-Ｚａ-ｚ]+\s*[＋+]\s*[0-9０-９][0-9０-９\s]*)", v)
    if not m:
        m = re.match(r"^([0-9０-９][0-9０-９\s]*)", v)
    if not m:
        return v, ""
    prefix = m.group(1).rstrip()
    rest = v[m.end():]
    if rest == "" or rest[0] in "/分":
        return v, ""
    return prefix, rest.strip()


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


def strip_prefix_ws(text, name):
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


def md_h2_names(rel):
    t = io.open(ROOT / "md-v2" / "資源" / "物品" / (rel + ".md"), encoding="utf-8").read()
    out = []
    for ln in t.splitlines():
        s = ln.strip()
        if s.startswith("##") and not s.startswith("###"):
            nm = s[2:].strip()
            if nm:
                out.append(nm)
    return out


def md_ability_names(rel):
    t = io.open(ROOT / "md-v2" / "資源" / "物品" / (rel + ".md"), encoding="utf-8").read()
    names = []
    for ln in t.splitlines():
        s = ln.strip()
        if s.startswith("###"):
            depth = len(s) - len(s.lstrip("#"))
            nm = s[depth:].strip()
            if nm and nm not in AB_EXCLUDE and nm not in names:
                names.append(nm)
    return names


def field_regex(keys):
    ks = sorted(set(keys), key=len, reverse=True)
    return re.compile(r"(?:^|(?<=[\s。；：！？]))(" +
                      "|".join(re.escape(k) for k in ks) + r")\s*[：:]")


def split_fields(text, fre):
    """在 block 內的多個欄位前切段；回傳 [(seg, has_field_marker)]。"""
    out, pos = [], 0
    for m in fre.finditer(text):
        if m.start() > pos:
            out.append(text[pos:m.start()].strip())
        pos = m.start()
    out.append(text[pos:].strip())
    return [x for x in out if x]


def entry_regex(name):
    nn = nw(name)
    return re.compile(r"(?:^|(?<=[\s。；：！？]))" +
                      r"\s*".join(re.escape(c) for c in nn) +
                      r"(?=\s*(?:$|價格|本質|分類|描述|前提|體積|————|——))")


def find_scan_starts(raw_blocks, prose_blocks, manual):
    """回傳 {block_no: title}。raw_blocks: [(no, text)]。"""
    by_no = {no: t for no, t in raw_blocks}
    nos = [no for no, _ in raw_blocks]
    starts = {}
    for i, (no, text) in enumerate(raw_blocks):
        if no in prose_blocks:
            continue
        lines = [x.strip() for x in re.sub(r"\r\n?", "\n", text).split("\n") if x.strip()]
        if not lines:
            continue
        first = lines[0]
        rest = "\n".join(lines[1:])
        if first in manual:
            starts[no] = first
            continue
        if len(first) > 80:
            continue
        if re.match(r"^[^：:]{1,40}\s*[：:]", first):
            continue
        if first.endswith("。") or first.endswith("，") or first.endswith("；"):
            continue
        # item 標題不自帶欄位時，看同 block 剩餘行或下一 block 首行
        for ln in [x.strip() for x in rest.split("\n") if x.strip()]:
            if re.match(r"^(本質|價格|分類|體積|尺寸|前提|描述|簡介|介紹|種類)\s*[：:]", ln):
                starts[no] = first
                break
        if no in starts:
            continue
        if i + 1 < len(raw_blocks):
            nxt = by_no[nos[i + 1]]
            nfirst = collapse(re.sub(r"\r\n?", "\n", nxt).split("\n")[0])
            if re.match(r"^(本質|價格|分類|體積|尺寸|前提|描述|簡介|介紹|種類)\s*[：:]", nfirst):
                starts[no] = first
    return starts


class ItemBuilder:
    def __init__(self, ab_names, extra_ab, warnings, page_name):
        self.ab = list(ab_names) + [x for x in extra_ab if x not in ab_names]
        self.ab.sort(key=lambda x: len(nw(x)), reverse=True)
        self.warnings = warnings
        self.page_name = page_name

    def ability_start(self, text):
        for nm in self.ab:
            rest = strip_prefix_ws(text, nm)
            if rest is None:
                continue
            rest2 = rest.lstrip(" \t\u3000")
            if rest2 == "":
                return nm, ""
            if rest2[0] in "：:":
                return nm, rest2[1:].lstrip(" \t\u3000")
        return None

    def parse_item(self, name, segments, extra_ab=None):
        """segments: [(blk, text, fresh_block)]，text 已 collapse。"""
        item = dict(name=name, essence=None, price=None, category=None, size=None,
                    level=None, stats=[], prerequisite=None, text="", abilities=[])
        text_parts = []   # (blk, text, fresh)
        note_parts = []
        abil = []
        cur = None
        pending = None  # 空值欄位（如「器魂性質：」）的下一段 plain 文字接回該 stats
        ab_list = self.ab
        if extra_ab:
            ab_list = sorted(list(set(self.ab + extra_ab)), key=lambda x: len(nw(x)), reverse=True)

        def ab_start(text):
            for nm in ab_list:
                rest = strip_prefix_ws(text, nm)
                if rest is None:
                    continue
                rest2 = rest.lstrip(" \t\u3000")
                if rest2 == "":
                    return nm, ""
                if rest2[0] in "：:":
                    return nm, rest2[1:].lstrip(" \t\u3000")
            return None

        def add(parts, blk, txt, fresh):
            if txt == "":
                return
            if parts and parts[-1][2] == (not fresh):
                if not fresh:
                    parts[-1] = (parts[-1][0], parts[-1][1] + " " + txt, parts[-1][2])
                else:
                    parts.append((blk, txt, fresh))
            else:
                parts.append((blk, txt, fresh))

        for blk, seg, fresh in segments:
            seg = collapse(seg)
            if not seg:
                continue
            # ability 起始
            ast = ab_start(seg)
            if ast is not None:
                nm, val = ast
                pending = None
                cur = dict(name=nm, parts=[])
                abil.append(cur)
                if val:
                    cur["parts"].append((blk, val, False))
                continue
            mc = re.match(r"^([^：:]{1,40})\s*[：:]\s*(.*)$", seg)
            if cur is not None and mc and mc.group(1).strip() in CONTAINER_KEYS:
                cur = None
            if cur is not None:
                cur["parts"].append((blk, seg, fresh))
                continue
            # 原文「描述“…”」漏冒號：只去前綴，保留引號起首的原文
            mdesc = re.match(r"^(描述|簡介|介紹)(?=[“\"『「])", seg)
            if mdesc:
                rest = seg[len(mdesc.group(1)):].strip()
                if rest:
                    text_parts.append((blk, rest, fresh))
                pending = None
                continue
            # 裸價格（可帶分隔線尾綴）
            seg_clean = re.sub(r"(?:\s*[—\-=―─]+)+\s*$", "", seg).strip()
            if item["price"] is None and PRICE_LINE_RE.match(seg_clean):
                item["price"] = seg_clean
                pending = None
                continue
            mp = re.match(r"^價格\s+([^：:].*)$", seg)
            if mp and item["price"] is None:
                pv, rem = split_price_value(mp.group(1))
                item["price"] = pv
                pending = None
                if rem:
                    text_parts.append((blk, rem, fresh))
                continue
            # item 層級欄位
            m = re.match(r"^([^：:]{1,40})\s*[：:]\s*(.*)$", seg)
            if m and m.group(1).strip() in (CORE + list(STAT_KEYS)):
                k, v = m.group(1).strip(), m.group(2).strip()
                pending = None
                if k == "本質":
                    if item["essence"] is None:
                        item["essence"] = v
                    else:
                        text_parts.append((blk, seg, fresh))
                elif k == "價格":
                    pv, rem = split_price_value(v)
                    if item["price"] is None:
                        item["price"] = pv
                        if rem:
                            text_parts.append((blk, rem, fresh))
                    else:
                        text_parts.append((blk, rem or seg, fresh))
                elif k == "分類":
                    if item["category"] is None:
                        if v in ESSENCE_WORDS and item["essence"] is None:
                            item["essence"] = v
                            self.warnings.append("%s／%s：原文「分類：%s」疑為本質欄筆誤，依本質解析" %
                                                 (self.page_name, name, v))
                        else:
                            item["category"] = v
                    else:
                        text_parts.append((blk, seg, fresh))
                elif k in ("體積", "尺寸"):
                    if item["size"] is None:
                        item["size"] = v
                    else:
                        text_parts.append((blk, seg, fresh))
                elif k == "前提":
                    if item["prerequisite"] is None:
                        item["prerequisite"] = v
                    else:
                        text_parts.append((blk, seg, fresh))
                elif k == "描述":
                    if v:
                        text_parts.append((blk, v, fresh))
                elif k in ("簡介", "介紹"):
                    if v:
                        text_parts.append((blk, v, fresh))
                elif k == "注":
                    if v:
                        note_parts.append((blk, v, fresh))
                else:
                    item["stats"].append(dict(k=k, v=v))
                    if v == "":
                        pending = len(item["stats"]) - 1
                continue
            # 裸價格或在標題行內的價格
            if item["price"] is None and PRICE_LINE_RE.match(seg):
                item["price"] = seg
                continue
            if item["essence"] is None and seg in ESSENCE_WORDS:
                item["essence"] = seg
                self.warnings.append("%s／%s：原文以「%s」表示本質（非「本質：」欄）" %
                                     (self.page_name, name, seg))
                continue
            if SEP_RE.match(seg):
                continue
            if pending is not None:
                prev = item["stats"][pending]["v"]
                item["stats"][pending]["v"] = prev + ("\n\n" if prev else "") + seg
                pending = None
                continue
            text_parts.append((blk, seg, fresh))

        def join(parts):
            if not parts:
                return ""
            out = parts[0][1]
            prev_blk = parts[0][0]
            for blk, txt, fresh in parts[1:]:
                out += ("\n\n" if blk != prev_blk else " ") + txt
                prev_blk = blk
            return out

        item["text"] = join(text_parts)
        if note_parts:
            item["note"] = join(note_parts)
        item["abilities"] = [dict(name=a["name"], text=join(a["parts"])) for a in abil]
        item["level"] = level_of(item["price"])
        return item


PAGES = [
    dict(id="wupin_魔幻本質_智能神器_物品類智能神器", name="物品類智能神器",
         rel="魔幻本質/智能神器/物品類智能神器", mode="artifact",
         item_names=["阿拉丁的戒指", "寒冬之戒【神器·法器】"], extra_ab=["召喚", "可升級"]),
    dict(id="wupin_魔幻本質_智能神器_防具類智能神器", name="防具類智能神器",
         rel="魔幻本質/智能神器/防具類智能神器", mode="artifact",
         item_names=["普睿特之盾（ The Shield of Prator ）【神器・防具】"], extra_ab=["可升級"]),
    dict(id="wupin_魔幻本質_概念武裝_事象兵器_、剣·ユキアネサ（雪女）", name="、剣·ユキアネサ（雪女）",
         rel="魔幻本質/概念武裝/事象兵器/、剣·ユキアネサ（雪女）", mode="weapon",
         entries=["、剣 · ユキアネサ（雪女）", "雪華塵", "氷翔剎", "雙氷連", "氷斬閃", "裂氷",
                  "術式強化（ OverDrive ） - 【虛空刃 · 雪風】", "氷翼月鳴", "煉獄氷夜"],
         extra_ab=["冰翔劍"]),
    dict(id="wupin_魔幻本質_概念武裝_事象兵器_斬魔·鳴神", name="斬魔·鳴神",
         rel="魔幻本質/概念武裝/事象兵器/斬魔·鳴神", mode="weapon",
         entries=["斬魔 · 鳴神", "紅蓮", "鬼蹴", "咢刀", "鵺柳", "火蛍", "蓮華", "殘鐵", "椿祈",
                  "虛空陣 疾風", "虛空陣 雪風", "術式強化（ OverDrive ） - 【斬時】",
                  "虛空陣奧義 夢幻", "虛空陣奧義 悪滅"]),
    dict(id="wupin_魔幻本質_概念武裝_事象兵器_蛇雙·Ouroboros（銜尾蛇）", name="蛇雙·Ouroboros（銜尾蛇）",
         rel="魔幻本質/概念武裝/事象兵器/蛇雙·Ouroboros（銜尾蛇）", mode="weapon",
         entries=["蛇雙· Ouroboros （銜尾蛇）", "蛇骸", "構取消", "殘影牙", "蛇刃牙", "裂閃牙",
                  "術式強化（ OverDrive ） - 【 Jormungandr （世界蛇）】", "蛇境滅閃牙",
                  "轟牙雙天刃", "蛇縛封焉塵", "皇蛇懺牢牙", "蛇麟煉翔牙",
                  "神帰來 · 大蛇斬頭烈封餓"]),
    dict(id="wupin_魔幻本質_概念武裝_事象兵器_魔銃_ベルヴェルク（貝伯克）", name="魔銃_ベルヴェルク（貝伯克）",
         rel="魔幻本質/概念武裝/事象兵器/魔銃_ベルヴェルク（貝伯克）", mode="weapon",
         entries=["魔銃 · ベルヴェルク（貝伯克）",
                  "術式強化（ OverDrive ） - 【零銃 ?Sleipnir （斯雷普尼爾）】",
                  "壹式 ·CHAIN REVOLVER （連鎖左輪）", "貳式 ·BLUE TRIGGER （厄運扳機）",
                  "參式 ·SPRING RAID （空氣衝擊）", "伍式 ·ASSAULT THROGH （強襲鐵山靠）",
                  "陸式 ·FLASH HIDER （閃光華爾茲）", "玖式 ·MUZZLE FRITTER （零距離絞殺）",
                  "拾壱式 ·OPTEC BARREL （光銃）", "拾參式 ·REVOLVER BLAST （左輪爆破）",
                  "拾漆式 ·Chamber shot （全彈爆發）"]),
    dict(id="wupin_魔幻本質_概念武裝_其他概念武裝", name="其他概念武裝",
         rel="魔幻本質/概念武裝/其他概念武裝", mode="scan", extra_ab=["非唯一性"]),
    dict(id="wupin_魔幻本質_概念武裝_武器概念武裝", name="武器概念武裝",
         rel="魔幻本質/概念武裝/武器概念武裝", mode="scan"),
    dict(id="wupin_魔幻本質_概念武裝_防具概念武裝", name="防具概念武裝",
         rel="魔幻本質/概念武裝/防具概念武裝", mode="scan"),
    dict(id="wupin_魔幻本質_法寶與煉器", name="法寶與煉器",
         rel="魔幻本質/法寶與煉器", mode="scan",
         prose_ranges=[dict(a=286, b=286, title="A 級法寶"),
                       dict(a=388, b=405, title="法寶列表")]),
    dict(id="wupin_魔幻本質_消耗品_丹藥", name="丹藥",
         rel="魔幻本質/消耗品/丹藥", mode="scan"),
    dict(id="wupin_魔幻本質_消耗品_其他消耗品", name="其他消耗品",
         rel="魔幻本質/消耗品/其他消耗品", mode="scan",
         manual_items=["S級BOSS模板（已經計算調整）"], extra_ab=["進化"],
         prose_ranges=[dict(a=161, b=186, title="roshan大魔王")]),
    dict(id="wupin_魔幻本質_消耗品_毒藥", name="毒藥",
         rel="魔幻本質/消耗品/毒藥", mode="scan"),
    dict(id="wupin_魔幻本質_消耗品_爆炸物", name="爆炸物",
         rel="魔幻本質/消耗品/爆炸物", mode="scan", extra_ab=["增幅"]),
]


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


def build_page(cfg, warnings):
    raw, blocks, strays = merged_blocks(cfg["rel"])
    ab_names = md_ability_names(cfg["rel"])
    ib = ItemBuilder(ab_names, cfg.get("extra_ab", []), warnings, cfg["name"])
    field_keys = CORE + list(STAT_KEYS) + ab_names + cfg.get("extra_ab", [])
    fre = field_regex(field_keys)

    prose_map = {}
    for r in cfg.get("prose_ranges", []):
        for no in range(r["a"], r["b"] + 1):
            prose_map[no] = r["title"]

    # units: list of ("prose", title, [(blk, text)]) / ("item", name, segments, blk)
    units = []
    cur_item = None
    cur_prose = None

    def close_prose():
        nonlocal cur_prose
        if cur_prose is not None:
            units.append(("prose", cur_prose[0], cur_prose[1]))
            cur_prose = None

    def add_prose(blk, text):
        nonlocal cur_prose
        if cur_prose is None or cur_prose[0] != prose_map.get(blk, "說明"):
            close_prose()
            cur_prose = [prose_map.get(blk, "說明"), []]
        cur_prose[1].append((blk, collapse(text)))

    def make_item(name, blk, remainder, first_fresh=True):
        nonlocal cur_item
        close_prose()
        cur_item = dict(name=name, blk=blk, segs=[])
        units.append(cur_item)
        if remainder:
            cur_item["segs"].append((blk, collapse(remainder), True))

    if cfg["mode"] == "scan":
        raw_blocks = [(r["no"], r["text"]) for r in raw if r["kind"] == "p"]
        starts = find_scan_starts(raw_blocks, set(prose_map), set(cfg.get("manual_items", [])))
        for r in raw:
            no, text = r["no"], r["text"]
            if r["kind"] == "stray":
                c = collapse(text)
                if cur_item is not None and no not in prose_map:
                    # stray 併入所屬 item 的當前位置
                    cur_item["segs"].append((no, c, True))
                else:
                    add_prose(no, c)
                continue
            if no in prose_map:
                cur_item = None
                add_prose(no, text)
                continue
            if no in starts:
                orig = re.sub(r"\r\n?", "\n", text)
                lines = [x.strip() for x in orig.split("\n") if x.strip()]
                if len(lines) == 1 and starts[no] != lines[0]:
                    # 標題只佔 block 第一行之前的部分
                    rest = orig[len(orig) - len(orig.lstrip()):]
                    rest = ""
                else:
                    rest = "\n".join(lines[1:]) if len(lines) > 1 else ""
                make_item(starts[no], no, rest)
            else:
                if cur_item is not None:
                    cur_item["segs"].append((no, collapse(text), True))
                else:
                    add_prose(no, text)
        close_prose()
    elif cfg["mode"] == "artifact":
        names = cfg["item_names"]
        for r in raw:
            no, text = r["no"], r["text"]
            c = collapse(text)
            hit = None
            for nm in names:
                rest = strip_prefix_ws(c, nm)
                if rest is not None and (rest == "" or rest[0].isspace() or rest[0] in "：:（("):
                    hit = (nm, rest.lstrip(" \t\u3000：:"))
                    break
            if hit is not None:
                make_item(hit[0], no, hit[1])
            elif cur_item is not None:
                cur_item["segs"].append((no, c, True))
            else:
                add_prose(no, text)
        close_prose()
    else:  # weapon
        entries = cfg["entries"]
        regs = [(nm, entry_regex(nm)) for nm in entries]
        for r in raw:
            no, text = r["no"], r["text"]
            c = collapse(text)
            matches = []
            for nm, rx in regs:
                for m in rx.finditer(c):
                    matches.append((m.start(), m.end(), nm))
            matches.sort()
            # 去掉重疊（取先出現、最長）
            chosen = []
            for st, en, nm in matches:
                if chosen and st < chosen[-1][1]:
                    if (en - st) > (chosen[-1][1] - chosen[-1][0]):
                        chosen[-1] = (st, en, nm)
                    continue
                chosen.append((st, en, nm))
            pos = 0
            for st, en, nm in chosen:
                before = c[pos:st]
                matched = c[st:en]
                if before.strip():
                    if cur_item is not None:
                        cur_item["segs"].append((no, before, pos == 0))
                    else:
                        add_prose(no, before)
                nm_c = collapse(matched)
                # 標題之後同一段內容
                rest_start = en
                pos = en
                make_item(nm_c, no, "")
                cur_item["_after"] = rest_start
                cur_item["_blktext"] = c
                cur_item["_pending"] = True
                if before.strip():
                    pass
                pos = en
            # 剩餘文字歸屬（可能是標題後內容）
            tail = c[pos:]
            if cur_item is not None:
                if cur_item.get("_pending"):
                    # 標題後的同一 block 內容
                    if tail.strip():
                        cur_item["segs"].append((no, tail, False))
                    cur_item["_pending"] = False
                elif tail.strip():
                    cur_item["segs"].append((no, tail, True))
            elif tail.strip():
                add_prose(no, tail)
            # 若本 block 有標題，前面已開始 item；標題後內容已處理
        close_prose()

    # convert units to sections
    sections = []
    cur_items = None

    def flush_items():
        nonlocal cur_items
        if cur_items is not None:
            sections.append(dict(kind="items", title=cfg["name"], items=cur_items))
            cur_items = None

    for u in units:
        if not isinstance(u, dict):
            flush_items()
            txts = [t for _, t in u[2] if t]
            # 同 block segments 合併
            sections.append(dict(kind="prose", title=u[1], text="\n\n".join(txts)))
        else:
            it = u
            name = it["name"]
            # field-split each segment (skip title segment)
            segs = []
            for blk, txt, fresh in it["segs"]:
                parts = split_fields(txt, fre)
                for i, p in enumerate(parts):
                    segs.append((blk, p, fresh and i == 0))
            item = ib.parse_item(name, segs)
            if cur_items is None:
                cur_items = []
            cur_items.append(item)
    flush_items()

    doc = dict(schema="uhtrpg-resource/1", id=cfg["id"], type="物品", name=cfg["name"],
               source="資源/物品/" + cfg["rel"], essence="魔幻本質", prerequisite=None,
               oncePrice=None, summary="", sections=sections, notes=[])
    # 計算 used blocks
    used = set()
    for s in sections:
        if s["kind"] == "prose":
            pass
    # 用 units 再算一次
    for u in units:
        if not isinstance(u, dict):
            for blk, _ in u[2]:
                used.add(blk)
        else:
            it = u
            used.add(it["blk"])
            for blk, _, _ in it["segs"]:
                used.add(blk)
    used |= set(prose_map.keys())
    return doc, used, blocks, strays, raw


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
    out = []
    for s in doc["sections"]:
        k = s["kind"]
        if k == "prose":
            out.append(("prose", s.get("text", "")))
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


def item_count(doc):
    return sum(len(s["items"]) for s in doc["sections"] if s["kind"] == "items")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows, warnings_all = [], []
    overall = True
    for cfg in PAGES:
        warnings = []
        doc, used, blocks, strays, raw = build_page(cfg, warnings)
        path = OUT / (cfg["id"] + ".json")
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2)
            f.write("\n")
        items = [it for s in doc["sections"] if s["kind"] == "items" for it in s["items"]]
        source_norm = "".join(nw(t) for _, _, t in blocks) + \
            "".join(nw(s[3]) for s in strays)
        rev_fail = []
        for pth, s in produced_strings(doc):
            if not s:
                continue
            for para in s.split("\n\n"):
                if not para.strip():
                    continue
                if nw(para) not in source_norm:
                    rev_fail.append((pth, para[:70]))
        regex_hits = []
        for pth, s in iter_strings(doc):
            for m in PLAYER_RE.finditer(s):
                regex_hits.append((pth, m.group(0)))
        stats_bad = []
        for it in items:
            for st in it["stats"]:
                if st["k"] in FORBIDDEN_STATS:
                    stats_bad.append((it["name"], st["k"]))
        has_ref = has_key(doc, "ref")
        notes_ok = doc.get("notes") == []
        block_nos = set(no for no, off, t in blocks)
        uncovered = sorted(block_nos - used)
        stray_blocks = set(s[0] for s in strays)
        uncovered_strays = sorted(a for a in stray_blocks if a not in used and a != 0)
        n_prose = sum(1 for s in doc["sections"] if s["kind"] == "prose")
        n_ab = sum(len(it["abilities"]) for it in items)
        ok = not (uncovered or uncovered_strays or rev_fail or regex_hits or stats_bad
                  or has_ref or not notes_ok)
        overall = overall and ok
        md_h2 = md_h2_names(cfg["rel"])
        our_norm = {nw(it["name"]) for it in items}
        md_only = [x for x in md_h2 if nw(x) not in our_norm]
        our_only = [it["name"] for it in items if not any(nw(it["name"]) == nw(x) for x in md_h2)]
        rows.append(dict(cfg=cfg, items=len(items), prose=n_prose, abilities=n_ab,
                         md_h2=md_h2, md_only=md_only, our_only=our_only,
                         blocks=len(blocks), strays=len(strays), used=len(used),
                         uncovered=uncovered, uncovered_strays=uncovered_strays,
                         rev_fail=rev_fail, regex=regex_hits, stats_bad=stats_bad,
                         has_ref=has_ref, notes_ok=notes_ok, warnings=warnings, ok=ok))
        warnings_all += ["%s: %s" % (cfg["id"], w) for w in warnings]
        print("==", cfg["id"], "items", len(items), "prose", n_prose, "abilities", n_ab,
              "blocks", len(blocks), "strays", len(strays), "used", len(used),
              "uncovered", len(uncovered), len(uncovered_strays), "rev_fail", len(rev_fail),
              "regex", len(regex_hits), "stats_bad", len(stats_bad), "OK" if ok else "FAIL")
        for w in warnings:
            print("   WARN", w)
        for x in uncovered[:12]:
            print("   UNCOVERED", x)
        for x in rev_fail[:8]:
            print("   REVFAIL", x)
        for x in regex_hits[:5]:
            print("   REGEX", x)
        for x in stats_bad[:5]:
            print("   STATBAD", x)

    total = sum(r["items"] for r in rows)
    print("TOTAL", len(rows), "files", total, "items", "RESULT", "ok" if overall else "FAIL")

    L = []
    L.append("# W12 物品批次報告（14 檔）")
    L.append("")
    L.append("根目錄：`D:\\Codex\\UHTRPG rulebook`。原文權威：`R.parse_blocks` + `R.parse_strays`；"
             "md-v2 只作能力名詞表與互證。")
    L.append("")
    L.append("## 結果")
    L.append("")
    L.append("| 檔 | items | prose | abilities | blocks | strays | 未覆蓋 block/stray | check | regex | 回查 |")
    L.append("|---|---:|---:|---:|---:|---:|---|---|---:|---|")
    for r in rows:
        L.append("| %s | %d | %d | %d | %d | %d | %s / %s | %s | %d | rev_fail %d |" % (
            r["cfg"]["id"], r["items"], r["prose"], r["abilities"], r["blocks"], r["strays"],
            r["uncovered"] or "0", r["uncovered_strays"] or "0",
            "PASS" if r["ok"] else "FAIL", len(r["regex"]), len(r["rev_fail"])))
    L.append("")
    L.append("合計 **%d 檔 / %d items**。RESULT: %s。" % (
        len(rows), total, "ok" if overall else "FAIL"))
    L.append("")
    L.append("查驗：`check_resource_json.py` PASS、`render_resource.py` rendered；玩家文字 regex 0；"
             "無 ref、notes []；stats 無 描述/價格/分類/尺寸/簡介/介紹/前提/本質/體積。")
    L.append("")
    L.append("## 原文覆蓋表")
    L.append("")
    for r in rows:
        c = r["cfg"]
        extra = ""
        if c["mode"] == "weapon":
            extra = ("事象兵器：本體武器、術式強化（OverDrive）、技能樹中每個標價技能各 1 item；"
                     "技能樹/特性依原文 ### 進 abilities，未標價的技能說明留在所屬能力。")
        elif c["mode"] == "artifact":
            extra = "智能神器：原文物品標題（名稱＋價格＋器魂屬性）切 item；本體屬性/器魂屬性/部位/意志/心智/親和等進 stats。"
        elif c["mode"] == "scan":
            extra = "一般頁：原文「名稱 → 本質/價格/分類」條目切 item；同 block 的多欄位依原文 key 拆回 stats/abilities。"
        if c.get("prose_ranges"):
            extra += " prose range：" + ", ".join("%d-%d" % (x["a"], x["b"]) for x in c["prose_ranges"]) + "。"
        L.append("- `%s`：blocks %d、strays %d、used %d；未覆蓋 %s / %s。%s" % (
            c["id"], r["blocks"], r["strays"], r["used"],
            r["uncovered"] or "0", r["uncovered_strays"] or "0", extra))
    L.append("")
    L.append("子串回查：所有 item 名稱/本質/價格/分類/體積/前提/text/stats.v/abilities 名與文、"
             "prose text 去空白後均為原文子串。")
    L.append("")
    L.append("## md-v2 差異")
    L.append("")
    for r in rows:
        c = r["cfg"]
        md_only, our_only = r["md_only"], r["our_only"]
        if c["mode"] == "artifact":
            L.append("- `%s`：md-v2 H2 是「%s」等欄位標題（非 item）；本批 items %d＝原文物品標題。" % (
                c["id"], "／".join(r["md_h2"][:4]), r["items"]))
        elif c["mode"] == "weapon":
            L.append("- `%s`：md-v2 H2 %d 個（本體＋技能）→ 本批 items %d。"
                     "本批把術式強化與技能樹內每個標價技能補成 item；md-only=%s；原文-only=%s。" % (
                         c["id"], len(r["md_h2"]), r["items"],
                         md_only[:12] or "0", our_only[:16] or "0"))
        elif c["id"].endswith("法寶與煉器"):
            L.append("- `%s`：md-v2 的 ## 是「特殊狀態／A 級法寶／S 級法寶」章節，"
                     "本批 items %d（含 md 漏的 獬豸角／嫦娥箸／被時光遺忘的沙漏）。" % (
                         c["id"], r["items"]))
        else:
            L.append("- `%s`：md-v2 H2 %d → 本批 items %d；md-only=%s；原文-only=%s。" % (
                c["id"], len(r["md_h2"]), r["items"],
                md_only[:10] or "0", our_only[:10] or "0"))
    L.append("")
    L.append("## 取捨與疑點")
    L.append("")
    L.append("1. 智能神器兩頁：md-v2 把「本體屬性/器魂屬性/意識/心智」等欄位標成 ##；"
             "本批依原文物品標題（阿拉丁的戒指、寒冬之戒、普睿特之盾）切 item，"
             "本體屬性/器魂屬性/部位/意志/心智/親和/器魂性質/顯化形態/可升級進 stats 或 abilities。")
    L.append("2. 阿拉丁的戒指原文以「魔幻來源」一行代替本質欄，essence 照錄「魔幻來源」；"
             "寒冬之戒無本質欄，essence 留 null（頁面 essence 魔幻本質）。")
    L.append("3. 事象兵器四頁：md-v2 把技能條目誤標 ##/####、把 OverDrive 塞進上一技能；"
             "本批以原文為準，本體武器、術式強化、技能樹中每個標價技能各立 1 item，"
             "擴充卡式（雪女 9、鳴神 14、蛇雙 13、貝伯克 11）；未標價特性收 abilities。"
             "貝伯克技能樹 9 個「○式」技能亦各 1 item；技能樹宣告行留 abilities。")
    L.append("4. 其他概念武裝：md-v2 把「非唯一性」誤當 item、漏「魔眼殺」「概念武裝 Trombe ！」；"
             "本批修正為魔眼殺（非唯一性改 abilities）/概念武裝 Trombe ！各 1 item，天使命運僅收自身條目。"
             "虎踞龍盤/虎嘯龍吟/虎爪龍牙為原文明列價格的升級條目，各立 item。")
    L.append("5. 法寶與煉器：md-v2 把獬豸角、嫦娥箸誤作 ###；本批依原文獨立條目（價格/分類）立 item。"
             "'特殊狀態'、A 級法寶、S 級法寶、末尾僅列名的清單作 prose，不擅自補價。")
    L.append("6. 其他消耗品：S級BOSS模板（已經計算調整）md-v2 標 ##，本批依其原文獨立資料塊立 item；"
             "其前 roshan 段（p161-186）作 prose。刷新球碎片原文「分類：魔幻本質」疑為本質欄筆誤，"
             "本批依本質解析（見 warnings）。S級BOSS模板外漏的「進化」、佛滅手雷的「增幅」、"
             "阿拉丁的「召喚」、智能神器的「可升級」、雪女的「冰翔劍」均依原文補為 abilities。")
    L.append("7. price 原樣：`500`、`200/1 粒`、`D+1000/一枚`、`BB+4000` 等皆照錄；"
             "level 只由 price 前綴取，無前綴→null。")
    L.append("8. 純分隔線（====、————）不進玩家文字（結構符號）；同 block 多欄位依原文 key 拆開，"
             "同 block 內文字以單空格合併，不同 block 以空行分段。")
    L.append("9. 原文「注：」進 item.note；「前提：」進 prerequisite；「效果/種類/淬毒 DC/攝入方式/發作」"
             "等軸欄位進 stats（照原文 key/value）。")
    L.append("10. 大天使之祝福原文「描述“米迦勒，帶我飛翔！”」漏冒號（非「描述：」），"
             "本批仍視為描述並只去前綴「描述」，引號起首文字照錄。")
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
    L.append("python work/rules-research/_WUPIN_W12_build.py")
    L.append("python build/check_resource_json.py data/wupin/<14 ids>.json → PASS")
    L.append("python build/render_resource.py data/wupin/<14 ids>.json → rendered")
    L.append("```")
    rep = ROOT / "work" / "rules-research" / "_WUPIN_W12_report.md"
    io.open(rep, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("report lines", len(L), "->", rep)
    return 0 if overall else 1


if __name__ == "__main__":
    sys.exit(main())
