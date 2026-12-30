# -*- coding: utf-8 -*-
"""物品 W2 builder（7 檔）。

原文權威：R.parse_blocks + R.parse_strays。md-v2 只用於特性名詞表/欄位回查；
item 名單逐頁明列（md-v2 的 ## 有漏、有假 item，不能當作 item 權威）。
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

CORE = {
    "本質", "價格", "分類", "體積", "尺寸", "前提", "描述", "簡介", "介紹", "注",
}

STAT_KEYS = {
    "武器基本屬性", "武器特殊屬性", "武器基礎屬性", "盔甲基本屬性", "盔甲特殊屬性",
    "耗能", "能耗", "升級", "認主", "套裝", "專長", "屬性增強", "武器系統", "重武器",
    "防禦", "生命", "生命值", "攻擊", "體積調整", "特殊", "效果", "需求", "前置", "增幅",
    "非封閉", "武器", "盔甲", "頭盔", "攻擊類型", "專業", "載具本質", "載具類型", "出力",
    "載員", "能源", "速度", "護甲", "硬度", "裝甲值", "裝甲", "機動", "成員", "動力",
    "基本速度", "最高速度", "基礎速度", "重量", "結構", "基礎防禦", "基礎防禦值",
    "載員情況", "乘員", "特性", "武器傷害", "武器傷害類型", "移動能力", "加速度",
    "靈活性", "關鍵詞", "改造", "HP", "ＨＰ", "範圍", "規則", "其他裝備", "附加裝置",
    "額外系統", "技術諸元", "載具特性", "物品屬性", "基礎屬性", "特殊屬性", "操縱範圍",
    "機動性",
}

# 只對這類欄位做「同一行多欄位」切分（描述/能力文字不切）。
SPLIT_KEYS = {
    "體積", "生命", "生命值", "裝甲值", "硬度", "速度", "加速度", "機動性",
    "出力", "機動", "載員", "載員情況", "成員", "護甲", "結構", "重量",
    "基礎防禦", "基礎防禦值", "能源", "特性", "乘員", "武器系統",
}

# md-v2 把部分欄位行也標成 ###；這些其實是 item stats，不是特性。
FORCE_STAT_NAMES = {"基礎屬性", "特殊屬性", "裝甲值", "基礎防禦值", "操縱範圍"}

# 這些欄位的值可能換行續寫（原文一個欄位多行）。
MULTILINE_FIELDS = STAT_KEYS | {"本質", "價格", "分類", "體積", "尺寸", "前提"}

# 原文沒有欄位名、但屬於上一欄位的續行（多半因 HTML <br> 造成）。
SPLIT_ALLOWED_RE = re.compile(r"^(?:" + "|".join(
    re.escape(k) for k in sorted(SPLIT_KEYS, key=len, reverse=True)
) + r")\s*[:：]")


def nw(s):
    return re.sub(r"[\s\u3000]+", "", s)


def level_of(price):
    if not price:
        return None
    p = re.sub(r"[\s\u3000]+", "", price)
    if "無支線" in p:
        return "無支線"
    m = re.match(r"^([A-Za-zＡ-Ｚａ-ｚ]+)[＋+]", p)
    if not m:
        return None
    trans = str.maketrans(
        "ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ",
        "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz",
    )
    return m.group(1).translate(trans).upper()


def is_decor(s):
    return bool(re.fullmatch(r"[=\-—_·．.\s]+", s))


def clean_val(s):
    s = s.strip()
    s = re.sub(r"\s*=+\s*$", "", s).strip()
    return s


def join_pieces(pieces):
    """pieces: [(block_uid, text)]；同段單空格、跨段 \n\n。"""
    if not pieces:
        return ""
    out = pieces[0][1]
    for i in range(1, len(pieces)):
        sep = " " if pieces[i][0] == pieces[i - 1][0] else "\n\n"
        out += sep + pieces[i][1]
    return out


def parse_md(rel):
    """md-v2 的 ###+ 標題作特性名詞表；回傳 (ability_names, internal, order)。"""
    t = io.open(ROOT / "md-v2" / "資源" / "物品" / (rel + ".md"), encoding="utf-8").read()
    names = []
    internal = {}
    cur = None
    for ln in t.splitlines():
        s = ln.strip()
        if not s:
            continue
        if s.startswith("#"):
            depth = len(s) - len(s.lstrip("#"))
            if depth >= 3:
                cur = s.lstrip("#").strip()
                if cur not in names:
                    names.append(cur)
                internal.setdefault(cur, set())
            else:
                cur = None
            continue
        if cur is None:
            continue
        m = re.match(r"^([^：:]{1,40}?)\s*[:：]\s*(.*)$", s)
        if m:
            internal[cur].add(m.group(1).strip())
    return names, internal


def load_lines(rel):
    """把 blocks + strays 攤平成「行」，並保留來源 block 身分。"""
    blocks = R.parse_blocks("資源/物品/" + rel)
    strays = R.parse_strays("資源/物品/" + rel)
    by_anchor = {}
    for a, k, off, t in strays:
        by_anchor.setdefault(a, []).append(t)
    raw = []  # (pid, kind, text)
    for no, off, t in blocks:
        raw.append(("p%d" % no, "block", t))
        for st in by_anchor.pop(no, []):
            raw.append(("stray@%d" % no, "stray", st))
    for a in sorted(by_anchor):
        for st in by_anchor[a]:
            raw.append(("stray@%d" % a, "stray", st))
    lines = []
    uid = 0
    for pid, kind, t in raw:
        t = t.replace("\r\n", " ").replace("\r", " ")
        for ln in t.split("\n"):
            ln = ln.strip()
            # 原文的 ==== 分隔線有時與下一個 item 名黏在同一行；分隔線不是正文。
            ln = re.sub(r"^={3,}\s*", "", ln).strip()
            if not ln:
                continue
            lines.append(dict(uid=uid, pid=pid, kind=kind, text=ln, decor=is_decor(ln)))
            uid += 1
    return lines, blocks, strays


CORE_MAP = {
    "本質": "essence", "價格": "price", "分類": "category", "體積": "size", "尺寸": "size",
    "前提": "prerequisite", "描述": "text", "簡介": "text", "介紹": "text", "注": "note",
}


def field_line(text):
    """回傳 (key, value)；欄位名限制 1~30 字，避免把含冒號的長句誤判為欄位。"""
    m = re.match(r"^\s*([^：:]{1,30}?)\s*[:：]\s*(.*)$", text)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    # 原文有「描述；」誤用分號的例子（彈指紅顏老）。
    m = re.match(r"^\s*(描述|簡介|介紹)\s*[；;]\s*(.*)$", text)
    if m:
        return m.group(1), m.group(2).strip()
    return None


def split_multi(k, v):
    """拆「體積：3，生命：30」這類同一行多欄位。只對技術軸切。"""
    if k not in SPLIT_KEYS:
        return [(k, v)]
    keys = sorted(SPLIT_KEYS, key=len, reverse=True)
    pat = re.compile("(" + "|".join(re.escape(x) for x in keys) + r")\s*[:：]")
    cuts = list(pat.finditer(v))
    if not cuts:
        return [(k, v)]
    out = []
    prev = 0
    prev_key = k
    for c in cuts:
        out.append((prev_key, v[prev:c.start()].strip()))
        prev_key = c.group(1)
        prev = c.end()
    out.append((prev_key, v[prev:].strip()))
    return out


ITEM_LISTS = {
    "wupin_特異本質_C級武器": [
        "千羽切", "白觸發之刃", "C-14滅狐突擊步槍", "空壓殺", "屠龍刀", "倚天劍",
        "彈指紅顏老", "一之村正 _ 瓶頸割", "無名太刀_「風火林山」",
        "Blaster launchers （光束發射器）", "左輪 - 撒瑪利亞人 (theSamaritan)",
        "20mm 大口徑手槍彈", "聖彈", "爆裂槍", "粉紅毛毛兔", "薄刀·針", "粉筆盒",
        "來福標槍", "路德維希步槍", "SCP — 127 活體槍", "單晶雲母絲手套",
        "野獸切割刀", "紫霞之濤", "神刀天泣", "朱厭", "雷電錘", "聖劍", "靈能杖",
        "斬刀－‘鈍", "毒刀?鍍", "千刀?鎩", "炎刀?銃", "雙刀?錘", "悪刀?鐚",
        "王刀?鋸", "誠刀?銓", "朝露", "明肌雪", "反物質合金重劍", "加農炮",
        "【 Hell's Ray 】（地獄之光）", "致命刃扇", "靈異護身符", "二之村正 _ 千子",
        "個人搭載用念動浮游炮（飛翼浮游炮）",
    ],
    "wupin_特異本質_C級輔助物品": [
        "Stone Wing （石之翼）", "白前輩的祝福", "賣女孩的小火柴", "蓋伊・福克斯面具",
        "聲音凝固劑", "刀斧手的牛皮靴", "刀斧手的皮質纏手", "從者手錶",
        "輪迴隊員手錶", "吸盤金幣", "微刀・釵（日和號）",
    ],
    "wupin_特異本質_D級輔助物品": [
        "萬能鑰匙", "漆黑的光環", "紋身打印機", "精靈球 / 超級球 / 特級球 / 究極球",
        "球套", "精靈球腰帶", "大師球", "治癒球", "共產主義宣言", "變身戒指",
        "FLAG 物品", "無盡騎槍袋", "夜笠", "白觸發之環", "雙手高舉徽章",
        "電子八卦羅盤", "暗黑幻♂想－帶刺頸圈", "暗黑幻♂想－面罩", "制定式變裝器",
        "亞楠獵人靴", "重力手環腳環", "綠花戒指", "說好話的毛", "人氣偶像戰鬥套裝",
        "海盜的輪盤賭", "太陽公主戒指",
    ],
    "wupin_特異本質_帝具系列": [
        "一斬必殺・村雨", "必中之弓・輝翼", "死者行軍・八房", "惡鬼纏身・操作鎧甲",
        "魔獸變化・百臂巨人", "雷神憤怒・亞得米勒", "修羅化身・貴族戰車",
        "浪漫炮臺・南瓜", "萬里飛翔・莫斯提馬", "千變萬化・交叉之尾",
        "萬物兩斷・消魂", "百獸王化・獅子王", "血液收集・極速吸取",
        "五視萬能（觀察者）", "迴旋斧・貝爾扎克", "變身自在・蓋亞粉底",
        "煉獄招來・路比岡德", "寶石頭飾・依雷斯頓",
    ],
    "wupin_特異本質_成長武器": [
        "物理學聖劍", "升級DD+1000", "升級CC+2000", "升級BB+4000", "共產主義鐵錘",
    ],
    "wupin_特異本質_手錶插件": [
        "主神手錶幻化附魔", "空間儲存插件", "超高性能計算插件", "自爆插件",
        "針劑發射裝置", "變聲裝置", "主神腕錶用插件・存儲空間 RANK ― D",
        "小型空間摺疊裝置",
    ],
    "wupin_特異本質_概念武裝": ["死神之鐮"],
}

# md-v2 的結構異常：概念武裝的 ## 其實是單一物品的子特性；帝具的「帝具適性」是頁首規則。
ABILITY_OVERRIDES = {
    "wupin_特異本質_概念武裝": [
        "特殊加持", "本質改變", "武器增強", "特殊材質", "神兵擊破", "特殊鐮刀", "招式適應",
    ],
}

# 頁首說明（原文 block 號）。其餘頁首只能是頁名/重複本質，否則 builder 警告。
PREFACE = {
    "wupin_特異本質_帝具系列": [
        ("說明", [(3, "描述"), (4, None), (5, None)]),
        ("特殊", [(6, "特殊")]),
        ("帝具適性", [(7, "帝具適性")]),
        ("帝具使的命運", [(8, "帝具使的命運")]),
    ],
    "wupin_特異本質_手錶插件": [
        ("手錶增強組件", [(2, None)]),
    ],
}

# 兩個 item 之間、沒有欄位名的獨立文案（原文位於千羽切之後、白觸發之刃之前）。
FORCE_TEXT_PIDS = {
    "wupin_特異本質_C級武器": {"p%d" % n for n in range(5, 16)},
}

# 即使 md 把後續欄位算進上一個 ### 的內文，這些欄位出現時仍要中斷能力、
# 回到 item 欄位（成長武器「共產主義鐵錘」各升級階段即如此）。
ABILITY_BREAK_KEYS = {
    "wupin_特異本質_成長武器": {"升級", "本質", "描述", "武器基礎屬性", "武器特殊屬性"},
}

PAGES = [
    dict(id="wupin_特異本質_C級武器", name="C級武器", rel="特異本質/C級武器"),
    dict(id="wupin_特異本質_C級輔助物品", name="C級輔助物品", rel="特異本質/C級輔助物品"),
    dict(id="wupin_特異本質_D級輔助物品", name="D級輔助物品", rel="特異本質/D級輔助物品"),
    dict(id="wupin_特異本質_帝具系列", name="帝具系列", rel="特異本質/帝具系列"),
    dict(id="wupin_特異本質_成長武器", name="成長武器", rel="特異本質/成長武器"),
    dict(id="wupin_特異本質_手錶插件", name="手錶插件", rel="特異本質/手錶插件"),
    dict(id="wupin_特異本質_概念武裝", name="概念武裝", rel="特異本質/概念武裝"),
]

# 名稱比對：移除空白後完全相同。來源的裝飾線先略過。
def _name_prefix_match(text, name):
    """若 text 以 name（忽略空白）開頭，回傳 name 後剩下的原文；否則 None。"""
    n = nw(name)
    acc = ""
    for i, ch in enumerate(text):
        if ch.isspace():
            continue
        acc += ch
        if acc == n:
            rest = text[i + 1:].strip()
            if rest == "" or text[i + 1:i + 2].isspace():
                return rest
            return None
        if not n.startswith(acc):
            return None
    return None


def match_item_start(lines, pos, name):
    """從 pos 搜尋 item 名稱行。回傳 (名稱起始行idx, 名稱跨的行數, 同行剩餘欄位) 或 None。"""
    n = nw(name)
    core_field = re.compile(r"^(本質|價格|分類|體積|前提|描述)\s*[:：]")
    for i in range(pos, len(lines)):
        if lines[i]["decor"]:
            continue
        # (1) 名稱與欄位黏在同一行（如「野獸切割刀 本質：特異本質」）。
        rest0 = _name_prefix_match(lines[i]["text"], name)
        if rest0 is not None and rest0 and core_field.match(rest0):
            return i, 1, rest0

        # (2) 名稱單獨一行，或跨 2~3 行；名稱後必須緊接欄位。
        joined = ""
        for k in range(1, 4):
            if i + k - 1 >= len(lines):
                break
            ln = lines[i + k - 1]
            if ln["decor"]:
                continue
            # 不可跨過欄位行去湊名稱
            if field_line(ln["text"]) is not None:
                break
            joined = (joined + " " + ln["text"]).strip() if joined else ln["text"]
            if nw(joined) == n:
                j = i + k
                while j < len(lines) and lines[j]["decor"]:
                    j += 1
                if j < len(lines):
                    nxt = field_line(lines[j]["text"])
                    if nxt and nxt[0] in ("本質", "價格", "分類", "體積", "前提", "描述"):
                        return i, k, ""
                break
    return None


def find_item_starts(lines, names):
    starts = []
    pos = 0
    for nm in names:
        got = match_item_start(lines, pos, nm)
        if got is None:
            raise RuntimeError("找不到 item %r（pos=%d）" % (nm, pos))
        idx, k, rest = got
        starts.append((nm, idx, k, rest))
        pos = idx + k
    return starts


def make_piece_pieces(pieces, uid, text):
    text = clean_val(text)
    if text:
        pieces.append((uid, text))


def parse_item(name, lines, force_text_pids=None):
    force_text_pids = force_text_pids or set()
    item = dict(name=name, essence=None, price=None, category=None, size=None, level=None,
                stats=[], prerequisite=None, text="", abilities=[])
    text_pieces = []
    note_pieces = []
    all_pieces = []       # (uid, text) for reverse check
    consumed = []
    warnings = []
    abil = []
    cur_ab = None
    pending = None        # ('core', key) / ('stat', idx) / None
    last_uid = None

    def close_ab():
        nonlocal cur_ab
        if cur_ab is not None:
            abil.append(cur_ab)
            cur_ab = None

    def add_core(k, v, uid, raw):
        nonlocal pending
        clean = clean_val(v)
        target = CORE_MAP.get(k)
        if target is None:
            return False
        # 「分類：特異本質」是來源把本質欄誤寫成分類（其後另有真正的分類）。
        if k == "分類" and nw(clean) in ("特異本質", "科技本質", "魔幻本質", "自然本質", "特異品質") \
                and item["essence"] is None:
            item["essence"] = nw(clean)
            pending = None
            return True
        # inline HTML 標籤在 R.parse_blocks 會留下空白（「特異 本質」）；本質是分類軸，
        # 依可見文字去除標籤造成的空白。
        if k == "本質" and nw(clean) in ("特異本質", "科技本質", "魔幻本質", "自然本質", "特異品質"):
            clean = nw(clean)
        if target in ("text",):
            if clean:
                text_pieces.append((uid, clean))
                all_pieces.append((uid, clean))
            pending = None
            return True
        if target == "note":
            if clean:
                note_pieces.append((uid, clean))
                all_pieces.append((uid, clean))
            pending = None
            return True
        if target == "size":
            if item["size"] is None:
                item["size"] = clean
            elif clean and clean != item["size"]:
                warnings.append("%s：重複體積 %r（保留 %r）" % (name, clean, item["size"]))
            pending = ("core", "size")
            return True
        if target in ("essence", "price", "category", "prerequisite"):
            if item[target] is None:
                item[target] = clean
                pending = ("core", target)
            elif clean and clean != item[target]:
                warnings.append("%s：重複%s %r（保留 %r）" % (
                    name, k, clean, item[target]))
            else:
                pending = ("core", target)
            return True
        return False

    def add_stat(k, v, uid):
        nonlocal pending
        clean = clean_val(v)
        item["stats"].append(dict(k=k, v=clean))
        all_pieces.append((uid, clean))
        pending = ("stat", len(item["stats"]) - 1)

    def append_continuation(text, uid):
        """把無欄位名續行接到最近一個允許續行的欄位/特性。"""
        nonlocal pending
        clean = clean_val(text)
        if not clean:
            return False
        if cur_ab is not None:
            cur_ab["pieces"].append((uid, clean))
            all_pieces.append((uid, clean))
            return True
        if pending is None:
            return False
        kind, ref = pending
        if kind == "core":
            # 只有空值欄位接受續行（如「體積：\n3」）。非空值後面的無標籤文字
            # 通常是下一個正文段落（如「分類：頭盔」後接外觀描述），不可併入核心值。
            if ref not in ("price", "category", "essence", "prerequisite", "size"):
                return False
            if item[ref] not in (None, ""):
                return False
            item[ref] = clean
            all_pieces.append((uid, clean))
            return True
        if kind == "stat":
            st = item["stats"][ref]
            st["v"] = (st["v"] + " " + clean).strip() if st["v"] else clean
            all_pieces.append((uid, clean))
            return True
        return False

    for ln in lines:
        uid = ln["uid"]
        text = ln["text"].strip()
        if not text or is_decor(text):
            continue
        consumed.append(ln)
        # 少數頁面在兩個 item 之間有獨立的無欄位名設定文案（如千羽切後的白觸發套裝
        # 背景詩）；不是上一個能力的正文，回到 item.text。
        if ln["pid"] in force_text_pids:
            close_ab()
            text_pieces.append((uid, text))
            all_pieces.append((uid, text))
            pending = None
            continue
        f = field_line(text)

        # 無欄位名：能力內續寫；否則接到上一個欄位或正文。
        if f is None:
            if cur_ab is not None:
                cur_ab["pieces"].append((uid, text))
                all_pieces.append((uid, text))
                last_uid = uid
                continue
            # 少數長句把「武器基礎屬性：」黏在描述後面（千羽切）。拆出軸值，前句留 text。
            m = re.match(
                r"^(.*?)(武器(?:基本|特殊|基礎)屬性|盔甲(?:基本|特殊)屬性|基礎屬性|特殊屬性)\s*[:：]\s*(.*)$",
                text,
            )
            if m and m.group(1).strip() and m.group(2) in STAT_KEYS:
                lead = clean_val(m.group(1))
                if lead:
                    text_pieces.append((uid, lead))
                    all_pieces.append((uid, lead))
                add_stat(m.group(2), m.group(3), uid)
                last_uid = uid
                continue
            if not append_continuation(text, uid):
                text_pieces.append((uid, text))
                all_pieces.append((uid, text))
            last_uid = uid
            continue

        k, v = f

        # 能力名（原文通常寫成「特性名：正文」）；md 名稱可能有空白差異。
        if nw(k) in ABILITY_CANON:
            close_ab()
            cur_ab = dict(name=ABILITY_CANON[nw(k)], pieces=[])
            if clean_val(v):
                cur_ab["pieces"].append((uid, clean_val(v)))
                all_pieces.append((uid, clean_val(v)))
            pending = None
            last_uid = uid
            continue

        # 能力內：若此欄位在該能力的 md 內部欄位表中，保留在能力文字裡。
        if cur_ab is not None:
            if k in CURRENT_BREAK_KEYS:
                close_ab()
            elif nw(k) in INTERNAL.get(cur_ab["name"], set()):
                piece = (k + "：" + v) if v else (k + "：")
                cur_ab["pieces"].append((uid, clean_val(piece)))
                all_pieces.append((uid, v if v else ""))
                last_uid = uid
                continue
            elif k in CORE or k in STAT_KEYS:
                close_ab()
            else:
                piece = (k + "：" + v) if v else (k + "：")
                cur_ab["pieces"].append((uid, clean_val(piece)))
                all_pieces.append((uid, v if v else ""))
                last_uid = uid
                continue

        # 同段多欄位（飛翼浮游炮的物品屬性等）。
        pieces = split_multi(k, v)
        handled_multi = len(pieces) > 1
        for kk, vv in pieces:
            if kk in ABILITY_CANON and not handled_multi and len(pieces) == 1:
                raise RuntimeError("unexpected ability split: %r" % (text,))
            if kk in CORE:
                if not add_core(kk, vv, uid, text):
                    # 理論上不會發生
                    text_pieces.append((uid, clean_val(vv)))
                continue
            if kk in STAT_KEYS:
                add_stat(kk, vv, uid)
                continue
            # 不在核心/統計詞表者：若在能力外，原文常是帶冒號的長句（如引用文）；
            # 保留整行在正文，避免擅自命名新軸。
            piece = (kk + "：" + vv) if vv else (kk + "：")
            text_pieces.append((uid, clean_val(piece)))
            all_pieces.append((uid, clean_val(vv) if vv else clean_val(piece)))
        last_uid = uid

    close_ab()

    item["text"] = join_pieces(text_pieces)
    item["note"] = join_pieces(note_pieces) if note_pieces else None
    item["abilities"] = [
        dict(name=a["name"], text=join_pieces(a["pieces"])) for a in abil
    ]
    item["level"] = level_of(item["price"])
    if item["note"] is None:
        item.pop("note", None)
    else:
        item["note"] = item["note"]
    return item, all_pieces, warnings, len(consumed)


def fmt_block_value(blocks, no, key=None):
    """取原文第 no 個 block 的文字；若給 key 且有「key：」前綴則去前綴。"""
    t = blocks[no - 1][2].replace("\r\n", " ").replace("\r", " ").strip()
    if key:
        m = re.match(r"^\s*" + re.escape(key) + r"\s*[:：]\s*(.*)$", t, re.S)
        if not m:
            raise RuntimeError("block %d missing key %r: %r" % (no, key, t[:80]))
        t = m.group(1)
    return clean_val(t)


def build_page(cfg):
    rel = cfg["rel"]
    lines, blocks, strays = load_lines(rel)
    names = ITEM_LISTS[cfg["id"]]
    ability_names, internal = parse_md(rel)
    if cfg["id"] in ABILITY_OVERRIDES:
        ability_names = list(ABILITY_OVERRIDES[cfg["id"]])
    # md-v2 把「野獸切割刀 本質」等 item 名誤當 ###；排除這種明顯的非特性。
    ability_names = [a for a in ability_names if a != "野獸切割刀 本質"]
    # 部分 md ### 其實是 item stats（武器屬性/裝甲值/操縱範圍等）。
    ability_names = [a for a in ability_names if a not in FORCE_STAT_NAMES]
    global ABILITY_CANON, INTERNAL, CURRENT_BREAK_KEYS
    ABILITY_CANON = {nw(a): a for a in ability_names}
    INTERNAL = {
        a: {nw(k) for k in internal.get(a, set())} for a in ability_names
    }
    CURRENT_BREAK_KEYS = ABILITY_BREAK_KEYS.get(cfg["id"], set())

    starts = find_item_starts(lines, names)
    first_idx = starts[0][1]

    # 前置說明
    sections = []
    preface_block_nos = set()
    for title, pieces in PREFACE.get(cfg["id"], []):
        parts = []
        for no, key in pieces:
            preface_block_nos.add(no)
            parts.append(fmt_block_value(blocks, no, key))
        sections.append(dict(kind="prose", title=title, text="\n\n".join(p for p in parts if p)))

    # 檢查頁首其餘內容：只允許頁名、本質（頁級）、分隔線、已被 PREFACE 使用的 block。
    head_problems = []
    for ln in lines[: first_idx]:
        if ln["decor"]:
            continue
        t = ln["text"].strip()
        if t in (cfg["name"], cfg["name"] + "："):
            continue
        if t in {x[0] for x in PREFACE.get(cfg["id"], [])}:
            continue
        # block 所屬
        m = re.match(r"p(\d+)$", ln["pid"])
        bno = int(m.group(1)) if m else None
        f = field_line(t)
        if f and f[0] == "本質" and cfg["topdir_essence_ok"] is not None:
            # 頁首本質＝頁級本質（本批全部是特異本質）
            continue
        if bno in preface_block_nos:
            continue
        head_problems.append((ln["pid"], t[:80]))

    items = []
    all_pieces = []
    warnings = []
    total_consumed = 0
    total_body = 0
    item_meta = []
    for i, (nm, idx, k, rest) in enumerate(starts):
        end = starts[i + 1][1] if i + 1 < len(starts) else len(lines)
        body = lines[idx + k:end]
        if rest:
            # 名稱與欄位同一行：把同行剩餘欄位補成一個 body 開頭。
            body = [dict(uid=lines[idx]["uid"], pid=lines[idx]["pid"],
                         kind=lines[idx]["kind"], text=rest, decor=False)] + body
        it, pieces, warns, ncons = parse_item(
            nm, body, FORCE_TEXT_PIDS.get(cfg["id"], set())
        )
        items.append(it)
        all_pieces.extend(pieces)
        warnings.extend(warns)
        total_consumed += ncons
        total_body += sum(1 for ln in body if ln["text"] and not ln["decor"])
        item_meta.append(dict(name=nm, start=idx, heading_lines=k, line_count=len(body)))

    sections.append(dict(kind="items", title=cfg["name"], items=items))

    doc = dict(
        schema="uhtrpg-resource/1", id=cfg["id"], type="物品", name=cfg["name"],
        source="資源/物品/" + rel, essence="特異本質", prerequisite=None, oncePrice=None,
        summary="", sections=sections, notes=[],
    )
    coverage = dict(
        head_lines=sum(1 for ln in lines[:first_idx] if ln["text"] and not ln["decor"]),
        item_headings=sum(k for _, _, k, _ in starts),
        body_lines=total_body,
        consumed_lines=total_consumed,
        unconsumed=total_body - total_consumed,
    )
    return doc, lines, blocks, strays, item_meta, warnings, all_pieces, head_problems, coverage


PLAYER_RE = re.compile(
    r"§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄"
)


def iter_strings(obj, path=""):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from iter_strings(v, path + "/" + str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from iter_strings(v, path + "/[%d]" % i)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    overall = []
    for cfg in PAGES:
        cfg = dict(cfg, topdir_essence_ok="特異本質")
        doc, lines, blocks, strays, meta, warnings, all_pieces, head_problems, coverage = build_page(cfg)
        path = OUT / (cfg["id"] + ".json")
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2)
            f.write("\n")

        src_norm = "".join(nw(t) for _, _, t in blocks) + "".join(nw(t) for _, _, _, t in strays)
        rev_fail = []
        for uid, t in all_pieces:
            if t and nw(t) not in src_norm:
                rev_fail.append(t[:100])
        # 值為空也允許（例如只有欄位名的續行）；但非空必回查。
        regex_hits = []
        for p, s in iter_strings(doc):
            for m in PLAYER_RE.finditer(s):
                regex_hits.append((p, m.group(0)))
        n_items = sum(len(s["items"]) for s in doc["sections"] if s["kind"] == "items")
        n_ab = sum(len(it["abilities"]) for s in doc["sections"] if s["kind"] == "items" for it in s["items"])
        n_prose = sum(1 for s in doc["sections"] if s["kind"] == "prose")
        # 不允許核心欄位出現在 stats。
        bad_stat = []
        for s in doc["sections"]:
            if s["kind"] != "items":
                continue
            for it in s["items"]:
                for st in it["stats"]:
                    if st["k"] in CORE:
                        bad_stat.append((it["name"], st["k"]))
        stat_keys = sorted({st["k"] for s in doc["sections"] if s["kind"] == "items"
                            for it in s["items"] for st in it["stats"]})
        overall.append(dict(
            id=cfg["id"], items=n_items, blocks=len(blocks), strays=len(strays), lines=len(lines),
            prose=n_prose, abilities=n_ab, rev_fail=rev_fail, regex=regex_hits,
            warnings=warnings, head_problems=head_problems, bad_stat=bad_stat,
            stat_keys=stat_keys, meta=meta, coverage=coverage,
        ))
        print("==", cfg["id"], "items", n_items, "blocks", len(blocks), "strays", len(strays),
              "lines", len(lines), "prose", n_prose, "abilities", n_ab,
              "rev_fail", len(rev_fail), "regex", len(regex_hits),
              "head_problems", len(head_problems), "bad_stat", len(bad_stat),
              "unconsumed", coverage["unconsumed"])
        for w in warnings:
            print("   WARN", w)
        for x in rev_fail[:15]:
            print("   REVFAIL", repr(x))
        for x in regex_hits[:10]:
            print("   REGEX", x)
        for x in head_problems[:10]:
            print("   HEAD", x)
        for x in bad_stat[:10]:
            print("   BAD_STAT", x)

    # 報告用的輕量統計（由 report 另外撰寫；不另存檔案，僅 stdout）。
    print("TOTAL", len(overall), "files")


if __name__ == "__main__":
    main()
