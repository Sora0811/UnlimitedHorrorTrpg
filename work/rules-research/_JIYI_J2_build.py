# -*- coding: utf-8 -*-
"""技藝批次 J2 建檔：parse_blocks → data/jiyi/<id>.json

玩家文字一律取自原文 blocks（build.rule_digest.parse_blocks），只去欄位前綴；
不摘要、不改字、不補原文沒有的規則。無 REG、不寫 ref。
"""
from __future__ import annotations

import io
import json
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R  # noqa: E402

SRC = '資源/技藝/其他能力/'
OUT_DIR = os.path.join(ROOT, 'data', 'jiyi')


def clean(t):
    # parse_blocks 保留 HTML 原始換行；原文段內換行只屬排版，合併為一個空格。
    return re.sub(r'[ \t]*[\r\n]+[ \t]*', ' ', t).strip()


def strip_if(text, label):
    m = re.match(r'^\s*' + re.escape(label) + r'\s*[：:]\s*', text)
    return text[m.end():] if m else text


def must_strip(text, label):
    m = re.match(r'^\s*' + re.escape(label) + r'\s*[：:]\s*', text)
    assert m, (label, text[:100])
    return text[m.end():]


def join(parts):
    parts = [p for p in parts if p]
    return '\n\n'.join(parts) if parts else None


class Page:
    def __init__(self, rel):
        self.rel = rel
        triples = R.parse_blocks(SRC + rel)
        self.raw = [t for _, _, t in triples]
        self.blocks = [clean(t) for t in self.raw]
        self.strays = R.parse_strays(SRC + rel)
        self.used = set()

    def b(self, n):
        return self.blocks[n - 1]

    def lines(self, n):
        return [clean(x) for x in self.raw[n - 1].splitlines() if clean(x)]

    def mark(self, a, b=None):
        if b is None:
            b = a
        assert 1 <= a <= b <= len(self.blocks), (self.rel, a, b, len(self.blocks))
        self.used.update(range(a, b + 1))

    def text(self, a, b=None):
        if b is None:
            b = a
        return '\n\n'.join(self.b(n) for n in range(a, b + 1) if self.b(n))

    def assert_covered(self):
        missing = sorted(set(range(1, len(self.blocks) + 1)) - self.used)
        assert not missing, (self.rel, 'uncovered blocks', missing)


LEVEL_RE = re.compile(r'^(SSS|SS|AA|BB|CC|DD|[DCBAS])(?:\s*[＋+])')


def infer_level(price):
    if not price:
        return None
    s = unicodedata.normalize('NFKC', price).strip()
    m = LEVEL_RE.match(s)
    if m:
        return m.group(1)
    m = re.match(r'^(SSS|SS|AA|BB|CC|DD|[DCBAS])$', s)
    return m.group(1) if m else None


def skill(name, price=None, level='auto', **kw):
    if level == 'auto':
        level = infer_level(price)
    return {
        'name': name,
        'level': level,
        'price': price,
        'branch': kw.get('branch'),
        'prerequisite': kw.get('prerequisite'),
        'action': kw.get('action'),
        'cost': kw.get('cost'),
        'dc': kw.get('dc'),
        'range': kw.get('range'),
        'area': kw.get('area'),
        'target': kw.get('target'),
        'duration': kw.get('duration'),
        'text': kw.get('text'),
        'effect': kw.get('effect'),
        'note': kw.get('note'),
    }


# ---- 通用欄位解析 ---------------------------------------------------------
PREREQ_LABELS = ('前提', '前置', '先決條件', '要求', '需求')
EFFECT_LABELS = ('被動', '被動效果', '主動效果', '增幅', '研發', '特殊', '可選', '注意')


def parse_body(texts, keep_essence=False, price=None, prereq=None):
    """把原文段落切成 meta / text / effect；只去欄位前綴，其餘原文照留。"""
    out = {'price': price, 'prereq': prereq, 'action': None, 'cost': None,
           'range': None, 'area': None, 'target': None, 'duration': None,
           'dc': None, 'note': None}
    text_parts, effect_parts = [], []
    in_effect = False
    for s in texts:
        s = s.strip()
        if not s:
            continue
        m = re.match(r'^([^：:]{1,6})\s*[：:]\s*(.*)$', s)
        lab, val = (m.group(1).strip(), m.group(2)) if m else (None, s)
        if lab == '價格':
            if out['price'] is None and val.strip():
                out['price'] = val.strip()
        elif lab in PREREQ_LABELS:
            if out['prereq'] is None and val.strip():
                out['prereq'] = val.strip()
        elif lab == '動作':
            if out['action'] is None:
                out['action'] = val.strip()
        elif lab in ('能耗', '消耗'):
            if out['cost'] is None:
                out['cost'] = val.strip()
        elif lab == '射程':
            if out['range'] is None:
                out['range'] = val.strip()
        elif lab == '範圍':
            if out['area'] is None:
                out['area'] = val.strip()
        elif lab == '目標':
            if out['target'] is None:
                out['target'] = val.strip()
        elif lab in ('持續', '持續時間'):
            if out['duration'] is None:
                out['duration'] = val.strip()
        elif lab == '分類':
            if out['note'] is None:
                out['note'] = val.strip()
        elif lab == '本質':
            if keep_essence:
                text_parts.append(s)
        elif lab in ('描述', '介紹'):
            if val.strip():
                text_parts.append(val.strip())
            in_effect = False
        elif lab == '效果':
            if val.strip():
                effect_parts.append(val.strip())
            in_effect = True
        elif lab in EFFECT_LABELS:
            effect_parts.append(s)
            in_effect = True
        else:
            (effect_parts if in_effect else text_parts).append(s)
    out['text'] = join(text_parts)
    out['effect'] = join(effect_parts)
    return out


def skill_from_body(name, price, body, level='auto', prereq=None, note=None, **kw):
    return skill(name, body['price'] if body['price'] is not None else price,
                 level=level if level != 'auto' else (infer_level(body['price'] or price)),
                 prerequisite=body['prereq'] if prereq is None else prereq,
                 action=body['action'], cost=body['cost'], dc=body['dc'],
                 range=body['range'], area=body['area'], target=body['target'],
                 duration=body['duration'], text=body['text'], effect=body['effect'],
                 note=body['note'] if note is None else note, **kw)


# ---- section / doc helpers ------------------------------------------------
def levels_section(rows, title='主體等級'):
    return {'kind': 'levels', 'title': title, 'rows': rows}


def feature_section(items, title='特性詳述'):
    return {'kind': 'features', 'title': title, 'items': items}


def skills_section(title, items):
    return {'kind': 'skills', 'title': title, 'items': items}


def prose_section(title, text):
    return {'kind': 'prose', 'title': title, 'text': text}


def attachments_section(title, items):
    return {'kind': 'attachments', 'title': title, 'items': items}


def doc(pid, name, rel, essence, prerequisite, once_price, summary, sections):
    return {
        'schema': 'uhtrpg-resource/1',
        'id': pid,
        'type': '技藝',
        'name': name,
        'source': SRC + rel,
        'essence': essence,
        'prerequisite': prerequisite,
        'oncePrice': once_price,
        'summary': summary,
        'sections': sections,
        'notes': [],
    }


def feature(name, level, text, rank='無'):
    return {'name': name, 'level': level, 'rank': rank, 'text': text}


# ===========================================================================
def build_BGM():
    pg = Page('BGM')
    pg.mark(1, 4)
    row = {'level': 'C', 'label': 'C+2000', 'price': 'C+2000', 'pool': None, 'trees': [],
           'traits': [{'name': '絕對唯一', 'rank': '無'},
                      {'name': 'BGM', 'rank': '無'},
                      {'name': '調音師', 'rank': '無'}],
           'special': None, 'text': None}
    feats = [
        feature('絕對唯一', 'C', must_strip(pg.b(5), '絕對唯一')),
        feature('調音師', 'C', must_strip(pg.b(6), '調音師')),
        feature('BGM', 'C', join([strip_if(pg.b(7), 'BGM')] + [pg.b(i) for i in range(8, 18)])),
    ]
    pg.mark(5, 17)
    prose = prose_section('自身演奏能力', pg.text(19, 23))
    pg.mark(18, 23)
    atts = [
        {'name': pg.b(24), 'relation': '道具，裝置', 'text': pg.text(25, 29)},
        {'name': pg.b(30), 'relation': '道具，裝置', 'text': pg.text(31, 37)},
    ]
    pg.mark(24, 37)
    return pg, doc('jiyi_BGM', 'BGM', 'BGM', must_strip(pg.b(2), '本質'), None,
                   'C+2000', '', [levels_section([row]), feature_section(feats), prose,
                                  attachments_section('BGM道具', atts)])


# ---- 一次性能力合集 --------------------------------------------------------
ONE_SHOT = [
    # name, body_texts, price, prereq, note
    ('大郎，該喫藥了', None, None, None, None),
    ('現實拆分法', None, None, None, None),
    ('JOJO 立', None, None, None, None),
    ('先進先攻學', None, None, None, None),
    ('對擒抱防身術', None, None, None, None),
    ('滿嘴騷話', None, None, None, None),
    ('武技·即刻反射', None, None, None, None),
    ('地精科學', None, None, None, None),
    ('斷子絕孫踢 / 金剛撩陰腿', None, None, None, None),
    ('斷電拳', None, None, None, None),
    ('能量爆發術', None, None, None, None),
    ('氣氛破壞者', 'SPECIAL', None, None, None),
    ('光暈推進（ Holo Dash ）', None, None, None, None),
    ('身心相印', None, None, None, None),
    ('你並不勇敢，人類才勇敢！', 'SPECIAL', None, None, None),
    ('Hero，參上！', None, None, None, None),
    ('自我封印術', None, None, None, None),
    ('五毒教右使/魔術師的右手', None, None, None, None),
    ('魂匣', None, None, None, None),
    ('通權達變/鐵杵成針', None, None, None, None),
    ('竅積功', None, None, None, None),
    ('“你的良心不會痛嗎？”', None, None, None, None),
    ('月衣', None, 'C', None, None),
    ('死神的約定', None, 'C+2000', None, None),
    ('新恐變化', None, 'C+3000', None, None),
    ('噬文者', None, '1000 分', None, None),
    ('預言夢', None, None, None, None),
    ('貞潔誓言', None, 'D+300', None, None),
    ('浮游移動', None, 'DD+1000', None, None),
    ('切嗣道', None, 'C+2500', '美德『正義』', None),
    ('心靈防禦術', None, None, None, None),
    ('「鬼醫」', None, 'D+500', None, None),
    ('不完全變身術', None, 'CC+2000', None, None),
    ('蓄力衝擊', None, 'DD+1000', None, None),
    ('能量共鳴', None, 'B+3000', None, None),
    ('自爆', None, 'Ｄ＋１０００', None, '（限定輪迴者自身購買，造物購買不起作用）'),
    ('召喚黑子', None, 'D+500', None, None),
    ('第二法·平行世界干涉·主神特別版', None, 'SSS+40000', None, None),
]


def build_一次性能力合集():
    pg = Page('一次性能力合集')
    blocks = pg.blocks

    def blk_range(a, b):
        return [blocks[i - 1] for i in range(a, b + 1)]

    texts = []
    # (name, texts, price, prereq, note)
    texts.append((ONE_SHOT[0][0], blk_range(2, 13), None, None, None))
    texts.append((ONE_SHOT[1][0], blk_range(15, 24), None, None, None))
    texts.append((ONE_SHOT[2][0], blk_range(26, 35), None, None, None))
    texts.append((ONE_SHOT[3][0], blk_range(37, 48), None, None, None))
    texts.append((ONE_SHOT[4][0], blk_range(50, 60), None, None, None))
    texts.append((ONE_SHOT[5][0], blk_range(62, 71), None, None, None))
    texts.append((ONE_SHOT[6][0], blk_range(73, 81), None, None, None))
    texts.append((ONE_SHOT[7][0], blk_range(83, 96), None, None, None))
    texts.append((ONE_SHOT[8][0], blk_range(98, 109), None, None, None))
    texts.append((ONE_SHOT[9][0], blk_range(111, 121), None, None, None))
    texts.append((ONE_SHOT[10][0], blk_range(123, 129), None, None, None))
    texts.append((ONE_SHOT[11][0], pg.lines(130)[1:] + blk_range(131, 133), None, None, None))
    texts.append((ONE_SHOT[12][0], blk_range(135, 141), None, None, None))
    texts.append((ONE_SHOT[13][0], blk_range(143, 150), None, None, None))
    texts.append((ONE_SHOT[14][0], pg.lines(151)[1:] + blk_range(152, 163), None, None, None))
    texts.append((ONE_SHOT[15][0], blk_range(165, 174), None, None, None))
    texts.append((ONE_SHOT[16][0], blk_range(176, 181), None, None, None))
    texts.append((ONE_SHOT[17][0], blk_range(183, 198), None, None, None))
    texts.append((ONE_SHOT[18][0], blk_range(200, 215), None, None, None))
    texts.append((ONE_SHOT[19][0], blk_range(217, 230), None, None, None))
    texts.append((ONE_SHOT[20][0], blk_range(232, 243), None, None, None))
    texts.append((ONE_SHOT[21][0], blk_range(245, 249), None, None, None))
    texts.append((ONE_SHOT[22][0], blk_range(251, 267), 'C', None, None))
    texts.append((ONE_SHOT[23][0], blk_range(269, 276), 'C+2000', None, None))
    texts.append((ONE_SHOT[24][0], blk_range(279, 298), 'C+3000', None, None))
    texts.append((ONE_SHOT[25][0], blk_range(301, 302), '1000 分', None, None))
    texts.append((ONE_SHOT[26][0], blk_range(304, 307), None, None, None))
    texts.append((ONE_SHOT[27][0], blk_range(309, 312), 'D+300', None, None))
    texts.append((ONE_SHOT[28][0], blk_range(314, 315), 'DD+1000', None, None))
    texts.append((ONE_SHOT[29][0], blk_range(317, 338), 'C+2500', '美德『正義』', None))
    texts.append((ONE_SHOT[30][0], blk_range(340, 344), None, None, None))
    texts.append((ONE_SHOT[31][0], blk_range(346, 349), 'D+500', None, None))
    texts.append((ONE_SHOT[32][0], blk_range(351, 359), 'CC+2000', None, None))
    texts.append((ONE_SHOT[33][0], blk_range(361, 365), 'DD+1000', None, None))
    texts.append((ONE_SHOT[34][0], blk_range(367, 370), 'B+3000', None, None))
    texts.append((ONE_SHOT[35][0], [blocks[370], blocks[371]] + blk_range(374, 376), 'Ｄ＋１０００', None,
                  '（限定輪迴者自身購買，造物購買不起作用）'))
    texts.append((ONE_SHOT[36][0], blk_range(378, 388), 'D+500', None, None))
    texts.append((ONE_SHOT[37][0], blk_range(391, 397), 'SSS+40000', None, None))

    items = []
    for name, body_texts, price, prereq, note in texts:
        body = parse_body(body_texts, keep_essence=True, price=price, prereq=prereq)
        items.append(skill_from_body(name, price, body, note=note))
    pg.mark(1, len(pg.blocks))
    return pg, doc('jiyi_一次性能力合集', '一次性能力合集', '一次性能力合集', None, None, None, '',
                   [skills_section('一次性能力合集', items)])


# ---- 丹特麗安的書架 --------------------------------------------------------
def build_丹特麗安的書架():
    pg = Page('丹特麗安的書架')
    pg.mark(1)
    intro = prose_section('丹特麗安的書架', pg.text(2, 7))
    pg.mark(2, 7)
    rows = []
    for h, lp, a, b in ((8, 'D+1000', 9, 25), (26, 'C+1000', 27, 33), (34, 'B+2000', 35, 43)):
        lv = infer_level(lp)
        rows.append({'level': lv, 'label': lp, 'price': lp, 'pool': None, 'trees': [],
                     'traits': [], 'special': None, 'text': pg.text(a, b)})
        pg.mark(h, b)
    rules = prose_section('幻書撰寫', pg.text(44, 56))
    pg.mark(44, 56)
    books = []
    for name, a, b in (('《刻印之書》', 58, 69), ('《能開啓通往異世界之門》', 71, 83),
                       ('《神的雷槌》', 85, 95)):
        body = parse_body([pg.b(i) for i in range(a, b + 1)])
        books.append(skill_from_body(name, body['price'], body))
        pg.mark(a - 1, b)
    staff_body = parse_body([pg.b(i) for i in range(97, 105)], price='C+2000')
    staff = skill_from_body('史爾特的災厄之杖', 'C+2000', staff_body)
    pg.mark(96, 104)
    return pg, doc('jiyi_丹特麗安的書架', '丹特麗安的書架', '丹特麗安的書架', None, None, None, '',
                   [intro, levels_section(rows), rules, skills_section('幻書', books),
                    skills_section('附屬物品', [staff])])


# ---- 六法聚合法 ------------------------------------------------------------
def build_六法聚合法():
    pg = Page('六法聚合法')
    pg.mark(1)
    prereq = must_strip(pg.b(2), '前提')
    summary = must_strip(pg.b(3), '描述')
    body = parse_body([pg.b(i) for i in range(5, 14)], price='C+1000')
    it = skill_from_body('六法聚合', 'C+1000', body)
    pg.mark(1, 13)
    return pg, doc('jiyi_六法聚合法', '六法聚合法', '六法聚合法', None, prereq, 'C+1000',
                   summary, [skills_section('六法聚合法', [it])])


# ---- 冥星紋身 --------------------------------------------------------------
def build_冥星紋身():
    pg = Page('冥星紋身')
    pg.mark(1)
    intro = prose_section('冥星紋身', pg.text(2, 4))
    pg.mark(2, 4)
    items = []
    for name, a, b, price in (('千眼君王', 6, 10, 'C ＋ 1400'), ('九翼龍', 12, 16, 'DD ＋ 1000'),
                              ('十臂聖子', 18, 22, 'D ＋ 400')):
        items.append(skill(name, price, level=infer_level(price), text=pg.text(a, b)))
        pg.mark(a - 1, b)
    return pg, doc('jiyi_冥星紋身', '冥星紋身', '冥星紋身', None, None, None, '',
                   [intro, skills_section('冥星紋身', items)])


# ---- 剛達爾夫之契 ----------------------------------------------------------
def build_剛達爾夫之契():
    pg = Page('剛達爾夫之契')
    pg.mark(1)
    essence = must_strip(pg.b(2), '本質')
    once = must_strip(pg.b(3), '價格')
    body = parse_body([pg.b(i) for i in range(4, 18)], price=once)
    it = skill_from_body('剛達爾夫之契', once, body)
    pg.mark(1, 17)
    return pg, doc('jiyi_剛達爾夫之契', '剛達爾夫之契', '剛達爾夫之契', essence, None, once, '',
                   [skills_section('剛達爾夫之契', [it])])


# ---- 升格之路 --------------------------------------------------------------
def build_升格之路():
    pg = Page('升格之路')
    once = 'C+2000'
    intro = prose_section('升格之路', pg.b(2))
    items = []
    for name, a, b in (('升格之路 - 殺戮', 4, 9), ('升格之路 - 頌威', 11, 15)):
        items.append(skill(name, once, level='C', text=pg.text(a, b)))
    pg.mark(1, 15)
    return pg, doc('jiyi_升格之路', '升格之路', '升格之路', None, None, once, '',
                   [intro, skills_section('升格之路', items)])


# ---- 只爲你一人的世界 ------------------------------------------------------
def build_只爲你一人的世界():
    pg = Page('只爲你一人的世界')
    once = 'B+3000'
    main = skill('只爲你一人的世界', once, level='B', text=pg.text(2, 25))
    extra = skill('最後和最堅固的牆', None, level='S', text=pg.text(27, 28))
    pg.mark(1, 28)
    return pg, doc('jiyi_只爲你一人的世界', '只爲你一人的世界', '只爲你一人的世界', None, None, once,
                   '', [skills_section('只爲你一人的世界', [main, extra])])


# ---- 基礎技藝 --------------------------------------------------------------
def build_基礎技藝():
    pg = Page('基礎技藝')
    prose = prose_section('兼容性規則', pg.text(2, 5))
    pg.mark(1, 5)
    groups = [
        ('應對技', 6, [('瀕死能量恢復', 'D+3000', 8, 9), ('自動再生', 'D+500', 11, 12),
                      ('瀕死立即行動', 'C+2000', 14, 15), ('能量轉換', 'CC+2400', 17, 18)]),
        ('支援技', 19, [('消耗能量半減', 'B+2400', 21, 23), ('高速神言', 'A+6000', 25, 26)]),
        ('移動技', 27, [('短程瞬移', 'A+8000', 29, 32), ('能量恢復移動', 'C+1000', 34, 35)]),
    ]
    secs = [prose]
    for title, head, specs in groups:
        items = [skill(name, price, level=infer_level(price), text=pg.text(a, b))
                 for name, price, a, b in specs]
        first = specs[0][2] - 1
        last = specs[-1][3]
        pg.mark(head, last)
        secs.append(skills_section(title, items))
    return pg, doc('jiyi_基礎技藝', '基礎技藝', '基礎技藝', None, None, None, '', secs)


# ---- 多重腦域分割 ----------------------------------------------------------
def build_多重腦域分割():
    pg = Page('多重腦域分割')
    specs = [
        ('多重腦域分割', '500 分', 2, 4),
        ('思考並列演算', 'D+1000 分', 6, 7),
        ('意識完全解析', 'C+2000 分', 9, 10),
        ('自我絕對控制', 'B+4000 分', 12, 13),
    ]
    items = []
    for name, price, a, b in specs:
        body = parse_body([pg.b(i) for i in range(a, b + 1)], price=price)
        items.append(skill_from_body(name, price, body))
    pg.mark(1, 13)
    return pg, doc('jiyi_多重腦域分割', '多重腦域分割', '多重腦域分割', None, None, None, '',
                   [skills_section('多重腦域分割', items)])


# ---- 夢境與現實的詛咒 ------------------------------------------------------
def build_夢境與現實的詛咒():
    pg = Page('夢境與現實的詛咒')
    once = 'C+1000'
    body = parse_body([pg.b(2), pg.b(4)] + [pg.b(i) for i in range(5, 27)], price=once)
    prereq = body['prereq']
    body['prereq'] = None
    it = skill_from_body('夢境與現實的詛咒', once, body)
    pg.mark(1, 26)
    return pg, doc('jiyi_夢境與現實的詛咒', '夢境與現實的詛咒', '夢境與現實的詛咒', None, prereq,
                   once, '', [skills_section('夢境與現實的詛咒', [it])])


# ---- 心象世界 --------------------------------------------------------------
def build_心象世界():
    pg = Page('心象世界')
    essence = must_strip(pg.b(2), '本質')
    prereq = must_strip(pg.b(4), '前提需求')
    intro = prose_section('心象世界', pg.b(3))
    items = []
    for name, a, b in (('催眠之境', 6, 10), ('能量幻形', 12, 16), ('侵蝕現世', 18, 41),
                       ('固有結界', 43, 58)):
        body = parse_body([pg.b(i) for i in range(a, b + 1)])
        items.append(skill_from_body(name, body['price'], body))
    pg.mark(1, 58)
    return pg, doc('jiyi_心象世界', '心象世界', '心象世界', essence, prereq, None, '',
                   [intro, skills_section('心象世界', items)])


# ---- 我要這智力有何用！ ----------------------------------------------------
def build_我要這智力有何用():
    pg = Page('我要這智力有何用！')
    essence = must_strip(pg.b(2), '本質')
    once = must_strip(pg.b(3), '價格')
    summary = must_strip(pg.b(10), '描述')
    body = parse_body([pg.b(i) for i in range(4, 10)] + [pg.b(11), pg.b(12)], price=once)
    it = skill_from_body('我要這智力有何用！', once, body)
    pg.mark(1, 12)
    return pg, doc('jiyi_我要這智力有何用！', '我要這智力有何用！', '我要這智力有何用！',
                   essence, None, once, summary, [skills_section('我要這智力有何用！', [it])])


# ---- 換裝空間 --------------------------------------------------------------
def build_換裝空間():
    pg = Page('換裝空間')
    once = 'C+1500'
    main = skill('換裝空間', once, level='C', text=pg.text(2, 13))
    sub = skill('小矮人僕役', 'DD+1000', level=infer_level('DD+1000'), text=pg.text(15, 16))
    pg.mark(1, 16)
    return pg, doc('jiyi_換裝空間', '換裝空間', '換裝空間', None, None, once, '',
                   [skills_section('換裝空間', [main, sub])])


# ---- 獻祭 ------------------------------------------------------------------
def build_獻祭():
    pg = Page('獻祭')
    once = 'D+1000'
    text = join([pg.b(2), strip_if(pg.b(4), '獻祭')] + [pg.b(i) for i in range(5, 20)])
    it = skill('獻祭', once, level='D', text=text)
    pg.mark(1, 19)
    return pg, doc('jiyi_獻祭', '獻祭', '獻祭', None, None, once, '', [skills_section('獻祭', [it])])


# ---- 生命強化 --------------------------------------------------------------
def build_生命強化():
    pg = Page('生命強化')
    specs = [
        ('初級生命強化', 'Ｄ＋５００', 1, 2, None),
        ('次級生命強化', 'Ｃ＋１０００', 3, 5, '初級生命強化'),
        ('中級生命強化', 'Ｂ＋２０００', 6, 8, '次級生命強化'),
        ('高級生命強化', 'Ａ＋４０００', 9, 11, '中級生命強化'),
    ]
    items = []
    for name, price, head, body_n, prereq in specs:
        items.append(skill(name, price, level=infer_level(price), prerequisite=prereq,
                           text=pg.b(body_n)))
        pg.mark(head, body_n)
    return pg, doc('jiyi_生命強化', '生命強化', '生命強化', None, None, None, '',
                   [skills_section('生命強化', items)])


# ---- 能量池強化 ------------------------------------------------------------
def build_能量池強化():
    pg = Page('能量池強化')
    intro = prose_section('能量池強化', pg.text(1, 2))
    specs = [
        ('基礎能量強化', 'Ｄ＋５００', 3, 4),
        ('次級能量強化', 'Ｃ＋１０００', 5, 6),
        ('中級能量強化', 'Ｂ＋２０００', 7, 8),
        ('高級能量強化', 'Ａ＋４０００', 9, 10),
    ]
    items = []
    for name, price, head, body_n in specs:
        items.append(skill(name, price, level=infer_level(price), text=pg.b(body_n)))
        pg.mark(head, body_n)
    pg.mark(1, 2)
    return pg, doc('jiyi_能量池強化', '能量池強化', '能量池強化', None, None, None, '',
                   [intro, skills_section('能量池強化', items)])


# ---- 萬智牌關鍵詞能力組 ----------------------------------------------------
def build_萬智牌關鍵詞能力組():
    pg = Page('萬智牌關鍵詞能力組')
    essence = must_strip(pg.b(2), '本質')
    summary = must_strip(pg.b(3), '描述')
    rule = prose_section('特殊', must_strip(pg.b(4), '特殊'))
    pg.mark(1, 4)
    groups = [
        ('暗碼', 5, 11), ('變身', 12, 17), ('不息', 18, 23), ('超載', 24, 25),
        ('打包', 26, 30), ('覆誦', 31, 35), ('警戒', 36, 41), ('歷傳', 42, 53),
        ('連擊', 54, 58), ('敏捷', 59, 63), ('敲詐', 64, 68), ('閃現', 69, 74),
        ('忍術', 75, 79), ('替身甲', 80, 86), ('武士道', 87, 91), ('渲色', 92, 96),
        ('戰嚎', 97, 101),
    ]
    items = []
    for name, h, end in groups:
        if name == '超載':
            # p24 把名稱/價格/動作/效果用 <br> 併在同一段；效果內的射程/目標/範圍是
            # 被附結能力的變更項目，不是本關鍵詞的 meta，故整段效果原樣保留。
            ls = pg.lines(24)
            assert ls[0] == '超載', ls[0]
            eff_first = ' '.join([strip_if(ls[3], '效果')] + ls[4:])
            items.append(skill('超載', must_strip(ls[1], '價格'), level='D',
                               action=must_strip(ls[2], '動作'),
                               effect=join([eff_first, pg.b(25)])))
        else:
            body = parse_body([pg.b(i) for i in range(h + 1, end + 1)])
            items.append(skill_from_body(name, body['price'], body))
        pg.mark(h, end)
    return pg, doc('jiyi_萬智牌關鍵詞能力組', '萬智牌關鍵詞能力組', '萬智牌關鍵詞能力組', essence,
                   None, None, summary, [rule, skills_section('萬智牌關鍵詞能力組', items)])


BUILDERS = [
    ('jiyi_BGM', build_BGM),
    ('jiyi_一次性能力合集', build_一次性能力合集),
    ('jiyi_丹特麗安的書架', build_丹特麗安的書架),
    ('jiyi_六法聚合法', build_六法聚合法),
    ('jiyi_冥星紋身', build_冥星紋身),
    ('jiyi_剛達爾夫之契', build_剛達爾夫之契),
    ('jiyi_升格之路', build_升格之路),
    ('jiyi_只爲你一人的世界', build_只爲你一人的世界),
    ('jiyi_基礎技藝', build_基礎技藝),
    ('jiyi_多重腦域分割', build_多重腦域分割),
    ('jiyi_夢境與現實的詛咒', build_夢境與現實的詛咒),
    ('jiyi_心象世界', build_心象世界),
    ('jiyi_我要這智力有何用！', build_我要這智力有何用),
    ('jiyi_換裝空間', build_換裝空間),
    ('jiyi_獻祭', build_獻祭),
    ('jiyi_生命強化', build_生命強化),
    ('jiyi_能量池強化', build_能量池強化),
    ('jiyi_萬智牌關鍵詞能力組', build_萬智牌關鍵詞能力組),
]

BAD_RE = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG')
SKIP_PATHS = {'id', 'schema', 'source', 'type', 'name'}


def audit(data, pg):
    # trait ↔ feature 同名同級同 rank orphan 0
    feats = [f for s in data['sections'] if s['kind'] == 'features' for f in s['items']]
    fmap = {}
    for f in feats:
        key = (f.get('level'), f['name'])
        assert key not in fmap, ('duplicate feature', data['id'], key)
        fmap[key] = f
    seen = set()
    for sec in data['sections']:
        if sec['kind'] != 'levels':
            continue
        for r in sec['rows']:
            for t in r['traits']:
                key = (r['level'], t['name'])
                assert key in fmap, ('orphan trait', data['id'], key)
                assert fmap[key]['rank'] == t['rank'], ('rank mismatch', data['id'], key)
                seen.add(key)
    extra = set(fmap) - seen
    assert not extra, ('orphan feature', data['id'], extra)

    src = pg.blocks

    def check_str(v, path):
        if not isinstance(v, str):
            return
        if path in SKIP_PATHS or path.endswith(('.title', '.kind', '.level', '.branch', '.relation')):
            return
        if path.endswith('.rank') and v == '無':
            return
        m = BAD_RE.search(v)
        assert not m, ('regex hit', data['id'], path, m.group(0), v[:120])
        for part in v.split('\n\n'):
            part = part.strip()
            if not part:
                continue
            assert any(part in blk for blk in src), (
                'not source substring', data['id'], path, part[:120])

    def walk(v, path=''):
        if isinstance(v, str):
            check_str(v, path)
        elif isinstance(v, dict):
            for k, x in v.items():
                walk(x, path + '.' + k if path else k)
        elif isinstance(v, list):
            for i, x in enumerate(v):
                walk(x, path + f'[{i}]')

    walk(data)
    assert data['notes'] == []
    assert not pg.strays, (data['id'], 'has strays', pg.strays[:3])
    pg.assert_covered()


def stats_of(data):
    c = {'levels': 0, 'features': 0, 'skills': 0, 'attachments': 0, 'prose': 0}
    for s in data['sections']:
        k = s['kind']
        if k == 'levels':
            c['levels'] += len(s['rows'])
        elif k in ('features', 'skills', 'attachments'):
            c[k] += len(s['items'])
        elif k == 'prose':
            c['prose'] += 1
    return c


def dump_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


def main():
    results = []
    for pid, fn in BUILDERS:
        pg, data = fn()
        assert data['id'] == pid, (data['id'], pid)
        audit(data, pg)
        out = os.path.join(OUT_DIR, pid + '.json')
        dump_json(out, data)
        st = stats_of(data)
        rec = {'id': pid, 'blocks': len(pg.blocks), 'strays': len(pg.strays), **st,
               'summary': len(data['summary'] or ''), 'sections': len(data['sections']),
               'essence': data['essence'], 'oncePrice': data['oncePrice']}
        results.append(rec)
        print('built', pid, rec)
    print('TOTAL', len(results))


if __name__ == '__main__':
    main()
