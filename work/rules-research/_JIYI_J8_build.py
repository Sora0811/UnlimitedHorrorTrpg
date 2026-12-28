# -*- coding: utf-8 -*-
"""技藝批次 J8 建檔：Resource parse_blocks → data/jiyi/<id>.json

玩家文字一律取自原文 blocks（build.rule_digest.parse_blocks），只去欄位前綴；
原文段內 CRLF 合併單空格，段落之間 \n\n。無 REG、不寫 ref。
"""
from __future__ import annotations

import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R  # noqa: E402

SRC = '資源/技藝/特殊招式/'
OUT_DIR = os.path.join(ROOT, 'data', 'jiyi')


# ---------------------------------------------------------------------------
# 基本工具
# ---------------------------------------------------------------------------
def clean(t):
    """原文段內 CRLF 合併單空格（不改字）。"""
    return re.sub(r'[ \t]*[\r\n]+[ \t]*', ' ', t).strip()


def split_lines(t):
    return [l.strip() for l in re.split(r'[\r\n]+', t) if l.strip()]


def strip_prefix(text, label):
    m = re.match(r'^\s*' + re.escape(label) + r'\s*[：:；;]\s*', text)
    return text[m.end():] if m else text


def must_strip(text, label):
    out = strip_prefix(text, label)
    assert out != text, (label, text[:90])
    return out.strip()


def join(parts):
    parts = [p for p in parts if p]
    return '\n\n'.join(parts) if parts else None


def field(text, label):
    out = must_strip(text, label)
    return out


def infer_level(price):
    if not price:
        return None
    m = re.match(r'^(AA|BB|CC|DD|[DCBAS])\s*[+＋]', price.strip())
    return m.group(1) if m else None


class Page:
    def __init__(self, rel):
        self.rel = rel
        raw = R.parse_blocks(SRC + rel)
        self.blocks = [clean(t) for _, _, t in raw]
        self.raw = [t for _, _, t in raw]
        self.strays = R.parse_strays(SRC + rel)
        self.used = set()
        self.used_strays = set()
        self.assign = {}

    def b(self, n):
        return self.blocks[n - 1]

    def lines(self, n):
        return split_lines(self.raw[n - 1])

    def mark(self, a, b=None, dest=''):
        if b is None:
            b = a
        assert 1 <= a <= b <= len(self.blocks), (self.rel, a, b)
        for n in range(a, b + 1):
            self.used.add(n)
            self.assign[n] = dest

    def mark_stray(self, i, dest=''):
        self.used_strays.add(i)
        self.assign['stray%d' % i] = dest

    def stray_text(self, i):
        return clean(self.strays[i][3])


def mk_skill(name, level=None, price=None, branch=None, action=None, cost=None,
             dc=None, range_=None, area=None, target=None, duration=None,
             text=None, effect=None, note=None, prerequisite=None, produces=None):
    return {
        'name': name,
        'level': level,
        'price': price,
        'branch': branch,
        'action': action,
        'cost': cost,
        'dc': dc,
        'range': range_,
        'area': area,
        'target': target,
        'duration': duration,
        'text': text,
        'effect': effect,
        'note': note,
        'prerequisite': prerequisite,
        'produces': produces,
    }


def prose(title, text):
    return {'kind': 'prose', 'title': title, 'text': text}


def skills(title, items):
    return {'kind': 'skills', 'title': title, 'items': items}


def levels(rows, title='主體等級'):
    return {'kind': 'levels', 'title': title, 'rows': rows}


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


# ---------------------------------------------------------------------------
# DOTA能力組
# ---------------------------------------------------------------------------
def build_dota():
    rel = 'DOTA能力組'
    pg = Page(rel)
    l1 = pg.lines(1)
    l2 = pg.lines(2)
    assert l1[0] == 'dota （ 2 ）能力組'
    i_bg = l1.index('背景：')
    i_intro = l1.index('能力介紹：')
    bg = join(l1[i_bg + 1:i_intro])
    intro = join(l1[i_intro + 1:])

    head_re = re.compile(r'^([DCBAS])\s*級[：:]\s*([DCBAS]{1,2}\+\d+)\s*$')
    heads = []
    for i, s in enumerate(l2):
        m = head_re.match(s)
        if m:
            heads.append((i, m.group(1), m.group(2)))
    assert [h[1] for h in heads] == ['D', 'C', 'B', 'A'], heads
    idx_list = next(i for i, s in enumerate(l2) if s == '技能列表中：')
    rows = []
    price_by = {}
    for k, (i, lv, price) in enumerate(heads):
        end = heads[k + 1][0] if k + 1 < len(heads) else idx_list
        rows.append({
            'level': lv,
            'label': '%s 級' % lv,
            'price': price,
            'pool': None,
            'trees': [],
            'traits': [],
            'special': None,
            'text': join(l2[i + 1:end]),
        })
        price_by[lv] = price
    list_rules = join(l2[idx_list + 1:])

    flat = []
    for bn in range(3, len(pg.blocks) + 1):
        for s in pg.lines(bn):
            flat.append((bn, s))
    dz = [i for i, (bn, s) in enumerate(flat) if s.startswith('動作')]
    assert all(flat[i][1].startswith('動作') for i in dz)
    starts = [i - 2 for i in dz]
    assert starts == sorted(starts) and all(s >= 0 for s in starts)

    head_re2 = re.compile(r'^([DCBAS])\s*級.*：\s*$')
    hmap = {}
    for i, (bn, s) in enumerate(flat):
        m = head_re2.match(s)
        if m and ('dota' in s or s in ('D 級：', 'C 級：', 'B 級：', 'A 級：')):
            hmap[i] = m.group(1)
    assert sorted(hmap.values()) == ['A', 'B', 'C', 'D'], hmap

    items = []
    for k, st in enumerate(starts):
        end = starts[k + 1] if k + 1 < len(starts) else len(flat)
        seg = [s for _, s in flat[st:end]]
        name = seg[0].rstrip('：:').strip()
        flavor = seg[1]
        assert seg[2].startswith('動作'), (pg.rel, name, seg[2][:30])
        assert seg[3].startswith('能量'), (pg.rel, name, seg[3][:30])
        assert seg[4].startswith('冷卻'), (pg.rel, name, seg[4][:30])
        levels_before = [hmap[h] for h in hmap if h < st]
        assert levels_before, (pg.rel, name)
        lv = max((h for h in hmap if h < st), default=None)
        lv = hmap[lv]
        action = strip_prefix(seg[2], '動作').strip()
        cost = strip_prefix(seg[3], '能量').strip()
        note = seg[4].strip()
        body = list(seg[5:])
        if body and body[0].startswith('效果'):
            first = strip_prefix(body[0], '效果').strip()
            body = ([first] if first else []) + body[1:]
        items.append(mk_skill(
            name, level=lv, price=price_by[lv], action=action, cost=cost,
            note=note, text=flavor, effect=join(body)))

    pg.mark(1, 2, 'intro/levels/prose')
    pg.mark(3, len(pg.blocks), 'skills')
    secs = [prose('背景', bg), prose('能力介紹', intro), levels(rows),
            prose('技能列表中', list_rules), skills('技能', items)]
    data = doc('jiyi_DOTA能力組', 'DOTA能力組', rel, None, None, None, '', secs)
    return pg, data


# ---------------------------------------------------------------------------
# RO系列
# ---------------------------------------------------------------------------
def build_ro():
    rel = 'RO系列'
    pg = Page(rel)
    assert pg.b(1) == 'RO 技能'
    items = []

    for name, hidx, a, b in [('禪心', 2, 3, 6), ('蓄氣', 7, 8, 13)]:
        m = re.match(r'^(.+?)\s+([A-Z]{1,2}\+\d+)$', pg.b(hidx))
        assert m and m.group(1) == name, (rel, name, pg.b(hidx))
        price = m.group(2)
        items.append(mk_skill(name, level=infer_level(price), price=price,
                              text=join(pg.blocks[a - 1:b])))
    m = re.match(r'^爆氣\s+(B\+\d+)$', pg.b(14))
    assert m
    items.append(mk_skill('爆氣', level='B', price=m.group(1),
                          prerequisite=field(pg.b(15), '前提'), text=pg.b(16)))

    assert must_strip(pg.b(18), '本質') == '魔幻本質'
    assert must_strip(pg.b(32), '本質') == '魔幻本質'
    assert pg.b(28) == '效果：'
    items.append(mk_skill(
        '戰天鬥地', level='D', price=field(pg.b(20), '價格'),
        action=field(pg.b(21), '動作'), cost=field(pg.b(22), '能耗'),
        range_=field(pg.b(23), '射程'), target=field(pg.b(24), '目標'),
        area=field(pg.b(25), '範圍'), duration=field(pg.b(26), '持續'),
        prerequisite=field(pg.b(19), '前提'),
        text=field(pg.b(27), '描述'),
        effect=join([pg.b(29), pg.b(30)])))

    assert pg.b(42) == '效果：'
    items.append(mk_skill(
        '彈指貫天地', level=infer_level(field(pg.b(34), '價格')),
        price=field(pg.b(34), '價格'),
        action=field(pg.b(35), '動作'), cost=field(pg.b(36), '能耗'),
        range_=field(pg.b(37), '射程'), target=field(pg.b(38), '目標'),
        area=field(pg.b(39), '範圍'), duration=field(pg.b(40), '持續'),
        prerequisite=field(pg.b(33), '前提'),
        text=field(pg.b(41), '描述'), effect=pg.b(43)))

    pg.mark(1, len(pg.blocks), 'skills')
    data = doc('jiyi_RO系列', 'RO系列', rel, '魔幻本質', None, None, '',
               [skills('技能', items)])
    return pg, data


# ---------------------------------------------------------------------------
# 元氣彈
# ---------------------------------------------------------------------------
def build_yuanqidan():
    rel = '元氣彈'
    pg = Page(rel)
    m = re.match(r'^元氣彈\s+(S\+\d+)\s+前提[：:]\s*(.+)$', pg.b(1))
    assert m, pg.b(1)
    price, prereq = m.group(1), m.group(2).strip()
    item = mk_skill('元氣彈', level='S', price=price, prerequisite=prereq,
                    text=join(pg.blocks[1:]))
    pg.mark(1, len(pg.blocks), 'skill')
    data = doc('jiyi_元氣彈', '元氣彈', rel, None, prereq, price, '',
               [skills('技能', [item])])
    return pg, data


# ---------------------------------------------------------------------------
# 兩儀式退魔術
# ---------------------------------------------------------------------------
YISHI_TIERS = [
    ('D', 'D+1000', 23, 27, [
        ('虎落笛', 28, 33), ('虎落笛 - 斷', 34, 40), ('虎落笛 - 返', 41, 45),
        ('無明之月', 46, 51), ('無名之月二式', 52, 58), ('無名之月三式', 59, 63)]),
    ('C', 'C+2000', 64, 68, [
        ('鐘樓·清姬通史', 69, 74), ('雙鐘樓：數珠連成', 75, 81),
        ('雙鐘樓：陰陽螺旋', 82, 86), ('玻璃之月', 87, 92),
        ('玻璃之月鳶', 93, 99), ('玻璃之月舎迦', 100, 104)]),
    ('B', 'B+4000', 105, 108, [
        ('無我識 - 心空妙有', 109, 124), ('無垢識 - 空之境界', 125, 142)]),
]

LABEL_HEADS = ('被動', '主動', '標籤', '發動條件', '進化追加', '效果', '40XP', '40xp')


def build_liangyi():
    rel = '兩儀式退魔術'
    pg = Page(rel)
    assert pg.b(1) == '兩儀式退魔術'
    assert len(pg.strays) == 1 and pg.strays[0][0] == 137, pg.strays
    stray = pg.stray_text(0)
    secs = [prose('標籤', join(pg.blocks[1:15])), prose('背景', join(pg.blocks[15:22]))]

    for lv, price, pa, pb, specs in YISHI_TIERS:
        secs.append(prose('%s 級招式' % lv, join(pg.blocks[pa - 1:pb])))
        items = []
        for name, a, b in specs:
            raw_name = pg.b(a).strip()
            nm = raw_name.rstrip('。').rstrip('：:').strip()
            body = [pg.b(i) for i in range(a + 1, b + 1)]
            if name == '無垢識 - 空之境界':
                # 游離段在原 p137 與 p138 之間
                idx = 137 - a  # body index after b(137) inclusive
                body[idx:idx] = [stray]
            k = next((j for j, s in enumerate(body) if s.startswith(LABEL_HEADS)), len(body))
            text = join(body[:k])
            effect = join(body[k:])
            assert effect, (rel, name)
            items.append(mk_skill(nm, level=lv, price=price, text=text, effect=effect))
        secs.append(skills('%s 級招式' % lv, items))

    pg.mark(1, 142, 'prose+skills')
    pg.mark_stray(0, 'skills/無垢識 - 空之境界')
    data = doc('jiyi_兩儀式退魔術', '兩儀式退魔術', rel, None, None, None, '', secs)
    return pg, data


# ---------------------------------------------------------------------------
# 分飛燕
# ---------------------------------------------------------------------------
def build_fenfeiyan():
    rel = '分飛燕'
    pg = Page(rel)
    assert pg.b(1) == '分飛燕'
    essence = must_strip(pg.b(2), '本質')
    price = must_strip(pg.b(3), '價格')
    action = must_strip(pg.b(4), '動作')
    cost = must_strip(pg.b(5), '消耗')
    target = must_strip(pg.b(6), '目標')
    duration = must_strip(pg.b(7), '持續')
    assert pg.b(10).startswith('效果：')
    note = pg.b(9)  # 特殊：…（含 XP 強化說明）
    desc = pg.b(8)
    summary = must_strip(desc, '描述')
    effect = join([strip_prefix(pg.b(10), '效果').strip(), pg.b(11)])
    item = mk_skill('分飛燕', level=infer_level(price), price=price, action=action,
                    cost=cost, target=target, duration=duration, text=None,
                    effect=effect, note=note)
    pg.mark(1, len(pg.blocks), 'summary/skill/prose')
    data = doc('jiyi_分飛燕', '分飛燕', rel, essence, None, price, summary,
               [skills('分飛燕', [item]),
                prose('《分飛燕》臺詞', join(pg.blocks[12:38]))])
    return pg, data


# ---------------------------------------------------------------------------
# 千年殺
# ---------------------------------------------------------------------------
def build_qianniansha():
    rel = '千年殺'
    pg = Page(rel)
    m = re.match(r'^(D\+\d+)\s+(.+)$', pg.b(1))
    assert m, pg.b(1)
    price, name = m.group(1), m.group(2).strip()
    item = mk_skill(name, level='D', price=price, text=join(pg.blocks[1:]))
    pg.mark(1, len(pg.blocks), 'skill')
    data = doc('jiyi_千年殺', '千年殺', rel, None, None, price, '',
               [skills('技能', [item])])
    return pg, data


# ---------------------------------------------------------------------------
# 呼寄之劍
# ---------------------------------------------------------------------------
HJ_TABLE = [
    (9, 10, 11, 12, 15),
    (16, 17, 18, 19, 23),
    (24, 25, 26, 27, 30),
    (31, 32, 33, 34, 38),
    (39, 40, 41, 42, 46),
    (47, 48, 49, 50, 54),
    (55, 56, 57, 58, 61),
    (62, 63, 64, 65, 68),
]


def build_huji():
    rel = '呼寄之劍'
    pg = Page(rel)
    assert pg.b(1).rstrip('：') == '呼寄之劍'
    items = []
    for a, pi, qi, ei, end in HJ_TABLE:
        name = pg.b(a).rstrip('：:').strip()
        price = pg.b(pi).strip()
        prereq = field(pg.b(qi), '先決')
        eff0 = strip_prefix(pg.b(ei), '效果').strip()
        effect = join([eff0] + [pg.b(i) for i in range(ei + 1, end + 1)])
        items.append(mk_skill(name, level=infer_level(price), price=price,
                              prerequisite=prereq, effect=effect))
    pg.mark(1, len(pg.blocks), 'prose/skills')
    data = doc('jiyi_呼寄之劍', '呼寄之劍', rel, None, None, None, '',
               [prose('呼寄之劍', join(pg.blocks[1:8])), skills('技能', items)])
    return pg, data


# ---------------------------------------------------------------------------
# 天罡七星步
# ---------------------------------------------------------------------------
TG_TABLE = [(7, 15), (16, 24), (25, 34), (35, 43), (44, 53), (54, 64), (65, 75)]
TG_FIELDS = ('價格', '動作', '能耗', '射程', '目標', '範圍', '持續', '描述', '效果',
             '增幅', '研發')


def parse_meta_skill(pg, a, end):
    name = pg.b(a).strip()
    meta = {}
    extra = []
    for i in range(a + 1, end + 1):
        s = pg.b(i)
        m = re.match(r'^(價格|動作|能耗|射程|目標|範圍|持續|描述|效果|增幅|研發)\s*[：:]\s*(.*)$', s)
        if m:
            k, v = m.group(1), m.group(2).strip()
            assert k not in meta, (pg.rel, name, k)
            meta[k] = v
        else:
            extra.append(s)
    assert all(k in meta for k in ('價格', '動作', '能耗', '射程', '目標', '範圍', '持續', '效果')), (pg.rel, name, sorted(meta))
    extras = ([meta['增幅']] if '增幅' in meta else []) + ([meta['研發']] if '研發' in meta else []) + extra
    effect = join([meta['效果']] + extras)
    return mk_skill(name, level=infer_level(meta['價格']), price=meta['價格'],
                    action=meta['動作'], cost=meta['能耗'], range_=meta['射程'],
                    target=meta['目標'], area=meta['範圍'], duration=meta['持續'],
                    text=meta.get('描述'), effect=effect)


def build_tiangang():
    rel = '天罡七星步'
    pg = Page(rel)
    assert pg.b(1) == '天罡七星步'
    essence = must_strip(pg.b(2), '本質')
    prereq = must_strip(pg.b(3), '前提')
    summary = must_strip(pg.b(4), '描述')
    items = [parse_meta_skill(pg, a, b) for a, b in TG_TABLE]
    pg.mark(1, len(pg.blocks), 'essence/prereq/summary/prose/skills')
    data = doc('jiyi_天罡七星步', '天罡七星步', rel, essence, prereq, None, summary,
               [prose('特殊', join(pg.blocks[4:6])), skills('技能', items)])
    return pg, data


# ---------------------------------------------------------------------------
# 天龍吼
# ---------------------------------------------------------------------------
def build_tianlonghou():
    rel = '天龍吼'
    pg = Page(rel)
    m = re.match(r'^天龍吼\s+(BB\+\d+)$', pg.b(1))
    assert m, pg.b(1)
    price = m.group(1)
    item = mk_skill('天龍吼', level='BB', price=price, text=join(pg.blocks[1:]))
    pg.mark(1, len(pg.blocks), 'skill')
    data = doc('jiyi_天龍吼', '天龍吼', rel, None, None, price, '',
               [skills('技能', [item])])
    return pg, data


# ---------------------------------------------------------------------------
# 封魔傳承
# ---------------------------------------------------------------------------
FM_PRICE_RE = re.compile(
    r'^(?P<name>[^：:]+?)\s*[：:]?\s*(?P<price>[DCBAS]{1,2}\+\d+)\s*[，,]?\s*'
    r'消耗\s*[：:]?\s*(?P<cost>[\d.]+)\s*$')


def build_fengmo():
    rel = '封魔傳承'
    pg = Page(rel)
    assert pg.b(1) == '封魔傳承'
    items = []
    # 十年霜刃（無消耗欄）
    m = re.match(r'^(.+?)\s*[：:]\s*([DCBAS]{1,2}\+\d+)\s*$', pg.b(3))
    assert m and m.group(1).strip() == '十年霜刃', pg.b(3)
    items.append(mk_skill('十年霜刃', level=infer_level(m.group(2)), price=m.group(2),
                          text=pg.b(4)))

    fm_table = [
        (6, 7, 8, '力士'), (9, 10, 11, '力士'), (12, 13, 14, '力士'),
        (15, 16, 17, '力士'), (18, 19, 20, '力士'), (21, 22, 23, '力士'),
        (24, 25, 26, '力士'),
        (28, 29, 30, '遊俠'), (32, 33, 34, '遊俠'), (35, None, 36, '遊俠'),
        (37, 38, 39, '遊俠'), (41, 42, 43, '遊俠'), (44, 45, 46, '遊俠'),
        (47, 48, 49, '遊俠'),
    ]
    for hi, fl, ei, branch in fm_table:
        hm = FM_PRICE_RE.match(pg.b(hi))
        assert hm, (rel, pg.b(hi))
        name = hm.group('name').strip()
        price = hm.group('price').strip()
        cost = hm.group('cost').strip()
        eff0 = strip_prefix(pg.b(ei), '效果').strip()
        assert pg.b(ei).startswith('效果'), pg.b(ei)
        extras = []
        if name == '羚羊掛角':
            extras.append(pg.b(31))          # 例：…
        if name == '雷霆震怒':
            extras.append(pg.b(40))
        effect = join([eff0] + extras)
        text = pg.b(fl) if fl else None
        items.append(mk_skill(name, level=infer_level(price), price=price,
                              branch=branch, cost=cost, text=text, effect=effect))

    pg.mark(1, len(pg.blocks), 'prose/skills')
    secs = [prose('封魔傳承', pg.b(2)),
            prose('力士', strip_prefix(pg.b(5), '力士')),
            prose('遊俠', strip_prefix(pg.b(27), '遊俠')),
            skills('技能', items)]
    data = doc('jiyi_封魔傳承', '封魔傳承', rel, None, None, None, '', secs)
    return pg, data


# ---------------------------------------------------------------------------
# 少林七十二絕技
# ---------------------------------------------------------------------------
SL_FIELDS = ('前提', '關鍵字', '價格', '動作', '能耗', '射程', '目標', '範圍', '持續',
             '描述', '效果', '增幅')


def build_shaolin():
    rel = '少林七十二絕技'
    pg = Page(rel)
    assert pg.b(1) == '少林心法' and pg.b(24) == '少林七十二藝'
    assert must_strip(pg.b(2), '本質') == '特異本質'
    assert must_strip(pg.b(25), '本質') == '特異本質'
    summary = join([must_strip(pg.b(26), '描述'), pg.b(27)])

    items = []
    for a, pi, ai, di, ei, end in [(3, 4, 5, 6, 7, 11), (12, 13, 14, 15, 16, 17),
                                   (18, 19, 20, 21, 22, 23)]:
        price = field(pg.b(pi), '價格')
        action = field(pg.b(ai), '動作')
        text = field(pg.b(di), '描述')
        eff0 = strip_prefix(pg.b(ei), '效果').strip()
        effect = join([eff0] + [pg.b(i) for i in range(ei + 1, end + 1)])
        items.append(mk_skill(pg.b(a), level=infer_level(price), price=price,
                              branch='少林心法', action=action, text=text, effect=effect))

    secs = [skills('少林心法', items), prose('少林七十二藝', join(pg.blocks[27:30]))]
    tiers = [('D級七十二絕技', 32, 43), ('C級七十二絕技', 45, 56), ('C級七十二絕技', 57, 68),
             ('B級七十二絕技', 70, 81)]
    cur_title = None
    cur_items = []
    for title, a, end in tiers:
        if title != cur_title:
            if cur_items:
                secs.append(skills(cur_title, cur_items))
            cur_title, cur_items = title, []
        name = pg.b(a).strip()
        meta = {}
        extras = []
        for i in range(a + 1, end + 1):
            s = pg.b(i)
            m = re.match(r'^(前提|關鍵字|價格|動作|能耗|射程|目標|範圍|持續|描述|效果|增幅)\s*[：:]\s*(.*)$', s)
            assert m, (rel, name, s[:40])
            k, v = m.group(1), m.group(2).strip()
            assert k not in meta, (rel, name, k)
            meta[k] = v
        assert all(k in meta for k in ('關鍵字', '價格', '動作', '能耗', '射程', '目標',
                                       '範圍', '持續', '描述', '效果')), (rel, name)
        effect = join([meta['效果']] + ([meta['增幅']] if '增幅' in meta else []))
        cur_items.append(mk_skill(
            name, level=infer_level(meta['價格']), price=meta['價格'], branch=title,
            action=meta['動作'], cost=meta['能耗'], range_=meta['射程'],
            target=meta['目標'], area=meta['範圍'], duration=meta['持續'],
            text=meta['描述'], effect=effect, note='關鍵字：' + meta['關鍵字'],
            prerequisite=meta.get('前提')))
    if cur_items:
        secs.append(skills(cur_title, cur_items))

    pg.mark(1, len(pg.blocks), 'essence/summary/prose/skills')
    data = doc('jiyi_少林七十二絕技', '少林七十二絕技', rel, '特異本質', None, None,
               summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 左右互搏之術
# ---------------------------------------------------------------------------
def build_zuoyou():
    rel = '左右互搏之術'
    pg = Page(rel)
    assert pg.b(1) == '左右互搏之術'
    once = must_strip(pg.b(2), '價格')
    assert pg.b(3) == '類型：技藝'
    prereq = must_strip(pg.b(4), '前提')
    item = mk_skill('左右互搏之術', level='DD', price=once, prerequisite=prereq,
                    text=join(pg.blocks[4:10]))
    pg.mark(1, 2, 'essence?/price')
    pg.mark(4, len(pg.blocks), 'skill/prose')
    secs = [skills('技能', [item]),
            prose('進化', join(pg.blocks[10:14])),
            prose('變體', join(pg.blocks[14:17])),
            prose('特殊', must_strip(pg.b(18), '特殊'))]
    data = doc('jiyi_左右互搏之術', '左右互搏之術', rel, None, prereq, once, '', secs)
    return pg, data


# ---------------------------------------------------------------------------
# 心眼真_僞
# ---------------------------------------------------------------------------
def build_xinyan():
    rel = '心眼真_僞'
    pg = Page(rel)
    items = []
    for hidx, a, b in [(1, 2, 5), (6, 7, 11)]:
        m = re.match(r'^(.+?)\s+(C\+\d+)$', pg.b(hidx))
        assert m, (rel, pg.b(hidx))
        nm, price = m.group(1).strip(), m.group(2)
        items.append(mk_skill(nm, level='C', price=price,
                              text=join(pg.blocks[a - 1:b])))
    pg.mark(1, len(pg.blocks), 'skills')
    data = doc('jiyi_心眼真_僞', '心眼真_僞', rel, None, None, None, '',
               [skills('技能', items)])
    return pg, data


# ---------------------------------------------------------------------------
# 明鏡止水
# ---------------------------------------------------------------------------
def build_mingjing():
    rel = '明鏡止水'
    pg = Page(rel)
    m = re.match(r'^明鏡止水\s+(B\+\d+)$', pg.b(1))
    assert m, pg.b(1)
    price = m.group(1)
    item = mk_skill('明鏡止水', level='B', price=price,
                    text=join(pg.blocks[1:5]), effect=join(pg.blocks[5:7]))
    pg.mark(1, len(pg.blocks), 'skill')
    data = doc('jiyi_明鏡止水', '明鏡止水', rel, None, None, price, '',
               [skills('技能', [item])])
    return pg, data


# ---------------------------------------------------------------------------
# 組裝 + 自檢
# ---------------------------------------------------------------------------
BUILDERS = [
    ('jiyi_DOTA能力組', build_dota),
    ('jiyi_RO系列', build_ro),
    ('jiyi_元氣彈', build_yuanqidan),
    ('jiyi_兩儀式退魔術', build_liangyi),
    ('jiyi_分飛燕', build_fenfeiyan),
    ('jiyi_千年殺', build_qianniansha),
    ('jiyi_呼寄之劍', build_huji),
    ('jiyi_天罡七星步', build_tiangang),
    ('jiyi_天龍吼', build_tianlonghou),
    ('jiyi_封魔傳承', build_fengmo),
    ('jiyi_少林七十二絕技', build_shaolin),
    ('jiyi_左右互搏之術', build_zuoyou),
    ('jiyi_心眼真_僞', build_xinyan),
    ('jiyi_明鏡止水', build_mingjing),
]

# 已核對後有意不進玩家資料的段（報告列明）
DROPPED = {
    'jiyi_左右互搏之術': {3: '「類型：技藝」與 schema type 重複'},
}

BAD_RE = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|'
                    r'原文無此欄|自檢|段號|節錄')
SKIP_PATHS = {'id', 'schema', 'source', 'type', 'name'}
SKIP_SUFFIX = ('.title', '.kind', '.level', '.branch')


def audit(data, pg, dropped=()):
    dropped = set(dropped)
    missing = set(range(1, len(pg.blocks) + 1)) - pg.used
    assert missing <= dropped, (pg.rel, 'uncovered blocks', sorted(missing))
    miss_stray = set(range(len(pg.strays))) - pg.used_strays
    assert not miss_stray, (pg.rel, 'unused strays', miss_stray)

    # trait↔feature orphan（本批無 traits；仍實測）
    feats = {}
    for s in data['sections']:
        if s['kind'] == 'features':
            for f in s['items']:
                feats[(f.get('level'), f['name'])] = f['rank']
    seen = set()
    orphan = 0
    for s in data['sections']:
        if s['kind'] == 'levels':
            for r in s['rows']:
                for t in r['traits']:
                    key = (r['level'], t['name'])
                    if key not in feats or feats[key] != t['rank']:
                        orphan += 1
                    seen.add(key)
    orphan += len(set(feats) - seen)
    assert orphan == 0, (data['id'], 'orphan', orphan)

    hay = list(pg.blocks) + [clean(s[3]) for s in pg.strays]

    def check_str(v, path):
        if not isinstance(v, str):
            return
        if path in SKIP_PATHS or path.endswith(SKIP_SUFFIX):
            return
        m = BAD_RE.search(v)
        assert not m, ('regex hit', data['id'], path, m.group(0), v[:100])
        for part in v.split('\n\n'):
            part = part.strip()
            if not part:
                continue
            assert any(part in blk for blk in hay), (
                'not source substring', data['id'], path, part[:110])

    def walk(v, path=''):
        if isinstance(v, str):
            check_str(v, path)
        elif isinstance(v, dict):
            for k, x in v.items():
                walk(x, path + '.' + k if path else k)
        elif isinstance(v, list):
            for i, x in enumerate(v):
                walk(x, path + '[%d]' % i)

    walk(data)
    assert data['notes'] == []
    # 玩家 regex 另掃全部字串（含 title/level）
    blob = json.dumps(data, ensure_ascii=False)
    assert not BAD_RE.search(blob), ('regex hit in json', data['id'], BAD_RE.search(blob).group(0))


def stats_of(data):
    c = {'levels': 0, 'features': 0, 'skills': 0, 'prose': 0, 'lowlights': 0}
    for s in data['sections']:
        if s['kind'] == 'levels':
            c['levels'] += len(s['rows'])
        elif s['kind'] in ('features', 'skills'):
            c[s['kind']] += len(s['items'])
        elif s['kind'] == 'prose':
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
        audit(data, pg, DROPPED.get(pid, {}).keys())
        out = os.path.join(OUT_DIR, pid + '.json')
        dump_json(out, data)
        st = stats_of(data)
        rec = {
            'id': pid, 'blocks': len(pg.blocks), 'used': len(pg.used),
            'strays': len(pg.strays), 'strays_used': len(pg.used_strays),
            'levels': st['levels'], 'features': st['features'],
            'skills': st['skills'], 'prose': st['prose'],
            'summary': len(data['summary'] or ''),
            'sections': len(data['sections']),
            'unmapped': sorted(set(range(1, len(pg.blocks) + 1)) - pg.used),
        }
        results.append(rec)
        print('built', pid, rec)
    print('TOTAL', len(results))
    with io.open(os.path.join(os.environ.get('TEMP', '.'), 'j8_stats.json'), 'w',
                 encoding='utf-8', newline='\n') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
