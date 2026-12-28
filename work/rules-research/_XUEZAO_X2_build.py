# -*- coding: utf-8 -*-
"""X2（17 檔人類/特異本質血統）建檔：parse_blocks/parse_strays → data/bloodline/<id>.json

玩家文字一律由原文 blocks（或 parse_strays）程式化抽取；只去欄位/段首前綴，
不摘要、不改字、不補原文沒有的規則。無 ref；notes=[]。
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

SRC = '資源/血統'
OUT_DIR = os.path.join(ROOT, 'data', 'bloodline')


def clean(t):
    return re.sub(r'[ \t]*[\r\n]+[ \t]*', ' ', t).strip()


def strip_if(text, label):
    m = re.match(r'^\s*' + re.escape(label) + r'\s*[：:]\s*', text)
    return text[m.end():] if m else text


def strip_label(text, label):
    """段首「label：」前綴；容許 label 前後有引號、冒號前空白。"""
    pat = r'^\s*[“\"「『]?' + re.escape(label) + r'[”\"」』]?\s*[：:]\s*'
    m = re.match(pat, text)
    return text[m.end():] if m else text


def must_strip(text, label):
    m = re.match(r'^\s*' + re.escape(label) + r'\s*[：:]\s*', text)
    assert m, (label, text[:80])
    return text[m.end():]


def parse_traits(raw):
    raw = raw.strip()
    if '；' in raw:
        parts = raw.split('；')
    else:
        parts = re.split(r'[，,、]', raw)
    return parse_trait_parts(parts)


def parse_trait_parts(parts):
    out = []
    for part in parts:
        part = re.sub(r'[。；;.\s]+$', '', part.strip()).strip()
        if not part:
            continue
        m = re.match(r'^(.+?)\s*[（(]([^（）()]+)[）)]$', part)
        if m:
            out.append({'name': m.group(1).strip(), 'rank': m.group(2).strip()})
        else:
            out.append({'name': part, 'rank': '無'})
    return out


def split_labeled(text, labels):
    """依序在 text 中找 label 欄位；回傳 (leading, {label: value})。"""
    positions = []
    pos = 0
    for lab in labels:
        m = re.search(re.escape(lab) + r'\s*[：:]', text[pos:])
        assert m, (lab, text[:100])
        start = pos + m.start()
        end = pos + m.end()
        positions.append((lab, start, end))
        pos = end
    leading = text[:positions[0][1]].strip()
    out = {}
    for i, (lab, start, end) in enumerate(positions):
        stop = positions[i + 1][1] if i + 1 < len(positions) else len(text)
        out[lab] = text[end:stop].strip()
    return leading, out


class Page:
    def __init__(self, rel):
        self.rel = rel
        self.blocks = [clean(t) for _, _, t in R.parse_blocks(SRC + '/' + rel)]
        self.strays = [(a, k, clean(t)) for a, k, _, t in R.parse_strays(SRC + '/' + rel)]
        self.used = set()
        self.stray_used = set()
        self.dropped = {}

    def b(self, n):
        return self.blocks[n - 1]

    def s(self, anchor, k):
        for a, kk, t in self.strays:
            if a == anchor and kk == k:
                self.stray_used.add((a, kk))
                return t
        raise KeyError((self.rel, anchor, k))

    def mark(self, *args):
        if len(args) == 1:
            a = b = args[0]
        else:
            a, b = args
        assert 1 <= a <= b <= len(self.blocks), (self.rel, a, b, len(self.blocks))
        self.used.update(range(a, b + 1))

    def drop(self, n, why):
        self.dropped[n] = why
        self.used.add(n)


def header(pg, id_, name, summary='', prerequisite=None, oncePrice=None):
    return {
        'schema': 'uhtrpg-resource/1',
        'id': id_,
        'type': '血統',
        'name': name,
        'source': SRC + '/' + pg.rel,
        'essence': '特異本質',
        'prerequisite': prerequisite,
        'oncePrice': oncePrice,
        'summary': summary,
        'sections': [],
        'notes': [],
    }


def levels_section(rows, title='主體等級'):
    return {'kind': 'levels', 'title': title, 'rows': rows}


def features_section(items, title='特性詳述'):
    return {'kind': 'features', 'title': title, 'items': items}


def skills_section(title, items):
    return {'kind': 'skills', 'title': title, 'items': items}


def prose_section(title, text):
    return {'kind': 'prose', 'title': title, 'text': text}


def mklevel(pg, level, label, *, label_blocks=None, price_i=None, attr_i=None,
            pool_i=None, pool_label='能量池', tree_i=None, tree_label='技能樹',
            traits_i=None, traits_parts=None, special_i=None, desc=None):
    attributes = strip_if(pg.b(attr_i), '屬性') if attr_i else None
    price = strip_if(pg.b(price_i), '價格') if price_i else None
    pool = None
    if pool_i:
        v = strip_if(pg.b(pool_i), pool_label)
        pool = None if v.strip() in ('', '無') else v
    trees = []
    if tree_i:
        v = strip_if(pg.b(tree_i), tree_label).strip()
        if v and v != '無':
            trees = [v]
    if traits_parts is not None:
        traits = parse_trait_parts(traits_parts)
    elif traits_i:
        traits = parse_traits(strip_if(pg.b(traits_i), '特性'))
    else:
        traits = []
    special = None
    if special_i:
        v = strip_if(pg.b(special_i), '特殊').strip()
        special = None if v in ('', '無') else v
    text = None
    if desc is not None:
        a, b = (desc, desc) if isinstance(desc, int) else desc
        parts = [pg.b(n) for n in range(a, b + 1)]
        parts[0] = strip_if(parts[0], '描述')
        text = '\n\n'.join(p for p in parts if p)
        pg.mark(a, b)
    for n in (price_i, attr_i, pool_i, tree_i, traits_i, special_i):
        if n:
            pg.mark(n)
    if label_blocks:
        for n in label_blocks:
            pg.mark(n)
    row = {
        'level': level,
        'label': label,
        'price': price,
        'pool': pool,
        'trees': trees,
        'traits': traits,
        'special': special,
        'text': text,
    }
    if attributes is not None:
        row['attributes'] = attributes
    return row


def feat(pg, name, level, rank, a=None, b=None, strip=None, text=None):
    if text is not None:
        return {'name': name, 'level': level, 'rank': rank, 'text': text}
    b = a if b is None else b
    parts = [pg.b(n) for n in range(a, b + 1)]
    parts[0] = strip_label(parts[0], strip or name)
    pg.mark(a, b)
    return {'name': name, 'level': level, 'rank': rank,
            'text': '\n\n'.join(p for p in parts if p)}


def title_of(pg, n):
    return re.sub(r'\s*[：:]\s*$', '', pg.b(n)).strip()


# ---------------------------------------------------------------------------
META_RE = re.compile(
    r'^(?:本質|價格|分類|體積|前提|使用前提|動作|能耗|射程|目標|範圍|持續|'
    r'描述|效果|詳述|關鍵字|威力值|專業|成分|增幅|進階|研發|特殊|'
    r'意志\s*DC|DC\s*[：:]|盔甲基本屬性|盔甲特殊屬性|武器基本屬性|武器特殊屬性|'
    r'載具本質|載具類型)\s*[：:]'
)
DEDICATED_RE = re.compile(
    r'^(?:價格|前提|動作|能耗|射程|目標|範圍|持續|意志\s*DC|DC)\s*[：:]'
)


def build_skills(pg, title, a, b, *, overrides=None, extras=None, branches=None,
                 skip_names=None):
    """把 [a,b] 內每個「價格：」建為 skill；overrides={price_idx:{name,start}}；
    extras=[{name,price,start,action?}] 供無價格或名稱在游離段的條目。"""
    overrides = overrides or {}
    extras = extras or []
    branches = branches or {}
    defs = []
    for p in range(a, b + 1):
        if not pg.b(p).startswith('價格'):
            continue
        if p in overrides:
            d = overrides[p]
            name, start = d['name'], d['start']
            name_idx = d.get('name_idx')
        else:
            j = p - 1
            while j >= a and META_RE.match(pg.b(j)):
                j -= 1
            assert j >= a, (pg.rel, 'no skill name before price', p)
            name = re.sub(r'\s*[：:]\s*$', '', pg.b(j)).strip()
            start = j
            name_idx = j
        defs.append({'name': name, 'price_idx': p, 'start': start,
                     'name_idx': name_idx})
    for e in extras:
        defs.append({'name': e['name'], 'price_idx': None, 'start': e['start'],
                     'name_idx': e.get('name_idx'), 'extra': e})
    defs.sort(key=lambda d: d['start'])
    starts = [d['start'] for d in defs]

    out = []
    for i, d in enumerate(defs):
        end = (starts[i + 1] - 1) if i + 1 < len(starts) else b
        content = [n for n in range(d['start'], end + 1) if n != d['name_idx']]
        pg.mark(d['start'], end)

        def field(label):
            for n in content:
                s = pg.b(n)
                if re.match(r'^' + re.escape(label) + r'\s*[：:]', s):
                    v = strip_if(s, label)
                    return v if v.strip() else None
            return None

        extra = d.get('extra') or {}
        price = extra.get('price') if extra else field('價格')
        prereq = field('前提')
        action = extra.get('action') if extra else field('動作')
        cost = field('能耗')
        dc = field('意志 DC')
        if dc is None:
            dc = field('DC')
        rng = field('射程')
        area = field('範圍')
        target = field('目標')
        duration = field('持續')

        text_parts, eff_parts = [], []
        mode = 'text'
        for n in content:
            s = pg.b(n)
            if re.match(r'^效果\s*[：:]', s):
                mode = 'effect'
                s2 = strip_if(s, '效果')
                if s2:
                    eff_parts.append(s2)
                continue
            if mode == 'text':
                if DEDICATED_RE.match(s):
                    continue
                s2 = strip_if(strip_if(s, '描述'), '詳述')
                if s2:
                    text_parts.append(s2)
            else:
                eff_parts.append(s)

        level = None
        if price:
            m = re.match(r'^(AA|[DCBAS])\s*\+', price.strip())
            if m:
                level = m.group(1)
        item = {
            'name': d['name'],
            'level': level,
            'price': price,
            'action': action,
            'cost': cost,
            'dc': dc,
            'range': rng,
            'area': area,
            'target': target,
            'duration': duration,
            'text': '\n\n'.join(text_parts) or None,
            'effect': '\n\n'.join(eff_parts) or None,
            'note': None,
            'prerequisite': prereq,
            'produces': None,
        }
        branch = extra.get('branch') if extra else None
        if branch is None and d['price_idx'] is not None:
            branch = branches.get(d['price_idx'])
        if branch:
            item['branch'] = branch
        if skip_names and d['name'] in skip_names:
            continue
        out.append(item)
    return out


# ===========================================================================
def build_21():
    pg = Page('人類/特異本質/21世紀的夜霧殺人鬼')
    parts = [strip_if(pg.b(3), '描述')] + [pg.b(n) for n in range(4, 7)]
    summary = '\n\n'.join(parts)
    pg.mark(1, 7)
    rows = [
        mklevel(pg, 'D', pg.b(8) + pg.b(9), label_blocks=[8, 9], attr_i=10,
                pool_i=11, tree_i=12, traits_i=13, special_i=14, desc=15),
        mklevel(pg, 'C', pg.b(20) + pg.b(21), label_blocks=[20, 21], attr_i=22,
                tree_i=23, traits_i=24, special_i=25),
        mklevel(pg, 'B', pg.b(32) + pg.b(33), label_blocks=[32, 33], attr_i=34,
                tree_i=35, traits_i=36, special_i=37),
        mklevel(pg, 'A', pg.b(40) + pg.b(41), label_blocks=[40, 41], attr_i=42,
                tree_i=43, traits_i=44, special_i=45),
    ]
    feats = [
        feat(pg, '最高罪犯的榮耀感', 'D', '無', 16),
        feat(pg, '剃刀傑克', 'D', '無', 17, 18),
        feat(pg, '獵狗', 'D', '無', 19),
        feat(pg, '猩紅大衣的食腐鴉', 'C', '負特性', 26),
        feat(pg, '路燈下的白色刀刃', 'C', '無', 27),
        feat(pg, '優雅的獵人', 'C', '無', 28),
        feat(pg, '對綿羊舉起屠刀', 'C', '無', 29, 31),
        feat(pg, '以刺刀作爲告白', 'B', '雙特性', 38),
        feat(pg, '血紅菸斗', 'B', '無', 39),
        feat(pg, '不眠不止死亡華爾茲', 'A', '無', 46),
        feat(pg, '銀色帶血蝴蝶', 'A', '雙特性', 47),
        feat(pg, '賜我不盡財藏', 'A', '無', 48),
    ]
    skills = []
    for head_i, a, b in [(49, 50, 84), (85, 86, 105), (106, 107, 147),
                         (148, 149, 176)]:
        pg.mark(head_i)
        title = title_of(pg, head_i)
        if head_i == 148:
            first = pg.s(148, 1)
            items = build_skills(
                pg, title, a, b,
                overrides={150: {'name': first, 'start': 149}},
                extras=[{'name': pg.s(175, 1), 'price': must_strip(pg.s(175, 2), '價格'),
                         'action': must_strip(pg.s(175, 3), '動作'), 'start': 176,
                         'branch': None}])
        else:
            items = build_skills(pg, title, a, b)
        skills.append(skills_section(title, items))
    data = header(pg, 'bloodline_21世紀的夜霧殺人鬼', '21世紀的夜霧殺人鬼', summary)
    data['sections'] = [levels_section(rows), features_section(feats), *skills,
                        prose_section('注', strip_if(pg.b(7), '注'))]
    return pg, data


def build_doom():
    pg = Page('人類/特異本質/Doom')
    pg.mark(1, 2)
    rows = [
        mklevel(pg, 'D', pg.b(3), label_blocks=[3], attr_i=4, pool_i=5, tree_i=6,
                traits_i=7, special_i=8),
        mklevel(pg, 'C', pg.b(13), label_blocks=[13], attr_i=14, tree_i=15,
                traits_i=16, special_i=17),
        mklevel(pg, 'B', pg.b(20), label_blocks=[20], attr_i=21, tree_i=22,
                traits_i=23, special_i=24),
        mklevel(pg, 'A', pg.b(31), label_blocks=[31], attr_i=32, tree_i=33,
                traits_i=34, special_i=35),
    ]
    feats = [
        feat(pg, '狂暴槍術', 'D', '無', 9),
        feat(pg, '槍械大師', 'D', '無', 10),
        feat(pg, '槍械充能', 'D', '無', 11, 12),
        feat(pg, '緩衝修正', 'C', '無', 18),
        feat(pg, '暴力拆取', 'C', '無', 19),
        feat(pg, '壯烈擊殺', 'B', '無', 25, 26),
        feat(pg, '武器重擊', 'B', '無', 27, 28),
        feat(pg, '亞金能源', 'B', '無', 29, 30),
        feat(pg, '提升 - 壯烈擊殺', 'A', '無', 36, strip='壯烈擊殺'),
        feat(pg, '種族毀滅者', 'A', '無', 37, 38),
        feat(pg, '護盾汲取', 'A', '無', 39, 40),
    ]
    data = header(pg, 'bloodline_Doom', 'Doom')
    data['sections'] = [levels_section(rows), features_section(feats)]
    return pg, data


def build_orphnoch():
    pg = Page('人類/特異本質/Orphnoch血統')
    pg.mark(1, 2)
    pg.mark(4)
    pg.drop(3, '作者署名，schema 無欄位')
    summary = strip_if(pg.b(4), '描述')
    rows = [
        mklevel(pg, 'D', pg.b(5), label_blocks=[5], price_i=6, attr_i=7, pool_i=8,
                tree_i=10, traits_i=9, special_i=11, desc=12),
        mklevel(pg, 'C', pg.b(14), label_blocks=[14], price_i=15, attr_i=16,
                tree_i=17, traits_i=18, special_i=19, desc=20),
        mklevel(pg, 'B', pg.b(23), label_blocks=[23], price_i=24, attr_i=25,
                tree_i=26, traits_i=27, special_i=28, desc=29),
        mklevel(pg, 'A', pg.b(31), label_blocks=[31], price_i=32, attr_i=33,
                tree_i=34, traits_i=35, special_i=36, desc=37),
    ]
    feats = [
        feat(pg, '進化形態', 'D', '三特性', 13),
        feat(pg, '極速分裂', 'C', '無', 21),
        feat(pg, '本能覺醒', 'C', '無', 22),
        feat(pg, '進化形態', 'B', '三特性', 30),
        feat(pg, '賦予', 'A', '無', 38),
        feat(pg, '進化形態', 'A', '雙特性', 39),
    ]
    pg.mark(40)
    for n in (41, 79, 96, 117):
        pg.mark(n)
    branches = {43: 'D級專屬道具', 58: 'D級專屬道具', 73: 'D級專屬道具',
                82: 'C級專屬道具', 91: 'C級專屬道具', 98: 'B級專屬道具',
                120: 'A級專屬道具'}
    items = build_skills(pg, 'SMART BRAIN 騎士系統', 42, 146, branches=branches)
    data = header(pg, 'bloodline_Orphnoch血統', 'Orphnoch血統', summary)
    data['sections'] = [levels_section(rows), features_section(feats),
                        skills_section('SMART BRAIN 騎士系統', items)]
    return pg, data


def build_bumie():
    pg = Page('人類/特異本質/不滅炎黃')
    pg.mark(1, 3)
    prerequisite = strip_if(pg.b(4), '前提')
    pg.mark(4)
    rows = [
        mklevel(pg, 'D', pg.b(5), label_blocks=[5], attr_i=6, pool_i=7, tree_i=9,
                traits_i=8, special_i=10),
        mklevel(pg, 'C', pg.b(20), label_blocks=[20], attr_i=21, tree_i=23,
                traits_i=22, special_i=24),
        mklevel(pg, 'B', pg.b(28), label_blocks=[28], attr_i=29, tree_i=31,
                traits_i=30, special_i=32),
        mklevel(pg, 'A', pg.b(37), label_blocks=[37], attr_i=38, tree_i=40,
                traits_i=39, special_i=41),
        mklevel(pg, 'S', pg.b(46), label_blocks=[46], attr_i=47, tree_i=49,
                traits_i=48),
    ]
    feats = [
        feat(pg, '堅韌', 'D', '雙特性', 11, 13),
        feat(pg, '開天闢地的民族', 'D', '無', 14),
        feat(pg, '不容', 'D', '雙負特性', 15),
        feat(pg, '鬼驚神畏', 'D', '四特性', 16, 18),
        feat(pg, '頭可斷血可流', 'D', '負特性', 19),
        feat(pg, '提升 - 開天闢地的民族', 'C', '雙特性', 25),
        feat(pg, '堅韌不拔', 'C', '無', 26, 27),
        feat(pg, '打不斷的脊樑', 'B', '雙特性', 33, 34),
        feat(pg, '提升 - 開天闢地的民族', 'B', '無', 35),
        feat(pg, '提升 - 鬼驚神畏', 'B', '無', 36),
        feat(pg, '提升 - 鬼驚神畏', 'A', '無', 42),
        feat(pg, '無需神佑', 'A', '無', 43),
        feat(pg, '提升 - 堅韌', 'A', '無', 44, 45),
        feat(pg, '提升 - 鬼驚神畏', 'S', '無', 50, 51),
        feat(pg, '提升 - 堅韌不拔', 'S', '無', 52),
        feat(pg, '不滅炎黃', 'S', '雙特性', 53, 55),
    ]
    data = header(pg, 'bloodline_不滅炎黃', '不滅炎黃',
                  strip_if(pg.b(3), '描述'), prerequisite)
    data['sections'] = [levels_section(rows), features_section(feats)]
    return pg, data


def build_xingcun():
    pg = Page('人類/特異本質/倖存者')
    pg.mark(1, 2)
    summary = '\n\n'.join(pg.b(n) for n in range(3, 12))
    pg.mark(3, 11)
    rows = [
        mklevel(pg, 'D', pg.b(12), label_blocks=[12], attr_i=13, pool_i=14,
                traits_i=15, tree_i=16, special_i=17),
        mklevel(pg, 'C', pg.b(27), label_blocks=[27], attr_i=28, traits_i=29,
                tree_i=30),
        mklevel(pg, 'B', pg.b(38), label_blocks=[38], attr_i=39, traits_i=40,
                special_i=41),
        mklevel(pg, 'A', pg.b(61), label_blocks=[61], attr_i=62, traits_i=63,
                tree_i=64),
    ]
    feats = [
        feat(pg, '隨手化劍', 'D', '雙特性', 18, 24),
        feat(pg, '左閃右避', 'D', '雙特性', 25, 26),
        feat(pg, '隨手化劍', 'C', '無', 31, 35, strip='提升特性 - 隨手化劍（強化）'),
        feat(pg, '傷口自我恢復', 'C', '無', 36),
        feat(pg, '鎮靜自若', 'C', '無', 37),
        feat(pg, '新增特性 - 拒絕傷害', 'B', '無', 42, 46, strip='拒絕傷害'),
        feat(pg, '奇蹟運氣', 'B', '無', 47, 53),
        feat(pg, '求生吶喊', 'B', '無', 54, 59),
        feat(pg, '提升特性 - 傷口自我恢復', 'B', '無', 60, strip='傷口自我恢復'),
        # B 特性列重複列出「提升特性 - 隨手化劍（強化）」，但 B 級無獨立詳述；沿用 C 級原文。
        feat(pg, '提升特性 - 隨手化劍', 'B', '強化', text=pg.b(31)[len('提升特性 - 隨手化劍（強化）：'):].strip()
             + '\n\n' + '\n\n'.join(pg.b(n) for n in range(32, 36))),
        feat(pg, '永存希望', 'A', '雙特性', 65, 70),
        feat(pg, '神化武裝', 'A', '提升雙特性', 71, 78,
             strip='神化武裝（隨手化劍和隨手化盾的提升）'),
    ]
    data = header(pg, 'bloodline_倖存者', '倖存者', summary)
    data['sections'] = [levels_section(rows), features_section(feats)]
    return pg, data


def build_qingtling():
    pg = Page('人類/特異本質/傾聽者（whisper）')
    pg.mark(1, 2)
    pg.mark(4, 5)
    pg.drop(3, '出自作品，schema 無欄位')
    summary = '\n\n'.join(pg.b(n) for n in (4, 5))
    rows = [
        mklevel(pg, 'D', pg.b(6), label_blocks=[6], attr_i=7, pool_i=8,
                traits_i=9, tree_i=10, special_i=11),
        mklevel(pg, 'C', pg.b(15), label_blocks=[15], attr_i=16, traits_i=17,
                special_i=18),
        mklevel(pg, 'B', pg.b(21), label_blocks=[21], attr_i=22, traits_i=23,
                special_i=24),
        mklevel(pg, 'A', pg.b(28), label_blocks=[28], attr_i=29, traits_i=30,
                special_i=31),
    ]
    feats = [
        feat(pg, '黑科技', 'D', '雙特性', 12),
        feat(pg, '傾聽', 'D', '正負特性', 13),
        feat(pg, 'omni sphere 意識', 'D', '無', 14),
        feat(pg, '黑科技製造', 'C', '雙特性', 19),
        feat(pg, '傾聽', 'C', '無', 20),
        feat(pg, '黑科技使用', 'B', '無', 25),
        feat(pg, 'omni sphere 之護', 'B', '無', 26),
        feat(pg, '傾聽', 'B', '無', 27),
        feat(pg, '科技的本質', 'A', '無', 32),
        feat(pg, '真實之聲', 'A', '無', 33),
        feat(pg, '傾聽', 'A', '無', 34),
    ]
    t35 = strip_label(pg.b(35), '可選： omni sphere 化身')
    prose_text = '\n\n'.join([t35] + [pg.b(n) for n in (36, 37)])
    pg.mark(35, 37)
    data = header(pg, 'bloodline_傾聽者（whisper）', '傾聽者（whisper）', summary)
    data['sections'] = [levels_section(rows), features_section(feats),
                        prose_section('可選： omni sphere 化身', prose_text)]
    return pg, data


def build_guang():
    pg = Page('人類/特異本質/光之戰士')
    pg.mark(1, 2)
    b4 = split_labeled(pg.b(4), ['屬性', '能量', '特性', '技能', '特殊', '天賦異稟'])
    dlead, d4 = b4
    assert dlead == ''
    c6 = split_labeled(pg.b(6), ['屬性', '特性', '特殊'])[1]
    b9 = split_labeled(pg.b(9), ['屬性', '特性', '特殊'])[1]
    a12 = split_labeled(pg.b(12), ['屬性', '特性', '特殊'])[1]
    c7 = strip_label(pg.b(7), '天賦異稟')
    b10 = split_labeled(pg.b(10), ['天賦異稟', '光之加護'])[1]
    a13 = split_labeled(pg.b(13), ['天賦異稟', '超越之力'])[1]
    pg.mark(3, 14)
    rows = [
        {'level': 'D', 'label': pg.b(3), 'price': None,
         'pool': None if d4['能量'] == '無' else d4['能量'], 'trees': [],
         'traits': parse_traits(d4['特性']), 'special': d4['特殊'],
         'text': None, 'attributes': d4['屬性']},
        {'level': 'C', 'label': pg.b(5), 'price': None, 'pool': None, 'trees': [],
         'traits': parse_traits(c6['特性']), 'special': c6['特殊'],
         'text': None, 'attributes': c6['屬性']},
        {'level': 'B', 'label': pg.b(8), 'price': None, 'pool': None, 'trees': [],
         'traits': parse_traits(b9['特性']), 'special': b9['特殊'],
         'text': None, 'attributes': b9['屬性']},
        {'level': 'A', 'label': pg.b(11), 'price': None, 'pool': None, 'trees': [],
         'traits': parse_traits(a12['特性']), 'special': a12['特殊'],
         'text': None, 'attributes': a12['屬性']},
    ]
    feats = [
        feat(pg, '自由屬性分配', 'D', '無', text=d4['屬性']),
        feat(pg, '天賦異稟', 'D', '雙特性', text=d4['天賦異稟']),
        feat(pg, '自由屬性分配', 'C', '無', text=c6['屬性']),
        feat(pg, '天賦異稟', 'C', '雙特性', text=c7),
        feat(pg, '自由屬性分配', 'B', '無', text=b9['屬性']),
        feat(pg, '天賦異稟', 'B', '提升雙特性', text=b10['天賦異稟']),
        feat(pg, '光之加護', 'B', '無', text=b10['光之加護']),
        feat(pg, '自由屬性分配', 'A', '無', text=a12['屬性']),
        feat(pg, '天賦異稟', 'A', '無', text=a13['天賦異稟']),
        feat(pg, '超越之力', 'A', '雙特性', text=a13['超越之力']),
    ]
    data = header(pg, 'bloodline_光之戰士', '光之戰士')
    data['sections'] = [levels_section(rows), features_section(feats),
                        prose_section('光之戰士', pg.b(14))]
    return pg, data


def build_liangyi():
    pg = Page('人類/特異本質/兩儀家血脈')
    pg.mark(1, 2)
    summary = '\n\n'.join(pg.b(n) for n in range(3, 7))
    pg.mark(3, 6)
    rows = [
        mklevel(pg, 'D', pg.b(7), label_blocks=[7], attr_i=8, pool_i=9,
                traits_i=10, tree_i=11, special_i=12),
        mklevel(pg, 'C', pg.b(18), label_blocks=[18], attr_i=19, traits_i=20,
                tree_i=21, special_i=22),
        mklevel(pg, 'B', pg.b(25), label_blocks=[25], attr_i=26, traits_i=27,
                tree_i=28, special_i=29),
        mklevel(pg, 'A', pg.b(32), label_blocks=[32], attr_i=33, traits_i=34,
                tree_i=35, special_i=36),
        mklevel(pg, 'S', pg.b(40), label_blocks=[40], attr_i=41, traits_i=42,
                special_i=43),
    ]
    feats = [
        feat(pg, '雙重人格', 'D', '三特性', 13),
        feat(pg, '殺意衝動', 'D', '無', 14, 17),
        feat(pg, '雙重人格', 'C', '提升雙特性', 23),
        feat(pg, '殺意衝動', 'C', '提升特性', 24),
        feat(pg, '雙重人格', 'B', '無', 30),
        feat(pg, '殺意衝動', 'B', '提升雙特性', 31),
        feat(pg, '雙重人格', 'A', '提升雙特性', 37),
        feat(pg, '殺意衝動', 'A', '無', 38, 39),
        feat(pg, '連通根源', 'S', '雙特性', 44),
        feat(pg, '提升 - 殺意衝動', 'S', '雙特性', 45, 48, strip='殺意衝動'),
    ]
    data = header(pg, 'bloodline_兩儀家血脈', '兩儀家血脈', summary)
    data['sections'] = [levels_section(rows), features_section(feats)]
    return pg, data


def build_cike():
    pg = Page('人類/特異本質/刺客（刺客信條）')
    pg.mark(1)
    t2 = pg.b(2)
    assert t2.startswith('本質：特異本質')
    rest = t2[len('本質：特異本質'):].strip()
    idx = rest.index('D 級')
    summary = rest[:idx].strip()
    dseg = rest[idx:].strip()
    dlead, dparts = split_labeled(dseg, ['屬性', '能量', '技能樹'])
    t3 = split_labeled(pg.b(3), ['特性', '特殊'])[1]
    cseg = pg.b(5).strip()
    clead, cparts = split_labeled(cseg, ['屬性', '特性', '技能樹'])
    pg.mark(2, 5)
    pg.mark(6, 8)
    # B 欄位（游離段）
    b_label = pg.s(5, 4)
    b_attr = must_strip(pg.s(5, 5), '屬性')
    b_traits_raw = must_strip(pg.s(5, 6), '特性')
    b_tree = must_strip(pg.s(5, 7), '技能樹')
    # block 6：B 特殊 + 出血效應
    t6 = pg.b(6)
    special_b = t6[len('特殊：'):t6.index(' 出血效應：')].strip()
    bleed = t6[t6.index(' 出血效應：') + 1:].strip()
    assert special_b == '由於沒有技能樹，額外獲得 2 屬性', special_b
    rows = [
        {'level': 'D', 'label': dlead, 'price': None,
         'pool': None if dparts['能量'] == '無' else dparts['能量'], 'trees': [],
         'traits': parse_traits(t3['特性']), 'special': t3['特殊'], 'text': None,
         'attributes': dparts['屬性']},
        {'level': 'C', 'label': clead, 'price': None, 'pool': None, 'trees': [],
         'traits': parse_traits(cparts['特性']),
         'special': must_strip(pg.s(5, 1), '特殊'), 'text': None,
         'attributes': cparts['屬性']},
        {'level': 'B', 'label': b_label, 'price': None, 'pool': None, 'trees': [],
         'traits': parse_traits(b_traits_raw), 'special': special_b, 'text': None,
         'attributes': b_attr},
    ]
    if b_tree != '無':
        rows[2]['trees'] = [b_tree]
    feats = [
        feat(pg, '基因記憶', 'D', '三特性', 4),
        feat(pg, '自由奔跑', 'C', '雙特性',
             text=strip_label(pg.s(5, 2), '自由奔跑') + '\n\n' + pg.s(5, 3)),
        feat(pg, '出血效應', 'B', '雙特性',
             text=strip_label(bleed, '出血效應') + '\n\n' + pg.b(7)),
        feat(pg, '完美突襲', 'B', '無', 8),
    ]
    data = header(pg, 'bloodline_刺客_刺客信條', '刺客（刺客信條）', summary)
    data['sections'] = [levels_section(rows), features_section(feats)]
    return pg, data


def build_banren():
    pg = Page('人類/特異本質/半人半靈')
    pg.mark(1, 2)
    summary = '\n\n'.join([strip_if(pg.b(3), '描述')] + [pg.b(n) for n in range(4, 16)])
    pg.mark(3, 15)
    rows = [
        mklevel(pg, 'D', pg.b(16), label_blocks=[16], attr_i=17, pool_i=18,
                pool_label='能量', traits_i=19, special_i=20),
        mklevel(pg, 'C', pg.b(27), label_blocks=[27], attr_i=28, traits_i=29,
                tree_i=30),
        mklevel(pg, 'B', pg.b(33), label_blocks=[33], attr_i=34, traits_i=35,
                tree_i=36, special_i=37),
        mklevel(pg, 'A', pg.b(40), label_blocks=[40], attr_i=41, traits_i=42,
                special_i=43),
    ]
    feats = [
        feat(pg, '半身大悟', 'D', '正負特性', 21, strip='半身'),
        feat(pg, '劍士訓練', 'D', '無', 22),
        feat(pg, '大悟顯晦', 'D', '無', 23, 24),
        feat(pg, '奇特的恐懼症', 'D', '負特性', 25),
        feat(pg, '靈力技能', 'D', '無', 26),
        feat(pg, '半靈舞空', 'C', '無', 31),
        feat(pg, '劍士訓練', 'C', '無', 32),
        feat(pg, '仿若涅盤寂靜', 'B', '無', 38),
        feat(pg, '使用劍術程度的能力', 'B', '雙特性', 39),
        feat(pg, '半靈', 'A', '無', 44),
        feat(pg, '武道宗師', 'A', '雙特性', 45, 50),
    ]
    pg.mark(51)
    d_title = title_of(pg, 51)
    d_items = build_skills(pg, d_title, 52, 92)
    pg.mark(93)
    c_title = title_of(pg, 93)
    c_items = build_skills(pg, c_title, 94, 114,
                           overrides={95: {'name': pg.s(93, 1), 'start': 94}})
    data = header(pg, 'bloodline_半人半靈', '半人半靈', summary)
    data['sections'] = [levels_section(rows), features_section(feats),
                        skills_section(d_title, d_items),
                        skills_section(c_title, c_items)]
    return pg, data


def build_hakurei():
    pg = Page('人類/特異本質/博麗巫女')
    pg.mark(1, 3)
    summary = strip_if(pg.b(3), '描述')
    rows = [
        mklevel(pg, 'D', pg.b(4), label_blocks=[4], attr_i=5, pool_i=6,
                pool_label='能量', traits_i=7, tree_i=8),
        mklevel(pg, 'C', pg.b(12), label_blocks=[12], attr_i=13, traits_i=14,
                tree_i=15),
        mklevel(pg, 'B', pg.b(18), label_blocks=[18], attr_i=19, traits_i=20,
                tree_i=21),
        mklevel(pg, 'A', pg.b(24), label_blocks=[24], attr_i=25, traits_i=26,
                tree_i=27),
    ]
    feats = [
        feat(pg, '博麗的傳承', 'D', '負特性', 9),
        feat(pg, '博麗武學', 'D', '雙特性', 10),
        feat(pg, '靈力技能', 'D', '無', 11),
        feat(pg, '天霸風神舞', 'C', '無', 16),
        feat(pg, '靈子之壁', 'C', '無', 17),
        feat(pg, '博麗武學', 'B', '提升雙特性', 22),
        feat(pg, '夢想封印', 'B', '無', 23),
        feat(pg, '混沌境界', 'A', '雙特性', 28),
        feat(pg, '博麗傳承', 'A', '無', 29),
    ]
    pg.mark(30)
    lore = '\n\n'.join([strip_if(pg.b(31), '描述')] + [pg.b(n) for n in range(32, 38)])
    pg.mark(31, 37)
    skills = []
    for head_i, a, b in [(38, 39, 73), (74, 75, 104), (105, 106, 137),
                         (138, 139, 161)]:
        pg.mark(head_i)
        title = title_of(pg, head_i)
        skills.append(skills_section(title, build_skills(pg, title, a, b)))
    data = header(pg, 'bloodline_博麗巫女', '博麗巫女', summary)
    data['sections'] = [levels_section(rows), features_section(feats), *skills,
                        prose_section('博麗結界術', lore)]
    return pg, data


def build_qiji():
    pg = Page('人類/特異本質/奇蹟之人')
    pg.mark(1, 2)
    summary = '\n\n'.join(pg.b(n) for n in range(3, 8))
    pg.mark(3, 7)
    rows = [
        mklevel(pg, 'D', pg.b(8), label_blocks=[8], attr_i=9, pool_i=10,
                traits_i=12, tree_i=11, special_i=13, desc=14),
        mklevel(pg, 'C', pg.b(19), label_blocks=[19], attr_i=20, traits_i=22,
                tree_i=21, desc=23),
        mklevel(pg, 'B', pg.b(28), label_blocks=[28], attr_i=29, traits_i=31,
                tree_i=30, desc=32),
        mklevel(pg, 'A', pg.b(40), label_blocks=[40], attr_i=41, traits_i=43,
                tree_i=42, desc=44),
    ]
    # D 級能量池欄是分支說明，不是「無」
    feats = [
        feat(pg, '遺世獨立的火種', 'D', '無', 15),
        feat(pg, '燦爛夜空之夢', 'D', '無', 16, strip='燦爛夜空之夢（水晶專屬）'),
        feat(pg, '眼界與天賦緊密相連', 'D', '和絃專屬', 17, 18,
             strip='眼界與天賦緊密相連（和絃專屬）'),
        feat(pg, '星火，開始燃燒', 'C', '無', 24),
        feat(pg, '即使無法成爲太陽', 'C', '無', 25, 27),
        feat(pg, '焚我殘軀，熊熊聖火', 'B', '無', 33, 34),
        feat(pg, '無星夜唯一的輝光', 'B', '無', 35, 37),
        feat(pg, '我的現實，世界的現實', 'B', '無', 38, 39),
        feat(pg, '碾過被火焚盡的道路', 'A', '無', 45),
        feat(pg, '與我同行啊繁星的銀河', 'A', '無', 46),
        feat(pg, '僅此一刻褻瀆神之力', 'A', '無', 47, 48),
    ]
    data = header(pg, 'bloodline_奇蹟之人', '奇蹟之人', summary)
    data['sections'] = [levels_section(rows), features_section(feats)]
    return pg, data


def build_peng():
    pg = Page('人類/特異本質/彭格列家族血統')
    pg.mark(1, 2)
    summary = '\n\n'.join([strip_if(pg.b(3), '描述'), pg.b(4)])
    pg.mark(3, 4)
    rows = []
    rows.append(mklevel(pg, 'D', pg.b(5) + pg.b(6), label_blocks=[5, 6],
                        attr_i=7, pool_i=8, traits_i=9, tree_i=10, special_i=11))
    rows.append(mklevel(pg, 'C', pg.b(14) + pg.b(15), label_blocks=[14, 15],
                        attr_i=16, traits_i=17, tree_i=18, special_i=19))
    rows.append(mklevel(pg, 'B', pg.b(24) + pg.b(25), label_blocks=[24, 25],
                        attr_i=26, traits_i=27, tree_i=28, special_i=29))
    rows.append(mklevel(pg, 'A', pg.b(32) + pg.b(33), label_blocks=[32, 33],
                        attr_i=34, traits_i=35, tree_i=36, special_i=37))
    attrs = {r['level']: r['attributes'] for r in rows}
    feats = [
        feat(pg, '自由屬性分配', 'D', '無', 12),
        feat(pg, '死氣之火', 'D', '雙特性', 13),
        feat(pg, '自由屬性分配', 'C', '無', text=attrs['C']),
        feat(pg, '提升雙特性 - 死氣之火', 'C', '無', 20, 23, strip='死氣之火'),
        feat(pg, '自由屬性分配', 'B', '無', text=attrs['B']),
        feat(pg, '超直感', 'B', '無', 30),
        feat(pg, '提升雙特性 - 死氣之火', 'B', '無', 31, strip='死氣之火'),
        feat(pg, '自由屬性分配', 'A', '無', text=attrs['A']),
        feat(pg, '提升特性 - 超直感', 'A', '無', 38, strip='超直感'),
        feat(pg, '提升雙特性 - 死氣之火', 'A', '無', 39, strip='死氣之火'),
    ]
    data = header(pg, 'bloodline_彭格列家族血統', '彭格列家族血統', summary)
    data['sections'] = [levels_section(rows), features_section(feats)]
    return pg, data


def build_xin():
    pg = Page('人類/特異本質/新人類')
    pg.mark(1, 2)
    summary = strip_if(pg.b(3), '描述')
    pg.mark(3)
    rows = [
        mklevel(pg, 'D', pg.b(4), label_blocks=[4], attr_i=5, pool_i=6,
                traits_i=7, tree_i=8, special_i=9),
        mklevel(pg, 'C', pg.b(13), label_blocks=[13], attr_i=14, traits_i=15,
                tree_i=16, special_i=17),
        mklevel(pg, 'B', pg.b(20), label_blocks=[20], attr_i=21, traits_i=22,
                tree_i=23, special_i=24),
        mklevel(pg, 'A', pg.b(27), label_blocks=[27], attr_i=28, traits_i=29,
                tree_i=30, special_i=31),
    ]
    feats = [
        feat(pg, '駕駛天賦', 'D', '雙特性', 10),
        feat(pg, 'NEWTYPE 危險感知', 'D', '無', 11),
        feat(pg, '地球適應性', 'D', '負特性', 12),
        feat(pg, '駕駛天賦', 'C', '無', 18),
        feat(pg, 'NEWTYPE 危險感知', 'C', '提升特性', 19),
        feat(pg, '駕駛天賦', 'B', '雙特性', 25),
        feat(pg, 'NEWTYPE 心靈鏈接', 'B', '無', 26),
        feat(pg, '完美精神力掌握', 'A', '無', 32),
        feat(pg, '駕駛天賦', 'A', '提升雙特性', 33),
    ]
    data = header(pg, 'bloodline_新人類', '新人類', summary)
    data['sections'] = [levels_section(rows), features_section(feats)]
    return pg, data


def build_jisu():
    pg = Page('人類/特異本質/極速者（閃電俠）')
    pg.mark(1, 2)
    summary = pg.b(3)
    pg.mark(3)
    rows = [
        mklevel(pg, 'D', pg.b(4), label_blocks=[4], attr_i=5, pool_i=6,
                traits_i=7, tree_i=8, desc=(9, 10)),
        mklevel(pg, 'C', pg.b(13), label_blocks=[13], attr_i=14, traits_i=15,
                tree_i=16),
        mklevel(pg, 'B', pg.b(19), label_blocks=[19], attr_i=20, traits_i=21,
                tree_i=22, desc=23),
        mklevel(pg, 'A', pg.b(52), label_blocks=[52], attr_i=53, traits_i=54,
                tree_i=55),
        mklevel(pg, 'S', pg.b(59), label_blocks=[59], attr_i=60, traits_i=61,
                special_i=62),
    ]
    feats = [
        feat(pg, 'flash', 'D', '無', 11),
        feat(pg, '閃電鏈接', 'D', '無', 12),
        feat(pg, '輝煌 - 加速邁進', 'C', '無', 17),
        feat(pg, '無暇之音', 'C', '無', 18),
        feat(pg, '無暇之音', 'B', '無', 24),
        feat(pg, 'The Flash', 'B', '無', 25, 29, strip='The Flash'),
        feat(pg, '特異神速', 'B', '無', 30, 52),
        feat(pg, '英勇無畏', 'A', '無', 56),
        feat(pg, '赤色蔭陽', 'A', '無', 57),
        feat(pg, '人間霆雷', 'A', '無', 58),
        feat(pg, '千日戰爭', 'S', '無', 63, 64),
        feat(pg, '赤金雙眸', 'S', '無', 65, 66),
        feat(pg, '高速無界', 'S', '無', 67),
        feat(pg, '屬性上限突破', 'S', '無', text=strip_if(pg.b(60), '屬性')),
    ]
    # 神速力
    pg.mark(68)
    energy = '\n\n'.join([strip_if(pg.b(69), '描述')] + [pg.b(n) for n in range(70, 75)])
    pg.mark(69, 74)
    skills = []
    # D
    pg.mark(75)
    dtitle = title_of(pg, 75)
    d_items = build_skills(pg, dtitle, 76, 106,
                           overrides={76: {'name': pg.s(75, 1), 'start': 76}})
    skills.append(skills_section(dtitle, d_items))
    # C / B / 配套裝備 / A
    for head_i, a, b in [(107, 108, 140), (141, 142, 193), (194, 195, 204),
                         (205, 206, 222)]:
        pg.mark(head_i)
        title = title_of(pg, head_i)
        skills.append(skills_section(title, build_skills(pg, title, a, b)))
    # A 級技能樹标题 block 205 在 (205,206,222) 已 mark；107/141 も mark
    data = header(pg, 'bloodline_極速者（閃電俠）', '極速者（閃電俠）', summary)
    data['sections'] = [levels_section(rows), features_section(feats), *skills,
                        prose_section('神速力', energy)]
    return pg, data


def build_shuixing():
    pg = Page('人類/特異本質/水行俠')
    pg.mark(1, 3)
    summary = '\n\n'.join([strip_if(pg.b(3), '描述')] + [pg.b(n) for n in range(4, 8)])
    pg.mark(4, 7)
    pg.mark(8)
    special_note = strip_if(pg.b(8), '特殊')
    rows = [
        mklevel(pg, 'D', pg.b(9), label_blocks=[9], attr_i=10, pool_i=11,
                traits_i=12, tree_i=13, desc=(14, 15), special_i=16),
        mklevel(pg, 'C', pg.b(19), label_blocks=[19], attr_i=20, traits_i=21,
                tree_i=22, desc=23, special_i=24),
        mklevel(pg, 'B', pg.b(27), label_blocks=[27], attr_i=28, traits_i=29,
                tree_i=30, desc=31, special_i=32),
        mklevel(pg, 'A', pg.b(34), label_blocks=[34], attr_i=35, traits_i=36,
                tree_i=37, special_i=38, desc=39),
    ]
    feats = [
        feat(pg, '水下呼吸', 'D', '雙特性', 17),
        feat(pg, '強壯', 'D', '無', 18),
        feat(pg, '超級力量', 'C', '無', 25),
        feat(pg, '心靈感應能力', 'C', '雙特性', 26),
        feat(pg, '七海霸主', 'B', '三特性', 33),
        feat(pg, '提升 - 七海霸主', 'A', '三特性', 40, strip='提升 - 七海霸主'),
    ]
    data = header(pg, 'bloodline_水行俠', '水行俠', summary)
    data['sections'] = [levels_section(rows), features_section(feats),
                        prose_section('特殊', special_note)]
    return pg, data


def build_fuchou():
    pg = Page('人類/特異本質/源能武者/復仇派系')
    pg.mark(1, 2)
    summary = '\n\n'.join(pg.b(n) for n in range(3, 8))
    pg.mark(3, 7)
    rows = [
        mklevel(pg, 'D', pg.b(8), label_blocks=[8], attr_i=9, tree_i=10,
                pool_i=11, traits_i=12,
                traits_parts=['吾主在此（正負特性）', '心靈共感（雙特性）'],
                special_i=13, desc=14),
        mklevel(pg, 'C', pg.b(19), label_blocks=[19], attr_i=20, tree_i=21,
                traits_i=22),
        mklevel(pg, 'B', pg.b(25), label_blocks=[25], attr_i=26, tree_i=27,
                traits_i=28),
        mklevel(pg, 'A', pg.b(31), label_blocks=[31], attr_i=32, tree_i=33,
                traits_i=34),
        mklevel(pg, 'S', pg.b(39), label_blocks=[39], attr_i=40, tree_i=41,
                traits_i=42, special_i=43),
    ]
    feats = [
        feat(pg, '吾主在此', 'D', '正負特性', 15, 16),
        feat(pg, '心靈共感', 'D', '雙特性', 17, 18),
        feat(pg, '吾主在此', 'C', '無', 23),
        feat(pg, '靈魂道標', 'C', '無', 24),
        feat(pg, '提升――靈魂道標', 'B', '無', 29, strip='靈魂道標'),
        feat(pg, '意志軀體', 'B', '雙特性', 30),
        feat(pg, '地上神罰', 'A', '雙特性', 35, 37),
        feat(pg, '異度凝視', 'A', '無', 38),
        feat(pg, '吾主在此', 'S', '無', 44),
        feat(pg, '提升――異度凝視', 'S', '三特性', 45, strip='異度凝視'),
    ]
    pg.mark(46)
    energy = '\n\n'.join(pg.b(n) for n in range(47, 55))
    pg.mark(47, 54)
    skills = []
    for head_i, a, b in [(55, 56, 98), (99, 100, 152), (153, 154, 237),
                         (238, 239, 313)]:
        pg.mark(head_i)
        title = title_of(pg, head_i)
        extras = []
        if head_i == 153:
            extras.append({'name': pg.b(202), 'price': None, 'start': 202,
                           'name_idx': 202})
        items = build_skills(pg, title, a, b, extras=extras)
        skills.append(skills_section(title, items))
    pg.mark(314)
    final_items = build_skills(pg, '選開', 315, 343)
    skills.append(skills_section('選開', final_items))
    data = header(pg, 'bloodline_復仇派系', '復仇派系', summary)
    data['sections'] = [levels_section(rows), features_section(feats), *skills,
                        prose_section('源能', energy)]
    return pg, data


BUILDERS = [
    build_21, build_doom, build_orphnoch, build_bumie, build_xingcun,
    build_qingtling, build_guang, build_liangyi, build_cike, build_banren,
    build_hakurei, build_qiji, build_peng, build_xin, build_jisu,
    build_shuixing, build_fuchou,
]


def collect(data):
    rows = [r for s in data['sections'] if s['kind'] == 'levels' for r in s['rows']]
    feats = [f for s in data['sections'] if s['kind'] == 'features' for f in s['items']]
    skills = [f for s in data['sections'] if s['kind'] == 'skills' for f in s['items']]
    prose = [s for s in data['sections'] if s['kind'] == 'prose']
    return rows, feats, skills, prose


BAD_RE = re.compile(
    r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG')


def audit(data, pg):
    rows, feats, skills, prose = collect(data)
    fmap = {}
    for f in feats:
        key = (f['level'], f['name'])
        assert key not in fmap, ('duplicate feature', data['id'], key)
        fmap[key] = f
    trait_keys = set()
    for r in rows:
        for t in r['traits']:
            key = (r['level'], t['name'])
            assert key in fmap, ('orphan trait', data['id'], key)
            assert fmap[key]['rank'] == t['rank'], (
                'rank mismatch', data['id'], key, fmap[key]['rank'], t['rank'])
            trait_keys.add(key)
    extras = [f for k, f in fmap.items() if k not in trait_keys]

    missing = sorted(set(range(1, len(pg.blocks) + 1)) - pg.used - set(pg.dropped))
    assert not missing, (data['id'], 'uncovered blocks', missing)
    stray_missing = sorted(set((a, k) for a, k, _ in pg.strays) - pg.stray_used)
    assert not stray_missing, (data['id'], 'unused strays', stray_missing)

    def walk(v, path=''):
        if isinstance(v, str):
            if path not in ('id', 'schema', 'source'):
                m = BAD_RE.search(v)
                assert not m, ('regex hit', data['id'], path, m.group(0), v[:100])
        elif isinstance(v, dict):
            for k, x in v.items():
                walk(x, path + '.' + k if path else k)
        elif isinstance(v, list):
            for i, x in enumerate(v):
                walk(x, path + f'[{i}]')
    walk(data)
    assert data['notes'] == []

    # 原文子串檢查：summary / row.text / row.attributes / features.text /
    # skills.text/effect / prose.text 的每一段都必須是某個原文 block 的子串。
    corpus = list(pg.blocks) + [t for _, _, t in pg.strays]
    checked = []

    def substrings(val):
        if not val:
            return
        for part in str(val).split('\n\n'):
            part = part.strip()
            if part:
                checked.append(part)

    substrings(data['summary'])
    for r in rows:
        substrings(r.get('text'))
        substrings(r.get('attributes'))
    for f in feats:
        substrings(f.get('text'))
    for s in skills:
        substrings(s.get('text'))
        substrings(s.get('effect'))
    for p in prose:
        substrings(p.get('text'))
    for part in checked:
        assert any(part in c for c in corpus), (
            data['id'], 'not original substring', part[:120])
    return extras


def stats_of(data):
    rows, feats, skills, prose = collect(data)
    return {'levels': len(rows), 'features': len(feats), 'skills': len(skills),
            'prose': len(prose), 'summary': len(data['summary'] or '')}


def dump_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


def main():
    results = []
    only = sys.argv[1:] if len(sys.argv) > 1 else None
    for fn in BUILDERS:
        pg, data = fn()
        if only and data['id'] not in only:
            continue
        extras = audit(data, pg)
        dump_json(os.path.join(OUT_DIR, data['id'] + '.json'), data)
        st = stats_of(data)
        info = {'id': data['id'], 'blocks': len(pg.blocks),
                'strays': len(pg.strays), 'dropped': sorted(pg.dropped.items()),
                **st, 'extra_features': [(f['level'], f['name']) for f in extras]}
        results.append(info)
        print('built:', json.dumps(info, ensure_ascii=False))
    print('TOTAL files:', len(results))


if __name__ == '__main__':
    main()
