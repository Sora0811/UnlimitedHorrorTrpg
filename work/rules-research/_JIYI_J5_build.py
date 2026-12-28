# -*- coding: utf-8 -*-
"""技藝批次 J5 建檔：parse_blocks → data/jiyi/<id>.json

玩家文字一律由原文 blocks 程式化取出；只去欄位前綴，不改字、不摘要、不補規則。
飛燕劍兩條 parse_strays 已納入（LV5 增幅上限解除、真理蓬妖舞）。
無 REG、不寫 ref。
"""
from __future__ import annotations

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R  # noqa: E402

SRC = '資源/技藝/劍法_刀法/'
OUT_DIR = os.path.join(ROOT, 'data', 'jiyi')
PROHIBITED = re.compile(
    r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄'
)
PRICE_RE = re.compile(
    r'(?:AA|BB|CC|DD|[DCBAS])\s*\+\s*\d+(?:\s*(?:或|/)\s*\d+\s*(?:XP|xp))?'
)

J5_NAMES = [
    '玄鐵劍法', '百分百被空手接白刃', '紅蝶十三斬', '翔流活心無銘劍',
    '葵花寶典_辟邪劍法', '藏劍武學', '虛刀流', '霸刀三式', '靈狐劍訣',
    '飛燕劍', '鬥流血法', '鬼谷縱橫劍', '魔神劍式', '鴻翼刀法',
    '龍家劍法', '龍氣劍',
]


def clean(t):
    # parse_blocks 保留 HTML 原始換行；原文段內換行只屬排版，合併爲一個空格。
    return re.sub(r'[ \t]*[\r\n]+[ \t]*', ' ', t).strip()


def strip_if(text, label):
    m = re.match(r'^\s*' + re.escape(label) + r'\s*[：:]\s*', text or '')
    return text[m.end():] if m else text


def heading_name(text):
    return re.sub(r'\s*[：:]\s*$', '', text.strip()).strip()


def infer_level(price):
    if not price:
        return None
    q = re.sub(r'\s+', '', price)
    m = re.match(r'^(AA|BB|CC|DD|[DCBAS])\+', q)
    if not m:
        return None
    return m.group(1) if len(m.group(1)) == 1 else None


def split_heading(text, allow_bare=False):
    """回傳 name/price/tail；價格在名稱後（或最前）。"""
    s = clean(text)
    m = PRICE_RE.search(s)
    if m:
        price = m.group(0).strip()
        prefix = s[:m.start()].strip()
        suffix = s[m.end():].strip()
        if prefix:
            name = re.sub(r'\s*[：:]\s*$', '', prefix).strip()
            tail = suffix
            # 例如「勁力（需初識重劍） D+500」：把名稱尾端的先決移入 prerequisite。
            pm = re.match(r'^(?P<name>.+?)\s*(?P<paren>[（(][^（）()]*[需要][^（）()]*[）)])\s*$', name)
            if pm and not tail:
                name = pm.group('name').strip()
                tail = pm.group('paren').strip()
        else:
            name = suffix
            tail = ''
        return name, price, tail
    if allow_bare:
        m2 = re.match(r'^(?P<name>.+?)\s+(?P<price>\d+)$', s)
        if m2:
            return m2.group('name').strip(), m2.group('price'), ''
    raise AssertionError(('no price in heading', s))


def tail_prerequisite(tail):
    t = (tail or '').strip()
    if t.startswith(('（', '(')) and t.endswith(('）', ')')):
        inner = t[1:-1].strip()
        if inner.startswith(('需', '要求')):
            return inner
    return None


def raw_fields(raw, labels):
    """把同一 <p> 內以 <br> 分行的多個欄位拆開，再依 clean() 合併段內換行。"""
    lines = raw.replace('\r\n', '\n').replace('\r', '\n').split('\n')
    lab_re = re.compile(
        r'^\s*(?P<label>' + '|'.join(sorted((re.escape(x) for x in labels), key=len, reverse=True))
        + r')\s*[：:]\s*(?P<val>.*)$'
    )
    out = {}
    cur = None
    for line in lines:
        m = lab_re.match(line)
        if m:
            cur = m.group('label')
            out[cur] = [m.group('val')]
        elif cur is not None and line.strip():
            out[cur].append(line)
    return {k: clean('\n'.join(v)) for k, v in out.items()}


class Page:
    def __init__(self, rel):
        self.rel = rel
        entries = R.parse_blocks(SRC + rel)
        self.raw_blocks = [t for _, _, t in entries]
        self.blocks = [clean(t) for _, _, t in entries]
        self.strays = R.parse_strays(SRC + rel)
        self.stray_texts = [clean(t) for _, _, _, t in self.strays]
        self.used = set()
        self.strays_used = set()

    def b(self, n):
        return self.blocks[n - 1]

    def raw(self, n):
        return self.raw_blocks[n - 1]

    def text(self, a, b=None, first_label=None):
        if b is None:
            b = a
        parts = [self.b(n) for n in range(a, b + 1)]
        if first_label:
            parts[0] = strip_if(parts[0], first_label)
        return '\n\n'.join(x for x in parts if x)

    def mark(self, a, b=None):
        if b is None:
            b = a
        assert 1 <= a <= b <= len(self.blocks), (self.rel, a, b, len(self.blocks))
        self.used.update(range(a, b + 1))

    def mark_stray(self, idx):
        assert 0 <= idx < len(self.stray_texts), (self.rel, idx, len(self.stray_texts))
        self.strays_used.add(idx)

    def assert_covered(self):
        missing = sorted(set(range(1, len(self.blocks) + 1)) - self.used)
        assert not missing, (self.rel, 'uncovered blocks', missing)
        smiss = sorted(set(range(len(self.stray_texts))) - self.strays_used)
        assert not smiss, (self.rel, 'uncovered strays', smiss)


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


def parse_skill_blocks(blocks):
    """以常見欄位標籤把技法段落分到 text / prerequisite / note / effect。

    先決只佔一段（<p> 內的 <br> 已由 clean() 合併）；其後無標籤段落默認是效果。
    進化、·強化、被動效果、觸發效果保留原文標籤。
    """
    text, prereq, note, effect = [], [], [], []
    state = 'text'
    label_re = re.compile(
        r'^(?P<label>先決|前提|加成|類別|特殊|效果|被動效果|觸發效果|進化|·強化|'
        r'主動效果|被動加成|起始技|接續技|終結技|衝撞|研發)\s*[：:]\s*'
    )
    for s in blocks:
        m = label_re.match(s)
        if m:
            lab = m.group('label')
            if lab in ('先決', '前提'):
                prereq.append(strip_if(s, lab))
                state = 'effect'
            elif lab in ('加成', '類別', '特殊'):
                note.append(s)
                state = 'effect'
            elif lab == '效果':
                effect.append(strip_if(s, lab))
                state = 'effect'
            elif lab in ('進化', '·強化', '被動效果', '觸發效果', '研發',
                         '主動效果', '被動加成', '起始技', '接續技', '終結技', '衝撞'):
                effect.append(s)
                state = 'effect'
        else:
            if s.strip():
                (text if state == 'text' else effect).append(s)
    return {
        'text': '\n\n'.join(text) or None,
        'prerequisite': '\n\n'.join(prereq) or None,
        'note': '\n\n'.join(note) or None,
        'effect': '\n\n'.join(effect) or None,
    }


def skills_section(title, items):
    return {'kind': 'skills', 'title': title, 'items': items}


def levels_section(title, rows):
    return {'kind': 'levels', 'title': title, 'rows': rows}


def features_section(title, items):
    return {'kind': 'features', 'title': title, 'items': items}


def prose_section(title, text):
    return {'kind': 'prose', 'title': title, 'text': text}


def attachments_section(title, items):
    return {'kind': 'attachments', 'title': title, 'items': items}


def document(pid, name, essence, prerequisite, once_price, summary, sections):
    return {
        'schema': 'uhtrpg-resource/1',
        'id': pid,
        'type': '技藝',
        'name': name,
        'source': SRC + pid[len('jiyi_'):],
        'essence': essence,
        'prerequisite': prerequisite,
        'oncePrice': once_price,
        'summary': summary,
        'sections': sections,
        'notes': [],
    }


def make_level(label, price, text, level=None, traits=None, **extra):
    row = {
        'level': level if level is not None else infer_level(price),
        'label': label,
        'price': price,
        'pool': None,
        'trees': [],
        'traits': traits or [],
        'special': None,
        'text': text,
    }
    row.update(extra)
    return row


# ---------------------------------------------------------------------------
def build_xuantie():
    rel = '玄鐵劍法'
    pg = Page(rel)
    pg.mark(1, 3)
    sections = [prose_section('特殊', strip_if(pg.b(3), '特殊'))]
    items = []
    heads = [4, 9, 17, 26]
    for i, h in enumerate(heads):
        end = heads[i + 1] - 1 if i + 1 < len(heads) else 33
        name, price, tail = split_heading(pg.b(h))
        items.append(make_skill(
            name, level=infer_level(price), price=price, branch='玄鐵劍法',
            prerequisite=tail_prerequisite(tail), text=pg.text(h + 1, end),
        ))
        pg.mark(h, end)
    sections.append(skills_section('玄鐵劍法境界', items))
    pg.mark(34, 35)
    sections.append(prose_section('特殊規則', strip_if(pg.b(35), '特殊規則')))
    items = []
    hlist = [36, 40, 43, 46, 49, 52, 56, 59, 64, 69, 72]
    for i, h in enumerate(hlist):
        end = hlist[i + 1] - 1 if i + 1 < len(hlist) else 74
        name, price, tail = split_heading(pg.b(h))
        items.append(make_skill(
            name, level=infer_level(price), price=price, branch='玄鐵劍法技能樹',
            prerequisite=tail_prerequisite(tail), text=pg.text(h + 1, end),
        ))
        pg.mark(h, end)
    sections.append(skills_section('玄鐵劍法技能樹', items))
    pg.assert_covered()
    return pg, document('jiyi_玄鐵劍法', '玄鐵劍法', None, None, None,
                        pg.b(2), sections)


def build_bai_fen_bai():
    rel = '百分百被空手接白刃'
    pg = Page(rel)
    f2 = raw_fields(pg.raw(2), ['本質', '價格'])
    f3 = raw_fields(pg.raw(3), ['分類', '前提', '描述'])
    pg.mark(1, 4)
    essence = f2['本質']
    price = f2['價格']
    skill = make_skill(
        '百分百被空手接白刃', level=infer_level(price), price=price,
        text=None, effect=pg.b(4), note='分類：' + f3['分類'],
    )
    sections = [skills_section('技能', [skill])]
    pg.assert_covered()
    return pg, document('jiyi_百分百被空手接白刃', '百分百被空手接白刃',
                        essence, f3['前提'], price, f3['描述'], sections)


def build_hongdie():
    rel = '紅蝶十三斬'
    pg = Page(rel)
    pg.mark(1, 14)
    _, price, _ = split_heading(pg.b(1))
    skill = make_skill(
        '紅蝶十三斬', level=infer_level(price), price=price,
        prerequisite=strip_if(pg.b(3), '需求'),
        effect=pg.text(4, 14, '效果'),
    )
    sections = [skills_section('技能', [skill])]
    pg.assert_covered()
    return pg, document('jiyi_紅蝶十三斬', '紅蝶十三斬', None, None, price,
                        pg.b(2), sections)


def build_xiangliu():
    rel = '翔流活心無銘劍'
    pg = Page(rel)
    pg.mark(1, 3)
    pg.mark(4, 8)
    root_name, root_price, _ = split_heading(pg.b(4))
    root = make_skill(
        root_name, level=infer_level(root_price), price=root_price, branch='翔流五勢',
        prerequisite=strip_if(pg.b(5), '前提'), effect=pg.text(6, 8),
    )
    root_items = [root]
    for h in (9, 12, 15, 18, 21):
        name = heading_name(pg.b(h))
        root_items.append(make_skill(
            name, level='D', price=None, branch='翔流五勢',
            text=pg.b(h + 1), effect=pg.b(h + 2),
        ))
        pg.mark(h, h + 2)
    sections = [skills_section('翔流活心無銘劍·翔流五勢', root_items)]

    categories = [
        (
            24, '翔流活心無銘劍·通用技法',
            [(25, 31, False), (32, 38, False), (39, 52, False),
             (53, 65, False), (66, 76, False), (77, 84, True)],
        ),
        (
            85, '翔流活心無銘劍·擔刀技法',
            [(86, 96, False), (97, 98, True), (99, 109, False),
             (110, 118, False), (119, 121, True)],
        ),
        (
            122, '翔流活心無銘劍·引刀技法',
            [(123, 133, False), (134, 142, False), (143, 156, False),
             (157, 159, True)],
        ),
        (
            160, '翔流活心無銘劍·架刀技法',
            [(161, 171, False), (172, 173, True), (174, 175, True),
             (176, 178, True), (179, 181, True), (182, 190, False),
             (191, 199, False), (200, 202, True)],
        ),
        (
            203, '翔流活心無銘劍·逸刀技法',
            [(204, 211, False), (212, 222, False), (223, 224, True),
             (225, 234, False), (235, 237, True)],
        ),
        (
            238, '翔流活心無銘劍·納刀技法',
            [(239, 247, False), (248, 249, True), (250, 257, False),
             (258, 260, True), (261, 267, False), (268, 271, True),
             (272, 275, True), (276, 277, True)],
        ),
    ]
    for head, title, specs in categories:
        pg.mark(head)
        rule = strip_if(pg.b(head), title)
        sections.append(prose_section(title, rule))
        items = []
        for start, end, child in specs:
            raw = pg.b(start)
            try:
                name, price, tail = split_heading(raw)
            except AssertionError:
                name, price, tail = heading_name(raw), None, ''
            parsed = parse_skill_blocks([pg.b(j) for j in range(start + 1, end + 1)])
            if price:
                level = infer_level(price)
            elif child:
                level = None
            else:
                price = 'D+500 或 8XP'
                level = 'D'
            items.append(make_skill(
                name, level=level, price=price, branch=title,
                prerequisite=parsed['prerequisite'], text=parsed['text'],
                effect=parsed['effect'], note=parsed['note'],
            ))
            pg.mark(start, end)
        sections.append(skills_section(title, items))
    pg.assert_covered()
    return pg, document('jiyi_翔流活心無銘劍', '翔流活心無銘劍', None, None, None,
                        pg.text(2, 3), sections)


def build_kuihua():
    rel = '葵花寶典_辟邪劍法'
    pg = Page(rel)
    pg.mark(1, 7)
    essence = strip_if(pg.b(2), '本質')
    summary = strip_if(pg.text(3, 6), '描述')
    sections = [prose_section('特殊', strip_if(pg.b(7), '特殊'))]

    pg.mark(8, 16)
    first_skill = make_skill(
        '先訣', level=None, price=strip_if(pg.b(10), '價格'),
        prerequisite=strip_if(pg.b(9), '前提'),
        text=strip_if(pg.b(12), '描述'),
        effect=pg.text(13, 16),
        note=pg.b(11),
    )
    sections.append(skills_section('先訣', [first_skill]))

    rows, features = [], []
    for h, end in ((17, 24), (25, 32), (33, 40), (41, 48)):
        price = strip_if(pg.b(h + 1), '價格')
        level = infer_level(price)
        label = pg.b(h)
        traits = [x.strip() for x in re.split(r'[，,]', strip_if(pg.b(h + 2), '特性')) if x.strip()]
        desc = strip_if(pg.b(h + 3), '描述')
        detail_blocks = [pg.b(j) for j in range(h + 4, end + 1)]
        detail_map = {}
        for s in detail_blocks:
            matched = None
            for tn in sorted(traits, key=len, reverse=True):
                if re.match(r'^' + re.escape(tn) + r'\s*[：:]', s):
                    matched = tn
                    break
            assert matched, (rel, label, 'unmatched detail', s[:100], traits)
            assert matched not in detail_map, (rel, label, 'duplicate detail', matched)
            detail_map[matched] = strip_if(s, matched)
        assert set(detail_map) == set(traits), (rel, label, traits, list(detail_map))
        rows.append(make_level(label, price, desc, level=level,
                               traits=[{'name': n, 'rank': '無'} for n in traits]))
        for n in traits:
            features.append({'name': n, 'level': level, 'rank': '無', 'text': detail_map[n]})
        pg.mark(h, end)
    sections.append(levels_section('主體等級', rows))
    sections.append(features_section('特性詳述', features))

    pg.mark(49, 52)
    prologue = pg.b(50) + '\n\n' + strip_if(pg.b(51), '描述') + '\n\n' + strip_if(pg.b(52), '特殊')
    sections.append(prose_section('辟邪劍譜', prologue))

    items = []
    label_re = re.compile(r'^(價格|動作|能耗|射程|目標|範圍|描述|效果|被動效果)\s*[：:]\s*(.*)$')
    for h, end in ((53, 57), (58, 67), (68, 77), (78, 86), (87, 96), (97, 106)):
        name = heading_name(pg.b(h))
        fields = {}
        current = None
        for s in (pg.b(j) for j in range(h + 1, end + 1)):
            m = label_re.match(s)
            if m:
                lab, val = m.group(1), m.group(2)
                if lab == '被動效果':
                    current = 'effect'
                    fields.setdefault('effect', []).append('被動效果：' + val)
                elif lab == '效果':
                    current = 'effect'
                    fields.setdefault('effect', []).append(val)
                else:
                    current = {
                        '價格': 'price', '動作': 'action', '能耗': 'cost', '射程': 'range',
                        '目標': 'target', '範圍': 'area', '描述': 'text', '效果': 'effect',
                    }[lab]
                    fields.setdefault(current, []).append(val)
            elif current is not None and s.strip():
                fields.setdefault(current, []).append(s)
        get = lambda k: '\n\n'.join(x for x in fields.get(k, []) if x) or None
        price = get('price')
        items.append(make_skill(
            name, level=infer_level(price), price=price, branch='辟邪劍譜',
            action=get('action'), cost=get('cost'), range_=get('range'),
            area=get('area'), target=get('target'), duration=get('duration'),
            text=get('text'), effect=get('effect'),
        ))
        pg.mark(h, end)
    sections.append(skills_section('辟邪劍譜', items))
    pg.assert_covered()
    return pg, document('jiyi_葵花寶典_辟邪劍法', '葵花寶典_辟邪劍法', essence,
                        None, None, summary, sections)


def build_cangjian():
    rel = '藏劍武學'
    pg = Page(rel)
    pg.mark(1, 4)
    summary = pg.text(2, 4)
    rows = []
    heads = [5, 11, 16, 23]
    for i, h in enumerate(heads):
        end = heads[i + 1] - 1 if i + 1 < len(heads) else 27
        name, price, _ = split_heading(pg.b(h))
        rows.append(make_level(name, price, pg.text(h + 1, end)))
        pg.mark(h, end)
    sections = [levels_section('主體等級', rows)]
    pg.mark(28)
    sections.append(prose_section('持劍之境', strip_if(pg.b(28), '持劍之境')))
    items = []
    hlist = [29, 33, 39, 42, 44, 46, 48]
    for i, h in enumerate(hlist):
        end = hlist[i + 1] - 1 if i + 1 < len(hlist) else 50
        name, price, _ = split_heading(pg.b(h), allow_bare=True)
        items.append(make_skill(
            name, level=infer_level(price), price=price, branch='藏劍武學',
            text=pg.text(h + 1, end),
        ))
        pg.mark(h, end)
    sections.append(skills_section('藏劍武學技能', items))
    pg.assert_covered()
    return pg, document('jiyi_藏劍武學', '藏劍武學', None, None, None, summary, sections)


def build_xudao():
    rel = '虛刀流'
    pg = Page(rel)
    pg.mark(1, 2)
    _, price0, _ = split_heading(pg.b(1))
    sections = []
    for a, b in ((3, 6), (7, 9), (10, 13), (14, 17), (18, 23), (24, 28)):
        title = heading_name(pg.b(a))
        sections.append(prose_section(title, pg.text(a + 1, b)))
        pg.mark(a, b)

    rows = []
    hlist = [29, 34, 39, 44, 48, 53, 58]
    ends = [33, 38, 43, 47, 52, 57, 63]
    for h, end in zip(hlist, ends):
        name, price, _ = split_heading(pg.b(h))
        parsed = parse_skill_blocks([pg.b(j) for j in range(h + 1, end + 1)])
        rows.append(make_skill(
            name, level=infer_level(price), price=price, branch='虛刀流式',
            text=parsed['text'], effect=parsed['effect'], note=parsed['note'],
            prerequisite=parsed['prerequisite'],
        ))
        pg.mark(h, end)
    sections.append(skills_section('虛刀流式', rows))

    items = []
    hlist = [64, 69, 74, 81, 86, 91, 96]
    ends = [68, 73, 80, 85, 90, 95, 100]
    for h, end in zip(hlist, ends):
        name, price, _ = split_heading(pg.b(h))
        parsed = parse_skill_blocks([pg.b(j) for j in range(h + 1, end + 1)])
        items.append(make_skill(
            name, level=infer_level(price), price=price, branch='虛刀流奧義',
            text=parsed['text'], effect=parsed['effect'], note=parsed['note'],
            prerequisite=parsed['prerequisite'],
        ))
        pg.mark(h, end)
    pg.mark(101, 104)
    items.append(make_skill(
        heading_name(pg.b(101)), level=None, price=None, branch='虛刀流奧義',
        text=pg.b(102), effect=pg.b(103), note=pg.b(104),
    ))
    sections.append(skills_section('虛刀流奧義', items))
    pg.assert_covered()
    return pg, document('jiyi_虛刀流', '虛刀流', None, None, price0,
                        pg.b(2), sections)


def build_badao():
    rel = '霸刀三式'
    pg = Page(rel)
    pg.mark(1, 7)
    essence = strip_if(pg.b(2), '本質')
    prereq = strip_if(pg.b(3), '強化前提')
    shared_price = strip_if(pg.b(5), '價格')
    sections = [
        prose_section('專業', strip_if(pg.b(4), '專業')),
        prose_section('招式使用', pg.b(7)),
    ]
    specs = [
        (8, 9, None, 9),
        (10, 11, None, 11),
        (12, 14, 13, 14),
    ]
    items = []
    for h, end, text_i, effect_i in specs:
        items.append(make_skill(
            pg.b(h), level='C', price=shared_price, branch='霸刀三式',
            text=pg.b(text_i) if text_i else None,
            effect=pg.b(effect_i), note=None,
        ))
        pg.mark(h, end)
    sections.append(skills_section('霸刀三式', items))
    pg.assert_covered()
    return pg, document('jiyi_霸刀三式', '霸刀三式', essence, prereq, None,
                        strip_if(pg.b(6), '描述'), sections)


def build_linghu():
    rel = '靈狐劍訣'
    pg = Page(rel)
    pg.mark(1)
    hlist = [2, 5, 8, 11, 14, 17, 20, 23, 26]
    ends = [4, 7, 10, 13, 16, 19, 22, 25, 28]
    items = []
    for h, end in zip(hlist, ends):
        name, price, _ = split_heading(pg.b(h))
        items.append(make_skill(
            name, level=infer_level(price), price=price, branch='靈狐劍訣',
            prerequisite=strip_if(pg.b(h + 1), '先決'),
            effect=pg.text(h + 2, end),
        ))
        pg.mark(h, end)
    sections = [skills_section('靈狐劍訣', items)]
    pg.assert_covered()
    return pg, document('jiyi_靈狐劍訣', '靈狐劍訣', None, None, None, '', sections)


def build_feiyan():
    rel = '飛燕劍'
    pg = Page(rel)
    assert len(pg.stray_texts) == 2, (rel, len(pg.stray_texts))
    pg.mark(1, 5)
    prereq = strip_if(pg.b(3), '前提') + '\n\n' + pg.text(4, 5)
    rows = []
    hlist = [6, 11, 14, 17, 20]
    ends = [10, 13, 16, 19, 21]
    for i, (h, end) in enumerate(zip(hlist, ends)):
        label, price, _ = split_heading(pg.b(h))
        text = pg.text(h + 1, end)
        if i == len(hlist) - 1:
            text = text + '\n\n' + pg.stray_texts[0]
            pg.mark_stray(0)
        rows.append(make_level(label, price, text))
        pg.mark(h, end)
    sections = [levels_section('飛燕劍等級', rows)]
    pg.mark(22, 29)
    title = heading_name(pg.b(22).split('：', 1)[0])
    rule = strip_if(pg.b(22), '飛燕劍技法') + '\n\n' + pg.text(23, 29)
    sections.append(prose_section(title, rule))

    grouped = [
        (30, [31, 32, 33, 34, None, 35], 1),
        (36, [37, 38, 39, 40, 41, 42], None),
        (43, [44, 45, 46, 47, 48, 49], None),
        (50, [51, 52, 53, 54, 55, 56, 57], None),
    ]
    items = []
    for head, nums, stray_idx in grouped:
        pg.mark(head)
        branch = pg.b(head)
        for n in nums:
            if n is None:
                s = pg.stray_texts[stray_idx]
                pg.mark_stray(stray_idx)
            else:
                s = pg.b(n)
            m = re.match(r'^(.*?)\s*[：:]\s*(.*)$', s)
            assert m, (rel, s[:100])
            items.append(make_skill(
                m.group(1).strip(), level=None, price=None, branch=branch,
                effect=m.group(2).strip(), text=None,
            ))
        for n in nums:
            if n is not None:
                pg.mark(n)
    sections.append(skills_section('飛燕劍技法', items))
    pg.assert_covered()
    return pg, document('jiyi_飛燕劍', '飛燕劍', None, prereq, None,
                        pg.b(2), sections)


def build_douliu():
    rel = '鬥流血法'
    pg = Page(rel)
    pg.mark(1, 3)
    price0 = strip_if(pg.b(2), '價格')
    root = make_skill(
        heading_name(pg.b(1)), level=infer_level(price0), price=price0,
        branch='鬥流血法', text=pg.b(3),
    )
    sections = [skills_section('鬥流血法·火神', [root])]

    pg.mark(4, 8)
    pg.mark(9, 17)
    attachments = [
        {'name': pg.b(4), 'relation': '裝備', 'text': pg.text(5, 8)},
        {'name': pg.b(9), 'relation': '能力', 'text': pg.text(10, 17)},
    ]
    sections.append(attachments_section('附屬', attachments))

    hlist = [18, 22, 26, 29, 34, 38, 42]
    ends = [21, 25, 28, 33, 37, 41, 46]
    items = []
    for h, end in zip(hlist, ends):
        name, price, _ = split_heading(pg.b(h))
        parsed = parse_skill_blocks([pg.b(j) for j in range(h + 1, end + 1)])
        items.append(make_skill(
            name, level=infer_level(price), price=price, branch='刃身',
            prerequisite=parsed['prerequisite'], text=parsed['text'],
            effect=parsed['effect'], note=parsed['note'],
        ))
        pg.mark(h, end)
    sections.append(skills_section('刃身', items))
    pg.assert_covered()
    return pg, document('jiyi_鬥流血法', '鬥流血法', None, None, None, '', sections)


def build_guigu():
    rel = '鬼谷縱橫劍'
    pg = Page(rel)
    pg.mark(1)
    summary = pg.b(1).split('：', 1)[1].strip() if '：' in pg.b(1) else ''
    pg.mark(2)
    branch = heading_name(pg.b(2))
    hlist = [3, 5, 7, 9, 11, 13, 15, 17]
    ends = [4, 6, 8, 10, 12, 14, 16, 18]
    items = []
    for h, end in zip(hlist, ends):
        name, price, _ = split_heading(pg.b(h))
        items.append(make_skill(
            name, level=infer_level(price), price=price, branch=branch,
            effect=pg.text(h + 1, end),
        ))
        pg.mark(h, end)
    sections = [skills_section(branch, items)]
    pg.assert_covered()
    return pg, document('jiyi_鬼谷縱橫劍', '鬼谷縱橫劍', None, None, None,
                        summary, sections)


def build_moshen():
    rel = '魔神劍式'
    pg = Page(rel)
    pg.mark(1, 15)
    summary = pg.text(2, 3)
    hlist = [4, 7, 10, 13]
    ends = [6, 9, 12, 15]
    items = []
    for h, end in zip(hlist, ends):
        s = pg.b(h)
        m = re.match(r'^(?P<price>(?:AA|BB|CC|DD|[DCBAS])\s*\+\s*\d+)\s+(?P<name>.+)$', s)
        assert m, (rel, s)
        price, name = m.group('price'), m.group('name').strip()
        items.append(make_skill(
            name, level=infer_level(price), price=price, branch='魔神劍式',
            text=pg.text(h + 1, end),
        ))
    sections = [skills_section('魔神劍式', items)]
    pg.assert_covered()
    return pg, document('jiyi_魔神劍式', '魔神劍式', None, None, None, summary, sections)


def build_hongyi():
    rel = '鴻翼刀法'
    pg = Page(rel)
    pg.mark(1, 3)
    sections = [prose_section('特殊', strip_if(pg.b(3), '特殊'))]
    hlist = [4, 8, 12, 16, 19, 23, 27, 30]
    ends = [7, 11, 15, 18, 22, 26, 29, 33]
    items = []
    for h, end in zip(hlist, ends):
        s = pg.b(h)
        m = re.match(
            r'^(?P<name>.+?)（要求：(?P<req>.*?)價格：\s*(?P<price>[DCBAS]+\s*\+\s*\d+)\s*）$',
            s,
        )
        assert m, (rel, s)
        items.append(make_skill(
            m.group('name').strip(), level=infer_level(m.group('price')),
            price=m.group('price').strip(), branch='鴻翼刀法',
            prerequisite=m.group('req').strip(),
            text=pg.b(h + 1), effect=pg.text(h + 2, end),
        ))
        pg.mark(h, end)
    sections.append(skills_section('鴻翼刀法', items))
    pg.assert_covered()
    return pg, document('jiyi_鴻翼刀法', '鴻翼刀法', None, None, None, pg.b(2), sections)


def build_longjia():
    rel = '龍家劍法'
    pg = Page(rel)
    pg.mark(1, 4)
    price0 = clean(pg.b(2))
    prereq = strip_if(pg.b(3), '前提')
    items = [make_skill(
        '龍家劍法', level=infer_level(price0), price=price0, branch='龍家劍法',
        text=pg.b(4),
    )]
    hlist = [5, 12, 18, 22, 27, 31, 36, 43]
    ends = [11, 17, 21, 26, 30, 35, 42, 49]
    for h, end in zip(hlist, ends):
        items.append(make_skill(
            heading_name(pg.b(h)), level=None, price=None, branch='龍家劍法',
            text=pg.text(h + 1, end),
        ))
        pg.mark(h, end)
    sections = [skills_section('龍家劍法', items)]
    pg.assert_covered()
    return pg, document('jiyi_龍家劍法', '龍家劍法', None, prereq, price0, '', sections)


def build_longqi():
    rel = '龍氣劍'
    pg = Page(rel)
    pg.mark(1, 5)
    name, price, _ = split_heading(pg.b(1))
    skill = make_skill(
        name, level=infer_level(price), price=price, branch='龍氣劍',
        effect=pg.b(4), note=pg.b(5),
    )
    sections = [skills_section('技能', [skill])]
    pg.assert_covered()
    return pg, document('jiyi_龍氣劍', '龍氣劍', None, None, price,
                        pg.text(2, 3), sections)


BUILDERS = {
    'jiyi_玄鐵劍法': build_xuantie,
    'jiyi_百分百被空手接白刃': build_bai_fen_bai,
    'jiyi_紅蝶十三斬': build_hongdie,
    'jiyi_翔流活心無銘劍': build_xiangliu,
    'jiyi_葵花寶典_辟邪劍法': build_kuihua,
    'jiyi_藏劍武學': build_cangjian,
    'jiyi_虛刀流': build_xudao,
    'jiyi_霸刀三式': build_badao,
    'jiyi_靈狐劍訣': build_linghu,
    'jiyi_飛燕劍': build_feiyan,
    'jiyi_鬥流血法': build_douliu,
    'jiyi_鬼谷縱橫劍': build_guigu,
    'jiyi_魔神劍式': build_moshen,
    'jiyi_鴻翼刀法': build_hongyi,
    'jiyi_龍家劍法': build_longjia,
    'jiyi_龍氣劍': build_longqi,
}


def count_doc(d):
    c = dict(levels=0, features=0, skills=0, prose=0, attachments=0)
    for s in d['sections']:
        if s['kind'] == 'levels':
            c['levels'] += len(s['rows'])
        elif s['kind'] == 'features':
            c['features'] += len(s['items'])
        elif s['kind'] == 'skills':
            c['skills'] += len(s['items'])
        elif s['kind'] == 'prose':
            c['prose'] += 1
        elif s['kind'] == 'attachments':
            c['attachments'] += len(s['items'])
    return c


def walk_values(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield k, v
            yield from walk_values(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from walk_values(v)


def check_orphans(d):
    trait_keys, feat_keys = set(), set()
    for s in d['sections']:
        if s['kind'] == 'levels':
            for r in s['rows']:
                for t in r['traits']:
                    trait_keys.add((t['name'], r['level'], t['rank']))
        elif s['kind'] == 'features':
            for f in s['items']:
                feat_keys.add((f['name'], f['level'], f['rank']))
    missing_feats = trait_keys - feat_keys
    extra_feats = feat_keys - trait_keys
    assert not missing_feats, (d['id'], 'traits without features', missing_feats)
    assert not extra_feats, (d['id'], 'features without traits', extra_feats)


def check_document(d):
    txt = json.dumps(d, ensure_ascii=False)
    assert not PROHIBITED.search(txt), (d['id'], PROHIBITED.search(txt).group(0))
    assert d.get('notes') == [], d['id']
    for k, _ in walk_values(d):
        assert k != 'ref', d['id']
    check_orphans(d)


def emit_all():
    os.makedirs(OUT_DIR, exist_ok=True)
    stats = {}
    for pid in J5_NAMES:
        pg, d = BUILDERS['jiyi_' + pid]()
        check_document(d)
        stats[pid] = {
            'blocks': len(pg.blocks),
            'strays': len(pg.stray_texts),
            'strays_used': len(pg.strays_used),
            **count_doc(d),
            'summary_chars': len(d['summary']),
        }
        path = os.path.join(OUT_DIR, 'jiyi_' + pid + '.json')
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
            f.write('\n')
        print('WROTE', path, stats[pid])
    return stats


if __name__ == '__main__':
    emit_all()
