# -*- coding: utf-8 -*-
"""GZ3（假面騎士批次）建檔：parse_blocks → data/gaizao/<id>.json

所有玩家文字一律由原文 <p> blocks 程式化取出；只去欄位前綴，
不摘要、不改字、不補原文沒有的規則。無 REG、不寫 ref。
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

SRC = '資源/改造/特異本質改造/假面騎士'
OUT_DIR = os.path.join(ROOT, 'data', 'gaizao')


def clean(t):
    # parse_blocks 保留 HTML 原始換行；原文段內換行只屬排版，合併為一個空格。
    return re.sub(r'[ \t]*[\r\n]+[ \t]*', ' ', t).strip()


def strip_if(text, label):
    """只移除段首「label：」欄位前綴；沒有前綴則原樣回傳。"""
    m = re.match(r'^\s*' + re.escape(label) + r'\s*[：:]\s*', text)
    return text[m.end():] if m else text


def must_strip(text, label):
    m = re.match(r'^\s*' + re.escape(label) + r'\s*[：:]\s*', text)
    assert m, (label, text[:100])
    return text[m.end():]


def parse_traits(raw):
    out = []
    for part in re.split(r'[，,、]', raw.strip()):
        part = re.sub(r'[。；;.]+$', '', part.strip()).strip()
        if not part:
            continue
        m = re.match(r'^(.+?)\s*[（(]([^（）()]+)[）)]$', part)
        if m:
            out.append({'name': m.group(1).strip(), 'rank': m.group(2).strip()})
        else:
            out.append({'name': part, 'rank': '無'})
    return out


def infer_level(price):
    if not price:
        return None
    m = re.match(r'^(AA|[DCBAS])\+', price.strip())
    return m.group(1) if m else None


def make_row(level, label, price, pool, trees, traits, special, text=None,
             attributes=None):
    row = {
        'level': level,
        'label': label,
        'price': price,
        'pool': None if pool in (None, '無') else pool,
        'trees': [] if trees in (None, '無') else ([trees] if isinstance(trees, str) else trees),
        'traits': traits,
        'special': special,
        'text': text,
    }
    if attributes is not None:
        row['attributes'] = attributes
    return row


def make_feat(name, level, rank, text):
    return {'name': name, 'level': level, 'rank': rank, 'text': text}


META_RE = re.compile(
    r'^(?:本質|價格|分類|體積|前提|使用前提|動作|能耗|射程|目標|範圍|持續|'
    r'描述|效果|詳述|關鍵字|威力值|專業|成分|增幅|進階|研發|特殊|'
    r'盔甲基本屬性|盔甲特殊屬性|武器基本屬性|武器特殊屬性|載具本質|載具類型)'
    r'\s*[：:]'
)
DEDICATED_RE = re.compile(r'^(?:價格|前提|動作|能耗|射程|目標|範圍|持續)\s*[：:]')


class Page:
    def __init__(self, rel):
        self.rel = rel
        self.blocks = [clean(t) for _, _, t in R.parse_blocks(SRC + '/' + rel)]
        self.used = set()

    def b(self, n):
        return self.blocks[n - 1]

    def mark(self, a, b=None):
        if b is None:
            b = a
        assert 1 <= a <= b <= len(self.blocks), (self.rel, a, b, len(self.blocks))
        self.used.update(range(a, b + 1))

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


def feature(pg, name, level, rank, a, b=None, strip=True):
    txt = pg.text(a, b)
    if strip:
        txt = strip_if(txt, name)
    return make_feat(name, level, rank, txt)


def header_top(pg, name, essence_block, prereq_block, price_block, summary_text):
    essence = strip_if(pg.b(essence_block), '本質')
    prereq = strip_if(pg.b(prereq_block), '前提') if prereq_block else None
    price = strip_if(pg.b(price_block), '價格') if price_block else None
    return {
        'schema': 'uhtrpg-resource/1',
        'id': 'gaizao_' + name,
        'type': '改造',
        'name': name,
        'source': SRC + '/' + pg.rel,
        'essence': essence,
        'prerequisite': prereq,
        'oncePrice': price,
        'summary': summary_text,
        'sections': [],
        'notes': [],
    }


def norm_value(line, label):
    return strip_if(line, label)


def build_skills(pg, title, start, end, branch=None, extend_starts=None,
                 end_overrides=None):
    """把 [start,end] 內每一條「價格：」建成 skill；title 是該清單名稱。

    start 是第一件道具的區段起點（名稱所在段）；價格前若還有本質/前提/專業等
    欄位，會往前找到真正的道具名。extend_starts 供「選開：」這類掛在名稱前的
    原文段歸入同一件道具；end_overrides 供清單中獨立註記前的道具收尾。
    """
    extend_starts = extend_starts or {}
    end_overrides = end_overrides or {}
    prices = [n for n in range(start, end + 1) if pg.b(n).startswith('價格')]
    defs = []
    for p in prices:
        j = p - 1
        # 價格前可能是道具名，也可能是本質/前提/專業等欄位；一直退到名稱列。
        while j > start and META_RE.match(pg.b(j)):
            j -= 1
        # 名稱列在其餘欄位前；若一直往前會碰到上一件，代表 start 設定錯。
        assert not META_RE.match(pg.b(j)), (pg.rel, p, 'bad skill title', pg.b(j))
        defs.append({
            'price_idx': p,
            'name_idx': j,
            'start': extend_starts.get(p, j),
        })
    out = []
    for i, d in enumerate(defs):
        raw_name = pg.b(d['name_idx'])
        name = re.sub(r'[：:]\s*$', '', raw_name).strip()
        item_start = d['start']
        if i + 1 < len(defs):
            item_end = defs[i + 1]['start'] - 1
        else:
            item_end = end
        item_end = end_overrides.get(d['price_idx'], item_end)
        assert item_start <= d['name_idx'] <= item_end, (pg.rel, name, item_start, d['name_idx'], item_end)
        content = [(n, pg.b(n)) for n in range(item_start, item_end + 1)
                   if n != d['name_idx']]

        def field(label):
            for _, s in content:
                if re.match(r'^' + re.escape(label) + r'\s*[：:]', s):
                    return strip_if(s, label)
            return None

        price = field('價格')
        prereq = field('前提')
        action = field('動作')
        cost = field('能耗')
        rng = field('射程')
        area = field('範圍')
        target = field('目標')
        duration = field('持續')

        effect_pos = None
        for k, (_, s) in enumerate(content):
            if re.match(r'^效果\s*[：:]', s):
                effect_pos = k
                break
        if effect_pos is not None:
            pre = content[:effect_pos]
            eff = content[effect_pos:]
        else:
            desc_pos = None
            for k, (_, s) in enumerate(content):
                if re.match(r'^(?:描述|詳述)\s*[：:]', s):
                    desc_pos = k
                    break
            if desc_pos is not None:
                pre = content[:desc_pos + 1]
                eff = content[desc_pos + 1:]
            else:
                pre = content
                eff = []

        pre_parts = []
        for _, s in pre:
            if DEDICATED_RE.match(s):
                continue
            s2 = strip_if(strip_if(s, '描述'), '詳述')
            if s2:
                pre_parts.append(s2)
        eff_parts = []
        for idx, (_, s) in enumerate(eff):
            if idx == 0:
                s = strip_if(s, '效果')
            if s:
                eff_parts.append(s)
        text = '\n\n'.join(pre_parts) or None
        effect = '\n\n'.join(eff_parts) or None
        out.append({
            'name': name,
            'level': infer_level(price),
            'price': price,
            'branch': branch or title,
            'prerequisite': prereq,
            'action': action,
            'cost': cost,
            'range': rng,
            'area': area,
            'target': target,
            'duration': duration,
            'text': text,
            'effect': effect,
            'note': None,
        })
    return out


def feature_section(items, title='特性詳述'):
    return {'kind': 'features', 'title': title, 'items': items}


def levels_section(rows, title='主體等級'):
    return {'kind': 'levels', 'title': title, 'rows': rows}


def prose_section(title, text):
    return {'kind': 'prose', 'title': title, 'text': text}


def skills_section(title, items):
    return {'kind': 'skills', 'title': title, 'items': items}


# ---------------------------------------------------------------------------
# 假面騎士Cronus（213 段）
# ---------------------------------------------------------------------------
def build_cronus():
    pg = Page('假面騎士Cronus')
    pg.mark(1, 10)  # 標題/前提/價格/屬性/技能樹/特性/特殊/描述
    data = header_top(pg, '假面騎士Cronus', 1, 2, 3, '')
    data['essence'] = '特異本質'  # 原文無「本質」行；依本頁所屬改造類別。
    data['summary'] = pg.text(8, 10, '描述')
    pg.mark(1, 7)
    traits = parse_traits(must_strip(pg.b(6), '特性'))
    rows = [make_row(
        '一次性', '一次性改造', must_strip(pg.b(3), '價格'), None,
        must_strip(pg.b(5), '技能樹'), traits,
        must_strip(pg.b(7), '特殊'), None, must_strip(pg.b(4), '屬性'),
    )]
    feats = [
        feature(pg, '變身', '一次性', '四特性', 11, 21),
        feature(pg, 'BugvisorⅡ', '一次性', '無', 22, 53),
        feature(pg, 'Pause', '一次性', '雙特性', 54, 56),
    ]
    pg.mark(11, 56)
    s1 = build_skills(pg, '假面騎士Cronus技能樹', 58, 139)
    pg.mark(57, 139)
    s2 = build_skills(pg, '假面騎士Cronus專屬能量道具系列', 143, 213)
    pg.mark(140, 213)
    preamble = pg.text(141, 142, '描述')
    data['sections'] = [
        levels_section(rows, '一次性'),
        feature_section(feats),
        skills_section('假面騎士Cronus技能樹', s1),
        skills_section('假面騎士Cronus專屬能量道具系列', s2),
        prose_section('假面騎士Cronus專屬能量道具系列', preamble),
    ]
    return pg, data


# ---------------------------------------------------------------------------
# 假面騎士Decade（90 段）
# ---------------------------------------------------------------------------
def build_decade():
    pg = Page('假面騎士Decade')
    pg.mark(1, 7)
    data = header_top(pg, '假面騎士Decade', 1, None, 2, '')
    data['essence'] = '特異本質'  # 原文無「本質」行；依本頁所屬改造類別。
    data['summary'] = pg.text(7, 7, '描述')
    traits = parse_traits(must_strip(pg.b(5), '特性'))
    rows = [make_row(
        '一次性', '一次性改造', must_strip(pg.b(2), '價格'), None,
        must_strip(pg.b(4), '技能樹'), traits,
        must_strip(pg.b(6), '特殊'), None, must_strip(pg.b(3), '屬性'),
    )]
    feats = [
        feature(pg, '變身', '一次性', '四特性', 8, 18),
        feature(pg, '次元感官', '一次性', '無', 19, 19),
        feature(pg, '騎士武裝', '一次性', '雙特性', 20, 41),
    ]
    pg.mark(8, 41)
    sk = build_skills(pg, '假面騎士Decade技能樹', 43, 90)
    pg.mark(42, 90)
    data['sections'] = [
        levels_section(rows, '一次性'),
        feature_section(feats),
        skills_section('假面騎士Decade技能樹', sk),
    ]
    return pg, data


# ---------------------------------------------------------------------------
# 假面騎士EVOL（133 段）
# ---------------------------------------------------------------------------
def build_evol():
    pg = Page('假面騎士EVOL')
    pg.mark(1, 5)
    data = header_top(pg, '假面騎士EVOL', 2, None, None, '')
    data['oncePrice'] = None
    data['summary'] = pg.text(3, 3, '描述')
    prose = pg.text(4, 5)
    prose = strip_if(strip_if(prose, '特殊'), '特殊')
    pg.mark(1, 5)

    specs = [
        # head, end, price, attr, special, traits, desc, level features
        (6, 16, 7, 9, 10, 11, 12, [
            ('攻擊強化', 13, 13, '無'), ('防禦強化', 14, 14, '無'),
            ('速度強化', 15, 15, '無'), ('身體堅韌', 16, 16, '無')]),
        (17, 39, 18, 19, 20, 21, 22, [
            ('敏銳感知', 23, 23, '無'), ('變身煙霧槍', 24, 39, '三特性')]),
        (40, 52, 41, 42, 43, 44, 45, [
            ('變身煙霧系統', 46, 52, '雙特性')]),
        (53, 61, 54, 55, 56, 57, 58, [
            ('眼鏡蛇之毒', 59, 60, '無'), ('毒素免疫', 61, 61, '雙特性')]),
        (62, 75, 63, 64, 65, 66, 67, [
            ('Evol變身', 68, 75, '五特性')]),
        (76, 83, 77, 78, 79, 80, 81, [
            ('EvolticFinish', 82, 82, '雙特性'), ('宇宙生命體', 83, 83, '雙特性')]),
        (84, 97, 85, 86, 87, 88, 89, [
            ('黑洞進化', 90, 97, '五特性')]),
        (98, 109, 99, 100, 101, 102, 103, [
            ('黑洞', 104, 109, '四特性')]),
        (110, 117, 111, 112, 113, 114, 115, [
            ('超越', 116, 117, '三特性')]),
        (118, 133, 119, 120, 121, 122, 123, [
            ('星體傳輸', 124, 124, '無'), ('吞噬星體', 125, 133, '三特性')]),
    ]
    rows, feats = [], []
    for head, end, price_i, attr_i, sp_i, tr_i, desc_i, fspecs in specs:
        price = must_strip(pg.b(price_i), '價格')
        level = infer_level(price)
        label = pg.b(head)
        traits = parse_traits(must_strip(pg.b(tr_i), '特性'))
        rows.append(make_row(
            level, label, price, None, [], traits,
            must_strip(pg.b(sp_i), '特殊'),
            pg.text(desc_i, desc_i, '描述'),
            must_strip(pg.b(attr_i), '屬性'),
        ))
        rankmap = {n: r for n, _, _, r in fspecs}
        for n, a, b, _ in fspecs:
            feats.append(feature(pg, n, level, rankmap[n], a, b))
        pg.mark(head, end)
    data['sections'] = [
        levels_section(rows),
        feature_section(feats),
        prose_section('特殊', prose),
    ]
    return pg, data


# ---------------------------------------------------------------------------
# 假面騎士Geiz（311 段）
# ---------------------------------------------------------------------------
def build_geiz():
    pg = Page('假面騎士Geiz')
    pg.mark(1, 9)
    data = header_top(pg, '假面騎士Geiz', 2, None, 3, '')
    data['summary'] = pg.text(9, 9, '描述')
    traits = parse_traits(must_strip(pg.b(6), '特性'))
    rows = [make_row(
        '一次性', '一次性改造', must_strip(pg.b(3), '價格'), None,
        must_strip(pg.b(7), '技能樹'), traits,
        must_strip(pg.b(8), '特殊'), None, must_strip(pg.b(4), '屬性'),
    )]
    f = feature(pg, '騎士武裝', '一次性', '四特性', 10, 18)
    pg.mark(1, 18)
    s1 = build_skills(pg, '假面騎士專屬裝備', 20, 214,
                      end_overrides={41: 49})
    s2 = build_skills(pg, '假面騎士Geiz技能樹', 216, 311)
    pg.mark(19, 214)
    pg.mark(215, 311)
    note = pg.text(50, 50, '裝甲駕馭表')
    data['sections'] = [
        levels_section(rows, '一次性'),
        feature_section([f]),
        skills_section('假面騎士專屬裝備', s1),
        skills_section('假面騎士Geiz技能樹', s2),
        prose_section('裝甲駕馭表', note),
    ]
    return pg, data


# ---------------------------------------------------------------------------
# 假面騎士Grease（53 段）
# ---------------------------------------------------------------------------
def build_grease():
    pg = Page('假面騎士Grease')
    pg.mark(1, 7)
    data = header_top(pg, '假面騎士Grease', 1, None, 2, '')
    data['essence'] = '特異本質'  # 原文無「本質」行；依本頁所屬改造類別。
    data['summary'] = pg.text(7, 7, '描述')
    traits = parse_traits(must_strip(pg.b(5), '特性'))
    rows = [make_row(
        '一次性', '一次性改造', must_strip(pg.b(2), '價格'), None,
        must_strip(pg.b(4), '技能樹'), traits,
        must_strip(pg.b(6), '特殊'), None, must_strip(pg.b(3), '屬性'),
    )]
    feats = [
        feature(pg, '好戰', '一次性', '正負特性', 8, 10),
        feature(pg, '變身', '一次性', '雙特性', 11, 20),
        feature(pg, '雙重破壞者', '一次性', '雙特性', 21, 31),
    ]
    pg.mark(8, 31)
    s = build_skills(pg, 'B級專屬變身形態購買權', 33, 53)
    pg.mark(32, 53)
    data['sections'] = [
        levels_section(rows, '一次性'),
        feature_section(feats),
        skills_section('B級專屬變身形態購買權', s),
    ]
    return pg, data


# ---------------------------------------------------------------------------
# 假面騎士kaixa（53 段）
# ---------------------------------------------------------------------------
def build_kaixa():
    pg = Page('假面騎士kaixa')
    pg.mark(1, 8)
    data = header_top(pg, '假面騎士kaixa', 1, 2, 3, '')
    data['essence'] = '特異本質'  # 原文無「本質」行；依本頁所屬改造類別。
    data['summary'] = pg.text(8, 8, '描述')
    traits = [
        {'name': 'Orphnoch印記', 'rank': '負特性'},
        {'name': 'kaixa變身', 'rank': '九特性'},
    ]
    rows = [make_row(
        '一次性', '一次性改造', must_strip(pg.b(3), '價格'), None,
        [], traits, must_strip(pg.b(7), '特殊'), None,
        must_strip(pg.b(4), '屬性'),
    )]
    feats = [
        feature(pg, 'Orphnoch印記', '一次性', '負特性', 9, 9),
        feature(pg, 'kaixa變身', '一次性', '九特性', 10, 35, strip=False),
    ]
    pg.mark(9, 35)
    s = build_skills(pg, '假面騎士kaixa 專屬物品', 37, 53)
    pg.mark(36, 53)
    data['sections'] = [
        levels_section(rows, '一次性'),
        feature_section(feats),
        skills_section('假面騎士kaixa 專屬物品', s),
    ]
    return pg, data


# ---------------------------------------------------------------------------
# 假面騎士KUUGA（393 段）
# ---------------------------------------------------------------------------
def build_kuuga():
    pg = Page('假面騎士KUUGA')
    pg.mark(1, 5)
    data = header_top(pg, '假面騎士KUUGA', 3, 4, None, '')
    data['summary'] = pg.text(5, 5, '總描述')
    data['oncePrice'] = None

    specs = [
        # head, end, prereq, price, attr, pool, tree, traits, desc, features
        (6, 17, None, 7, 8, 9, 10, 11, 12, [
            ('騎士變身', '雙特性', 13, 15), ('恢復力', '無', 16, 16),
            ('腰帶弱點', '負特性', 17, 17)]),
        (18, 24, None, 19, 20, None, 21, 22, 23, [
            ('全能姿態', '雙特性', 24, 24)]),
        (25, 34, 26, 27, 28, None, 29, 30, 31, [
            ('昇華-金之力', '雙特性', 32, 34)]),
        (35, 42, 36, 37, 38, None, 39, 40, 41, [
            ('驚異全能', '雙特性', 42, 42)]),
        (43, 53, None, 44, 45, None, 46, 47, 48, [
            ('不完全的究極力量', '無', 49, 50), ('不死之身', '無', 51, 53)]),
    ]
    rows, feats = [], []
    prereq_texts = []
    for head, end, pre_i, price_i, attr_i, pool_i, tree_i, tr_i, desc_i, fspecs in specs:
        price = must_strip(pg.b(price_i), '價格')
        level = infer_level(price)
        label = pg.b(head)
        traits = parse_traits(must_strip(pg.b(tr_i), '特性'))
        pool = must_strip(pg.b(pool_i), '能量池') if pool_i else None
        prereq = must_strip(pg.b(pre_i), '前提') if pre_i else None
        if prereq:
            prereq_texts.append('前提：' + prereq)
        rows.append(make_row(
            level, label, price, pool, must_strip(pg.b(tree_i), '技能樹'),
            traits, None, pg.text(desc_i, desc_i, '描述'),
            must_strip(pg.b(attr_i), '屬性'),
        ))
        if prereq:
            rows[-1]['prerequisite'] = prereq
        rankmap = {n: r for n, r, _, _ in fspecs}
        for n, _, a, b in fspecs:
            feats.append(feature(pg, n, level, rankmap[n], a, b))
        pg.mark(head, end)

    energy_rule = pg.text(55, 60)
    pg.mark(54, 60)
    skill_specs = [
        ('D級假面騎士KUUGA技能樹', 62, 100, 61, 100),
        ('C級假面騎士KUUGA技能樹', 102, 239, 101, 239),
        ('B級假面騎士KUUGA技能樹', 241, 320, 240, 320),
        ('A級假面騎士KUUGA技能樹', 322, 358, 321, 358),
        ('S級假面騎士KUUGA技能樹', 360, 393, 359, 393),
    ]
    skill_sections = []
    for title, a, b, h, z in skill_specs:
        items = build_skills(pg, title, a, b)
        pg.mark(h, z)
        skill_sections.append(skills_section(title, items))
    data['sections'] = [
        levels_section(rows),
        feature_section(feats),
        *skill_sections,
        prose_section('封印能量', energy_rule),
        prose_section('等級前提', '\n\n'.join(prereq_texts)),
    ]
    return pg, data


# ---------------------------------------------------------------------------
# 假面騎士Rogue（77 段）
# ---------------------------------------------------------------------------
def build_rogue():
    pg = Page('假面騎士Rogue')
    pg.mark(1, 7)
    data = header_top(pg, '假面騎士Rogue', 1, None, 2, '')
    data['essence'] = '特異本質'  # 原文無「本質」行；依本頁所屬改造類別。
    data['summary'] = pg.text(7, 7, '描述')
    traits = parse_traits(must_strip(pg.b(5), '特性'))
    rows = [make_row(
        '一次性', '一次性改造', must_strip(pg.b(2), '價格'), None,
        must_strip(pg.b(4), '技能樹'), traits,
        must_strip(pg.b(6), '特殊'), None, must_strip(pg.b(3), '屬性'),
    )]
    feats = [
        feature(pg, '好戰', '一次性', '正負特性', 8, 10),
        feature(pg, '變身', '一次性', '雙特性', 11, 23),
        feature(pg, '星雲煙霧步槍', '一次性', '三特性', 24, 52),
    ]
    pg.mark(8, 52)
    s = build_skills(pg, '假面騎士Rogue技能樹', 54, 77)
    pg.mark(53, 77)
    data['sections'] = [
        levels_section(rows, '一次性'),
        feature_section(feats),
        skills_section('假面騎士Rogue技能樹', s),
    ]
    return pg, data


# ---------------------------------------------------------------------------
# 假面騎士Wizard（857 段）
# ---------------------------------------------------------------------------
def build_wizard():
    pg = Page('假面騎士Wizard')
    pg.mark(1, 3)
    data = header_top(pg, '假面騎士Wizard', 2, None, None, '')
    data['oncePrice'] = None
    data['summary'] = pg.text(3, 3)

    specs = [
        # head, end, price, attr, pool, traits, tree, special, desc, features
        (4, 14, 5, 6, 7, 8, 9, 10, 11, [
            ('元素指環', '雙特性', 12, 12), ('魔力法袍', '無', 13, 13),
            ('魅影魔力', '無', 14, 14)]),
        (15, 23, 16, 17, None, 18, 19, 20, 21, [
            ('變身強化', '雙特性', 22, 22), ('魔力灌注', '雙特性', 23, 23)]),
        (24, 40, 25, 26, None, 27, 28, 29, 30, [
            ('魔力透晰', '無', 31, 31), ('龍計時', '三特性', 32, 40)]),
        (41, 48, 42, 43, None, 44, 45, 46, 47, [
            ('昇華形態', '四特性', 48, 48)]),
    ]
    rows, feats = [], []
    for head, end, price_i, attr_i, pool_i, tr_i, tree_i, sp_i, desc_i, fspecs in specs:
        price = must_strip(pg.b(price_i), '價格')
        level = infer_level(price)
        traits = parse_traits(must_strip(pg.b(tr_i), '特性'))
        rows.append(make_row(
            level, pg.b(head), price,
            must_strip(pg.b(pool_i), '能量池') if pool_i else None,
            must_strip(pg.b(tree_i), '技能樹'), traits,
            must_strip(pg.b(sp_i), '特殊'),
            pg.text(desc_i, desc_i, '描述'),
            must_strip(pg.b(attr_i), '屬性'),
        ))
        rankmap = {n: r for n, r, _, _ in fspecs}
        for n, _, a, b in fspecs:
            feats.append(feature(pg, n, level, rankmap[n], a, b))
        pg.mark(head, end)

    # 裝備/戒指/技能樹：每個原文分類是一個 skills section。
    eq_specs = [
        # title, item start, item end, heading start, heading end
        ('Wizard專屬裝備', 51, 110, 49, 110),
        ('D級元素戒指', 119, 158, 118, 158),
        ('D級咒語戒指（咒語戒指被視作技能）', 160, 217, 159, 217),
        ('C級元素戒指', 219, 253, 218, 253),
        ('C級咒語戒指（咒語戒指被視作技能）', 255, 346, 254, 346),
        ('B級元素戒指', 348, 355, 347, 355),
        ('B級咒語戒指', 357, 448, 356, 448),
        ('B級騎士戒指', 451, 482, 449, 482),
        ('A級元素戒指', 484, 533, 483, 533),
        ('A級咒語戒指', 535, 556, 534, 556),
        ('A級騎士戒指', 558, 619, 557, 619),
        ('D級技能樹', 622, 662, 620, 662),
        ('C級技能樹', 664, 817, 663, 817),
        ('B級技能樹', 819, 826, 818, 826),
        ('A級技能樹', 828, 857, 827, 857),
    ]
    skill_sections = []
    for title, a, b, h, z in eq_specs:
        items = build_skills(pg, title, a, b)
        pg.mark(h, z)
        skill_sections.append(skills_section(title, items))

    p1 = pg.text(50, 50)
    p2 = pg.text(112, 117)
    p3 = pg.text(450, 450)
    p4 = strip_if(pg.text(621, 621), '特殊')
    # heading 49/111/449/620 是 prose 或 skills 的結構標題，已由上列 mark 涵蓋。
    pg.mark(49, 50)
    pg.mark(111, 117)
    pg.mark(449, 450)
    pg.mark(620, 621)

    data['sections'] = [
        levels_section(rows),
        feature_section(feats),
        *skill_sections,
        prose_section('Wizard專屬裝備', p1),
        prose_section('Wizard的魔法戒指', p2),
        prose_section('B級騎士戒指', p3),
        prose_section('D級技能樹', p4),
    ]
    return pg, data


# ---------------------------------------------------------------------------
# Overlord改造（68 段）
# ---------------------------------------------------------------------------
def build_overlord():
    pg = Page('Overlord改造')
    pg.mark(1, 15)
    data = header_top(pg, 'Overlord改造', 2, 3, 4, '')
    data['summary'] = pg.text(6, 9)
    traits = parse_traits(must_strip(pg.b(13), '特性'))
    attrs = must_strip(pg.b(11), '屬性')
    rows = [make_row(
        '一次性', 'A級', must_strip(pg.b(4), '價格'), None,
        must_strip(pg.b(12), '技能樹'), traits,
        must_strip(pg.b(14), '特殊'), None, attrs,
    )]
    feats = [
        feature(pg, '開啓森林', '一次性', '無', 16, 17),
        feature(pg, '森林覆蓋', '一次性', '無', 18, 21),
        feature(pg, '超凡植物', '一次性', '無', 22, 22),
        make_feat('自由屬性分配', '一次性', '無', attrs),
    ]
    pg.mark(16, 22)
    sk = build_skills(pg, 'overlord技能樹', 24, 68, extend_starts={66: 64})
    pg.mark(23, 68)
    data['sections'] = [
        levels_section(rows, '一次性'),
        feature_section(feats),
        skills_section('overlord技能樹', sk),
    ]
    return pg, data


BUILDERS = [
    build_cronus, build_decade, build_evol, build_geiz, build_grease,
    build_kaixa, build_kuuga, build_rogue, build_wizard, build_overlord,
]


def dump_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


def audit(data, pg, count_feats, count_skills, count_prose):
    # traits ↔ features：同名、同級、同 rank，orphan 0。
    fmap = {}
    for f in count_feats:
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
                assert fmap[key]['rank'] == t['rank'], (
                    'rank mismatch', data['id'], key, fmap[key]['rank'], t['rank'])
                seen.add(key)
    extra = set(fmap) - seen
    assert not extra, ('orphan feature', data['id'], extra)

    # 玩家 regex：只掃玩家字串，ids/schema/source 除外。
    bad_re = re.compile(
        r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG')
    def walk(v, path=''):
        if isinstance(v, str):
            if path not in ('id', 'schema', 'source'):
                m = bad_re.search(v)
                assert not m, ('regex hit', data['id'], path, m.group(0), v[:120])
        elif isinstance(v, dict):
            for k, x in v.items():
                walk(x, path + '.' + k if path else k)
        elif isinstance(v, list):
            for i, x in enumerate(v):
                walk(x, path + f'[{i}]')
    walk(data)
    assert data['notes'] == []
    pg.assert_covered()


def stats_of(data):
    secs = data['sections']
    c = {'levels': 0, 'features': 0, 'skills': 0, 'prose': 0}
    for s in secs:
        if s['kind'] == 'levels':
            c['levels'] += len(s['rows'])
        elif s['kind'] in ('features', 'skills'):
            c[s['kind']] += len(s['items'])
        elif s['kind'] == 'prose':
            c['prose'] += 1
    return c


def main():
    results = []
    for fn in BUILDERS:
        pg, data = fn()
        feats = [f for s in data['sections'] if s['kind'] == 'features' for f in s['items']]
        skills = [x for s in data['sections'] if s['kind'] == 'skills' for x in s['items']]
        prose = [s for s in data['sections'] if s['kind'] == 'prose']
        audit(data, pg, feats, skills, prose)
        out = os.path.join(OUT_DIR, data['id'] + '.json')
        dump_json(out, data)
        st = stats_of(data)
        results.append({
            'id': data['id'], 'blocks': len(pg.blocks),
            'used': len(pg.used), **st, 'summary': len(data['summary'] or ''),
            'sections': len(data['sections']),
        })
        print('built:', data['id'], results[-1])
    print('TOTAL files:', len(results))


if __name__ == '__main__':
    main()
