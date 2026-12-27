# -*- coding: utf-8 -*-
"""GZ10（9 檔）→ data/gaizao/*.json

玩家文字一律取自原文 blocks（build.rule_digest.parse_blocks）與 parse_strays；
md-v2 僅作互證。原文 CRLF（在 block 內）依 brief 合併為單空格；其餘字元、空格、
異體字、標點照錄。

用法：
  python work/rules-research/_GAIZAO_GZ10_build.py            → 建檔
  python work/rules-research/_GAIZAO_GZ10_build.py --audit    → 自檢（orphan/regex/覆蓋/子串/md-v2）
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R  # noqa: E402

BASE = '資源/改造/'
OUT_DIR = os.path.join(ROOT, 'data', 'gaizao')

FILES = [
    ('gaizao_烈日行者', '魔幻本質類改造/光明生物/烈日行者', '烈日行者'),
    ('gaizao_神話英雄', '魔幻本質類改造/光明生物/神話英雄', '神話英雄'),
    ('gaizao_安卡如吸血鬼', '魔幻本質類改造/黑暗生物/安卡如吸血鬼', '安卡如吸血鬼'),
    ('gaizao_巫妖', '魔幻本質類改造/黑暗生物/巫妖', '巫妖'),
    ('gaizao_耐奧祖之賜', '魔幻本質類改造/黑暗生物/耐奧祖之賜', '耐奧祖之賜'),
    ('gaizao_神孽', '魔幻本質類改造/黑暗生物/神孽', '神孽'),
    ('gaizao_遠古魔靈昇華', '魔幻本質類改造/黑暗生物/遠古魔靈昇華', '遠古魔靈昇華'),
    ('gaizao_蓬萊藥', '魔幻本質類改造/黑暗生物/蓬萊藥', '蓬萊藥'),
    ('gaizao_賢者之石', '魔幻本質類改造/黑暗生物/賢者之石', '賢者之石'),
]

FIELD_LINE_RE = re.compile(r'^\s*(本質|價格|屬性|能量池|技能樹|特性|特殊|描述|前提|選開|總描述|最低神孽等級)\s*[：；:]\s*')


def norm_crlf(s):
    # brief：原文段內 CRLF 可合併為單空格（僅排版，不改字）
    return re.sub(r'[ \t]*\r\n[ \t]*', ' ', s)


def para(s):
    s = s.strip()
    # block 內殘餘 LF（原 html <br>）→ 段落；字元不變
    return re.sub(r'[ \t]*\n[ \t]*', '\n\n', s)


def nz(v):
    if v is None:
        return None
    v = v.strip()
    return None if v in ('', '無') else v


def nlist(v):
    v = nz(v)
    return [] if v is None else [v]


def strip_name(s, name):
    m = re.match(r'^\s*' + re.escape(name) + r'\s*[：；:]\s*', s)
    return s[m.end():] if m else s


def parse_traits(text):
    out = []
    for raw in re.split(r'[、，]', text):
        raw = raw.strip()
        if not raw:
            continue
        m = re.match(r'^(.+?)\s*（([^（）]+)）\s*$', raw)
        if m:
            out.append({'name': m.group(1).strip(), 'rank': m.group(2).strip()})
        else:
            out.append({'name': raw, 'rank': '無'})
    return out


def join(*parts):
    out = []
    for p in parts:
        if p is None:
            continue
        p = p.strip('\n')
        if p != '':
            out.append(p)
    return '\n\n'.join(out)


class Doc:
    def __init__(self, rel):
        self.rel = rel
        self.src = BASE + rel
        self.b = [norm_crlf(x[2]) for x in R.parse_blocks(self.src)]
        self.strays = R.parse_strays(self.src)
        self.used = set()
        self.used_strays = set()

    def blk(self, i):
        assert 1 <= i <= len(self.b), (self.rel, i, len(self.b))
        self.used.add(i)
        return self.b[i - 1]

    def fld(self, i, label):
        s = self.blk(i)
        m = re.match(r'^\s*' + re.escape(label) + r'\s*[：；:]\s*', s)
        assert m, ('field prefix', self.rel, i, label, s[:50])
        return s[m.end():]

    def stray(self, text):
        for k, (anc, sub, off, t) in enumerate(self.strays):
            if t == text and k not in self.used_strays:
                self.used_strays.add(k)
                return t
        raise AssertionError(('stray not found', self.rel, text))


def level_row(level, label, price, pool, trees, traits, special, text,
              attributes=None, note=None):
    row = {
        'level': level,
        'label': label,
        'price': price,
        'pool': pool,
        'trees': trees,
        'traits': traits,
        'special': special,
        'text': text,
    }
    if attributes is not None:
        row['attributes'] = attributes
    if note is not None:
        row['note'] = note
    return row


def one_time_row(price, traits, special, text=None, attributes=None, label='一次性改造'):
    return level_row('一次性', label, price, None, [], traits, special, text,
                     attributes=attributes)


def feature(doc, name, level, rank, idxs=None, text=None):
    if text is None:
        parts = []
        for k, i in enumerate(idxs):
            s = doc.blk(i)
            if k == 0:
                s = strip_name(s, name)
            parts.append(para(s))
        text = '\n\n'.join(p for p in parts if p)
    assert text, (name, level)
    return {'name': name, 'level': level, 'rank': rank, 'text': text}


def order_features(rows, fmap):
    out = []
    seen = set()
    for r in rows:
        for t in r['traits']:
            key = (r['level'], t['name'])
            assert key in fmap, ('missing feature', key)
            assert key not in seen, ('duplicate feature use', key)
            seen.add(key)
            out.append(fmap[key])
    assert seen == set(fmap), ('unused features', set(fmap) - seen)
    return out


def make(doc, fid, name, essence, prerequisite, once_price, summary, sections):
    return {
        'schema': 'uhtrpg-resource/1',
        'id': fid,
        'type': '改造',
        'name': name,
        'source': doc.src,
        'essence': essence,
        'prerequisite': prerequisite,
        'oncePrice': once_price,
        'summary': summary,
        'sections': sections,
        'notes': [],
    }


# ---------------------------------------------------------------- 烈日行者
def build_烈日行者(fid, name):
    d = Doc('魔幻本質類改造/光明生物/烈日行者')
    assert d.blk(1) == '烈日行者'
    essence = d.fld(2, '本質')
    summary = join(d.fld(3, '描述'), d.blk(4), d.blk(5), d.blk(6))
    assert d.blk(7) == 'C級'
    price = d.fld(8, '價格')
    attrs = d.fld(9, '屬性')
    pool = d.fld(10, '能量池')
    traits = parse_traits(d.fld(11, '特性'))
    special = d.fld(12, '特殊')
    row = level_row('C', 'C級', price, pool, [], traits, special,
                    d.fld(13, '描述'), attributes=attrs)
    fmap = {
        ('C', '雙臂-炎曦'): feature(d, '雙臂-炎曦', 'C', '無', [14]),
        ('C', '額頭-聖耀'): feature(d, '額頭-聖耀', 'C', '無', [15]),
        ('C', '腿足-火燎'): feature(d, '腿足-火燎', 'C', '無', [16]),
        ('C', '陽炎之血'): feature(d, '陽炎之血', 'C', '雙特性', [17]),
        ('C', '軀體-輝耀'): feature(d, '軀體-輝耀', 'C', '雙特性', [18]),
        # 特性行有列名、原文無獨立詳述 → text 只取原文字（同 GZ2a 慣例）
        ('C', '光明生物'): feature(d, '光明生物', 'C', '負特性', text='光明生物'),
    }
    sections = [
        {'kind': 'levels', 'title': '主體等級', 'rows': [row]},
        {'kind': 'features', 'title': '特性詳述', 'items': order_features([row], fmap)},
    ]
    return make(d, fid, name, essence, None, None, summary, sections)


# ---------------------------------------------------------------- 神話英雄
def build_神話英雄(fid, name):
    d = Doc('魔幻本質類改造/光明生物/神話英雄')
    assert d.blk(1) == '神話英雄'
    essence = d.fld(2, '本質')
    summary = d.fld(3, '描述')
    prose = d.fld(4, '特殊')
    prereq = d.fld(5, '選開')

    rows = []

    # 尊貴血脈 D
    label = d.blk(6)
    price = d.fld(7, '價格')
    attrs = d.fld(8, '屬性')
    pool = nz(d.fld(9, '能量池'))
    trees = nlist(d.fld(10, '技能樹'))
    traits = parse_traits(d.fld(11, '特性'))
    special = d.fld(12, '特殊')
    text = d.fld(13, '描述')
    rows.append(level_row('D', label, price, pool, trees, traits, special, text, attributes=attrs))

    fmap = {}
    fmap[('D', '不凡氣度')] = feature(d, '不凡氣度', 'D', '無', [14])
    fmap[('D', '銅皮鐵骨')] = feature(d, '銅皮鐵骨', 'D', '雙特性', [15])
    fmap[('D', '光明生物')] = feature(d, '光明生物', 'D', '負特性', text='光明生物')

    # 青銅鑄就 C
    label = d.blk(16)
    price = d.fld(17, '價格')
    attrs = d.fld(18, '屬性')
    trees = nlist(d.fld(19, '技能樹'))
    traits = parse_traits(d.fld(20, '特性'))
    special = d.fld(21, '特殊')
    text = d.fld(22, '描述')
    rows.append(level_row('C', label, price, None, trees, traits, special, text, attributes=attrs))

    # block 23 內含兩條特性（原 html <br>）：銅鐵澆築 / 超強體魄
    parts = [p.strip() for p in d.blk(23).split('\n')]
    assert len(parts) == 2, parts
    fmap[('C', '銅鐵澆築')] = feature(d, '銅鐵澆築', 'C', '無', text=para(strip_name(parts[0], '銅鐵澆築')))
    fmap[('C', '超強體魄')] = feature(d, '超強體魄', 'C', '無', text=para(strip_name(parts[1], '超強體魄')))
    fmap[('C', '超脫自然')] = feature(d, '超脫自然', 'C', '無', [24])

    # 天生神力 C
    label = d.blk(25)
    price = d.fld(26, '價格')
    attrs = d.fld(27, '屬性')
    trees = nlist(d.fld(28, '技能樹'))
    text = d.fld(29, '描述')
    traits = parse_traits(d.fld(30, '特性'))
    special = d.fld(31, '特殊')
    rows.append(level_row('C', label, price, None, trees, traits, special, text, attributes=attrs))
    fmap[('C', '巨大體型')] = feature(d, '巨大體型', 'C', '無', [32])
    fmap[('C', '非凡氣概')] = feature(d, '非凡氣概', 'C', '無', [33])
    fmap[('C', '絕不倒下')] = feature(d, '絕不倒下', 'C', '無', [34])

    # 英雄出世 B
    label = d.blk(35)
    price = d.fld(36, '價格')
    attrs = d.fld(37, '屬性')
    trees = nlist(d.fld(38, '技能樹'))
    traits = parse_traits(d.fld(39, '特性'))
    text = d.fld(40, '描述')
    special = d.fld(41, '特殊')
    rows.append(level_row('B', label, price, None, trees, traits, special, text, attributes=attrs))
    fmap[('B', '出世')] = feature(d, '出世', 'B', '雙特性', [42, 43, 44])
    # 特性行「直感」；原文詳述小標為「堅韌不拔」→ name 取 trait，text 保留原文全段
    fmap[('B', '直感')] = feature(d, '直感', 'B', '無', [45])

    # 英雄無畏 B
    label = d.blk(46)
    price = d.fld(47, '價格')
    attrs = d.fld(48, '屬性')
    trees = nlist(d.fld(49, '技能樹'))
    traits = parse_traits(d.fld(50, '特性'))
    text = d.fld(51, '描述')
    special = d.fld(52, '特殊')
    rows.append(level_row('B', label, price, None, trees, traits, special, text, attributes=attrs))
    fmap[('B', '無所畏懼')] = feature(d, '無所畏懼', 'B', '無', [53])
    fmap[('B', '光輝偉績')] = feature(d, '光輝偉績', 'B', '無', [54])
    fmap[('B', '以一敵衆')] = feature(d, '以一敵衆', 'B', '無', [55])

    # 蓋世英豪 A
    label = d.blk(56)
    price = d.fld(57, '價格')
    attrs = d.fld(58, '屬性')
    trees = nlist(d.fld(59, '技能樹'))
    traits = parse_traits(d.fld(60, '特性'))
    special = d.fld(61, '特殊')
    text = d.fld(62, '描述')
    rows.append(level_row('A', label, price, None, trees, traits, special, text, attributes=attrs))
    fmap[('A', '不朽')] = feature(d, '不朽', 'A', '雙特性', [63])
    fmap[('A', '神技')] = feature(d, '神技', 'A', '無', [64, 65])

    # 傳奇英雄 A
    label = d.blk(66)
    price = d.fld(67, '價格')
    attrs = d.fld(68, '屬性')
    trees = nlist(d.fld(69, '技能樹'))
    traits = parse_traits(d.fld(70, '特性'))
    special = d.fld(71, '特殊')
    text = d.fld(72, '描述')
    rows.append(level_row('A', label, price, None, trees, traits, special, text, attributes=attrs))
    fmap[('A', '不滅')] = feature(d, '不滅', 'A', '無', [73])
    fmap[('A', '天命')] = feature(d, '天命', 'A', '無', [75])
    # 原文同名「超限」分列兩處（74、76-77）→ 合併為一個 feature（字句順序不變）
    fmap[('A', '超限')] = feature(
        d, '超限', 'A', '無',
        text=join(para(strip_name(d.blk(74), '超限')),
                  para(strip_name(d.blk(76), '超限')),
                  para(d.blk(77))))

    # 半神英雄 S
    label = d.blk(78)
    price = d.fld(79, '價格')
    attrs = d.fld(80, '屬性')
    trees = nlist(d.fld(81, '技能樹'))
    traits = parse_traits(d.fld(82, '特性'))
    special = d.fld(83, '特殊')
    text = d.fld(84, '描述')
    rows.append(level_row('S', label, price, None, trees, traits, special, text, attributes=attrs))
    fmap[('S', '半神')] = feature(d, '半神', 'S', '無', [85])
    fmap[('S', '非凡')] = feature(d, '非凡', 'S', '無', [86])
    fmap[('S', '傳奇')] = feature(d, '傳奇', 'S', '無', [87])

    # 人神合一 S
    label = d.blk(88)
    price = d.fld(89, '價格')
    attrs = d.fld(90, '屬性')
    trees = nlist(d.fld(91, '技能樹'))
    traits = parse_traits(d.fld(92, '特性'))
    text = d.fld(93, '描述')
    special = d.fld(94, '特殊')
    rows.append(level_row('S', label, price, None, trees, traits, special, text, attributes=attrs))
    fmap[('S', '如神')] = feature(d, '如神', 'S', '無', [95])
    fmap[('S', '自然')] = feature(d, '自然', 'S', '無', [96])
    fmap[('S', '神力')] = feature(d, '神力', 'S', '無', [97])

    sections = [
        {'kind': 'levels', 'title': '主體等級', 'rows': rows},
        {'kind': 'features', 'title': '特性詳述', 'items': order_features(rows, fmap)},
        {'kind': 'prose', 'title': '特殊', 'text': para(prose)},
    ]
    return make(d, fid, name, essence, prereq, None, summary, sections)


# ---------------------------------------------------------------- 安卡如吸血鬼
def build_安卡如吸血鬼(fid, name):
    d = Doc('魔幻本質類改造/黑暗生物/安卡如吸血鬼')
    # 原文頁標題：「安卡如（Akhkharu）-亞山吸血鬼」；id/name 依批次名單
    assert d.blk(1) == '安卡如（Akhkharu）-亞山吸血鬼'
    essence = d.fld(2, '本質')
    summary = join(d.fld(3, '描述'), d.blk(4), d.blk(5), d.blk(6))
    price = d.fld(7, '價格')
    attrs = d.fld(8, '屬性')
    trees = nlist(d.fld(9, '技能樹'))
    traits = parse_traits(d.fld(10, '特性'))
    special = d.fld(11, '特殊')
    row = one_time_row(price, traits, special, attributes=attrs)
    row['trees'] = trees
    fmap = {
        ('一次性', '安卡如吸血種'): feature(d, '安卡如吸血種', '一次性', '負特性', [12, 13, 14, 15]),
        ('一次性', '敏銳五感'): feature(d, '敏銳五感', '一次性', '無', [16]),
        ('一次性', '血族之握'): feature(d, '血族之握', '一次性', '無', [17, 18, 19]),
        ('一次性', '冷漠無情'): feature(d, '冷漠無情', '一次性', '無', [20]),
        ('一次性', '超越時空'): feature(d, '超越時空', '一次性', '無', [21]),
        ('一次性', '魔眼-Torpor'): feature(d, '魔眼-Torpor', '一次性', '無', [22]),
    }
    sections = [
        {'kind': 'levels', 'title': '一次性', 'rows': [row]},
        {'kind': 'features', 'title': '特性詳述', 'items': order_features([row], fmap)},
    ]
    return make(d, fid, name, essence, None, price, summary, sections)


# ---------------------------------------------------------------- 巫妖
def build_巫妖(fid, name):
    d = Doc('魔幻本質類改造/黑暗生物/巫妖')
    assert d.blk(1) == '巫妖轉化'
    essence = d.fld(2, '本質')
    price = d.fld(3, '價格')
    summary = d.fld(4, '描述')
    # 原文「基礎前提；」「特殊前提：」：保留原文子標與其後續段，全部連同欄名收入 prerequisite
    prereq = join(d.blk(5), d.blk(6), d.blk(7), d.blk(8), d.blk(9), d.blk(10))
    attrs = d.fld(11, '屬性')
    traits = parse_traits(d.fld(12, '特性'))
    special = d.fld(13, '特殊')
    row = one_time_row(price, traits, special, attributes=attrs)
    fmap = {
        ('一次性', '巫妖之軀'): feature(d, '巫妖之軀', '一次性', '無', [14, 15]),
        # 特性行列名「命匣」、原文無獨立詳述 → text 只取原文字（同 GZ2a 慣例）
        ('一次性', '命匣'): feature(d, '命匣', '一次性', '無', text='命匣'),
        ('一次性', '不死施法者'): feature(d, '不死施法者', '一次性', '無', [16]),
        ('一次性', '巫妖之觸'): feature(d, '巫妖之觸', '一次性', '無', [17]),
        ('一次性', '恐懼靈光'): feature(d, '恐懼靈光', '一次性', '無', [18]),
        ('一次性', '加值類型改變'): feature(d, '加值類型改變', '一次性', '無', [19]),
    }
    sections = [
        {'kind': 'levels', 'title': '一次性', 'rows': [row]},
        {'kind': 'features', 'title': '特性詳述', 'items': order_features([row], fmap)},
    ]
    return make(d, fid, name, essence, prereq, price, summary, sections)


# ---------------------------------------------------------------- 耐奧祖之賜
def build_耐奧祖之賜(fid, name):
    d = Doc('魔幻本質類改造/黑暗生物/耐奧祖之賜')
    assert d.blk(1) == '耐奧祖之賜'
    essence = d.fld(2, '本質')
    price = d.fld(3, '價格')
    prereq = d.fld(4, '前提')
    summary = join(d.fld(5, '描述'), d.blk(6))
    attrs = d.fld(7, '屬性')
    traits = parse_traits(d.fld(8, '特性'))
    special = d.fld(9, '特殊')
    row = one_time_row(price, traits, special, attributes=attrs)
    fmap = {
        ('一次性', '鋼鐵意志'): feature(d, '鋼鐵意志', '一次性', '雙特性', [10]),
        ('一次性', '絕望之寒'): feature(d, '絕望之寒', '一次性', '無', [11]),
        ('一次性', '絕望領域'): feature(d, '絕望領域', '一次性', '無', [12]),
    }
    sections = [
        {'kind': 'levels', 'title': '一次性', 'rows': [row]},
        {'kind': 'features', 'title': '特性詳述', 'items': order_features([row], fmap)},
    ]
    return make(d, fid, name, essence, prereq, price, summary, sections)


# ---------------------------------------------------------------- 遠古魔靈昇華
def build_遠古魔靈昇華(fid, name):
    d = Doc('魔幻本質類改造/黑暗生物/遠古魔靈昇華')
    assert d.blk(1) == '遠古魔靈昇華'
    essence = d.fld(2, '本質')
    price = d.fld(3, '價格')
    summary = d.fld(4, '描述')
    # 「基礎前提: …」「特殊前提：…」＋其後續段（至「屬性：」前）
    prereq = join(d.blk(5), d.blk(6), d.blk(7), d.blk(8), d.blk(9), d.blk(10), d.blk(11))
    attrs = d.fld(12, '屬性')
    traits = parse_traits(d.fld(13, '特性'))
    special = d.fld(14, '特殊')
    row = one_time_row(price, traits, special, attributes=attrs)
    fmap = {
        ('一次性', '生理失去'): feature(d, '生理失去', '一次性', '正負特性', [15]),
        ('一次性', '魔靈盔甲'): feature(d, '魔靈盔甲', '一次性', '無', [16]),
        ('一次性', '不敗魔靈'): feature(d, '不敗魔靈', '一次性', '無', [17]),
        ('一次性', '盔甲之體'): feature(d, '盔甲之體', '一次性', '三特性', [18]),
        ('一次性', '加值類型改變'): feature(d, '加值類型改變', '一次性', '無', [19]),
    }
    sections = [
        {'kind': 'levels', 'title': '一次性', 'rows': [row]},
        {'kind': 'features', 'title': '特性詳述', 'items': order_features([row], fmap)},
    ]
    return make(d, fid, name, essence, prereq, price, summary, sections)


# ---------------------------------------------------------------- 蓬萊藥
def build_蓬萊藥(fid, name):
    d = Doc('魔幻本質類改造/黑暗生物/蓬萊藥')
    assert d.blk(1) == '蓬萊藥'
    essence = d.fld(2, '本質')
    summary = join(d.fld(3, '描述'), *[d.blk(i) for i in range(4, 15)])
    price = d.fld(15, '價格')
    traits = parse_traits(d.fld(16, '特性'))
    special = d.fld(17, '特殊')
    text = d.fld(18, '描述')
    row = one_time_row(price, traits, special, text=text)
    fmap = {
        ('一次性', '新生'): feature(d, '新生', '一次性', '雙特性', [19]),
        ('一次性', '魂靈'): feature(d, '魂靈', '一次性', '四特性', [20, 21, 22, 23]),
        ('一次性', '黑暗生物'): feature(d, '黑暗生物', '一次性', '負特性', text='黑暗生物'),
    }
    sections = [
        {'kind': 'levels', 'title': '一次性', 'rows': [row]},
        {'kind': 'features', 'title': '特性詳述', 'items': order_features([row], fmap)},
    ]
    return make(d, fid, name, essence, None, price, summary, sections)


# ---------------------------------------------------------------- 神孽
def build_神孽(fid, name):
    d = Doc('魔幻本質類改造/黑暗生物/神孽')
    assert d.blk(1) == '神孽'
    essence = d.fld(2, '本質')
    summary = join(d.fld(3, '描述'), *[d.blk(i) for i in range(4, 17)])
    prereq = d.fld(19, '選開')
    prose_text = join(d.fld(17, '特殊'), d.blk(18), *[d.blk(i) for i in range(20, 25)])

    rows = []
    fmap = {}

    def sub_row(level, label, min_level, attr_idx, traits_idx, text_idx,
                details, special_idx=None):
        traits = parse_traits(d.fld(traits_idx, '特性'))
        row = level_row(level, label, None, None, [], traits,
                        d.fld(special_idx, '特殊') if special_idx else None,
                        d.fld(text_idx, '描述'),
                        attributes=d.fld(attr_idx, '屬性'),
                        note=d.blk(min_level))
        rows.append(row)
        for t in traits:
            if t['name'] in details:
                spec = details[t['name']]
                if isinstance(spec, str):
                    fmap[(level, t['name'])] = feature(d, t['name'], level, t['rank'], text=spec)
                else:
                    fmap[(level, t['name'])] = feature(d, t['name'], level, t['rank'], spec)
        return row

    # D 總綱
    d_label = d.stray('D級總綱：').rstrip('：')
    price = d.fld(25, '價格')
    pool = nz(d.fld(26, '能量池'))
    trees = nlist(d.fld(27, '技能樹'))
    traits = parse_traits(d.fld(28, '特性'))
    special = d.fld(29, '特殊')
    rows.append(level_row('D', d_label, price, pool, trees, traits, special, None))
    fmap[('D', '強化之力')] = feature(d, '強化之力', 'D', '無', [30])
    fmap[('D', '黑暗生物')] = feature(d, '黑暗生物', 'D', '負特性', text='黑暗生物')

    # D 下屬
    sub_row('D', d.blk(31), 32, 33, 34, 35,
            {'獵殺印記': [36, 37, 38]})
    sub_row('D', d.blk(39), 40, 41, 42, 43,
            {'風之子': [44], '天羽': [45]})
    sub_row('D', d.blk(46), 47, 48, 49, 51,
            {'血魔之爪': [52], '恐懼之源': [53]}, special_idx=50)

    # C 總綱
    assert d.blk(54) == 'C級'
    price = d.fld(55, '價格')
    trees = nlist(d.fld(56, '技能樹'))
    traits = parse_traits(d.fld(57, '特性'))
    special = d.fld(58, '特殊')
    rows.append(level_row('C', 'C級', price, None, trees, traits, special, None))
    fmap[('C', '強化之力')] = feature(d, '強化之力', 'C', '無', [59])

    # C 下屬
    sub_row('C', d.blk(60), 61, 62, 63, 64,
            {'黯光': [65], '天命': [66]})
    sub_row('C', d.stray('時間之費阿尼之行'), 67, 68, 69, 70,
            {'逆流': [71], '衰老': [72], '漂浮': [73]})
    sub_row('C', d.blk(74), 75, 76, 77, 78,
            {'驕傲': [79], '烈焰': [80]})  # 詳述小標「地獄邊緣」→ trait 名「烈焰」，text 保留原文全段

    # B 總綱
    assert d.blk(81) == 'B級'
    price = d.fld(82, '價格')
    trees = nlist(d.fld(83, '技能樹'))
    traits = parse_traits(d.fld(84, '特性'))
    special = d.fld(85, '特殊')
    rows.append(level_row('B', 'B級', price, None, trees, traits, special, None))
    fmap[('B', '強化之力')] = feature(d, '強化之力', 'B', '無', [86])

    # B 下屬
    sub_row('B', d.stray('創造之阿納希姆之齒輪'), 87, 88, 89, 90,
            {'構造': [91]})
    sub_row('B', d.blk(92), 93, 94, 95, 96,
            {'衰敗': [97], '腐化': [98]})

    # A 總綱
    assert d.stray('A級') == 'A級'
    price = d.fld(99, '價格')
    trees = nlist(d.fld(100, '技能樹'))
    traits = parse_traits(d.fld(101, '特性'))
    special = d.fld(102, '特殊')
    rows.append(level_row('A', 'A級', price, None, trees, traits, special, None))
    fmap[('A', '強化之力')] = feature(d, '強化之力', 'A', '無', [103])

    # A 下屬
    sub_row('A', d.stray('夢境之夢蛹之幻想'), 104, 105, 106, 107,
            {'夢魘': [108], '夢殺': [109]})
    sub_row('A', d.stray('火之法厄同之熔岩'), 110, 111, 112, 114,
            {'熔岩': [115], '火之孽子': [116]}, special_idx=113)
    sub_row('A', d.stray('冰之宙克斯克爾之徹骨寒冷'), 117, 118, 119, 121,
            {'徹骨寒冷': [122], '冰之孽子': [123]}, special_idx=120)

    sections = [
        {'kind': 'levels', 'title': '主體等級', 'rows': rows},
        {'kind': 'features', 'title': '特性詳述', 'items': order_features(rows, fmap)},
        {'kind': 'prose', 'title': '特殊', 'text': prose_text},
    ]
    return make(d, fid, name, essence, prereq, None, summary, sections)


# ---------------------------------------------------------------- 賢者之石
def build_賢者之石(fid, name):
    d = Doc('魔幻本質類改造/黑暗生物/賢者之石')
    assert d.blk(1) == '賢者之石'
    essence = d.fld(2, '本質')
    summary = join(d.fld(3, '描述'), d.blk(4))

    rows = []
    fmap = {}

    def parsed_level(level, label_idx, price_idx, attr_idx, trees_idx,
                     traits_idx, special_idx, details, pool_idx=None,
                     attr_trait='屬性自由分配'):
        label = d.blk(label_idx)
        price = d.fld(price_idx, '價格')
        attrs = d.fld(attr_idx, '屬性')
        pool = nz(d.fld(pool_idx, '能量池')) if pool_idx else None
        trees = nlist(d.fld(trees_idx, '技能樹'))
        traits = parse_traits(d.fld(traits_idx, '特性'))
        special = d.fld(special_idx, '特殊')
        row = level_row(level, label, price, pool, trees, traits, special, None,
                        attributes=attrs)
        rows.append(row)
        for t in traits:
            if t['name'] == attr_trait:
                # 特性行列名、原文無獨立詳述 → 用同級「屬性：」原文值（同 pilot 不死人慣例）
                fmap[(level, attr_trait)] = feature(d, attr_trait, level, t['rank'], text=attrs)
            elif t['name'] in details:
                spec = details[t['name']]
                if isinstance(spec, str):
                    fmap[(level, t['name'])] = feature(d, t['name'], level, t['rank'], text=spec)
                else:
                    fmap[(level, t['name'])] = feature(d, t['name'], level, t['rank'], spec)
            else:
                assert False, ('missing detail', level, t)

    parsed_level('D', 5, 6, 7, 9, 10, 11,
                 {'超凡之體': [12], '黑暗視覺': [13], '致命弱點': [14, 15, 16],
                  '黑暗生物': '黑暗生物'}, pool_idx=8)
    parsed_level('C', 17, 18, 19, 20, 21, 22,
                 {'心血來潮': [23]})
    parsed_level('B', 24, 25, 26, 27, 28, 29,
                 {'不朽之初': [30]})
    parsed_level('A', 31, 32, 33, 34, 35, 36,
                 {'聖體無暇': [37], '神之目光': [38]})
    parsed_level('S', 39, 40, 41, 42, 43, 44,
                 {'真實不朽': [45], '賢者之石': [46]})

    pool_prose = join(d.fld(47, '賢者能量'), d.blk(48), d.blk(49))
    sections = [
        {'kind': 'levels', 'title': '主體等級', 'rows': rows},
        {'kind': 'features', 'title': '特性詳述', 'items': order_features(rows, fmap)},
        {'kind': 'prose', 'title': '賢者能量', 'text': pool_prose},
    ]
    return make(d, fid, name, essence, None, None, summary, sections)


BUILDERS = {
    'gaizao_烈日行者': build_烈日行者,
    'gaizao_神話英雄': build_神話英雄,
    'gaizao_安卡如吸血鬼': build_安卡如吸血鬼,
    'gaizao_巫妖': build_巫妖,
    'gaizao_耐奧祖之賜': build_耐奧祖之賜,
    'gaizao_神孽': build_神孽,
    'gaizao_遠古魔靈昇華': build_遠古魔靈昇華,
    'gaizao_蓬萊藥': build_蓬萊藥,
    'gaizao_賢者之石': build_賢者之石,
}

DOCS = {}


def build_all():
    os.makedirs(OUT_DIR, exist_ok=True)
    docs = {}
    for fid, rel, name in FILES:
        data = BUILDERS[fid](fid, name)
        docs[fid] = data
        path = os.path.join(OUT_DIR, fid + '.json')
        with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write('\n')
        print('wrote', fid, 'sections', [(s['kind'], len(s.get('rows', s.get('items', [])))) for s in data['sections']])
    return docs


# ---------------------------------------------------------------- audit
BAD_RE = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG')


def all_strings(obj, path=''):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from all_strings(v, path + '.' + k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from all_strings(v, path + '[%d]' % i)


def text_strings(d):
    """玩家規則文字欄（不包含 schema/id/type/name/source/kind/title/label/level/trait name/rank）。"""
    out = []
    for k in ('essence', 'prerequisite', 'oncePrice', 'summary'):
        if isinstance(d.get(k), str):
            out.append((k, d[k]))
    for si, s in enumerate(d['sections']):
        k = s['kind']
        if k == 'levels':
            for ri, r in enumerate(s['rows']):
                for key in ('price', 'pool', 'bonus', 'note', 'attributes', 'special', 'text'):
                    if isinstance(r.get(key), str):
                        out.append(('s%d.%s[%d].%s' % (si, r['level'], ri, key), r[key]))
                for ti, t in enumerate(r.get('trees', [])):
                    out.append(('s%d.%s[%d].trees[%d]' % (si, r['level'], ri, ti), t))
        elif k in ('features', 'skills', 'attachments'):
            for ii, it in enumerate(s['items']):
                for key, v in it.items():
                    if key in ('name', 'level', 'rank', 'branch', 'tree', 'ref', 'id'):
                        continue
                    if isinstance(v, str):
                        out.append(('s%d.%s[%d].%s' % (si, it.get('name'), ii, key), v))
                    elif isinstance(v, list):
                        for j, x in enumerate(v):
                            if isinstance(x, str):
                                out.append(('s%d.%s[%d].%s[%d]' % (si, it.get('name'), ii, key, j), x))
        elif k == 'prose':
            out.append(('s%d.prose' % si, s.get('text', '')))
    return out


def norm_ws(s):
    return re.sub(r'\s+', '', s)


def audit():
    docs = {}
    for fid, rel, name in FILES:
        docs[fid] = json.load(io.open(os.path.join(OUT_DIR, fid + '.json'), encoding='utf-8'))
    ok = True
    for fid, rel, name in FILES:
        d = docs[fid]
        doc = Doc(rel)
        # 覆蓋：used 集合 = 全部 blocks / strays（由 build 時的 Doc 不能重取，改由檢查 JSON 對原文）
        # 每個原始 block（去欄位前綴後）至少一個玩家文字子串；並由 build script 的 used 檢查（見 --build 時）
        problems = []
        # 1) trait <-> feature orphan / rank
        traits, feats = [], []
        for s in d['sections']:
            if s['kind'] == 'levels':
                for r in s['rows']:
                    for t in r['traits']:
                        traits.append((r['level'], t['name'], t['rank']))
            elif s['kind'] == 'features':
                for it in s['items']:
                    feats.append((it['level'], it['name'], it['rank']))
        tkeys = set((lv, nm) for lv, nm, _ in traits)
        fkeys = set((lv, nm) for lv, nm, _ in feats)
        orphan_t = sorted(tkeys - fkeys)
        orphan_f = sorted(fkeys - tkeys)
        rank_bad = []
        for lv, nm, rk in traits:
            matched = [fr for (fl, fn, fr) in feats if fl == lv and fn == nm]
            if matched and rk not in matched:
                rank_bad.append((lv, nm, rk, matched))
        dup_f = sorted(k for k in fkeys if sum(1 for fl, fn, _ in feats if (fl, fn) == k) > 1)
        if orphan_t or orphan_f or rank_bad or dup_f:
            problems.append(('trait-feature', orphan_t, orphan_f, rank_bad, dup_f))
        # 2) regex
        bad = [(p, s[:80]) for p, s in all_strings(d) if BAD_RE.search(s)]
        # 3) 子串：玩家文字切段後皆為原文（正規化 CRLF 後）子串
        originals = [norm_crlf(x[2]) for x in R.parse_blocks(BASE + rel)]
        originals += [x[3] for x in R.parse_strays(BASE + rel)]
        chunks = []
        for p, s in text_strings(d):
            for line in re.split(r'\n+', s):
                line = line.strip()
                if line:
                    chunks.append((p, line))
        not_sub = []
        for p, line in chunks:
            # strip inline field prefix artifacts? none expected
            if not any(line in o or norm_ws(line) in norm_ws(o) for o in originals):
                not_sub.append((p, line[:80]))
        if bad:
            problems.append(('bad_regex', bad[:5]))
        if not_sub:
            problems.append(('not_substring', not_sub[:10]))
        # 4) counts
        counts = {k: sum(len(s.get('rows', s.get('items', []))) for s in d['sections'] if s['kind'] == k)
                  for k in ('levels', 'features', 'skills', 'attachments')}
        np = sum(1 for s in d['sections'] if s['kind'] == 'prose')
        print('%s | blocks %d strays %d | levels %d features %d skills %d attachments %d prose %d | traits %d | summary %d chars | regex %d | not_sub %d'
              % (fid, len(R.parse_blocks(BASE + rel)), len(R.parse_strays(BASE + rel)),
                 counts['levels'], counts['features'], counts['skills'], counts['attachments'], np,
                 len(traits), len(d['summary'] or ''), len(bad), len(not_sub)))
        if problems:
            ok = False
            for pt in problems:
                print('   PROBLEM', pt)
    print('AUDIT', 'PASS' if ok else 'FAIL')
    return ok


def audit_used_blocks():
    """重跑 build（不寫檔）檢查 Doc.used 是否涵蓋所有 blocks / strays。"""
    # BUILDERS 內部建 Doc 但不暴露；改以 monkeypatch 蒐集最後建立的 Doc
    seen = []
    orig_doc = Doc

    class TrackingDoc(orig_doc):
        def __init__(self, rel):
            super().__init__(rel)
            seen.append(self)

    globals()['Doc'] = TrackingDoc
    ok = True
    try:
        for fid, rel, name in FILES:
            seen.clear()
            data = BUILDERS[fid](fid, name)
            doc = seen[-1]
            unused = [i for i in range(1, len(doc.b) + 1) if i not in doc.used]
            unused_st = [doc.strays[k][3] for k in range(len(doc.strays)) if k not in doc.used_strays]
            print('%s used %d/%d strays %d/%d unused %s unused_strays %s'
                  % (fid, len(doc.used), len(doc.b), len(doc.used_strays), len(doc.strays),
                     unused, unused_st))
            if unused or unused_st:
                ok = False
    finally:
        globals()['Doc'] = orig_doc
    print('COVERAGE', 'PASS' if ok else 'FAIL')
    return ok


def md_compare():
    for fid, rel, name in FILES:
        md = io.open(os.path.join(ROOT, 'md-v2', '資源', '改造', rel + '.md'), encoding='utf-8').read()
        blocks = [norm_crlf(x[2]) for x in R.parse_blocks(BASE + rel)]
        blocks += [x[3] for x in R.parse_strays(BASE + rel)]
        md_flat = norm_ws(md)
        missing = []
        for i, s in enumerate(blocks, 1):
            cands = [s, s.rstrip('：:；;')]
            m = re.match(r'^([^：；:]{1,14})\s*[：；:]\s*(.+)$', s, re.S)
            if m:
                cands.extend([m.group(2), m.group(1)])
            if not any(norm_ws(c) in md_flat for c in cands):
                missing.append(i)
        # md-v2 內文行（去 markdown 記號）是否都能回原文
        orig_flat = [norm_ws(b) for b in blocks]
        extras = []
        for ln in md.splitlines():
            t = ln.strip()
            if not t or t.startswith('>'):
                continue
            t = re.sub(r'^#+\s*', '', t).strip()
            if not t:
                continue
            ft = norm_ws(t)
            if not any(ft in o for o in orig_flat):
                extras.append(t[:80])
        print('%s | md-chars %d | orig blocks/strays %d | blocks-not-in-md %s | md lines not in orig %d %s'
              % (fid, len(md), len(blocks), missing, len(extras), extras[:6]))


if __name__ == '__main__':
    if len(sys.argv) >= 2 and sys.argv[1] == '--audit':
        audit()
        audit_used_blocks()
        md_compare()
    else:
        build_all()
