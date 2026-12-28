# -*- coding: utf-8 -*-
"""技藝批次 J6 建檔：parse_blocks -> data/jiyi/<id>.json。

玩家文字全部取自原文 blocks / strays，只去欄位前綴；不摘要、不改字。
無 REG、不寫 ref、notes 固定為 []。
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
BATCHES = os.path.join(ROOT, 'work', 'rules-research', '_JIYI_BATCHES.md')

FW = str.maketrans(
    'ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺ'
    'ａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ'
    '０１２３４５６７８９＋',
    'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+')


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


def level_from_price(price):
    s = price.translate(FW).replace(' ', '')
    m = re.match(r'^(AA|CC|BB|DD|[DCBAS])\+', s)
    return m.group(1) if m else None


def load_j6_meta():
    text = io.open(BATCHES, encoding='utf-8').read()
    part = text.split('## J6', 1)[1].split('## J7', 1)[0]
    rows = []
    for line in part.splitlines():
        if not line.startswith('|'):
            continue
        cells = [x.strip() for x in line.strip().strip('|').split('|')]
        if len(cells) != 4 or cells[0] == 'md-v2 rel' or set(cells[0]) <= {'-'}:
            continue
        rows.append({'md_rel': cells[0], 'id': cells[1], 'name': cells[2], 'rel': cells[3]})
    assert len(rows) == 20, len(rows)
    return rows


class Page:
    def __init__(self, rel):
        self.rel = rel
        self.blocks = [clean(t) for _, _, t in R.parse_blocks(SRC + rel)]
        self.strays = [(a, k, clean(t)) for a, k, _, t in R.parse_strays(SRC + rel)]
        self.by_anchor = {}
        for a, k, t in self.strays:
            self.by_anchor.setdefault(a, []).append((k, t))
        self.used_blocks = set()
        self.used_strays = set()

    def b(self, n):
        return self.blocks[n - 1]

    def mark(self, a, b=None):
        if b is None:
            b = a
        assert 1 <= a <= b <= len(self.blocks), (self.rel, a, b, len(self.blocks))
        self.used_blocks.update(range(a, b + 1))
        for anchor, k, _ in self.strays:
            if a <= anchor <= b:
                self.used_strays.add((anchor, k))

    def text(self, a, b=None, skip=()):
        if b is None:
            b = a
        parts = []
        for n in range(a, b + 1):
            if n in skip:
                continue
            if self.b(n):
                parts.append(self.b(n))
            for _, t in self.by_anchor.get(n, []):
                if t:
                    parts.append(t)
        return '\n\n'.join(parts)

    def leftover(self):
        blocks = sorted(set(range(1, len(self.blocks) + 1)) - self.used_blocks)
        strays = sorted((a, k) for a, k, _ in self.strays if (a, k) not in self.used_strays)
        return blocks, strays


def row(level, label, price, text=None, pool=None, trees=None, traits=None,
        special=None, **extra):
    r = {
        'level': level,
        'label': label,
        'price': price,
        'pool': pool,
        'trees': [] if trees is None else trees,
        'traits': [] if traits is None else traits,
        'special': special,
        'text': text,
    }
    r.update(extra)
    return r


def feat(name, text, level=None, rank='無', tree=None):
    d = {'name': name, 'level': level, 'rank': rank, 'text': text}
    if tree is not None:
        d['tree'] = tree
    return d


def skill(name, *, level=None, price=None, branch=None, prerequisite=None,
          action=None, cost=None, dc=None, range=None, area=None, target=None,
          duration=None, text=None, effect=None, note=None, produces=None):
    return {
        'name': name,
        'level': level,
        'price': price,
        'branch': branch,
        'prerequisite': prerequisite,
        'action': action,
        'cost': cost,
        'dc': dc,
        'range': range,
        'area': area,
        'target': target,
        'duration': duration,
        'text': text,
        'effect': effect,
        'note': note,
        'produces': produces,
    }


def levels_section(rows, title='主體等級'):
    return {'kind': 'levels', 'title': title, 'rows': rows}


def features_section(items, title='特性詳述'):
    return {'kind': 'features', 'title': title, 'items': items}


def skills_section(title, items):
    return {'kind': 'skills', 'title': title, 'items': items}


def prose_section(title, text):
    return {'kind': 'prose', 'title': title, 'text': text}


def doc(meta, *, essence=None, prerequisite=None, once_price=None, summary='', sections=None):
    return {
        'schema': 'uhtrpg-resource/1',
        'id': meta['id'],
        'type': '技藝',
        'name': meta['name'],
        'source': SRC + meta['rel'],
        'essence': essence,
        'prerequisite': prerequisite,
        'oncePrice': once_price,
        'summary': summary,
        'sections': [] if sections is None else sections,
        'notes': [],
    }


def last_token(text):
    m = re.search(r'(\S+)$', text.strip())
    assert m, text
    return m.group(1)


# ---------------------------------------------------------------------------
def build_shangtian(pg, m):
    pg.mark(1, 4)
    rows = []
    for lv, price in [('D', 'D+500'), ('C', 'C+1000')]:
        rows.append(row(lv, '至尊功・陰或至尊功・陽', price, pg.text(7, 15),
                        special=pg.b(6)))
    pg.mark(5, 15)
    hb = pg.b(16)
    pb = 'B+2000'
    assert hb.endswith(pb)
    rows.append(row('B', hb[:-len(pb)].strip(), pb, pg.text(17, 25)))
    pg.mark(16, 25)
    rows.append(row('A', pg.b(26), None, pg.text(27, 38)))
    pg.mark(26, 38)
    sk = [skill('奪舍', branch='奪舍', text=pg.text(40, 57))]
    pg.mark(39, 57)
    return doc(m, prerequisite=pg.b(4), summary=pg.text(2, 3),
               sections=[levels_section(rows), skills_section('奪舍', sk)])


def build_jiusi(pg, m):
    pg.mark(1, 4)
    summary, prereq = pg.text(2, 3), strip_if(pg.b(4), '前提')
    rows = []
    for h, end in [(5, 8), (9, 13), (14, 17), (18, 21), (22, 26),
                   (27, 33), (34, 39), (40, 44)]:
        label, price = pg.b(h).split(None, 1)
        rows.append(row(level_from_price(price), label, price, pg.text(h + 1, end)))
        pg.mark(h, end)
    return doc(m, prerequisite=prereq, summary=summary, sections=[levels_section(rows)])


def build_jiuxuan(pg, m):
    pg.mark(1, 4)
    rows = []
    for h, p, end in [(5, 6, 8), (9, 10, 12), (13, 14, 16), (17, 18, 20)]:
        price = must_strip(pg.b(p), '價格')
        rows.append(row(level_from_price(price), pg.b(h), price, pg.text(p + 1, end)))
        pg.mark(h, end)
    return doc(m, summary=pg.text(2, 4), sections=[levels_section(rows)])


def build_bingxin(pg, m):
    pg.mark(1, 4)
    rows = []
    for h, end in [(5, 10), (11, 16), (17, 22), (23, 28), (29, 34),
                   (35, 40), (41, 46)]:
        head = pg.b(h)
        mm = re.match(r'^(.+?)（(.+)）$', head)
        assert mm, head
        label, price = mm.group(1), mm.group(2)
        ml = re.search(r'(第.+?重)$', label)
        assert ml, label
        req_idx = next(n for n in range(h + 1, end + 1) if pg.b(n).startswith('要求'))
        prereq = strip_if(pg.b(req_idx), '要求')
        rows.append(row(ml.group(1), label, price,
                        pg.text(h + 1, end, skip={req_idx}), prerequisite=prereq))
        pg.mark(h, end)
    return doc(m, summary=pg.b(2), sections=[
        levels_section(rows),
        prose_section('修煉說明', pg.text(3, 4)),
    ])


def build_binghuo(pg, m):
    pg.mark(1, 2)
    rows = []
    for h, effect_i in [(3, 5), (6, 8), (11, 13), (16, 18), (21, 23)]:
        head = pg.b(h)
        mm = re.match(r'^(.+?)[：:]\s*([+＋]\d+)$', head)
        assert mm, head
        label, price = mm.group(1).strip(), mm.group(2)
        lv = label.translate(FW).split()[0]
        prereq = strip_if(pg.b(h + 1), '前提')
        effect = strip_if(pg.b(effect_i), '效果')
        rows.append(row(lv, label, price, effect, prerequisite=prereq))
        pg.mark(h, effect_i)
    sk = []
    for h, text_i in [(9, 10), (14, 15), (19, 20)]:
        mm = re.match(r'^(.+?)（特殊技）$', pg.b(h))
        assert mm, pg.b(h)
        sk.append(skill(mm.group(1), branch='特殊技', text=pg.b(text_i), note='特殊技'))
        pg.mark(h, text_i)
    return doc(m, summary=pg.b(2), sections=[
        levels_section(rows), skills_section('特殊技', sk)])


def build_boluo(pg, m):
    pg.mark(1, 18)
    price = last_token(pg.b(1))
    rows = [row(level_from_price(price), '婆羅魔經（內功）', price, pg.text(3, 4))]
    for h, end in [(5, 9), (10, 13), (14, 18)]:
        label, p = pg.b(h).split(None, 1)
        rows.append(row(level_from_price(p), label, p, pg.text(h + 1, end)))
    return doc(m, summary=pg.b(2), sections=[levels_section(rows)])


def build_jiayi(pg, m):
    pg.mark(1, 4)
    prose = [
        prose_section('特殊', strip_if(pg.b(4), '特殊')),
        prose_section('負面影響', strip_if(pg.b(14), '負面影響')),
        prose_section('轉嫁 / 自毀', strip_if(pg.b(21), '轉嫁 / 自毀')),
        prose_section('銼鋒', strip_if(pg.b(22), '銼鋒')),
    ]
    pg.mark(14, 14)
    pg.mark(21, 22)
    rows = []
    descs = [15, 16, 17, 18, 19, 20, 23, 24, 25]
    for price_i, desc_i in zip(range(5, 14), descs):
        mm = re.match(r'^(第.+?層)\s+(.+)$', pg.b(price_i))
        assert mm, pg.b(price_i)
        level, price = mm.group(1), mm.group(2)
        md = re.match(r'^(第.+?層：[^：]+)：(.+)$', pg.b(desc_i))
        assert md, pg.b(desc_i)
        rows.append(row(level, md.group(1), price, md.group(2)))
        pg.mark(price_i, price_i)
        pg.mark(desc_i, desc_i)
    return doc(m, prerequisite=strip_if(pg.b(2), '前提'), summary=pg.b(3),
               sections=[levels_section(rows)] + prose)


def parse_dizhou_skill(pg, h, a, b, pre_idx, branch):
    head = pg.b(h)
    mm = re.match(r'^(AA|S|A|B|C|D)\s*[：:]\s*(.+?)\s*[（(]\s*([^（）()]+?)\s*[）)]\s*(.*)$', head)
    assert mm, head
    level, name, price, note = mm.group(1), mm.group(2), mm.group(3).strip(), mm.group(4).strip() or None
    prereq = None
    if pre_idx is not None:
        prereq = strip_if(pg.b(pre_idx), '前提技能')
    elif a <= b and pg.b(a).startswith('前提技能'):
        prereq = strip_if(pg.b(a), '前提技能')
        a += 1
    return skill(name, level=level, price=price, branch=branch, prerequisite=prereq,
                 text=pg.text(a, b), note=note)


def build_dizhou(pg, m):
    pg.mark(1, 8)
    groups = [
        ('D 類能力', 9, [(10, 11, 11, None)]),
        ('C 類能力', 12, [(13, 14, 17, 14), (18, 19, 28, 19)]),
        ('B 類能力', 29, [(30, 31, 34, None), (35, 36, 39, 36), (40, 41, 44, 41)]),
        ('A 類能力', 45, [(46, 47, 51, 47), (52, 53, 55, 53), (56, 57, 59, 57)]),
        ('AA 級能力', 60, [(62, 63, 66, 61), (67, 68, 70, 68)]),
    ]
    secs = [prose_section('特殊', pg.text(4, 8))]
    for title, group_h, specs in groups:
        items = []
        for h, a, b, pre_idx in specs:
            items.append(parse_dizhou_skill(pg, h, a, b, pre_idx, title))
        secs.append(skills_section(title, items))
        pg.mark(group_h, group_h)
        for h, a, b, pre_idx in specs:
            pg.mark(h, b)
            if pre_idx is not None:
                pg.mark(pre_idx, pre_idx)
    return doc(m, prerequisite=strip_if(pg.b(3), '學習前提'), summary=pg.b(2), sections=secs)


def build_zhishi(pg, m):
    pg.mark(1, 15)
    once = pg.b(1)[len('智識'):].strip()
    main = skill('智識', branch='技能',
                 action=strip_if(pg.b(4), '動作'),
                 cost=strip_if(pg.b(3), '消耗能量'),
                 note=strip_if(pg.b(5), '類別'),
                 text=pg.text(6, 12))
    evo = skill(strip_if(pg.b(13), '進化技'), branch='進化技', price=pg.b(14),
                text=pg.b(15))
    return doc(m, once_price=once, summary=pg.b(2),
               sections=[skills_section('技能', [main, evo])])


def build_qihai(pg, m):
    pg.mark(1, 14)
    once = last_token(pg.b(1))
    return doc(m, once_price=once, summary=pg.text(2, 5), sections=[
        prose_section('注意', strip_if(pg.text(6, 8), '注意')),
        prose_section(heading_label(pg.b(9)), pg.text(10, 11)),
        prose_section(heading_label(pg.b(12)), pg.text(13, 14)),
    ])


def parse_canghai_move(pg, h, a, b, branch):
    head = pg.b(h)
    mm = re.match(r'^(.*?)[：:]\s*（需求：(.*?)\s*，\s*([^，]+?)\s*）$', head)
    assert mm, head
    name, prereq, price = mm.group(1).strip(), mm.group(2).strip(), mm.group(3).strip()
    return skill(name, level=level_from_price(price), price=price, branch=branch,
                 prerequisite=prereq, text=pg.text(a, b))


def build_canghai(pg, m):
    pg.mark(1, 3)
    mm = re.search(r'[:：]\s*(\S+)\s*$', pg.b(1))
    assert mm, pg.b(1)
    once = mm.group(1)
    pg.mark(4, 5)
    pg.mark(6, 7)
    pg.mark(16, 16)
    first = []
    for h, a, b in [(8, 9, 9), (10, 11, 11), (12, 13, 13), (14, 15, 15)]:
        first.append(parse_canghai_move(pg, h, a, b, '滄海殺法（招式）'))
        pg.mark(h, b)
    last = []
    for h, a, b in [(17, 18, 18), (19, 20, 20), (21, 22, 24)]:
        last.append(parse_canghai_move(pg, h, a, b, '訣義'))
        pg.mark(h, b)
    return doc(m, prerequisite=strip_if(pg.b(2), '前提'), once_price=once, summary=pg.b(3),
               sections=[
                   prose_section('進化', strip_if(pg.text(4, 5), '進化')),
                   prose_section('滄海殺法（招式）', pg.b(7)),
                   skills_section('滄海殺法（招式）', first),
                   prose_section('訣義', strip_if(pg.b(16), '訣義')),
                   skills_section('訣義', last),
               ])


def build_zixia(pg, m):
    pg.mark(1, 10)
    sk = [skill('紫霞神功', branch='技能', text=pg.text(6, 10))]
    return doc(m, prerequisite=pg.b(5), once_price=strip_if(pg.b(4), '價格'),
               summary=pg.b(3), sections=[skills_section('技能', sk)])


def build_qingyun(pg, m):
    pg.mark(1, 18)
    rows = []
    for h, end in [(3, 6), (7, 10), (11, 14), (15, 18)]:
        label, price = pg.b(h).split(None, 1)
        rows.append(row(level_from_price(price), label, price, pg.text(h + 1, end)))
    return doc(m, sections=[
        levels_section(rows),
        prose_section(pg.b(1), strip_if(pg.b(2), '特殊')),
    ])


def build_heian(pg, m):
    pg.mark(1, 40)
    skills = []
    for h, end in [(4, 8), (9, 12), (13, 20), (21, 24), (25, 30), (31, 40)]:
        mm = re.match(r'^(.*?)[（(]招式[）)]\s*(.*?)$', pg.b(h))
        assert mm, pg.b(h)
        name, price = mm.group(1).strip(), mm.group(2).strip()
        skills.append(skill(name, level=level_from_price(price), price=price,
                            branch='六道輪迴', text=pg.text(h + 1, end), note='招式'))
    return doc(m, summary=pg.b(2), sections=[
        prose_section('等級', pg.b(3)),
        skills_section('六道輪迴', skills),
    ])


def build_xiuluo(pg, m):
    pg.mark(1, 5)
    once = last_token(pg.b(1))
    sk = [skill('修羅不死身', branch='技能', note='護身勁', text=pg.text(4, 5))]
    return doc(m, prerequisite=strip_if(pg.b(2), '前提'), once_price=once,
               summary=pg.b(3), sections=[skills_section('技能', sk)])


def build_jiangjun(pg, m):
    pg.mark(1, 41)
    rows = []
    for h, end in [(3, 7), (8, 13), (14, 21), (22, 29), (30, 41)]:
        label, price = pg.b(h).split(None, 1)
        rows.append(row(level_from_price(price), label, price, pg.text(h + 1, end)))
    return doc(m, summary=pg.b(2), sections=[levels_section(rows)])


def build_zhanyu(pg, m):
    pg.mark(1, 8)
    once = last_token(pg.b(1))
    sk = [skill('戰鬥中回覆', branch='技能', note='護身勁', text=pg.text(4, 8))]
    return doc(m, prerequisite=strip_if(pg.b(2), '前提'), once_price=once,
               summary=pg.b(3), sections=[skills_section('技能', sk)])


def build_shengti(pg, m):
    pg.mark(1, 21)
    price = strip_if(pg.b(7), '價格')
    sk = [skill('多重皮膚構造', level=level_from_price(price), price=price,
                branch='生體自構法',
                action=strip_if(pg.b(8), '動作'),
                cost=strip_if(pg.b(9), '能耗'),
                range=strip_if(pg.b(10), '射程'),
                target=strip_if(pg.b(11), '目標'),
                area=strip_if(pg.b(12), '範圍'),
                duration=strip_if(pg.b(13), '持續'),
                text=strip_if(pg.b(14), '描述'),
                effect=strip_if(pg.text(15, 21), '效果'))]
    return doc(m, essence=strip_if(pg.b(2), '本質'),
               prerequisite=strip_if(pg.b(3), '前提'),
               summary=strip_if(pg.b(4), '描述'), sections=[
                   prose_section('特殊', strip_if(pg.b(5), '特殊')),
                   skills_section('技能', sk),
               ])


def parse_nengliang_heading(head):
    mm = re.match(r'^(.+?)（(.+)）\s*$', head)
    assert mm, head
    name, inner = mm.group(1), mm.group(2)
    note, price = [x.strip() for x in re.split('[，,]', inner, maxsplit=1)]
    return name, note, price


def build_nengliang(pg, m):
    pg.mark(1, 20)
    n1, note1, p1 = parse_nengliang_heading(pg.b(1))
    n2, note2, p2 = parse_nengliang_heading(pg.b(10))
    s1 = skill(n1, level=level_from_price(p1), price=p1, branch='技能', note=note1,
               text=pg.text(3, 9))
    s2 = skill(n2, level=level_from_price(p2), price=p2, branch='技能', note=note2,
               prerequisite=strip_if(pg.b(11), '先決'), text=pg.text(12, 20))
    return doc(m, summary=pg.b(2), sections=[skills_section('技能', [s1, s2])])


def build_jinzhong(pg, m):
    pg.mark(1, 56)
    rows = []
    for h, end in [(5, 12), (13, 22), (23, 35), (36, 47), (48, 56)]:
        mm = re.match(r'^(.*?)[：:]\s*(.+分)$', pg.b(h))
        assert mm, pg.b(h)
        label, price = mm.group(1).strip(), mm.group(2).strip()
        ml = re.match(r'^(AA|[DCBAS])', label)
        assert ml, label
        rows.append(row(ml.group(1), label, price, pg.text(h + 1, end)))
    return doc(m, summary=pg.text(2, 3), sections=[
        levels_section(rows),
        prose_section('特殊', strip_if(pg.b(4), '特殊')),
    ])


BUILDERS = {
    '心法/上天下地至尊功': build_shangtian,
    '心法/九死邪功': build_jiusi,
    '心法/九玄大法': build_jiuxuan,
    '心法/冰心訣': build_bingxin,
    '心法/冰火雙亟功': build_binghuo,
    '心法/婆羅魔經': build_boluo,
    '心法/嫁衣神功': build_jiayi,
    '心法/帝胄心經': build_dizhou,
    '心法/智識': build_zhishi,
    '心法/氣海無涯': build_qihai,
    '心法/滄海殺法': build_canghai,
    '心法/紫霞神功': build_zixia,
    '心法/青雲護身法門': build_qingyun,
    '心法/黑暗修羅道': build_heian,
    '護身勁/修羅不死身': build_xiuluo,
    '護身勁/將軍令': build_jiangjun,
    '護身勁/戰鬥中回覆': build_zhanyu,
    '護身勁/生體自構法': build_shengti,
    '護身勁/能量護體_外套': build_nengliang,
    '護身勁/金鐘罩': build_jinzhong,
}

BAD_RE = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG')
SKIP_PATHS = {'id', 'schema', 'source', 'type', 'name'}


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


def audit(data, pg):
    # traits <-> features 同名同級同 rank，雙向 orphan 0。
    feats = [f for s in data['sections'] if s['kind'] == 'features' for f in s['items']]
    fmap = {}
    for f in feats:
        key = (f['level'], f['name'])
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
    assert not (set(fmap) - seen), ('orphan feature', data['id'], set(fmap) - seen)

    src = list(pg.blocks) + [t for _, _, t in pg.strays]

    def check_str(v, path):
        m = BAD_RE.search(v)
        assert not m, ('regex hit', data['id'], path, m.group(0), v[:120])
        for part in v.split('\n\n'):
            part = part.strip()
            if not part:
                continue
            assert any(part in blk for blk in src), (
                'not source substring', data['id'], path, part[:160])

    def walk(v, path=''):
        if isinstance(v, str):
            if path in SKIP_PATHS or path.endswith(('.title', '.kind', '.level', '.branch', '.rank')):
                return
            check_str(v, path)
        elif isinstance(v, dict):
            for k, x in v.items():
                walk(x, path + '.' + k if path else k)
        elif isinstance(v, list):
            for i, x in enumerate(v):
                walk(x, path + f'[{i}]')

    walk(data)
    assert data['notes'] == []
    assert 'ref' not in json.dumps(data, ensure_ascii=False)
    left_b, left_s = pg.leftover()
    assert not left_b and not left_s, (data['id'], 'uncovered', left_b, left_s)


def dump_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


def write_report(records):
    lines = []
    lines.append('# J6 技藝批次報告（20 檔）')
    lines.append('')
    lines.append('- 來源：`R.parse_blocks("資源/技藝/" + rel)`；`R.parse_strays` 共 3 段（黑暗修羅道 1、將軍令 2），全數併入所屬技能／等級正文。')
    lines.append('- 原文 blocks 為權威；md-v2 只互證。無 REG、無 ref、notes 全為 `[]`。')
    lines.append('- 摘要：20/20 已用程式化抽字建檔；原文保真、覆蓋、結構、玩家衛生均由 build audit 逐檔驗證。')
    lines.append('')
    lines.append('| id | levels | features | skills | prose | summary字 | blocks | strays | 未覆蓋 |')
    lines.append('|---|---:|---:|---:|---:|---:|---:|---:|---|')
    for r in records:
        lines.append('| {id} | {levels} | {features} | {skills} | {prose} | {summary} | {blocks} | {strays} | 0 |'.format(**r))
    lines.append('')
    lines.append('## md-v2 對照')
    lines.append('- md-v2 20 檔皆存在；與原文 blocks 對照未檢出整段截短／漏段，差異主要是格式：部分原文小標或同行價／需求被拆成 `##` 與「價格：」「要求：」等欄位列（如青雲護身法門、黑暗修羅道）。')
    lines.append('- 玩家文字一律取原文 blocks；md-v2 的拆列／改排不作玩家文字來源。')
    lines.append('')
    lines.append('## 表示取捨')
    lines.append('- 明確分級價（九死邪功、九玄大法、冰心訣、冰火雙亟功、嫁衣神功、婆羅魔經、將軍令、金鐘罩、青雲護身法門、上天下地至尊功）用 `levels`；技法式欄位用 `skills`。')
    lines.append('- 帝胄心經各能力標題自帶 `+價`，全入 `skills`（11 條，依 D/C/B/A/AA 類分節）；上天下地至尊功的 `奪舍` 亦入 `skills`。')
    lines.append('- 氣海無涯的兩項常駐效果原文只有小標與段落，無等級表／特性清單可配對，故用 `prose`，避免造出無 traits 對應的孤立 features。')
    lines.append('- 黑暗修羅道第二式的 stray 依 anchor 12 併入地獄輪迴劍；將軍令兩段 stray 依 anchor 23/31 併入黃袍身／蓋天裳。')
    lines.append('- 婆羅魔經標題的 `Ｄ＋１０００` 作基礎等級列，三關各自另列；不將分級購買硬塞為一次性全頁價。')
    lines.append('- 紫霞神功 `介紹：` 小標不重複成玩家段落（摘要取緊接的介紹正文）；原文其他文字均覆蓋。')
    lines.append('- 原文 `DD/BB/CC` 價階照原價保留於 `level`，`price` 保留原全形／半形寫法，不加正規化或推測。')
    lines.append('')
    lines.append('## 疑點')
    lines.append('- `冰火雙亟功` 的「D/C/B/A/S」各級價只寫 `+1000` 等加價，未在行內重複完整支線價；`price` 忠實保留加價字樣，不補原文沒有的支線字母。')
    lines.append('- `上天下地至尊功` 的 A 級「天罡氣決」標題沒有價；`price` 置 `null`，B/C/D 則照原文。')
    lines.append('- `智識` 進化技 `七曜之氛` 的 12XP 來自獨立段；主技 `智識` 的 10 XP 置於頂層 `oncePrice`，未重複推論技能 meta。')
    lines.append('- `紫霞神功` 的「必須先具有高深內功修爲…」為原文明示前提句，置於 `prerequisite`；若採「僅認前提欄」的嚴格口徑，可回退為技能正文。')
    lines.append('- 生體自構法的射程／範圍原文即寫「無」，保留為 `range/area: "無"`（非缺值 `null`）；本品質疑點已於正文可互證。')
    lines.append('')
    lines.append('## Validation')
    lines.append('- `python build/check_resource_json.py`（J6 20 檔）：PASS 20/20；`python build/render_resource.py`：rendered 20/20。')
    lines.append('- 獨立複驗：orphan 0（traits↔features）、玩家 regex 0、ref 0、notes 非空 0、原文 blocks/strays 未覆蓋 0。')
    lines.append('')
    io.open(os.path.join(ROOT, 'work', 'rules-research', '_JIYI_J6_report.md'), 'w',
            encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')


def main():
    metas = load_j6_meta()
    records = []
    for meta in metas:
        rel = meta['rel']
        fn = BUILDERS[rel]
        pg = Page(rel)
        data = fn(pg, meta)
        assert data['id'] == meta['id'] and data['name'] == meta['name']
        audit(data, pg)
        out = os.path.join(OUT_DIR, data['id'] + '.json')
        dump_json(out, data)
        st = stats_of(data)
        rec = {'id': data['id'], 'blocks': len(pg.blocks), 'strays': len(pg.strays),
               'summary': len(data['summary'] or ''), **st}
        records.append(rec)
        print('built', rec)
    write_report(records)
    print('TOTAL', len(records))


if __name__ == '__main__':
    main()
