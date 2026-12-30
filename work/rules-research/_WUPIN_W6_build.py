# -*- coding: utf-8 -*-
"""物品批次 W6（9 檔）builder。

原文權威：R.parse_blocks + R.parse_strays。md-v2 只用來辨認 ###/#### 能力名，
以及與原文對照；md-v2 的 ## 有漏標/誤標，故 item 名單逐頁明列（見 PAGES）。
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

# ---------------------------------------------------------------------------
# 欄位
# ---------------------------------------------------------------------------

CORE_KEYS = {"本質", "價格", "分類", "體積", "尺寸", "前提", "描述", "簡介", "介紹", "注", "備註"}
TEXT_KEYS = {"描述", "簡介", "介紹"}
NOTE_KEYS = {"注", "備註"}
CORE_FIELDS = CORE_KEYS | {"價格"}

STAT_KEYS = {
    # 共同／防具／武器
    "武器基本屬性", "武器特殊屬性", "武器基礎屬性", "武器傷害", "武器傷害類型", "武器系統",
    "盔甲基本屬性", "盔甲特殊屬性", "盔甲屬性", "盔甲防禦", "耗能", "能耗", "升級", "認主",
    "套裝", "專長", "屬性增強", "重武器", "攻擊類型", "專業", "非封閉", "需求", "前置",
    "增幅", "限制", "適用", "屬性", "特殊", "特性", "特殊能力", "其他裝置", "其他裝備",
    "默認裝備", "默認武裝", "固定武裝", "機載武器", "炮塔位置可以安裝以下武器",
    # 載具技術諸元
    "載具本質", "載具類型", "技術諸元", "載具特性", "體積", "生命", "生命值", "結構", "結構值",
    "裝甲", "裝甲值", "裝甲防禦", "裝甲硬度", "護甲", "硬度", "出力", "機動", "機動性",
    "速度", "加速度", "靈活性", "移動能力", "載員", "載員數量", "成員", "乘員", "車組乘員",
    "運載容量", "機師", "全高", "重量", "體型", "動力", "能源", "能量", "能量儲備", "燃料",
    "麻吉克速度", "最高速度", "基本速度", "加速度", "行駛速度", "最大續戰時間", "最大行走速度",
    "最高跳躍高度", "體積調整", "高度上限", "裝載量", "攻擊", "防禦", "天生防禦", "基礎防禦",
    "基礎防禦值", "DR", "HP", "ＨＰ", "EN", "控制", "超載", "載重", "效果", "彈藥性能",
    "射程", "射程單位", "速度調整", "可選規則", "備註", "花費", "稱號", "稱號效果", "增幅效果",
    "可選顏色", "移動速度", "快速醫療", "大氣內速度", "宇宙速度", "大氣內加速度", "宇宙加速度",
    "頭部傳感器探測有效半徑", "地面速度", "水面速度", "水下速度", "地面加速度", "水面加速度",
    "水下加速度",
    # 生物基本能力
    "力量", "敏捷", "耐力", "體魄", "智力", "操控", "風度", "沉着", "感知", "決心",
    "運動", "格鬥", "肉搏", "求生", "調查", "脅迫", "神祕學", "生存", "意志",
    "侦察", "偵查", "聆聽", "搜索", "奔跑", "體型", "速度",
}
FIELD_KEYS = CORE_KEYS | STAT_KEYS
FIELD_KEYS_NORM = {re.sub(r"[\s\u3000]+", "", k): k for k in FIELD_KEYS}
# 允許在統計中出現、但不可當作 item 欄位的 key（正規化）
FORBIDDEN_STAT = {"名稱", "本質", "價格", "分類", "體積", "尺寸", "描述", "簡介", "介紹", "前提"}

STATLIKE_C = {
    "裝甲", "出力6 機動", "乘員", "體積１８ 生命值", "裝甲值", "行駛速度", "車組乘員",
    "運載容量", "默認裝備", "機師", "全高", "體積24 生命值", "最大續戰時間", "最大行走速度",
    "最高跳躍高度", "裝甲防禦", "硬度", "其他裝置", "特殊能力", "步行速度", "機動性", "成員",
    "動力", "裝載量", "高度上限", "機體", "默認武裝", "武器基本屬性", "武器特殊屬性",
}
STATLIKE_S = {
    "裝甲", "能量儲備", "大氣內速度", "頭部傳感器探測有效半徑", "裝甲值",
}
STATLIKE_DRONE = {
    "控制", "載重", "超載", "機動", "硬度", "結構", "機動性", "無人機", "自動射擊模式",
    "防禦", "彈藥性能",
}

# ---------------------------------------------------------------------------
# 頁面配置
# ---------------------------------------------------------------------------

C_MECH = [
    "B-4自行火炮", "VR-057 超級變形旋風車", "黑珍珠號", "MEKA制式機甲",
    "維京龍船重型載具", "MS-05 扎古 1", "魔神『龍神丸』", "龍王丸", "龍星丸",
    "ZBD-05 兩棲步兵戰車", "米迪亞級運輸機", "奇美拉裝甲運兵車", "RK-92 野蠻人",
    "ISU-152重型突擊炮", "“黃鼠狼”步兵戰車", "黑鷹", "“ 鸚鵡螺 ” 號飛空艇",
    "ＧＬＡＳＧＯＷ（最低武裝空機）", "第四世代量產ＫＮＩＧＨＴＭＡＲＥ（主神和諧版）",
    "噴氣摩托／雷霆飛梭／幻光戰騎", "炙炎衝擊者", "“ 海鷂 ” 攻擊機",
    "解放者戰機 II", "Bon 太君", "光棱坦克", "Guardian 維和機甲", "帚",
]
C_MECH_ADD = {"ＣＨＡＯＳ爆雷（１００分／顆）", "－武裝信息", "戰鬥", "逃生系統"}
S_MECH = ["自由高達", "機神 - 古蘭森", "EVANGELION", "御召戰艦 皇居", "終極重型攻城步戰機甲雷神"]
S_MECH_ADD = {"進化", "體積調整"}
D_BEAST = ["汗血寶馬", "陸行鳥"]
C_BEAST = ["雙足飛龍", "龍龜", "骷髏戰馬", "半天界戰馬", "迅猛龍"]
S_BEAST = ["墨麒麟"]
LIGHT1 = ["暗黑幻♂想－拘束鎖鏈皮褲", "神奇燕尾服", "叉叉刀片甲", "靈族盔甲", "亞楠獵人服"]
LIGHT2 = ["風衣", "手套", "戰靴"]
LIGHT3 = ["女武神作戰服", "狂氣的貴公子"]
DRONES = [
    "小型旋翼無人機", "無 人機：“天眼”", "磁懸浮無人戰鬥機", "輔助裝甲無人機",
    "重型隱形攻擊無人機", "POD無人機", "反重力中型戰鬥無人機", "重型隱形轟炸無人機",
    "超威型防護無人機陣列", "“毀滅者”中型戰鬥無人機", "頭腦戰艦 夕張",
    "電子星獸 Ａ８ ０８６", "“殲天者”重型戰鬥無人機", "“水滴”無人探測器",
    "“狂暴者”個人戰術衛星",
]
MODS1 = ["泛用載具改造－逃生艙系統", "烈火雄風"]
TIERS = ["D 級", "DD 級", "C 級", "CC 級", "B 級", "BB 級", "A 級", "AA 級", "S 級"]

C_BEAST_ABILITIES = {
    "雙足飛龍": ["飛行", "烈毒侵染", "天空獵手", "大型生物"],
    "龍龜": ["堅硬外殼", "保護"],
    "骷髏戰馬": ["不死坐騎", "心靈防護", "骸骨身軀", "靈體化", "幽冥之蹄", "踐踏"],
    "半天界戰馬": ["半天界生物", "天佑", "厭惡黑暗", "光明之蹄", "踐踏", "餵養半天界戰馬"],
    "迅猛龍": ["輕靈坐騎", "嗜血", "急襲", "靈敏嗅覺", "撕咬", "冷血生物", "餵養迅猛龍"],
}
D_BEAST_ABILITIES = {"汗血寶馬": ["餵養汗血寶馬"], "陸行鳥": ["彼方旅行", "加速衝刺"]}
S_BEAST_ABILITIES = {"墨麒麟": ["靈魂綁定", "心智免疫", "戰鬥勇猛"]}
LIGHT_ABILITIES = {
    "暗黑幻♂想－拘束鎖鏈皮褲": ["肉♂搏", "黑暗摔跤", "暗黑幻♂想套裝效果"],
    "神奇燕尾服": ["樣樣精通"],
    "叉叉刀片甲": ["刀刃遍佈", "渾身皆刃"],
    "亞楠獵人服": ["鈍化"],
    "風衣": ["特殊質地", "扛擊", "巨大"],
    "手套": ["掛鉤", "儲物"],
    "戰靴": ["助跑", "輕靈", "套裝"],
    "女武神作戰服": ["守護天使", "天使降臨", "英雄不朽"],
    "狂氣的貴公子": ["模式", "七音・反擊", "七音・追擊"],
}
MOD_ABILITY_NAMES = [
    "心意相通", "人馬一體", "長驅疾馳", "HP 改造", "EN 改造", "裝甲改造",
    "裝甲改造 1", "裝甲改造 2", "裝甲改造 3", "裝甲改造 4", "裝甲改造 5",
    "運動性改造", "照準值改造", "武器威力改造", "武器高速改造", "武器威猛改造",
    "武器破甲改造", "武器破魔改造", "出力改造", "推進器改造", "射程改造",
]
BARE_ESSENCES = {"科技本質", "特異本質", "魔幻本質", "自然本質", "科技／特異／魔幻本質"}
BARE_LABELS = {
    "特性", "基本能力", "武器", "其他裝備", "其他裝置", "額外武裝", "追加組件",
    "戰鬥", "特性：", "基本能力：", "武器：", "其他裝備：", "其他裝置：", "額外武裝：",
}
# 這些是車輛本體軸；即使 md-v2 把它們誤收進上一個 ### 能力，也拉回 item.stats。
HARD_CLOSE = {
    "載具本質", "載具類型", "體積", "生命", "生命值", "結構", "結構值", "護甲", "硬度",
    "裝甲", "裝甲值", "裝甲防禦", "裝甲硬度", "出力", "機動", "機動性", "速度", "加速度",
    "靈活性", "移動能力", "載員", "載員數量", "乘員", "成員", "車組乘員", "運載容量",
    "機師", "能源", "能量", "動力", "燃料", "特性", "武器", "武器系統", "麻吉克速度",
    "非封閉",
}

PAGES = [
    dict(id="wupin_載具_C級機械類載具", name="C級機械類載具", rel="載具/C級機械類載具",
         ability_spec=("md", STATLIKE_C, C_MECH_ADD), parts=[
             dict(kind="items", title="C級機械類載具", start="p1", end="END", items=C_MECH),
         ]),
    dict(id="wupin_載具_C級生物類戰獸", name="C級生物類戰獸", rel="載具/C級生物類戰獸",
         ability_spec=("manual", C_BEAST_ABILITIES), parts=[
             dict(kind="items", title="C級生物類戰獸", start="p1", end="END", items=C_BEAST),
         ]),
    dict(id="wupin_載具_D級生物類戰獸", name="D級生物類戰獸", rel="載具/D級生物類戰獸",
         ability_spec=("manual", D_BEAST_ABILITIES), parts=[
             dict(kind="items", title="D級生物類戰獸", start="p1", end="END", items=D_BEAST),
         ]),
    dict(id="wupin_載具_S級機械類載具", name="S級機械類載具", rel="載具/S級機械類載具",
         ability_spec=("md", STATLIKE_S, S_MECH_ADD), parts=[
             dict(kind="items", title="S級機械類載具", start="p1", end="END", items=S_MECH),
         ]),
    dict(id="wupin_載具_S級生物類戰獸", name="S級生物類戰獸", rel="載具/S級生物類戰獸",
         ability_spec=("manual", S_BEAST_ABILITIES), parts=[
             dict(kind="items", title="S級生物類戰獸", start="p1", end="END", items=S_BEAST),
         ]),
    dict(id="wupin_載具_無人機", name="無人機", rel="載具/無人機", summary_pid="p1",
         numbered_effects=True, skip_labels={"Ｄ級", "Ｃ級", "Ｂ級", "Ａ級", "Ｓ級", "無品級"},
         ability_spec=("manual", {}), parts=[
             dict(kind="prose", title="操作規則", start="p2", end="p7", skip={"操作規則"}),
             dict(kind="prose", title="關鍵字", start="p8", end="p9", skip={"關鍵字"}),
             dict(kind="items", title="無人機", start="p10", end="END", items=DRONES),
         ]),
    dict(id="wupin_載具_載具改造", name="載具改造", rel="載具/載具改造",
         ability_spec=("manual", {"烈火雄風": ["心意相通", "人馬一體", "長驅疾馳"]}),
         extra_ability_sets=["tiers"], parts=[
             dict(kind="items", title="載具改造", start="p1", end="p33", items=MODS1),
             dict(kind="prose", title="超級機器人大戰載具改造", start="p34", end="p38", skip={"超級機器人大戰載具改造。"}),
             dict(kind="prose", title="通用改造", start="p39", end="p40", skip={"通用改造："}),
             dict(kind="items", title="通用改造", start="p41", end="END", items=TIERS),
         ]),
    dict(id="wupin_防具_特異輕甲", name="特異輕甲", rel="防具/特異輕甲",
         ability_spec=("manual", LIGHT_ABILITIES), parts=[
             dict(kind="prose", title="輕裝甲", start="p1", end="p1"),
             dict(kind="items", title="特異輕甲", start="p2", end="p44", items=LIGHT1),
             dict(kind="prose", title="對魔用制式戰衣套裝", start="p45", end="p46", skip={"對魔用制式戰衣套裝"}),
             dict(kind="items", title="對魔用制式戰衣套裝", start="p47", end="p77", items=LIGHT2),
             dict(kind="items", title="特異輕甲", start="p78", end="END", items=LIGHT3),
         ]),
]


# ---------------------------------------------------------------------------
# 原文行
# ---------------------------------------------------------------------------

def nw(s):
    return re.sub(r"[\s\u3000]+", "", s or "")


def clean_line(s):
    s = s.strip()
    s = re.sub(r"^=+\s*", "", s)
    s = re.sub(r"\s*=+$", "", s)
    # md-v2 把「基本能力，體積」當成 H3；實為體積欄位的一種叫法。
    s = re.sub(r"^基本能力，體積\s*[:：]", "體積：", s)
    return s.strip()


def load_page(rel):
    raw_blocks = R.parse_blocks("資源/物品/" + rel)
    strays = R.parse_strays("資源/物品/" + rel)
    by_anchor = {}
    for a, k, off, t in strays:
        by_anchor.setdefault(a, []).append(t)
    blocks = []

    def add_block(label, text, source_pid, stray=False):
        t = (text or "").replace("\r\n", " ").replace("\r", " ")
        lns = []
        for ln in t.split("\n"):
            ln = clean_line(ln)
            if not ln or re.fullmatch(r"[=\-—―－·．.\s]+", ln):
                continue
            lns.append(ln)
        blocks.append(dict(label=label, source_pid=source_pid, stray=stray, lines=lns))

    for no, off, t in raw_blocks:
        add_block("p%d" % no, t, no)
        for si, st in enumerate(by_anchor.pop(no, []), 1):
            add_block("s%d.%d" % (no, si), st, no, True)
    for a in sorted(by_anchor):
        for si, st in enumerate(by_anchor[a], 1):
            add_block("s%d.%d" % (a, si), st, a, True)

    lines = []
    for bi, b in enumerate(blocks):
        for li, txt in enumerate(b["lines"]):
            lines.append(dict(bidx=bi, label=b["label"], line=li, text=txt))
    return blocks, lines, R.parse_blocks("資源/物品/" + rel), strays


def block_index_map(blocks):
    return {b["label"]: i for i, b in enumerate(blocks)}


def range_block_indices(blocks, start, end):
    idx = block_index_map(blocks)
    a = 0 if start == "START" else idx[start]
    b = len(blocks) if end in ("END", None) else idx[end] + 1
    return list(range(a, b))


def range_line_slice(lines, blocks, start, end):
    bidxs = set(range_block_indices(blocks, start, end))
    return [i for i, ln in enumerate(lines) if ln["bidx"] in bidxs]


# ---------------------------------------------------------------------------
# md-v2 能力名 / 能力內欄位
# ---------------------------------------------------------------------------

def md_ability_names(rel, exclude):
    t = io.open(ROOT / "md-v2" / "資源" / "物品" / (rel + ".md"), encoding="utf-8").read()
    exc = {nw(x) for x in exclude}
    names = []
    internal = {}
    cur = None
    for raw in t.splitlines():
        s = raw.rstrip()
        if s.lstrip().startswith("#"):
            depth = len(s.lstrip()) - len(s.lstrip().lstrip("#"))
            nm = re.sub(r"^#+\s*", "", s.strip()).strip()
            if depth >= 3 and nw(nm) not in exc:
                cur = nm
                if nm not in names:
                    names.append(nm)
                internal.setdefault(nm, set())
            else:
                cur = None
            continue
        if cur:
            m = re.match(r"^([^：:]{1,50})\s*[:：]", s.strip())
            if m:
                internal.setdefault(cur, set()).add(m.group(1).strip())
    return names, internal


def build_ability_sets(cfg):
    names = []
    internal = {}
    spec_pack = cfg["ability_spec"]
    kind, spec = spec_pack[0], spec_pack[1]
    if kind == "md":
        mdnames, internal = md_ability_names(cfg["rel"], spec)
        names.extend(mdnames)
        adds = cfg.get("add", [])
        if len(cfg["ability_spec"]) >= 3:
            adds = cfg["ability_spec"][2]
        for x in adds:
            if x not in names:
                names.append(x)
    else:
        for k, arr in spec.items():
            for x in arr:
                if x not in names:
                    names.append(x)
    if "tiers" in cfg.get("extra_ability_sets", []):
        for x in MOD_ABILITY_NAMES:
            if x not in names:
                names.append(x)
    # manual ability names per item
    names += [x for x in cfg.get("add_names", []) if x not in names]
    return names, internal


# ---------------------------------------------------------------------------
# 解析
# ---------------------------------------------------------------------------

def key_pattern():
    keys = sorted(FIELD_KEYS, key=len, reverse=True)
    return re.compile("|".join(re.escape(k) for k in keys))


KEY_RE = None


def find_candidates(s):
    global KEY_RE
    if KEY_RE is None:
        KEY_RE = key_pattern()
    out = []
    sep = " \t,，、；;"
    for m in KEY_RE.finditer(s):
        st, en = m.start(), m.end()
        k = m.group(0).strip()
        after = s[en:]
        tail = after.lstrip(" \t")
        has_colon = tail.startswith(":") or tail.startswith("：")
        # 允許「50生命值：60」「8機動：16」這種無空格相黏；但有冒號才可跨過非分隔符前綴。
        if st > 0 and s[st - 1] not in sep and not has_colon:
            continue
        if not has_colon and not re.match(r"^(?:[+\-＋－]\s*)?[0-9０-９]", tail):
            continue
        out.append(dict(key=k, start=st, end=en, colon=has_colon))
    # 去重（同一位置以長 key 為準已由排序處理）
    return out


def parse_fields(s):
    """回傳 [(key,val)]；只處理以欄位名開頭的行。"""
    s = s.strip()
    if not s:
        return None
    cands = find_candidates(s)
    if not cands or s[:cands[0]["start"]].strip():
        return None
    units = []
    for i, c in enumerate(cands):
        pos = c["end"]
        while pos < len(s) and s[pos] in " \t":
            pos += 1
        if pos < len(s) and s[pos] in ":：":
            pos += 1
            while pos < len(s) and s[pos] in " \t":
                pos += 1
        nxt = cands[i + 1]["start"] if i + 1 < len(cands) else len(s)
        val = s[pos:nxt].strip()
        val = val.strip("，,、；;").strip()
        if c["colon"] or val:
            units.append((c["key"], val))
    return units or None


def match_ability(s, ability_by_norm):
    t = s.strip()
    # 有冒號：以第一個冒號切 key
    m = re.match(r"^([^：:]{1,90}?)\s*[:：]\s*(.*)$", t)
    if m:
        k = nw(m.group(1))
        if k in ability_by_norm:
            return ability_by_norm[k], m.group(2).strip()
    k = nw(t)
    if k in ability_by_norm:
        return ability_by_norm[k], ""
    return None


def parse_title_rest(rest, name):
    """解析 item 標題行剩下的價格／分類／附加文字。回傳 (price, category, extra_text)。"""
    s = (rest or "").strip()
    if s.startswith("：") or s.startswith(":"):
        s = s[1:].strip()
    price = category = extra = None
    if not s:
        return None, None, None
    # 第一組括號內容若是價格／暫定價格
    tail = ""
    m = re.match(r"^[（(]([^（）()]*)[）)]\s*(.*)$", s)
    if m and (re.search(r"[A-Za-zＡ-Ｚａ-ｚ]\s*[＋+]", m.group(1)) or "暫定價格" in m.group(1)):
        s = m.group(1)
        tail = m.group(2).strip()
        s = re.sub(r"^\s*暫定價格\s*", "", s)
    p_re = re.compile(
        r"(?:(?:[A-Za-zＡ-Ｚａ-ｚ]\s*){1,2}\s*[＋+]\s*[0-9０-９][0-9０-９\s]*(?:分)?|[0-9０-９]+\s*分?)"
    )
    pm = p_re.search(s)
    if pm:
        price = pm.group(0).strip()
        after = s[pm.end():].strip()
        after = after.strip("，,。；; ").strip()
        if tail:
            cat = tail.strip("，,。；; ").strip()
            if cat:
                category = cat
        elif after:
            if after in ("坐騎 / 馱獸", "坐騎/馱獸") or ("/" in after and len(after) <= 20):
                category = after
            else:
                extra = after
    else:
        # 沒有價格，整段多半是備註/分類
        t = tail or s
        t = t.strip("，,。；; ").strip()
        if t:
            if "/" in t or t in ("坐騎 / 馱獸", "坐騎/馱獸"):
                category = t
            else:
                extra = t
    return price, category, extra


def level_of_price(price):
    if not price:
        return None
    p = nw(price)
    if "無支線" in p:
        return "無支線"
    tr = str.maketrans(
        "ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ",
        "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz",
    )
    q = p.translate(tr)
    m = re.search(r"([A-Za-z]{1,2})[＋+]", q)
    if not m:
        m = re.search(r"([A-Za-z]{1,2})級", q)
    return m.group(1).upper() if m else None


def is_pure_price(s):
    t = s.strip()
    if re.fullmatch(r"[（(]?\s*(?:[A-Za-zＡ-Ｚａ-ｚ]\s*){1,2}\s*[＋+]\s*[0-9０-９][0-9０-９\s]*\s*[）)]?", t):
        return True
    if re.fullmatch(r"[0-9０-９]+\s*分?", t):
        return True
    return False


def append_piece(pieces, bidx, text):
    text = (text or "").strip()
    if text:
        pieces.append((bidx, text))


def join_pieces(pieces):
    if not pieces:
        return ""
    out = pieces[0][1]
    for i in range(1, len(pieces)):
        sep = " " if pieces[i][0] == pieces[i - 1][0] else "\n\n"
        out += sep + pieces[i][1]
    return out


# ---------------------------------------------------------------------------
# item / prose
# ---------------------------------------------------------------------------

def make_item(name):
    return dict(name=name, essence=None, price=None, category=None, size=None, level=None,
                stats=[], prerequisite=None, text="", abilities=[])


def build_prose(blocks, lines, start, end, title, skip):
    bidxs = set(range_block_indices(blocks, start, end))
    sk = {nw(x) for x in (skip or [])}
    out = []
    for bi in sorted(bidxs):
        b = blocks[bi]
        for ln in b["lines"]:
            if nw(ln) in sk:
                continue
            append_piece(out, bi, ln)
    return dict(kind="prose", title=title, text=join_pieces(out))


def find_item_starts(lines, start_line_i, end_line_i, names, specials=None):
    """回傳 [(name, i, j, rest)]；i..j 是標題行，rest 是標題行剩餘文字。"""
    res = []
    cur = start_line_i
    for nm in names:
        found = None
        spec_match = None
        for i in range(cur, end_line_i):
            # special: 自由高達
            if specials and nm in specials and lines[i]["text"].strip().startswith(specials[nm]):
                raw_i = lines[i]["text"].strip()
                found = (i, i, raw_i[len(specials[nm]):].strip())
                spec_match = specials[nm]
                break
            maxj = i
            while maxj + 1 < end_line_i and lines[maxj + 1]["bidx"] == lines[i]["bidx"] and maxj < i + 3:
                maxj += 1
            for j in range(i, maxj + 1):
                combined = "\n".join(lines[k]["text"] for k in range(i, j + 1))
                if nw(combined).startswith(nw(nm)) and len(nw(combined)) >= len(nw(nm)):
                    # 以原字元找出 name 之後的尾巴
                    ni = 0
                    pos = 0
                    target = nw(nm)
                    while pos < len(combined) and ni < len(target):
                        ch = combined[pos]
                        if ch.isspace():
                            pos += 1
                            continue
                        if ch == target[ni]:
                            pos += 1
                            ni += 1
                        else:
                            break
                    if ni == len(target):
                        found = (i, j, combined[pos:].strip())
                        break
            if found:
                break
        if not found:
            raise RuntimeError("找不到 item 標題 %r" % nm)
        i, j, rest = found
        res.append(dict(name=nm, i=i, j=j, rest=rest, special=spec_match))
        cur = j + 1
    return res


def build_item(spec, lines, end_i, ability_by_norm, internal, skip_labels,
               numbered_effects=False, bare_essences=None):
    item = make_item(spec["name"])
    warnings = []
    skipped = []
    text_pieces = []
    note_pieces = []
    prereq_pieces = []
    cat_first = None
    # 標題行
    rest = spec.get("rest", "")
    if spec.get("special") == "機體番號":
        m = re.match(r"^[：:]\s*(.*?)\s*中文譯名\s*[:：]\s*自由高達\s*[（(]\s*(.*?)\s*[）)]", rest)
        if m:
            item["stats"].append(dict(k="機體番號", v=m.group(1).strip()))
            item["price"] = m.group(2).strip()
        else:
            warnings.append("自由高達標題無法解析: " + rest[:80])
    else:
        price, cat, extra = parse_title_rest(rest, spec["name"])
        if price:
            item["price"] = price
        if cat:
            item["category"] = cat
        if extra:
            append_piece(text_pieces, lines[spec["j"]]["bidx"], extra)
    cur_ab = None
    abil = []
    seen_effect_label = False
    pending_effect_number = False

    def close_ab():
        nonlocal cur_ab
        if cur_ab is not None:
            abil.append(dict(name=cur_ab["name"], text=join_pieces(cur_ab["pieces"])))
            cur_ab = None

    def start_ab(nm, val, bidx):
        nonlocal cur_ab
        close_ab()
        cur_ab = dict(name=nm, pieces=[])
        if val:
            append_piece(cur_ab["pieces"], bidx, val)

    def append_text(bidx, txt):
        append_piece(text_pieces, bidx, txt)

    for idx in range(spec["j"] + 1, end_i):
        ln = lines[idx]
        s = ln["text"].strip()
        if not s:
            continue
        bidx = ln["bidx"]
        # 裸價格列（如龍王丸下一行 B+4000）
        if item["price"] is None and is_pure_price(s) and cur_ab is None:
            item["price"] = re.sub(r"^[（(]\s*|\s*[）)]$", "", s).strip()
            continue
        # 裸本質列（噴氣摩托的三本質選項）
        if cur_ab is None and nw(s) in {nw(x) for x in (bare_essences or [])}:
            item["essence"] = s
            continue
        # 能力標題
        ab = match_ability(s, ability_by_norm)
        if ab:
            start_ab(ab[0], ab[1], bidx)
            continue
        if nw(s) in {nw(x) for x in skip_labels} or nw(s) in {nw(x) for x in BARE_LABELS}:
            skipped.append(s)
            continue
        # 一般文字／欄位
        units = parse_fields(s)
        if cur_ab is not None:
            if units:
                k0 = units[0][0]
                if nw(k0) in HARD_CLOSE or k0 not in internal.get(cur_ab["name"], set()):
                    close_ab()
                else:
                    append_piece(cur_ab["pieces"], bidx, s)
                    continue
            else:
                append_piece(cur_ab["pieces"], bidx, s)
                continue
        # 現在不在能力內（或剛關閉）
        if units:
            for k, v in units:
                kn = nw(k)
                if kn in ("描述", "簡介", "介紹"):
                    append_text(bidx, v)
                elif kn in ("注", "備註"):
                    append_piece(note_pieces, bidx, v)
                elif kn == "本質":
                    if item["essence"] is None:
                        item["essence"] = v
                    elif v:
                        append_text(bidx, s)
                elif kn == "價格":
                    if item["price"] is None:
                        item["price"] = v
                    elif v:
                        append_text(bidx, s)
                elif kn == "分類":
                    if item["category"] is None:
                        item["category"] = v
                    elif item["essence"] is None and nw(item["category"]).endswith("本質"):
                        item["essence"] = item["category"]
                        item["category"] = v
                    elif v:
                        append_text(bidx, s)
                elif kn in ("體積", "尺寸"):
                    if item["size"] is None:
                        item["size"] = v
                    elif v:
                        append_text(bidx, s)
                elif kn == "前提":
                    append_piece(prereq_pieces, bidx, v)
                elif kn == "效果" and not v:
                    seen_effect_label = True
                    continue
                elif kn in FORBIDDEN_STAT:
                    # 其他核心欄位不再重複；保留原文到 text，不污染 stats
                    if v:
                        append_text(bidx, s)
                else:
                    if v:
                        item["stats"].append(dict(k=k, v=v))
            continue
        # 不是欄位
        if numbered_effects and re.match(r"^[0-9０-９]+\s*[、.．]\s*$", s):
            pending_effect_number = True
            continue
        if numbered_effects and re.match(r"^[0-9０-９]+\s*[、.．]", s):
            if cur_ab is None:
                item["stats"].append(dict(k="效果", v=s))
                seen_effect_label = True
                pending_effect_number = False
                continue
        if numbered_effects and pending_effect_number and cur_ab is None:
            item["stats"].append(dict(k="效果", v=s))
            pending_effect_number = False
            continue
        if cur_ab is not None:
            append_piece(cur_ab["pieces"], bidx, s)
        else:
            append_text(bidx, s)
    close_ab()
    item["text"] = join_pieces(text_pieces)
    item["prerequisite"] = join_pieces(prereq_pieces) if prereq_pieces else None
    item["abilities"] = abil
    if note_pieces:
        item["note"] = join_pieces(note_pieces)
    item["level"] = level_of_price(item["price"])
    return item, warnings, skipped


def build_items_part(cfg, blocks, lines, part, ability_by_norm, internal):
    start, end = part["start"], part["end"]
    bidxs = set(range_block_indices(blocks, start, end))
    line_idx = [i for i, ln in enumerate(lines) if ln["bidx"] in bidxs]
    if not line_idx:
        raise RuntimeError("空 part")
    start_i, end_i = line_idx[0], line_idx[-1] + 1
    specials = {}
    for nm in part["items"]:
        if nm == "自由高達":
            specials[nm] = "機體番號"
    starts = find_item_starts(lines, start_i, end_i, part["items"], specials)
    items = []
    warnings = []
    skipped = []
    for k, sp in enumerate(starts):
        en = starts[k + 1]["i"] if k + 1 < len(starts) else end_i
        it, w, sk = build_item(
            sp, lines, en, ability_by_norm, internal,
            cfg.get("skip_labels", set()), cfg.get("numbered_effects", False), BARE_ESSENCES,
        )
        items.append(it)
        warnings.extend(w)
        skipped.extend(sk)
    return dict(kind="items", title=part["title"], items=items), warnings, skipped


def build_page(cfg):
    blocks, lines, raw_blocks, strays = load_page(cfg["rel"])
    ability_names, internal = build_ability_sets(cfg)
    ability_by_norm = {nw(x): x for x in ability_names}
    sections = []
    warnings = []
    skipped = []
    summary = ""
    accounted = set()
    if cfg.get("summary_pid"):
        idx = block_index_map(blocks)[cfg["summary_pid"]]
        summary = join_pieces([(idx, s) for s in blocks[idx]["lines"]])
        accounted.add(idx)
    for part in cfg["parts"]:
        accounted.update(range_block_indices(blocks, part["start"], part["end"]))
        if part["kind"] == "prose":
            sec = build_prose(blocks, lines, part["start"], part["end"], part["title"], part.get("skip"))
            if sec["text"].strip():
                sections.append(sec)
        else:
            sec, w, sk = build_items_part(cfg, blocks, lines, part, ability_by_norm, internal)
            sections.append(sec)
            warnings.extend(w)
            skipped.extend(sk)
    all_b = set(range(len(blocks)))
    uncovered = sorted(all_b - accounted)
    doc = dict(
        schema="uhtrpg-resource/1", id=cfg["id"], type="物品", name=cfg["name"],
        source="資源/物品/" + cfg["rel"], essence=None, prerequisite=None, oncePrice=None,
        summary=summary, sections=sections, notes=[],
    )
    meta = dict(
        id=cfg["id"], blocks=len(raw_blocks), strays=len(strays), lines=len(lines),
        uncovered=uncovered, skipped=skipped, warnings=warnings,
    )
    return doc, blocks, lines, raw_blocks, strays, meta


# ---------------------------------------------------------------------------
# 前進基地（頁首故事＋一個基地 item，各節為 abilities）
# ---------------------------------------------------------------------------

def build_base():
    cfg = dict(id="wupin_載具_前進基地", name="前進基地", rel="載具/前進基地")
    blocks, lines, raw_blocks, strays = load_page(cfg["rel"])
    bi = block_index_map(blocks)

    def text_of(a, b, skip_labels=()):
        out = []
        sk = {nw(x) for x in skip_labels}
        for idx in range(bi[a], bi[b] + 1):
            for s in blocks[idx]["lines"]:
                if nw(s) in sk:
                    continue
                append_piece(out, idx, s)
        return join_pieces(out)

    story = text_of("p1", "p7")
    intro = text_of("p8", "p8")
    item = make_item("前進基地")
    item["price"] = "一個 D 級支線"
    item["level"] = "D"
    item["text"] = intro
    sections_def = [
        ("介紹", "p11", "p17", {"介紹"}),
        ("聯繫", "p20", "p20", {"聯繫"}),
        ("升級", "p23", "p27", {"升級"}),
        ("權限", "p30", "p32", {"權限"}),
        ("標準能力", "p35", "p45", {"標準能力"}),
        ("擴展組件", "p48", "p58", {"擴展組件"}),
        ("附註", "p60", "p60", {"附註"}),
    ]
    for nm, a, b, sk in sections_def:
        item["abilities"].append(dict(name=nm, text=text_of(a, b, sk)))
    doc = dict(
        schema="uhtrpg-resource/1", id=cfg["id"], type="物品", name="前進基地",
        source="資源/物品/" + cfg["rel"], essence=None, prerequisite=None, oncePrice=None,
        summary="", sections=[
            dict(kind="prose", title="說明", text=story),
            dict(kind="items", title="前進基地", items=[item]),
        ], notes=[],
    )
    meta = dict(id=cfg["id"], blocks=len(raw_blocks), strays=len(strays), lines=len(lines),
                uncovered=[], skipped=[], warnings=[])
    return doc, blocks, lines, raw_blocks, strays, meta


# ---------------------------------------------------------------------------
# 檢查
# ---------------------------------------------------------------------------

PLAYER_RE = re.compile(r"§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG")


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


def rev_check(doc, raw_blocks, strays):
    src = "".join(nw(t) for _, _, t in raw_blocks) + "".join(nw(t) for _, _, _, t in strays)
    fails = []
    for path, s in iter_strings(doc):
        if path in ("/schema", "/id", "/type", "/source") or path == "/name":
            continue
        if path.endswith("/kind") or path.endswith("/title") or "/title" in path or path.endswith("/level"):
            continue
        if not s.strip():
            continue
        for seg in re.split(r"\n{2,}", s):
            if not seg.strip():
                continue
            if nw(seg) not in src:
                fails.append((path, seg[:100]))
    return fails


def stats_of(doc):
    items = [it for s in doc["sections"] if s["kind"] == "items" for it in s["items"]]
    return dict(
        items=len(items),
        prose=sum(1 for s in doc["sections"] if s["kind"] == "prose"),
        abilities=sum(len(it.get("abilities", [])) for it in items),
    )


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    all_meta = []
    # 一般八頁
    for cfg in PAGES:
        doc, blocks, lines, raw_blocks, strays, meta = build_page(cfg)
        path = OUT / (cfg["id"] + ".json")
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2)
            f.write("\n")
        st = stats_of(doc)
        regex_hits = [(p, m.group(0)) for p, s in iter_strings(doc) for m in PLAYER_RE.finditer(s)]
        ref_keys = [k for k in iter_keys(doc) if k == "ref"]
        rev = rev_check(doc, raw_blocks, strays)
        badstats = []
        for sec in doc["sections"]:
            if sec["kind"] == "items":
                for it in sec["items"]:
                    for stt in it.get("stats", []):
                        if nw(stt["k"]) in FORBIDDEN_STAT:
                            badstats.append((it["name"], stt))
        meta.update(st)
        meta.update(regex=regex_hits, ref=ref_keys, rev_fail=rev, badstats=badstats,
                    notes_ok=(doc.get("notes") == []))
        all_meta.append(meta)
        print("==", cfg["id"])
        print("   items=%d blocks=%d strays=%d lines=%d prose=%d abilities=%d" % (
            st["items"], meta["blocks"], meta["strays"], meta["lines"], st["prose"], st["abilities"]))
        print("   uncovered=%s regex=%d ref=%d rev=%d badstats=%d" % (
            meta["uncovered"], len(regex_hits), len(ref_keys), len(rev), len(badstats)))
        print("   skipped=%s" % (meta["skipped"][:20],))
        for x in rev[:15]:
            print("   REV", x)
        for x in regex_hits[:10]:
            print("   REGEX", x)
    # 前進基地
    doc, blocks, lines, raw_blocks, strays, meta = build_base()
    cfg = dict(id="wupin_載具_前進基地")
    path = OUT / (cfg["id"] + ".json")
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
        f.write("\n")
    st = stats_of(doc)
    regex_hits = [(p, m.group(0)) for p, s in iter_strings(doc) for m in PLAYER_RE.finditer(s)]
    ref_keys = [k for k in iter_keys(doc) if k == "ref"]
    rev = rev_check(doc, raw_blocks, strays)
    meta.update(st)
    meta.update(regex=regex_hits, ref=ref_keys, rev_fail=rev, badstats=[], notes_ok=True)
    all_meta.insert(5, meta)
    print("==", cfg["id"])
    print("   items=%d blocks=%d strays=%d lines=%d prose=%d abilities=%d" % (
        st["items"], meta["blocks"], meta["strays"], meta["lines"], st["prose"], st["abilities"]))
    print("   uncovered=%s regex=%d ref=%d rev=%d" % (
        meta["uncovered"], len(regex_hits), len(ref_keys), len(rev)))
    for x in rev[:15]:
        print("   REV", x)
    print("TOTAL files=%d items=%d prose=%d abilities=%d" % (
        len(all_meta), sum(m["items"] for m in all_meta), sum(m["prose"] for m in all_meta),
        sum(m["abilities"] for m in all_meta)))

if __name__ == "__main__":
    main()
