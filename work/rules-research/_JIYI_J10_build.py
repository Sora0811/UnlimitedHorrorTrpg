# -*- coding: utf-8 -*-
"""技藝批次 J10（23 檔）→ data/jiyi/*.json

玩家文字全部取自原文 blocks（build.rule_digest.parse_blocks；游離段 parse_strays），
md-v2 僅互證；程式化抽字，只去欄位前綴、段內換行合併單空格，不改字。
無 REG、不寫 ref。
"""
from __future__ import annotations

import io
import json
import os
import re
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R  # noqa: E402

SRC = '資源/技藝/'
OUT_DIR = os.path.join(ROOT, 'data', 'jiyi')

FILES = [
    ('jiyi_仙風雲體術', '仙風雲體術', '身法/仙風雲體術'),
    ('jiyi_內接圓－圈境', '內接圓－圈境', '身法/內接圓－圈境'),
    ('jiyi_利古雷斯身法', '利古雷斯身法', '身法/利古雷斯身法'),
    ('jiyi_強化衝擊', '強化衝擊', '身法/強化衝擊'),
    ('jiyi_機甲術', '機甲術', '身法/機甲術'),
    ('jiyi_無名輕功', '無名輕功', '身法/無名輕功'),
    ('jiyi_舞空術', '舞空術', '身法/舞空術'),
    ('jiyi_裝甲格鬥術', '裝甲格鬥術', '身法/裝甲格鬥術'),
    ('jiyi_逍遙劍法', '逍遙劍法', '身法/逍遙劍法'),
    ('jiyi_醉仙望月步', '醉仙望月步', '身法/醉仙望月步'),
    ('jiyi_險鋒閃走', '險鋒閃走', '身法/險鋒閃走'),
    ('jiyi_體感格鬥術', '體感格鬥術', '身法/體感格鬥術'),
    ('jiyi_亂鞭', '亂鞭', '特殊武器/亂鞭'),
    ('jiyi_基本鞭法', '基本鞭法', '特殊武器/基本鞭法'),
    ('jiyi_妙筆丹青', '妙筆丹青', '特殊武器/妙筆丹青'),
    ('jiyi_宮天梳', '宮天梳', '特殊武器/宮天梳'),
    ('jiyi_書法：風雨雷電', '書法：風雨雷電', '特殊武器/書法：風雨雷電'),
    ('jiyi_殺威棒', '殺威棒', '特殊武器/殺威棒'),
    ('jiyi_無限制功夫', '無限制功夫', '特殊武器/無限制功夫'),
    ('jiyi_玲瓏骰', '玲瓏骰', '特殊武器/玲瓏骰'),
    ('jiyi_螺旋舞步', '螺旋舞步', '特殊武器/螺旋舞步'),
    ('jiyi_鐮影傷天法', '鐮影傷天法', '特殊武器/鐮影傷天法'),
    ('jiyi_鶴翼三連', '鶴翼三連', '特殊武器/鶴翼三連'),
]

SKILL_KEYS = ('name', 'level', 'price', 'branch', 'action', 'cost', 'dc', 'range',
              'area', 'target', 'duration', 'text', 'effect', 'note', 'prerequisite', 'produces')
FW = str.maketrans('ＤＣＢＡＳ＋', 'DCBAS+')
PRICE = r'(?:AA|DD|CC|BB|[DCBAS])\s*\+\s*[0-9０-９]+'
PRICE_NUM = r'(?:' + PRICE + r'|[0-9０-９]+)'
STRUCT_RE = re.compile(r'^[―—\-–―\s]+$')


def flat(t: str) -> str:
    """段內換行合併單空格（不改字）。"""
    return ' '.join(x.strip() for x in t.replace('\r', '').split('\n') if x.strip()).strip()


def slabel(text: str, label: str) -> str:
    return re.sub(r'^' + re.escape(label) + r'\s*[：:]\s*', '', text, count=1)


def infer_level(price):
    if not price:
        return None
    s = price.translate(FW).replace(' ', '')
    m = re.match(r'^(AA|DD|CC|BB|[DCBAS])\+', s)
    if not m:
        return None
    return m.group(1)


def mk_skill(name, **kw):
    item = {k: kw.get(k) for k in SKILL_KEYS}
    item['name'] = name
    return item


def mk_row(level, label, price, text, traits=None, pool=None, trees=None, special=None):
    return {
        'level': level, 'label': label, 'price': price, 'pool': pool,
        'trees': trees or [], 'traits': traits or [], 'special': special, 'text': text,
    }


def sec(kind, title, **payload):
    s = {'kind': kind, 'title': title}
    s.update(payload)
    return s


def skills_sec(title, items, **kw):
    return sec('skills', title, items=items, **kw)


def levels_sec(rows, title='主體等級'):
    return sec('levels', title, rows=rows)


def prose_sec(title, text):
    return sec('prose', title, text=text)


def attach_sec(title, items):
    return sec('attachments', title, items=items)


def join_parts(parts):
    return '\n\n'.join(x for x in parts if x)


def split_name_price(raw):
    """'名稱 D+500' → ('名稱','D+500')；容許 AA/DD/CC/BB。"""
    m = re.match(r'^(.+?)\s*((?:AA|DD|CC|BB|[DCBAS])\+[0-9０-９]+)$', raw.strip())
    return (m.group(1).strip(), m.group(2).strip()) if m else (None, None)


def level_from_label(label):
    m = re.match(r'^(AA|DD|CC|BB|[DCBAS])\s*級', label)
    return m.group(1) if m else None


class Doc:
    def __init__(self, id_, name, rel):
        self.id = id_
        self.name = name
        self.rel = rel
        self.blocks = R.parse_blocks(SRC + rel)
        self.strays = R.parse_strays(SRC + rel)
        self.bm = {n: t for n, _o, t in self.blocks}
        self.used = set()
        self.omitted = []
        self.stray_used = set()
        self.stray_map = {}
        for a, sub, _off, t in self.strays:
            self.stray_map.setdefault(a, []).append((sub, t))
        assert len(self.blocks) == len(self.bm), 'duplicate block numbers'

    def B(self, n, strip=None):
        self.used.add(n)
        t = flat(self.bm[n])
        if strip:
            t = slabel(t, strip)
        return t

    def T(self, nums, strip=None):
        parts = []
        for n in nums:
            t = self.B(n)
            if strip:
                t = slabel(t, strip)
            if t:
                parts.append(t)
        return join_parts(parts)

    def TS(self, nums):
        parts = []
        for n in nums:
            t = self.B(n)
            if t:
                parts.append(t)
            parts.extend(self.strays_after(n))
        return join_parts(parts) or None

    def skip(self, *nums):
        self.used.update(nums)

    def omit(self, n, why):
        self.used.add(n)
        self.omitted.append((n, why))

    def strays_after(self, anchor):
        out = []
        for sub, t in self.stray_map.get(anchor, []):
            self.stray_used.add((anchor, sub))
            out.append(flat(t))
        return out

    def units(self, n):
        """把單一 block 依行拆成單位（只拆行、不改字）。"""
        self.used.add(n)
        raw = self.bm[n].replace('\r', '')
        return [flat(x) for x in raw.split('\n') if flat(x)]


LABEL_FIELDS = {'前提': 'prerequisite', '價格': 'price', '動作': 'action', '能耗': 'cost',
                '射程': 'range', '目標': 'target', '範圍': 'area', '持續': 'duration',
                '描述': 'text'}
LABEL_RE = re.compile(r'^(前提|價格|動作|能耗|射程|目標|範圍|持續|描述|被動效果|效果|增幅|研發|特殊)\s*[：:]\s*(.*)$')


def labeled_skill(d, nums, name, level=None, branch=None):
    """依原文標籤欄位程式化抽取；效果段（含被動效果/增幅等）依原文保留標籤。"""
    attrs = {k: None for k in SKILL_KEYS}
    attrs['name'] = name
    attrs['branch'] = branch
    eff = []
    in_eff = False
    leftover = []
    for n in nums:
        t = d.B(n)
        if not t:
            continue
        m = LABEL_RE.match(t)
        if m:
            lab, rest = m.group(1), m.group(2).strip()
            if lab in LABEL_FIELDS:
                attrs[LABEL_FIELDS[lab]] = rest if rest else None
            elif lab == '效果':
                in_eff = True
                eff.append(rest)
            else:
                in_eff = True
                eff.append(t)
        else:
            if in_eff:
                eff.append(t)
            else:
                leftover.append(t)
    if leftover:
        if attrs.get('text'):
            attrs['text'] = join_parts([attrs['text']] + leftover)
        else:
            attrs['text'] = join_parts(leftover)
    attrs['effect'] = join_parts(eff) or None
    if level is None:
        level = infer_level(attrs.get('price'))
    attrs['level'] = level
    return attrs


# ---------------------------------------------------------------- builders

def b_仙風雲體術(d):
    d.skip(1)
    prerequisite = d.B(2, '前提')
    summary = d.B(3)
    rows = []
    for hn, first, last, label, lv in [(4, 5, 9, '輕身', 'D'), (10, 11, 15, '雲體', 'C'),
                                        (16, 17, 21, '踏風', 'B'), (22, 23, 27, '流空', 'A')]:
        price = d.B(hn)
        assert price == lv + '+' + {'D': '1000', 'C': '3000', 'B': '6000', 'A': '12000'}[lv], price
        parts = [slabel(d.B(first), label)] + [d.B(n) for n in range(first + 1, last + 1)]
        rows.append(mk_row(lv, label, price, join_parts(parts)))
    return dict(prerequisite=prerequisite, oncePrice=None, summary=summary,
                sections=[levels_sec(rows)])


def b_內接圓(d):
    d.skip(1)
    essence = d.B(2, '本質')
    prerequisite = d.B(3, '前提')
    once_price = d.B(4, '價格')
    branch = d.B(5, '分類')
    description = d.B(12, '描述')
    sk = mk_skill(d.name, level=infer_level(once_price), price=once_price, branch=branch,
                  action=d.B(6, '動作'), cost=d.B(7, '能耗'), range=d.B(8, '射程'),
                  target=d.B(9, '目標'), area=d.B(10, '範圍'), duration=d.B(11, '持續'),
                  text=description, effect=d.B(13, '效果'))
    return dict(essence=essence, prerequisite=prerequisite, oncePrice=once_price,
                summary=description, sections=[skills_sec('技能', [sk])])


def b_利古雷斯(d):
    d.skip(1)
    summary = d.T([2, 3])
    rows = []
    for hn, first, last in [(4, 5, 9), (10, 11, 15), (16, 17, 21), (22, 23, 25)]:
        name, price = split_name_price(d.B(hn))
        assert name and price, (hn, d.bm[hn])
        rows.append(mk_row(infer_level(price), name, price, d.TS(list(range(first, last + 1)))))
    return dict(prerequisite=None, oncePrice=None, summary=summary, sections=[levels_sec(rows)])


def b_強化衝擊(d):
    d.skip(1)
    summary = d.T([2, 3, 4, 5])
    prerequisite = d.T([7, 8, 9])
    d.omit(6, '欄位標題（先決）')
    specs = [(10, 11, 19), (20, 21, 26), (27, 28, 32), (33, 34, 38), (39, 40, 44),
             (45, 46, 50), (51, 52, 55), (56, 57, 61), (62, 63, 67)]
    rows = []
    for hn, a, b in specs:
        label, price = split_name_price(d.B(hn))
        assert label and price, (hn, d.bm[hn])
        rows.append(mk_row(infer_level(price), label, price, d.T(range(a, b + 1))))
    prose_title = d.B(68)
    prose_text = d.T(range(69, 74))

    raw = d.B(74)
    m = re.match(r'^身法\s+(.+?)\s+((?:AA|DD|CC|BB|[DCBAS])\+[0-9０-９]+)$', raw)
    assert m, raw
    zj = mk_skill(m.group(1).strip(), level=infer_level(m.group(2)), price=m.group(2),
                  branch='身法', effect=d.T(range(75, 84)))
    yk = mk_skill(d.B(84), prerequisite=d.B(85, '前提'), effect=d.B(86))
    jg = mk_skill(d.B(87), prerequisite=d.B(88, '前提'), effect=d.T(range(89, 93)))
    return dict(prerequisite=prerequisite, oncePrice=None, summary=summary, sections=[
        levels_sec(rows),
        prose_sec(prose_title, prose_text),
        skills_sec('身法', [zj]),
        skills_sec('軍道殺拳', [yk, jg]),
    ])


def b_機甲術(d):
    d.skip(1)
    summary = d.T([2, 3, 4, 5])
    rows = []
    for hn, body, lv in [(6, 7, 'D'), (8, 9, 'C'), (10, 11, 'B')]:
        raw = d.B(hn)
        m = re.match(r'^(.+?)\s+([A-Z]{1,2})\s+([0-9]+)$', raw)
        assert m and m.group(2) == lv, (hn, raw)
        assert m.group(1).strip() == ['機甲學徒', '機甲從者', '機甲武士'][rows.__len__()], raw
        price = m.group(2) + ' ' + m.group(3)
        rows.append(mk_row(lv, m.group(1).strip(), price, d.B(body)))
    st = d.strays_after(11)
    assert len(st) == 1, st
    m = re.match(r'^(.+?)\s+([A-Z]{1,2})\s+([0-9]+)$', st[0])
    assert m and m.group(2) == 'A' and m.group(1).strip() == '機甲大師', st
    rows.append(mk_row('A', m.group(1).strip(), 'A ' + m.group(3), d.B(12)))
    prose_title = '機甲術'
    prose_text = d.B(13)

    moves = []
    for n in range(14, 20):
        raw = d.bm[n].replace('\r', '')
        d.used.add(n)
        if '\n' in raw:
            units = [flat(x) for x in raw.split('\n') if flat(x)]
            name, effect = units[0], join_parts(units[1:])
        else:
            t = flat(raw)
            m = re.match(r'^(.+?)[：:]\s*(.+)$', t)
            assert m, (n, t)
            name, effect = m.group(1).strip(), m.group(2).strip()
        moves.append(mk_skill(name, level='D', price='D500', branch='機甲術', effect=effect))

    for n in range(20, 23):
        raw = d.B(n)
        m = re.match(r'^(.+?)\s*((?:AA|DD|CC|BB|[DCBAS])\+[0-9０-９]+)\s*[，,]\s*(要求掌握[0-9０-９]+個機甲術)[：:，,]\s*(.+)$', raw)
        assert m, (n, raw)
        moves.append(mk_skill(m.group(1).strip(), level=infer_level(m.group(2)), price=m.group(2),
                              branch='機甲術', prerequisite=m.group(3), effect=m.group(4)))
    return dict(prerequisite=None, oncePrice=None, summary=summary, sections=[
        levels_sec(rows),
        prose_sec(prose_title, prose_text),
        skills_sec('技能', moves),
    ])


def b_無名輕功(d):
    raw = d.B(1)
    m = re.match(r'^(.+?)\s*[：:]\s*((?:AA|DD|CC|BB|[DCBAS])\+[0-9０-９]+)\s*[，,]\s*以一個(.+?)動作啓動$', raw)
    assert m, raw
    name, price, action = m.group(1).strip(), m.group(2), m.group(3) + '動作'
    sk = mk_skill(name, level=infer_level(price), price=price, action=action, effect=d.B(2))
    return dict(prerequisite=None, oncePrice=price, summary='', sections=[skills_sec('技能', [sk])])


def b_舞空術(d):
    raw = d.B(1)
    m = re.match(r'^(.+?)\s+((?:AA|DD|CC|BB|[DCBAS])\+[0-9０-９]+)\s+前提[：:]\s*(.+)$', raw)
    assert m, raw
    name, price, prereq = m.group(1).strip(), m.group(2), m.group(3).strip()
    sk = mk_skill(name, level=infer_level(price), price=price, prerequisite=prereq,
                  effect=d.T([3, 4, 5]))
    return dict(prerequisite=prereq, oncePrice=price, summary=d.B(2),
                sections=[skills_sec('技能', [sk])])


def _armored_like(d, level_specs, enhance_specs, rule_title):
    d.skip(1)
    category = d.B(2)
    summary = d.B(3)
    rules = d.T([4, 5])
    variant = d.B(6, '變體')
    rows = []
    for hn, a, b, lv in level_specs:
        price = d.B(hn)
        assert infer_level(price) == lv, (hn, price)
        rows.append(mk_row(lv, lv, price, d.T(range(a, b + 1))))
    enh = []
    for lv, hn, pn, en in enhance_specs:
        enh.append(mk_skill(d.B(hn, '強化'), level=lv, price=d.B(pn, '經驗值消耗'),
                            branch='強化', effect=d.B(en, '效果')))
    return dict(prerequisite=None, oncePrice=None, summary=summary, sections=[
        prose_sec(category, category),
        levels_sec(rows),
        skills_sec('強化', enh),
        prose_sec(rule_title, rules),
        prose_sec('變體', variant),
    ])


def b_裝甲格鬥術(d):
    return _armored_like(
        d,
        [(7, 8, 9, 'D'), (13, 14, 17, 'C'), (21, 22, 26, 'B'), (30, 31, 34, 'A'), (38, 39, 42, 'AA')],
        [('D', 10, 11, 12), ('C', 18, 19, 20), ('B', 27, 28, 29),
         ('A', 35, 36, 37), ('AA', 43, 44, 45)],
        '等級與強化')


def b_體感格鬥術(d):
    spec = dict(
        level_specs=[(6, 7, 9, 'D'), (13, 14, 17, 'C'), (21, 22, 25, 'B'), (29, 30, 32, 'A'),
                     (36, 37, 39, 'AA')],
        enhance_specs=[('D', 10, 11, 12), ('C', 18, 19, 20), ('B', 26, 27, 28),
                       ('A', 33, 34, 35), ('AA', 40, 41, 42)],
    )
    return _armored_like(d, spec['level_specs'], spec['enhance_specs'], '等級與強化')


def b_逍遙劍法(d):
    d.skip(2)
    d.omit(3, '小標（介紹）')
    original = d.B(1)
    summary = d.T([4, 5, 6])

    zg_name = d.B(7)
    zg_prereq = d.B(8, '前提')
    zg_price = d.B(9, '價格')
    zg_eff = join_parts([d.B(10, '效果'), d.B(11), d.B(12), d.B(13)])
    zong = mk_skill(zg_name, level=infer_level(zg_price), price=zg_price, prerequisite=zg_prereq,
                    effect=zg_eff)

    y_name = re.sub(r'^招式\s*[-－—]\s*', '', d.B(14), count=1).strip()
    y_pr = d.B(15, '前提')
    y_price = d.B(16, '價格')
    d.omit(17, '欄位標題（效果）')
    y_eff = d.T([18, 19, 20, 21])
    yue = mk_skill(y_name, level=infer_level(y_price), price=y_price, branch='招式',
                   prerequisite=y_pr, effect=y_eff)

    x_name = re.sub(r'^招式\s*[-－—]\s*', '', d.B(22), count=1).strip()
    x_pr = d.B(23, '前提')
    x_price = d.B(24, '價格')
    d.omit(25, '欄位標題（效果）')
    x_eff = d.T([26, 27])
    xiao = mk_skill(x_name, level=infer_level(x_price), price=x_price, branch='招式',
                    prerequisite=x_pr, effect=x_eff)
    return dict(prerequisite=zg_prereq, oncePrice=None, summary=summary, sections=[
        prose_sec('原典', original),
        skills_sec('技能', [zong, yue, xiao]),
    ])


def b_醉仙望月步(d):
    d.skip(1)
    summary = d.B(2)
    special = d.B(3, '特殊可選')
    prerequisite = d.B(4, '前提')
    binding = d.B(5)
    skills = []
    specs = [(6, 7, 8, 9, 10, 11, 12, 13, 14, 'D'),
             (15, 16, 17, 18, 19, 20, 21, 22, 23, 'C'),
             (24, 25, 26, 27, 28, 29, 30, 31, 32, 'B')]
    for hn, pn, cn, an, tn, rn, rgn, dn, en, lv in specs:
        d.omit(hn, '等級標題（已入 level）')
        skills.append(mk_skill(d.name, level=lv, price=d.B(pn, '價格'), cost=d.B(cn, '消耗'),
                               action=d.B(an, '動作'), target=d.B(tn, '目標'),
                               range=d.B(rn, '射程'), area=d.B(rgn, '範圍'),
                               duration=d.B(dn, '持續'), effect=d.B(en, '效果')))
    return dict(prerequisite=prerequisite, oncePrice=None, summary=summary, sections=[
        prose_sec('特殊可選', special),
        prose_sec('能量池綁定', binding),
        skills_sec('技能', skills),
    ])


def b_險鋒閃走(d):
    d.skip(1)
    summary = d.T([2, 3, 4])
    specs = [(5, 6, 7, [8, 9, 10]), (11, 12, 13, [14, 15, 16]), (17, 18, 19, [20, 21, 22, 23]),
             (24, 25, 26, [27, 28, 29, 30]), (31, 32, 33, [34, 35, 36, 37])]
    rows = []
    for hn, pren, labn, bullets in specs:
        raw = d.B(hn)
        m = re.match(r'^(.+?)\s*[：:]\s*(\+[0-9０-９]+)$', raw)
        assert m, (hn, raw)
        label, price = m.group(1).strip(), m.group(2)
        d.omit(labn, '欄位標題（身法效果）')
        text = d.T([pren] + bullets)
        rows.append(mk_row(level_from_label(label), label, price, text))
    return dict(prerequisite=None, oncePrice=None, summary=summary, sections=[levels_sec(rows)])


def b_亂鞭(d):
    d.skip(1)
    summary = d.B(2)
    energy = d.T(range(3, 11))
    rows = []
    for hn, lv, a, b in [(11, 'D', 12, 14), (15, 'C', 16, 30), (31, 'B', 32, 38), (39, 'A', 40, 44)]:
        price = d.B(hn)
        assert infer_level(price) == lv, (hn, price)
        rows.append(mk_row(lv, lv, price, d.T(range(a, b + 1))))
    style_title = d.B(45)
    style_text = d.T([46, 47, 48])
    skills = []
    for hn, fn, a, b in [(49, 50, 51, 60), (61, 62, 63, 71), (72, 73, 74, 84), (85, 86, 87, 98)]:
        raw = d.B(hn)
        m = re.match(r'^【(.+?)】$', raw)
        assert m, (hn, raw)
        skills.append(mk_skill(m.group(1).strip(), text=d.B(fn), branch='攻擊風格',
                               effect=d.T(range(a, b + 1))))
    raw = d.B(99)
    m = re.match(r'^【(.+?)】\s*((?:AA|DD|CC|BB|[DCBAS])\+[0-9０-９]+)$', raw)
    assert m, raw
    skills.append(mk_skill(m.group(1).strip(), level=infer_level(m.group(2)), price=m.group(2),
                           branch='攻擊風格', text=d.T([100, 101]),
                           effect=d.T(range(102, 110))))
    return dict(prerequisite=None, oncePrice=None, summary=summary, sections=[
        prose_sec('能量消耗', energy),
        levels_sec(rows),
        prose_sec(style_title, style_text),
        skills_sec('攻擊風格', skills),
    ])


def b_基本鞭法(d):
    name, price = split_name_price(d.B(1))
    assert name and price, d.bm[1]
    base = mk_skill(name, level=infer_level(price), price=price, effect=d.B(2))
    n2, p2 = split_name_price(d.B(3))
    assert n2 and p2, d.bm[3]
    second = mk_skill(n2, level=infer_level(p2), price=p2, prerequisite=d.B(4, '要求'),
                      effect=d.B(5))
    skills = [base, second]
    for hn in (7, 8):
        raw = d.B(hn)
        m = re.match(r'^(.+?)\s+((?:AA|DD|CC|BB|[DCBAS])\+[0-9０-９]+)\s+(.+)$', raw)
        assert m, (hn, raw)
        skills.append(mk_skill(m.group(1).strip(), level=infer_level(m.group(2)),
                               price=m.group(2), text=m.group(3).strip()))
    d.omit(6, '選學提示')
    return dict(prerequisite=None, oncePrice=price, summary='', sections=[skills_sec('技能', skills)])


def b_妙筆丹青(d):
    d.skip(1)
    trade = d.B(2, '專業')
    summary = join_parts([d.B(3, '描述'), d.B(4), d.B(5)])
    essence = d.B(6, '本質')
    prerequisite = d.B(7, '前提')
    special = join_parts([d.B(8, '特殊'), d.B(9, '特殊')])
    headers = [10, 19, 29, 39, 49, 59, 69, 79, 96]
    ends = [18, 28, 38, 48, 58, 68, 78, 95, 106]
    skills = []
    for hn, end in zip(headers, ends):
        name = d.B(hn)
        skills.append(labeled_skill(d, range(hn + 1, end + 1), name))
    return dict(essence=essence, prerequisite=prerequisite, oncePrice=None, summary=summary,
                sections=[prose_sec('專業', trade), skills_sec('技能', skills),
                          prose_sec('特殊', special)])


def b_宮天梳(d):
    u1 = d.units(1)
    name, price = split_name_price(u1[0])
    assert name and price, u1[0]
    desc = u1[1:]
    summary = join_parts(desc)
    u2 = d.units(2)
    u3 = d.units(3)
    m = re.match(r'^(.+?)（\s*([0-9０-９]+XP)\s*）$', u3[0])
    assert m, u3[0]
    skills = [
        mk_skill(name, level=infer_level(price), price=price, text=summary),
        mk_skill('小撥手', branch='宮天梳', effect=slabel(u2[0], '小撥手')),
        mk_skill('大撥手', branch='宮天梳', effect=slabel(u2[1], '大撥手')),
        mk_skill(m.group(1).strip(), price=m.group(2), branch='進化',
                 effect=join_parts(u3[1:])),
    ]
    return dict(prerequisite=None, oncePrice=price, summary=summary, sections=[
        skills_sec('技能', skills),
        prose_sec('特殊', u2[2]),
    ])


def b_書法風雨雷電(d):
    d.skip(1)
    prerequisite = d.B(2)
    summary = d.T([3, 4])
    rules = d.T([5, 6])
    skills = []
    for hn, end in [(7, 10), (11, 15), (16, 20), (21, 25)]:
        raw = d.B(hn)
        m = re.match(r'^(.+?)[，,]\s*([0-9０-９]+XP)$', raw)
        assert m, (hn, raw)
        skills.append(mk_skill(m.group(1).strip(), price=m.group(2), action='迅捷動作',
                               effect=d.T(range(hn + 1, end + 1))))
    item_name = d.B(26)
    relation = d.B(29, '分類')
    item_text = d.T(range(27, 38))
    return dict(prerequisite=prerequisite, oncePrice=None, summary=summary, sections=[
        skills_sec('四式', skills),
        attach_sec('法器', [{'name': item_name, 'relation': relation, 'text': item_text}]),
        prose_sec('規則', rules),
    ])


def b_殺威棒(d):
    d.skip(1)
    essence = d.B(2, '本質')
    prerequisite = d.B(3, '前提')
    summary = d.T([4, 5])
    special = join_parts([d.B(6, '特殊'), d.B(7), d.B(8)])
    skills = []
    for hn, end in [(9, 19), (20, 31), (32, 43)]:
        skills.append(labeled_skill(d, range(hn + 1, end + 1), d.B(hn)))
    return dict(essence=essence, prerequisite=prerequisite, oncePrice=None, summary=summary,
                sections=[prose_sec('特殊', special), skills_sec('技能', skills)])


def b_無限制功夫(d):
    summary = d.B(1)
    optional = d.B(2)
    specs = [(3, '自訂', 4, 9), (10, 'D', 11, 16), (17, 'D', 18, 24), (25, 'C', 26, 30),
             (31, 'C', 32, 36), (37, 'B', 38, 50)]
    rows = []
    for hn, lv, a, b in specs:
        raw = d.B(hn)
        m = re.match(r'^(\S+)\s+(.+)$', raw)
        assert m, (hn, raw)
        label, price = m.group(1), m.group(2).strip()
        rows.append(mk_row(lv, label, price, d.T(range(a, b + 1))))
    return dict(prerequisite=None, oncePrice=None, summary=summary, sections=[
        prose_sec('可選規則', optional),
        levels_sec(rows),
    ])


def b_玲瓏骰(d):
    d.omit(1, '重複標題/價格（與 block 3 相同）')
    summary = d.B(2)
    d.omit(4, '重複描述（與 block 2 相同）')
    name, price = split_name_price(d.B(3))
    assert name and price, d.bm[3]
    main_skill = mk_skill(name, level=infer_level(price), price=price, effect=d.B(5))

    atts = []
    for hn, a, b in [(6, 7, 12), (13, 14, 20), (21, 22, 28), (29, 30, 37)]:
        an = d.B(hn)
        relation = None
        for k in range(a, b + 1):
            t = flat(d.bm[k])
            if t.startswith('分類') and ('：' in t or ':' in t):
                relation = slabel(d.B(k), '分類')
                break
        assert relation, (hn, 'no relation')
        atts.append({'name': an, 'relation': relation, 'text': d.T(range(a, b + 1))})

    dice = []
    dice_specs = [(38, 39, 40, 42, '迅捷動作', None), (43, 44, 46, 46, '標準動作', 45),
                  (47, 48, 50, 50, '標準動作', 49), (51, 52, 54, 54, '標準動作', 53),
                  (55, 56, 58, 58, '標準動作', 57), (59, 60, 62, 62, '標準動作', 61)]
    for hn, tn, ea, eb, action, costn in dice_specs:
        raw = d.B(hn)
        m = re.match(r'^【(.+?)】$', raw)
        assert m, (hn, raw)
        nm = m.group(1).strip()
        cost = slabel(d.B(costn), '消耗') if costn else None
        dice.append(mk_skill(nm, branch='骰技', action=action, cost=cost,
                             text=d.B(tn), effect=d.T(range(ea, eb + 1))))
    return dict(prerequisite=None, oncePrice=price, summary=summary, sections=[
        skills_sec('技能', [main_skill]),
        attach_sec('玲瓏骰', atts),
        skills_sec('骰技', dice),
    ])


def b_螺旋舞步(d):
    d.skip(1)
    summary = d.T([2, 3, 4])
    requirement = d.T([5, 6, 7, 8])
    rows = []
    for hn, a, b in [(9, 10, 13), (14, 15, 17), (18, 19, 22), (23, 24, 28)]:
        raw = d.B(hn)
        m = re.match(r'^(.+?)\s*[（(]\s*(\+[0-9０-９]+)\s*[）)]$', raw)
        assert m, (hn, raw)
        label, price = m.group(1).strip(), m.group(2)
        rows.append(mk_row(level_from_label(label), label, price, d.T(range(a, b + 1))))
    return dict(prerequisite=None, oncePrice=None, summary=summary, sections=[
        prose_sec('學習條件', requirement),
        levels_sec(rows),
    ])


def b_鐮影傷天法(d):
    d.skip(1)
    summary = d.B(2)
    rules = d.T([3, 4, 5])
    rows = []
    for hn, a, b in [(6, 7, 10), (11, 12, 16), (20, 21, 27), (31, 32, 38)]:
        raw = d.B(hn)
        m = re.match(r'^(.+?級)\s*[：:]?\s*([0-9０-９]+)$', raw)
        assert m, (hn, raw)
        label, price = m.group(1).strip(), m.group(2)
        rows.append(mk_row(level_from_label(label), label, price, d.T(range(a, b + 1))))
    skills = []
    for hn, tn, en in [(17, 18, 19), (28, 29, 30), (39, 40, 41)]:
        raw = d.B(hn)
        m = re.match(r'^(.+?)（應用技）\s*((?:AA|DD|CC|BB|[DCBAS])\+[0-9０-９]+)$', raw)
        assert m, (hn, raw)
        text = d.T([tn])
        mm = re.match(r'^(購買.+?)後纔可學習', text)
        assert mm, text
        skills.append(mk_skill(m.group(1).strip(), level=infer_level(m.group(2)),
                               price=m.group(2), branch='應用技',
                               prerequisite=mm.group(1).strip(), text=text, effect=d.B(en)))
    return dict(prerequisite=None, oncePrice=None, summary=summary, sections=[
        levels_sec(rows),
        skills_sec('應用技', skills),
        prose_sec('規則', rules),
    ])


def b_鶴翼三連(d):
    d.skip(1)
    summary = d.B(2)
    rules = d.T([3, 4, 5, 6])
    rows = []
    for hn, a, b in [(7, 8, 10), (11, 12, 17), (18, 19, 24)]:
        label, price = split_name_price(d.B(hn))
        assert label and price, (hn, d.bm[hn])
        rows.append(mk_row(infer_level(price), label, price, d.T(range(a, b + 1))))
    return dict(prerequisite=None, oncePrice=None, summary=summary, sections=[
        prose_sec('使用規則', rules),
        levels_sec(rows),
    ])


BUILDERS = {
    'jiyi_仙風雲體術': b_仙風雲體術,
    'jiyi_內接圓－圈境': b_內接圓,
    'jiyi_利古雷斯身法': b_利古雷斯,
    'jiyi_強化衝擊': b_強化衝擊,
    'jiyi_機甲術': b_機甲術,
    'jiyi_無名輕功': b_無名輕功,
    'jiyi_舞空術': b_舞空術,
    'jiyi_裝甲格鬥術': b_裝甲格鬥術,
    'jiyi_逍遙劍法': b_逍遙劍法,
    'jiyi_醉仙望月步': b_醉仙望月步,
    'jiyi_險鋒閃走': b_險鋒閃走,
    'jiyi_體感格鬥術': b_體感格鬥術,
    'jiyi_亂鞭': b_亂鞭,
    'jiyi_基本鞭法': b_基本鞭法,
    'jiyi_妙筆丹青': b_妙筆丹青,
    'jiyi_宮天梳': b_宮天梳,
    'jiyi_書法：風雨雷電': b_書法風雨雷電,
    'jiyi_殺威棒': b_殺威棒,
    'jiyi_無限制功夫': b_無限制功夫,
    'jiyi_玲瓏骰': b_玲瓏骰,
    'jiyi_螺旋舞步': b_螺旋舞步,
    'jiyi_鐮影傷天法': b_鐮影傷天法,
    'jiyi_鶴翼三連': b_鶴翼三連,
}


def build(id_, name, rel):
    d = Doc(id_, name, rel)
    data = {
        'schema': 'uhtrpg-resource/1', 'id': id_, 'type': '技藝', 'name': name,
        'source': SRC + rel, 'essence': None, 'prerequisite': None, 'oncePrice': None,
        'summary': '', 'sections': [], 'notes': [],
    }
    data.update(BUILDERS[id_](d))
    return data, d


FORBIDDEN = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG')
SKIP_KEYS = {'schema', 'id', 'type', 'source', 'name', 'notes', 'ref', 'kind', 'title',
             'relation', 'essence', 'level', 'rank', 'label', 'pool', 'oncePrice',
             'group_by', 'branch'}


def walk_strings(v, path='$'):
    if isinstance(v, dict):
        for k, x in v.items():
            yield from walk_strings(x, path + '.' + k)
    elif isinstance(v, list):
        for i, x in enumerate(v):
            yield from walk_strings(x, f'{path}[{i}]')
    elif isinstance(v, str):
        yield path, v


def norm(s):
    return re.sub(r'\s+', '', s)


def regex_hits(data):
    hits = []
    for path, s in walk_strings(data):
        key = path.split('.')[-1].split('[')[0]
        if key in {'schema', 'id', 'type', 'source', 'name'}:
            continue
        m = FORBIDDEN.search(s)
        if m:
            hits.append((path, m.group(0), s[:120]))
    return hits


def substring_check(data, blocks, strays):
    hay = [norm(flat(t)) for _n, _o, t in blocks] + [norm(flat(s[3])) for s in strays]
    bad = []
    for path, text in walk_strings(data):
        key = path.split('.')[-1].split('[')[0]
        if key in SKIP_KEYS:
            continue
        for para in text.split('\n\n'):
            np = norm(para)
            if len(np) >= 4 and not any(np in h for h in hay):
                bad.append((path, para[:120]))
    return bad


def mdv2_check(rel, blocks):
    path = os.path.join(ROOT, 'md-v2', '資源', '技藝', rel + '.md')
    if not os.path.exists(path):
        return {'exists': False, 'missing': [], 'missing_format': []}
    md = io.open(path, encoding='utf-8').read()
    md_norm = norm(md)
    md_np = md_norm.replace('：', '').replace(':', '')
    missing, missing_format = [], []
    for n, _o, raw in blocks:
        t = flat(raw)
        cands = [t]
        m = re.match(r'^([^\s：:]{1,40})[：:]\s*(.*)$', t)
        if m:
            cands.append(m.group(2))
        if any(c and norm(c) in md_norm for c in cands):
            continue
        ok = False
        for c in cands + [t.rstrip('：:')]:
            if c and norm(c).replace('：', '').replace(':', '') in md_np:
                ok = True
                break
            m2 = re.match(r'^([^\s：:]{1,40})[：:]?\s*(.*)$', c)
            if m2 and norm(m2.group(2)).replace('：', '').replace(':', '') in md_np:
                ok = True
                break
        (missing_format if ok else missing).append(n)
    return {'exists': True, 'missing': missing, 'missing_format': missing_format}


def validate(data, d):
    errs = []
    for k in ('schema', 'id', 'type', 'name', 'source', 'essence', 'prerequisite',
              'oncePrice', 'summary', 'sections', 'notes'):
        if k not in data:
            errs.append('missing ' + k)
    if data['notes'] != []:
        errs.append('notes not empty')
    if 'ref' in data:
        errs.append('ref present')
    if not data['sections']:
        errs.append('sections empty')
    trait_c = Counter()
    feat_c = Counter()
    for s in data['sections']:
        if s['kind'] == 'levels':
            for r in s['rows']:
                for k in ('level', 'label', 'price', 'pool', 'trees', 'traits', 'special', 'text'):
                    if k not in r:
                        errs.append(f'level missing {k}')
                for t in r.get('traits') or []:
                    trait_c[(r['level'], t['name'], t['rank'])] += 1
        elif s['kind'] == 'features':
            for it in s['items']:
                feat_c[(it['level'], it['name'], it['rank'])] += 1
        elif s['kind'] == 'skills':
            for it in s['items']:
                for k in SKILL_KEYS:
                    if k not in it:
                        errs.append('skill missing ' + k)
                if not it.get('name'):
                    errs.append('empty skill name')
        elif s['kind'] == 'attachments':
            for it in s['items']:
                for k in ('name', 'relation', 'text'):
                    if not it.get(k):
                        errs.append('attachment missing ' + k)
        elif s['kind'] == 'prose':
            if not str(s.get('text', '')).strip():
                errs.append('empty prose ' + str(s.get('title', '')))
    if trait_c != feat_c:
        errs.append(f'trait-feature mismatch onlyT={trait_c - feat_c} onlyF={feat_c - trait_c}')
    all_blocks = {n for n, _o, _t in d.blocks}
    missing = sorted(all_blocks - d.used)
    if missing:
        errs.append('uncovered blocks ' + str(missing))
    stray_all = {(a, sub) for a, sub, _o, _t in d.strays}
    stray_missing = sorted(stray_all - d.stray_used)
    if stray_missing:
        errs.append('uncovered strays ' + str(stray_missing))
    hits = regex_hits(data)
    if hits:
        errs.append('regex hits ' + repr(hits[:3]))
    bad = substring_check(data, d.blocks, d.strays)
    if bad:
        errs.append('substring bad ' + repr(bad[:3]))
    return errs, missing, stray_missing, hits, bad


def dump(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


def stats_of(data):
    out = dict(levels=0, features=0, skills=0, prose=0, attachments=0)
    for s in data['sections']:
        k = s['kind']
        if k == 'levels':
            out['levels'] += len(s['rows'])
        elif k in ('features', 'skills', 'attachments'):
            out[k] += len(s['items'])
        elif k == 'prose':
            out['prose'] += 1
    return out


def main():
    results = {}
    bad_count = 0
    for id_, name, rel in FILES:
        data, d = build(id_, name, rel)
        errs, missing, stray_missing, hits, bad = validate(data, d)
        if errs:
            bad_count += 1
            print('ERROR', id_, *errs, sep='\n  ')
        dump(os.path.join(OUT_DIR, id_ + '.json'), data)
        st = stats_of(data)
        md = mdv2_check(rel, d.blocks)
        results[id_] = {
            'rel': rel, 'blocks': len(d.blocks), 'strays': len(d.strays),
            'used': len(d.used), 'omitted': d.omitted,
            'summary_chars': len(data['summary'] or ''),
            **st, 'missing': missing, 'missing_strays': stray_missing,
            'mdv2_missing': md['missing'], 'mdv2_missing_format': md['missing_format'],
            'regex_hits': hits, 'substring_bad': bad,
        }
        print('BUILT', id_, 'L', st['levels'], 'F', st['features'], 'S', st['skills'],
              'A', st['attachments'], 'P', st['prose'], 'blocks', len(d.blocks),
              'strays', len(d.strays), 'summary', len(data['summary'] or ''),
              'missing', missing, 'straysMissing', stray_missing,
              'omitted', len(d.omitted), 'regex', len(hits), 'subbad', len(bad),
              'mdmiss', len(md['missing']), 'mdformat', len(md['missing_format']))
    print('TOTAL', len(results), 'bad', bad_count)
    for id_, st in results.items():
        if st['mdv2_missing'] or st['omitted']:
            print('DETAIL', id_, 'mdmiss', st['mdv2_missing'], 'mdformat', st['mdv2_missing_format'],
                  'omitted', st['omitted'])
    if bad_count:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
