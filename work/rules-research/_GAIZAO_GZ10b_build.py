# -*- coding: utf-8 -*-
"""GZ10b（11 檔，魔幻本質類改造）build：原文 blocks 為權威，程式化抽字，不改字。

輸出：data/gaizao/gaizao_<id>.json。
同時做：trait<->feature orphan、原文段落子串、玩家文字 regex、block 覆蓋 audit。
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R  # noqa: E402

SRC = '資源/改造/'
OUT = os.path.join(ROOT, 'data', 'gaizao')
BAD_RE = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄')


def cv(text):
    # parse_blocks 保留 HTML 原始換行；原文段內換行只是排版，合併為單一空格。
    return re.sub(r'[ \t]*[\r\n]+[ \t]*', ' ', text).strip()


def norm(text):
    return re.sub(r'\s+', '', text)


def strip_label(text, label):
    pat = r'^\s*' + re.escape(label) + r'\s*[：:]\s*'
    out = re.sub(pat, '', text, count=1)
    assert out != text, (label, text[:60])
    return out


def strip_attr(text):
    # 「屬性：」為正常寫法；妄想症候羣原文作「屬性；」
    out = re.sub(r'^\s*屬性\s*[：:；;]\s*', '', text, count=1)
    assert out != text, text[:60]
    return out


def parse_traits(line):
    # 原文特性行分隔符有「，」「、」兩種
    out = []
    for part in re.split(r'[，、]', line):
        part = part.strip()
        if not part:
            continue
        m = re.match(r'^(.+?)\s*（([^（）]+)）\s*$', part)
        if m:
            out.append({'name': m.group(1).strip(), 'rank': m.group(2).strip()})
        else:
            out.append({'name': part, 'rank': '無'})
    return out


class Doc:
    def __init__(self, rel, id, name):
        self.rel = rel
        self.id = id
        self.name = name
        self.raw = [b[2] for b in R.parse_blocks(SRC + rel)]
        self.used = set()

    def c(self, n):
        self.used.add(n)
        return cv(self.raw[n - 1])

    def t(self, *ns):
        return '\n\n'.join(self.c(n) for n in ns)

    def unused(self):
        return sorted(set(range(1, len(self.raw) + 1)) - self.used)


def base(doc, essence=None, prerequisite=None, once_price=None, summary=''):
    return {
        'schema': 'uhtrpg-resource/1',
        'id': doc.id,
        'type': '改造',
        'name': doc.name,
        'source': SRC + doc.rel,
        'essence': essence,
        'prerequisite': prerequisite,
        'oncePrice': once_price,
        'summary': summary,
        'sections': [],
        'notes': [],
    }


def levels_sec(rows, once=False):
    return {'kind': 'levels', 'title': '一次性' if once else '主體等級', 'rows': rows}


def features_sec(items):
    return {'kind': 'features', 'title': '特性詳述', 'items': items}


def prose_sec(title, text):
    return {'kind': 'prose', 'title': title, 'text': text}


def attachments_sec(items, title='附屬'):
    return {'kind': 'attachments', 'title': title, 'items': items}


def clean_text(parts):
    return '\n\n'.join(p for p in parts if p)


def feature(name, level, rank, parts):
    return {'name': name, 'level': level, 'rank': rank, 'text': clean_text(parts)}


def name_only(name, level, rank):
    # 原文特性行列出但無獨立詳述段者，以特性名本身為 text（原文子串）。
    return {'name': name, 'level': level, 'rank': rank, 'text': name}


def mkrow(level, label, *, price, pool=None, trees=None, traits=None, special=None,
          text=None, attributes=None):
    row = {
        'level': level,
        'label': label,
        'price': price,
        'pool': pool,
        'trees': trees or [],
        'traits': traits or [],
        'special': special,
        'text': text,
    }
    if attributes is not None:
        row['attributes'] = attributes
    return row


def trait_rank(traits, name):
    for t in traits:
        if t['name'] == name:
            return t['rank']
    raise AssertionError(('no trait', name))


# ==========================================================================
# 1. 瓦爾哈拉轉生（一次性）
# ==========================================================================

def build_waerhala():
    d = Doc('魔幻本質類改造/瓦爾哈拉轉生', 'gaizao_瓦爾哈拉轉生', '瓦爾哈拉轉生')
    assert d.c(1) == '瓦爾哈拉轉生'
    essence = strip_label(d.c(2), '本質')
    price = strip_label(d.c(3), '價格')
    attr = strip_label(d.c(4), '屬性')
    assert d.c(5) == '技能樹：無'
    traits = parse_traits(strip_label(d.c(6), '特性'))
    special = strip_label(d.c(7), '特殊')
    summary = clean_text([strip_label(d.c(8), '描述'), d.c(9), d.c(10), d.c(11)])
    feats = [
        feature('自動復活', '一次性', trait_rank(traits, '自動復活'),
                [strip_label(d.c(12), '自動復活')]),
        feature('復活之力', '一次性', trait_rank(traits, '復活之力'),
                [strip_label(d.c(13), '復活之力'), d.c(14), d.c(15)]),
    ]
    data = base(d, essence=essence, once_price=price, summary=summary)
    data['sections'] = [
        levels_sec([mkrow('一次性', '一次性改造', price=price, traits=traits,
                          special=special, attributes=attr)], once=True),
        features_sec(feats),
    ]
    return d, data


# ==========================================================================
# 2. 妄想症候羣（一次性；Di-Sword 武器規格 → attachments）
# ==========================================================================

def build_wangxiang():
    d = Doc('魔幻本質類改造/妄想症候羣', 'gaizao_妄想症候羣', '妄想症候羣')
    assert d.c(1) == 'Giga-lo-maniacs『妄想症候羣』'
    essence = strip_label(d.c(2), '本質')
    price = strip_label(d.c(3), '價格')
    attr = strip_attr(d.c(4))
    traits = parse_traits(strip_label(d.c(5), '特性'))
    special = strip_label(d.c(6), '特殊')
    summary = clean_text([strip_label(d.c(7), '描述')] + [d.c(n) for n in range(8, 15)])
    feats = [
        feature('妄念', '一次性', trait_rank(traits, '妄念'), [strip_label(d.c(16), '妄念')]),
        feature('Di-Sword', '一次性', trait_rank(traits, 'Di-Sword'),
                [strip_label(d.c(17), 'Di-Sword')]),
        feature('加值轉換', '一次性', trait_rank(traits, '加值轉換'),
                [strip_label(d.c(15), '加值轉換')]),
    ]
    assert d.c(18) == 'Di-Sword'
    assert d.c(19).startswith('本質：')
    weapon_text = clean_text([d.c(n) for n in range(19, 29)])
    data = base(d, essence=essence, once_price=price, summary=summary)
    data['sections'] = [
        levels_sec([mkrow('一次性', '一次性改造', price=price, traits=traits,
                          special=special, attributes=attr)], once=True),
        features_sec(feats),
        attachments_sec([{'name': 'Di-Sword', 'relation': '武器', 'text': weapon_text}],
                        title='武器規格'),
    ]
    return d, data


# ==========================================================================
# 3. 自然賜福（一次性；元素賜福六項子賜福全文留於 元素賜福 text）
# ==========================================================================

def build_zirancifu():
    d = Doc('魔幻本質類改造/自然賜福', 'gaizao_自然賜福', '自然賜福')
    assert d.c(1) == '自然賜福'
    essence = strip_label(d.c(2), '本質')
    price = strip_label(d.c(3), '價格')
    attr = strip_label(d.c(4), '屬性')
    pool = strip_label(d.c(5), '能量池')
    traits = parse_traits(strip_label(d.c(6), '特性'))
    special = strip_label(d.c(7), '特殊')
    summary = strip_label(d.c(8), '描述')
    feats = [
        feature('自然法術', '一次性', trait_rank(traits, '自然法術'),
                [strip_label(d.c(9), '自然法術'), d.c(10)]),
        feature('天然施法者', '一次性', trait_rank(traits, '天然施法者'),
                [strip_label(d.c(11), '天然施法者')]),
        feature('元素賜福', '一次性', trait_rank(traits, '元素賜福'),
                [strip_label(d.c(12), '元素賜福')] + [d.c(n) for n in range(13, 53)]),
    ]
    data = base(d, essence=essence, once_price=price, summary=summary)
    data['sections'] = [
        levels_sec([mkrow('一次性', '一次性改造', price=price,
                          pool=None if pool == '無' else pool, traits=traits,
                          special=special, attributes=attr)], once=True),
        features_sec(feats),
    ]
    return d, data


# ==========================================================================
# 4. 英靈契約（一次性；職階各 class 全文留於 職階 text）
# ==========================================================================

def build_yingling():
    d = Doc('魔幻本質類改造/英靈契約', 'gaizao_英靈契約', '英靈契約')
    assert d.c(1) == '英靈契約'
    essence = strip_label(d.c(2), '本質')
    price = strip_label(d.c(3), '價格')
    attr = strip_label(d.c(4), '屬性')
    assert d.c(5) == '能量池：無'
    traits = parse_traits(strip_label(d.c(6), '特性'))
    # 原文特性行「屬性自由分配」重複列兩次 → 去重（報告記）
    seen, uniq = set(), []
    for t in traits:
        if t['name'] not in seen:
            seen.add(t['name'])
            uniq.append(t)
    traits = uniq
    special = strip_label(d.c(7), '特殊')
    summary = clean_text([strip_label(d.c(8), '描述'), d.c(9), d.c(10)])
    feats = [
        feature('屬性自由分配', '一次性', trait_rank(traits, '屬性自由分配'), [attr]),
        feature('契約', '一次性', trait_rank(traits, '契約'),
                [strip_label(d.c(12), '契約')] + [d.c(n) for n in range(13, 21)]),
        feature('不可復活', '一次性', trait_rank(traits, '不可復活'),
                [strip_label(d.c(11), '不可復活')]),
        feature('寶具', '一次性', trait_rank(traits, '寶具'),
                [strip_label(d.c(21), '寶具')] + [d.c(n) for n in range(22, 27)]),
        feature('職階', '一次性', trait_rank(traits, '職階'),
                [d.c(n) for n in range(27, 67)]),
    ]
    data = base(d, essence=essence, once_price=price, summary=summary)
    data['sections'] = [
        levels_sec([mkrow('一次性', '一次性改造', price=price, traits=traits,
                          special=special, attributes=attr)], once=True),
        features_sec(feats),
    ]
    return d, data


# ==========================================================================
# 5. 食恐靈魂（一次性）
# ==========================================================================

def build_shikong():
    d = Doc('魔幻本質類改造/食恐靈魂', 'gaizao_食恐靈魂', '食恐靈魂')
    assert d.c(1) == '食恐靈魂'
    essence = strip_label(d.c(2), '本質')
    price = strip_label(d.c(3), '價格')
    attr = strip_label(d.c(4), '屬性')
    assert d.c(5) == '技能樹：無'
    traits = parse_traits(strip_label(d.c(6), '特性'))
    special = strip_label(d.c(7), '特殊')
    feats = [
        feature('食恐', '一次性', trait_rank(traits, '食恐'),
                [strip_label(d.c(8), '食恐'), d.c(9), d.c(10), d.c(11)]),
    ]
    data = base(d, essence=essence, once_price=price, summary='')
    data['sections'] = [
        levels_sec([mkrow('一次性', '一次性改造', price=price, traits=traits,
                          special=special, attributes=attr)], once=True),
        features_sec(feats),
    ]
    return d, data


# ==========================================================================
# 6. 冥界の龍（一次性）
# ==========================================================================

def build_mingjie():
    d = Doc('魔幻本質類改造/冥界の龍', 'gaizao_冥界の龍', '冥界の龍')
    assert d.c(1) == '冥界の龍'
    essence = strip_label(d.c(2), '本質')
    price = strip_label(d.c(3), '價格')
    attr = strip_label(d.c(4), '屬性')
    traits = parse_traits(strip_label(d.c(5), '特性'))
    special = strip_label(d.c(6), '特殊')
    summary = strip_label(d.c(7), '描述')
    feats = [
        feature('龍化', '一次性', trait_rank(traits, '龍化'),
                [strip_label(d.c(8), '龍化'), d.c(9)]),
        feature('腐蝕毒素', '一次性', trait_rank(traits, '腐蝕毒素'),
                [strip_label(d.c(10), '腐蝕毒素')]),
        feature('劇毒之體', '一次性', trait_rank(traits, '劇毒之體'),
                [strip_label(d.c(11), '劇毒之體')]),
        feature('靈體癒合', '一次性', trait_rank(traits, '靈體癒合'),
                [strip_label(d.c(12), '靈體癒合')]),
        feature('龍鱗解藥', '一次性', trait_rank(traits, '龍鱗解藥'),
                [strip_label(d.c(13), '龍鱗解藥'), d.c(14)]),
    ]
    data = base(d, essence=essence, once_price=price, summary=summary)
    data['sections'] = [
        levels_sec([mkrow('一次性', '一次性改造', price=price, traits=traits,
                          special=special, attributes=attr)], once=True),
        features_sec(feats),
    ]
    return d, data


# ==========================================================================
# 7. 神羅戰士（C / B / A，無等級標題，按價格定級；同名「神羅精銳戰士」B/A）
# ==========================================================================

def build_shenluo():
    d = Doc('魔幻本質類改造/神羅戰士', 'gaizao_神羅戰士', '神羅戰士')
    assert d.c(1) == 'Jenova 神羅戰士 改造'
    essence = strip_label(d.c(2), '本質')
    # C
    price_c = strip_label(d.c(3), '價格')
    attr_c = strip_label(d.c(4), '屬性')
    assert d.c(5) == '能量池：無'
    assert d.c(6) == '技能樹：無'
    traits_c = parse_traits(strip_label(d.c(7), '特性'))
    special_c = strip_label(d.c(8), '特殊')
    summary = clean_text([strip_label(d.c(9), '描述'), d.c(10)])
    feats_c = [
        feature('加值轉換', 'C', trait_rank(traits_c, '加值轉換'),
                [strip_label(d.c(11), '加值轉換')]),
        feature('屬性自由分配', 'C', trait_rank(traits_c, '屬性自由分配'), [attr_c]),
        feature('改造宿主', 'C', trait_rank(traits_c, '改造宿主'),
                [strip_label(d.c(12), '改造宿主')]),
        feature('心靈鏈接', 'C', trait_rank(traits_c, '心靈鏈接'),
                [strip_label(d.c(13), '心靈鏈接')]),
    ]
    row_c = mkrow('C', d.c(1), price=price_c, traits=traits_c, special=special_c,
                  attributes=attr_c)
    # B
    label_b = d.c(14)
    assert label_b == '神羅精銳戰士'
    price_b = strip_label(d.c(15), '價格')
    attr_b = strip_label(d.c(16), '屬性')
    assert d.c(17) == '技能樹：無'
    traits_b = parse_traits(strip_label(d.c(18), '特性'))
    special_b = strip_label(d.c(19), '特殊')
    desc_b = strip_label(d.c(20), '描述')
    feats_b = [
        feature('加值轉換', 'B', trait_rank(traits_b, '加值轉換'),
                [strip_label(d.c(21), '加值轉換')]),
        feature('屬性自由分配', 'B', trait_rank(traits_b, '屬性自由分配'), [attr_b]),
        feature('提升-改造宿主', 'B', trait_rank(traits_b, '提升-改造宿主'),
                [strip_label(d.c(22), '提升-改造宿主')]),
        feature('戰鬥本能', 'B', trait_rank(traits_b, '戰鬥本能'),
                [strip_label(d.c(23), '戰鬥本能')]),
    ]
    row_b = mkrow('B', label_b, price=price_b, traits=traits_b, special=special_b,
                  attributes=attr_b, text=desc_b)
    # A
    label_a = d.c(24)
    assert label_a == '神羅精銳戰士'
    price_a = strip_label(d.c(25), '價格')
    attr_a = strip_label(d.c(26), '屬性')
    assert d.c(27) == '技能樹：無'
    traits_a = parse_traits(strip_label(d.c(28), '特性'))
    special_a = strip_label(d.c(29), '特殊')
    desc_a = strip_label(d.c(30), '描述')
    feats_a = [
        feature('加值轉換', 'A', trait_rank(traits_a, '加值轉換'),
                [strip_label(d.c(31), '加值轉換')]),
        feature('屬性自由分配', 'A', trait_rank(traits_a, '屬性自由分配'), [attr_a]),
        feature('分支選擇', 'A', trait_rank(traits_a, '分支選擇'),
                [strip_label(d.c(32), '分支選擇')] + [d.c(n) for n in range(33, 38)]),
    ]
    row_a = mkrow('A', label_a, price=price_a, traits=traits_a, special=special_a,
                  attributes=attr_a, text=desc_a)
    data = base(d, essence=essence, summary=summary)
    data['sections'] = [
        levels_sec([row_c, row_b, row_a]),
        features_sec(feats_c + feats_b + feats_a),
    ]
    return d, data


# ==========================================================================
# 8. 納垢改造（D / C / B / A / S）
# ==========================================================================

def build_nagou():
    d = Doc('魔幻本質類改造/納垢改造', 'gaizao_納垢改造', '納垢改造')
    assert d.c(1) == '納垢改造'
    essence = strip_label(d.c(2), '本質')
    rows, feats = [], []

    # D 級
    assert d.c(3) == 'D級'
    price = strip_label(d.c(4), '價格')
    attr = strip_label(d.c(5), '屬性')
    assert d.c(6) == '能量池：無'
    assert d.c(7) == '技能樹：無'
    traits = parse_traits(strip_label(d.c(8), '特性'))
    special = strip_label(d.c(9), '特殊')
    desc = strip_label(d.c(10), '描述')
    rows.append(mkrow('D', 'D級', price=price, traits=traits, special=special,
                      text=desc, attributes=attr))
    feats += [
        feature('不潔', 'D', trait_rank(traits, '不潔'), [strip_label(d.c(11), '不潔')]),
        feature('恩賜', 'D', trait_rank(traits, '恩賜'), [strip_label(d.c(12), '恩賜')]),
        feature('加值轉換', 'D', trait_rank(traits, '加值轉換'),
                [strip_label(d.c(14), '加值轉換')]),
        feature('瘟疫', 'D', trait_rank(traits, '瘟疫'), [strip_label(d.c(13), '瘟疫')]),
        name_only('信仰導向', 'D', trait_rank(traits, '信仰導向')),
    ]

    # C 級
    assert d.c(15) == 'C級'
    price = strip_label(d.c(16), '價格')
    attr = strip_label(d.c(17), '屬性')
    assert d.c(18) == '技能樹：無'
    traits = parse_traits(strip_label(d.c(19), '特性'))
    special = strip_label(d.c(20), '特殊')
    desc = strip_label(d.c(21), '描述')
    rows.append(mkrow('C', 'C級', price=price, traits=traits, special=special,
                      text=desc, attributes=attr))
    feats += [
        feature('提升-不潔', 'C', trait_rank(traits, '提升-不潔'),
                [strip_label(d.c(22), '不潔')]),
        feature('亞空間', 'C', trait_rank(traits, '亞空間'),
                [strip_label(d.c(23), '亞空間')]),
        feature('反重力', 'C', trait_rank(traits, '反重力'),
                [strip_label(d.c(24), '反重力')]),
        feature('加值轉換', 'C', trait_rank(traits, '加值轉換'),
                [strip_label(d.c(25), '加值轉換')]),
    ]

    # B 級
    assert d.c(26) == 'B級'
    price = strip_label(d.c(27), '價格')
    attr = strip_label(d.c(28), '屬性')
    assert d.c(29) == '技能樹：無'
    traits = parse_traits(strip_label(d.c(30), '特性'))
    special = strip_label(d.c(31), '特殊')
    rows.append(mkrow('B', 'B級', price=price, traits=traits, special=special,
                      attributes=attr))
    feats += [
        feature('提升-瘟疫', 'B', trait_rank(traits, '提升-瘟疫'),
                [strip_label(d.c(32), '瘟疫')]),
        feature('提升-不潔', 'B', trait_rank(traits, '提升-不潔'),
                [strip_label(d.c(33), '不潔')]),
        feature('加值轉換', 'B', trait_rank(traits, '加值轉換'),
                [strip_label(d.c(34), '加值轉換')]),
    ]

    # A 級
    assert d.c(35) == 'A級'
    price = strip_label(d.c(36), '價格')
    attr = strip_label(d.c(37), '屬性')
    traits = parse_traits(strip_label(d.c(38), '特性'))
    special = strip_label(d.c(39), '特殊')
    desc = strip_label(d.c(40), '描述')
    rows.append(mkrow('A', 'A級', price=price, traits=traits, special=special,
                      text=desc, attributes=attr))
    feats += [
        feature('加值轉換', 'A', trait_rank(traits, '加值轉換'),
                [strip_label(d.c(43), '加值轉換')]),
        feature('提升-瘟疫', 'A', trait_rank(traits, '提升-瘟疫'),
                [strip_label(d.c(41), '瘟疫')]),
        feature('提升-不潔', 'A', trait_rank(traits, '提升-不潔'),
                [strip_label(d.c(42), '不潔')]),
    ]

    # S 級
    assert d.c(44) == 'S級'
    price = strip_label(d.c(45), '價格')
    attr = strip_label(d.c(46), '屬性')
    traits = parse_traits(strip_label(d.c(47), '特性'))
    special = strip_label(d.c(48), '特殊')
    desc = strip_label(d.c(49), '描述')
    rows.append(mkrow('S', 'S級', price=price, traits=traits, special=special,
                      text=desc, attributes=attr))
    feats += [
        feature('加值轉換', 'S', trait_rank(traits, '加值轉換'),
                [strip_label(d.c(50), '加值轉換')]),
        name_only('單屬性極限突破', 'S', trait_rank(traits, '單屬性極限突破')),
        feature('提升-不潔', 'S', trait_rank(traits, '提升-不潔'),
                [strip_label(d.c(51), '不潔'), d.c(52)]),
        feature('提升-亞空間', 'S', trait_rank(traits, '提升-亞空間'),
                [strip_label(d.c(53), '亞空間')]),
    ]

    data = base(d, essence=essence, summary='')
    data['sections'] = [levels_sec(rows), features_sec(feats)]
    return d, data


# ==========================================================================
# 9. 惡魔人（一次性；頁首「特殊」全書規則 → prose）
# ==========================================================================

def build_emoren():
    d = Doc('魔幻本質類改造/惡魔人', 'gaizao_惡魔人', '惡魔人')
    assert d.c(1) == '改造-惡魔人'
    essence = strip_label(d.c(2), '本質')
    prerequisite = strip_label(d.c(3), '前提')
    summary = strip_label(d.c(4), '描述')
    global_special = strip_label(d.c(5), '特殊')
    price = strip_label(d.c(6), '價格')
    attr = strip_label(d.c(7), '屬性')
    assert d.c(8) == '能量池：無'
    assert d.c(9) == '技能樹：無'
    traits = parse_traits(strip_label(d.c(10), '特性'))
    special = strip_label(d.c(11), '特殊')
    feats = [
        feature('惡魔變身', '一次性', trait_rank(traits, '惡魔變身'),
                [strip_label(d.c(12), '惡魔變身')] + [d.c(n) for n in range(13, 18)]),
        feature('合體惡魔', '一次性', trait_rank(traits, '合體惡魔'),
                [strip_label(d.c(18), '合體惡魔')]),
        feature('惡魔人', '一次性', trait_rank(traits, '惡魔人'),
                [strip_label(d.c(19), '惡魔人')]),
        feature('飢渴', '一次性', trait_rank(traits, '飢渴'),
                [strip_label(d.c(20), '飢渴'), d.c(21)]),
    ]
    data = base(d, essence=essence, prerequisite=prerequisite, once_price=price,
                summary=summary)
    data['sections'] = [
        levels_sec([mkrow('一次性', '一次性改造', price=price, traits=traits,
                          special=special, attributes=attr)], once=True),
        features_sec(feats),
        prose_sec('特殊', global_special),
    ]
    return d, data


# ==========================================================================
# 10. 惡魔附身者（一次性）
# ==========================================================================

def build_emofushen():
    d = Doc('魔幻本質類改造/惡魔附身者', 'gaizao_惡魔附身者', '惡魔附身者')
    assert d.c(1) == '惡魔附身者'
    essence = strip_label(d.c(2), '本質')
    price = strip_label(d.c(3), '價格')
    assert d.c(4) == '技能樹：無'
    traits = parse_traits(strip_label(d.c(5), '特性'))
    special = strip_label(d.c(6), '特殊')
    summary = strip_label(d.c(7), '描述')
    feats = [
        feature('惡魔侵蝕', '一次性', trait_rank(traits, '惡魔侵蝕'),
                [strip_label(d.c(8), '惡魔侵蝕'), d.c(9), d.c(10)]),
        feature('沐浴邪血', '一次性', trait_rank(traits, '沐浴邪血'),
                [strip_label(d.c(11), '沐浴邪血')]),
        feature('惡魔附身', '一次性', trait_rank(traits, '惡魔附身'),
                [strip_label(d.c(12), '惡魔附身')] + [d.c(n) for n in range(13, 18)]),
        feature('共存的適應', '一次性', trait_rank(traits, '共存的適應'),
                [strip_label(d.c(18), '共存的適應'), d.c(19)]),
    ]
    data = base(d, essence=essence, once_price=price, summary=summary)
    data['sections'] = [
        levels_sec([mkrow('一次性', '一次性改造', price=price, traits=traits,
                          special=special)], once=True),
        features_sec(feats),
    ]
    return d, data


# ==========================================================================
# 11. 渾天寶鑑（九層；頁首規則/罡氣能量池 → prose）
# ==========================================================================

def build_huntian():
    d = Doc('魔幻本質類改造/渾天寶鑑', 'gaizao_渾天寶鑑', '渾天寶鑑')
    assert d.c(1) == '渾天寶鑑'
    essence = strip_label(d.c(2), '本質')
    summary = clean_text([strip_label(d.c(3), '描述')] + [d.c(n) for n in range(4, 17)])
    prerequisite = strip_label(d.c(17), '前提')
    special_rule = clean_text([strip_label(d.c(18), '特殊'), d.c(19)])
    pool_rule = clean_text([strip_label(d.c(20), '能量池')] + [d.c(n) for n in range(21, 29)])

    def lv(head, price, attr, traits, special, desc, *, pool=None):
        head_s = d.c(head)
        assert head_s.startswith('第') and '：' in head_s, head_s
        level = head_s.split('：', 1)[0]
        t = parse_traits(strip_label(d.c(traits), '特性'))
        r = mkrow(level, head_s,
                  price=strip_label(d.c(price), '價格'),
                  pool=pool,
                  traits=t,
                  special=strip_label(d.c(special), '特殊'),
                  attributes=strip_attr(d.c(attr)),
                  text=d.c(desc) if not d.c(desc).startswith('描述：')
                  else strip_label(d.c(desc), '描述'))
        return r, t

    rows, feats = [], []

    # 第一層：白雲煙
    assert d.c(29) == '第一層：白雲煙'
    assert d.c(31) == '能量池：罡氣'
    row, t = lv(29, 30, 32, 33, 34, 35, pool=strip_label(d.c(31), '能量池'))
    rows.append(row)
    feats += [
        feature('白雲煙', row['level'], trait_rank(t, '白雲煙'),
                [strip_label(d.c(36), '白雲煙'), d.c(37)]),
        feature('輕靈', row['level'], trait_rank(t, '輕靈'), [strip_label(d.c(38), '輕靈')]),
        feature('圓融', row['level'], trait_rank(t, '圓融'), [strip_label(d.c(39), '圓融')]),
        feature('靈感視覺', row['level'], trait_rank(t, '靈感視覺'),
                [strip_label(d.c(40), '靈感視覺')]),
    ]

    # 第二層：玫霞蕩
    assert d.c(41) == '第二層：玫霞蕩'
    row, t = lv(41, 42, 43, 44, 45, 46)
    rows.append(row)
    feats += [feature('玫霞蕩', row['level'], trait_rank(t, '玫霞蕩'),
                      [strip_label(d.c(47), '玫霞蕩')])]

    # 第三層：土崑崙
    assert d.c(48) == '第三層：土崑崙'
    row, t = lv(48, 49, 50, 51, 52, 53)
    rows.append(row)
    feats += [
        feature('土崑崙', row['level'], trait_rank(t, '土崑崙'),
                [strip_label(d.c(54), '土崑崙'), d.c(55), d.c(56)]),
        feature('回氣', row['level'], trait_rank(t, '回氣'), [strip_label(d.c(57), '回氣')]),
        feature('固體制御', row['level'], trait_rank(t, '固體制御'),
                [strip_label(d.c(58), '固體制御')] + [d.c(n) for n in range(59, 67)]),
    ]

    # 第四層：碧雪冰
    assert d.c(67) == '第四層：碧雪冰'
    row, t = lv(67, 68, 69, 70, 71, 72)
    rows.append(row)
    feats += [
        feature('碧雪冰', row['level'], trait_rank(t, '碧雪冰'),
                [strip_label(d.c(73), '碧雪冰'), d.c(74), d.c(75), d.c(76)]),
        feature('雪凍極光', row['level'], trait_rank(t, '雪凍極光'),
                [strip_label(d.c(77), '雪凍極光')]),
    ]

    # 第五層：紫星河
    assert d.c(78) == '第五層：紫星河'
    row, t = lv(78, 79, 80, 81, 82, 83)
    rows.append(row)
    feats += [
        feature('紫星河', row['level'], trait_rank(t, '紫星河'),
                [strip_label(d.c(84), '紫星河'), d.c(85), d.c(86)]),
        feature('星河倒卷', row['level'], trait_rank(t, '星河倒卷'),
                [strip_label(d.c(87), '星河倒卷'), d.c(88), d.c(89)]),
        feature('超凡感知', row['level'], trait_rank(t, '超凡感知'),
                [strip_label(d.c(90), '超凡感知')]),
    ]

    # 第六層：暗混沌
    assert d.c(91) == '第六層：暗混沌'
    row, t = lv(91, 92, 93, 94, 95, 96)
    rows.append(row)
    feats += [
        feature('暗混沌', row['level'], trait_rank(t, '暗混沌'),
                [strip_label(d.c(97), '暗混沌'), d.c(98), d.c(99)]),
        feature('吞噬同化', row['level'], trait_rank(t, '吞噬同化'),
                [strip_label(d.c(100), '吞噬同化')]),
    ]

    # 第七層：靛滄海（滔天勢／浪卷勢共同範圍模式段併入 滔天勢）
    assert d.c(101) == '第七層：靛滄海'
    row, t = lv(101, 102, 103, 104, 105, 106)
    rows.append(row)
    feats += [
        feature('靛滄海', row['level'], trait_rank(t, '靛滄海'),
                [strip_label(d.c(107), '靛滄海'), d.c(108), d.c(109)]),
        feature('滔天勢', row['level'], trait_rank(t, '滔天勢'),
                [strip_label(d.c(110), '滔天勢'), d.c(113), d.c(114), d.c(115), d.c(116)]),
        feature('浪卷勢', row['level'], trait_rank(t, '浪卷勢'),
                [strip_label(d.c(111), '浪卷勢')]),
        feature('深淵勢', row['level'], trait_rank(t, '深淵勢'),
                [strip_label(d.c(112), '深淵勢')]),
    ]

    # 第八層：金晨曦（描述段原文無「描述：」前綴）
    assert d.c(117) == '第八層：金晨曦'
    row, t = lv(117, 118, 119, 120, 121, 122)
    rows.append(row)
    feats += [
        feature('金晨曦', row['level'], trait_rank(t, '金晨曦'),
                [strip_label(d.c(123), '金晨曦'), d.c(124), d.c(125), d.c(126)]),
        feature('太陽真火', row['level'], trait_rank(t, '太陽真火'),
                [strip_label(d.c(127), '太陽真火')]),
    ]

    # 第九層：天晶・血蒼穹
    assert d.c(128) == '第九層：天晶・血蒼穹'
    row, t = lv(128, 129, 130, 131, 132, 133)
    rows.append(row)
    feats += [
        feature('血蒼穹修煉', row['level'], trait_rank(t, '血蒼穹修煉'),
                [strip_label(d.c(134), '血蒼穹修煉'), d.c(135), d.c(136)]),
        feature('血蒼穹', row['level'], trait_rank(t, '血蒼穹'),
                [strip_label(d.c(137), '血蒼穹')]),
        feature('元氣轉化', row['level'], trait_rank(t, '元氣轉化'),
                [strip_label(d.c(138), '元氣轉化')]),
    ]

    assert [r['level'] for r in rows] == ['第一層', '第二層', '第三層', '第四層', '第五層',
                                         '第六層', '第七層', '第八層', '第九層']
    data = base(d, essence=essence, prerequisite=prerequisite, summary=summary)
    data['sections'] = [
        levels_sec(rows),
        features_sec(feats),
        prose_sec('特殊', special_rule),
        prose_sec('能量池', pool_rule),
    ]
    return d, data


BUILDERS = [
    build_waerhala, build_wangxiang, build_zirancifu, build_yingling, build_shikong,
    build_mingjie, build_shenluo, build_nagou, build_emoren, build_emofushen,
    build_huntian,
]


# ==========================================================================
# audits
# ==========================================================================

def audit_texts(data):
    out = [('summary', data.get('summary') or '')]
    for s in data['sections']:
        k = s['kind']
        if k == 'levels':
            for r in s['rows']:
                for f in ('text', 'special', 'attributes'):
                    if r.get(f):
                        out.append(('row.' + f, r[f]))
        elif k == 'features':
            for it in s['items']:
                out.append(('feature.text', it.get('text', '')))
        elif k == 'skills':
            for it in s['items']:
                for f in ('text', 'effect', 'note'):
                    if it.get(f):
                        out.append(('skill.' + f, it[f]))
        elif k == 'attachments':
            for it in s['items']:
                out.append(('attachment.text', it.get('text', '')))
        elif k == 'prose':
            out.append(('prose.text', s.get('text', '')))
    return out


def audit(doc, data):
    issues = []
    # 1) traits <-> features 同名同級同 rank，雙向 orphan 0
    feats = {}
    nfeat = 0
    for s in data['sections']:
        if s['kind'] == 'features':
            for it in s['items']:
                key = (it['level'], it['name'])
                nfeat += 1
                if key in feats:
                    issues.append(('duplicate feature', key))
                feats[key] = it['rank']
    nt = 0
    trait_keys = set()
    for s in data['sections']:
        if s['kind'] == 'levels':
            for r in s['rows']:
                for t in r['traits']:
                    nt += 1
                    key = (r['level'], t['name'])
                    trait_keys.add(key)
                    if key not in feats:
                        issues.append(('orphan trait', key))
                    elif feats[key] != t['rank']:
                        issues.append(('rank mismatch', key, t['rank'], feats[key]))
    for key in feats:
        if key not in trait_keys:
            issues.append(('orphan feature', key))
    # 2) 玩家文字 regex
    blob = json.dumps(data, ensure_ascii=False)
    for m in BAD_RE.finditer(blob):
        issues.append(('bad regex', m.group(0)))
    # 3) 玩家段落皆為原文 block 子串
    rawn = [norm(cv(b)) for b in doc.raw]
    nseg = 0
    for field, text in audit_texts(data):
        for seg in text.split('\n\n'):
            if not seg.strip():
                continue
            nseg += 1
            if not any(norm(seg) in rb for rb in rawn):
                issues.append(('not substring of source', field, seg[:50]))
    # 4) block 覆蓋
    unused = doc.unused()
    if unused:
        issues.append(('unused blocks', unused))
    return {'traits': nt, 'trait_keys': len(trait_keys), 'features': nfeat,
            'segments': nseg, 'blocks': len(doc.raw), 'unused': unused,
            'issues': issues}


def main():
    os.makedirs(OUT, exist_ok=True)
    all_ok = True
    summary_rows = []
    for fn in BUILDERS:
        doc, data = fn()
        info = audit(doc, data)
        path = os.path.join(OUT, doc.id + '.json')
        with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write('\n')
        counts = {s['kind']: len(s.get('rows', s.get('items', [None])))
                  if s['kind'] in ('levels', 'features', 'skills', 'attachments') else 1
                  for s in data['sections']}
        summary_rows.append((doc.id, info, counts, len(data['summary'] or ''),
                             len(data['prerequisite'] or '')))
        if info['issues']:
            all_ok = False
            print('ISSUES', doc.id)
            for it in info['issues'][:20]:
                print('   ', it)
        print('built', doc.id, 'blocks', info['blocks'], 'traits', info['traits'],
              'features', info['features'], 'segments', info['segments'],
              'unused', info['unused'], 'counts', counts,
              'summary_len', len(data['summary'] or ''))
    print('ALL OK' if all_ok else 'HAS ISSUES')
    return 0 if all_ok else 1


if __name__ == '__main__':
    sys.exit(main())
