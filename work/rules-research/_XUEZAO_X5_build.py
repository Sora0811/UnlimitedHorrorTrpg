# -*- coding: utf-8 -*-
"""血統批次 X5 建檔：parse_blocks → data/bloodline/<id>.json

玩家文字一律取自原文 blocks（build.rule_digest.parse_blocks），只去欄位前綴；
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

SRC = '資源/血統/'
OUT_DIR = os.path.join(ROOT, 'data', 'bloodline')

FIELD_NAMES = {'價格', '屬性', '能量池', '能量', '技能樹', '特性', '特殊', '描述',
               '前提', '使用前提', '本質', '分類'}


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


def heading_label(s):
    return re.sub(r'\s*[：:]\s*$', '', s.strip()).strip()


class Page:
    def __init__(self, rel):
        self.rel = rel
        self.blocks = [clean(t) for _, _, t in R.parse_blocks(SRC + rel)]
        self.strays = R.parse_strays(SRC + rel)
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


def parse_traits_raw(line, candidates):
    """以同級詳述段名為輔切 trait；缺逗號/換行處仍可正確切成 trait。"""
    s = line
    pos = 0
    out = []
    cands = sorted(candidates, key=len, reverse=True)
    while pos < len(s):
        while pos < len(s) and s[pos] in ' ，、,\r\n\t。':
            pos += 1
        if pos >= len(s):
            break
        matched = None
        for c in cands:
            if c and s.startswith(c, pos):
                matched = c
                break
        if matched:
            name = matched
            pos += len(name)
            k = pos
            while k < len(s) and s[k] in ' \t':
                k += 1
            m = re.match(r'[（(]([^（）()]+)[）)]', s[k:])
            if m:
                out.append({'name': name.strip(), 'rank': m.group(1).strip()})
                pos = k + m.end()
            else:
                out.append({'name': name.strip(), 'rank': '無'})
            continue
        j = pos
        while j < len(s) and s[j] not in '，、,。':
            j += 1
        tok = s[pos:j].strip()
        pos = j
        if not tok:
            continue
        m = re.match(r'^(.*?)\s*[（(]([^（）()]+)[）)]\s*$', tok)
        if m:
            out.append({'name': m.group(1).strip(), 'rank': m.group(2).strip()})
        else:
            out.append({'name': tok, 'rank': '無'})
    return out


def parse_fields(pg, idxs):
    out = {'price': None, 'attributes': None, 'pool': None, 'trees': [],
           'special': None, 'desc': [], 'prereq': None}
    for j in idxs:
        s = pg.b(j)
        m = re.match(r'^(價格|屬性|能量池|能量|技能樹|特性|特殊|描述|前提|使用前提)\s*[：:]\s*(.*)$', s)
        if m:
            k, v = m.group(1), m.group(2).strip()
            if k == '價格':
                out['price'] = v or None
            elif k == '屬性':
                out['attributes'] = v
            elif k in ('能量池', '能量'):
                out['pool'] = None if v == '無' else v
            elif k == '技能樹':
                out['trees'] = [] if v == '無' else [v]
            elif k == '特殊':
                out['special'] = None if v == '無' else v
            elif k == '描述':
                out['desc'].append(v)
            elif k == '特性':
                pass
            elif k in ('前提', '使用前提'):
                out['prereq'] = v
        else:
            assert out['desc'], (pg.rel, 'unparsed field block', j, s[:80])
            out['desc'].append(s)
    return out


def synth_text(name, fields):
    if '屬性' in name and '自由' in name and fields.get('attributes'):
        return fields['attributes']
    return name


def parse_levels(pg, heads, levels_end, aliases=None):
    """heads: [(heading_block_index, level)], levels_end: 最後一級所在區塊編號。"""
    aliases = aliases or {}
    rows, feats = [], []
    for k, (h, level) in enumerate(heads):
        end = heads[k + 1][0] - 1 if k + 1 < len(heads) else levels_end
        region = list(range(h + 1, end + 1))
        traits_j = None
        for j in region:
            if re.match(r'^特性\s*[：:]', pg.b(j)):
                traits_j = j
                break
        assert traits_j, (pg.rel, level, 'no traits line', h, end)
        cand = {}
        block_head = {}
        for j in region:
            m = re.match(r'^(.+?)\s*[：:]\s*(.*)$', pg.b(j))
            if m:
                nm = m.group(1).strip()
                block_head[j] = nm
                if nm not in FIELD_NAMES:
                    cand.setdefault(nm, []).append(j)
        line = strip_if(pg.b(traits_j), '特性')
        traits = parse_traits_raw(line, list(cand.keys()))
        detail_map = {}
        for t in traits:
            nm = t['name']
            d = None
            if nm in aliases and aliases[nm] in cand:
                d = aliases[nm]
            elif nm in cand:
                d = nm
            else:
                for pref in ('提升特性 - ', '提升 - ', '強化 - ', '提升', '強化'):
                    if nm.startswith(pref):
                        rest = nm[len(pref):].strip()
                        if rest in cand:
                            d = rest
                            break
            detail_map[nm] = d
        mapped = [d for d in detail_map.values() if d]
        assert len(mapped) == len(set(mapped)), (pg.rel, level, 'duplicate detail map', detail_map)
        mapped_set = set(mapped)
        starts = sorted(j for j in region if j > traits_j and block_head.get(j) in mapped_set)
        assert len(starts) == len(mapped), (
            pg.rel, level, 'feature start mismatch', len(starts), len(mapped), mapped,
            [(j, block_head.get(j)) for j in starts])
        first_feat = starts[0] if starts else end + 1
        fields = parse_fields(pg, list(range(h + 1, first_feat)))
        text_by_detail = {}
        for pos_i, j in enumerate(starts):
            nxt = starts[pos_i + 1] if pos_i + 1 < len(starts) else end + 1
            nm = block_head[j]
            txt = '\n\n'.join(pg.b(x) for x in range(j, nxt))
            text_by_detail[(level, nm)] = strip_if(txt, nm)
        row_traits = []
        for t in traits:
            nm = t['name']
            rank = t['rank']
            d = detail_map[nm]
            txt = text_by_detail[(level, d)] if d else synth_text(nm, fields)
            assert txt.strip(), (pg.rel, level, nm, 'empty feature text')
            row_traits.append({'name': nm, 'rank': rank})
            feats.append({'name': nm, 'level': level, 'rank': rank, 'text': txt})
        row = {
            'level': level,
            'label': heading_label(pg.b(h)),
            'price': fields['price'],
            'pool': fields['pool'],
            'trees': fields['trees'],
            'traits': row_traits,
            'special': fields['special'],
            'text': '\n\n'.join(fields['desc']) if fields['desc'] else None,
        }
        if fields['attributes'] is not None:
            row['attributes'] = fields['attributes']
        rows.append(row)
        pg.mark(h, end)
    return rows, feats


def infer_level(price):
    if not price:
        return None
    m = re.match(r'^(AA|CC|BB|[DCBAS])\+', price.strip())
    return m.group(1) if m else None


SKILL_META = re.compile(
    r'^(價格|前提|前置|動作|能耗|消耗|射程|範圍|目標|持續|持續時間|分類|描述|效果)\s*[：:]')
SKILL_DED = re.compile(
    r'^(價格|前提|前置|動作|能耗|消耗|射程|範圍|目標|持續|持續時間|分類)\s*[：:]')


def parse_skill(pg, name_idx, end, title, shared_price=None, shared_level=None):
    raw_name = pg.b(name_idx)
    name = re.sub(r'\s*[：:]\s*$', '', raw_name.strip()).strip()
    content = [(j, pg.b(j)) for j in range(name_idx + 1, end + 1)]
    fields = {}
    effect_idx = None
    for k, (j, s) in enumerate(content):
        if re.match(r'^效果\s*[：:]', s):
            effect_idx = k
            break
    for j, s in content:
        m = re.match(r'^(價格|前提|前置|動作|能耗|消耗|射程|範圍|目標|持續|持續時間|分類)\s*[：:]\s*(.*)$', s)
        if m and m.group(1) not in fields:
            fields[m.group(1)] = m.group(2).strip()
    if effect_idx is not None:
        pre = content[:effect_idx]
        eff = content[effect_idx:]
    else:
        pre = content
        eff = []
    text_parts = []
    for j, s in pre:
        if SKILL_DED.match(s):
            continue
        if re.match(r'^描述\s*[：:]', s):
            s2 = strip_if(s, '描述')
            if s2:
                text_parts.append(s2)
            continue
        text_parts.append(s)
    effect_parts = []
    for k, (j, s) in enumerate(eff):
        if k == 0:
            s = strip_if(s, '效果')
        if s:
            effect_parts.append(s)
    price = fields.get('價格') or shared_price
    level = shared_level if shared_level is not None else infer_level(price)
    note = fields.get('分類')
    return {
        'name': name,
        'level': level,
        'price': price,
        'branch': title,
        'prerequisite': fields.get('前提') or fields.get('前置'),
        'action': fields.get('動作'),
        'cost': fields.get('能耗') or fields.get('消耗'),
        'range': fields.get('射程'),
        'area': fields.get('範圍'),
        'target': fields.get('目標'),
        'duration': fields.get('持續') or fields.get('持續時間'),
        'text': '\n\n'.join(text_parts) or None,
        'effect': '\n\n'.join(effect_parts) or None,
        'note': note,
    }


def skills_by_price(pg, start, end, title):
    prices = [n for n in range(start, end + 1) if pg.b(n).startswith('價格')]
    defs = []
    for p in prices:
        j = p - 1
        while j >= start and SKILL_META.match(pg.b(j)):
            j -= 1
        assert j >= start, (pg.rel, p, 'no skill title')
        defs.append((j, p))
    out = []
    for i, (nj, pj) in enumerate(defs):
        last = defs[i + 1][0] - 1 if i + 1 < len(defs) else end
        out.append(parse_skill(pg, nj, last, title))
    return out


def skill_items(pg, title, specs, shared_price=None, shared_level=None):
    out = []
    for start, end in specs:
        out.append(parse_skill(pg, start, end, title, shared_price, shared_level))
    return out


def levels_section(rows, title='主體等級'):
    return {'kind': 'levels', 'title': title, 'rows': rows}


def feature_section(items):
    return {'kind': 'features', 'title': '特性詳述', 'items': items}


def skills_section(title, items):
    return {'kind': 'skills', 'title': title, 'items': items}


def prose_section(title, text):
    return {'kind': 'prose', 'title': title, 'text': text}


def doc(pid, name, rel, essence, prerequisite, once_price, summary, sections):
    return {
        'schema': 'uhtrpg-resource/1',
        'id': pid,
        'type': '血統',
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
def build_yasijiade():
    rel = '光明生物/亞斯加德神性武者'
    pg = Page(rel)
    pg.mark(1, 2)
    heads = [(3, 'D'), (13, 'C'), (21, 'B'), (33, 'A'), (45, 'S')]
    rows, feats = parse_levels(pg, heads, 61, aliases={'瓦爾希里亞之珍饈': '瓦爾希里亞珍饈'})
    data = doc('bloodline_亞斯加德神性武者', '亞斯加德神性武者', rel, '光明生物', None, None,
               pg.b(2), [levels_section(rows), feature_section(feats)])
    return pg, data


def build_renyu():
    rel = '光明生物/人魚'
    pg = Page(rel)
    pg.mark(1, 5)
    data = doc('bloodline_人魚', '人魚', rel, must_strip(pg.b(2), '本質'),
               must_strip(pg.b(5), '前提'), None, strip_if(pg.b(3), '描述'), [])
    heads = []
    for j in range(6, 52):
        m = re.match(r'^([DCBAS])\s*級\s*[：:]\s*\S', pg.b(j))
        if m:
            heads.append((j, m.group(1)))
    rows, feats = parse_levels(pg, heads, 51)
    secs = [levels_section(rows), feature_section(feats),
            prose_section('特殊', strip_if(pg.b(4), '特殊'))]
    specs = [(52, 53, 84, 'D 級人魚之歌技能樹'),
             (85, 86, 126, 'C 級人魚之歌'),
             (127, 128, 148, 'B 級人魚之歌技能樹'),
             (149, 150, 176, 'A 級人魚之歌技能樹')]
    for h, a, b, title in specs:
        assert heading_label(pg.b(h)) == title, (title, pg.b(h))
        items = skills_by_price(pg, a, b, title)
        pg.mark(h, b)
        secs.append(skills_section(title, items))
    data['sections'] = secs
    return pg, data


def build_guangmingshen():
    rel = '光明生物/光明神'
    pg = Page(rel)
    pg.mark(1, 3)
    data = doc('bloodline_光明神', '光明神', rel, must_strip(pg.b(2), '本質'), None, None,
               strip_if(pg.b(3), '描述'), [])
    heads = []
    for j in range(4, 49):
        m = re.match(r'^([DCBAS])\s*級\s*[：:]\s*(.+)$', pg.b(j))
        if m:
            heads.append((j, m.group(1)))
    rows, feats = parse_levels(pg, heads, 48)
    data['sections'] = [levels_section(rows), feature_section(feats)]
    return pg, data


def build_yuanzhuo():
    rel = '光明生物/圓桌騎士'
    pg = Page(rel)
    pg.mark(1, 1)
    data = doc('bloodline_圓桌騎士', '圓桌騎士', rel, '光明生物', None, None, '', [])
    heads = []
    for j in (2, 15, 33, 46, 61):
        price = must_strip(pg.b(j + 1), '價格')
        heads.append((j, infer_level(price)))
    rows, feats = parse_levels(pg, heads, 70,
                               aliases={'提升特性 - 高傲決鬥者': '高傲決鬥者',
                                        '提升特性 - 傲決鬥者': '高傲決鬥者'})
    secs = [levels_section(rows), feature_section(feats),
            prose_section('怒氣', pg.text(72, 77))]
    pg.mark(71, 77)
    tiers = [
        ('D 級圓桌技能樹', 78, 79, 'D', [(80, 83), (84, 90), (91, 95), (96, 103),
                                         (104, 112), (113, 121), (122, 129)]),
        ('C 級圓桌招式', 130, 131, 'C', [(132, 136), (137, 142), (143, 151), (152, 158),
                                        (159, 168), (169, 183), (184, 191)]),
        ('B 級圓桌招式', 192, 193, 'B', [(194, 199), (200, 208), (209, 219), (220, 230)]),
    ]
    for title, h, p, lv, specs in tiers:
        assert heading_label(pg.b(h)) == title, (title, pg.b(h))
        price = must_strip(pg.b(p), '價格')
        items = skill_items(pg, title, specs, shared_price=price, shared_level=lv)
        pg.mark(h, specs[-1][1])
        secs.append(skills_section(title, items))
    secs.append(prose_section('真容', pg.b(234)))
    pg.mark(233, 234)
    title = heading_label(pg.b(231))
    price = must_strip(pg.b(232), '價格')
    items = skill_items(pg, title, [(235, 243), (244, 253), (254, 263), (264, 274)],
                        shared_price=price, shared_level='A')
    pg.mark(231, 274)
    secs.append(skills_section(title, items))
    title = heading_label(pg.b(275))
    price = must_strip(pg.b(276), '價格')
    items = skill_items(pg, title, [(277, 295), (296, 313)],
                        shared_price=price, shared_level='S')
    pg.mark(275, 313)
    secs.append(skills_section(title, items))
    data['sections'] = secs
    return pg, data


def build_angel(rel, pid, name):
    pg = Page(rel)
    data = doc(pid, name, rel, '光明生物', None, None, pg.b(2), [])
    pg.mark(1, 2)
    secs = []
    top = 3
    if re.match(r'^特殊\s*[：:]', pg.b(3)):
        secs.append(prose_section('特殊', strip_if(pg.b(3), '特殊')))
        pg.mark(3, 3)
        top = 4
    heads = []
    for j in range(top, len(pg.blocks) + 1):
        m = re.match(r'^([DCBAS])\s*級\s*[：:]?\s*$', pg.b(j))
        if m:
            heads.append((j, m.group(1)))
    rows, feats = parse_levels(pg, heads, len(pg.blocks))
    data['sections'] = [levels_section(rows), feature_section(feats)] + secs
    return pg, data


def build_angel_zonggang():
    rel = '光明生物/天使之塵/總綱'
    pg = Page(rel)
    data = doc('bloodline_天使之塵_總綱', '天使之塵（總綱）', rel, '光明生物', None, None,
               pg.text(2, 10), [prose_section(heading_label(pg.b(1)), pg.b(11))])
    pg.mark(1, 11)
    return pg, data


def build_chenguang():
    rel = '光明生物/晨光之子'
    pg = Page(rel)
    pg.mark(1, 4)
    data = doc('bloodline_晨光之子', '晨光之子', rel, must_strip(pg.b(2), '本質'), None, None,
               pg.b(3) + '\n\n' + pg.b(4), [])
    heads = []
    for j in range(5, len(pg.blocks) + 1):
        m = re.match(r'^([DCBAS])\s*[：:]\s*$', pg.b(j))
        if m:
            heads.append((j, m.group(1)))
    rows, feats = parse_levels(pg, heads, len(pg.blocks))
    data['sections'] = [levels_section(rows), feature_section(feats)]
    return pg, data


def build_valkyrie():
    rel = '光明生物/瓦爾基里'
    pg = Page(rel)
    pg.mark(1, 8)
    summary = pg.b(2) + '\n\n' + strip_if(pg.b(4), '描述') + '\n\n' + pg.text(5, 8)
    data = doc('bloodline_瓦爾基里', '瓦爾基里', rel, must_strip(pg.b(3), '本質'), None, None,
               summary, [])
    heads = []
    for j in range(9, len(pg.blocks) + 1):
        m = re.match(r'^([DCBAS])\+\d+$', pg.b(j))
        if m:
            heads.append((j, m.group(1)))
    rows, feats = parse_levels(pg, heads, len(pg.blocks))
    for r in rows:
        assert r['price'] is None
        r['price'] = r['label']
    data['sections'] = [levels_section(rows), feature_section(feats)]
    return pg, data


def build_airlas():
    rel = '光明生物/艾爾拉思天使轉生'
    pg = Page(rel)
    pg.mark(1, 8)
    data = doc('bloodline_艾爾拉思天使轉生', '艾爾拉思天使轉生', rel, '光明生物', None, None,
               pg.text(2, 8), [])
    heads = [(9, 'D'), (20, 'C'), (30, 'B'), (39, 'A'), (49, 'S')]
    rows, feats = parse_levels(pg, heads, len(pg.blocks))
    data['sections'] = [levels_section(rows), feature_section(feats)]
    return pg, data


def build_caoti():
    rel = '光明生物/草薙家族之不滅神焰血脈'
    pg = Page(rel)
    pg.mark(1, 2)
    data = doc('bloodline_草薙家族之不滅神焰血脈', '草薙家族之不滅神焰血脈', rel,
               must_strip(pg.b(2), '本質'), None, None, '', [])
    heads = []
    for j in range(3, 29):
        m = re.match(r'^([DCBAS])\s*級\s*[：:]$', pg.b(j))
        if m:
            heads.append((j, m.group(1)))
    rows, feats = parse_levels(pg, heads, 28)
    secs = [levels_section(rows), feature_section(feats),
            prose_section('控火等級', pg.b(30))]
    pg.mark(29, 30)
    groups = [
        ('C 級草薙流古武術', 31, 32, 35, [(32, 35)], None),
        ('必殺技', 36, 36, 86, [(37, 44), (45, 52), (53, 71), (72, 86)], None),
        ('B 級草薙流古武術', 87, 89, 115, [(89, 98), (99, 106), (107, 115)], None),
        ('A 級草薙流古武術', 116, 118, 142, [(118, 129), (130, 142)], None),
    ]
    for title, h, first, last, specs, _ in groups:
        items = skill_items(pg, title, specs)
        pg.mark(h, last)
        secs.append(skills_section(title, items))
        if title == '必殺技':
            secs.append(prose_section('超必殺技', strip_if(pg.b(88), '超必殺技')))
            pg.mark(87, 88)
        if title == 'A 級草薙流古武術':
            lut = {118: 'MAX 超必殺技', 119: None}
    # 上述迴圈 mark 的區段已涵蓋 87/88；補 MAX 超必殺技 prose 於 A 技能前。
    secs = [s for s in secs]
    # 重排：MAX 超必殺技 prose 應在 A 技能段之前
    out = []
    for s in secs:
        if s['kind'] == 'skills' and s['title'] == 'A 級草薙流古武術':
            out.append(prose_section('MAX 超必殺技', re.sub(r'^MAX\s*超必殺技\s*', '', pg.b(117))))
            pg.mark(116, 117)
        out.append(s)
    data['sections'] = out
    return pg, data


BUILDERS = [
    ('bloodline_亞斯加德神性武者', build_yasijiade),
    ('bloodline_人魚', build_renyu),
    ('bloodline_光明神', build_guangmingshen),
    ('bloodline_圓桌騎士', build_yuanzhuo),
    ('bloodline_加百列', lambda: build_angel('光明生物/天使之塵/加百列', 'bloodline_加百列', '加百列')),
    ('bloodline_拉斐爾', lambda: build_angel('光明生物/天使之塵/拉斐爾', 'bloodline_拉斐爾', '拉斐爾')),
    ('bloodline_沙利爾', lambda: build_angel('光明生物/天使之塵/沙利爾', 'bloodline_沙利爾', '沙利爾')),
    ('bloodline_米迦勒', lambda: build_angel('光明生物/天使之塵/米迦勒', 'bloodline_米迦勒', '米迦勒')),
    ('bloodline_天使之塵_總綱', build_angel_zonggang),
    ('bloodline_路西法', lambda: build_angel('光明生物/天使之塵/路西法', 'bloodline_路西法', '路西法')),
    ('bloodline_晨光之子', build_chenguang),
    ('bloodline_瓦爾基里', build_valkyrie),
    ('bloodline_艾爾拉思天使轉生', build_airlas),
    ('bloodline_草薙家族之不滅神焰血脈', build_caoti),
]

BAD_RE = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG')
SKIP_PATHS = {'id', 'schema', 'source', 'type', 'name', 'essence'}


def audit(data, pg):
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
    extra = set(fmap) - seen
    assert not extra, ('orphan feature', data['id'], extra)

    # regex + substring 檢查
    src = pg.blocks

    def check_str(v, path):
        if not isinstance(v, str):
            return
        if path in SKIP_PATHS or path.endswith(('.title', '.kind', '.level', '.branch')):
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
    for pid, fn in BUILDERS:
        pg, data = fn()
        assert data['id'] == pid, (data['id'], pid)
        audit(data, pg)
        out = os.path.join(OUT_DIR, pid + '.json')
        dump_json(out, data)
        st = stats_of(data)
        rec = {'id': pid, 'blocks': len(pg.blocks), 'strays': len(pg.strays), **st,
               'summary': len(data['summary'] or ''), 'sections': len(data['sections'])}
        results.append(rec)
        print('built', pid, rec)
    print('TOTAL', len(results))


if __name__ == '__main__':
    main()
