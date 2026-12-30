# -*- coding: utf-8 -*-
"""物品 pilot 6 檔 builder（DEV-A / 2026-12-29）。

結構：以 md-v2 的 ### / #### 標題名作為「特性名」詞表（原文 HTML 無標題標籤），
正文/欄位值全部取自 R.parse_blocks + R.parse_strays（原文權威）。
每檔 item 名單明確列出（md-v2 的 ## 有漏/誤，尤其載具頁）。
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

CORE = ["本質", "價格", "分類", "體積", "前提", "描述", "注"]

# 欄位名（去冒號）。用於：能力內遇到此類欄位即結束能力、以及多欄位黏在同一行的切分。
STAT_KEYS = set(CORE) | {
    "武器基本屬性", "武器特殊屬性", "武器基礎屬性", "盔甲基本屬性", "盔甲特殊屬性",
    "耗能", "能耗", "升級", "認主", "套裝", "專長", "屬性增強", "武器系統", "重武器",
    "防禦", "生命", "生命值", "攻擊", "體積調整", "特殊", "效果", "需求", "前置", "增幅",
    "非封閉", "武器", "攻擊類型", "專業", "載具本質", "載具類型", "出力", "載員", "能源",
    "速度", "護甲", "硬度", "裝甲值", "裝甲", "機動", "成員", "動力", "基本速度", "最高速度",
    "基礎速度", "尺寸", "重量", "結構", "基礎防禦", "基礎防禦值", "載員情況", "乘員", "特性",
    "武器傷害", "武器傷害類型", "移動能力", "加速度", "靈活性", "關鍵詞", "簡介", "改造", "HP", "ＨＰ",
    "其他裝備", "附加裝置", "額外系統", "載具類型", "技術諸元", "載具特性",
}
# 只對「可能多欄位黏在同一行」的技術欄位做切分（描述/能力文字不切）
SPLIT_KEYS = {
    "體積", "生命", "生命值", "護甲", "硬度", "裝甲值", "裝甲", "速度", "加速度", "靈活性",
    "出力", "機動", "載員", "載員情況", "成員", "動力", "基本速度", "最高速度", "基礎速度",
    "尺寸", "重量", "結構", "基礎防禦", "基礎防禦值", "能源", "特性", "乘員", "武器系統",
    "移動能力", "耗能", "能耗", "升級", "載具本質", "載具類型", "技術諸元", "載具特性", "HP", "ＨＰ",
}

# 載具頁 md-v2 把技術欄位也當成 ### 標題者，排除於「特性名詞表」外（改為 stats）。
VEHICLE_STATLIKE = {
    "成員", "動力", "基本速度", "最高速度", "尺寸", "重量", "結構", "裝甲", "機動",
    "基礎防禦", "硬度", "裝甲值", "基礎速度", "載員情況", "機動性", "飛行速度", "勁爆加速",
    "生存能力", "基礎防禦值", "裝甲值", "載員", "能源", "特性", "速度",
}

ITEM_LISTS = {
    "wupin_特異本質_D級武器": [
        "空氣槍", "IXA變身器（原型機）", "假面騎士IXA鎧甲", "IXA槍刃", "IXA鋼劍",
        "IXA昇華器（手槍）", "大橙丸", "無名大太刀 _ 「六銅錢」", "天使衝擊槍", "空氣炮",
        "鋸齒砍刀", "獵人大斧", "鋸齒長矛", "板磚", "金絲手套", "鳴神尊", "俄羅斯輪盤賭",
        "合金射擊者", "絕刀?鉋", "無名太刀 _ 「天下布武」", "超震動性分子切斷器鏡片",
        "來福鏢發射器鏡片", "微波黑洞發射器鏡片", "天使之杖", "光刀", "拉傑爾之線",
        "夜兔族雨傘", "X 手套", "X 手套 Ver · V.R", "X 手套 Ver.X",
    ],
    "wupin_魔幻本質_D級武器": [
        "黑曜石制匕首", "法師的護身之劍", "鳳翅鎦金钂", "生命短杖", "“警惕”", "霸王槍",
        "穿透命運的七支刀", "“寂滅”型號手槍", "閃亮之杖", "血匕首", "原力法杖", "魔法掃帚",
        "勇氣之劍", "天蠶手套", "麒麟手套", "五毒手套", "巨人之刃", "名器·北辰長槍", "墨斗",
        "冥火之牙", "天狼弓", "金棒", "名器·搖光槍", "長弓追翼", "特殊專長 - 追翼傳承 1",
        "鍾刃——二十四時", "初刻", "追刻", "終刻", "對魔用特種手槍 Jackal", "法蘭匕首", "巨劍",
        "海德騎士長劍", "羽翼騎士斷頭斧", "妖刀", "觸手魔鞭", "古劍 - 靜嶽", "機器必須死",
        "幽靈必須死", "螺旋劍（ Kaladbolg/Caladbolg ）", "神通棍", "赤原獵犬（ Hrunting/Frunting ）",
        "百變魔杖——卡雷德 修克蘇基",
    ],
    "wupin_科技本質_D級系列武器_D級步槍系列": [
        "高斯狙擊步槍", "C-14 高斯步槍", "高能粒子脈衝步槍", "爆矢步槍", "正陽離子狙擊步槍",
        "共和國低維武裝槍械", "猛獁 M1- 巨齒獸", "文迪卡特種步槍（ Vendicare Exitus Rifle ）",
        "M6G 斯巴達鐳射槍",
    ],
    "wupin_防具_科技輕甲": [
        "UNSC 陸戰隊護甲", "藤甲", "ODST 護甲", "GANTZ 戰鬥服", "“孤狼”超輕型動力裝甲",
        "夜影", "強化背心", "標準防彈衣", "近未來戰鬥裝甲", "SPI 半動力潛入甲", "液體金屬裝甲",
        "全息服", "幽靈戰士特種作戰服", "蝙蝠戰衣", "對超人特戰用蝙蝠戰衣",
    ],
    "wupin_載具_D級機械類載具": [
        "自行車", "熱氣球", "全地形輪椅 RipChair3", "葉蘭舟", "單兵火箭揹包", "沙漠襲擊者", "飛艇",
        "高速懸浮滑板 MKX", "對降魔用靈子甲冑原型機『櫻武』", "稀有鳥", "主戰坦克",
        "Ａｒｍｏｒｅｄ Ｐｅｒｓｏｎａｌ Ｕｎｉｔ（ＡＰＵ）", "高速懸浮機車", "鐮刀步行機甲",
        "光輪摩托", "猛禽六型", "道奇 - 戰斧", "“此世全部之惡”單兵戰車", "黑鷹直升機（夜鶯直升機）",
        "“ 狩獵者 ” 殺戮機甲", "大小姐量產型搭載機器人", "GANMEN 【螺巖】", "88 式自走火炮",
    ],
    "wupin_物品附魔與改造_物品改造": [
        "射擊輔助手臂（一隻）", "槍械附加插件系列", "捆綁式彈匣", "聲光抑制器", "激光瞄準器", "槍帶",
        "刺刀", "握把", "戰術手電", "熱成像瞄準具", "可變式摺疊槍托", "反射式瞄準具", "空爆榴彈",
        "消聲插件", "隱藏型槍械補給模塊", "激光 指示器", "空間壓縮插件 B", "高精度光學瞄準鏡",
        "射擊穩定插件", "模塊化槍管結構", "掃描穩定器", "人體工程學制退器", "自穩定雙管結構",
        "空間壓縮插件", "特殊螺旋線改造", "大口徑", "刃擊槍", "鏈鋸武器", "動力武器", "電磁加速裝置",
        "治療射線應用儀", "重量級", "物品改造-EX系統", "動能武器", "蟲洞發生裝置", "矢量波干擾裝置",
        "重力場發生器", "霧斬", "極效聚能環", "演算槍炮『 Smart Weapon 』", "相位武器", "超空間模塊",
        "熱源特徵干擾塗層", "反應裝甲", "超大容量電容", "止痛劑自動注射器", "導能胸板", "人工智能",
        "重力牆", "“離世庭院”單兵輔助作戰模塊",
    ],
}

PAGES = [
    dict(id="wupin_特異本質_D級武器", name="D級武器", rel="特異本質/D級武器", topdir="特異本質"),
    dict(id="wupin_魔幻本質_D級武器", name="D級武器", rel="魔幻本質/D級武器", topdir="魔幻本質"),
    dict(id="wupin_科技本質_D級系列武器_D級步槍系列", name="D級步槍系列",
         rel="科技本質/D級系列武器/D級步槍系列", topdir="科技本質"),
    dict(id="wupin_防具_科技輕甲", name="科技輕甲", rel="防具/科技輕甲", topdir="防具"),
    dict(id="wupin_載具_D級機械類載具", name="D級機械類載具", rel="載具/D級機械類載具", topdir="載具"),
    dict(id="wupin_物品附魔與改造_物品改造", name="物品改造", rel="物品附魔與改造/物品改造",
         topdir="物品附魔與改造"),
]


def nw(s):
    """移除所有空白（含全形空白）用於比對。"""
    return re.sub(r"[\s\u3000]+", "", s)


def clean_heading(s):
    s = s.strip()
    s = re.sub(r"^#+\s*", "", s)
    return s.strip()


def parse_md(rel):
    """回傳 (abilities 名詞表, ability->body 欄位名集合, md 行序)。"""
    t = io.open(ROOT / "md-v2" / "資源" / "物品" / (rel + ".md"), encoding="utf-8").read()
    names = set()
    internal = {}
    cur = None
    first = True
    for ln in t.splitlines():
        s = ln.rstrip()
        if not s.strip():
            continue
        if s.lstrip().startswith("#"):
            depth = len(s.lstrip()) - len(s.lstrip().lstrip("#"))
            if depth >= 3:  # 只收 ### / #### / ##### / ###### 為特性名；## 是 item/導言
                cur = clean_heading(s)
                names.add(cur)
                internal.setdefault(cur, set())
            else:
                cur = None
            continue
        if s.strip() == "---":
            continue
        m = re.match(r"^([^：:]{1,30})\s*[:：]\s*(.*)$", s.strip())
        if m and cur:
            k = m.group(1).strip()
            if k in STAT_KEYS:
                internal[cur].add(k)
    return names, internal


def load_lines(rel):
    """原文 p 段 + 游離段，依序插入；回傳 [{block, text}]。
    段內 CRLF→單空格；<br> 產生的 \n 切行（每行一個欄位/能力單位）。"""
    blocks = R.parse_blocks("資源/物品/" + rel)
    strays = R.parse_strays("資源/物品/" + rel)
    # strays: (anchor, sub, offset, text) → 緊接在 anchor 段之後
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
    for b, (pid, t) in enumerate(raw):
        t = t.replace("\r\n", " ").replace("\r", " ")
        for ln in t.split("\n"):
            ln = ln.strip()
            if not ln or re.fullmatch(r"[=\-—_·．.\s]+", ln):
                continue
            lines.append(dict(block=b, pid=pid, text=ln))
    return lines, blocks, strays


PRICE_RE = re.compile(r"^[A-Za-zＡ-Ｚａ-ｚ\s＋+0-9０-９（）()分.]+$")


def is_price_text(s):
    s = s.strip()
    if not s or not re.search(r"[0-9０-９]", s):
        return False
    return bool(PRICE_RE.match(s))


def match_item_line(line, name):
    """回傳 heading 行的剩餘（價格等）或 None。"""
    t = re.sub(r"^=+\s*", "", line.strip())
    # 「武器改造：重量級」→ 名稱前有 xx： 前綴
    rest = None
    if nw(t).startswith(nw(name)):
        i = 0
        # 依原字元前進，找到 name（忽略空白）
        j = 0
        while i < len(t) and j < len(nw(name)):
            if t[i].isspace():
                i += 1
                continue
            if t[i] == nw(name)[j]:
                i += 1
                j += 1
            else:
                break
        rest = t[i:]
    elif re.search(r"[:：]\s*" + re.escape(name) + r"\s*$", t):
        rest = ""
    else:
        return None
    rest = rest.strip()
    if rest == "":
        return rest
    if is_price_text(rest):
        return rest
    return None


def strip_price_wrap(rem):
    rem = rem.strip()
    if len(rem) >= 2 and rem[0] in "（(" and rem[-1] in "）)":
        rem = rem[1:-1].strip()
    return rem


def level_of(price):
    if not price:
        return None
    p = price.strip()
    if "無支線" in p:
        return "無支線"
    m = re.match(r"^[（(]?\s*([A-Za-zＡ-Ｚａ-ｚ]+)\s*[＋+]", p)
    if not m:
        return None
    trans = str.maketrans("ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ",
                          "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")
    return m.group(1).translate(trans).upper()


def split_multi(line):
    """將黏在同一行的多個技術欄位切開；回傳 [(k,v)]。"""
    m = re.match(r"^([^：:]{1,30})\s*[:：]\s*(.*)$", line)
    if not m:
        return [(None, line)]
    key = m.group(1).strip()
    if key not in SPLIT_KEYS:
        return [(key, m.group(2).strip())]
    rest = m.group(2)
    keys = sorted(SPLIT_KEYS, key=len, reverse=True)
    pat = re.compile("(" + "|".join(re.escape(k) for k in keys) + r")\s*[:：]")
    cuts = list(pat.finditer(rest))
    out = []
    prev = 0
    prev_key = key
    for c in cuts:
        out.append((prev_key, rest[prev:c.start()].strip()))
        prev_key = c.group(1)
        prev = c.end()
    out.append((prev_key, rest[prev:].strip()))
    return out


NOCOLON_KEYS = ["基本速度", "最高速度", "裝甲值", "生命值", "體積", "生命", "硬度", "出力",
                "機動", "速度", "護甲", "結構", "重量", "尺寸", "載員"]
NC_RE = re.compile(r"(" + "|".join(re.escape(k) for k in NOCOLON_KEYS) + r")\s+(.*?)"
                   r"(?=\s*[，,]\s*(?:" + "|".join(re.escape(k) for k in NOCOLON_KEYS) + r")\s+|$)")


def split_nocolon(line):
    """原文有『體積 12 ，生命 20』這類無冒號技術欄位（如 88 式自走火炮）。"""
    if re.search(r"[：:]", line):
        return None
    ks = "|".join(re.escape(k) for k in NOCOLON_KEYS)
    if not re.match(r"^(" + ks + r")\s+", line):
        return None
    out = [(m.group(1), m.group(2).strip()) for m in NC_RE.finditer(line)]
    return out or None


def line_units(line):
    u = split_nocolon(line)
    if u:
        return u
    return split_multi(line)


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


def clean_val(text):
    text = text.strip()
    text = re.sub(r"\s*=+\s*$", "", text).strip()
    return text


def add_piece(pieces, block, text):
    text = clean_val(text)
    if text == "":
        return
    pieces.append((block, text))


def build_page(cfg):
    rel = cfg["rel"]
    names, internal = parse_md(rel)
    ability_names = set(names)
    if cfg["topdir"] == "載具":
        ability_names -= VEHICLE_STATLIKE
    ability_names -= set(CORE)
    lines, blocks, strays = load_lines(rel)

    # ---- 頁首 prose / summary ----
    summary = ""
    prose_sections = []
    first_item = None
    for i, ln in enumerate(lines):
        if match_item_line(ln["text"], ITEM_LISTS[cfg["id"]][0]) is not None:
            first_item = i
            break
    if first_item is None:
        raise RuntimeError("找不到第一個 item：%s" % cfg["id"])
    head_lines = lines[:first_item]
    head_texts = []
    for ln in head_lines:
        t = ln["text"].strip()
        if t == cfg["name"] or t == cfg["name"] + "：":
            continue  # 頁標題
        if t in ("物品", "物品改造") and cfg["id"].endswith("物品改造"):
            continue
        head_texts.append(ln)
    if head_texts:
        t0 = head_texts[0]["text"]
        m = re.match(r"^([^：:]{1,20})\s*[:：]\s*(.*)$", t0)
        if m and m.group(2).strip():
            prose_sections.append(dict(kind="prose", title=m.group(1).strip(), text=m.group(2).strip()))
        elif m and not m.group(2).strip():
            # 只有標題（如「D 級步槍系列：」）
            summary = t0
        else:
            prose_sections.append(dict(kind="prose", title="說明", text=t0))

    # ---- item 邊界 ----
    names_list = ITEM_LISTS[cfg["id"]]
    starts = []
    cur = first_item
    for nm in names_list:
        found = None
        for j in range(cur, len(lines)):
            rest = match_item_line(lines[j]["text"], nm)
            if rest is not None:
                found = (j, rest)
                break
        if not found:
            raise RuntimeError("%s: 找不到 item %r" % (cfg["id"], nm))
        starts.append((nm, found[0], found[1]))
        cur = found[0] + 1

    items = []
    counters = dict(item_heading=0, core=0, stats=0, text=0, ability=0, note=0, dropped=0)
    warnings = []
    all_pieces = []  # (block, text) for reverse check
    consumed = set()

    for idx, (nm, st, rest_head) in enumerate(starts):
        end = starts[idx + 1][1] if idx + 1 < len(starts) else len(lines)
        item = dict(name=nm, essence=None, price=None, category=None, size=None, level=None,
                    stats=[], prerequisite=None, text="", abilities=[], note=None)
        consumed.add(st)
        counters["item_heading"] += 1
        head_price = clean_val(strip_price_wrap(rest_head)) if rest_head else None
        if rest_head is not None and rest_head != "" and head_price:
            item["price"] = head_price
        # 重量級：「武器改造：重量級」前綴略去（記於 warnings）
        if lines[st]["text"].strip() != nm and nw(lines[st]["text"]).strip("=").startswith(nw("武器改造")):
            warnings.append("重量級 名稱前綴「武器改造：」略去")
        # 收集單位（含黏行切分）
        units = []
        for j in range(st + 1, end):
            ln = lines[j]
            for k, v in line_units(ln["text"]):
                units.append(dict(j=j, block=ln["block"], pid=ln["pid"], k=k, v=v, raw=ln["text"]))
                consumed.add(j)
        # 大口徑：名稱後單獨一行的裸價格
        if units and units[0]["k"] is None and is_price_text(units[0]["v"]) and item["price"] is None:
            item["price"] = units[0]["v"].strip()
            units = units[1:]

        mp = {"本質": "essence", "價格": "price", "分類": "category", "體積": "size",
              "前提": "prerequisite", "注": "note", "描述": "_desc", "尺寸": "size",
              "簡介": "_text", "介紹": "_text"}
        text_pieces, note_pieces = [], []
        abil = []  # list of dict(name, pieces)
        cur_ab = None

        def close_ab():
            nonlocal cur_ab
            if cur_ab is not None:
                abil.append(cur_ab)
                cur_ab = None

        for u in units:
            k, v = u["k"], u["v"]
            if k is None:
                # 無冒號段落；若整行等於 md-v2 特性名（如 h4 無人頭），視為特性開頭
                if v.strip() in ability_names:
                    close_ab()
                    cur_ab = dict(name=v.strip(), pieces=[])
                    counters["ability"] += 1
                    continue
                if cur_ab is not None:
                    add_piece(cur_ab["pieces"], u["block"], v)
                    counters["ability"] += 1
                else:
                    add_piece(text_pieces, u["block"], v)
                    counters["text"] += 1
                continue
            # 能力？
            if k in ability_names:
                close_ab()
                cur_ab = dict(name=k, pieces=[])
                if v:
                    add_piece(cur_ab["pieces"], u["block"], v)
                counters["ability"] += 1
                continue
            if cur_ab is not None and k not in internal.get(cur_ab["name"], set()) and \
                    (k in CORE or k in STAT_KEYS):
                close_ab()
            if cur_ab is not None:
                add_piece(cur_ab["pieces"], u["block"], (k + "：" + v) if v else (k + "："))
                counters["ability"] += 1
                continue
            if k in mp:
                if k == "本質":
                    if item["essence"] is None:
                        item["essence"] = clean_val(v)
                    elif is_price_text(v) and item["price"] is None:
                        item["price"] = clean_val(strip_price_wrap(v))
                        warnings.append("%s：第二個「本質」實為價格 %s" % (nm, v))
                    else:
                        item["stats"].append(dict(k=k, v=v))
                        counters["stats"] += 1
                elif k == "價格":
                    if item["price"] is None:
                        item["price"] = clean_val(v)
                    elif clean_val(v) != item["price"]:
                        item["stats"].append(dict(k=k, v=clean_val(v)))
                        counters["stats"] += 1
                elif k in ("描述", "簡介", "介紹"):
                    add_piece(text_pieces, u["block"], v)
                    counters["text"] += 1
                elif k == "注":
                    add_piece(note_pieces, u["block"], v)
                    counters["note"] += 1
                else:
                    if item[mp[k]] is None:
                        item[mp[k]] = clean_val(v)
                    else:
                        item["stats"].append(dict(k=k, v=clean_val(v)))
                        counters["stats"] += 1
                all_pieces.append((u["block"], v))
                continue
            # 其餘有冒號欄位 → stats
            item["stats"].append(dict(k=k, v=clean_val(v)))
            counters["stats"] += 1
            all_pieces.append((u["block"], v))
        close_ab()
        # 註與能力名也納入 reverse 檢查（能力名取自原行前綴）
        for p in text_pieces + note_pieces:
            all_pieces.append(p)
        for a in abil:
            all_pieces.extend(a["pieces"])
            all_pieces.append((-1, a["name"]))
        item["text"] = join_pieces(text_pieces)
        item["note"] = join_pieces(note_pieces) if note_pieces else None
        item["abilities"] = [dict(name=a["name"], text=join_pieces(a["pieces"])) for a in abil]
        item["level"] = level_of(item["price"])
        # 保持 key 順序；note 無則省略
        if item["note"] is None:
            item.pop("note")
        items.append(item)

    sections = list(prose_sections)
    sections.append(dict(kind="items", title=cfg["name"], items=items))
    doc = dict(schema="uhtrpg-resource/1", id=cfg["id"], type="物品", name=cfg["name"],
               source="資源/物品/" + rel,
               essence=(cfg["topdir"] if cfg["topdir"] in ("特異本質", "魔幻本質", "科技本質") else None),
               prerequisite=None, oncePrice=None, summary=summary, sections=sections, notes=[])
    skipped_head = [ln["text"] for ln in lines[:first_item]
                    if ln["text"].strip() in (cfg["name"], cfg["name"] + "：", "物品", "物品改造")]
    coverage = dict(total_lines=len(lines), head_lines=first_item,
                    item_lines=len(lines) - first_item, skipped_head=skipped_head)
    return doc, lines, blocks, strays, counters, warnings, all_pieces, coverage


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


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    report_rows = []
    warnings_all = []
    for cfg in PAGES:
        doc, lines, blocks, strays, counters, warnings, all_pieces, coverage = build_page(cfg)
        path = OUT / (cfg["id"] + ".json")
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2)
            f.write("\n")
        # checks
        src_norm = "".join(nw(t) for _, _, t in blocks) + "".join(nw(t) for _, _, _, t in strays)
        rev_fail = []
        for b, t in all_pieces:
            if nw(t) not in src_norm:
                rev_fail.append(t[:80])
        regex_hits = []
        for p, s in iter_strings(doc):
            for m in PLAYER_RE.finditer(s):
                regex_hits.append((p, m.group(0)))
        n_items = sum(len(s["items"]) for s in doc["sections"] if s["kind"] == "items")
        n_ab = sum(len(it["abilities"]) for s in doc["sections"] if s["kind"] == "items" for it in s["items"])
        n_prose = sum(1 for s in doc["sections"] if s["kind"] == "prose")
        report_rows.append(dict(id=cfg["id"], items=n_items, blocks=len(blocks), strays=len(strays),
                                prose=n_prose, abilities=n_ab, counters=counters, coverage=coverage,
                                rev_fail=rev_fail, regex=regex_hits, warnings=warnings))
        warnings_all += ["%s: %s" % (cfg["id"], w) for w in warnings]
        print("==", cfg["id"], "items", n_items, "blocks", len(blocks), "strays", len(strays),
              "abilities", n_ab, "prose", n_prose, "rev_fail", len(rev_fail), "regex", len(regex_hits),
              "lines", coverage["total_lines"], "head", coverage["head_lines"],
              "skipped_head", coverage["skipped_head"])
        for w in warnings:
            print("   WARN", w)
        for x in rev_fail[:10]:
            print("   REVFAIL", repr(x))
        for x in regex_hits[:10]:
            print("   REGEX", x)
    print("TOTAL", len(report_rows), "files")


if __name__ == "__main__":
    main()
