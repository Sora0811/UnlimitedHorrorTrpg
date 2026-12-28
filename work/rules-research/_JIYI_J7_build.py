# -*- coding: utf-8 -*-
"""技藝批次 J7（17 檔）→ data/jiyi/*.json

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
    ('jiyi_六合槍', '六合槍', '槍法/六合槍'),
    ('jiyi_槍法掌握', '槍法掌握', '槍法/槍法掌握'),
    ('jiyi_清河戈術', '清河戈術', '槍法/清河戈術'),
    ('jiyi_焚城槍法', '焚城槍法', '槍法/焚城槍法'),
    ('jiyi_盤蛇七衝陣', '盤蛇七衝陣', '槍法/盤蛇七衝陣'),
    ('jiyi_花飛舞槍訣', '花飛舞槍訣', '槍法/花飛舞槍訣'),
    ('jiyi_龍王槍術『怪奇談』', '龍王槍術『怪奇談』', '槍法/龍王槍術『怪奇談』'),
    ('jiyi_將技', '將技', '重武器/將技'),
    ('jiyi_示現流', '示現流', '重武器/示現流'),
    ('jiyi_程咬金三板斧', '程咬金三板斧', '重武器/程咬金三板斧'),
    ('jiyi_雲耀太刀', '雲耀太刀', '重武器/雲耀太刀'),
    ('jiyi_魚龍大活殺', '魚龍大活殺', '重武器/魚龍大活殺'),
    ('jiyi_九曜極速（身法）', '九曜極速（身法）', '風姿物語/九曜極速（身法）'),
    ('jiyi_天位力量', '天位力量', '風姿物語/天位力量'),
    ('jiyi_天魔功（心法）', '天魔功（心法）', '風姿物語/天魔功（心法）'),
    ('jiyi_皇璽劍印', '皇璽劍印', '風姿物語/皇璽劍印'),
    ('jiyi_紫微玄鑑（心法）', '紫微玄鑑（心法）', '風姿物語/紫微玄鑑（心法）'),
]

SKILL_KEYS = ('name', 'level', 'price', 'branch', 'action', 'cost', 'dc', 'range',
              'area', 'target', 'duration', 'text', 'effect', 'note', 'prerequisite', 'produces')
FW = str.maketrans('ＤＣＢＡＳ＋', 'DCBAS+')
PRICE = r'(?:AA|DD|CC|BB|[DCBAS])\s*\+\s*[0-9０-９]+(?:\s*分)?'
PRICE_OR_NUM = r'(?:' + PRICE + r'|[0-9０-９]+)'
PRICE_OR_NUM_XP = PRICE_OR_NUM + r'(?:\s*或\s*[0-9０-９]+\s*[xX][pP])?'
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
    p = m.group(1)
    if p in ('DD', 'CC', 'BB'):
        return None
    return p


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


def join_parts(parts):
    return '\n\n'.join(x for x in parts if x)


def split_text_effect(parts):
    """未明示「效果：」時，第一段作描述、其餘段落作效果；明示時自效果段切開。"""
    parts = [p for p in parts if p]
    if not parts:
        return None, None
    for i, p in enumerate(parts):
        if re.match(r'^(?:效果|被動效果|主動效果)\s*[：:]', p):
            text = join_parts(parts[:i]) or None
            first = p
            if re.match(r'^效果\s*[：:]', first):
                first = slabel(first, '效果')
            eff = join_parts(([first] if first else []) + parts[i + 1:]) or None
            return text, eff
    if len(parts) == 1:
        return parts[0], None
    return parts[0], join_parts(parts[1:])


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

    def split_block(self, n):
        """只供單一 block 內已用空行分段的頁面（將技）。"""
        self.used.add(n)
        raw = self.bm[n].replace('\r', '')
        return [flat(p) for p in re.split(r'\n\s*\n+', raw) if flat(p)]

    def TS(self, nums):
        parts = []
        for n in nums:
            t = self.B(n)
            if t:
                parts.append(t)
            parts.extend(self.strays_after(n))
        return join_parts(parts) or None


def split_header_space(line):
    m = re.match(r'^(.+?)\s+(' + PRICE_OR_NUM_XP + r')$', line.strip())
    return (m.group(1).strip(), m.group(2).strip()) if m else (None, None)


def split_header_colon(line, allow_tail=False):
    m = re.match(r'^(.+?)\s*[：:]+\s*(' + PRICE + r')(?:\s+(.*))?$', line.strip())
    if not m:
        return (None, None, None)
    return m.group(1).strip(), m.group(2).strip(), (m.group(3) or '').strip()


# ---------------------------------------------------------------- builders

def b_六合槍(d):
    d.skip(1)
    summary = d.B(2)
    headers = [3, 5, 7, 9, 11, 13, 16, 18, 20, 22, 24, 26]
    skills = []
    for i, hn in enumerate(headers):
        end = headers[i + 1] - 1 if i + 1 < len(headers) else 27
        name, price, rest = split_header_colon(d.B(hn))
        assert name and price, (hn, d.bm[hn])
        rest = rest.strip(' ，,')
        cost = None
        note = None
        m = re.search(r'消耗\s*[：:]?\s*(.*?)(?=\s*（[^（）]*）\s*$|$)', rest)
        if m:
            cost = m.group(1).strip(' ，,') or None
        m = re.search(r'（[^（）]*）\s*$', rest)
        if m:
            note = m.group(0)
        parts = [d.B(n) for n in range(hn + 1, end + 1)]
        text, effect = split_text_effect(parts)
        skills.append(mk_skill(name, level=infer_level(price), price=price,
                               cost=cost, note=note, text=text, effect=effect))
    return dict(prerequisite=None, oncePrice=None, summary=summary,
                sections=[skills_sec('技能', skills)])


def b_槍法掌握(d):
    title_line = d.B(1)
    m = re.match(r'^(.+?)\s+([0-9０-９]+)$', title_line)
    assert m, title_line
    base_name, once_price = m.group(1), m.group(2)
    summary = d.B(2)
    base = mk_skill(base_name, price=once_price, effect=d.T(range(3, 8)))
    d.skip(8)
    basic_intro = d.B(9)
    d.skip(22)
    apply_intro = d.B(23)

    def make(nh, body_a, body_b, prereq=False, branch=None):
        raw = d.B(nh)
        name, price = split_header_space(raw)
        assert name and price, (nh, raw)
        parts = [d.B(n) for n in range(body_a, body_b + 1)]
        prereq_val = None
        if prereq and parts and re.match(r'^需\s*', parts[0]):
            prereq_val = re.sub(r'^需\s*', '', parts[0], count=1)
            parts = parts[1:]
        text, effect = split_text_effect(parts)
        return mk_skill(name, level=infer_level(price), price=price, branch=branch,
                        prerequisite=prereq_val, text=text, effect=effect)

    basic = [
        make(10, 11, 13, branch='基礎槍術'),
        make(14, 15, 17, branch='基礎槍術'),
        make(18, 19, 21, branch='基礎槍術'),
    ]
    applied = [
        make(24, 25, 26, True, '基礎槍術運用'),
        make(27, 28, 29, True, '基礎槍術運用'),
        make(30, 31, 32, True, '基礎槍術運用'),
        make(33, 34, 35, True, '基礎槍術運用'),
        make(36, 37, 38, True, '基礎槍術運用'),
        make(39, 40, 41, True, '基礎槍術運用'),
        make(42, 43, 53, True, '基礎槍術運用'),
    ]
    return dict(prerequisite=None, oncePrice=once_price, summary=summary,
                sections=[
                    skills_sec('技能', [base]),
                    prose_sec('基礎槍術', basic_intro),
                    skills_sec('基礎槍術', basic),
                    prose_sec('基礎槍術運用', apply_intro),
                    skills_sec('基礎槍術運用', applied),
                ])


def b_清河戈術(d):
    d.skip(1)
    prereq = d.B(2, '先決條件')
    summary = d.T([3, 4])
    headers = [5, 10, 15, 20, 24, 29]
    skills = []
    for i, hn in enumerate(headers):
        end = headers[i + 1] - 1 if i + 1 < len(headers) else 32
        raw = d.B(hn)
        m = re.match(r'^(.+?)\s*（\s*(' + PRICE + r')\s*）\s*$', raw)
        assert m, (hn, raw)
        name, price = m.group(1).strip(), m.group(2).strip()
        parts = [d.B(n) for n in range(hn + 1, end + 1)]
        skill_prereq = None
        cost = None
        kept = []
        for p in parts:
            if re.match(r'^先決條件\s*[：:]', p):
                val = slabel(p, '先決條件')
                mm = re.match(r'^(.*?)[，,]\s*消耗\s*[：:]?\s*(.*)$', val)
                if mm:
                    skill_prereq = mm.group(1).strip() or None
                    cost = mm.group(2).strip() or None
                else:
                    skill_prereq = val.strip() or None
            else:
                kept.append(p)
        text, effect = split_text_effect(kept)
        skills.append(mk_skill(name, level=infer_level(price), price=price,
                               cost=cost, prerequisite=skill_prereq,
                               text=text, effect=effect))
    return dict(prerequisite=prereq, oncePrice=None, summary=summary,
                sections=[skills_sec('技能', skills)])


def b_焚城槍法(d):
    d.skip(1)
    summary = d.B(2)
    prerequisite = d.B(3, '前提')
    rules = d.T([4, 5, 6, 7])
    heads = [(8, '自訂', 9, 11), (12, 'D', 13, 29), (30, 'C', 31, 52),
             (53, 'B', 54, 68), (70, 'A', 71, 82)]
    rows = []
    for hn, lv, a, b in heads:
        raw = d.B(hn)
        m = re.match(r'^(.+?)\s*[：:]+\s*(' + PRICE_OR_NUM + r')$', raw)
        assert m, (hn, raw)
        name, price = m.group(1).strip(), m.group(2).strip()
        parts = []
        for n in range(a, b + 1):
            t = d.B(n)
            if STRUCT_RE.fullmatch(t):
                d.omit(n, '裝飾分隔線')
            else:
                parts.append(t)
        rows.append(mk_row(lv, name, price, join_parts(parts)))
    d.omit(69, '裝飾分隔線')
    sh = [(83, 85), (86, 90), (91, 93), (94, 97), (98, 100), (101, 105)]
    skills = []
    for hn, end in sh:
        raw = d.B(hn)
        m = re.match(r'^(.+?)\s+(' + PRICE + r')$', raw)
        assert m, (hn, raw)
        name, price = m.group(1).strip(), m.group(2).strip()
        parts = [d.B(n) for n in range(hn + 1, end + 1)]
        text, effect = split_text_effect(parts)
        skills.append(mk_skill(name, level=infer_level(price), price=price,
                               branch='應用技', text=text, effect=effect))
    return dict(prerequisite=prerequisite, oncePrice=None, summary=summary,
                sections=[
                    prose_sec('焚城槍法', rules),
                    levels_sec(rows),
                    skills_sec('應用技', skills),
                ])


def b_盤蛇七衝陣(d):
    d.skip(1)
    once_price = d.B(2)
    summary = d.B(3)
    prerequisite = d.B(4, '前提')
    base = mk_skill(d.name, level=infer_level(once_price), price=once_price,
                    branch=None, effect=d.T([5, 6]))
    headers = [(7, 8), (12, 13), (18, 19), (24, 25), (30, 31), (37, 38), (44, 45)]
    skills = [base]
    for i, (nh, ph) in enumerate(headers):
        end = headers[i + 1][0] - 1 if i + 1 < len(headers) else 55
        name = d.B(nh).strip().rstrip('：:').strip()
        price = d.B(ph)
        parts = [d.B(n) for n in range(ph + 1, end + 1)]
        prereq = None
        kept = []
        for p in parts:
            if re.match(r'^先決\s*[：:]', p):
                prereq = slabel(p, '先決')
            else:
                kept.append(p)
        text, effect = split_text_effect(kept)
        skills.append(mk_skill(name, level=infer_level(price), price=price,
                               prerequisite=prereq, text=text, effect=effect))
    return dict(prerequisite=prerequisite, oncePrice=once_price, summary=summary,
                sections=[skills_sec('技能', skills)])


def b_花飛舞槍訣(d):
    title_line = d.B(1)
    m = re.search(r'(' + PRICE + r')', title_line)
    assert m, title_line
    once_price = m.group(1)
    summary = d.T([2, 3, 4])
    base = mk_skill(d.name, level=infer_level(once_price), price=once_price,
                    effect=d.T([5, 6, 7, 8]))
    headers = [9, 13, 18, 22, 26, 30, 35, 39]
    skills = [base]
    for i, hn in enumerate(headers):
        end = headers[i + 1] - 1 if i + 1 < len(headers) else 42
        name, price = split_header_space(d.B(hn))
        assert name and price, (hn, d.bm[hn])
        parts = [d.B(n) for n in range(hn + 1, end + 1)]
        prereq = None
        if parts and re.match(r'^需要\s*[：:]', parts[0]):
            prereq = slabel(parts[0], '需要')
            parts = parts[1:]
        text, effect = split_text_effect(parts)
        skills.append(mk_skill(name, level=infer_level(price), price=price,
                               prerequisite=prereq, text=text, effect=effect))
    return dict(prerequisite=None, oncePrice=once_price, summary=summary,
                sections=[skills_sec('技能', skills)])


def b_龍王槍術(d):
    title_line = d.B(1)
    m = re.search(r'([A-Za-zＡ-Ｚ]\s*[＋+]\s*[0-9０-９]+)', title_line)
    assert m, title_line
    once_price = m.group(1)
    summary = d.T([2, 3, 4, 5])

    # 月兔
    d.B(6)
    n7 = d.B(7)
    price1 = d.B(8)
    cost1 = d.B(9, '消耗能量')
    action1 = d.B(10, '動作')
    note1 = d.B(11, '類別')
    st1 = d.strays_after(11)
    eff1 = join_parts(st1 + [d.B(12), d.B(13), d.B(14)])
    # 霧雨
    d.B(15)
    n16 = d.B(16)
    price2 = d.B(17)
    cost2 = d.B(18, '消耗能量')
    action2 = d.B(19, '動作')
    note2 = d.B(20, '類別')
    eff2 = d.T([21, 22, 23, 24, 25])
    # 即望
    d.B(26)
    n27 = d.B(27)
    price3 = d.B(28)
    cost3 = d.B(29, '消耗能量')
    action3 = d.B(30, '動作')
    note3 = d.B(31, '類別')
    eff3 = d.T([32, 33, 34, 35, 36])
    skills = [
        mk_skill('月兔', level=infer_level(price1), price=price1, cost=cost1,
                 action=action1, note=note1, text=n7, effect=eff1),
        mk_skill('霧雨', level=infer_level(price2), price=price2, cost=cost2,
                 action=action2, note=note2, text=n16, effect=eff2),
        mk_skill('即望', level=infer_level(price3), price=price3, cost=cost3,
                 action=action3, note=note3, text=n27, effect=eff3),
    ]
    return dict(prerequisite=None, oncePrice=once_price, summary=summary,
                sections=[skills_sec('技能', skills)])


def b_將技(d):
    d.skip(1)
    units = d.split_block(2)
    assert len(units) == 22, len(units)
    summary = units[0]
    prerequisite = slabel(units[1], '需求')

    def sh(u, flavor_i=None):
        m = re.match(r'^(.+?)\s*[：:]\s*(' + PRICE + r')\s*(.*)$', u)
        assert m, u
        name, price, rest = m.group(1), m.group(2), m.group(3).strip()
        if not rest and flavor_i is not None:
            rest = units[flavor_i]
        return name, price, rest

    out = []
    # 一擊
    nm, pr, flavor = sh(units[2])
    out.append(mk_skill(nm, level=infer_level(pr), price=pr, text=flavor,
                        effect=join_parts([units[3], units[4]])))
    # 氣旋
    nm, pr, _ = sh(units[5])
    out.append(mk_skill(nm, level=infer_level(pr), price=pr, text=units[6],
                        effect=units[7]))
    # 拖刀
    nm, pr, flavor = sh(units[8])
    out.append(mk_skill(nm, level=infer_level(pr), price=pr, text=flavor,
                        effect=join_parts([units[9], units[10]])))
    # 連刺
    nm, pr, flavor = sh(units[11])
    out.append(mk_skill(nm, level=infer_level(pr), price=pr, text=flavor,
                        effect=join_parts([units[12], units[13]])))
    # 大喝
    nm, pr, flavor = sh(units[14])
    out.append(mk_skill(nm, level=infer_level(pr), price=pr, text=flavor,
                        effect=join_parts([units[15], units[16], units[17]])))
    # 挑斬
    nm, pr, flavor = sh(units[18])
    out.append(mk_skill(nm, level=infer_level(pr), price=pr, text=flavor,
                        effect=units[19]))
    # 亂舞
    nm, pr, flavor = sh(units[20])
    out.append(mk_skill(nm, level=infer_level(pr), price=pr, text=flavor,
                        effect=units[21]))
    return dict(prerequisite=prerequisite, oncePrice=None, summary=summary,
                sections=[skills_sec('技能', out)])


def b_示現流(d):
    d.skip(1)
    t2 = d.B(2)
    m = re.search(r'價格\s*[：:]\s*(.*?)\s*前置\s*[：:]', t2)
    assert m, t2
    once_price = m.group(1).strip()
    m = re.search(r'前置\s*[：:]\s*(.*?)\s*描述\s*[：:]', t2)
    assert m, t2
    prerequisite = m.group(1).strip()
    m = re.search(r'描述\s*[：:]\s*(.*)$', t2)
    assert m, t2
    summary = m.group(1).strip()
    base = mk_skill('示現流', level=infer_level(once_price), price=once_price,
                    prerequisite=prerequisite, effect=d.B(3, '效果'))
    d.skip(4)

    headers = [5, 6, 7, 8]
    skills = []
    for i, hn in enumerate(headers):
        end = headers[i + 1] - 1 if i + 1 < len(headers) else 8
        raw = d.B(hn)
        m = re.match(r'^(.+?)\s+(' + PRICE + r')\s*(.*)$', raw)
        assert m, (hn, raw)
        name, price, rest = m.group(1).strip(), m.group(2).strip(), m.group(3).strip()
        prereq = None
        mm = re.match(r'^前置\s*[：:]\s*(.*?)\s+(?=(?:標準動作|整輪動作|迅捷動作|移動動作|自由動作|反射動作).*$)', rest)
        if mm:
            prereq = mm.group(1).strip()
            rest = rest[mm.end():].strip()
        flavor, effect = None, rest
        mm = re.match(r'^(.*?)\s*((?:標準動作|整輪動作|迅捷動作|移動動作|自由動作|反射動作).*)$', rest)
        if mm and mm.group(1).strip():
            flavor, effect = mm.group(1).strip(), mm.group(2).strip()
        elif re.match(r'^(?:標準動作|整輪動作|迅捷動作|移動動作|自由動作|反射動作)', rest):
            flavor, effect = None, rest
        skills.append(mk_skill(name, level=infer_level(price), price=price,
                               prerequisite=prereq, text=flavor, effect=effect))
    return dict(prerequisite=prerequisite, oncePrice=once_price, summary=summary,
                sections=[skills_sec('技能', [base]), skills_sec('技能樹', skills)])


def b_程咬金三板斧(d):
    d.skip(1)
    summary = d.T([2, 3, 4, 5])
    base_heads = [6, 10, 13]
    out = []
    for i, hn in enumerate(base_heads):
        end = base_heads[i + 1] - 1 if i + 1 < len(base_heads) else 16
        raw = d.B(hn)
        m = re.match(r'^(.+?)\s*（\s*(' + PRICE_OR_NUM + r')\s*）\s*$', raw)
        assert m, (hn, raw)
        name, price = m.group(1).strip(), m.group(2).strip()
        parts = [d.B(n) for n in range(hn + 1, end + 1)]
        text, effect = split_text_effect(parts)
        out.append(mk_skill(name, level=infer_level(price), price=price,
                            text=text, effect=effect))
    evolve_rules = d.T([17, 18])
    # 三次進化：支付 …，你的 A 進化爲 B。
    for ph, rest_nums, eff_nums in [(19, (20,), (21, 22)),
                                    (23, (23,), (24, 25, 26)),
                                    (27, (27,), (28, 29))]:
        raw = d.B(ph)
        if ph == 19:
            price = re.sub(r'^支付\s+', '', raw).strip()
            mapping = d.B(rest_nums[0])
        else:
            m = re.match(r'^支付\s*(.*?)\s*[，,]\s*(.*)$', raw)
            assert m, (ph, raw)
            price, mapping = m.group(1).strip(), m.group(2).strip()
        mm = re.match(r'^你的(.+?)進化爲(.+?)。$', mapping)
        assert mm, (ph, mapping)
        old, new = mm.group(1), mm.group(2)
        effect = d.T(eff_nums)
        out.append(mk_skill(new, level=infer_level(price), price=price,
                            branch='進化', prerequisite=old, text=mapping,
                            effect=effect))
    upgrades = [x for x in out if x.get('branch') == '進化']
    base = [x for x in out if x.get('branch') != '進化']
    return dict(prerequisite=None, oncePrice=None, summary=summary,
                sections=[skills_sec('技能', base), prose_sec('進化', evolve_rules),
                          skills_sec('進化', upgrades)])


def b_雲耀太刀(d):
    title_line = d.B(1)
    m = re.match(r'^(.+?)\s+(' + PRICE + r')\s*$', title_line)
    assert m, title_line
    skill_name, once_price = m.group(1).strip(), m.group(2).strip()
    prerequisite = d.B(2, '前提')
    summary = d.T([3, 4])
    sk = mk_skill(skill_name, level=infer_level(once_price), price=once_price,
                  effect=d.T([5, 6]))
    return dict(prerequisite=prerequisite, oncePrice=once_price, summary=summary,
                sections=[skills_sec('技能', [sk])])


def b_魚龍大活殺(d):
    d.skip(1)
    summary = d.T([2, 3, 5])
    prerequisite = d.B(4, '強化前提')
    raw6 = d.B(6)
    m = re.match(r'^【架勢】\s*[：:]\s*(' + PRICE + r')\s*(.*)$', raw6)
    assert m, raw6
    stance_price, stance_note = m.group(1).strip(), m.group(2).strip()
    stance = mk_skill('架勢', level=infer_level(stance_price), price=stance_price,
                      note=stance_note, effect=d.T([7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18]))
    d.skip(19)

    headers = [20, 27, 33, 43, 49, 56, 62, 69, 74, 81, 89]
    skills = []
    for i, hn in enumerate(headers):
        end = headers[i + 1] - 1 if i + 1 < len(headers) else 96
        raw = d.B(hn)
        name, price, _ = split_header_colon(raw)
        assert name and price, (hn, raw)
        parts = [d.B(n) for n in range(hn + 1, end + 1)]
        prereq = None
        kept = []
        for p in parts:
            mm = re.match(r'^(?:強化前提|前提)\s*[：:]\s*(.*)$', p)
            if mm and prereq is None:
                prereq = mm.group(1).strip()
            else:
                kept.append(p)
        text, effect = split_text_effect(kept)
        skills.append(mk_skill(name, level=infer_level(price), price=price,
                               prerequisite=prereq, text=text, effect=effect))
    return dict(prerequisite=prerequisite, oncePrice=None, summary=summary,
                sections=[skills_sec('架勢', [stance]), skills_sec('招式', skills)])


def b_九曜極速(d):
    d.skip(1)
    summary = d.B(2)
    special = d.B(3, '特殊')
    levels = [
        ('4', 'D', '6', [8, 9, 10, 11, 12], [5, 7]),
        ('13', 'C', '15', [16, 17, 18, 19, 20], [14]),
        ('21', 'B', '23', [24, 25, 26, 27, 28], [22]),
        ('29', 'A', '31', [32, 33, 34, 35], [30]),
    ]
    rows = []
    for hn, lv, pn, body, omits in levels:
        label = d.B(int(hn))
        price = d.B(int(pn), '價格')
        for n in omits:
            d.omit(n, '裝飾分隔線或效果欄位標題')
        rows.append(mk_row(lv, label, price, d.T(body)))
    return dict(prerequisite=None, oncePrice=None, summary=summary,
                sections=[prose_sec('特殊', special), levels_sec(rows)])


def b_天位力量(d):
    d.skip(1)
    summary = d.T([2, 3])
    rows = []
    for label_n, price_lab_n, price_n, body_nums, _omit_n in [
        (4, 5, 6, list(range(7, 24)), 5),
        (24, 25, 26, list(range(27, 44)), 25),
    ]:
        label = d.B(label_n)
        price = d.B(price_n)
        d.omit(price_lab_n, '價格欄位標題')
        rows.append(mk_row(infer_level(price), label, price, d.T(body_nums)))
    return dict(prerequisite=None, oncePrice=None, summary=summary,
                sections=[levels_sec(rows)])


def b_天魔功(d):
    d.skip(1)
    summary = join_parts([d.B(2, '簡介'), d.B(3), d.B(4)])
    corruption = join_parts([d.B(5, '墮落值')] + [d.B(n) for n in range(6, 14)])
    lv_specs = [
        (14, 15, 16, 17, list(range(18, 32)), 'D'),
        (32, 33, 34, 35, list(range(36, 47)), 'C'),
        (47, 48, 49, 50, list(range(51, 62)), 'B'),
        (62, 63, 64, 65, list(range(66, 74)), 'A'),
        (74, 75, 76, 77, list(range(78, 84)), 'S'),
    ]
    rows = []
    for hn, pn, rn, dash, body, lv in lv_specs:
        label = d.B(hn)
        price = d.B(pn, '價格')
        prereq_full = d.B(rn)
        d.omit(dash, '裝飾分隔線')
        rows.append(mk_row(lv, label, price, join_parts([prereq_full] + [d.B(n) for n in body])))

    skills = []
    # 天魔蝕界
    unlock = d.B(84)
    m = re.search(r'(' + PRICE + r')', unlock)
    assert m, unlock
    name = '天魔蝕界'
    effect = join_parts([slabel(d.B(85), name)] + [d.B(n) for n in range(86, 96)])
    skills.append(mk_skill(name, level=infer_level(m.group(1)), price=m.group(1),
                           text=unlock, effect=effect))

    # 天魔蝕肉
    d.B(96)
    price = d.B(97, '價格')
    prereq = d.B(98, '前提')
    d.omit(99, '裝飾分隔線')
    skills.append(mk_skill('天魔蝕肉', level=infer_level(price), price=price,
                           branch='天魔勁進階', prerequisite=prereq,
                           text=d.B(100), effect=d.T(list(range(101, 112)))))

    # 天魔蝕魂
    d.omit(112, '進階標題')
    prereq = d.B(113, '前提')
    price = d.B(114, '價格')
    skills.append(mk_skill('天魔蝕魂', level=infer_level(price), price=price,
                           branch='天魔勁進階', prerequisite=prereq,
                           effect=d.T(list(range(115, 122)))))

    # 天魔極樂
    raw122 = d.B(122)
    m = re.match(r'^(.+?)（', raw122)
    name = m.group(1).strip()
    price = d.B(123, '價格')
    prereq = d.B(124, '前提')
    skills.append(mk_skill(name, level=infer_level(price), price=price,
                           branch='天魔功招式', prerequisite=prereq,
                           text=d.B(125), effect=d.T(list(range(126, 132)))))

    # 魔龍皇拳
    raw132 = d.B(132)
    m = re.match(r'^(.+?)（', raw132)
    name = m.group(1).strip()
    intro = d.T([133, 134])
    price = d.B(135, '習得')
    skills.append(mk_skill(name, level=infer_level(price), price=price,
                           branch='天魔功招式', text=intro,
                           effect=d.T(list(range(136, 155)))))

    # 魔龍皇拳・掌握
    raw155 = d.B(155)
    m = re.match(r'^掌握\s*[：:]\s*(' + PRICE + r')$', raw155)
    assert m, raw155
    price = m.group(1).strip()
    skills.append(mk_skill('魔龍皇拳・掌握', level=infer_level(price), price=price,
                           branch='魔龍皇拳', effect=d.T(list(range(156, 177)))))

    # 魔龍皇拳・三絕式
    d.omit(177, '三絕式標題')
    d.omit(178, '三絕式價格標題（已入各招式 note）')
    tri = [
        (179, 180, 181, list(range(182, 191)), '轟雷赤帝衝', False),
        (191, 192, 193, list(range(194, 202)), '天魔大滅絕', True),
        (202, 203, 204, list(range(205, 223)), '魔龍幻化', True),
    ]
    for hn, rn, first, rest, name, all_effect in tri:
        d.B(hn)
        prereq = d.B(rn, '前提')
        if all_effect:
            text, effect = None, join_parts([d.B(first)] + [d.B(n) for n in rest])
        else:
            text, effect = split_text_effect([d.B(first)] + [d.B(n) for n in rest])
        skills.append(mk_skill(name, level='A', price='A+8000',
                               branch='魔龍皇拳・三絕式', prerequisite=prereq,
                               note='每一式都要 A+8000', text=text, effect=effect))

    return dict(prerequisite=None, oncePrice=None, summary=summary,
                sections=[
                    prose_sec('墮落值', corruption),
                    levels_sec(rows),
                    skills_sec('技能', skills),
                ])


def b_皇璽劍印(d):
    d.skip(1)
    summary = d.B(2)
    prerequisite = d.B(5, '需求')
    specs = [
        (3, 4, 6, list(range(7, 10)), 'D'),
        (10, 11, 12, list(range(13, 18)), 'C'),
        (18, 19, 20, list(range(21, 29)), 'B'),
        (29, 30, 31, list(range(32, 37)), 'A'),
    ]
    rows = []
    for hn, pn, effh, body, lv in specs:
        label = d.B(hn).strip().rstrip('：:').strip()
        price = d.B(pn, '價格')
        d.omit(effh, '效果欄位標題')
        rows.append(mk_row(lv, label, price, d.T(body)))
    return dict(prerequisite=prerequisite, oncePrice=None, summary=summary,
                sections=[levels_sec(rows)])


def b_紫微玄鑑(d):
    d.skip(1)
    summary = d.B(2)
    prerequisite = d.B(3, '需求')
    specs = [
        (4, 5, 6, 7, list(range(8, 15)), 'D'),
        (15, 16, 17, 18, list(range(19, 29)), 'C'),
        (29, 30, 31, 32, list(range(33, 37)), 'B'),
        (37, 38, 39, 40, list(range(41, 49)), 'A'),
        (49, 50, 51, 52, list(range(53, 60)), 'S'),
    ]
    rows = []
    for hn, sep, pn, effh, body, lv in specs:
        label = d.B(hn)
        d.omit(sep, '裝飾分隔線')
        price = d.B(pn, '價格')
        d.omit(effh, '效果欄位標題')
        rows.append(mk_row(lv, label, price, d.T(body)))
    return dict(prerequisite=prerequisite, oncePrice=None, summary=summary,
                sections=[levels_sec(rows)])


BUILDERS = {
    'jiyi_六合槍': b_六合槍,
    'jiyi_槍法掌握': b_槍法掌握,
    'jiyi_清河戈術': b_清河戈術,
    'jiyi_焚城槍法': b_焚城槍法,
    'jiyi_盤蛇七衝陣': b_盤蛇七衝陣,
    'jiyi_花飛舞槍訣': b_花飛舞槍訣,
    'jiyi_龍王槍術『怪奇談』': b_龍王槍術,
    'jiyi_將技': b_將技,
    'jiyi_示現流': b_示現流,
    'jiyi_程咬金三板斧': b_程咬金三板斧,
    'jiyi_雲耀太刀': b_雲耀太刀,
    'jiyi_魚龍大活殺': b_魚龍大活殺,
    'jiyi_九曜極速（身法）': b_九曜極速,
    'jiyi_天位力量': b_天位力量,
    'jiyi_天魔功（心法）': b_天魔功,
    'jiyi_皇璽劍印': b_皇璽劍印,
    'jiyi_紫微玄鑑（心法）': b_紫微玄鑑,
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
    if any('ref' in str(k) for k in []):
        pass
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
              'P', st['prose'], 'blocks', len(d.blocks), 'strays', len(d.strays),
              'summary', len(data['summary'] or ''), 'missing', missing,
              'straysMissing', stray_missing, 'omitted', len(d.omitted),
              'regex', len(hits), 'subbad', len(bad),
              'mdmiss', len(md['missing']), 'mdformat', len(md['missing_format']))
    print('TOTAL', len(results), 'bad', bad_count)
    # 供報告擷取；不另寫檔案。
    for id_, st in results.items():
        if st['mdv2_missing'] or st['omitted']:
            print('DETAIL', id_, 'mdmiss', st['mdv2_missing'], 'mdformat', st['mdv2_missing_format'],
                  'omitted', st['omitted'])
    if bad_count:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
