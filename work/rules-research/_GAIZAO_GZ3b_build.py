# -*- coding: utf-8 -*-
"""GZ3b：契約者（引力操控、漢堡哥、瑪基、貓叔、總綱）＋蟲族改造（基礎基因、雷獸、蟲王）
→ data/gaizao/<id>.json。玩家文字一律取自原文 blocks（build.rule_digest.parse_blocks）。"""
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
REPORT_DIR = os.path.join(ROOT, 'work', 'rules-research')

_cache = {}


def clean(t):
    return re.sub(r'[ \t]*[\r\n]+[ \t]*', ' ', t).strip()


def blocks(rel):
    if rel not in _cache:
        _cache[rel] = [clean(t) for _, _, t in R.parse_blocks(BASE + rel)]
    return _cache[rel]


def strip_label(text, label):
    pat = r'^\s*' + re.escape(label) + r'\s*[：:；;]\s*'
    out = re.sub(pat, '', text, count=1)
    assert out != text, (label, text[:100])
    return out


def parse_traits(s):
    out = []
    for raw in re.split(r'[、，\s]+', s.strip()):
        raw = raw.strip().rstrip('。').strip()
        if not raw:
            continue
        m = re.match(r'^(.+?)[（(]([^（）()]+)[）)]$', raw)
        if m:
            out.append({'name': m.group(1).strip(), 'rank': m.group(2).strip()})
        else:
            out.append({'name': raw, 'rank': '無'})
    return out


def infer_level(price):
    m = re.match(r'^([DCBAS])\+', price)
    return m.group(1) if m else None


class Doc:
    def __init__(self, rel, id_, name):
        self.rel = rel
        self.b = blocks(rel)
        self.used = set()
        self.id = id_
        self.name = name
        self.source = BASE + rel

    def take(self, i, label=None):
        self.used.add(i)
        t = self.b[i - 1]
        if label is not None:
            t = strip_label(t, label)
        return t

    def txt(self, *parts):
        out = []
        for p in parts:
            if p is None:
                continue
            i, lab = p if isinstance(p, tuple) else (p, None)
            t = self.take(i, lab)
            if t.strip():
                out.append(t)
        return '\n\n'.join(out)

    def coverage(self):
        return sorted(set(range(1, len(self.b) + 1)) - self.used)

    def doc(self, essence, prerequisite, once_price, summary, sections):
        return {
            'schema': 'uhtrpg-resource/1',
            'id': self.id,
            'type': '改造',
            'name': self.name,
            'source': self.source,
            'essence': essence,
            'prerequisite': prerequisite,
            'oncePrice': once_price,
            'summary': summary,
            'sections': sections,
            'notes': [],
        }


# ---------------------------------------------------------------------------
# 通用：改造目錄頁（每條改造一個自訂 level 名，避免同級同名 trait 衝突）
# ---------------------------------------------------------------------------
def catalog(D, entries):
    rows, feats = [], []
    for e in entries:
        nm = re.sub(r'^=+\s*', '', D.take(e['head'])).strip()
        price = D.take(e['price'], '價格')
        traits = []
        if e.get('traits'):
            traits += parse_traits(D.take(e['traits'][0], '特性'))
            for i in e['traits'][1:]:
                traits += parse_traits(D.take(i, '特性'))
        for i in e.get('extra_trait_lines', ()):
            extra = parse_traits(D.take(i, '特性'))
            have = {(t['name'], t['rank']) for t in traits}
            assert all((t['name'], t['rank']) in have for t in extra), (nm, extra)
        for i in e.get('embedded_traits', ()):
            s = D.take(i)
            k = s.index('特性：')
            traits += parse_traits(s[k + len('特性：'):])
        seen, tt = set(), []
        for t in traits:
            key = (t['name'], t['rank'])
            if key in seen:
                continue
            seen.add(key)
            tt.append(t)
        traits = tt
        attr_raw = D.take(e['attr'], '屬性') if e.get('attr') else None
        pre_raw = D.take(e['pre']) if e.get('pre') else None
        part_raw = D.take(e['part']) if e.get('part') else None
        desc_text = None
        if e.get('desc'):
            idxs = e['desc']
            parts = [D.take(idxs[0], '描述')] + [D.take(i) for i in idxs[1:]]
            desc_text = '\n\n'.join(p for p in parts if p.strip())
        special = None
        if e.get('special'):
            v = D.take(e['special'], '特殊')
            special = None if v == '無' else v
        trees = []
        if e.get('trees'):
            v = D.take(e['trees'], '技能樹')
            trees = [] if v == '無' else [v]
        tp = [p for p in (pre_raw, part_raw, desc_text) if p]
        row = {'level': nm, 'label': nm, 'price': price, 'pool': None, 'trees': trees,
               'traits': traits, 'special': special,
               'text': ('\n\n'.join(tp) if tp else None)}
        if attr_raw is not None:
            row['attributes'] = attr_raw
        rows.append(row)

        rank_of = {t['name']: t['rank'] for t in traits}
        names = []
        for fname, parts in e['details']:
            feats.append({'name': fname, 'level': nm, 'rank': rank_of[fname], 'text': D.txt(*parts)})
            names.append(fname)
        for sname in e.get('std', []):
            assert attr_raw is not None, (nm, sname)
            feats.append({'name': sname, 'level': nm, 'rank': rank_of[sname], 'text': D.take(e['attr'])})
            names.append(sname)
        assert sorted(names) == sorted(t['name'] for t in traits), (nm, names, traits)
    return rows, feats


# ---------------------------------------------------------------------------
# 1. 引力操控
# ---------------------------------------------------------------------------
def build_yinli():
    D = Doc('特異本質改造/契約者/引力操控', 'gaizao_引力操控', '引力操控')
    assert len(D.b) == 36
    D.take(1)
    rowD = {'level': 'D', 'label': D.take(3).rstrip('：:')}
    rowD.update({'price': D.take(4, '價格'), 'pool': None, 'trees': [],
                 'traits': parse_traits(D.take(6, '特性')),
                 'special': D.take(8, '特殊'), 'text': None,
                 'attributes': D.take(5, '屬性')})
    assert D.take(7, '技能樹') == '無'
    rowC = {'level': 'C', 'label': D.take(14).rstrip('：:')}
    rowC.update({'price': D.take(15, '價格'), 'pool': None, 'trees': [],
                 'traits': parse_traits(D.take(17, '特性')),
                 'special': D.take(19, '特殊'), 'text': None,
                 'attributes': D.take(16, '屬性')})
    assert D.take(18, '技能樹') == '無'
    rowB = {'level': 'B', 'label': D.take(26).rstrip('：:')}
    rowB.update({'price': D.take(27, '價格'), 'pool': None, 'trees': [],
                 'traits': parse_traits(D.take(30, '特性')),
                 'special': D.take(31, '特殊'), 'text': None,
                 'attributes': D.take(28, '屬性')})
    assert D.take(29, '技能樹') == '無'
    rows = [rowD, rowC, rowB]
    rd = {r['level']: {t['name']: t['rank'] for t in r['traits']} for r in rows}
    feats = [
        {'name': '重力操控', 'level': 'D', 'rank': rd['D']['重力操控'],
         'text': D.txt((9, '重力操控'), 10, 11, 12, 13)},
        {'name': '重力操控', 'level': 'C', 'rank': rd['C']['重力操控'],
         'text': D.txt((20, '重力操控'), 21, 22, 23, 24)},
        {'name': '神羅天徵', 'level': 'C', 'rank': rd['C']['神羅天徵'],
         'text': D.txt((25, '神羅天徵'))},
        {'name': '重力操控', 'level': 'B', 'rank': rd['B']['重力操控'],
         'text': D.txt((32, '重力操控'), 33, 34, 35)},
        {'name': '超強引力控制', 'level': 'B', 'rank': rd['B']['超強引力控制'],
         'text': D.txt((36, '超強引力控制'))},
    ]
    sections = [
        {'kind': 'levels', 'title': '主體等級', 'rows': rows},
        {'kind': 'features', 'title': '特性詳述', 'items': feats},
        {'kind': 'prose', 'title': '標準代價', 'text': D.take(2, '標準代價')},
    ]
    return D.doc(None, None, None, '', sections), D


# ---------------------------------------------------------------------------
# 2. 漢堡哥
# ---------------------------------------------------------------------------
def build_hanbaoge():
    D = Doc('特異本質改造/契約者/漢堡哥', 'gaizao_漢堡哥', '漢堡哥')
    assert len(D.b) == 10
    D.take(1)
    cost = D.take(2, '代價')
    price = D.take(3, '價格')
    traits = parse_traits(D.take(5, '特性'))
    assert D.take(6, '技能樹') == '無'
    row = {'level': '一次性', 'label': '一次性改造', 'price': price, 'pool': None, 'trees': [],
           'traits': traits, 'special': D.txt((7, '特殊'), (8, '特殊')), 'text': None,
           'attributes': D.take(4, '屬性')}
    feats = [{'name': traits[0]['name'], 'level': '一次性', 'rank': traits[0]['rank'],
              'text': D.txt((9, traits[0]['name']), 10)}]
    sections = [
        {'kind': 'levels', 'title': '一次性', 'rows': [row]},
        {'kind': 'features', 'title': '特性詳述', 'items': feats},
        {'kind': 'prose', 'title': '代價', 'text': cost},
    ]
    return D.doc(None, None, price, '', sections), D


# ---------------------------------------------------------------------------
# 3. 瑪基
# ---------------------------------------------------------------------------
def build_maji():
    D = Doc('特異本質改造/契約者/瑪基', 'gaizao_瑪基', '瑪基')
    assert len(D.b) == 16
    D.take(1)
    cost = D.take(2, '標準代價')
    price = D.take(3, '價格')
    traits = parse_traits(D.take(5, '特性'))
    row = {'level': '一次性', 'label': '一次性改造', 'price': price, 'pool': None, 'trees': [],
           'traits': traits, 'special': D.take(6, '特殊'), 'text': None,
           'attributes': D.take(4, '屬性')}
    rd = {t['name']: t['rank'] for t in traits}
    # 原文特性行「零距離引爆」vs 詳述標題「零距離內爆」：feature 名依 trait，文字去詳述標題前綴照錄。
    feats = [
        {'name': '接觸爆炸', 'level': '一次性', 'rank': rd['接觸爆炸'],
         'text': D.txt((7, '接觸爆炸'), 8, 9)},
        {'name': '零距離引爆', 'level': '一次性', 'rank': rd['零距離引爆'],
         'text': D.txt((10, '零距離內爆'))},
        {'name': '修煉', 'level': '一次性', 'rank': rd['修煉'],
         'text': D.txt((11, '修煉'), 12, 13, 14, 15, 16)},
    ]
    sections = [
        {'kind': 'levels', 'title': '一次性', 'rows': [row]},
        {'kind': 'features', 'title': '特性詳述', 'items': feats},
        {'kind': 'prose', 'title': '標準代價', 'text': cost},
    ]
    return D.doc(None, None, price, '', sections), D


# ---------------------------------------------------------------------------
# 4. 貓叔
# ---------------------------------------------------------------------------
def build_maoshu():
    D = Doc('特異本質改造/契約者/貓叔', 'gaizao_貓叔', '貓叔')
    assert len(D.b) == 30
    D.take(1)
    cost = D.take(2, '代價')
    price = D.take(3, '價格')
    traits = parse_traits(D.take(5, '特性'))
    tree_row = D.take(6, '技能樹')
    tree = tree_row.replace('開啓', '', 1).strip()
    assert tree == '貓叔技能樹', tree_row
    row = {'level': '一次性', 'label': '一次性改造', 'price': price, 'pool': None,
           'trees': [tree_row], 'traits': traits, 'special': D.take(7, '特殊'),
           'text': None, 'attributes': D.take(4, '屬性')}
    rd = {t['name']: t['rank'] for t in traits}
    feats = [
        {'name': '身體轉換', 'level': '一次性', 'rank': rd['身體轉換'],
         'text': D.txt((8, '身體轉換'), 9, 10, 11, 12, 14, 15)},
        {'name': '失去基因鎖', 'level': '一次性', 'rank': rd['失去基因鎖'],
         'text': D.txt(13)},
    ]
    tree_title = D.take(16).rstrip('：:')

    def skill(name_i, price_i, text_nums, effect_parts):
        price_s = D.take(price_i, '價格')
        return {
            'name': D.take(name_i),
            'level': infer_level(price_s),
            'price': price_s,
            'branch': tree_title,
            'prerequisite': None,
            'action': None, 'cost': None, 'range': None, 'area': None,
            'target': None, 'duration': None,
            'text': D.txt(*text_nums),
            'effect': D.txt(*effect_parts),
            'note': None,
        }
    skills = [
        skill(17, 18, [(19, None)], [(20, '技能保存')]),
        skill(21, 22, [(23, None), (24, '描述')],
              [(25, '技能記憶'), (26, None)]),
        skill(27, 28, [(29, None)], [(30, '保存記憶')]),
    ]
    sections = [
        {'kind': 'levels', 'title': '一次性', 'rows': [row]},
        {'kind': 'features', 'title': '特性詳述', 'items': feats},
        {'kind': 'skills', 'title': tree_title, 'items': skills},
        {'kind': 'prose', 'title': '代價', 'text': cost},
    ]
    return D.doc(None, None, price, '', sections), D


# ---------------------------------------------------------------------------
# 5. 契約者（總綱）
# ---------------------------------------------------------------------------
def build_qiyuezhe_zonggang():
    D = Doc('特異本質改造/契約者/總綱', 'gaizao_契約者_總綱', '契約者（總綱）')
    assert len(D.b) == 8
    D.take(1)
    essence = D.take(2, '本質')
    summary = D.txt((3, '描述'), 4)
    sections = [
        {'kind': 'prose', 'title': '契約者', 'text': D.txt((5, '契約者'))},
        {'kind': 'prose', 'title': '代價', 'text': D.txt((6, '代價'))},
        {'kind': 'prose', 'title': '無夢者', 'text': D.txt((7, '無夢者'))},
        {'kind': 'prose', 'title': '契約者能力', 'text': D.txt((8, '契約者能力'))},
    ]
    return D.doc(essence, None, None, summary, sections), D


# ---------------------------------------------------------------------------
# 6. 基礎基因（蟲族基因目錄，29 條）
# ---------------------------------------------------------------------------
JICHU_ENTRIES = [
    dict(head=19, price=20, attr=21, part=22, desc=(23,), traits=(24,), special=25,
         details=[('迅足', [(26, '迅足')])], std=['加值類型更改']),
    dict(head=27, price=28, pre=29, traits=(30,), special=31,
         details=[('狂野衝刺', [(32, '狂野衝刺')])], std=[]),
    dict(head=33, price=34, pre=35, attr=36, part=37, desc=(38, 39), traits=(40,), special=41,
         details=[('毒性唾液', [(42, '毒性唾液')])], std=['加值類型改變']),
    dict(head=43, price=44, pre=45, traits=(46,), special=47,
         details=[('腐蝕提升', [(48, '腐蝕提升')]), ('持久作用', [(49, '持久作用')])], std=[]),
    dict(head=50, price=51, pre=52, desc=(53,), traits=(54,), special=55,
         details=[('黏痰', [(56, '黏痰')]), ('腐蝕', [(57, '腐蝕')])], std=[]),
    dict(head=58, price=59, pre=60, traits=(61,), special=62,
         details=[('劇毒', [(63, '劇毒')])], std=[]),
    dict(head=64, price=65, pre=66, part=67, desc=(68,), traits=(69,), special=70,
         details=[('猛毒', [(71, '猛毒')]), ('侵蝕', [(72, '侵蝕')])], std=[]),
    dict(head=73, price=74, pre=75, desc=(76, 77), traits=(78,), special=79,
         details=[('血清', [(80, '血清')])], std=[]),
    dict(head=81, price=82, pre=83, traits=(84,), special=85,
         details=[('毒性蔓延', [(86, '毒性蔓延')]), ('麻痹毒素', [(87, '麻痹毒素')])], std=[]),
    dict(head=88, price=89, pre=90, traits=(91,), special=92,
         details=[('毒性擴散', [(93, '毒性擴散')]), ('痛覺強化', [(94, '痛覺強化')])], std=[]),
    dict(head=95, price=96, pre=97, part=98, desc=(99,), traits=(100,), special=101,
         details=[('刺舌', [(102, '刺舌')]), ('突襲', [(103, '突襲')]),
                  ('協助撕咬', [(104, '協助撕咬')])], std=[]),
    dict(head=105, price=106, attr=107, part=108, traits=(109,), special=110,
         details=[('追蹤', [(111, '追蹤')])], std=['加值類型改變']),
    dict(head=112, price=113, pre=114, attr=115, traits=(116,), special=117,
         details=[('觸鬚', [(118, '觸鬚')])], std=['加值類型改變']),
    dict(head=119, price=120, pre=121, desc=(122,), traits=(123,), special=124,
         details=[('吞噬基因', [(125, '吞噬基因')] + [(i, None) for i in range(126, 139)])], std=[]),
    dict(head=139, price=140, pre=141, attr=142, part=143, traits=(144,), special=145,
         details=[('飛行', [(146, '飛行')])], std=['加值類型改變']),
    dict(head=147, price=148, pre=149, attr=150, part=151, desc=(152,), special=153,
         embedded_traits=(152,),
         details=[('螳螂刀', [(154, '螳螂刀')]), ('天生雙刃', [(155, '天生雙刃')]),
                  ('嗜血本能', [(156, '嗜血本能')])], std=['加值類型改變']),
    dict(head=157, price=158, pre=159, desc=(160,), traits=(161,), special=162,
         details=[('死亡螳螂刀', [(163, '死亡螳螂刀')]), ('反射防禦', [(164, '反射防禦')])], std=[]),
    dict(head=165, price=166, attr=167, part=168, desc=(169,), traits=(170,), special=171,
         details=[('骨刃', [(172, '骨刃')]), ('揮擺防禦', [(173, '揮擺防 御')])],
         std=['加值類型改變']),
    dict(head=174, price=175, attr=176, part=177, traits=(179,), special=180,
         extra_trait_lines=(178,),
         details=[('平衡', [(181, '平衡')]), ('糾纏', [(182, '糾纏')])], std=['加值類型改變']),
    dict(head=183, price=184, attr=185, part=186, desc=(187,), traits=(188,), special=189,
         details=[('鐮刀爪', [(190, '鐮刀爪')])], std=['加值類型改變']),
    dict(head=191, price=192, pre=193, traits=(194,), special=195,
         details=[('潛地', [(196, '潛地')]), ('骨刃', [(197, '骨刃')])], std=[]),
    dict(head=198, price=199, pre=200, desc=(201,), traits=(202,), special=203,
         details=[('蠕蟲', [(204, '蠕蟲')] + [(i, None) for i in range(205, 210)])], std=[]),
    dict(head=210, price=211, pre=212, desc=(213,), traits=(214,), special=215,
         details=[('撕裂蟲', [(216, '撕裂蟲')] + [(i, None) for i in range(217, 220)])], std=[]),
    dict(head=220, price=221, pre=222, desc=(223,), traits=(224,), special=225,
         details=[('神經寄生蟲', [(226, '神經寄生蟲'), (227, None)]),
                  ('洞察', [(228, '洞察')])], std=[]),
    dict(head=229, price=230, attr=231, part=232, traits=(233,), special=234,
         details=[('外骨骼', [(235, '外骨骼')])], std=['加值類型改變']),
    dict(head=236, price=237, pre=238, traits=(239,), special=240,
         details=[('角質', [(241, '角質')]), ('防護', [(242, '防護')])], std=[]),
    dict(head=243, price=244, attr=245, part=246, traits=(247,), special=248,
         details=[('變色', [(249, '變色')]), ('隱祕', [(250, '隱祕')])], std=['加值類型改變']),
    dict(head=251, price=252, pre=253, part=254, desc=(255,), traits=(256,), special=257,
         details=[('激素', [(258, '激素')] + [(i, None) for i in range(259, 265)])], std=[]),
    dict(head=265, price=266, pre=267, desc=(268,), traits=(269,), special=270,
         details=[('碾碎巨鰲', [(271, '碾碎巨鰲')]), ('自由擒抱', [(272, '自由擒抱')]),
                  ('碾壓', [(273, '碾壓')])], std=[]),
]


def build_jichu():
    D = Doc('特異本質改造/蟲族改造/基礎基因', 'gaizao_基礎基因', '基礎基因')
    assert len(D.b) == 273
    D.take(1)
    essence = D.take(2, '本質')
    summary = D.take(3, '描述')
    prose_title = D.take(4).rstrip('：:')
    prose_text = D.txt(*range(5, 19))
    rows, feats = catalog(D, JICHU_ENTRIES)
    sections = [
        {'kind': 'levels', 'title': '改造與強化', 'rows': rows},
        {'kind': 'features', 'title': '特性詳述', 'items': feats},
        {'kind': 'prose', 'title': prose_title, 'text': prose_text},
    ]
    return D.doc(essence, None, None, summary, sections), D


# ---------------------------------------------------------------------------
# 7. 雷獸
# ---------------------------------------------------------------------------
LEISHOU_ENTRIES = [
    dict(head=4, price=5, pre=6, attr=7, part=8, trees=9, traits=(10,), special=11,
         details=[('奔雷', [(12, '奔雷')]), ('震撼', [(13, '震撼')])], std=['加值類型改變']),
    dict(head=14, price=15, pre=16, attr=17, part=18, desc=(19,), trees=20, traits=(21,),
         special=22,
         details=[('狂雷', [(23, '狂雷'), (24, None), (25, None)])], std=['加值類型改變']),
    dict(head=26, price=27, pre=28, attr=29, trees=30, traits=(31,), special=32,
         details=[('裝甲', [(33, '裝甲')])], std=['加值類型改變']),
]


def build_leishou():
    D = Doc('特異本質改造/蟲族改造/雷獸', 'gaizao_雷獸', '雷獸')
    assert len(D.b) == 33
    D.take(1)
    essence = D.take(2, '本質')
    summary = D.take(3)
    rows, feats = catalog(D, LEISHOU_ENTRIES)
    sections = [
        {'kind': 'levels', 'title': '改造與強化', 'rows': rows},
        {'kind': 'features', 'title': '特性詳述', 'items': feats},
    ]
    return D.doc(essence, None, None, summary, sections), D


# ---------------------------------------------------------------------------
# 8. 蟲王
# ---------------------------------------------------------------------------
CHONGWANG_ENTRIES = [
    dict(head=3, price=4, pre=5, attr=6, part=7, trees=8, traits=(9,), special=10,
         details=[('變異軀體', [(11, '變異軀體'), (12, None), (13, None), (14, None), (15, None)])],
         std=['加值類型改變']),
    dict(head=16, price=17, pre=18, attr=19, desc=(20,), trees=22, traits=(21,), special=23,
         details=[('軀體增強', [(24, '軀體增強')])], std=['加值類型改變', '單屬性上限突破']),
    dict(head=25, price=26, pre=27, attr=28, part=29, desc=(30,), trees=31, traits=(32,), special=33,
         details=[('不可抗拒之誘惑', [(34, '不可抗拒之誘惑')]),
                  ('王者之逆鱗', [(35, '王者之逆鱗'), (36, None), (37, None)])],
         std=['加值類型改變', '屬性自由分配']),
    dict(head=38, price=39, pre=40, attr=41, part=42, desc=(43,), traits=(44,), special=45,
         details=[('巢穴指揮官', [(46, '巢穴指揮官')]), ('無法形容的恐怖', [(47, '無法形容的恐怖')])],
         std=['加值類型改變', '屬性自由分配']),
    dict(head=48, price=49, pre=50, attr=51, part=52, trees=53, desc=(54,), traits=(55,), special=56,
         details=[('心靈感應', [(57, '心靈感應')]), ('無盡識海', [(58, '無盡識海')]),
                  ('羣體意識', [(59, '羣體意識'), (60, None), (61, None), (62, None)])],
         std=['加值類型改變']),
]


def build_chongwang():
    D = Doc('特異本質改造/蟲族改造/蟲王', 'gaizao_蟲王', '蟲王')
    assert len(D.b) == 62
    D.take(1)
    essence = D.take(2, '本質')
    rows, feats = catalog(D, CHONGWANG_ENTRIES)
    sections = [
        {'kind': 'levels', 'title': '改造與強化', 'rows': rows},
        {'kind': 'features', 'title': '特性詳述', 'items': feats},
    ]
    return D.doc(essence, None, None, '', sections), D


BUILDERS = [build_yinli, build_hanbaoge, build_maji, build_maoshu, build_qiyuezhe_zonggang,
            build_jichu, build_leishou, build_chongwang]


# ---------------------------------------------------------------------------
# 自檢：coverage / orphan / regex / 原文子串
# ---------------------------------------------------------------------------
PLAYER_FIELDS = ('summary', 'text', 'special', 'attributes', 'price', 'label', 'rank',
                 'effect', 'note', 'prerequisite', 'essence')
FORBIDDEN = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG')


def walk_strings(obj, skip_keys=('schema', 'id', 'source', 'name', 'kind', 'title', 'level', 'tree', 'branch', 'type')):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in skip_keys:
                continue
            yield from walk_strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from walk_strings(v)
    elif isinstance(obj, str):
        yield obj


def audit(data, D):
    errs = []
    rows, feats = [], []
    for s in data['sections']:
        if s['kind'] == 'levels':
            rows += s['rows']
        elif s['kind'] == 'features':
            feats += s['items']
    fmap = {(f['level'], f['name']): f for f in feats}
    used = set()
    orphan_t = 0
    for r in rows:
        for t in r['traits']:
            k = (r['level'], t['name'])
            used.add(k)
            f = fmap.get(k)
            if f is None or f['rank'] != t['rank']:
                orphan_t += 1
                errs.append('trait orphan/rank: %r' % (k,))
    orphan_f = sum(1 for f in feats if (f['level'], f['name']) not in used)
    if orphan_f:
        errs.append('feature orphan: %d' % orphan_f)
    # regex
    hits = []
    raw = json.dumps(data, ensure_ascii=False)
    for m in FORBIDDEN.finditer(raw):
        hits.append(m.group(0))
    if hits:
        errs.append('regex hits: %r' % hits[:5])
    # 原文子串（\n\n 切段後各段須為某原文 block 的子串）
    bl = D.b
    loose = []
    for s in walk_strings(data):
        for seg in s.split('\n\n'):
            seg = seg.strip()
            if not seg:
                continue
            if not any(seg in b for b in bl):
                loose.append(seg[:60])
    if loose:
        errs.append('non-substring segments: %r' % loose[:5])
    cov = D.coverage()
    if cov:
        errs.append('uncovered blocks: %r' % cov)
    return {'errs': errs, 'orphan_t': orphan_t, 'orphan_f': orphan_f, 'loose': len(loose),
            'cov': len(cov), 'regex': len(hits)}


def dump(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    stats = []
    for fn in BUILDERS:
        data, D = fn()
        res = audit(data, D)
        path = os.path.join(OUT_DIR, data['id'] + '.json')
        dump(path, data)
        n = {'levels': 0, 'features': 0, 'skills': 0, 'prose': 0}
        for s in data['sections']:
            if s['kind'] == 'levels':
                n['levels'] += len(s['rows'])
            elif s['kind'] == 'features':
                n['features'] += len(s['items'])
            elif s['kind'] == 'skills':
                n['skills'] += len(s['items'])
            elif s['kind'] == 'prose':
                n['prose'] += 1
        stats.append((data, D, res, n))
        print('wrote', data['id'], n, 'summary_len', len(data['summary'] or ''),
              'blocks', len(D.b), 'orphan_t', res['orphan_t'], 'orphan_f', res['orphan_f'],
              'regex', res['regex'], 'loose', res['loose'], 'cov', res['cov'])
        for e in res['errs']:
            print('   ERR:', e)
    # 覆蓋表明細
    for data, D, res, n in stats:
        print('%s blocks=%d levels=%d features=%d skills=%d prose=%d summary_len=%d' % (
            data['id'], len(D.b), n['levels'], n['features'], n['skills'], n['prose'],
            len(data['summary'] or '')))
    assert not any(r[2]['errs'] for r in stats), 'audit errors'


if __name__ == '__main__':
    main()
