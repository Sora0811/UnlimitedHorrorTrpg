# -*- coding: utf-8 -*-
"""技藝批次 J1 建檔：parse_blocks → data/jiyi/<id>.json

玩家文字一律取自原文 blocks（build.rule_digest.parse_blocks）；只有瘋狂的子彈
另收 parse_strays 的一段游離文字。只去欄位前綴，不摘要、不改字、不補規則。
無 REG、不寫 ref。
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

SRC = '資源/技藝/'
OUT_DIR = os.path.join(ROOT, 'data', 'jiyi')

PRICE_ATOM = r'(?:AA|BB|CC|DD|[DCBAS])\s*[＋+]?\s*\d[\d,]*|\d[\d,]*'
PRICE_RE = re.compile(r'^(?:AA|BB|CC|DD|[DCBAS])\s*[＋+]?\s*\d[\d,]*|\d[\d,]*$')
META_RE = re.compile(
    r'^(價格|前提|前置|先決|要求|需求|動作|施展時間|能耗|消耗|射程|範圍|目標|'
    r'持續|持續時間|分類)\s*[：:]\s*(.*)$')
DESC_RE = re.compile(r'^描述\s*[：:]\s*(.*)$')
EFFECT_RE = re.compile(r'^(?:效果|招數效果)\s*[：:]\s*(.*)$')


def clean(t):
    return re.sub(r'[ \t]*[\r\n]+[ \t]*', ' ', t).strip()


def strip_if(text, label):
    m = re.match(r'^\s*' + re.escape(label) + r'\s*[：:]\s*', text)
    return text[m.end():] if m else text


def must_strip(text, label):
    m = re.match(r'^\s*' + re.escape(label) + r'\s*[：:]\s*', text)
    assert m, (label, text[:100])
    return text[m.end():]


def heading_label(s):
    return re.sub(r'\s*[：:]\s*$', '', s.strip()).strip()


def split_inline_price(s):
    """name：price / name price / name C+1000 招式 → (name, price)。"""
    t = s.strip()
    m = re.match(r'^(?P<n>.+?)\s*[：:，,]\s*(?P<p>' + PRICE_ATOM + r')\s*(?:招式)?$', t)
    if m:
        return m.group('n').strip(), m.group('p').strip()
    m = re.match(r'^(?P<n>.+?)\s+(?P<p>' + PRICE_ATOM + r')\s*(?:招式)?$', t)
    if m:
        return m.group('n').strip(), m.group('p').strip()
    return t, None


def split_price_first(s):
    """D+500 技能名 → (技能名, D+500)。"""
    m = re.match(r'^(?P<p>(?:AA|BB|CC|DD|[DCBAS])\s*[＋+]?\s*\d[\d,]*)\s+(?P<n>.+)$', s.strip())
    assert m, ('not price-first heading', s)
    return m.group('n').strip(), m.group('p').strip()


def split_paren_price(s):
    """技能名（ B+4000 ）： / 技能名 (D+500) → (技能名, 價格)。"""
    m = re.match(r'^(?P<n>.+?)\s*[（(]\s*(?P<p>' + PRICE_ATOM + r')\s*[）)]\s*[：:]?\s*$', s.strip())
    assert m, ('not paren price heading', s)
    return m.group('n').strip(), m.group('p').strip()


def level_from_price(price):
    if not price:
        return None
    p = re.sub(r'\s+', '', price).replace('＋', '+')
    m = re.match(r'^(AA|BB|CC|DD|[DCBAS])', p)
    return m.group(1) if m else None


def make_skill(name, level=None, price=None, branch=None, action=None, cost=None,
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


def parse_skill(pg, name_idx, end, name, price=None, level=None, content_start=None,
                branch=None, effect_no_colon=False, prerequisite_override=None):
    start = content_start if content_start is not None else name_idx + 1
    content = [(j, pg.b(j)) for j in range(start, end + 1)]
    effect_pos = None
    for k, (j, s) in enumerate(content):
        if EFFECT_RE.match(s):
            effect_pos = k
            break
        if effect_no_colon and s.startswith('效果'):
            effect_pos = k
            break
    pre = content if effect_pos is None else content[:effect_pos]
    eff = [] if effect_pos is None else content[effect_pos:]

    fields = {}
    text_parts = []
    for j, s in pre:
        m = META_RE.match(s)
        if m:
            key, val = m.group(1), m.group(2).strip()
            if key in ('前提', '前置', '先決', '要求', '需求'):
                fields.setdefault('prerequisite', val)
            elif key == '動作' or key == '施展時間':
                fields.setdefault('action', val)
            elif key in ('能耗', '消耗'):
                fields.setdefault('cost', val)
            elif key == '射程':
                fields.setdefault('range', val)
            elif key == '範圍':
                fields.setdefault('area', val)
            elif key == '目標':
                fields.setdefault('target', val)
            elif key in ('持續', '持續時間'):
                fields.setdefault('duration', val)
            elif key == '分類':
                fields.setdefault('note', val)
            elif key == '價格':
                fields.setdefault('price', val)
            continue
        md = DESC_RE.match(s)
        if md:
            val = md.group(1).strip()
            if val:
                text_parts.append(val)
            continue
        text_parts.append(s)

    effect_parts = []
    for k, (j, s) in enumerate(eff):
        if k == 0:
            if effect_no_colon and s.startswith('效果'):
                effect_parts.append(s)
                continue
            m = EFFECT_RE.match(s)
            if m:
                val = m.group(1).strip()
                if val:
                    effect_parts.append(val)
                continue
        effect_parts.append(s)

    price = price if price is not None else fields.get('price')
    if level is None:
        level = level_from_price(price)
    prerequisite = prerequisite_override if prerequisite_override is not None else fields.get('prerequisite')
    return make_skill(
        name=name, level=level, price=price, branch=branch,
        action=fields.get('action'), cost=fields.get('cost'),
        range_=fields.get('range'), area=fields.get('area'),
        target=fields.get('target'), duration=fields.get('duration'),
        text='\n\n'.join(x for x in text_parts if x) or None,
        effect='\n\n'.join(x for x in effect_parts if x) or None,
        note=fields.get('note'), prerequisite=prerequisite,
    )


class Page:
    def __init__(self, rel):
        self.rel = rel
        self.blocks = [clean(t) for _, _, t in R.parse_blocks(SRC + rel)]
        self.strays = []
        for anchor, sub, pos, text in R.parse_strays(SRC + rel):
            self.strays.append({
                'anchor': anchor, 'sub': sub, 'pos': pos, 'text': clean(text),
            })
        self.used = set()
        self.used_strays = set()
        self.marks = []

    def b(self, n):
        return self.blocks[n - 1]

    def mark(self, a, b=None, dest=''):
        if b is None:
            b = a
        assert 1 <= a <= b <= len(self.blocks), (self.rel, a, b, len(self.blocks))
        overlap = self.used.intersection(range(a, b + 1))
        assert not overlap, (self.rel, 'overlap blocks', sorted(overlap), dest)
        self.used.update(range(a, b + 1))
        self.marks.append((a, b, dest))

    def mark_stray(self, i, dest=''):
        assert 0 <= i < len(self.strays)
        assert i not in self.used_strays, (self.rel, 'stray reused', i)
        self.used_strays.add(i)
        self.marks.append((('stray', i), None, dest))

    def text(self, a, b=None, first_label=None):
        if b is None:
            b = a
        parts = [self.b(n) for n in range(a, b + 1)]
        if first_label:
            parts[0] = strip_if(parts[0], first_label)
        return '\n\n'.join(x for x in parts if x)

    def assert_covered(self):
        missing = sorted(set(range(1, len(self.blocks) + 1)) - self.used)
        assert not missing, (self.rel, 'uncovered blocks', missing)
        missing_strays = sorted(set(range(len(self.strays))) - self.used_strays)
        assert not missing_strays, (self.rel, 'unused strays', missing_strays)

    def ranges(self):
        out = []
        ordered = sorted(
            self.marks,
            key=lambda x: (
                x[0] if isinstance(x[0], int) else 10**9,
                x[0][1] if isinstance(x[0], tuple) else -1,
            ),
        )
        for a, b, dest in ordered:
            if isinstance(a, tuple):
                out.append(('stray %s+%s' % (self.strays[a[1]]['anchor'], self.strays[a[1]]['sub']), dest))
                continue
            if out:
                last = out[-1][0]
                if (isinstance(last, tuple) and last[0] == '_range' and out[-1][1] == dest
                        and a == last[2] + 1):
                    out[-1] = (('_range', last[1], b), dest)
                    continue
            out.append((('_range', a, b), dest))
        res = []
        for r, dest in out:
            if isinstance(r, tuple) and r[0] == '_range':
                a, b = r[1], r[2]
                res.append((str(a) if a == b else '%d–%d' % (a, b), dest))
            else:
                res.append((r, dest))
        return res


def levels_section(rows, title='主體等級'):
    return {'kind': 'levels', 'title': title, 'rows': rows}


def features_section(items, title='特性詳述'):
    return {'kind': 'features', 'title': title, 'items': items}


def skills_section(title, items):
    return {'kind': 'skills', 'title': title, 'items': items}


def prose_section(title, text):
    return {'kind': 'prose', 'title': title, 'text': text}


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
# J1-01 亞馬遜生存技能
# ---------------------------------------------------------------------------
def build_yamaxun():
    rel = '任意武器/亞馬遜生存技能'
    pg = Page(rel)
    pg.mark(1, 1, '標題')
    pg.mark(2, 2, 'prose:可使用能量')
    secs = [prose_section('可使用能量', strip_if(pg.b(2), '可使用能量'))]

    tiers = [
        ('D+500 系列', 'D+500', 3, [
            (4, 12, 'Eye of Zeus （宙斯之眼）'),
            (13, 20, 'Critical Shot （臨界一擊）'),
            (21, 28, 'Dodge （躲避）'),
            (29, 36, 'Jab （猛刺）'),
            (37, 45, 'Power Strike （威力一擊）'),
        ]),
        ('C+1000 系列', 'C+1000', 46, [
            (47, 54, 'Avoid （消除）'),
            (55, 62, 'Penetrate （滲透）'),
            (63, 70, 'Fist of Ares （阿瑞斯之拳）'),
            (71, 78, 'Evade （規避）'),
            (79, 87, '刺爆（ Impale ）'),
        ]),
        ('B+2000 系列', 'B+2000', 88, [
            (89, 97, 'Pierce（刺穿）'),
        ]),
    ]
    for title, price, h, specs in tiers:
        pg.mark(h, h, 'skills:' + title)
        items = []
        for a, b, nm in specs:
            pg.mark(a, b, 'skill:' + nm)
            cs = 91 if nm == 'Pierce（刺穿）' else a + 1
            items.append(parse_skill(pg, a, b, nm, price=price,
                                     level=level_from_price(price), content_start=cs))
        secs.append(skills_section(title, items))
    data = doc('jiyi_亞馬遜生存技能', '亞馬遜生存技能', rel, None, None, None, '', secs)
    return pg, data


# ---------------------------------------------------------------------------
# J1-02 夜戰八方
# ---------------------------------------------------------------------------
def build_yezhan():
    rel = '任意武器/夜戰八方'
    pg = Page(rel)
    pg.mark(1, 1, '標題/skill name')
    pg.mark(2, 2, 'price')
    pg.mark(3, 5, 'skill')
    sk = parse_skill(pg, 1, 5, pg.b(1), price=strip_if(pg.b(2), '價格'), content_start=3)
    data = doc('jiyi_夜戰八方', '夜戰八方', rel, None, sk['prerequisite'], sk['price'], '',
               [skills_section('技能', [sk])])
    return pg, data


# ---------------------------------------------------------------------------
# J1-03 宇宙破壞拳
# ---------------------------------------------------------------------------
def build_yuzhou():
    rel = '任意武器/宇宙破壞拳'
    pg = Page(rel)
    pg.mark(1, 12, 'skill')
    sk = parse_skill(pg, 1, 12, pg.b(1), content_start=2)
    data = doc('jiyi_宇宙破壞拳', '宇宙破壞拳', rel, None, sk['prerequisite'],
               sk['price'], '', [skills_section('技能', [sk])])
    return pg, data


# ---------------------------------------------------------------------------
# J1-04 止戈流
# ---------------------------------------------------------------------------
def build_zhige():
    rel = '任意武器/止戈流'
    pg = Page(rel)
    pg.mark(1, 1, '標題')
    pg.mark(2, 2, 'oncePrice')
    pg.mark(3, 3, 'essence')
    pg.mark(4, 4, 'prerequisite')
    pg.mark(5, 5, 'traits')
    pg.mark(6, 6, 'skill tree')
    pg.mark(7, 9, 'summary')
    pg.mark(10, 12, 'features')
    trait_names = [x.strip() for x in re.split(r'[；;，,]', strip_if(pg.b(5), '特性')) if x.strip()]
    traits = [{'name': n, 'rank': '無'} for n in trait_names]
    feats = []
    for nm, j in zip(trait_names, [10, 11, 12]):
        feats.append({'name': nm, 'level': 'B', 'rank': '無', 'text': strip_if(pg.b(j), nm)})
    row = {
        'level': 'B', 'label': '技藝：止戈流', 'price': 'B+4000', 'pool': None,
        'trees': [strip_if(pg.b(6), '技能樹')], 'traits': traits,
        'special': None, 'text': None,
    }
    secs = [levels_section([row]), features_section(feats)]
    specs = [(13, 19, '止戈流：開陣', None, None),
             (20, 26, '止戈流：真陣', None, None)]
    items = []
    for a, b, nm, price, lv in specs:
        pg.mark(a, b, 'skill:' + nm)
        items.append(parse_skill(pg, a, b, nm, price=price, level=lv, content_start=a + 1))
    secs.append(skills_section('止戈流技能樹', items))
    pg.mark(27, 27, 'prose:普通招式')
    secs.append(prose_section('普通招式', strip_if(pg.b(27), '普通招式')))
    items2 = []
    for a, b, nm in [(28, 35, '止戈流：鬼破'), (36, 42, '止戈流：星流'),
                     (43, 49, '止戈流：月痕'), (50, 56, '止戈流：日殞'),
                     (57, 60, '止戈流：破日'), (61, 66, '止戈流：天誓')]:
        pg.mark(a, b, 'skill:' + nm)
        items2.append(parse_skill(pg, a, b, nm, price='C+1000', level='C', content_start=a + 1))
    secs.append(skills_section('普通招式', items2))
    data = doc('jiyi_止戈流', '止戈流', rel, strip_if(pg.b(3), '本質'),
               strip_if(pg.b(4), '前提'), strip_if(pg.b(2), '價格'),
               pg.text(7, 9, '描述'), secs)
    return pg, data


# ---------------------------------------------------------------------------
# J1-05 無明神風流
# ---------------------------------------------------------------------------
def build_wuming():
    rel = '任意武器/無明神風流'
    pg = Page(rel)
    pg.mark(1, 1, '標題')
    pg.mark(2, 2, 'oncePrice')
    pg.mark(3, 3, 'summary')
    pg.mark(4, 4, 'prerequisite')
    secs = []
    for nm, j in [('心化虛無', 5), ('招如清光', 6), ('劍爲神風', 7), ('四神奧義', 8)]:
        pg.mark(j, j, 'prose:' + nm)
        secs.append(prose_section(nm, strip_if(pg.b(j), nm)))
    specs = [(9, 11, '蛟'), (12, 15, '蜃'), (16, 19, '朱雀（南）'),
             (20, 23, '白虎（西）'), (24, 27, '玄武（北）'),
             (28, 31, '青龍（東）'), (32, 34, '黃龍')]
    items = []
    for a, b, nm in specs:
        pg.mark(a, b, 'skill:' + nm)
        nm2, price = split_inline_price(pg.b(a))
        assert nm2 == nm, (rel, a, nm2, nm)
        items.append(parse_skill(pg, a, b, nm, price=price, content_start=a + 1))
    secs.append(skills_section('四神奧義', items))
    data = doc('jiyi_無明神風流', '無明神風流', rel, None,
               strip_if(pg.b(4), '強化前提'), strip_if(pg.b(2), '價格'),
               pg.b(3), secs)
    return pg, data


# ---------------------------------------------------------------------------
# J1-06 藏劍術
# ---------------------------------------------------------------------------
def build_cangjian():
    rel = '任意武器/藏劍術'
    pg = Page(rel)
    pg.mark(1, 9, 'skill')
    sk = parse_skill(pg, 1, 9, pg.b(1), price=strip_if(pg.b(2), '價格'), content_start=3)
    data = doc('jiyi_藏劍術', '藏劍術', rel, None, sk['prerequisite'], sk['price'], '',
               [skills_section('技能', [sk])])
    return pg, data


# ---------------------------------------------------------------------------
# J1-07 龍虎連擊式
# ---------------------------------------------------------------------------
def build_longhu():
    rel = '任意武器/龍虎連擊式'
    pg = Page(rel)
    pg.mark(1, 1, '標題')
    pg.mark(2, 3, 'summary')
    pg.mark(4, 8, 'skill:虎牙破斬')
    pg.mark(9, 11, 'skill:虎牙連斬')
    items = []
    nm, price = split_price_first(pg.b(4))
    items.append(parse_skill(pg, 4, 8, nm, price=price, content_start=5))
    nm, price = split_price_first(pg.b(9))
    items.append(parse_skill(pg, 9, 11, nm, price=price, content_start=10))
    data = doc('jiyi_龍虎連擊式', '龍虎連擊式', rel, None, None, None,
               pg.text(2, 3), [skills_section('技能', items)])
    return pg, data


# ---------------------------------------------------------------------------
# J1-08 杯弓蛇影箭
# ---------------------------------------------------------------------------
def build_beigong():
    rel = '弓箭類/杯弓蛇影箭'
    pg = Page(rel)
    pg.mark(1, 1, '標題')
    pg.mark(2, 10, 'summary')
    rows = []
    for h, a, b in [(11, 12, 13), (14, 15, 17), (18, 19, 20), (21, 22, 23)]:
        m = re.match(r'^([DCBAS])\s*級\s*[：:]\s*([＋+]?\s*\d+)\s*$', pg.b(h))
        assert m, (rel, h, pg.b(h))
        level = m.group(1)
        amount = re.sub(r'\s+', '', m.group(2))
        price = level + amount
        pg.mark(h, h, 'levels:' + level)
        pg.mark(a, b, 'level text:' + level)
        rows.append({
            'level': level, 'label': heading_label(pg.b(h)), 'price': price,
            'pool': None, 'trees': [], 'traits': [], 'special': None,
            'text': pg.text(a, b),
        })
    data = doc('jiyi_杯弓蛇影箭', '杯弓蛇影箭', rel, None, None, None,
               pg.text(2, 10), [levels_section(rows)])
    return pg, data


# ---------------------------------------------------------------------------
# J1-09 翎羽門派
# ---------------------------------------------------------------------------
def build_lingyu():
    rel = '弓箭類/翎羽門派'
    pg = Page(rel)
    pg.mark(1, 1, '標題')
    pg.mark(2, 2, 'essence')
    pg.mark(3, 3, 'prerequisite')
    pg.mark(4, 4, 'summary')

    pg.mark(5, 5, 'prose title:門派教義')
    pg.mark(6, 6, 'prose:門派教義')
    pg.mark(7, 7, 'prose title:門派典籍')
    pg.mark(8, 19, 'prose:門派典籍')
    pg.mark(20, 22, 'prose:特殊')
    pg.mark(23, 26, 'prose:限制')
    secs = [
        prose_section(pg.b(5), pg.b(6)),
        prose_section(pg.b(7), pg.text(8, 19)),
        prose_section('特殊', pg.text(20, 22, '特殊')),
        prose_section('限制', pg.text(23, 26, '限制')),
    ]

    pg.mark(27, 27, 'skills:弓術篇')
    specs = [(28, 42, '藤葛'), (43, 54, '梨花'), (55, 64, '芭蕉'),
             (65, 74, '倦鳥'), (75, 85, '火蜥'), (86, 95, '夜狼')]
    items = []
    for a, b, nm in specs:
        pg.mark(a, b, 'skill:' + nm)
        items.append(parse_skill(pg, a, b, nm, content_start=a + 1))
    secs.append(skills_section(heading_label(pg.b(27)), items))

    pg.mark(96, 97, 'prose:輔助篇')
    secs.append(prose_section(heading_label(pg.b(96)), strip_if(pg.b(97), '描述')))

    pg.mark(98, 163, 'skills:輔助篇')
    specs2 = [(98, 111, '風馳篇'), (112, 125, '發勁篇'), (126, 140, '馴鷹篇'),
              (141, 152, '弓術篇'), (153, 163, '凝神篇')]
    items2 = []
    for a, b, nm in specs2:
        items2.append(parse_skill(pg, a, b, nm, content_start=a + 1))
    secs.append(skills_section(heading_label(pg.b(96)), items2))

    pg.mark(164, 167, 'prose:十面埋伏')
    secs.append(prose_section('十面埋伏', pg.text(164, 167)))

    specs3 = [(168, 177, '凍霜寒陷阱'), (178, 187, '熒火蟲陷阱'),
              (188, 197, '綠蛛絲陷阱'), (198, 207, '噬魔草陷阱'),
              (208, 217, '赤蠍粉陷阱'), (218, 227, '火油桐陷阱')]
    pg.mark(168, 227, 'skills:十面埋伏')
    items3 = []
    for a, b, nm in specs3:
        items3.append(parse_skill(pg, a, b, nm, content_start=a + 1,
                                  effect_no_colon=(nm == '赤蠍粉陷阱')))
    secs.append(skills_section('十面埋伏', items3))

    data = doc('jiyi_翎羽門派', '翎羽門派', rel, strip_if(pg.b(2), '本質'),
               strip_if(pg.b(3), '前提'), None, strip_if(pg.b(4), '描述'), secs)
    return pg, data


# ---------------------------------------------------------------------------
# J1-10 TWO-HAND MODE
# ---------------------------------------------------------------------------
def build_twohand():
    rel = '槍械技藝/TWO-HAND MODE'
    pg = Page(rel)
    pg.mark(1, 1, '標題')
    pg.mark(2, 2, 'oncePrice')
    pg.mark(3, 3, 'prerequisite')
    pg.mark(4, 6, 'summary')
    pg.mark(7, 11, 'skill')
    prereq = strip_if(pg.b(3), '要求')
    sk = parse_skill(pg, 1, 11, 'TWO-HAND MODE', price=strip_if(pg.b(2), '價格'),
                     content_start=7, prerequisite_override=prereq)
    data = doc('jiyi_TWO-HAND MODE', 'TWO-HAND MODE', rel, None, prereq,
               sk['price'], pg.text(4, 6), [skills_section('技能', [sk])])
    return pg, data


# ---------------------------------------------------------------------------
# J1-11 拔槍術
# ---------------------------------------------------------------------------
def build_baqiang():
    rel = '槍械技藝/拔槍術'
    pg = Page(rel)
    pg.mark(1, 1, '標題')
    pg.mark(2, 3, 'summary')
    specs = [(4, 6, '拔槍術'), (7, 11, '拔槍術大成'), (12, 16, '指那打那'),
             (17, 21, '閃電射擊'), (22, 26, '警告威懾')]
    items = []
    for a, b, nm in specs:
        pg.mark(a, b, 'skill:' + nm)
        nm2, price = split_inline_price(pg.b(a))
        assert nm2 == nm, (rel, a, nm2, nm)
        items.append(parse_skill(pg, a, b, nm, price=price, content_start=a + 1))
    data = doc('jiyi_拔槍術', '拔槍術', rel, None, None, None,
               pg.text(2, 3), [skills_section('技能', items)])
    return pg, data


# ---------------------------------------------------------------------------
# J1-12 槍擊式
# ---------------------------------------------------------------------------
def build_qiangjishi():
    rel = '槍械技藝/槍擊式'
    pg = Page(rel)
    pg.mark(1, 4, 'skill')
    nm, price = split_inline_price(pg.b(1))
    sk = parse_skill(pg, 1, 4, nm, price=price, content_start=2)
    data = doc('jiyi_槍擊式', '槍擊式', rel, None, None, sk['price'], '',
               [skills_section('技能', [sk])])
    return pg, data


# ---------------------------------------------------------------------------
# J1-13 槍械充能術
# ---------------------------------------------------------------------------
def build_qiangxie():
    rel = '槍械技藝/槍械充能術'
    pg = Page(rel)
    pg.mark(1, 1, '標題')
    pg.mark(2, 2, 'summary')
    pg.mark(3, 3, 'prose:基本規則')
    pg.mark(4, 4, 'skills:槍械充能技能樹')
    pg.mark(5, 5, 'prose title:基本規則')
    pg.mark(6, 25, 'prose:基本規則')
    pg.mark(26, 77, 'skills:槍械充能技能樹')
    prose_text = strip_if(pg.b(3), '效果') + '\n\n' + pg.text(6, 25)
    secs = [prose_section('基本規則', prose_text)]
    # 26 以後每一條都以「技能名 (價格)」為標題，先抓出全部技能起點。
    defs = []
    for n in range(26, 78):
        m = re.match(r'^(.*?)\s*[（(]\s*([^（）()]+)\s*[）)]\s*$', pg.b(n))
        if m and PRICE_RE.match(m.group(2).strip()):
            defs.append((n, m.group(1).strip(), m.group(2).strip()))
    assert len(defs) == 15, (rel, len(defs), [x[0] for x in defs])
    items = []
    for i, (a, nm, price) in enumerate(defs):
        b = defs[i + 1][0] - 1 if i + 1 < len(defs) else 77
        sk = parse_skill(pg, a, b, nm, price=price, content_start=a + 1)
        if sk['effect'] is None and sk['text'] and sk['text'].startswith('效果'):
            sk['effect'] = sk['text'][2:].lstrip('：: ')
            sk['text'] = None
        items.append(sk)
    secs.append(skills_section('槍械充能技能樹', items))
    data = doc('jiyi_槍械充能術', '槍械充能術', rel, None, None, None,
               strip_if(pg.b(2), '描述'), secs)
    return pg, data


# ---------------------------------------------------------------------------
# J1-14 槍鬥術
# ---------------------------------------------------------------------------
def build_qiangdou():
    rel = '槍械技藝/槍鬥術'
    pg = Page(rel)
    pg.mark(1, 15, 'skill')
    nm, price = split_paren_price(pg.b(1))
    sk = parse_skill(pg, 1, 15, nm, price=price, content_start=2)
    data = doc('jiyi_槍鬥術', '槍鬥術', rel, None, None, sk['price'], '',
               [skills_section('技能', [sk])])
    return pg, data


# ---------------------------------------------------------------------------
# J1-15 瘋狂的子彈
# ---------------------------------------------------------------------------
def build_fengkuang():
    rel = '槍械技藝/瘋狂的子彈'
    pg = Page(rel)
    pg.mark(1, 1, '標題')
    pg.mark(2, 2, 'oncePrice')
    pg.mark(3, 3, 'prerequisite')
    pg.mark(4, 15, 'summary')
    specs = [(16, 18), (19, 26), (27, 30), (31, 33), (34, 36),
             (37, 41), (42, 46), (47, 50), (51, 55), (56, 61),
             (62, 66), (67, 71), (72, 76), (85, 89)]
    items = []
    for a, b in specs:
        pg.mark(a, b, 'skill')
        # 有些技能名與價格同一段，有些價格在下一段。
        nm, price = split_inline_price(pg.b(a))
        if price is None:
            price = pg.b(a + 1)
            nm = pg.b(a)
            cs = a + 2
        else:
            cs = a + 1
        items.append(parse_skill(pg, a, b, nm, price=price, content_start=cs))

    # 英雄衝鋒：技能說明在 80–82，效果 83，游離段接在 83 後，84 是補充。
    assert len(pg.strays) == 1 and pg.strays[0]['anchor'] == 83, (rel, pg.strays)
    pg.mark(77, 84, 'skill:英雄衝鋒')
    pg.mark_stray(0, 'skill:英雄衝鋒 effect')
    stray_text = pg.strays[0]['text']
    sk = make_skill(
        name='英雄衝鋒', level='BB', price='BB+4000', prerequisite=strip_if(pg.b(79), '前提'),
        text=pg.text(80, 82), effect='\n\n'.join([pg.b(83), stray_text, pg.b(84)]))
    # 依原頁順序插回英雄衝鋒（截血之前）。
    items.insert(13, sk)
    data = doc('jiyi_瘋狂的子彈', '瘋狂的子彈', rel, None,
               strip_if(pg.b(3), '前提'), strip_if(pg.b(2), '價格'),
               pg.text(4, 15), [skills_section('技能', items)])
    return pg, data


# ---------------------------------------------------------------------------
# J1-16 跳彈射擊法
# ---------------------------------------------------------------------------
def build_tiaodan():
    rel = '槍械技藝/跳彈射擊法'
    pg = Page(rel)
    pg.mark(1, 4, 'skill')
    nm, price = split_inline_price(pg.b(1))
    sk = parse_skill(pg, 1, 4, nm, price=price, content_start=2)
    data = doc('jiyi_跳彈射擊法', '跳彈射擊法', rel, None, None, sk['price'], '',
               [skills_section('技能', [sk])])
    return pg, data


# ---------------------------------------------------------------------------
# J1-17 魔炮使者
# ---------------------------------------------------------------------------
def build_mopao():
    rel = '槍械技藝/魔炮使者'
    pg = Page(rel)
    pg.mark(1, 1, '標題')
    pg.mark(2, 11, 'levels')
    rows = []
    for h, t in [(2, 3), (4, 5), (6, 7), (8, 9), (10, 11)]:
        label, price = split_inline_price(pg.b(h))
        rows.append({
            'level': level_from_price(price), 'label': label, 'price': price,
            'pool': None, 'trees': [], 'traits': [], 'special': None,
            'text': pg.b(t),
        })

    pg.mark(12, 19, 'prose:魔彈煉成術')
    pg.mark(20, 30, 'prose:表格 01')
    pg.mark(31, 37, 'prose:魔炮獸')
    pg.mark(38, 46, 'prose:咒字')
    pg.mark(180, 217, 'prose:魔彈煉成專長')
    secs = [
        levels_section(rows),
        prose_section(heading_label(pg.b(12)), pg.text(13, 19)),
        prose_section(pg.b(20), pg.text(21, 30)),
        prose_section('魔炮獸', pg.text(31, 37, '魔炮獸')),
        prose_section(heading_label(pg.b(38)), pg.text(39, 46)),
    ]

    groups = [
        (47, 89, [48, 58, 62, 67, 72, 76, 82, 86]),
        (90, 128, [91, 96, 101, 106, 111, 117, 122, 126]),
        (129, 146, [130, 134, 139, 143]),
        (147, 174, [148, 152, 162, 165]),
        (175, 179, [176]),
    ]
    for h, end, starts in groups:
        label, price = split_inline_price(pg.b(h))
        lv = level_from_price(price)
        pg.mark(h, end, 'skills:' + label)
        items = []
        for i, a in enumerate(starts):
            b = starts[i + 1] - 1 if i + 1 < len(starts) else end
            nm = heading_label(pg.b(a))
            items.append(parse_skill(pg, a, b, nm, price=price, level=lv, content_start=a + 1))
        secs.append(skills_section(label, items))
    secs.append(prose_section(heading_label(pg.b(180)), pg.text(181, 217)))
    data = doc('jiyi_魔炮使者', '魔炮使者', rel, None, None, None, '', secs)
    return pg, data


BUILDERS = [
    ('jiyi_亞馬遜生存技能', build_yamaxun),
    ('jiyi_夜戰八方', build_yezhan),
    ('jiyi_宇宙破壞拳', build_yuzhou),
    ('jiyi_止戈流', build_zhige),
    ('jiyi_無明神風流', build_wuming),
    ('jiyi_藏劍術', build_cangjian),
    ('jiyi_龍虎連擊式', build_longhu),
    ('jiyi_杯弓蛇影箭', build_beigong),
    ('jiyi_翎羽門派', build_lingyu),
    ('jiyi_TWO-HAND MODE', build_twohand),
    ('jiyi_拔槍術', build_baqiang),
    ('jiyi_槍擊式', build_qiangjishi),
    ('jiyi_槍械充能術', build_qiangxie),
    ('jiyi_槍鬥術', build_qiangdou),
    ('jiyi_瘋狂的子彈', build_fengkuang),
    ('jiyi_跳彈射擊法', build_tiaodan),
    ('jiyi_魔炮使者', build_mopao),
]


BAD_RE = re.compile(
    r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG')


def check_source_substrings(data, pg):
    all_src = list(pg.blocks) + [s['text'] for s in pg.strays]

    def walk(v, path=''):
        if isinstance(v, str):
            if not v.strip():
                return
            if path in ('id', 'schema', 'source', 'type', 'name'):
                return
            last = path.rsplit('.', 1)[-1]
            if last in ('title', 'kind', 'level', 'label', 'branch', 'price', 'rank'):
                return
            for part in v.split('\n\n'):
                part = part.strip()
                if not part:
                    continue
                if part == 'Pierce（刺穿）':
                    continue
                if not any(part in blk for blk in all_src):
                    raise AssertionError(('not source substring', data['id'], path, part[:140]))
        elif isinstance(v, dict):
            for k, x in v.items():
                walk(x, (path + '.' + k) if path else k)
        elif isinstance(v, list):
            for i, x in enumerate(v):
                walk(x, path + '[%d]' % i)

    walk(data)


def audit(data, pg):
    feats = [f for s in data['sections'] if s['kind'] == 'features' for f in s['items']]
    fmap = {}
    for f in feats:
        key = (f['level'], f['name'])
        assert key not in fmap, ('duplicate feature', data['id'], key)
        fmap[key] = f
    seen = set()
    for sec in data['sections']:
        if sec['kind'] == 'levels':
            for r in sec['rows']:
                for t in r.get('traits', []):
                    key = (r['level'], t['name'])
                    assert key in fmap, ('orphan trait', data['id'], key)
                    assert fmap[key]['rank'] == t['rank'], ('rank mismatch', data['id'], key)
                    seen.add(key)
    extra = set(fmap) - seen
    assert not extra, ('orphan feature', data['id'], extra)
    # 玩家 regex；不含 id/schema/source/type。
    def regex_walk(v, path=''):
        if isinstance(v, str):
            if path not in ('id', 'schema', 'source', 'type'):
                m = BAD_RE.search(v)
                assert not m, ('regex hit', data['id'], path, m.group(0), v[:120])
        elif isinstance(v, dict):
            assert 'ref' not in v, ('unexpected ref', data['id'], path)
            for k, x in v.items():
                regex_walk(x, (path + '.' + k) if path else k)
        elif isinstance(v, list):
            for i, x in enumerate(v):
                regex_walk(x, path + '[%d]' % i)
    regex_walk(data)
    assert data['notes'] == []
    assert all('ref' not in f for f in feats)
    check_source_substrings(data, pg)
    pg.assert_covered()


def stats_of(data):
    c = {'levels': 0, 'features': 0, 'skills': 0, 'prose': 0}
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
    only = set(sys.argv[1:])
    for pid, fn in BUILDERS:
        if only and pid not in only:
            continue
        pg, data = fn()
        assert data['id'] == pid, (data['id'], pid)
        audit(data, pg)
        out = os.path.join(OUT_DIR, pid + '.json')
        dump_json(out, data)
        st = stats_of(data)
        rec = {
            'id': pid, 'blocks': len(pg.blocks), 'used': len(pg.used),
            'strays': len(pg.strays), 'used_strays': len(pg.used_strays),
            **st, 'summary': len(data['summary'] or ''),
            'sections': len(data['sections']),
        }
        results.append((rec, pg.ranges()))
        print('built', pid, json.dumps(rec, ensure_ascii=False))
        print('  ranges', '; '.join('%s→%s' % (r, d) for r, d in pg.ranges()))
    print('TOTAL', len(results))


if __name__ == '__main__':
    main()
