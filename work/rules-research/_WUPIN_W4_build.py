# -*- coding: utf-8 -*-
"""物品批次 W4（13 檔）builder。

原文權威：R.parse_blocks + R.parse_strays；md-v2 只用來協助辨認能力標題，
以及作為表格外頁面的欄位名/副標對照。item 名單逐頁明列，避免 md-v2 的
H2/H4 層級誤判（彈藥、爆炸物的子件各自有本質/價格/分類，仍提升為 item）。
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

CORE = ["本質", "價格", "分類", "體積", "尺寸", "前提", "描述", "簡介", "介紹", "注"]

# 原文可出現的非核心欄位名；只用來切「一行多欄位」，不是封閉辭典。
STAT_KEYS = set() | {
    "武器基本屬性", "武器特殊屬性", "武器基礎屬性", "基本武器屬性", "特殊武器屬性",
    "盔甲基本屬性", "盔甲特殊屬性", "耗能", "能耗", "升級", "認主", "套裝", "專長",
    "屬性增強", "武器系統", "重武器", "防禦", "生命", "生命值", "攻擊", "體積調整",
    "特殊", "效果", "需求", "前置", "增幅", "非封閉", "武器", "攻擊類型", "專業",
    "載具本質", "載具類型", "出力", "載員", "能源", "速度", "護甲", "硬度", "裝甲值",
    "裝甲", "機動", "成員", "動力", "基本速度", "最高速度", "基礎速度", "尺寸",
    "重量", "結構", "基礎防禦", "基礎防禦值", "載員情況", "乘員", "特性", "武器傷害",
    "武器傷害類型", "移動能力", "加速度", "靈活性", "關鍵詞", "簡介", "改造", "HP", "ＨＰ",
    "其他裝備", "附加裝置", "額外系統", "技術諸元", "載具特性", "種類",
}
FIELD_KEYS = set(CORE) | STAT_KEYS

# md-v2 把這些欄位誤當成 ### 標題；原文其實是單一欄位。
NON_ABILITY = {"種類"}

# ---------------------------------------------------------------------------
# 頁面 / item 名單
# ---------------------------------------------------------------------------

D_PISTOL = ["高斯手槍", "高能粒子脈衝手槍", "爆矢手槍", "電槍", "超電磁手炮", "支配者 dominater"]
D_MG = ["重爆矢", "M-137 格林機關槍"]
D_CANNON = [
    "等離子小炮", "垃圾噴射炮", "無限彈藥機關炮", "PK74-AR 火箭彈",
    "FM-31 連發榴彈發射器", "HALCONNEN II 30MM 半自動加農炮",
]
SPECIAL = [
    "馬蹄鐵", "騎槍", "桃花扇", "銃槍", "飛盤（回力標，血滴子等均可沿用此武器）",
    "軟劍", "判官筆", "鎖鐮", "龍銃",
]
OTHER_CONSUMABLE = [
    "火把", "糯米 / 黑狗血 / 公雞血", "標準能量電池", "大型能量電池", "微型核聚變電池",
    "假的爆炸物", "軍用照明棒", "歡迎光臨", "倒刺鐵絲網", "主動式防禦系統", "合金撲克",
]
AMMO_FIRST = [
    "紅寶石魔力子彈", "銀彈", "水銀彈", "紫外線彈", "特攻類穿甲彈", "貧鈾穿 甲彈",
    "曳光彈", "對靈體子彈", "穩定尾翼脫殼穿甲彈", "燃燒彈／乾冰彈／強酸彈",
]
AMMO_MAIN = [
    "橡膠彈", "聖銀彈", "半金屬包覆彈", "破片彈", "腐蝕彈", "震撼彈", "閃光彈",
    "銘文彈藥", "海怪", "復仇者", "地獄火",
]
AMMO_SHELL = ["12 號散彈", "穿甲矛彈", "24 號散彈", "獨頭彈"]
AMMO_GRENADE = ["破甲彈", "電磁脈衝彈"]
AMMO_GAUSS = ["微聚變高斯子彈"]
AMMO_MISSILE = ["錐型裝藥穿甲彈", "高爆人員殺傷彈", "特質腐壞彈", "空氣燃燒彈", "鑽地導彈"]
EXPLOSIVE_MINES = ["重力地雷", "克萊莫反人員地雷", "反坦克地雷"]
EXPLOSIVE_MISSILES = [
    "M720-ZS 式榴彈", "ZS87 式垂髮破甲彈", "輕型彈頭", "重型彈頭",
    "微型核火箭彈", "壓制用廣域燃燒爆破彈", "真 ・ 核彈",
]
EXPLOSIVE_GRENADES = [
    "莫洛托夫雞尾酒", "破片手雷", "燃燒手雷", "震撼彈", "閃光彈", "催淚彈",
    "毒氣手榴彈", "煙霧彈", "閃光震撼彈", "電磁脈衝手雷", "等離子手雷",
    "掃描手雷", "失重手雷", "EMP 炸彈", "強力EMP炸彈", "塑膠炸藥", "高能炸藥",
    "C3 破門炸藥", "爆破炸藥", "限制器", "聯動裝置", "引爆裝置", "精密引爆裝置",
    "三星智能爆炸手機",
]
DRUG_FIRST = ["生命之水", "細胞分裂藥劑"]
DRUG_AFTER = [
    "JET", "巫毒 Voodoo", "巴伏特 Buffout", "曼它特 Mentats", "狂躁劑 Psycho", "興奮劑",
    "星際機槍兵興奮劑", "A型毒品", "B型毒品", "C型毒品", "D型毒品", "E型毒品",
]
NOBRANCH_OTHER = [
    "木刀", "袖劍", "宮天梳", "單兵火焰噴射器", "警用電棍", "特製紙牌", "蝴蝶刀",
    "大麴劍", "大型棍棒", "招架匕首", "大騎槍", "蓋塔式衝擊矛", "噴射戰錘", "助力劍",
    "增壓戰刃", "增壓手甲", "重型臂鎧", "助力弓", "初級射手", "騎士劍", "十字槍",
    "流星錘", "舌卷劍", "重擊棍棒", "強力破壞者", "鐵血戰士雙頭矛", "定製長劍",
    "蜂窩式自動守衛崗哨", "狼蛛自動炮臺", "磁性飛碟控制器", "合金武士刀", "合金肋差",
    "多功能特種弓", "鐵血飛盤", "電動鏈鋸劍", "高振動粒子刀",
]
NOBRANCH_PISTOL = [
    "小型左輪手槍", "大型左輪手槍", "小型自動手槍", "大型自動手槍", "大型半自動手槍",
    "魯格 P08", "迷你鑰匙鏈左輪手槍", "改良型左輪", "非致命性電擊防暴槍",
]
NOBRANCH_SHOTGUN = ["Herzog 散彈槍", "散彈槍", "退魔聖焰 (Winchester)", "連發散彈槍", "射流槍"]
NOBRANCH_MG = ["衝鋒槍", "輕型機槍", "MG3", "重型機槍", "六管轉輪機槍", "Gane 重機槍"]

PAGES = [
    dict(
        id="wupin_科技本質_D級系列武器_D級手槍系列", name="D級手槍系列",
        rel="科技本質/D級系列武器/D級手槍系列", summary="D 級手槍系列：", default_level="D",
        payloads=[dict(kind="items", title="D級手槍系列", items=D_PISTOL)],
    ),
    dict(
        id="wupin_科技本質_D級系列武器_D級機槍系列", name="D級機槍系列",
        rel="科技本質/D級系列武器/D級機槍系列", summary="D 級機槍系列：", default_level="D",
        payloads=[dict(kind="items", title="D級機槍系列", items=D_MG)],
    ),
    dict(
        id="wupin_科技本質_D級系列武器_D級炮系列", name="D級炮系列",
        rel="科技本質/D級系列武器/D級炮系列", summary="D 級炮類武器系列：", default_level="D",
        payloads=[dict(kind="items", title="D 級炮類武器系列", items=D_CANNON)],
    ),
    dict(
        id="wupin_科技本質_基礎冷兵器模板", name="基礎冷兵器模板",
        rel="科技本質/基礎冷兵器模板", summary=None, default_level=None,
        table=True,
    ),
    dict(
        id="wupin_科技本質_基礎特殊武器", name="基礎特殊武器",
        rel="科技本質/基礎特殊武器", summary="特殊武器：", default_level=None,
        payloads=[dict(kind="items", title="特殊武器", items=SPECIAL)],
    ),
    dict(
        id="wupin_科技本質_消耗品_其他消耗品", name="其他消耗品",
        rel="科技本質/消耗品/其他消耗品", summary=None, default_level=None,
        payloads=[dict(kind="items", title="其他消耗品", items=OTHER_CONSUMABLE)],
    ),
    dict(
        id="wupin_科技本質_消耗品_彈藥", name="彈藥",
        rel="科技本質/消耗品/彈藥", summary=None, default_level=None,
        payloads=[
            dict(kind="prose", title="消耗品", marker="消耗品"),
            dict(kind="prose", title="基礎彈藥", marker="基礎彈藥"),
            dict(kind="prose", title="特種彈藥", marker="特種彈藥"),
            dict(kind="prose", title="子彈的改造分爲兩種", marker="子彈的改造分爲兩種"),
            dict(kind="prose", title="所有子彈可改造類型", marker="所有子彈可改造類型"),
            dict(kind="items", title="所有子彈可改造類型", items=AMMO_FIRST),
            dict(kind="prose", title="手槍彈，步槍彈，機槍彈可改造類型", marker="手槍彈，步槍彈，機槍彈可改造類型"),
            dict(kind="items", title="手槍彈，步槍彈，機槍彈可改造類型", items=AMMO_MAIN),
            dict(kind="prose", title="霰彈可改造類型", marker="霰彈可改造類型"),
            dict(kind="items", title="霰彈可改造類型", items=AMMO_SHELL),
            dict(kind="prose", title="榴彈可改造類型", marker="榴彈可改造類型"),
            dict(kind="items", title="榴彈可改造類型", items=AMMO_GRENADE),
            dict(kind="prose", title="高斯子彈可改造類型", marker="高斯子彈可改造類型"),
            dict(kind="items", title="高斯子彈可改造類型", items=AMMO_GAUSS),
            dict(kind="prose", title="導彈可改造類型", marker="導彈可改造類型"),
            dict(kind="items", title="導彈可改造類型", items=AMMO_MISSILE),
        ],
    ),
    dict(
        id="wupin_科技本質_消耗品_爆炸物", name="爆炸物",
        rel="科技本質/消耗品/爆炸物", summary=None, default_level=None,
        payloads=[
            dict(kind="prose", title="爆炸物系列", marker="爆炸物系列"),
            dict(kind="items", title="爆炸物系列", items=EXPLOSIVE_MINES),
            dict(kind="prose", title="各種導彈", marker="各種導彈"),
            dict(kind="items", title="各種導彈", items=EXPLOSIVE_MISSILES),
            dict(kind="prose", title="手雷系列", marker="手雷系列"),
            dict(kind="items", title="手雷系列", items=EXPLOSIVE_GRENADES),
        ],
    ),
    dict(
        id="wupin_科技本質_消耗品_藥品", name="藥品",
        rel="科技本質/消耗品/藥品", summary=None, default_level=None,
        payloads=[
            dict(kind="items", title="藥品", items=DRUG_FIRST),
            dict(kind="prose", title="毒品", marker="毒品"),
            dict(kind="items", title="毒品", items=DRUG_AFTER),
        ],
    ),
    dict(
        id="wupin_科技本質_無支線系列武器_無支線其他武器", name="無支線其他武器",
        rel="科技本質/無支線系列武器/無支線其他武器", summary=None, default_level="無支線",
        payloads=[dict(kind="items", title="無支線其他武器", items=NOBRANCH_OTHER)],
    ),
    dict(
        id="wupin_科技本質_無支線系列武器_無支線手槍系列", name="無支線手槍系列",
        rel="科技本質/無支線系列武器/無支線手槍系列", summary="無支線手槍系列：", default_level="無支線",
        payloads=[dict(kind="items", title="無支線手槍系列", items=NOBRANCH_PISTOL)],
    ),
    dict(
        id="wupin_科技本質_無支線系列武器_無支線散彈槍系列", name="無支線散彈槍系列",
        rel="科技本質/無支線系列武器/無支線散彈槍系列", summary="無支線散彈槍系列：", default_level="無支線",
        payloads=[dict(kind="items", title="無支線散彈槍系列", items=NOBRANCH_SHOTGUN)],
    ),
    dict(
        id="wupin_科技本質_無支線系列武器_無支線機槍系列", name="無支線機槍系列",
        rel="科技本質/無支線系列武器/無支線機槍系列", summary="無支線機槍系列：", default_level="無支線",
        payloads=[dict(kind="items", title="無支線機槍系列", items=NOBRANCH_MG)],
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


def load_lines(rel):
    """R.parse_blocks + R.parse_strays，依錨點插入；CRLF 合併單空格，<br> 分行。"""
    blocks = R.parse_blocks("資源/物品/" + rel)
    strays = R.parse_strays("資源/物品/" + rel)
    by_anchor = {}
    for a, k, off, t in strays:
        by_anchor.setdefault(a, []).append(t)
    raw = []
    for no, off, t in blocks:
        raw.append(("p%d" % no, t))
        for st in by_anchor.pop(no, []):
            raw.append(("stray", st))
    for a in sorted(by_anchor):
        for st in by_anchor[a]:
            raw.append(("stray", st))
    lines = []
    for bi, (pid, t) in enumerate(raw):
        t = t.replace("\r\n", " ").replace("\r", " ")
        t = re.sub(r"[ \t\u3000]+", " ", t)
        for ln in t.split("\n"):
            ln = ln.strip()
            ln = re.sub(r"\s*=+\s*$", "", ln).strip()
            if not ln:
                continue
            lines.append(dict(block=bi, pid=pid, text=ln))
    return lines, blocks, strays


def parse_md(rel):
    """回傳 md-v2 的 heading 名詞表、每個 heading 內出現的欄位名。"""
    t = io.open(ROOT / "md-v2" / "資源" / "物品" / (rel + ".md"), encoding="utf-8").read()
    names = set()
    internal = {}
    cur = None
    for ln in t.splitlines():
        s = ln.rstrip()
        if not s.strip():
            continue
        if s.lstrip().startswith("#"):
            depth = len(s.lstrip()) - len(s.lstrip().lstrip("#"))
            if depth >= 3:
                cur = s.lstrip("#").strip()
                names.add(cur)
                internal.setdefault(cur, set())
            else:
                cur = None
            continue
        if cur is None or s.strip() == "---":
            continue
        m = re.match(r"^([^：:]{1,30})\s*[:：]\s*(.*)$", s.strip())
        if m:
            k = m.group(1).strip()
            if k in FIELD_KEYS:
                internal[cur].add(k)
    return names - NON_ABILITY, internal


def is_price_text(s):
    s = (s or "").strip()
    if not s or not re.search(r"[0-9０-９]", s):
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
        # 少數彈藥價格是說明句（「…價格爲D+100分1發」），D+100 仍為原文等級；
        # 只取句子中明確的「等級字母+」token，不自行補級。
        m = re.search(r"([A-Za-zＡ-Ｚａ-ｚ]+)\s*[＋+]", p)
    if not m:
        return None
    trans = str.maketrans(
        "ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ",
        "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz",
    )
    return m.group(1).translate(trans).upper()


def match_item_rest(line, name):
    """回傳 ('','') / ('price',值) / ('text',值)；不符回 None。"""
    raw = (line or "").strip()
    raw = re.sub(r"^=+\s*", "", raw)
    raw = re.sub(r"\s*=+$", "", raw).strip()
    n_name = nw(name)
    n_line = nw(raw)
    if not n_line.startswith(n_name):
        return None
    # 以原字元取出 name 之後的尾巴（entry 名稱可能含空白）
    j = 0
    i = 0
    while i < len(raw) and j < len(n_name):
        if raw[i].isspace():
            i += 1
            continue
        if raw[i] == n_name[j]:
            i += 1
            j += 1
        else:
            return None
    tail = raw[i:].strip()
    if tail in ("", "：", ":"):
        return ("", "")
    if tail.startswith("：") or tail.startswith(":"):
        tail = tail[1:].strip()
        if not tail:
            return ("", "")
        if is_price_text(tail):
            return ("price", strip_price_wrap(tail))
        return ("text", tail)
    if is_price_text(tail):
        return ("price", strip_price_wrap(tail))
    return None


def find_item(lines, cur, name):
    for i in range(cur, len(lines)):
        r = match_item_rest(lines[i]["text"], name)
        if r is not None:
            return i, r
    raise RuntimeError("找不到 item %r" % name)


def find_prose(lines, cur, marker):
    nm = nw(marker)
    for i in range(cur, len(lines)):
        t = nw(lines[i]["text"])
        if t == nm or t.startswith(nm + "：") or t.startswith(nm + ":"):
            return i
    raise RuntimeError("找不到 prose %r" % marker)


def find_summary(lines, summary):
    nm = nw(summary)
    for i, ln in enumerate(lines):
        if nw(ln["text"]) == nm:
            return i
    raise RuntimeError("找不到 summary %r" % summary)


# ---------------------------------------------------------------------------
# 欄位切分 / 組裝
# ---------------------------------------------------------------------------

_FIELD_PAT = None


def split_field_line(line):
    """把一行拆成 [(key,val)]；一行多欄位（CRLF 合併後）依已知欄位名切。"""
    global _FIELD_PAT
    m = re.match(r"^([^：:]{1,40})\s*[:：]\s*(.*)$", line)
    if not m:
        return [(None, line)]
    key = m.group(1).strip()
    rest = m.group(2)
    if key not in FIELD_KEYS:
        return [(key, rest)]
    if _FIELD_PAT is None:
        keys = sorted(FIELD_KEYS, key=len, reverse=True)
        _FIELD_PAT = re.compile(r"(?<!\S)(" + "|".join(re.escape(k) for k in keys) + r")\s*[:：]")
    cuts = list(_FIELD_PAT.finditer(rest))
    if not cuts:
        return [(key, rest)]
    out = []
    prev = 0
    prev_key = key
    for c in cuts:
        out.append((prev_key, rest[prev:c.start()].strip()))
        prev_key = c.group(1)
        prev = c.end()
    out.append((prev_key, rest[prev:].strip()))
    return out


def append_piece(pieces, block, text):
    text = clean_val(text)
    if text:
        pieces.append((block, text))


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


CORE_KEYS = {"本質", "價格", "分類", "體積", "尺寸", "前提", "描述", "簡介", "介紹", "注"}


def build_item(name, lines, start, end, heading_rest, ability_names, internal, default_level):
    item = dict(
        name=name, essence=None, price=None, category=None, size=None, level=None,
        stats=[], prerequisite=None, text="", abilities=[],
    )
    text_pieces = []
    note_pieces = []
    prereq_pieces = []
    unit_pieces = []  # for reverse check
    if heading_rest:
        if heading_rest[0] == "price":
            item["price"] = heading_rest[1]
        elif heading_rest[0] == "text":
            append_piece(text_pieces, lines[start]["block"], heading_rest[1])

    abilities = []
    cur_ab = None

    def close_ab():
        nonlocal cur_ab
        if cur_ab is not None:
            abilities.append(cur_ab)
            cur_ab = None

    for j in range(start + 1, end):
        ln = lines[j]
        block = ln["block"]
        text = ln["text"]
        for k, v in split_field_line(text):
            if k is None:
                s = v.strip()
                if s in ability_names:
                    close_ab()
                    cur_ab = dict(name=s, pieces=[])
                elif cur_ab is not None:
                    append_piece(cur_ab["pieces"], block, s)
                else:
                    append_piece(text_pieces, block, s)
                continue
            if k in ability_names:
                close_ab()
                cur_ab = dict(name=k, pieces=[])
                if v:
                    append_piece(cur_ab["pieces"], block, v)
                continue
            if cur_ab is not None and k in FIELD_KEYS and k not in internal.get(cur_ab["name"], set()):
                close_ab()
            if cur_ab is not None:
                # 能力內部的欄位/段落：保留原欄位名（只是把 heading 前綴改成一般文字）
                append_piece(cur_ab["pieces"], block, (k + "：" + v) if v else (k + "："))
                continue
            if k in CORE_KEYS:
                val = clean_val(v)
                if k == "本質":
                    if item["essence"] is None:
                        item["essence"] = val
                    else:
                        item["stats"].append(dict(k=k, v=val))
                elif k == "價格":
                    if item["price"] is None:
                        item["price"] = strip_price_wrap(val)
                    elif val and val != item["price"]:
                        item["stats"].append(dict(k=k, v=val))
                elif k == "分類":
                    if item["category"] is None:
                        item["category"] = val
                    else:
                        item["stats"].append(dict(k=k, v=val))
                elif k in ("體積", "尺寸"):
                    if item["size"] is None:
                        item["size"] = val
                    else:
                        item["stats"].append(dict(k=k, v=val))
                elif k == "前提":
                    if val:
                        prereq_pieces.append((block, val))
                elif k in ("描述", "簡介", "介紹"):
                    append_piece(text_pieces, block, val)
                elif k == "注":
                    append_piece(note_pieces, block, val)
            else:
                item["stats"].append(dict(k=k, v=clean_val(v)))
    close_ab()

    item["text"] = join_pieces(text_pieces)
    item["prerequisite"] = join_pieces(prereq_pieces) if prereq_pieces else None
    item["abilities"] = [
        dict(name=a["name"], text=join_pieces(a["pieces"])) for a in abilities
    ]
    item["level"] = default_level if default_level is not None else level_of_price(item["price"])
    if note_pieces:
        item["note"] = join_pieces(note_pieces)
    return item


def build_prose(lines, start, end, title):
    t = lines[start]["text"].strip()
    pieces = []
    m = re.match(r"^([^：:]{1,40})\s*[:：]\s*(.*)$", t)
    if m and nw(m.group(1)) == nw(title):
        body = m.group(2).strip()
    elif nw(t) == nw(title):
        body = ""
    else:
        # marker 後直接接價格/標題時不該到這裡；保留原文作為正文以避免遺失
        body = t
    if body:
        append_piece(pieces, lines[start]["block"], body)
    for j in range(start + 1, end):
        ln = lines[j]
        append_piece(pieces, ln["block"], ln["text"])
    return dict(kind="prose", title=title, text=join_pieces(pieces))


def build_generic(cfg):
    rel = cfg["rel"]
    lines, blocks, strays = load_lines(rel)
    # 原文「價格C+1000」（無冒號）是 D 型毒品的價格欄；只在內部補回欄位分隔符，
    # 值仍照原文，玩家文字不會看到這個內部處理。
    for ln in lines:
        s = ln["text"].strip()
        if s.startswith("價格") and not re.match(r"^價格\s*[:：]", s):
            m = re.match(r"^價格\s*(.+)$", s)
            if m and is_price_text(m.group(1)):
                ln["text"] = "價格：" + m.group(1).strip()
    ability_names, internal = parse_md(rel)
    cur = 0
    summary = cfg.get("summary") or ""
    used = set()
    summary_idx = None
    if summary:
        summary_idx = find_summary(lines, summary)
        summary = lines[summary_idx]["text"].strip()
        used.add(summary_idx)
        cur = summary_idx + 1

    payloads = []
    for p in cfg["payloads"]:
        if p["kind"] == "items":
            for nm in p["items"]:
                idx, rest = find_item(lines, cur, nm)
                payloads.append(dict(kind="item", name=nm, start=idx, rest=rest, title=p["title"]))
                cur = idx + 1
        else:
            idx = find_prose(lines, cur, p["marker"])
            payloads.append(dict(kind="prose", title=p["title"], start=idx))
            cur = idx + 1

    for i, p in enumerate(payloads):
        p["end"] = payloads[i + 1]["start"] if i + 1 < len(payloads) else len(lines)
        used.update(range(p["start"], p["end"]))

    sections = []
    current_items = None
    for p in payloads:
        if p["kind"] == "prose":
            sec = build_prose(lines, p["start"], p["end"], p["title"])
            if sec["text"].strip():
                sections.append(sec)
            current_items = None
        else:
            item = build_item(
                p["name"], lines, p["start"], p["end"], p["rest"], ability_names,
                internal, cfg.get("default_level"),
            )
            if current_items is None or current_items["title"] != p["title"]:
                current_items = dict(kind="items", title=p["title"], items=[])
                sections.append(current_items)
            current_items["items"].append(item)

    doc = dict(
        schema="uhtrpg-resource/1", id=cfg["id"], type="物品", name=cfg["name"],
        source="資源/物品/" + rel, essence="科技本質", prerequisite=None, oncePrice=None,
        summary=summary, sections=sections, notes=[],
    )
    uncovered = [i for i in range(len(lines)) if i not in used]
    meta = dict(
        blocks=len(blocks), strays=len(strays), lines=len(lines),
        uncovered_lines=uncovered, uncovered_blocks=sorted({lines[i]["block"] for i in uncovered}),
        summary_idx=summary_idx,
    )
    return doc, lines, blocks, strays, meta


# ---------------------------------------------------------------------------
# 基礎冷兵器模板：HTML 表格逐列
# ---------------------------------------------------------------------------

def html_text(frag):
    frag = re.sub(r"(?is)<br\s*/?>", " ", frag)
    frag = re.sub(r"(?is)<[^>]+>", " ", frag)
    frag = (frag.replace("&nbsp;", " ").replace("&amp;", "&")
                .replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"'))
    return re.sub(r"\s+", " ", frag).strip()


def get_tables(rel):
    t = io.open(ROOT / "Resource" / "資源" / "物品" / rel / "index.html", encoding="utf-8", errors="replace").read()
    tables = []
    for tb in re.findall(r"(?is)<table.*?</table>", t):
        rows = []
        for tr in re.findall(r"(?is)<tr[^>]*>(.*?)</tr>", tb):
            cells = re.findall(r"(?is)<t[dh][^>]*>(.*?)</t[dh]>", tr)
            rows.append([html_text(c) for c in cells])
        if rows:
            tables.append(rows)
    return tables


def build_table_page(cfg):
    rel = cfg["rel"]
    lines, blocks, strays = load_lines(rel)
    tables = get_tables(rel)
    if len(tables) != 2:
        raise RuntimeError("表格數 %d != 2" % len(tables))
    intro_text = "\n\n".join(clean_val(lines[i]["text"]) for i in range(1, 4))
    # notes after first table: stray 說明： + p209-p213
    note_parts = []
    for i, ln in enumerate(lines):
        if nw(ln["text"]) == nw("說明") or nw(ln["text"]) == nw("說明："):
            continue
        if 208 <= i + 1 <= 213:  # p209..p213 in R numbering; lines 0-based differs from block numbering
            pass
    # 直接以 block pid 取原文，避免行號與 p 號混用
    by_pid = {}
    for ln in lines:
        by_pid.setdefault(ln["pid"], []).append(ln["text"])
    # stray 說明：不進正文，title 已用「說明」
    for pid in ["p209", "p210", "p211", "p212", "p213"]:
        for txt in by_pid.get(pid, []):
            clean = clean_val(txt)
            if clean:
                note_parts.append(clean)

    def rows_to_items(rows, table_header):
        out = []
        for row in rows[1:]:
            if len(row) < 7:
                continue
            # 7 欄：武器/傷害/專業/分類/傷害類型/體積/特性(或合併欄名)
            name, dmg, prof, cat, dtype, size, trait = row[:7]
            item = dict(
                name=name, essence="科技本質", price="10 分", category=cat,
                size=size, level=None,
                stats=[
                    dict(k=table_header[0], v=dmg),
                    dict(k=table_header[1], v=prof),
                    dict(k=table_header[2], v=dtype),
                    dict(k=table_header[3], v=trait),
                ],
                prerequisite=None, text=trait, abilities=[],
            )
            out.append(item)
        return out

    h1 = ["傷害", "專業", "傷害類型", "武器基本屬性/武器特殊屬性/特性"]
    h2 = ["傷害", "專業", "傷害類型", "特性"]
    items1 = rows_to_items(tables[0], h1)
    items2 = rows_to_items(tables[1], h2)

    sections = [
        dict(kind="prose", title="近戰人造冷兵器", text=intro_text),
        dict(kind="items", title="近戰人造冷兵器", items=items1),
    ]
    if note_parts:
        sections.append(dict(kind="prose", title="說明", text="\n\n".join(note_parts)))
    sections.append(dict(kind="items", title="遠程冷兵器", items=items2))

    doc = dict(
        schema="uhtrpg-resource/1", id=cfg["id"], type="物品", name=cfg["name"],
        source="資源/物品/" + rel, essence="科技本質", prerequisite=None, oncePrice=None,
        summary="", sections=sections, notes=[],
    )
    meta = dict(
        blocks=len(blocks), strays=len(strays), lines=len(lines),
        uncovered_lines=[], uncovered_blocks=[], summary_idx=None,
        table_rows=[len(items1), len(items2)],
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


def rev_check(doc, lines, blocks, strays):
    src = "".join(nw(t) for _, _, t in blocks) + "".join(nw(t) for _, _, _, t in strays)
    fails = []
    for path, s in iter_strings(doc):
        # 只檢查玩家載荷；schema/id/source 與由檔名/頁名推得的標題不查
        if path == "/name" or path in ("/schema", "/id", "/type", "/source", "/summary"):
            continue
        if path.endswith("/kind") or "/title" in path or "/level" in path:
            continue
        if not s.strip():
            continue
        # 段落級回查：合併後的多段拆回去逐段查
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
        summary=bool(doc.get("summary")),
    )


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    all_meta = []
    for cfg in PAGES:
        if cfg.get("table"):
            doc, lines, blocks, strays, meta = build_table_page(cfg)
        else:
            doc, lines, blocks, strays, meta = build_generic(cfg)
        path = OUT / (cfg["id"] + ".json")
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2)
            f.write("\n")
        st = stats_of(doc)
        regex_hits = [(p, m.group(0)) for p, s in iter_strings(doc) for m in PLAYER_RE.finditer(s)]
        ref_keys = [k for k in iter_keys(doc) if k == "ref"]
        rev = rev_check(doc, lines, blocks, strays)
        meta.update(st)
        meta["id"] = cfg["id"]
        meta["regex"] = regex_hits
        meta["ref"] = ref_keys
        meta["rev_fail"] = rev
        all_meta.append(meta)
        print("==", cfg["id"])
        print("   items=%d blocks=%d strays=%d lines=%d prose=%d abilities=%d summary=%s" % (
            st["items"], meta["blocks"], meta["strays"], meta["lines"], st["prose"],
            st["abilities"], st["summary"]))
        print("   uncovered_lines=%s regex=%d ref=%d rev_fail=%d" % (
            meta["uncovered_lines"], len(regex_hits), len(ref_keys), len(rev)))
        if "table_rows" in meta:
            print("   table_rows=%s" % (meta["table_rows"],))
        for x in rev[:12]:
            print("   REV", x)
        for x in regex_hits[:10]:
            print("   REGEX", x)
    print("TOTAL files=%d items=%d prose=%d abilities=%d" % (
        len(all_meta), sum(m["items"] for m in all_meta),
        sum(m["prose"] for m in all_meta), sum(m["abilities"] for m in all_meta)))


if __name__ == "__main__":
    main()
