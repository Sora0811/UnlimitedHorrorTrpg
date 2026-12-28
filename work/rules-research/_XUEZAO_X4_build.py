# -*- coding: utf-8 -*-
"""X4 血統批次建檔（18 檔）。

原文 blocks 為唯一權威：所有玩家文字由 parse_blocks 程式化取出，只去欄位前綴，
不摘要、不改字、不補原文沒有的規則。無 REG，不寫 ref。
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

SRC = '資源/血統/人類/魔幻本質'
OUT_DIR = os.path.join(ROOT, 'data', 'bloodline')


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


def starts(text, label):
    return re.match(r'^\s*' + re.escape(label) + r'\s*[：:]', text) is not None


def split_traits(raw):
    """依巢狀外的 ，,、 切開特性列。"""
    parts, buf, depth = [], [], 0
    for ch in raw:
        if ch in '（(':
            depth += 1
        elif ch in '）)':
            depth = max(0, depth - 1)
        if ch in '，,、' and depth == 0:
            parts.append(''.join(buf))
            buf = []
        else:
            buf.append(ch)
    parts.append(''.join(buf))
    return [p.strip() for p in parts if p.strip()]


def parse_traits(raw):
    out = []
    for part in split_traits(raw.strip()):
        part = re.sub(r'[。；;.]+$', '', part.strip()).strip()
        if not part:
            continue
        m = re.match(r'^(.+?)\s*[（(]([^（）()]+)[）)]$', part)
        if m:
            out.append({'name': m.group(1).strip(), 'rank': m.group(2).strip()})
        else:
            out.append({'name': part, 'rank': '無'})
    return out


def simplify(s):
    """特性列名與詳述段名的配對鍵：只為比對，不改資料文字。"""
    s = s.strip()
    s = re.sub(r'[（(][^（）()]*[）)]\s*$', '', s).strip()
    s = s.replace(' ', '').replace('\u3000', '').replace('\t', '')
    s = s.replace('！', '').replace('!', '').replace('。', '')
    s = re.sub(r'^提升[-—–―－]+', '', s)
    s = re.sub(r'[-—–―－]+提升$', '', s)
    return s


def heading_prefix(block):
    m = re.match(r'^([^：:\n]{1,160})[：:]', block)
    return m.group(1).strip() if m else None


def strip_heading(text):
    m = re.match(r'^[^：:\n]{1,160}[：:]\s*', text)
    return text[m.end():] if m else text


def is_pseudo_special(body):
    return ('額外獲得' in body or '額外增加' in body) and not re.search(r'[（(][^）)]*[）)]', body)


class Page:
    def __init__(self, name):
        self.name = name
        self.rel = name
        self.blocks = [clean(t) for _, _, t in R.parse_blocks(SRC + '/' + name)]
        self.strays = [clean(t) for *_, t in R.parse_strays(SRC + '/' + name)]
        self.used = set()
        self.fallback_notes = []
        self.extra_feature_keys = set()

    def b(self, n):
        return self.blocks[n - 1]

    def mark(self, a, b=None):
        if b is None:
            b = a
        assert 1 <= a <= b <= len(self.blocks), (self.name, a, b, len(self.blocks))
        self.used.update(range(a, b + 1))

    def text(self, indices, first_label=None):
        parts = [self.b(n) for n in indices]
        if first_label and parts:
            parts[0] = strip_if(parts[0], first_label)
        return '\n\n'.join(x for x in parts if x)

    def assert_covered(self):
        missing = sorted(set(range(1, len(self.blocks) + 1)) - self.used)
        assert not missing, (self.name, 'uncovered blocks', missing)


def make_row(level, label, price, pool, trees, traits, special, text=None,
             attributes=None, branch=None):
    row = {
        'level': level,
        'label': label,
        'price': price,
        'pool': None if pool in (None, '無', '') else pool,
        'trees': [] if trees in (None, '無', '') else ([trees] if isinstance(trees, str) else trees),
        'traits': traits,
        'special': None if special in (None, '無', '') else special,
        'text': text,
    }
    if attributes is not None:
        row['attributes'] = attributes
    if branch is not None:
        row['branch'] = branch
    return row


def infer_level(label, price):
    m = re.match(r'^\s*(AA|SSS|SS|S|A|B|C|D)(?=\s|級|[：:]|$)', label or '')
    if m:
        return m.group(1)
    if price:
        m = re.match(r'^\s*(AA|SSS|SS|S|A|B|C|D)\+', price)
        if m:
            return m.group(1)
    return None


def parse_meta(pg, head, end, traits_raw_idx=None, spec=None):
    """掃描等級內欄位，回傳 metadata 與已用 block。"""
    out = {'price': None, 'attributes': None, 'pool': None, 'trees': None,
           'traits_raw': None, 'special': None, 'desc': [], 'prerequisite': None}
    used = set()
    desc_active = False
    for i in range(head + 1, end + 1):
        s = pg.b(i)
        if starts(s, '價格'):
            out['price'] = strip_if(s, '價格')
            used.add(i)
            desc_active = False
        elif starts(s, '屬性'):
            out['attributes'] = strip_if(s, '屬性')
            used.add(i)
            desc_active = False
        elif starts(s, '能量池'):
            out['pool'] = strip_if(s, '能量池')
            used.add(i)
            desc_active = False
        elif starts(s, '能量') and not starts(s, '能量池'):
            out['pool'] = strip_if(s, '能量')
            used.add(i)
            desc_active = False
        elif starts(s, '技能樹'):
            out['trees'] = strip_if(s, '技能樹')
            used.add(i)
            desc_active = False
        elif starts(s, '特性'):
            body = strip_if(s, '特性')
            if is_pseudo_special(body):
                out['special'] = body
            else:
                out['traits_raw'] = body
                traits_raw_idx = i
            used.add(i)
            desc_active = False
        elif starts(s, '特殊'):
            out['special'] = strip_if(s, '特殊')
            used.add(i)
            desc_active = False
        elif starts(s, '前提') or starts(s, '使用前提'):
            out['prerequisite'] = strip_if(s, '前提') if starts(s, '前提') else strip_if(s, '使用前提')
            used.add(i)
            desc_active = False
        elif starts(s, '描述') or starts(s, '總描述'):
            body = strip_if(s, '描述') if starts(s, '描述') else strip_if(s, '總描述')
            out['desc'] = [body]
            used.add(i)
            desc_active = True
        else:
            if desc_active:
                out['desc'].append(s)
                used.add(i)
            # 非欄位文字（例如跨 level 的散文小標）留待其他 section 處理。
    return out, used


def build_features_and_level(pg, spec, level_id):
    head = spec['head']
    end = spec['end']
    label_idx = spec.get('label_idx', head)
    branch_idx = spec.get('branch_idx')
    trait_block = None
    for i in range(head + 1, end + 1):
        s = pg.b(i)
        if starts(s, '特性'):
            body = strip_if(s, '特性')
            if not is_pseudo_special(body):
                trait_block = i
                break
    traits = spec.get('traits')
    if traits is None:
        if trait_block is None:
            traits = []
        else:
            traits = parse_traits(strip_if(pg.b(trait_block), '特性'))

    alias = spec.get('alias') or {}
    keymap = {}
    for t in traits:
        keys = [simplify(t['name'])] + [simplify(x) for x in alias.get(t['name'], [])]
        for k in keys:
            keymap.setdefault(k, t)

    # 找特性詳述的段首，以及每個段首對應的 trait。
    matched = []  # (idx, trait)
    for i in range(head + 1, end + 1):
        p = heading_prefix(pg.b(i))
        if p is None:
            continue
        t = keymap.get(simplify(p))
        if t is not None:
            matched.append((i, t))
    matched.sort(key=lambda x: x[0])
    # 原文有詳述段、但特性列漏列的額外特性：保留成獨立 feature，報告列明。
    matched_idx = {i for i, _ in matched}
    for ef in spec.get('extra_features', []):
        hi = ef['heading']
        assert hi not in matched_idx, (pg.name, 'extra feature duplicates trait heading', ef)
        t = {'name': ef['name'], 'rank': ef.get('rank', '無'), '_extra': True}
        matched.append((hi, t))
        matched_idx.add(hi)
    matched.sort(key=lambda x: x[0])
    feat_start = matched[0][0] if matched else (end + 1)

    meta, meta_used = parse_meta(pg, head, feat_start - 1, spec=spec)
    price = meta['price']
    label = pg.b(label_idx)
    level_id = spec.get('level') or infer_level(label, price)
    assert level_id, (pg.name, label, price)
    for _, t in matched:
        if t.get('_extra'):
            pg.extra_feature_keys.add((spec.get('branch'), level_id, t['name']))
    pg.mark(head)
    pg.mark(label_idx)
    if branch_idx:
        pg.mark(branch_idx)
    for i in meta_used:
        pg.mark(i)

    # 特性本體（依 trait 列順序），fallback 是原文沒有獨立詳述段的 trait。
    features = []
    used_spans = []
    for pos, (hi, t) in enumerate(matched):
        span_end = matched[pos + 1][0] - 1 if pos + 1 < len(matched) else end
        parts = [strip_heading(pg.b(hi))]
        parts += [pg.b(k) for k in range(hi + 1, span_end + 1)]
        text = '\n\n'.join(x for x in parts if x)
        if not text.strip():
            text = pg.b(hi)
        feat = {'name': t['name'], 'level': level_id, 'rank': t['rank'], 'text': text}
        if spec.get('branch') is not None:
            feat['branch'] = spec['branch']
        features.append(feat)
        used_spans.append((hi, span_end))
        pg.mark(hi, span_end)

    matched_traits = {id(t) for _, t in matched}
    for t in traits:
        if id(t) in matched_traits:
            continue
        # 原文沒有獨立詳述段：屬性自由分配用屬性句；其餘用 trait 名本身。
        if '屬性自由分配' in t['name'] and meta.get('attributes'):
            txt = meta['attributes']
            reason = 'attributes'
        else:
            txt = t['name']
            reason = 'name'
        pg.fallback_notes.append((level_id, t['name'], reason))
        feat = {'name': t['name'], 'level': level_id, 'rank': t['rank'], 'text': txt}
        if spec.get('branch') is not None:
            feat['branch'] = spec['branch']
        features.append(feat)

    # 保持 trait 列順序（matched 的 features 已依段落順序；fallback 附在後面會打亂，
    # 故此處依 traits 重排）。
    by_key = {(f['name'], f.get('branch')): f for f in features}
    ordered = []
    for t in traits:
        k = (t['name'], spec.get('branch'))
        assert k in by_key, (pg.name, level_id, k)
        ordered.append(by_key[k])
    for _, t in matched:
        if t.get('_extra'):
            k = (t['name'], spec.get('branch'))
            ordered.append(by_key[k])
    features = ordered

    row = make_row(
        level_id, label, price, meta['pool'], meta['trees'], traits,
        meta['special'], '\n\n'.join(meta['desc']) if meta['desc'] else None,
        meta['attributes'], spec.get('branch'),
    )
    if meta.get('prerequisite'):
        row['prerequisite'] = meta['prerequisite']
    return row, features


def build_skills(pg, title, start, end):
    prices = [i for i in range(start, end + 1) if starts(pg.b(i), '價格')]
    assert prices, (pg.name, title)
    items = []
    for n, pidx in enumerate(prices):
        name_idx = pidx - 1
        assert name_idx >= start, (pg.name, title, pidx)
        item_end = (prices[n + 1] - 2) if n + 1 < len(prices) else end
        assert item_end >= pidx, (pg.name, title, pidx)
        name = re.sub(r'[：:]\s*$', '', pg.b(name_idx)).strip()
        price = None
        action = cost = rng = area = target = duration = None
        prereq = None
        text_start = effect_start = None
        for i in range(pidx, item_end + 1):
            s = pg.b(i)
            if starts(s, '價格'):
                price = strip_if(s, '價格')
            elif starts(s, '消耗'):
                cost = strip_if(s, '消耗')
            elif starts(s, '能耗'):
                cost = strip_if(s, '能耗')
            elif starts(s, '動作'):
                action = strip_if(s, '動作')
            elif starts(s, '射程'):
                rng = strip_if(s, '射程')
            elif starts(s, '範圍'):
                area = strip_if(s, '範圍')
            elif starts(s, '目標'):
                target = strip_if(s, '目標')
            elif starts(s, '持續'):
                duration = strip_if(s, '持續')
            elif starts(s, '前提'):
                prereq = strip_if(s, '前提')
            elif starts(s, '描述'):
                text_start = i
            elif re.match(r'^效果\s*[：:，,]', s):
                effect_start = i
        text = None
        if text_start is not None:
            t_end = (effect_start - 1) if effect_start is not None else item_end
            parts = [strip_if(pg.b(text_start), '描述')]
            parts += [pg.b(k) for k in range(text_start + 1, t_end + 1)]
            text = '\n\n'.join(x for x in parts if x) or None
        effect = None
        if effect_start is not None:
            parts = [re.sub(r'^效果\s*[：:，,]\s*', '', pg.b(effect_start))]
            parts += [pg.b(k) for k in range(effect_start + 1, item_end + 1)]
            effect = '\n\n'.join(x for x in parts if x) or None
        item = {
            'name': name,
            'level': infer_level('', price),
            'price': price,
            'branch': title,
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
        }
        items.append(item)
        pg.mark(name_idx)
        pg.mark(pidx, item_end)
    return items


def level_section(rows):
    return {'kind': 'levels', 'title': '主體等級', 'rows': rows}


def feature_section(items):
    return {'kind': 'features', 'title': '特性詳述', 'items': items}


def skills_section(title, items):
    return {'kind': 'skills', 'title': title, 'items': items}


def attachment_section(title, items):
    return {'kind': 'attachments', 'title': title, 'items': items}


def prose_section(title, text):
    return {'kind': 'prose', 'title': title, 'text': text}


def build_page(pg, spec):
    data = {
        'schema': 'uhtrpg-resource/1',
        'id': spec['id'],
        'type': '血統',
        'name': spec['name'],
        'source': SRC + '/' + spec['name'],
        'essence': None,
        'prerequisite': None,
        'oncePrice': None,
        'summary': '',
        'sections': [],
        'notes': [],
    }
    # 標題與本質
    pg.mark(1)
    pg.mark(2)
    data['essence'] = strip_if(pg.b(2), '本質')
    assert data['essence'], pg.name

    if spec.get('prereq'):
        pg.mark(spec['prereq'])
        data['prerequisite'] = strip_if(pg.b(spec['prereq']), '前提')

    if spec.get('summary'):
        a, b = spec['summary']
        parts = [pg.b(i) for i in range(a, b + 1)]
        if starts(parts[0], '總描述'):
            parts[0] = strip_if(parts[0], '總描述')
        else:
            parts[0] = strip_if(parts[0], '描述')
        data['summary'] = '\n\n'.join(parts)
        pg.mark(a, b)

    rows = []
    features = []
    for lvspec in spec['levels']:
        row, feats = build_features_and_level(pg, lvspec, None)
        rows.append(row)
        features.extend(feats)
        if lvspec.get('price_idx'):
            pg.mark(lvspec['price_idx'])
            # 自訂層的價格段在 head 之前，直接補進 row。
            row['price'] = strip_if(pg.b(lvspec['price_idx']), '價格')

    sections = [level_section(rows), feature_section(features)]

    for sk in spec.get('skills', []):
        title = re.sub(r'[：:]\s*$', '', pg.b(sk['title_idx'])).strip()
        items = build_skills(pg, title, sk['start'], sk['end'])
        pg.mark(sk['title_idx'])
        sections.append(skills_section(title, items))

    # attachments: 原文裝備規格
    if spec.get('attachments'):
        att_items = []
        for att in spec['attachments']:
            for i in att.get('mark', []):
                pg.mark(i)
            text = '\n\n'.join(pg.b(i) for i in range(att['blocks'][0], att['blocks'][-1] + 1))
            att_items.append({'name': att['name'], 'relation': att['relation'], 'text': text})
            pg.mark(att['blocks'][0], att['blocks'][-1])
        sections.append(attachment_section(spec['attachments'][0].get('title', '附件'), att_items))

    # prose（依原文順序）
    for pr in spec.get('prose', []):
        if pr.get('title_idx'):
            pg.mark(pr['title_idx'])
        a, b = pr['blocks'][0], pr['blocks'][-1]
        parts = [pg.b(i) for i in range(a, b + 1)]
        if pr.get('strip'):
            parts[0] = strip_if(parts[0], pr['strip'])
        text = '\n\n'.join(x for x in parts if x)
        pg.mark(a, b)
        sections.append(prose_section(pr['title'], text))

    # 不在 <p> 的游離段：原文照收，另立 prose。
    if pg.strays:
        sections.append(prose_section('背景', '\n\n'.join(pg.strays)))

    data['sections'] = sections
    return data


# ---------------------------------------------------------------------------
# 18 檔規格：所有 block 編號皆為 parse_blocks 的非空段序號（1 起算）
# ---------------------------------------------------------------------------

def lv(head, end, **kw):
    d = {'head': head, 'end': end}
    d.update(kw)
    return d


SPECS = [
    {
        'name': '九黎之民', 'id': 'bloodline_九黎之民',
        'prose': [{'title': '背景', 'blocks': [3, 3]}],
        'levels': [
            lv(4, 14), lv(15, 20), lv(21, 27), lv(28, 34), lv(35, 40),
        ],
    },
    {
        'name': '北山府君', 'id': 'bloodline_北山府君',
        'prereq': 3, 'summary': (4, 4),
        'levels': [lv(5, 14), lv(15, 24), lv(25, 36), lv(37, 54)],
    },
    {
        'name': '古典巫師', 'id': 'bloodline_古典巫師',
        'summary': (3, 5),
        'levels': [lv(6, 13), lv(14, 22), lv(23, 30), lv(31, 38)],
    },
    {
        'name': '夜魔', 'id': 'bloodline_夜魔',
        'prereq': 3, 'summary': (4, 4),
        'prose': [{'title': '特殊', 'blocks': [5, 5], 'strip': '特殊'}],
        'levels': [lv(6, 18), lv(19, 27), lv(28, 36), lv(37, 45)],
    },
    {
        'name': '天然道士', 'id': 'bloodline_天然道士',
        'prose': [{'title': '背景', 'blocks': [3, 3]}],
        'levels': [lv(4, 10), lv(11, 16), lv(17, 23), lv(24, 31), lv(32, 51)],
    },
    {
        'name': '崑崙民', 'id': 'bloodline_崑崙民',
        'levels': [lv(3, 12), lv(13, 18), lv(19, 24), lv(25, 31), lv(32, 37)],
    },
    {
        'name': '德瑪西亞之力', 'id': 'bloodline_德瑪西亞之力',
        'prereq': 3, 'summary': (4, 5),
        'levels': [
            lv(6, 14),
            lv(15, 22, traits=[
                {'name': '提升-剛毅', 'rank': '無'},
                {'name': '勇氣', 'rank': '雙特性'},
            ]),
            lv(23, 30), lv(31, 38),
        ],
    },
    {
        'name': '斯巴達', 'id': 'bloodline_斯巴達',
        'levels': [lv(3, 11), lv(12, 18), lv(19, 28), lv(29, 40), lv(41, 50)],
    },
    {
        'name': '永恆之刃', 'id': 'bloodline_永恆之刃',
        'prose': [
            {'title': '背景', 'blocks': [3, 7]},
            {'title': '特殊', 'blocks': [8, 8], 'strip': '特殊'},
        ],
        'levels': [lv(9, 16), lv(17, 24), lv(25, 32), lv(33, 40), lv(41, 51)],
    },
    {
        'name': '沉默術士', 'id': 'bloodline_沉默術士',
        'summary': (3, 5),
        'prose': [{'title': '選開', 'blocks': [20, 20], 'strip': '選開'}],
        'levels': [lv(6, 19), lv(21, 31), lv(32, 40), lv(41, 49)],
        'attachments': [{
            'title': '專屬物品', 'name': '禁評之套', 'relation': '專屬物品',
            'blocks': [52, 57], 'mark': [50, 51],
        }],
    },
    {
        'name': '漢族', 'id': 'bloodline_漢族',
        'prose': [
            {'title': '背景', 'blocks': [3, 5]},
            {'title': '可選規則', 'blocks': [75, 82], 'strip': '可選規則'},
        ],
        'levels': [
            lv(6, 14),
            lv(16, 23, label_idx=15, branch='青龍'), lv(24, 31, label_idx=15, branch='白虎'),
            lv(32, 39, label_idx=15, branch='朱雀'), lv(40, 47, label_idx=15, branch='玄武'),
            lv(49, 53, label_idx=48, branch='青龍'), lv(54, 58, label_idx=48, branch='白虎'),
            lv(59, 63, label_idx=48, branch='朱雀'), lv(64, 68, label_idx=48, branch='玄武'),
            lv(69, 74, extra_features=[
                {'heading': 74, 'name': '血薦・軒轅', 'rank': '無'},
            ]),
        ],
    },
    {
        'name': '灰燼', 'id': 'bloodline_灰燼',
        'summary': (3, 9),
        'levels': [lv(10, 25), lv(26, 32), lv(33, 41), lv(42, 49), lv(50, 66)],
    },
    {
        'name': '白虎星', 'id': 'bloodline_白虎星',
        'prose': [{'title': '背景', 'blocks': [3, 4]}],
        'levels': [lv(5, 11), lv(12, 22), lv(23, 32), lv(33, 42)],
    },
    {
        'name': '統一言語師', 'id': 'bloodline_統一言語師',
        'prose': [
            {'title': '背景', 'blocks': [3, 7]},
            {'title': '根源之力', 'blocks': [39, 44], 'strip': '根源之力'},
            {'title': '統一語言', 'title_idx': 45, 'blocks': [46, 49]},
        ],
        'levels': [lv(8, 15), lv(16, 22), lv(23, 30), lv(31, 38)],
        'skills': [
            {'title_idx': 50, 'start': 51, 'end': 132},
            {'title_idx': 133, 'start': 134, 'end': 231},
            {'title_idx': 232, 'start': 233, 'end': 296},
        ],
    },
    {
        'name': '荒古聖體', 'id': 'bloodline_荒古聖體',
        'summary': (4, 4),
        'prose': [
            {'title': '出自', 'blocks': [3, 3], 'strip': '出自'},
            {'title': '選開', 'blocks': [5, 5], 'strip': '選開'},
            {'title': '注', 'blocks': [50, 51]},
        ],
        'levels': [
            lv(6, 15), lv(16, 24), lv(25, 33), lv(34, 41), lv(42, 49),
            {'head': 53, 'end': 60, 'level': '自訂層', 'price_idx': 52},
        ],
    },
    {
        'name': '血緣獵人', 'id': 'bloodline_血緣獵人',
        'prose': [
            {'title': '背景', 'blocks': [3, 7]},
            {'title': 'B 級分支', 'blocks': [32, 32]},
            {'title': 'A 級引子', 'title_idx': 72, 'blocks': [73, 73]},
        ],
        'levels': [
            lv(8, 21), lv(22, 31),
            lv(34, 42, level='B', label_idx=34, branch_idx=33, branch='處刑人契約：光明'),
            lv(43, 54, level='B', label_idx=43, branch_idx=43, branch='古老獵人'),
            lv(56, 62, level='B', label_idx=56, branch_idx=55, branch='血族契約：腐敗'),
            lv(64, 70, level='B', label_idx=64, branch_idx=63, branch='聖歌團：祕法'),
            lv(71, 77),
        ],
    },
    {
        'name': '靈魂奏者', 'id': 'bloodline_靈魂奏者',
        'prereq': 3, 'summary': (4, 4),
        'levels': [
            lv(5, 12), lv(13, 24), lv(25, 32),
            lv(40, 50, alias={'不滅之音 / 妄言之音': ['不滅之音 / 欺詐之音']}),
        ],
        'attachments': [{
            'title': '洋裙', 'name': '洋裙', 'relation': 'B級湖畔仙女',
            'blocks': [34, 39], 'mark': [33],
        }],
    },
    {
        'name': '風行者', 'id': 'bloodline_風行者',
        'summary': (3, 3),
        'levels': [
            lv(4, 14), lv(15, 23),
            lv(24, 32, alias={'天賦系統': ['等級天賦']}),
            lv(33, 45, alias={'天賦系統': ['等級天賦']}),
        ],
    },
]


def dump_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


BAD_RE = re.compile(
    r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG'
)


def walk_strings(v, path=''):
    if isinstance(v, str):
        yield path, v
    elif isinstance(v, dict):
        for k, x in v.items():
            yield from walk_strings(x, path + '.' + k if path else k)
    elif isinstance(v, list):
        for i, x in enumerate(v):
            yield from walk_strings(x, path + f'[{i}]')


def audit(pg, data):
    # regex 與禁止欄位
    for path, s in walk_strings(data):
        if path in ('id', 'schema', 'source'):
            continue
        m = BAD_RE.search(s)
        assert not m, ('regex hit', data['id'], path, m.group(0), s[:120])
    assert 'ref' not in json.dumps(data, ensure_ascii=False)
    assert data['notes'] == []

    feats = [f for sec in data['sections'] if sec['kind'] == 'features' for f in sec['items']]
    rows = [r for sec in data['sections'] if sec['kind'] == 'levels' for r in sec['rows']]
    fmap = {}
    for f in feats:
        assert f['text'].strip(), ('empty feature', data['id'], f)
        k = (f.get('branch') or None, f['level'], f['name'])
        assert k not in fmap, ('duplicate feature', data['id'], k)
        fmap[k] = f

    seen = set()
    for r in rows:
        for t in r['traits']:
            k = (r.get('branch') or None, r['level'], t['name'])
            assert k in fmap, ('orphan trait', data['id'], k)
            assert fmap[k]['rank'] == t['rank'], ('rank mismatch', data['id'], k)
            seen.add(k)
    extra = set(fmap) - seen
    # 原文特性列漏列、但確有獨立詳述段的特性（已在報告列明）允許保留。
    unexpected = extra - set(pg.extra_feature_keys)
    assert not unexpected, ('orphan feature', data['id'], unexpected)
    pg.assert_covered()


def stats_of(data):
    c = {'levels': 0, 'features': 0, 'skills': 0, 'attachments': 0, 'prose': 0}
    for s in data['sections']:
        c[s['kind']] = c.get(s['kind'], 0) + (len(s['rows']) if s['kind'] == 'levels'
                                               else len(s['items']) if s['kind'] in ('features', 'skills', 'attachments')
                                               else 1)
    return c


def main():
    results = []
    for spec in SPECS:
        pg = Page(spec['name'])
        data = build_page(pg, spec)
        audit(pg, data)
        out = os.path.join(OUT_DIR, data['id'] + '.json')
        dump_json(out, data)
        st = stats_of(data)
        row = {
            'id': data['id'], 'blocks': len(pg.blocks), 'used': len(pg.used),
            **st, 'summary': len(data['summary'] or ''),
            'fallbacks': pg.fallback_notes,
            'extra_features': sorted(pg.extra_feature_keys),
        }
        results.append(row)
        print('built:', data['id'], {k: v for k, v in row.items() if k != 'fallbacks'},
              'fallback=' + str(len(row['fallbacks'])))
    print('TOTAL files:', len(results))


if __name__ == '__main__':
    main()
