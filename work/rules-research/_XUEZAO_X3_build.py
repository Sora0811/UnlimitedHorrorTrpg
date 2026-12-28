# -*- coding: utf-8 -*-
"""血統批次 X3 建檔：parse_blocks (+parse_strays) → data/bloodline/<id>.json

玩家文字一律取自原文 blocks/strays（build.rule_digest），只去欄位前綴；
不摘要、不改字、不補原文沒有的規則。無 REG ref。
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
    # parse_blocks / parse_strays 保留 HTML 原始換行；原文段內換行只屬排版，合併為一個空格。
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
        raw = R.parse_blocks(SRC + rel)
        self.n_orig = len(raw)
        strays = R.parse_strays(SRC + rel)
        self.stray_n = len(strays)
        by = {}
        for a, k, off, t in strays:
            by.setdefault(a, []).append(clean(t))
        self.blocks = []
        self.srcs = []
        for no, off, t in raw:
            self.blocks.append(clean(t))
            self.srcs.append(f'b{no}')
            for j, s in enumerate(by.get(no, []), 1):
                self.blocks.append(s)
                self.srcs.append(f's{no}.{j}')
        if by.get(0):
            pre = by[0]
            self.blocks = pre + self.blocks
            self.srcs = [f's0.{j}' for j in range(1, len(pre) + 1)] + self.srcs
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
        assert not missing, (self.rel, 'uncovered items',
                             [(n, self.srcs[n - 1], self.b(n)[:40]) for n in missing])


def parse_traits_raw(line, candidates):
    """以同級詳述段名為輔切 trait；缺逗號/換行處仍能正確切成 trait。"""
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
                pos = k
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
           'special_parts': [], 'desc': [], 'prereq': None, 'traits_line': None}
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
                if v and v != '無':
                    out['special_parts'].append(v)
            elif k == '描述':
                if v:
                    out['desc'].append(v)
                # 空描述視為已進入描述區
                out['desc'] = out['desc'] or ['']
                if out['desc'][-1] == '':
                    out['desc'].pop()
            elif k == '特性':
                out['traits_line'] = v
            elif k in ('前提', '使用前提'):
                out['prereq'] = v
        else:
            assert out['desc'] is not None
            # 只因「描述：」後才有續段；否則視為未知欄位（建檔時應修正）。
            if out['desc'] or out.get('_in_desc'):
                out['desc'].append(s)
            else:
                raise AssertionError((pg.rel, 'unparsed field block', j, s[:80]))
    out['special'] = '\n\n'.join(out['special_parts']) or None
    return out


def synth_text(name, fields):
    if '屬性' in name and '自由' in name and fields.get('attributes'):
        return fields['attributes']
    return name


def desc_started(v):
    return v is not None


def parse_levels(pg, heads, extra=None, aliases=None):
    """heads: list of dict(idx, level, [end], [label], [skip], [branch]).
    extra: {level: [(name, rank), ...]} — 無 trait 行、但原文另有詳述的特性。
    aliases: trait 名 → 原文詳述段名（用於「提升——生存本能」→「生存本能」）。
    """
    aliases = aliases or {}
    extra = extra or {}
    rows, feats = [], []
    for k, hd in enumerate(heads):
        h = hd['idx']
        level = hd['level']
        end = hd.get('end', heads[k + 1]['idx'] - 1 if k + 1 < len(heads) else len(pg.blocks))
        label = hd.get('label') or heading_label(pg.b(h))
        skip = set(hd.get('skip', []))
        region = [j for j in range(h + 1, end + 1) if j not in skip]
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
            detail_map[nm] = d
        extras = list(extra.get(level, []))
        mapped = [d for d in detail_map.values() if d]
        mapped_all = set(mapped) | {n for n, r in extras}
        assert len([d for d in mapped if d]) == len(set(mapped)), (pg.rel, level, 'duplicate detail map', detail_map)
        starts = sorted(j for j in region if j > traits_j and block_head.get(j) in mapped_all)
        assert len(starts) == len(mapped_all), (
            pg.rel, level, 'feature start mismatch', len(starts), len(mapped_all), mapped_all,
            [(j, block_head.get(j)) for j in starts])
        # 確認每個 mapped 名只出現一次
        seen_names = [block_head[j] for j in starts]
        assert len(seen_names) == len(set(seen_names)), (pg.rel, level, 'repeat detail', seen_names)
        first_feat = starts[0] if starts else end + 1
        fields = parse_fields(pg, [j for j in region if j < first_feat])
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
        for nm, rank in extras:
            txt = text_by_detail[(level, nm)]
            assert txt.strip(), (pg.rel, level, nm, 'empty extra feature text')
            feats.append({'name': nm, 'level': level, 'rank': rank, 'text': txt})
        row = {
            'level': level,
            'label': label,
            'price': fields['price'],
            'pool': fields['pool'],
            'trees': fields['trees'],
            'traits': row_traits,
            'special': fields['special'],
            'text': '\n\n'.join(fields['desc']) if fields['desc'] else None,
        }
        if fields['attributes'] is not None:
            row['attributes'] = fields['attributes']
        if fields['prereq']:
            row['prerequisite'] = fields['prereq']
        if hd.get('branch'):
            row['branch'] = hd['branch']
        rows.append(row)
        pg.mark(h, end)
    return rows, feats


def infer_level(price):
    if not price:
        return None
    m = re.match(r'^(AA|CC|BB|[DCBAS])\+', price.strip())
    return m.group(1) if m else None


SKILL_META = re.compile(
    r'^(價格|前提|前置|動作|能耗|消耗|射程|距離|範圍|目標|持續|持續時間|施展時間|'
    r'分類|類別|威力值|專業|成分)\s*[：:]')
SKILL_FIELD = re.compile(
    r'^(價格|前提|前置|動作|能耗|消耗|射程|距離|範圍|目標|持續|持續時間|分類)\s*[：:]\s*(.*)$')
SKILL_DED = re.compile(
    r'^(價格|前提|前置|動作|能耗|消耗|射程|距離|範圍|目標|持續|持續時間|分類)\s*[：:]')


TAIL_RE = re.compile(r'^(升級|進化|升階|研發|增幅|特殊)\s*[：:]')


def parse_skill(pg, name_idx, end, title, shared_level=None, branch=None, shared_price=None):
    raw_name = pg.b(name_idx)
    name = re.sub(r'\s*[：:]\s*$', '', raw_name.strip()).strip()
    content = [(j, pg.b(j)) for j in range(name_idx + 1, end + 1)]
    # 增幅／研發／特殊／升階（升級、進化）等段一律併入 effect 尾，保留標籤；
    # 主效果只認這些標籤之前的「效果：」。
    tail_idx = None
    for k, (j, s) in enumerate(content):
        if TAIL_RE.match(s):
            tail_idx = k
            break
    main = content[:tail_idx] if tail_idx is not None else content
    tail = content[tail_idx:] if tail_idx is not None else []
    effect_idx = None
    for k, (j, s) in enumerate(main):
        if re.match(r'^效果\s*[：:]', s):
            effect_idx = k
            break
    if effect_idx is not None:
        pre = main[:effect_idx]
        eff = main[effect_idx:] + tail
    else:
        pre = main
        eff = tail
    fields = {}
    for j, s in pre:
        m = SKILL_FIELD.match(s)
        if not m:
            continue
        k, v = m.group(1), m.group(2).strip()
        if k in ('前提', '前置'):
            if '前置' not in fields and '前提' not in fields:
                fields['前置'] = v
        elif k in ('能耗', '消耗'):
            if '能耗' not in fields and '消耗' not in fields:
                fields['消耗'] = v
        elif k in ('射程', '距離'):
            if '射程' not in fields and '距離' not in fields:
                fields['射程'] = v
        elif k in ('持續', '持續時間'):
            if '持續' not in fields:
                fields['持續'] = v
        elif k not in fields:
            fields[k] = v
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
    level = infer_level(price) or shared_level
    return {
        'name': name,
        'level': level,
        'price': price,
        'branch': branch,
        'prerequisite': fields.get('前置'),
        'action': fields.get('動作'),
        'cost': fields.get('消耗'),
        'range': fields.get('射程'),
        'area': fields.get('範圍'),
        'target': fields.get('目標'),
        'duration': fields.get('持續'),
        'text': '\n\n'.join(text_parts) or None,
        'effect': '\n\n'.join(effect_parts) or None,
        'note': fields.get('分類'),
    }


CAT_RE = re.compile(r'^(高速類|精神類|特殊類)\s*[：:]?\s*$')


def skills_by_price(pg, start, end, title, shared_level=None, categories=False):
    """以「價格：」往上掃到技能名；升級/進化的子價格併回上一技能效果。"""
    defs = []
    seps = []
    cur_cat = None
    for j in range(start, end + 1):
        s = pg.b(j)
        m = CAT_RE.match(s)
        if m:
            cur_cat = m.group(1)
            seps.append(j)
            continue
        if not s.startswith('價格'):
            continue
        j2 = j - 1
        while j2 >= start and SKILL_META.match(pg.b(j2)):
            j2 -= 1
        assert j2 >= start, (pg.rel, j, 'no skill title')
        nm = heading_label(pg.b(j2))
        if nm in ('升級', '進化', '升階'):
            continue
        # 升級段內的具名子技能（前一行為「升級：」）也併回母技能
        if j2 - 1 >= start and heading_label(pg.b(j2 - 1)) in ('升級', '進化', '升階'):
            continue
        defs.append((j2, cur_cat if categories else title))
    out = []
    for i, (nj, br) in enumerate(defs):
        last = defs[i + 1][0] - 1 if i + 1 < len(defs) else end
        for sep in seps:
            if nj < sep <= last:
                last = sep - 1
                break
        out.append(parse_skill(pg, nj, last, title, shared_level, branch=br))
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
def build_xinxing():
    rel = '人類/特異本質/源能武者/新星派系'
    pg = Page(rel)
    pg.mark(1, 2)
    data = doc('bloodline_新星派系', '新星派系', rel, must_strip(pg.b(2), '本質'), None, None, '', [])
    prose = [prose_section('背景', pg.text(3, 21))]
    pg.mark(3, 21)
    heads = [{'idx': 22, 'level': 'D'}, {'idx': 31, 'level': 'C'}, {'idx': 39, 'level': 'B'},
             {'idx': 48, 'level': 'A'}, {'idx': 59, 'level': 'S', 'end': 81}]
    rows, feats = parse_levels(pg, heads)
    prose.append(prose_section('源能', pg.text(83, 90)))
    pg.mark(82, 90)
    secs = [levels_section(rows), feature_section(feats)]
    for h, e in ((91, 147), (148, 234), (235, 355), (356, 495)):
        title = heading_label(pg.b(h))
        items = skills_by_price(pg, h + 1, e, title)
        pg.mark(h, e)
        secs.append(skills_section(title, items))
    data['sections'] = secs + prose
    return pg, data


def build_heidong():
    rel = '人類/特異本質/源能武者/黑洞派系'
    pg = Page(rel)
    pg.mark(1, 2)
    data = doc('bloodline_黑洞派系', '黑洞派系', rel, must_strip(pg.b(2), '本質'), None, None, '', [])
    prose = [prose_section('背景', pg.text(3, 20))]
    pg.mark(3, 20)
    heads = [{'idx': 21, 'level': 'D'}, {'idx': 29, 'level': 'C'}, {'idx': 37, 'level': 'B'},
             {'idx': 51, 'level': 'A'}, {'idx': 63, 'level': 'S', 'end': 81}]
    rows, feats = parse_levels(pg, heads)
    prose.append(prose_section('源能', pg.text(83, 90)))
    pg.mark(82, 90)
    prose.append(prose_section('D級源能技能樹（說明）', pg.text(92, 93)))
    pg.mark(92, 93)
    secs = [levels_section(rows), feature_section(feats)]
    for h, s, e in ((91, 94, 111), (112, 113, 165), (166, 167, 379), (380, 381, 495)):
        title = heading_label(pg.b(h))
        items = skills_by_price(pg, s, e, title)
        pg.mark(h, e)
        secs.append(skills_section(title, items))
    prose.append(prose_section('可選技能樹開放', pg.b(497)))
    pg.mark(496, 497)
    title = '可選技能樹'
    items = skills_by_price(pg, 498, 574, title)
    pg.mark(498, 574)
    secs.append(skills_section(title, items))
    data['sections'] = secs + prose
    return pg, data


def build_jiren():
    rel = '人類/特異本質/畸人'
    pg = Page(rel)
    pg.mark(1, 3)
    data = doc('bloodline_畸人', '畸人', rel, must_strip(pg.b(2), '本質'), None, None,
               strip_if(pg.b(3), '描述'), [])
    heads = [{'idx': 4, 'level': 'D'}, {'idx': 17, 'level': 'C'}, {'idx': 26, 'level': 'B'},
             {'idx': 34, 'level': 'A'}, {'idx': 42, 'level': 'AA', 'end': 50}]
    rows, feats = parse_levels(pg, heads)
    body = strip_if(pg.b(51), '身體部件') + '\n\n' + pg.text(52, 64)
    ge = strip_if(pg.b(65), '基因暴走') + '\n\n' + pg.text(66, 74)
    pg.mark(51, 74)
    data['sections'] = [levels_section(rows), feature_section(feats),
                        prose_section('身體部件', body), prose_section('基因暴走', ge)]
    return pg, data


def build_huoshen():
    rel = '人類/特異本質/禍神血脈'
    pg = Page(rel)
    pg.mark(1, 2)
    data = doc('bloodline_禍神血脈', '禍神血脈', rel, must_strip(pg.b(2), '本質'), None, None, '', [])
    pg.mark(3, 23)
    heads = [{'idx': 24, 'level': 'D'}, {'idx': 45, 'level': 'C'}, {'idx': 54, 'level': 'B'},
             {'idx': 62, 'level': 'A', 'end': 75}]
    rows, feats = parse_levels(pg, heads)
    data['sections'] = [levels_section(rows), feature_section(feats),
                        prose_section('背景', pg.text(3, 23))]
    return pg, data


def build_wanzhong():
    rel = '人類/特異本質/萬中無一的武學奇才'
    pg = Page(rel)
    essence = must_strip(pg.b(3), '本質')
    prereq = must_strip(pg.b(4), '前提')
    summary = strip_if(pg.b(5), '描述')
    data = doc('bloodline_萬中無一的武學奇才', '萬中無一的武學奇才', rel, essence, prereq, None, summary, [])
    pg.mark(1, 7)
    heads = [{'idx': 8, 'level': 'D'}, {'idx': 18, 'level': 'C'}, {'idx': 27, 'level': 'B'},
             {'idx': 36, 'level': 'A', 'end': 45}]
    rows, feats = parse_levels(pg, heads, aliases={'提升——生存本能': '生存本能'})
    data['sections'] = [levels_section(rows), feature_section(feats),
                        prose_section('作者', strip_if(pg.b(2), '作者')),
                        prose_section('特殊', pg.b(6)),
                        prose_section('選開', strip_if(pg.b(7), '選開'))]
    return pg, data


def build_luoxuan():
    rel = '人類/特異本質/螺旋族'
    pg = Page(rel)
    pg.mark(1, 3)
    data = doc('bloodline_螺旋族', '螺旋族', rel, must_strip(pg.b(2), '本質'), None, None,
               strip_if(pg.b(3), '描述'), [])
    heads = [{'idx': 4, 'level': 'D'}, {'idx': 15, 'level': 'C'}, {'idx': 23, 'level': 'B'},
             {'idx': 31, 'level': 'A'}, {'idx': 41, 'level': 'S', 'end': 47}]
    rows, feats = parse_levels(pg, heads)
    secs = [levels_section(rows), feature_section(feats)]
    for h, e in ((48, 104), (105, 141)):
        title = heading_label(pg.b(h))
        items = skills_by_price(pg, h + 1, e, title)
        pg.mark(h, e)
        secs.append(skills_section(title, items))
    data['sections'] = secs
    return pg, data


def build_tiaozheng():
    rel = '人類/特異本質/調整者Coordinator'
    pg = Page(rel)
    pg.mark(1, 2)
    data = doc('bloodline_調整者Coordinator', '調整者Coordinator', rel, must_strip(pg.b(2), '本質'),
               None, None, '', [])
    pg.mark(3, 3)
    heads = [{'idx': 4, 'level': 'D'}, {'idx': 11, 'level': 'C'}, {'idx': 16, 'level': 'B'},
             {'idx': 21, 'level': 'A'}, {'idx': 27, 'level': 'S', 'end': 37}]
    rows, feats = parse_levels(pg, heads)
    data['sections'] = [levels_section(rows), feature_section(feats),
                        prose_section('背景', pg.b(3))]
    return pg, data


def build_shanling():
    rel = '人類/特異本質/閃靈'
    pg = Page(rel)
    pg.mark(1, 1)
    data = doc('bloodline_閃靈', '閃靈', rel, '特異本質', None, None, '', [])
    heads = [{'idx': 2, 'level': 'D'}, {'idx': 9, 'level': 'C'}, {'idx': 15, 'level': 'B'},
             {'idx': 22, 'level': 'A'}, {'idx': 30, 'level': 'AA', 'end': 38}]
    rows, feats = parse_levels(pg, heads)
    secs = [levels_section(rows), feature_section(feats)]
    for h, s, e, lv in ((41, 42, 83, 'D'), (84, 85, 108, 'C'), (109, 110, 131, 'B'),
                        (132, 133, 170, 'A')):
        title = heading_label(pg.b(h))
        items = skills_by_price(pg, s, e, title, shared_level=lv, categories=True)
        pg.mark(h, e)
        secs.append(skills_section(title, items))
    prose = [prose_section(heading_label(pg.b(39)), pg.b(40))]
    pg.mark(39, 40)
    data['sections'] = secs + prose
    return pg, data


def build_alansi():
    rel = '人類/特異本質/阿蘭斯'
    pg = Page(rel)
    summary = '\n\n'.join([strip_if(pg.b(3), '總描述'), pg.b(4), pg.b(5), pg.b(6)])
    data = doc('bloodline_阿蘭斯', '阿蘭斯', rel, must_strip(pg.b(2), '本質'), None, None, summary, [])
    pg.mark(1, 7)
    heads = [
        {'idx': 8, 'level': 'D', 'end': 16},
        {'idx': 19, 'level': 'C', 'branch': '科技路線'},
        {'idx': 28, 'level': 'B', 'branch': '科技路線'},
        {'idx': 37, 'level': 'A', 'branch': '科技路線'},
        {'idx': 46, 'level': 'C', 'branch': '士兵路線'},
        {'idx': 55, 'level': 'B', 'branch': '士兵路線'},
        {'idx': 64, 'level': 'A', 'branch': '士兵路線'},
        {'idx': 71, 'level': 'S', 'branch': '士兵路線', 'end': 78},
    ]
    rows, feats = parse_levels(pg, heads)
    pg.mark(8, 78)
    # 18「科技路線：」、45「士兵路線：」由 branch 值承載
    assert heading_label(pg.b(18)) == '科技路線' and heading_label(pg.b(45)) == '士兵路線'
    pg.mark(17, 17)
    data['sections'] = [levels_section(rows), feature_section(feats),
                        prose_section('特殊', strip_if(pg.b(7), '特殊')),
                        prose_section('升級路線', pg.b(17))]
    return pg, data


def build_guijian_branch(rel, pid, name, head_indices, tree_ranges, c_epithet, extra=None):
    pg = Page(rel)
    pg.mark(1, 1)
    data = doc(pid, name, rel, '特異本質', None, None, '', [])
    heads = []
    for i, h in enumerate(head_indices):
        lv = ('C', 'B', 'A', 'S')[i]
        hd = {'idx': h, 'level': lv}
        if i == len(head_indices) - 1:
            hd['end'] = tree_ranges[0][0] - 1
        if lv == 'C':
            hd['skip'] = [c_epithet]
            hd['label'] = heading_label(pg.b(h)) + '：' + pg.b(c_epithet)
        heads.append(hd)
    rows, feats = parse_levels(pg, heads, extra=extra)
    secs = [levels_section(rows), feature_section(feats)]
    for h, s, e in tree_ranges:
        title = heading_label(pg.b(h))
        items = skills_by_price(pg, s, e, title)
        pg.mark(h, e)
        secs.append(skills_section(title, items))
    data['sections'] = secs + [prose_section('升級道路', pg.b(1))]
    return pg, data


def build_guijian_zonggang():
    rel = '人類/特異本質/鬼劍士/總綱'
    pg = Page(rel)
    pg.mark(1, 3)
    data = doc('bloodline_鬼劍士_總綱', '鬼劍士（總綱）', rel, must_strip(pg.b(2), '本質'),
               None, None, strip_if(pg.b(3), '描述'), [])
    pg.mark(4, 4)
    heads = [{'idx': 5, 'level': 'D', 'end': 12}]
    rows, feats = parse_levels(pg, heads)
    secs = [levels_section(rows), feature_section(feats)]
    title = heading_label(pg.b(13))
    items = skills_by_price(pg, 14, 75, title)
    pg.mark(13, 75)
    secs.append(skills_section(title, items))
    secs.append(prose_section('特殊', strip_if(pg.b(4), '特殊')))
    data['sections'] = secs
    return pg, data


def build_moshushi():
    rel = '人類/特異本質/魔術師'
    pg = Page(rel)
    pg.mark(1, 1)
    data = doc('bloodline_魔術師', '魔術師', rel, '特異本質', None, None, '', [])
    heads = [{'idx': 2, 'level': 'D'}, {'idx': 21, 'level': 'C'}, {'idx': 35, 'level': 'B'},
             {'idx': 82, 'level': 'A', 'end': 153}]
    rows, feats = parse_levels(pg, heads)
    data['sections'] = [levels_section(rows), feature_section(feats)]
    return pg, data


def build_renlei_zonggang():
    rel = '人類/總綱'
    pg = Page(rel)
    pg.mark(1, 1)
    data = doc('bloodline_人類_總綱', '人類（總綱）', rel, '人類', None, None, '',
               [prose_section('總綱', pg.b(1))])
    return pg, data


def build_qiye():
    rel = '人類/魔幻本質/七夜血脈'
    pg = Page(rel)
    pg.mark(1, 2)
    data = doc('bloodline_七夜血脈', '七夜血脈', rel, must_strip(pg.b(2), '本質'), None, None, '', [])
    pg.mark(3, 13)
    heads = [{'idx': 14, 'level': 'D'}, {'idx': 28, 'level': 'C'},
             {'idx': 37, 'level': 'B'}, {'idx': 44, 'level': 'A', 'end': 54}]
    rows, feats = parse_levels(pg, heads)
    secs = [levels_section(rows), feature_section(feats)]
    for h, s, e, lv in ((60, 61, 142, 'C'), (143, 144, 155, 'B'), (156, 157, 190, 'A')):
        title = heading_label(pg.b(h))
        items = skills_by_price(pg, s, e, title, shared_level=lv)
        pg.mark(h, e)
        secs.append(skills_section(title, items))
    prose = [prose_section('背景', pg.text(3, 13)),
             prose_section(heading_label(pg.b(55)), pg.b(56)),
             prose_section(pg.b(57), pg.text(58, 59))]
    pg.mark(55, 59)
    data['sections'] = secs + prose
    return pg, data


BUILDERS = [
    ('bloodline_新星派系', build_xinxing),
    ('bloodline_黑洞派系', build_heidong),
    ('bloodline_畸人', build_jiren),
    ('bloodline_禍神血脈', build_huoshen),
    ('bloodline_萬中無一的武學奇才', build_wanzhong),
    ('bloodline_螺旋族', build_luoxuan),
    ('bloodline_調整者Coordinator', build_tiaozheng),
    ('bloodline_閃靈', build_shanling),
    ('bloodline_阿蘭斯', build_alansi),
    ('bloodline_劍魂', lambda: build_guijian_branch(
        '人類/特異本質/鬼劍士/劍魂', 'bloodline_劍魂', '劍魂',
        [2, 9, 16, 23], [(29, 30, 60), (61, 62, 81), (82, 83, 104), (105, 106, 117)], 3)),
    ('bloodline_狂戰士', lambda: build_guijian_branch(
        '人類/特異本質/鬼劍士/狂戰士', 'bloodline_狂戰士', '狂戰士',
        [2, 9, 15, 22], [(29, 30, 50), (51, 52, 73), (74, 75, 97), (98, 99, 109)], 3)),
    ('bloodline_鬼劍士_總綱', build_guijian_zonggang),
    ('bloodline_阿修羅', lambda: build_guijian_branch(
        '人類/特異本質/鬼劍士/阿修羅', 'bloodline_阿修羅', '阿修羅',
        [2, 12, 18, 26], [(33, 34, 69), (70, 71, 96), (97, 98, 122), (123, 124, 141)], 3,
        extra={'A': [('大暗黑天', '無')]})),
    ('bloodline_鬼泣', lambda: build_guijian_branch(
        '人類/特異本質/鬼劍士/鬼泣', 'bloodline_鬼泣', '鬼泣',
        [2, 11, 18, 26], [(32, 33, 73), (74, 75, 109), (110, 111, 136), (137, 138, 149)], 3)),
    ('bloodline_魔術師', build_moshushi),
    ('bloodline_人類_總綱', build_renlei_zonggang),
    ('bloodline_七夜血脈', build_qiye),
]

BAD_RE = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG')
SKIP_PATH_TAIL = ('.title', '.kind', '.level', '.branch', '.label', '.id', '.source', '.schema', '.type', '.name')


def audit(data, pg):
    feats = [f for s in data['sections'] if s['kind'] == 'features' for f in s['items']]
    fmap = {}
    for f in feats:
        key = (f['level'], f['name'])
        assert key not in fmap, ('duplicate feature', data['id'], key)
        fmap[key] = f
    seen = set()
    extras = []
    for sec in data['sections']:
        if sec['kind'] != 'levels':
            continue
        for r in sec['rows']:
            for t in r['traits']:
                key = (r['level'], t['name'])
                assert key in fmap, ('orphan trait', data['id'], key)
                assert fmap[key]['rank'] == t['rank'], ('rank mismatch', data['id'], key)
                seen.add(key)
    for key in sorted(set(fmap) - seen):
        extras.append(key)

    def check_str(v, path):
        if not isinstance(v, str):
            return
        if path in ('id', 'schema', 'source', 'type', 'name', 'essence') or path.endswith(SKIP_PATH_TAIL):
            return
        m = BAD_RE.search(v)
        assert not m, ('regex hit', data['id'], path, m.group(0), v[:120])
        for part in v.split('\n\n'):
            part = part.strip()
            if not part:
                continue
            assert any(part in blk for blk in pg.blocks), (
                'not source substring', data['id'], path, part[:120])

    def walk(v, path=''):
        if isinstance(v, str):
            check_str(v, path)
        elif isinstance(v, dict):
            assert 'ref' not in v, ('ref present', data['id'], path)
            for k, x in v.items():
                walk(x, path + '.' + k if path else k)
        elif isinstance(v, list):
            for i, x in enumerate(v):
                walk(x, path + f'[{i}]')

    walk(data)
    assert data['notes'] == []
    pg.assert_covered()

    # 額外覆蓋檢查：原文中「不含欄位冒號」的正文段落（第 1 項為頁首標題除外）
    # 必須實際出現在輸出字串或結構欄位（label/title/branch/name）中，避免 mark 了卻沒寫入。
    vals = []
    walk_collect(data, vals)
    struct = set()
    for s in data['sections']:
        struct.add(s.get('title', ''))
        for r in s.get('rows', []):
            struct.add(r.get('label', ''))
            struct.add(r.get('branch') or '')
            for t in r.get('traits', []):
                struct.add(t['name'])
        for it in s.get('items', []):
            struct.add(it.get('name', ''))
            struct.add(it.get('branch') or '')
    missing = []
    for i, t in enumerate(pg.blocks, 1):
        if i == 1:
            continue
        if re.match(r'^[^：:]{1,16}\s*[：:]', t):
            continue
        if any(t in v for v in vals):
            continue
        if heading_label(t) in struct:
            continue
        missing.append((i, t[:60]))
    assert not missing, ('plain text missing from output', data['id'], missing[:5])
    return extras


def walk_collect(v, out):
    if isinstance(v, str):
        out.append(v)
    elif isinstance(v, dict):
        for x in v.values():
            walk_collect(x, out)
    elif isinstance(v, list):
        for x in v:
            walk_collect(x, out)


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
        extras = audit(data, pg)
        out = os.path.join(OUT_DIR, pid + '.json')
        dump_json(out, data)
        st = stats_of(data)
        rec = {'id': pid, 'blocks': pg.n_orig, 'strays': pg.stray_n, **st,
               'summary': len(data['summary'] or ''), 'sections': len(data['sections']),
               'extra_features': ['%s/%s' % x for x in extras]}
        results.append(rec)
        print('built', pid, json.dumps(rec, ensure_ascii=False))
    print('TOTAL', len(results))


if __name__ == '__main__':
    main()
