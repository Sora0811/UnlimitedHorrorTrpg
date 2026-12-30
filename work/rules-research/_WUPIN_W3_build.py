# -*- coding: utf-8 -*-
"""物品 W3 builder（14 檔，2026-12-29）。

原文 `R.parse_blocks` / `R.parse_strays` 為權威。
- 每頁 item 名單明確列出（md-v2 的 ## 有漏/誤：神仙醉、高能有機物、男式長靴/女士皮靴、
  萬用通行證、機械權杖、0 式斬艦刀、S・A・B・B、四個臂環插件、兩個遊離段 item 等）。
- 能力名詞表取自 md-v2 的 ###/####/... 標題（原文 HTML 無標題標籤）。
- 原文段內 CRLF 合併單空格；<br> 產生的 \n 切行。
- 重複欄位：針刺步槍第二個「本質」併入 text；微型智能 AI 芯片組件「分類：C+1000」
  為價格格式，改置 price、第二個分類作 category（記入 warnings）。
- 頁中系列標題（白加黑藥片系列、隊伍轉換道具系列、攻擊料理系列、程序與軟劍奇物組）
  切成 prose / items section，不併入前一件。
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

# 欄位名（去冒號）。CORE 含 item 直接欄位，不再進 stats。
CORE = ["本質", "價格", "分類", "體積", "前提", "描述", "注", "尺寸", "簡介", "介紹"]
MP = {"本質": "essence", "價格": "price", "分類": "category", "體積": "size", "尺寸": "size",
      "前提": "prerequisite", "注": "_note", "描述": "_text", "簡介": "_text", "介紹": "_text"}

STAT_KEYS = set(CORE) | {
    "武器基本屬性", "武器特殊屬性", "武器基礎屬性", "盔甲基本屬性", "盔甲特殊屬性",
    "耗能", "能耗", "升級", "認主", "套裝", "專長", "屬性增強", "武器系統", "重武器",
    "防禦", "生命", "生命值", "攻擊", "體積調整", "特殊", "效果", "需求", "前置", "增幅",
    "非封閉", "武器", "攻擊類型", "專業", "載具本質", "載具類型", "出力", "載員", "能源",
    "速度", "護甲", "硬度", "裝甲值", "裝甲", "機動", "成員", "動力", "基本速度", "最高速度",
    "基礎速度", "尺寸", "重量", "結構", "基礎防禦", "基礎防禦值", "載員情況", "乘員", "特性",
    "武器傷害", "武器傷害類型", "移動能力", "加速度", "靈活性", "關鍵詞", "改造", "HP", "ＨＰ",
    "其他裝備", "附加裝置", "額外系統", "技術諸元", "載具特性", "種類", "分類", "價格",
}
SEMI_KEYS = {"武器基本屬性", "武器特殊屬性", "武器基礎屬性", "盔甲基本屬性", "盔甲特殊屬性",
             "武器特殊熟悉"}

# md-v2 把一些「欄位：值」短行誤升成 ### 標題；這些其實是屬性軸，不是能力。
# （仍保留「級別」為能力：它將四級酒蟲的 生命值/體積/價格/效果 各自分組。）
FIELD_LIKE_ABILITIES = {
    "種類", "特殊屬性", "武器特殊熟悉", "物品屬性", "炮臺屬性",
}
STAT_KEYS |= FIELD_LIKE_ABILITIES

ITEM_LISTS = {
    "wupin_特異本質_消耗品": [
        "酒蟲", "神仙醉", "高能有機物", "記憶麪包", "菸草製品", "零食", "動物變身餅乾", "血饅頭",
        "罐裝黑暗", "罐裝光亮", "啤酒與鹹魚幹", "二戰法國紅酒", "魚雷果汁", "伏特加", "地瓜燒",
        "黑片", "白片", "足跡噴霧", "變形鑰匙", "全仿真式誘餌充氣娃娃", "鎮定劑", "皮皮鯨",
        "細胞端粒修復液", "相反面霜", "死氣丸", "個人物品噴霧", "超級氣球口香糖", "食用宇航服",
        "鹹魚王的章魚石膏", "氪石", "許願燈", "止痛藥", "元氣口服液", "女裝山脈靈泉", "基因壓制劑",
        "稀釋 T 病毒原液", "主神牌水基型水霧滅火器", "罐頭蕃茄湯", "信號槍（出自龍族）",
        "薰香蒙汗藥套裝", "不老泉", "隊伍轉換文書（一級）", "隊伍轉換文書（二級）",
        "隊伍轉換文書（三級）", "斃命指令", "加速世界", "死神的假日", "血脈之萃", "合體耳環",
        "危險肉丸", "流血肉丸", "冷血肉丸", "昏厥肉丸", "箭之魚", "女王曲奇", "催眠曲奇",
        "大喫一驚曲奇餅", "瘴氣曲奇", "七彩水果糖彈", "僞七曜石彈", "七色不可思議玉",
        "極光不可思議玉", "石針面", "激辣炸彈蛋包飯", "交換命運", "卿明酒", "死亡筆記小紙片",
        "復活幣",
    ],
    "wupin_特異本質_無支線武器": ["暴雨梨花針", "針刺步槍", "刺針彈"],
    "wupin_特異本質_無支線輔助物品": [
        "無盡火把（出自《Minecraft》）", "神奇的海螺", "特殊信用卡", "狐狸圍脖", "無限衣箱",
        "普通的廚具組合包", "調味料組合包", "暗金色的開鎖套裝", "武學祕籍袋", "老司機的駕照",
        "仿製人皮", "跳蚤式睡袋", "遊子吟", "生命紙", "閒人勿近告示牌", "記憶之火打火機",
        "淨水器", "萬用水龍頭", "無限箭袋", "空白變形膠囊 A 型", "空白變形膠囊 B 型",
        "空白變形膠囊 C 型", "微縮型 3D 打印機", "亞楠獵人帽", "變身斗篷", "竹蜻蜓", "貔貅吊墜",
        "紅豆簪子", "白髮簪", "相思簪", "代達羅斯之翼", "魔術編程制式電腦", "便攜食材倉庫",
        "袖珍萬能加工廠", "男式長靴 / 女士皮靴", "儲物手套", "豪華野餐布", "萬用通行證",
        "主神牌皮箱", "“衡光 . 石中鏈”", "數據軟件", "學習技能軟件", "黑手黨戒指",
    ],
    "wupin_特異本質_物品改造": ["袖裏絕殺", "靈能武器", "死氣彈"],
    "wupin_科技本質_B級以上系列武器_B級以上其他武器": [
        "GANTZ SWORD EX", "衝雷拐", "冰凍脈衝槍",
    ],
    "wupin_科技本質_B級以上系列武器_B級以上手槍系列": [
        "H-GUN", "重力子放射線射出兵器", "高級模塊重力子放射線射出兵器", "雙刃",
    ],
    "wupin_科技本質_B級以上系列武器_B級以上步槍系列": [
        "納米重型高斯狙擊槍 . 改", "重力來福槍",
    ],
    "wupin_科技本質_B級以上系列武器_B級以上炮系列": [
        "TAC-462 肩抗式能量炮", "鐵血等離子能量炮", "核融合自導火箭炮",
    ],
    "wupin_科技本質_C級系列武器_C級其他武器": [
        "高週波木刀", "高週波木刀－不殺十年", "動能拳套", "動能劍", "動能長刀", "動能錘",
        "GANTZ SWORD", "GANTZ LANCE", "黑", "機械重槍", "粒子聚合棍", "爆彈衝擊錘", "海蛇",
    ],
    "wupin_科技本質_C級系列武器_C級手槍系列": ["X-GUN", "Y-GUN", "冰霜衝擊槍", "和平懲戒者"],
    "wupin_科技本質_C級系列武器_C級機槍系列": ["GAU-98 速射炮", "脈衝彈射槍"],
    "wupin_科技本質_C級系列武器_C級步槍系列": ["高能粒子束狙擊步槍", "MA5A 電磁突擊步槍"],
    "wupin_科技本質_C級系列武器_C級炮系列": ["個人式離子炮", "蓄電式激光炮", "FM-92SW 刺彈炮"],
    "wupin_科技本質_D級系列武器_D級其他武器": [
        "Gerbera（噴射拳）", "OverTure（雷掌）", "PunchLine（火箭拳）", "Tomboy（充能手）",
        "高頻村正", "記憶金屬線", "激光匕首", "星際陸戰軍動力拳套", "榮耀之矛", "高週波刀",
        "機械權杖", "液態金屬萬能武器臂環", "遠程武器強化插件", "標準通訊組件", "工具包插件",
        "微型智能 AI 芯片組件", "「 S ・ A ・ B ・ B 」超高壓乙炔氣體劍",
        "試用型武器第 001 號―打樁機", "超電磁散彈槍", "0 式斬艦刀", "三式斬艦刀",
        "高敏銳導向性不可視同調光鏡片", "機械弩", "反重力移動炮臺",
    ],
}

PAGES = [
    dict(id="wupin_特異本質_消耗品", name="消耗品", rel="特異本質/消耗品", topdir="特異本質",
         breaks=[
             dict(kind="prose", text="白加黑藥片系列", title="白加黑藥片系列"),
             dict(kind="items_title", text="隊伍轉換道具系列", title="隊伍轉換道具系列"),
             dict(kind="items_title", text="攻擊料理系列", title="攻擊料理系列"),
         ],
         # 系列標題只涵蓋其後的同系列條目；之後回到頁名（原文無新標題）
         title_reset_before={"斃命指令": "消耗品", "交換命運": "消耗品"}),
    dict(id="wupin_特異本質_無支線武器", name="無支線武器", rel="特異本質/無支線武器", topdir="特異本質"),
    dict(id="wupin_特異本質_無支線輔助物品", name="無支線輔助物品", rel="特異本質/無支線輔助物品",
         topdir="特異本質",
         breaks=[dict(kind="prose", text="程序與軟劍奇物組", title="程序與軟劍奇物組")]),
    dict(id="wupin_特異本質_物品改造", name="物品改造", rel="特異本質/物品改造", topdir="特異本質"),
    dict(id="wupin_科技本質_B級以上系列武器_B級以上其他武器", name="B級以上其他武器",
         rel="科技本質/B級以上系列武器/B級以上其他武器", topdir="科技本質"),
    dict(id="wupin_科技本質_B級以上系列武器_B級以上手槍系列", name="B級以上手槍系列",
         rel="科技本質/B級以上系列武器/B級以上手槍系列", topdir="科技本質"),
    dict(id="wupin_科技本質_B級以上系列武器_B級以上步槍系列", name="B級以上步槍系列",
         rel="科技本質/B級以上系列武器/B級以上步槍系列", topdir="科技本質"),
    dict(id="wupin_科技本質_B級以上系列武器_B級以上炮系列", name="B級以上炮系列",
         rel="科技本質/B級以上系列武器/B級以上炮系列", topdir="科技本質"),
    dict(id="wupin_科技本質_C級系列武器_C級其他武器", name="C級其他武器",
         rel="科技本質/C級系列武器/C級其他武器", topdir="科技本質"),
    dict(id="wupin_科技本質_C級系列武器_C級手槍系列", name="C級手槍系列",
         rel="科技本質/C級系列武器/C級手槍系列", topdir="科技本質"),
    dict(id="wupin_科技本質_C級系列武器_C級機槍系列", name="C級機槍系列",
         rel="科技本質/C級系列武器/C級機槍系列", topdir="科技本質"),
    dict(id="wupin_科技本質_C級系列武器_C級步槍系列", name="C級步槍系列",
         rel="科技本質/C級系列武器/C級步槍系列", topdir="科技本質"),
    dict(id="wupin_科技本質_C級系列武器_C級炮系列", name="C級炮系列",
         rel="科技本質/C級系列武器/C級炮系列", topdir="科技本質"),
    dict(id="wupin_科技本質_D級系列武器_D級其他武器", name="D級其他武器",
         rel="科技本質/D級系列武器/D級其他武器", topdir="科技本質"),
]


def nw(s):
    """移除所有空白（含全形空白）用於比對。"""
    return re.sub(r"[\s\u3000]+", "", s)


def clean_heading(s):
    s = s.strip()
    s = re.sub(r"^#+\s*", "", s)
    return s.strip()


def parse_md(rel):
    """回傳 (abilities 名詞表, ability->body 欄位名集合)。md-v2 僅作 ### / 欄位名詞表。"""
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
    """原文 p 段 + 游離段，依序插入；回傳 lines/blocks/strays。"""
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
    for b, (pid, t) in enumerate(raw):
        # 段內 CRLF 合併單空格（保留 <br> 的 \n 為行界）
        t = re.sub(r"[ \t\u3000]*\r\n[ \t\u3000]*", " ", t).replace("\r", " ")
        for ln in t.split("\n"):
            ln = ln.strip()
            if not ln or re.fullmatch(r"[=\-—_·．.\s]+", ln):
                continue
            lines.append(dict(block=b, pid=pid, text=ln))
    return lines, blocks, strays


def is_price_text(s):
    s = s.strip()
    if not s or not re.search(r"[0-9０-９]", s):
        return False
    return bool(re.match(r"^[A-Za-zＡ-Ｚａ-ｚ\s＋+0-9０-９（）()分.]+$", s))


def match_item_line(line, name):
    t = line.strip()
    nn = nw(name)
    tt = nw(t)
    if tt == nn:
        return ""
    if not tt.startswith(nn):
        return None
    i = j = 0
    while i < len(t) and j < len(nn):
        if t[i].isspace():
            i += 1
            continue
        if t[i] == nn[j]:
            i += 1
            j += 1
        else:
            return None
    rest = t[i:].strip()
    if not rest:
        return ""
    if is_price_text(rest):
        return rest
    if re.match(r"^[^：:；;]{1,30}\s*[：:；;]", rest):
        return rest
    return None


def level_of(price):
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
        "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")
    return m.group(1).translate(trans).upper()


def line_units(line):
    m = re.match(r"^([^：:；;]{1,30})\s*([：:；;])\s*(.*)$", line, re.S)
    if not m:
        return [(None, line)]
    key = m.group(1).strip()
    sep = m.group(2)
    val = m.group(3).strip()
    if sep in "；;" and key not in SEMI_KEYS:
        return [(None, line)]
    return [(key, val)]


def clean_val(text):
    text = text.strip()
    text = re.sub(r"\s*=+\s*$", "", text).strip()
    return text


def add_piece(pieces, block, text):
    text = clean_val(text)
    if text == "":
        return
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


def strip_prose_prefix(line):
    for p in ("描述：", "描述:", "簡介：", "簡介:", "介紹：", "介紹:"):
        if line.startswith(p):
            return line[len(p):].strip()
    return line


def build_item(nm, st, rest_head, end, lines, ability_names, internal, warnings):
    item = dict(name=nm, essence=None, price=None, category=None, size=None, level=None,
                stats=[], prerequisite=None, text="", abilities=[])
    units = []
    if rest_head is not None and rest_head != "" and is_price_text(rest_head) and item["price"] is None:
        item["price"] = clean_val(rest_head)
    elif rest_head:
        for k, v in line_units(rest_head):
            units.append(dict(j=st, block=lines[st]["block"], k=k, v=v, raw=rest_head))
    for j in range(st + 1, end):
        for k, v in line_units(lines[j]["text"]):
            units.append(dict(j=j, block=lines[j]["block"], k=k, v=v, raw=lines[j]["text"]))

    text_pieces, note_pieces = [], []
    abil = []
    cur_ab = None

    def close_ab():
        nonlocal cur_ab
        if cur_ab is not None:
            abil.append(cur_ab)
            cur_ab = None

    for u in units:
        k = u["k"]
        v = clean_val(u["v"])
        if k is None:
            if v in ability_names:
                close_ab()
                cur_ab = dict(name=v, pieces=[])
                continue
            if cur_ab is not None:
                add_piece(cur_ab["pieces"], u["block"], v)
            else:
                add_piece(text_pieces, u["block"], v)
            continue
        if k in ability_names:
            close_ab()
            cur_ab = dict(name=k, pieces=[])
            if v:
                add_piece(cur_ab["pieces"], u["block"], v)
            continue
        if k == "注":
            close_ab()
            add_piece(note_pieces, u["block"], v)
            continue
        if cur_ab is not None and k not in internal.get(cur_ab["name"], set()) and \
                (k in CORE or k in STAT_KEYS):
            close_ab()
        if cur_ab is not None:
            if k not in internal.get(cur_ab["name"], set()) and k not in STAT_KEYS:
                warnings.append("%s：能力「%s」內未知欄位「%s」照原文留在能力文字"
                                % (nm, cur_ab["name"], k))
            # 保留原文該行的標點/空白（例如「生命值 :5」的半形冒號）
            add_piece(cur_ab["pieces"], u["block"], u["raw"])
            continue
        if k in MP:
            if k == "本質":
                if item["essence"] is None:
                    item["essence"] = v
                elif is_price_text(v) and item["price"] is None:
                    item["price"] = v
                    warnings.append("%s：重複「本質」值實為價格 %s" % (nm, v))
                else:
                    add_piece(text_pieces, u["block"], v)
                    warnings.append("%s：重複「本質」欄 %s → 併入 text" % (nm, v[:40]))
            elif k == "價格":
                if item["price"] is None:
                    item["price"] = v
                else:
                    add_piece(text_pieces, u["block"], v)
                    warnings.append("%s：重複「價格」欄 %s → 併入 text" % (nm, v[:40]))
            elif k == "分類":
                if item["category"] is None:
                    item["category"] = v
                elif is_price_text(item["category"]) and item["price"] is None:
                    old = item["category"]
                    item["price"] = old
                    item["category"] = v
                    warnings.append("%s：第一個「分類」值 %s 為價格格式 → price，第二個 → category %s"
                                    % (nm, old, v))
                elif is_price_text(v) and item["price"] is None:
                    item["price"] = v
                    warnings.append("%s：重複「分類」值 %s 為價格格式 → price" % (nm, v))
                else:
                    add_piece(text_pieces, u["block"], v)
                    warnings.append("%s：重複「分類」欄 %s → 併入 text" % (nm, v[:40]))
            elif k in ("體積", "尺寸"):
                if item["size"] is None:
                    item["size"] = v
                else:
                    add_piece(text_pieces, u["block"], v)
                    warnings.append("%s：重複「%s」欄 %s → 併入 text" % (nm, k, v[:40]))
            elif k == "前提":
                if item["prerequisite"] is None:
                    item["prerequisite"] = v
                else:
                    add_piece(text_pieces, u["block"], v)
                    warnings.append("%s：重複「前提」欄 → 併入 text" % nm)
            elif k in ("描述", "簡介", "介紹"):
                add_piece(text_pieces, u["block"], v)
            elif k == "注":
                add_piece(note_pieces, u["block"], v)
            continue
        item["stats"].append(dict(k=k, v=v))
    close_ab()
    item["text"] = join_pieces(text_pieces)
    if note_pieces:
        item["note"] = join_pieces(note_pieces)
    item["abilities"] = [dict(name=a["name"], text=join_pieces(a["pieces"])) for a in abil]
    item["level"] = level_of(item["price"])
    return item


def build_page(cfg):
    rel = cfg["rel"]
    lines, blocks, strays = load_lines(rel)
    ability_names, internal = parse_md(rel)
    ability_names -= set(MP)
    removed = {n for n in ability_names
               if n in FIELD_LIKE_ABILITIES
               or re.match(r"^.*武器(基本|特殊|基礎)屬性$", n)}
    ability_names -= removed
    STAT_KEYS.update(removed)
    names = ITEM_LISTS[cfg["id"]]
    warnings = []

    starts = []
    cur = 0
    for nm in names:
        found = None
        for j in range(cur, len(lines)):
            rest = match_item_line(lines[j]["text"], nm)
            if rest is not None:
                found = (j, rest)
                break
        if not found:
            raise RuntimeError("%s: 找不到 item %r" % (cfg["id"], nm))
        starts.append(dict(name=nm, pos=found[0], rest=found[1]))
        cur = found[0] + 1

    # breaks
    breaks = []
    bcursor = 0
    for bcfg in cfg.get("breaks", []):
        found = None
        for j in range(bcursor, len(lines)):
            if lines[j]["text"].strip() == bcfg["text"]:
                found = j
                break
        if found is None:
            raise RuntimeError("%s: 找不到 break %r" % (cfg["id"], bcfg["text"]))
        breaks.append((found, bcfg))
        bcursor = found + 1

    first_item_pos = starts[0]["pos"]
    first_break_pos = breaks[0][0] if breaks else None
    head_end = min([first_item_pos] + ([first_break_pos] if first_break_pos is not None else []))
    head_lines = lines[:head_end]
    skipped_head = []
    head_other = []
    for ln in head_lines:
        if nw(ln["text"]) == nw(cfg["name"]) or ln["text"].strip() in ("物品", "物品改造"):
            skipped_head.append(ln["text"])
        else:
            head_other.append(ln["text"])

    events = []
    for s in starts:
        events.append((s["pos"], "item", s))
    for (j, bcfg) in breaks:
        events.append((j, "break", bcfg))
    events.sort(key=lambda x: x[0])

    sections = []
    if head_other:
        sections.append(dict(kind="prose", title="說明", text="\n\n".join(head_other)))
    current_items = []
    current_title = cfg["name"]

    def flush_items():
        nonlocal current_items
        if current_items:
            sections.append(dict(kind="items", title=current_title, items=current_items))
            current_items = []

    item_events = [(pos, data) for (pos, kind, data) in events if kind == "item"]
    item_idx_by_pos = {pos: i for i, (pos, data) in enumerate(item_events)}
    consumed = set(range(head_end))

    for idx, (pos, kind, data) in enumerate(events):
        if kind == "item":
            reset_title = (cfg.get("title_reset_before") or {}).get(data["name"])
            if reset_title:
                flush_items()
                current_title = reset_title
            # end = next event pos (item or break)
            nxt = events[idx + 1][0] if idx + 1 < len(events) else len(lines)
            # skip if this event is inside a prose block (shouldn't happen)
            item = build_item(data["name"], pos, data["rest"], nxt, lines,
                              ability_names, internal, warnings)
            current_items.append(item)
            consumed.add(pos)
            consumed.update(range(pos + 1, nxt))
        elif kind == "break":
            flush_items()
            if data["kind"] == "prose":
                # find next item start after pos
                nxt = None
                for (p, kind2, d2) in events[idx + 1:]:
                    if kind2 == "item":
                        nxt = p
                        break
                if nxt is None:
                    nxt = len(lines)
                block = lines[pos:nxt]
                title = data.get("title") or block[0]["text"]
                body = [strip_prose_prefix(x["text"]) for x in block[1:]]
                text = "\n\n".join(t for t in body if t)
                sections.append(dict(kind="prose", title=title, text=text or title))
                consumed.update(range(pos, nxt))
                current_title = cfg["name"]
            else:  # items_title
                current_title = data["title"]
                consumed.add(pos)
    flush_items()

    doc = dict(schema="uhtrpg-resource/1", id=cfg["id"], type="物品", name=cfg["name"],
               source="資源/物品/" + rel,
               essence=(cfg["topdir"] if cfg["topdir"] in ("特異本質", "魔幻本質", "科技本質") else None),
               prerequisite=None, oncePrice=None, summary="", sections=sections, notes=[])
    unassigned = sorted(set(range(len(lines))) - consumed)
    meta = dict(lines=len(lines), blocks=len(blocks), strays=len(strays),
                skipped_head=skipped_head, unassigned=[lines[i]["text"] for i in unassigned],
                item_headings=sum(1 for (p, k, d) in events if k == "item"),
                item_ntitle=sections)
    return doc, warnings, meta, lines, blocks, strays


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


def forward_check(doc, lines, names):
    """前查：每一原文行（去欄位前綴、去尾部分隔線）都能在產出文字中找到。"""
    doc_norm = "".join(nw(s) for _, s in iter_strings(doc))
    fails = []
    for ln in lines:
        t = clean_val(ln["text"])
        if nw(t) in doc_norm:
            continue
        ok = False
        for nm in names:
            rest = match_item_line(ln["text"], nm)
            if rest is not None:
                if nw(nm) in doc_norm:
                    ok = True
                if rest:
                    m2 = re.match(r"^([^：:；;]{1,30})\s*[：:；;]\s*(.*)$", rest, re.S)
                    if m2 and nw(m2.group(2)) and nw(m2.group(2)) in doc_norm:
                        ok = True
                break
        if ok:
            continue
        mm = re.match(r"^([^：:；;]{1,30})\s*[：:；;]\s*(.*)$", t, re.S)
        if mm:
            key = nw(mm.group(1))
            val = nw(clean_val(mm.group(2)))
            if val and val in doc_norm:
                continue
            if not val and (key in doc_norm or mm.group(1).strip() in MP):
                continue
        fails.append(t)
    return fails


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for cfg in PAGES:
        doc, warnings, meta, lines, blocks, strays = build_page(cfg)
        path = OUT / (cfg["id"] + ".json")
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2)
            f.write("\n")

        # regex / ref / notes checks
        regex_hits = []
        for p, s in iter_strings(doc):
            for m in PLAYER_RE.finditer(s):
                regex_hits.append((p, m.group(0)))
        ref_hits = []
        for p, s in iter_strings(doc):
            if p.endswith("/ref"):
                ref_hits.append(p)
        # reverse substring check (player content only)
        src_norm = "".join(nw(t) for _, _, t in blocks) + "".join(nw(t) for _, _, _, t in strays)
        rev_fail = []
        for si, sec in enumerate(doc["sections"]):
            if sec.get("title") and sec["kind"] == "prose":
                if nw(sec["title"]) not in src_norm:
                    rev_fail.append("prose title: " + sec["title"])
            if sec["kind"] == "items":
                if nw(sec["title"]) not in src_norm and nw(sec["title"]) != nw(cfg["name"]) \
                        and nw(sec["title"]) != nw(cfg["name"].replace(" ", "")):
                    rev_fail.append("items title: " + sec["title"])
            if sec["kind"] == "prose":
                for seg in (sec.get("text") or "").split("\n"):
                    seg = seg.strip()
                    if seg and nw(seg) not in src_norm:
                        rev_fail.append("prose: " + seg[:60])
            if sec["kind"] == "items":
                for it in sec["items"]:
                    for fld in ("name", "essence", "price", "category", "size", "prerequisite", "text", "note"):
                        v = it.get(fld)
                        if v:
                            for seg in str(v).split("\n"):
                                seg = seg.strip()
                                if seg and nw(seg) not in src_norm:
                                    rev_fail.append("%s/%s: %s" % (it["name"], fld, seg[:60]))
                    for st in it.get("stats", []):
                        if st["v"] and nw(str(st["v"])) not in src_norm:
                            rev_fail.append("%s/stat %s: %s" % (it["name"], st["k"], str(st["v"])[:60]))
                    for ab in it.get("abilities", []):
                        if nw(ab["name"]) not in src_norm:
                            rev_fail.append("%s/ability name: %s" % (it["name"], ab["name"]))
                        for seg in ab["text"].split("\n"):
                            seg = seg.strip()
                            if seg and nw(seg) not in src_norm:
                                rev_fail.append("%s/ability %s: %s" % (it["name"], ab["name"], seg[:60]))

        items = [it for s in doc["sections"] if s["kind"] == "items" for it in s["items"]]
        n_ab = sum(len(it["abilities"]) for it in items)
        n_prose = sum(1 for s in doc["sections"] if s["kind"] == "prose")
        bad_stat_keys = sorted({st["k"] for it in items for st in it["stats"] if st["k"] in MP})
        fwd_fail = forward_check(doc, lines, ITEM_LISTS[cfg["id"]])
        meta["fwd_fail"] = fwd_fail
        rows.append(dict(id=cfg["id"], items=len(items), blocks=len(blocks), strays=len(strays),
                         prose=n_prose, abilities=n_ab, regex=len(regex_hits), ref=len(ref_hits),
                         rev_fail=rev_fail, warnings=warnings, meta=meta,
                         bad_stat_keys=bad_stat_keys, unassigned=meta["unassigned"],
                         fwd_fail=fwd_fail))
        print("==", cfg["id"], "items", len(items), "blocks", len(blocks), "strays", len(strays),
              "prose", n_prose, "abilities", n_ab, "regex", len(regex_hits), "ref", len(ref_hits),
              "rev_fail", len(rev_fail), "fwd_fail", len(fwd_fail),
              "unassigned", len(meta["unassigned"]))
        for w in warnings:
            print("   WARN", w)
        for x in rev_fail[:10]:
            print("   REVFAIL", repr(x))
        for x in fwd_fail[:10]:
            print("   FWDFAIL", repr(x))
        for x in meta["unassigned"][:10]:
            print("   UNASSIGNED", repr(x))
    print("TOTAL", len(rows), "files", "items", sum(r["items"] for r in rows))


if __name__ == "__main__":
    main()
