# -*- coding: utf-8 -*-
"""物品批次 W5（10 檔）builder。

原文 R.parse_blocks + R.parse_strays 為權威；md-v2 只用來提供 ### 能力名詞表與
能力內部欄位表。W5 多數頁面的原始 HTML 把一整台載具放在同一個 <p> 裡，且
md-v2 的 ## / ### 層級有不少漏判（尤其是載具頁）。本批因此明列每頁真正
的 top-level item 起點（p 段號），而不是被 md-v2 的 H2/H3 帶著走：

- 載具頁以一台載具為一個 item；載具內的「EXAM 系統」「激光聚射武器」
  「龍虎王」等是該載具的頭目/升級段，留在父 item 的 abilities/text。
- 生物戰獸頁面以每個有獨立名稱、價格/分類或獨立完整數據表的坐騎為 item。
- 玩具的聲音/光影插件、遙控器、個人超空間模塊等，雖被 md-v2 降成 ###，
  原文都有獨立 本質/價格/分類，仍照 W3 慣例提升為 item。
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
MP = {"本質": "essence", "價格": "price", "分類": "category", "體積": "size", "尺寸": "size",
      "前提": "prerequisite", "注": "_note", "描述": "_text", "簡介": "_text", "介紹": "_text"}

STAT_KEYS = set(CORE) | {
    "武器基本屬性", "武器特殊屬性", "武器基礎屬性", "基本武器屬性", "特殊武器屬性",
    "武器基本射程", "步槍基本武器屬性", "步槍特殊武器屬性", "電鋸基本武器屬性",
    "電鋸特殊武器屬性", "武器特殊熟悉", "耗能", "能耗", "升級", "認主", "套裝", "專長",
    "屬性增強", "武器系統", "重武器", "防禦", "生命", "生命值", "攻擊", "體積調整",
    "特殊", "效果", "需求", "前置", "前期", "增幅", "非封閉", "武器", "攻擊類型", "專業",
    "載具本質", "載具類型", "出力", "載員", "能源", "速度", "護甲", "硬度", "裝甲值",
    "裝甲", "機動", "成員", "動力", "基本速度", "最高速度", "基礎速度", "重量", "結構",
    "結構值", "基礎防禦", "基礎防禦值", "載員情況", "乘員", "特性", "武器傷害",
    "武器傷害類型", "移動能力", "加速度", "靈活性", "關鍵詞", "改造", "HP", "ＨＰ",
    "其他裝備", "附加裝置", "額外系統", "技術諸元", "載具特性", "種類", "武器裝備",
    "武裝", "固定武裝", "可選武裝", "裝備", "可選附件", "武器配備", "基準速度",
    # 生物/坐騎數據軸
    "力量", "敏捷", "耐力", "體魄", "感知", "智力", "操控", "決心", "沉着", "風度",
    "運動", "肉搏", "格鬥", "生存", "調查", "潛行", "學識", "神祕學", "脅迫", "感受",
    "表達", "科學", "電腦", "手藝", "槍械", "白刃", "駕駛", "動物溝通", "先攻",
    "基本能力", "基本能力，體積", "天生防禦", "天然防禦", "天生武器", "攻擊",
    "最大跳躍高度", "最大續戰時間", "頭部傳感器探測有效半徑", "機師", "防禦",
    "速度（戰術）", "速度（旅行）", "輕型載具速度", "戰鬥機器人速度", "MS模式體積",
    "MS速度", "飛行速度", "體積调整", "生命值", "裝甲值", "意識", "機動性",
    "定位", "概述", "旅行模式速度", "巡航模式速度", "正常速度", "宇宙速度",
    "水下速度", "特殊能力", "可選武裝和改良插件", "其他裝備（需額外付費）",
    "武裝系統", "機器屬性", "恐怖機器人屬性", "求生", "醫學", "傷害減免",
}

# 只有 bare stat 行（沒有冒號）需要切的屬性名；長名優先。
BARE_STAT_KEYS = [
    "力量", "體魄", "敏捷", "耐力", "感知", "智力", "操控", "決心", "沉着", "風度",
    "運動", "肉搏", "格鬥", "生存", "調查", "潛行", "學識", "神祕學", "脅迫", "感受",
    "表達", "科學", "電腦", "手藝", "槍械", "白刃", "駕駛", "動物溝通",
    "求生", "醫學",
]

TITLE_PRICE_RE = re.compile(
    r"^\s*[（(]?\s*([A-Za-zＡ-Ｚａ-ｚ]+\s*[＋+]\s*[0-9０-９][0-9０-９\s]*?)(?=\s*[）)，,、/；;]|\s*$)"
)
TRANS = str.maketrans(
    "ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ",
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")


def nw(s):
    return re.sub(r"[\s\u3000]+", "", s or "")


def clean_val(s):
    s = (s or "").strip()
    s = re.sub(r"\s*=+\s*$", "", s).strip()
    return s


def level_of(price, default=None):
    if default:
        return default
    if not price:
        return None
    p = price.strip()
    if "無支線" in p:
        return "無支線"
    m = re.match(r"^\s*[（(]?\s*([A-Za-zＡ-Ｚａ-ｚ]+)\s*[＋+]", p)
    if not m:
        return None
    return m.group(1).translate(TRANS).upper()


# ---------------------------------------------------------------------------
# 名單（pid, 原文名, 標題第一行錨點, 標題跨行數）
# ---------------------------------------------------------------------------

def it(pid, name, anchor=None, lines=1):
    return dict(pid=pid, name=name, anchor=anchor or name, join=lines)


RIFLE = [
    it(2, "來福槍 / 狙擊步槍"), it(11, "aur 重突擊步槍"), it(20, "自動步槍"),
    it(30, "Lambert 無後座力步槍"), it(39, "死亡騎士 (SKULL-5)"),
    it(48, "Park52/Morretisr 狙擊槍"), it(58, "巨蟒之牙"), it(68, "反器材步槍"),
    it(78, "Zeller 重狙擊步槍"), it(90, "Koengi 反器材步槍"),
    it(102, "騎兵機槍"), it(113, "鐵血網槍"),
]
CANNON = [
    it(2, "爆焰旋風 (M79)"), it(12, "自動制導式單兵導彈發射器"),
    it(24, "榴彈發射器"), it(35, "火箭推進榴彈炮"), it(45, "肩扛防空導彈"),
    it(56, "反坦克導彈"), it(67, "迫擊炮"), it(78, "鋼鐵蜥蜴"),
    it(91, "萬用導彈發射平臺"),
]
B_AUX = [
    it(1, "個人用反重力引擎"), it(10, "次元轉移裝置"), it(18, "音速起子"),
]
C_AUX = [
    it(1, "線性思考輔助型 AI 系統芯片試作版"),
    it(10, "線性思考輔助型 AI 系統芯片特製版 00 號"),
    it(17, "線性思考輔助型 AI 系統芯片特製版 01 號"),
    it(24, "力場發生器"), it(32, "場干涉裝置"), it(41, "伺服骷髏"),
    it(49, "個人超空間模塊"), it(60, "六次元空間袋"), it(67, "引力波雷達"),
    it(75, "智能 AI 電子寵物哈羅"),
]
D_AUX = [
    it(1, "風鈴"), it(9, "量子超空間通訊器"), it(15, "“激流山姆”的刀鞘"),
    it(27, "液體金屬頭盔"), it(36, "大型加速裝置"), it(44, "戰地網絡頭盔"),
    it(52, "“孤狼”戰鬥用頭盔"), it(62, "先進單兵戰鬥系統"), it(75, "未來火控模塊"),
    it(81, "量子噴射裝備"), it(90, "極子光盾"), it(99, "光學迷彩"),
    it(107, "電磁防護盾"), it(115, "變形膠囊屋"), it(120, "恐怖機器人"),
]
N_AUX = [
    it(1, "玩具"), it(10, "聲音插件"), it(15, "光影插件"), it(20, "微型遙控擴音器"),
    it(27, "遙控器"), it(36, "上彈器"), it(43, "北京奧運火炬"),
    it(51, "火炬組件――燃燒瓶"), it(57, "標準通信器"),
    it(63, "自動吸附式攀爬工具"), it(71, "普通樂器"), it(77, "便攜手雷箱"),
    it(85, "防毒面具"), it(92, "自動信息截取器"), it(98, "高精度電子望遠鏡"),
    it(105, "六刀鞍"), it(112, "特別定製的棺材"), it(119, "動力盔甲卸除裝置"),
    it(130, "A99 呼吸面罩（ A99 aquata breather ）", anchor="A99 呼吸面罩", lines=2),
    it(138, "祕錄鏡片"), it(146, "仿真獸耳"), it(157, "神經連接裝置"),
    it(167, "人皮面具"), it(174, "COSPLAY 套裝"), it(180, "微型變聲器"),
    it(188, "手機"), it(197, "電腦"),
]
A_MECH = [
    it(1, "閃光高達"),
    it(2, "自由高達"),
    it(3, "愛國戰艦 真日本", anchor="愛國戰艦", lines=2),
    it(9, "ＬＡＡＴ／Ｉ突擊炮艇"),
    it(31, "Z-PLUS-C1"),
    it(92, "時空管理局 XV 級 LS 型次元戰略巡航艦 “ 鎢鋼 ”", anchor="時空管理局 XV 級 LS"),
    it(97, "比爾拜因"),
    it(101, "AGAC 變形直升機 ―― Veritech AGAC", anchor="AGAC 變形直升機", lines=2),
    it(126, "移動要塞『 Rot Festung 』", anchor="移動要塞『 Rot", lines=2),
    it(143, "帝王毒刃（及其變體）"),
    it(163, "蘭德掠襲者"),
    it(186, "瓦爾基里戰鬥機"),
    it(204, "雷鷹炮艇機"),
    it(229, "GAT-X105E “漆黑強襲”", anchor="GAT-X105E", lines=2),
    it(262, "解放者"),
    it(283, "格拉尼"),
]
A_BIO = [
    it(1, "生命縛誓者的僕從"), it(28, "奧的灰燼"),
    it(55, "縛寒冰霜征服者"), it(80, "奪心魔主腦核心"),
]
B_MECH = [
    it(1, "飛翔的荷蘭人"), it(16, "天啓坦克"), it(31, "雅典娜炮"),
    it(55, "象徵戰艦 自由女神"), it(62, "基洛夫飛艇"), it(79, "幽靈戰機"),
    it(80, "基加馬庫洛機甲"), it(90, "零式導彈戰艦 猛"), it(93, "龍王機"),
    it(134, "強襲高達"), it(135, "醫療運輸機"), it(136, "ARX-7 強弩"),
    it(161, "可變形載具—巴士"),
    it(186, "ＰＡＣ Ｔ－３９ Ｂｏｇａｔｙｒ戰爭機甲"),
    it(203, "綠魔滑板"), it(218, "驅逐艦 燒麥型"),
    it(227, "連環戰艦 泥巢"), it(233, "女妖戰機"), it(247, "懸浮式載具"),
    it(257, "神威車輪"), it(270, "具龍炎金屬赫茲"), it(290, "夢色列車"),
]
B_BIO = [
    it(1, "霸王龍"), it(28, "幽影黑豹"), it(50, "座狼"), it(73, "邪神分身"),
    it(93, "科多獸"), it(116, "神賜坐騎"), it(175, "獅鷲"), it(196, "星穹戰馬"),
]

PAGES = [
    dict(id="wupin_科技本質_無支線系列武器_無支線步槍系列", name="無支線步槍系列",
         rel="科技本質/無支線系列武器/無支線步槍系列", default_level="無支線",
         items=RIFLE, skip_pids=[1]),
    dict(id="wupin_科技本質_無支線系列武器_無支線炮系列", name="無支線炮系列",
         rel="科技本質/無支線系列武器/無支線炮系列", default_level="無支線",
         items=CANNON, skip_pids=[1]),
    dict(id="wupin_科技本質_輔助物品系列_B級以上輔助物品", name="B級以上輔助物品",
         rel="科技本質/輔助物品系列/B級以上輔助物品", default_level=None, items=B_AUX),
    dict(id="wupin_科技本質_輔助物品系列_C級輔助物品", name="C級輔助物品",
         rel="科技本質/輔助物品系列/C級輔助物品", default_level=None, items=C_AUX),
    dict(id="wupin_科技本質_輔助物品系列_D級輔助物品", name="D級輔助物品",
         rel="科技本質/輔助物品系列/D級輔助物品", default_level=None, items=D_AUX),
    dict(id="wupin_科技本質_輔助物品系列_無支線輔助物品", name="無支線輔助物品",
         rel="科技本質/輔助物品系列/無支線輔助物品", default_level=None, items=N_AUX),
    dict(id="wupin_載具_A級機械類載具", name="A級機械類載具",
         rel="載具/A級機械類載具", default_level=None, items=A_MECH, page_essence=None),
    dict(id="wupin_載具_A級生物類戰獸", name="A級生物類戰獸",
         rel="載具/A級生物類戰獸", default_level=None, items=A_BIO, page_essence=None),
    dict(id="wupin_載具_B級機械類載具", name="B級機械類載具",
         rel="載具/B級機械類載具", default_level=None, items=B_MECH, page_essence=None),
    dict(id="wupin_載具_B級生物類戰獸", name="B級生物類戰獸",
         rel="載具/B級生物類戰獸", default_level=None, items=B_BIO, page_essence=None),
]


# ---------------------------------------------------------------------------
# 讀原文 / md-v2 名詞
# ---------------------------------------------------------------------------

def parse_md(rel):
    t = io.open(ROOT / "md-v2" / "資源" / "物品" / (rel + ".md"), encoding="utf-8").read()
    names = set()
    internal = {}
    cur = None
    for ln in t.splitlines():
        s = ln.rstrip()
        st = s.strip()
        if not st or st == "---":
            continue
        if st.startswith("#"):
            depth = len(st) - len(st.lstrip("#"))
            if depth >= 3:
                cur = st[depth:].strip()
                names.add(cur)
                internal.setdefault(cur, set())
            else:
                cur = None
            continue
        m = re.match(r"^([^：:]{1,40})\s*[:：]\s*(.*)$", st)
        if m and cur:
            internal.setdefault(cur, set()).add(m.group(1).strip())
    return names, internal


def load_lines(rel):
    """回傳 lines, blocks, strays；同一 <p> 內以空 <br> 分段，段內換行同一 para。"""
    blocks = R.parse_blocks("資源/物品/" + rel)
    strays = R.parse_strays("資源/物品/" + rel)
    by_anchor = {}
    for a, k, off, t in strays:
        by_anchor.setdefault(a, []).append(t)
    raw = []
    # strays anchored before first block
    for t in by_anchor.pop(0, []):
        raw.append(("p0+", t, 0))
    for no, off, t in blocks:
        raw.append(("p%d" % no, t, no))
        for st in by_anchor.pop(no, []):
            raw.append(("stray", st, no))
    for a in sorted(by_anchor):
        for st in by_anchor[a]:
            raw.append(("stray", st, a))

    lines = []
    para_no = 0
    for bi, (pid, t, anchor) in enumerate(raw):
        t = t.replace("\r\n", "\n").replace("\r", "\n")
        parts = t.split("\n")
        para_buffer = []
        first = True

        def flush(parts_list, pid, bi, para_no, anchor, first_flag):
            for txt in parts_list:
                txt = txt.strip()
                if not txt or re.fullmatch(r"[=\-—_·．.\s]+", txt):
                    continue
                lines.append(dict(pid=pid, block=bi, para=para_no, anchor=anchor,
                                  text=txt, stray=(pid == "stray")))

        for part in parts:
            part = part.strip()
            if part == "":
                if para_buffer:
                    flush(para_buffer, pid, bi, para_no, anchor, first)
                    para_buffer = []
                    para_no += 1
                    first = False
            else:
                if re.fullmatch(r"[=\-—_·．.\s]+", part):
                    # separator <br>：等同段落界
                    if para_buffer:
                        flush(para_buffer, pid, bi, para_no, anchor, first)
                        para_buffer = []
                        para_no += 1
                        first = False
                    continue
                para_buffer.append(part)
        if para_buffer:
            flush(para_buffer, pid, bi, para_no, anchor, first)
            para_no += 1
    return lines, blocks, strays


FIELDS = set(STAT_KEYS)


def split_units(line, ability_names, field_keys):
    """把一行拆成 [(key,value,raw)]；一行可有多個已知欄位。"""
    line = line.strip()
    m = re.match(r"^([^：:；;]{1,40})\s*([：:])\s*(.*)$", line, re.S)
    if not m:
        # 無冒號的 bare 屬性行（生物數據表）
        if line and any(line.startswith(k) for k in BARE_STAT_KEYS):
            found = []
            for k in sorted(BARE_STAT_KEYS, key=len, reverse=True):
                pos = 0
                while True:
                    pos = line.find(k, pos)
                    if pos < 0:
                        break
                    if pos == 0 or line[pos - 1].isspace():
                        # 前一個 key 已涵蓋則跳過
                        if any(f["start"] <= pos < f["end"] for f in found):
                            pos += len(k)
                            continue
                        # 值到下一個 key 為止
                        nxt = len(line)
                        for k2 in BARE_STAT_KEYS:
                            p2 = pos + len(k)
                            while True:
                                p2 = line.find(k2, p2)
                                if p2 < 0:
                                    break
                                if line[p2 - 1].isspace():
                                    nxt = min(nxt, p2)
                                    break
                                p2 += len(k2)
                        found.append(dict(start=pos, end=nxt, k=k,
                                          v=line[pos + len(k):nxt].strip()))
                        pos = nxt
                    else:
                        pos += len(k)
            if found:
                found.sort(key=lambda f: f["start"])
                return [(f["k"], f["v"], line) for f in found]
        return [(None, line, line)]

    key = m.group(1).strip()
    sep = m.group(2)
    rest = m.group(3)
    # 分號型欄位（例：武器基本屬性；…）：已知 key 才當欄位
    if sep in "；;" and key not in field_keys:
        return [(None, line, line)]
    # 不是已知欄位名的長句（「駕駛員可以……」），不要硬切成 stat。
    if key not in field_keys and (len(key) > 12 or re.search(r"[，。；、！？]", key)):
        return [(None, line, line)]
    units = []
    # 源文常把兩個欄位用 <br> 或零空白黏在一起（「體積：50生命值：90」）；
    # 只要是已知欄位名+冒號就切，不再要求前面有空白。
    known = sorted(field_keys, key=len, reverse=True)
    if known:
        pat = re.compile(r"(" + "|".join(re.escape(k) for k in known) + r")\s*[：:]")
        cuts = list(pat.finditer(rest))
    else:
        cuts = []
    prev = 0
    prev_key = key
    for c in cuts:
        units.append((prev_key, rest[prev:c.start()].strip(), line))
        prev_key = c.group(1)
        prev = c.end()
    units.append((prev_key, rest[prev:].strip(), line))
    return units


# ---------------------------------------------------------------------------
# item 組裝
# ---------------------------------------------------------------------------

def name_tail(title, name):
    """去掉 title 開頭的 name（忽略空白），回傳尾巴。"""
    i = j = 0
    while i < len(title) and j < len(name):
        if title[i].isspace():
            i += 1
            continue
        if name[j].isspace():
            j += 1
            continue
        if title[i] != name[j]:
            return None
        i += 1
        j += 1
    while j < len(name) and name[j].isspace():
        j += 1
    if j < len(name):
        return None
    return title[i:].strip()


def split_title(spec, title):
    name = spec["name"]
    tail = name_tail(title, name)
    if tail is None:
        # 有些 title 的 name 區段會因換行拼合後多一個空白；遵守忽略空白比對
        t_nw = nw(title)
        n_nw = nw(name)
        if not t_nw.startswith(n_nw):
            raise RuntimeError("標題開頭不符：%r / %r" % (title, name))
        # 以原字元重建尾巴
        i = 0
        j = 0
        while i < len(title) and j < len(n_nw):
            if title[i].isspace():
                i += 1
                continue
            if title[i] == n_nw[j]:
                i += 1
                j += 1
            else:
                break
        tail = title[i:].strip()
    tail = tail.lstrip("：: ").strip()
    price = None
    category = None
    note = None
    m = TITLE_PRICE_RE.match(tail)
    if m:
        price = clean_val(m.group(1))
        rest = tail[m.end():].strip()
        # 去掉價格外圍的右括號／逗號／分隔符
        rest = re.sub(r"^[）)，,、/；;\s]+", "", rest).strip()
        # AGAC 的括號註記：已包含追加武裝價格，……；其他尾巴才是分類。
        if price and ("已包含" in rest or "追加武裝" in rest):
            note = re.sub(r"[）)\s]+$", "", rest).strip()
            category = None
        else:
            note = None
            category = re.sub(r"[）)\s]+$", "", rest).strip() or None
    else:
        # 無價格尾巴：B級生物標題的「：坐騎 / 戰獸」不含價格
        if tail:
            # 例如 霸王龍：... 已被 price regex 匹配；若無價格則當分類
            category = tail.strip()
    return name, price, category, note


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


def add_piece(pieces, para, text):
    text = clean_val(text)
    if text:
        pieces.append((para, text))


CLOSE_ALWAYS = {"耗能", "能耗", "重武器", "基礎射程", "武器", "武器裝備", "武裝",
                "其他裝備", "附加裝置", "特性"}
KEEP_INSIDE = {"衛星射線", "龍虎王"}
ALLOW_INSIDE_STATS = {"武器基本屬性", "武器特殊屬性", "武器基礎屬性", "基本武器屬性",
                      "特殊武器屬性", "攻擊", "防禦", "生命", "生命值", "硬度", "護甲",
                      "裝甲", "裝甲值", "載具本質", "載具類型", "體積調整"}


def title_join_count(spec, start, lines):
    """標題行數；價格另起一行（如「天啓坦克」/「B+2000」）時自動多吃一行。"""
    n = spec["join"]
    while start + n < len(lines) and n < 5:
        t = lines[start + n]["text"].strip()
        if "：" not in t and ":" not in t and TITLE_PRICE_RE.match(t):
            n += 1
            continue
        break
    return n


def build_item(spec, start, end, lines, ability_names, internal, default_level, warnings):
    item = dict(name=spec["name"], essence=None, price=None, category=None, size=None,
                level=None, stats=[], prerequisite=None, text="", abilities=[])
    join_n = title_join_count(spec, start, lines)
    title_lines = lines[start:start + join_n]
    title = " ".join(x["text"].strip() for x in title_lines).strip()
    _, tprice, tcat, tnote = split_title(spec, title)
    if tprice:
        item["price"] = clean_val(tprice)
    if tcat:
        item["category"] = tcat.strip()
    text_pieces, note_pieces, prereq_pieces = [], [], []
    if tnote:
        add_piece(text_pieces, -100, tnote)

    body_start = start + join_n
    # 來源 HTML 會在數字中間插 <br>（「生命：8<br>0」），同一段內也常把
    # 「速度：36<br>0 米 加速度：54米」拆行。把這類續行併回前一個 stat
    # 值（段內以單空格合併），避免出現 stat k="0 米 加速度" 或文字孤兒 "0"。
    field_keys = set(STAT_KEYS) | ability_names
    merged = []
    prev_stat = False
    for j in range(body_start, end):
        ln = lines[j]
        t = ln["text"]
        m0 = re.match(r"^([^：:；;]{1,40})\s*[:：]", t)
        k0 = m0.group(1).strip() if m0 else None
        known0 = k0 in field_keys if k0 else False
        is_ab = (t.strip() in ability_names) or (known0 and k0 in ability_names)
        # 只有「看起來是續行」才併入前一個 stat，不要把普通描述吞進 stat。
        has_later_key = bool(k0 is None and re.search(
            r"(?:%s)\s*[：:]" % "|".join(re.escape(k) for k in sorted(field_keys, key=len, reverse=True)), t))
        continuation = bool(
            re.match(r"^[0-9０-９]", t.strip())
            or re.match(r"^[）)，,、。．·*・\-]", t.strip())
            or has_later_key
            or len(nw(t)) <= 6
        )
        if (not known0) and (not is_ab) and prev_stat and merged and continuation:
            # 併回前一行，仍用同一 para
            merged[-1] = dict(merged[-1])
            merged[-1]["text"] = merged[-1]["text"] + " " + t.strip()
            continue
        merged.append(dict(para=ln["para"], text=t))
        prev_stat = bool(known0 and k0 in STAT_KEYS and k0 not in ability_names)
        if is_ab:
            prev_stat = False

    units = []
    for ln in merged:
        for k, v, raw in split_units(ln["text"], ability_names, field_keys):
            units.append(dict(j=0, para=ln["para"], k=k, v=v, raw=raw, line=ln["text"]))

    abilities = []
    cur_ab = None

    def close_ab():
        nonlocal cur_ab
        if cur_ab is not None:
            abilities.append(cur_ab)
            cur_ab = None

    for u in units:
        k = u["k"]
        v = clean_val(u["v"])
        if k is None:
            s = v.strip()
            if s in ability_names:
                close_ab()
                cur_ab = dict(name=s, pieces=[])
                continue
            if cur_ab is not None:
                add_piece(cur_ab["pieces"], u["para"], s)
            else:
                add_piece(text_pieces, u["para"], s)
            continue
        if k in ability_names:
            close_ab()
            cur_ab = dict(name=k, pieces=[])
            if v:
                add_piece(cur_ab["pieces"], u["para"], v)
            continue
        if k == "注":
            close_ab()
            add_piece(note_pieces, u["para"], v)
            continue
        if cur_ab is not None and cur_ab["name"] not in KEEP_INSIDE:
            if k in CLOSE_ALWAYS:
                close_ab()
            elif k in CORE:
                # 能力內的 前提/價格/本質/分類/體積 等（例如衛星射線內嵌
                # 激光聚射武器、或升級項的前提/價格）留在能力文內。
                pass
            elif k in STAT_KEYS and k not in ALLOW_INSIDE_STATS and \
                    k not in internal.get(cur_ab["name"], set()):
                close_ab()
        if cur_ab is not None:
            # 能力內欄位：一行拆成多欄時，只留這一欄，否則同一行會重複。
            piece = u["raw"] if len(units) == 1 else (k + "：" + v)
            add_piece(cur_ab["pieces"], u["para"], piece)
            continue
        if k in MP:
            if k == "本質":
                if item["essence"] is None:
                    item["essence"] = v
                else:
                    add_piece(text_pieces, u["para"], v)
            elif k == "價格":
                if item["price"] is None:
                    item["price"] = v
                else:
                    add_piece(text_pieces, u["para"], v)
            elif k == "分類":
                if item["category"] is None:
                    item["category"] = v
                else:
                    add_piece(text_pieces, u["para"], v)
            elif k in ("體積", "尺寸"):
                if item["size"] is None:
                    item["size"] = v
                else:
                    add_piece(text_pieces, u["para"], v)
            elif k == "前提":
                if item["prerequisite"] is None:
                    item["prerequisite"] = v
                else:
                    add_piece(text_pieces, u["para"], v)
            elif k in ("描述", "簡介", "介紹"):
                add_piece(text_pieces, u["para"], v)
            elif k == "注":
                add_piece(note_pieces, u["para"], v)
            continue
        item["stats"].append(dict(k=k, v=v))
    close_ab()

    item["text"] = join_pieces(text_pieces)
    if prereq_pieces:
        item["prerequisite"] = join_pieces(prereq_pieces)
    item["abilities"] = [dict(name=a["name"], text=join_pieces(a["pieces"])) for a in abilities]
    item["level"] = level_of(item["price"], default_level)
    if note_pieces:
        item["note"] = join_pieces(note_pieces)
    return item


# ---------------------------------------------------------------------------
# page 組裝 / 檢查
# ---------------------------------------------------------------------------

PLAYER_RE = re.compile(
    r"§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄")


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


def build_page(cfg):
    rel = cfg["rel"]
    all_lines, blocks, strays = load_lines(rel)
    ability_names_all, internal = parse_md(rel)
    # 不把欄位名與 item 名當 ability
    item_names = {x["name"] for x in cfg["items"]}
    ability_names = set(ability_names_all) - set(STAT_KEYS) - item_names
    # md 漏掉但原文出現、且不是欄位的能力名（少數在 item 內的手動補）
    for extra in cfg.get("extra_abilities", []):
        ability_names.add(extra)
    # md-v2 會把「動物溝通4（獸語）」「天生防禦增加 1 點」這類數值行誤升為
    # 能力；源文其實是屬性軸。去掉這些非能力標題。
    ability_names = {
        a for a in ability_names
        if a.strip()
        and not re.match(r"^(?:%s)\s*[0-9０-９]" % "|".join(re.escape(k) for k in BARE_STAT_KEYS), a)
        and not a.startswith("天生防禦增加")
    }

    warnings = []
    # 定位 item 起點
    starts = []
    pos = 0
    for spec in cfg["items"]:
        found = None
        anchor_nw = nw(spec["anchor"])
        want_pid = "p%d" % spec["pid"] if isinstance(spec["pid"], int) else spec["pid"]
        for j in range(pos, len(all_lines)):
            ln = all_lines[j]
            if ln["pid"] != want_pid:
                continue
            if nw(ln["text"]).startswith(anchor_nw):
                found = j
                break
        if found is None:
            raise RuntimeError("%s: 找不到 item %r (pid=%s)" % (cfg["id"], spec["name"], spec["pid"]))
        starts.append(found)
        pos = found + 1

    # 頁標題略去（p1）
    skip = set()
    for pid in cfg.get("skip_pids", []):
        for j, ln in enumerate(all_lines):
            if ln["pid"] == "p%d" % pid:
                skip.add(j)
    used = set(skip)
    title_indices = set()
    sections = []
    items = []
    for n, (spec, st) in enumerate(zip(cfg["items"], starts)):
        end = starts[n + 1] if n + 1 < len(starts) else len(all_lines)
        item = build_item(spec, st, end, all_lines, ability_names, internal,
                          cfg.get("default_level"), warnings)
        items.append(item)
        used.update(range(st, end))
        title_indices.update(range(st, st + title_join_count(spec, st, all_lines)))
    sections.append(dict(kind="items", title=cfg["name"], items=items))

    page_essence = cfg.get("page_essence", "科技本質")
    doc = dict(schema="uhtrpg-resource/1", id=cfg["id"], type="物品", name=cfg["name"],
               source="資源/物品/" + rel, essence=page_essence,
               prerequisite=None, oncePrice=None, summary="", sections=sections, notes=[])

    unassigned = [all_lines[i]["text"] for i in range(len(all_lines)) if i not in used]
    meta = dict(lines=len(all_lines), blocks=len(blocks), strays=len(strays),
                unassigned=unassigned, skip=skip, title_indices=title_indices)
    return doc, meta, warnings, all_lines, blocks, strays, ability_names, internal


def rev_check(doc, all_lines, blocks, strays):
    src = "".join(nw(t) for _, _, t in blocks) + "".join(nw(t) for _, _, _, t in strays)
    fails = []
    for path, s in iter_strings(doc):
        if path in ("/schema", "/id", "/type", "/source", "/name", "/summary") or path.endswith("/kind"):
            continue
        if path.endswith("/level") or "/title" in path:
            continue
        if not s.strip():
            continue
        for seg in re.split(r"\n{2,}", s):
            if not seg.strip():
                continue
            if nw(seg) not in src:
                fails.append((path, seg[:120]))
    return fails


def fwd_check(doc, all_lines, cfg, ability_names, title_indices, skip):
    """每行原文（拆欄後）的值，應可在輸出玩家字串中找到（去空白比對）。"""
    out = []
    for p, s in iter_strings(doc):
        if p in ("/schema", "/id", "/type", "/source", "/summary"):
            continue
        out.append(nw(s))
    hay = "|".join(out)
    fails = []
    field_keys = set(STAT_KEYS) | set(ability_names)
    for i, ln in enumerate(all_lines):
        if i in skip or i in title_indices:
            continue
        t = ln["text"].strip()
        if not t:
            continue
        units = split_units(t, ability_names, field_keys)
        vals = [clean_val(v) for _, v, _ in units]
        # 拆欄後檢查每個值；空值略過
        bad = [v for v in vals if v and nw(v) not in hay]
        # 某些值本身是「A：B」且整段保留在文字中，或欄位值是 ID
        if bad:
            # 允許原行本身作為整體出現在輸出（例如能力標題行保留在文字）
            if nw(t) in hay:
                continue
            fails.append(t[:140])
    return fails


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for cfg in PAGES:
        doc, meta, warnings, all_lines, blocks, strays, ability_names, internal = build_page(cfg)
        path = OUT / (cfg["id"] + ".json")
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2)
            f.write("\n")

        regex_hits = [(p, m.group(0)) for p, s in iter_strings(doc)
                      for m in PLAYER_RE.finditer(s)]
        ref_hits = [k for k in iter_keys(doc) if k == "ref"]
        rev_fail = rev_check(doc, all_lines, blocks, strays)
        fwd_fail = fwd_check(doc, all_lines, cfg, ability_names, meta["title_indices"], meta["skip"])
        items = [it for s in doc["sections"] if s["kind"] == "items" for it in s["items"]]
        n_ab = sum(len(it["abilities"]) for it in items)
        n_prose = sum(1 for s in doc["sections"] if s["kind"] == "prose")
        bad_stat_keys = sorted({st["k"] for it in items for st in it["stats"]
                                if st["k"] in set(MP)})
        meta.update(items=len(items), prose=n_prose, abilities=n_ab, regex=regex_hits,
                    ref=ref_hits, rev_fail=rev_fail, fwd_fail=fwd_fail,
                    bad_stat_keys=bad_stat_keys)
        rows.append(dict(id=cfg["id"], **{k: meta.get(k) for k in
                                           ("items", "prose", "abilities", "blocks",
                                            "strays", "lines", "unassigned", "rev_fail",
                                            "fwd_fail", "regex", "ref", "bad_stat_keys")}))
        print("==", cfg["id"], "items", len(items), "blocks", len(blocks),
              "strays", len(strays), "prose", n_prose, "abilities", n_ab,
              "regex", len(regex_hits), "ref", len(ref_hits),
              "rev_fail", len(rev_fail), "fwd_fail", len(fwd_fail),
              "unassigned", len(meta["unassigned"]))
        for w in warnings:
            print("   WARN", w)
        for x in rev_fail[:8]:
            print("   REVFAIL", repr(x))
        for x in fwd_fail[:8]:
            print("   FWDFAIL", repr(x))
        for x in meta["unassigned"][:8]:
            print("   UNASSIGNED", repr(x))
        if bad_stat_keys:
            print("   BADSTAT", bad_stat_keys)
    print("TOTAL", len(rows), "files", "items", sum(r["items"] for r in rows),
          "abilities", sum(r["abilities"] for r in rows))


if __name__ == "__main__":
    main()
