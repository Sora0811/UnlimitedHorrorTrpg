# -*- coding: utf-8 -*-
"""GZ6（20 檔）改造 build：原文 blocks 為權威，程式化抽字，不改字。

輸出：data/gaizao/gaizao_<id>.json（id 由 _GAIZAO_BATCHES.md GZ6 名單給定）。
同時做：trait<->feature orphan、原文段落子串、玩家文字 regex、block 覆蓋 audit。
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R  # noqa: E402

SRC = '資源/改造/'
OUT = os.path.join(ROOT, 'data', 'gaizao')
BAD_RE = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄')

FIELD_RE = re.compile(r'^\s*(價格|前提|動作|能耗|消耗|射程|範圍|目標|持續|威力值|威力|專業|關鍵字|成分|成份|描述|效果|本質|分類|體積|DC|對抗)\s*[：:]\s*', re.S)


def cv(text):
    # parse_blocks 保留 HTML 原始換行；原文段內換行只是排版，合併為單一空格。
    return re.sub(r'[ \t]*[\r\n]+[ \t]*', ' ', text).strip()


def norm(text):
    return re.sub(r'\s+', '', text)


def strip_label(text, label):
    pat = r'^\s*' + re.escape(label) + r'\s*[：:]\s*'
    out = re.sub(pat, '', text, count=1, flags=re.S)
    assert out != text, (label, text[:60])
    return out


def parse_traits(line):
    out = []
    line = line.strip().rstrip('，、；;')
    # 部分原文特性之間漏了逗號（如「黑暗生物（負特性）血肉溶解（正負特性）」）
    line = re.sub(r'(（[^（）]*特性[^（）]*）)\s*(?=[^，、；;,\s])', r'\1，', line)
    for part in re.split(r'[，、；;,]+', line):
        part = part.strip()
        if not part:
            continue
        m = re.match(r'^提升(?P<rank>[^―]+?)――(?P<name>.+)$', part)
        if m:
            out.append({'name': m.group('name').strip(), 'rank': m.group('rank').strip()})
            continue
        m = re.match(r'^(.+?)\s*[（(]\s*([^（）()]+?)\s*[）)]\s*$', part)
        if m and '特性' in m.group(2):
            out.append({'name': m.group(1).strip(), 'rank': m.group(2).strip()})
        else:
            out.append({'name': part, 'rank': '無'})
    return out


class Doc:
    def __init__(self, rel, id, name):
        self.rel = rel
        self.id = id
        self.name = name
        self.raw = [b[2] for b in R.parse_blocks(SRC + rel)]
        self.used = set()

    def c(self, n):
        self.used.add(n)
        return cv(self.raw[n - 1])

    def t(self, *ns):
        return '\n\n'.join(self.c(n) for n in ns)

    def mark(self, *ns):
        self.used.update(ns)

    def unused(self):
        return sorted(set(range(1, len(self.raw) + 1)) - self.used)


def base(doc, essence=None, prerequisite=None, once_price=None, summary=''):
    return {
        'schema': 'uhtrpg-resource/1',
        'id': doc.id,
        'type': '改造',
        'name': doc.name,
        'source': SRC + doc.rel,
        'essence': essence,
        'prerequisite': prerequisite,
        'oncePrice': once_price,
        'summary': summary,
        'sections': [],
        'notes': [],
    }


def levels_sec(rows, once=False):
    return {'kind': 'levels', 'title': '一次性' if once else '主體等級', 'rows': rows}


def features_sec(items):
    return {'kind': 'features', 'title': '特性詳述', 'items': items}


def prose_sec(title, text):
    return {'kind': 'prose', 'title': title, 'text': text}


def skills_sec(items, title='技能樹'):
    return {'kind': 'skills', 'title': title, 'items': items}


def attachments_sec(items):
    return {'kind': 'attachments', 'title': '專屬裝備', 'items': items}


def val(doc, n, label):
    return strip_label(doc.c(n), label).strip()


def build_row(doc, level, label, *, price=None, attr=None, pool=None, trees=None,
              traits=None, traits_line=None, special=None, desc=None, pre=None,
              branch=None):
    row = {'level': level, 'label': label, 'price': None, 'pool': None, 'trees': [], 'traits': []}
    if branch:
        row['branch'] = branch
    if price is not None:
        ns = price if isinstance(price, (list, tuple)) else [price]
        row['price'] = ' '.join(val(doc, n, '價格') for n in ns)
    if attr is not None:
        ns = attr if isinstance(attr, (list, tuple)) else [attr]
        row['attributes'] = ' '.join(val(doc, n, '屬性') for n in ns)
    if pool is not None:
        v = val(doc, pool, '能量池')
        row['pool'] = None if v == '無' else v
    if trees is not None:
        v = val(doc, trees, '技能樹')
        row['trees'] = [] if v == '無' else [v]
    if traits is None:
        traits = parse_traits(val(doc, traits_line, '特性'))
    row['traits'] = traits
    if special is not None:
        ns = special if isinstance(special, (list, tuple)) else [special]
        row['special'] = '\n\n'.join(val(doc, n, '特殊') for n in ns)
    else:
        row['special'] = None
    parts = []
    if pre is not None:
        parts.append('前提：' + val(doc, pre, '前提'))
    for n in (desc or []):
        t = doc.c(n)
        if t.startswith('描述：') or t.startswith('描述:'):
            t = strip_label(t, '描述')
        parts.append(t)
    row['text'] = '\n\n'.join(parts) if parts else None
    return row


def feature_items(doc, level, frm, to, traits, *, alt=None, extras=None, missing=None,
                  branch=None):
    """依原文區間抽特性。alt: {trait name: [heading names]}；
    extras: [(name, rank)] 不屬 traits 的特性；missing: {trait: text}（原文無獨立描述時的替代字串）。"""
    alt = alt or {}
    extras = extras or []
    missing = missing or {}
    head2key = {}
    rank_by = {}
    order = []
    for tr in traits:
        key = tr['name']
        rank_by[key] = tr['rank']
        order.append(key)
        for h in [key] + list(alt.get(key, [])):
            head2key[h] = key
    for nm, rk in extras:
        if nm not in rank_by:
            rank_by[nm] = rk
            order.append(nm)
        head2key[nm] = nm
    heads = sorted(head2key, key=len, reverse=True)
    pats = [(h, head2key[h], re.compile(r'^\s*' + re.escape(h) + r'\s*[：:]\s*', re.S)) for h in heads]

    parts = {}
    seen = []
    cur = None
    for n in range(frm, to + 1):
        t = doc.c(n)
        matched = None
        for h, key, pat in pats:
            m = pat.match(t)
            if m:
                matched = (key, t[m.end():])
                break
        if matched:
            key, body = matched
            if key in parts:
                if body:
                    parts[key].append(body)
            else:
                parts[key] = [body] if body else []
                seen.append(key)
            cur = key
        else:
            if cur is None:
                raise AssertionError(('block before any feature heading', level, n, t[:60]))
            parts[cur].append(t)
    for tr in traits:
        if tr['name'] not in parts and tr['name'] in missing:
            parts[tr['name']] = [missing[tr['name']]]
            seen.append(tr['name'])
    out = []
    final_order = [k for k in order if k in parts] + [k for k in seen if k not in order]
    for key in final_order:
        body = [x for x in parts.get(key, []) if x]
        if not body and key in missing:
            body = [missing[key]]
        text = '\n\n'.join(body)
        assert text, ('empty feature text', level, key)
        item = {'name': key, 'level': level, 'rank': rank_by.get(key, '無'), 'text': text}
        if branch:
            item['branch'] = branch
        out.append(item)
    for tr in traits:
        assert tr['name'] in [x['name'] for x in out], ('missing feature', level, tr['name'])
    return out


SKILL_FIELDS = {
    '價格': 'price', '前提': 'prerequisite', '動作': 'action', '能耗': 'cost', '消耗': 'cost',
    '射程': 'range', '範圍': 'area', '目標': 'target', '持續': 'duration',
    '威力值': 'power', '威力': 'power', '專業': 'profession', '關鍵字': 'keywords',
    '成分': 'components', '成份': 'components', 'DC': 'dc', '對抗': 'opposed',
}


def new_skill(name, level=None, branch=None):
    return {
        'name': name, 'level': level, 'price': None, 'action': None, 'cost': None,
        'dc': None, 'range': None, 'area': None, 'target': None, 'duration': None,
        'text': None, 'effect': None, 'note': None, 'prerequisite': None,
        'produces': None, 'branch': branch,
    }


def parse_skill(doc, start, end, level=None, branch=None):
    it = new_skill(doc.c(start), level, branch)
    text, effect = [], []
    phase = 'header'
    for j in range(start + 1, end + 1):
        t = doc.c(j)
        m = FIELD_RE.match(t)
        f = m.group(1) if m else None
        if f in SKILL_FIELDS:
            key = SKILL_FIELDS[f]
            if f in ('威力值', '威力', '專業', '關鍵字', '成分', '成份', 'DC', '對抗') or it[key] is None:
                it[key] = t[m.end():].strip()
                continue
        if f == '描述':
            text.append(t[m.end():].strip())
            phase = 'desc'
        elif f == '效果':
            effect.append(t[m.end():].strip())
            phase = 'effect'
        else:
            if phase == 'header':
                text.append(t)
                phase = 'desc'
            elif phase == 'desc':
                if f in ('本質', '分類', '體積') or t[:10].endswith('基本屬性：') or t[:10].endswith('特殊屬性：') \
                        or t.startswith('載具') or t.startswith('器魂屬性') or '屬性：' in t[:8]:
                    text.append(t)
                elif re.match(r'^(增幅|研發|升階|進化|二次研發|特殊|注意|備註|備注|限制|需求|效果|EX|升階效果|研發效果|二次研發效果)', t) \
                        or re.match(r'^[^\s：:]{1,8}[：:]', t) and not t.startswith('這'):
                    effect.append(t)
                    phase = 'effect'
                else:
                    text.append(t)
            else:
                effect.append(t)
    it['text'] = '\n\n'.join(x for x in text if x) or None
    it['effect'] = '\n\n'.join(x for x in effect if x) or None
    return it


ALLOW_META_RE = re.compile(r'^(前提|威力值|威力|專業|關鍵字|動作|成分|成份|消耗|能耗|射程|範圍|目標|持續|DC|對抗)\s*[：:]')


def skill_start_candidate(doc, n, hi):
    t = cv(doc.raw[n - 1])
    if FIELD_RE.match(t):
        return False
    for k in range(1, 7):
        if n + k > hi:
            break
        nt = cv(doc.raw[n + k - 1])
        if re.match(r'^價格\s*[：:]', nt):
            return True
        if not ALLOW_META_RE.match(nt):
            return False
    return False


def add_levels(doc, data, specs, once=False):
    rows, feats = [], []
    for s in specs:
        label = s.get('label') if 'label' in s else doc.c(s['head'])
        row = build_row(doc, s['level'], label, price=s.get('price'), attr=s.get('attr'),
                        pool=s.get('pool'), trees=s.get('trees'), traits=s.get('traits'),
                        traits_line=s.get('traits_line'), special=s.get('special'),
                        desc=s.get('desc'), pre=s.get('pre'), branch=s.get('branch'))
        rows.append(row)
        if 'feat' in s:
            f0, f1 = s['feat']
            feats += feature_items(doc, s['level'], f0, f1, row['traits'], alt=s.get('alt'),
                                   extras=s.get('extras'), missing=s.get('missing'),
                                   branch=s.get('branch'))
    data['sections'].append(levels_sec(rows, once=once))
    if feats:
        data['sections'].append(features_sec(feats))
    return rows, feats


# ==========================================================================
# 1. 乙HiME（一次性＋4 個 GEM 裝備附件）
# ==========================================================================

def build_yihime():
    d = Doc('特異本質改造/乙HiME', 'gaizao_乙HiME', '乙HiME')
    d.c(1)
    data = base(d, essence=val(d, 2, '本質'), prerequisite=val(d, 17, '前提'),
                once_price=val(d, 19, '價格'), summary=val(d, 3, '描述') + '\n\n' + d.t(*range(4, 17)))
    traits = parse_traits(val(d, 22, '特性'))
    row = build_row(d, '一次性', d.c(18), price=19, attr=20, trees=21,
                    traits=traits, special=23)
    feats = feature_items(d, '一次性', 24, 25, traits, alt={'標準GEM活躍之珊瑚': ['標準GEM-活躍之珊瑚']})
    data['sections'].append(levels_sec([row], once=True))
    data['sections'].append(features_sec(feats))
    atts = [
        {'name': '標準GEM-活躍之珊瑚', 'relation': 'GEM（輕裝甲）', 'text': d.t(*range(26, 36))},
        {'name': '標準GEM-聖潔之珍珠', 'relation': 'GEM（輕裝甲）', 'text': d.t(*range(36, 48))},
        {'name': '五柱級GEM-炎綬之紅玉『FIRE STIRRING RUBY』', 'relation': 'GEM（輕裝甲）', 'text': d.t(*range(48, 60))},
        {'name': '風火輪', 'relation': '元素具', 'text': d.t(*range(60, 68))},
    ]
    data['sections'].append(attachments_sec(atts))
    return d, data


# ==========================================================================
# 2. 吐槽能量改造（D–A）
# ==========================================================================

def build_tucao():
    d = Doc('特異本質改造/吐槽能量改造', 'gaizao_吐槽能量改造', '吐槽能量改造')
    d.c(1)
    data = base(d, essence=val(d, 2, '本質'), summary=val(d, 3, '描述'))
    specs = [
        {'level': 'D', 'head': 4, 'price': 5, 'attr': 6, 'traits_line': 7, 'special': 8, 'desc': [9], 'feat': (10, 13)},
        {'level': 'C', 'head': 14, 'price': 15, 'attr': 16, 'traits_line': 17, 'special': 18, 'desc': [19], 'feat': (20, 22)},
        {'level': 'B', 'head': 23, 'price': 24, 'attr': 25, 'traits_line': 26, 'special': 27, 'desc': [28], 'feat': (29, 30)},
        {'level': 'A', 'head': 31, 'price': 32, 'attr': 33, 'traits_line': 34, 'special': 35, 'desc': [36, 37], 'feat': (38, 39)},
    ]
    add_levels(d, data, specs)
    return d, data


# ==========================================================================
# 3. 肉體操縱術（一次性）
# ==========================================================================

def build_routi():
    d = Doc('特異本質改造/肉體操縱術', 'gaizao_肉體操縱術', '肉體操縱術')
    d.c(1)
    data = base(d, essence=val(d, 2, '本質'), once_price=val(d, 3, '價格'), summary='')
    add_levels(d, data, [{'level': '一次性', 'label': '一次性改造', 'price': 3, 'attr': 4,
                          'traits_line': 5, 'special': 6, 'desc': [7], 'feat': (8, 8)}], once=True)
    return d, data


# ==========================================================================
# 4. 克蘇魯化身（D–A，等級名為邪神的門徒/信徒/使徒/化身）
# ==========================================================================

def build_kesulu():
    d = Doc('特異本質改造/克蘇魯化身', 'gaizao_克蘇魯化身', '克蘇魯化身')
    d.c(1)
    data = base(d, essence=val(d, 2, '本質'), summary='')
    specs = [
        {'level': 'D', 'head': 3, 'price': 4, 'attr': 5, 'pool': 6, 'traits_line': 7, 'special': 8, 'feat': (9, 17)},
        {'level': 'C', 'head': 18, 'price': 19, 'attr': 20, 'traits_line': 21, 'special': 22, 'feat': (23, 27)},
        {'level': 'B', 'head': 28, 'price': 29, 'attr': 30, 'traits_line': 31, 'special': 32, 'feat': (33, 37)},
        {'level': 'A', 'head': 38, 'price': 39, 'attr': 40, 'traits_line': 41, 'special': 42, 'feat': (43, 47)},
    ]
    add_levels(d, data, specs)
    return d, data


# ==========================================================================
# 5. 究極生命體（一次性）
# ==========================================================================

def build_jiuji():
    d = Doc('特異本質改造/究極生命體', 'gaizao_究極生命體', '究極生命體')
    d.c(1)
    data = base(d, essence=val(d, 2, '本質'), once_price=val(d, 3, '價格'), summary='')
    add_levels(d, data, [{'level': '一次性', 'label': '一次性改造', 'price': 3, 'attr': 4,
                          'traits_line': 5, 'special': 6, 'desc': [7, 8], 'feat': (9, 13)}], once=True)
    return d, data


# ==========================================================================
# 6. 美食細胞（D/C/B/A）
# ==========================================================================

def build_meishi():
    d = Doc('特異本質改造/美食細胞', 'gaizao_美食細胞', '美食細胞')
    d.c(1)
    data = base(d, essence=val(d, 2, '本質'), summary='')
    specs = [
        {'level': 'D', 'head': 1, 'price': 3, 'attr': 4, 'pool': 5, 'trees': 6, 'traits_line': 7,
         'special': 8, 'desc': [9], 'feat': (10, 15), 'extras': [('美食之人', '無'), ('卡路里槽', '無')]},
        {'level': 'C', 'head': 16, 'price': 17, 'attr': 18, 'trees': 19, 'traits_line': 20,
         'special': 21, 'feat': (22, 24), 'missing': {'屬性自由分配': val(d, 18, '屬性')}},
        {'level': 'B', 'head': 25, 'price': 26, 'attr': 27, 'trees': 28, 'traits_line': 29,
         'special': 30, 'feat': (31, 33), 'missing': {'屬性自由分配': val(d, 27, '屬性')}},
        {'level': 'A', 'head': 34, 'price': 35, 'attr': 36, 'trees': 37, 'traits_line': 38,
         'special': 39, 'feat': (40, 42), 'missing': {'屬性自由分配': val(d, 36, '屬性')}},
    ]
    add_levels(d, data, specs)
    data['sections'].append(prose_sec('卡路里', d.t(*range(43, 48))))
    return d, data


# ==========================================================================
# 7. 毒液改造（D–S）
# ==========================================================================

def build_duye():
    d = Doc('特異本質改造/毒液改造', 'gaizao_毒液改造', '毒液改造')
    d.c(1)
    d.c(5)  # 重複的本質行（不輸出）
    data = base(d, essence=val(d, 2, '本質'), summary=val(d, 3, '描述'))
    specs = [
        {'level': 'D', 'head': 4, 'price': 6, 'attr': 7, 'pool': 8, 'trees': 9, 'traits_line': 10,
         'special': 11, 'feat': (12, 27)},
        {'level': 'C', 'head': 28, 'price': 29, 'attr': 30, 'trees': 31, 'traits_line': 32,
         'special': 33, 'feat': (34, 35)},
        {'level': 'B', 'head': 36, 'price': 37, 'attr': 38, 'traits_line': 39, 'special': 40, 'feat': (41, 42)},
        {'level': 'A', 'head': 43, 'price': 44, 'attr': 45, 'traits_line': 46, 'special': 47, 'feat': (48, 51)},
        {'level': 'S', 'head': 52, 'price': 53, 'attr': 54, 'traits_line': 55, 'special': 56, 'feat': (57, 78)},
    ]
    add_levels(d, data, specs)
    return d, data


# ==========================================================================
# 8. 星脈改造（D–S）
# ==========================================================================

def build_xingmai():
    d = Doc('特異本質改造/星脈改造', 'gaizao_星脈改造', '星脈改造')
    d.c(1)
    d.c(3)  # 作者（不輸出）
    data = base(d, essence=val(d, 2, '本質'), prerequisite=val(d, 5, '前提'), summary=val(d, 4, '描述'))
    specs = [
        {'level': 'D', 'head': 6, 'price': 7, 'attr': 8, 'pool': 9, 'trees': 10, 'traits_line': 11,
         'special': 12, 'desc': [13], 'feat': (14, 17)},
        {'level': 'C', 'head': 18, 'price': 19, 'attr': 20, 'trees': 21, 'traits_line': 22,
         'special': 23, 'desc': [24], 'feat': (25, 28)},
        {'level': 'B', 'head': 29, 'price': 30, 'attr': 31, 'trees': 32, 'traits_line': 33,
         'special': 34, 'desc': [35], 'feat': (36, 39)},
        {'level': 'A', 'head': 40, 'price': 41, 'attr': 42, 'trees': 43, 'traits_line': 44,
         'special': 45, 'desc': [46], 'feat': (47, 50)},
        {'level': 'S', 'head': 51, 'price': 52, 'attr': 53, 'trees': 54, 'traits_line': 55,
         'special': 56, 'desc': [57], 'feat': (58, 61)},
    ]
    add_levels(d, data, specs)
    return d, data


# ==========================================================================
# 9. 奈亞拉拖提普（D–S）
# ==========================================================================

def build_naiya():
    d = Doc('特異本質改造/奈亞拉拖提普', 'gaizao_奈亞拉拖提普', '奈亞拉拖提普')
    d.c(1)
    data = base(d, essence=val(d, 2, '本質'), summary='')
    specs = [
        {'level': 'D', 'head': 3, 'price': 4, 'attr': 5, 'pool': 6, 'trees': 7, 'traits_line': 8,
         'special': 9, 'feat': (10, 17)},
        {'level': 'C', 'head': 18, 'price': 19, 'attr': 20, 'trees': 21, 'traits_line': 22,
         'special': 23, 'feat': (24, 27), 'alt': {'提升 - 伏行的混沌': ['伏行的混沌']}},
        {'level': 'B', 'head': 28, 'price': 29, 'attr': 30, 'trees': 31, 'traits_line': 32,
         'special': 33, 'feat': (34, 37), 'alt': {'提升 - 伏行的混沌': ['升級特性 - 伏行的混沌']}},
        {'level': 'A', 'head': 38, 'price': 39, 'attr': 40, 'trees': 41, 'traits_line': 42,
         'special': 43, 'feat': (44, 48), 'alt': {'提升 - 伏行的混沌': ['升級特性 - 伏行的混沌']}},
        {'level': 'S', 'head': 49, 'price': 50, 'attr': 51, 'trees': 52, 'traits_line': 53,
         'special': 54, 'feat': (55, 63), 'alt': {'提升 - 伏行的混沌': ['伏行的混沌']}},
    ]
    add_levels(d, data, specs)
    return d, data


# ==========================================================================
# 10. 武中無相（一次性）
# ==========================================================================

def build_wuzhong():
    d = Doc('特異本質改造/武中無相', 'gaizao_武中無相', '武中無相')
    d.c(1)
    data = base(d, essence=val(d, 2, '本質'), prerequisite=val(d, 3, '前提'),
                once_price=val(d, 4, '價格'), summary='')
    add_levels(d, data, [{'level': '一次性', 'label': '一次性改造', 'price': 4, 'attr': 5, 'pool': 6,
                          'traits_line': 7, 'special': 8, 'desc': [9], 'feat': (10, 31)}], once=True)
    return d, data


# ==========================================================================
# 11. 食腦祕術（一次性）
# ==========================================================================

def build_shinao():
    d = Doc('特異本質改造/食腦祕術', 'gaizao_食腦祕術', '食腦祕術')
    d.c(1)
    data = base(d, essence=val(d, 2, '本質'), once_price=val(d, 3, '價格'), summary='')
    add_levels(d, data, [{'level': '一次性', 'label': '一次性改造', 'price': 3, 'attr': 4, 'trees': 5,
                          'traits_line': 6, 'special': 7, 'desc': [8, 9, 10], 'feat': (11, 26)}], once=True)
    return d, data


# ==========================================================================
# 12. 病毒性不死者（一次性）
# ==========================================================================

def build_bingdu():
    d = Doc('特異本質改造/病毒性不死者', 'gaizao_病毒性不死者', '病毒性不死者')
    d.c(1)
    data = base(d, essence=val(d, 2, '本質'), once_price=val(d, 3, '價格'), summary='')
    add_levels(d, data, [{'level': '一次性', 'label': '一次性改造', 'price': 3, 'attr': 4,
                          'traits_line': 5, 'special': 6, 'desc': [7], 'feat': (8, 11),
                          'missing': {'黑暗生物': '黑暗生物（負特性）'}}], once=True)
    return d, data


# ==========================================================================
# 13. 馬里奧（D、C 兩級）
# ==========================================================================

def build_maliou():
    d = Doc('特異本質改造/馬里奧', 'gaizao_馬里奧', '馬里奧')
    d.c(1)
    data = base(d, essence=val(d, 2, '本質'), summary='')
    specs = [
        {'level': 'D', 'head': 1, 'price': 3, 'attr': 4, 'pool': 5, 'traits_line': 6,
         'special': 7, 'desc': [8], 'feat': (9, 10), 'alt': {'馬里奧頂磚': ['馬里奧頂轉']}},
        {'level': 'C', 'head': 11, 'price': 12, 'attr': 13, 'traits_line': 14,
         'special': 15, 'feat': (16, 18)},
    ]
    add_levels(d, data, specs)
    return d, data


# ==========================================================================
# 14. 偉大種族（一次性）
# ==========================================================================

def build_weida():
    d = Doc('特異本質改造/偉大種族', 'gaizao_偉大種族', '偉大種族')
    d.c(1)
    data = base(d, essence=val(d, 2, '本質'), once_price=val(d, 3, '價格'), summary='')
    add_levels(d, data, [{'level': '一次性', 'label': d.c(1), 'price': 3, 'attr': 4, 'trees': 5,
                          'traits_line': 6, 'special': 7, 'desc': [8], 'feat': (9, 12)}], once=True)
    return d, data


# ==========================================================================
# 15. 邪神許願機（一次性＋技能樹）
# ==========================================================================

def build_xieshen():
    d = Doc('特異本質改造/邪神許願機', 'gaizao_邪神許願機', '邪神許願機')
    d.c(1)
    data = base(d, essence=val(d, 2, '本質'), once_price=val(d, 3, '價格'), summary=val(d, 4, '描述'))
    traits = parse_traits(val(d, 9, '特性'))
    row = build_row(d, '一次性', '一次性改造', price=3, attr=7, trees=8, traits=traits,
                    special=[5, 6, 10], desc=[11])
    feats = feature_items(d, '一次性', 12, 27, traits,
                          missing={'單屬性突破上限': val(d, 7, '屬性')})
    d.c(28)
    starts = [29, 35, 46, 53, 58, 68, 81]
    ends = [34, 45, 52, 57, 67, 80, 87]
    skills = [parse_skill(d, s, e, level=None, branch='邪神許願機技能樹') for s, e in zip(starts, ends)]
    data['sections'] += [levels_sec([row], once=True), features_sec(feats),
                         skills_sec(skills, '邪神許願機技能樹')]
    return d, data


# ==========================================================================
# 16. 紅馬尾戰士改造（D–A＋技能樹＋專屬物品）
# ==========================================================================

def build_hongmawei():
    d = Doc('特異本質改造/紅馬尾戰士改造', 'gaizao_紅馬尾戰士改造', '紅馬尾戰士改造')
    d.c(1)
    d.c(3)  # 作者
    prereq = val(d, 5, '強化前提')
    data = base(d, essence=val(d, 2, '本質'), prerequisite=prereq, summary=val(d, 4, '描述'))
    specs = [
        {'level': 'D', 'head': 6, 'price': 7, 'attr': 8, 'pool': 9, 'trees': 10, 'traits_line': 11,
         'special': 12, 'desc': [13], 'feat': (14, 32), 'alt': {'空想具現': ['空想具限']}, 'missing': {'人類限定': prereq}},
        {'level': 'C', 'head': 33, 'price': 34, 'attr': 35, 'trees': 36, 'traits_line': 37,
         'special': 38, 'desc': [39], 'feat': (40, 54), 'alt': {'空想具限': ['空想具現']}},
        {'level': 'B', 'head': 55, 'price': 56, 'attr': 57, 'trees': 58, 'traits_line': 59,
         'special': 60, 'desc': [61], 'feat': (62, 77)},
        {'level': 'A', 'head': 78, 'price': 79, 'attr': 80, 'trees': 81, 'traits_line': 82,
         'special': 83, 'desc': [84], 'feat': (85, 100)},
    ]
    add_levels(d, data, specs)
    data['sections'].append(prose_sec(d.c(101), d.t(*range(102, 111))))
    d.c(111)
    starts = [112, 124, 135, 145, 155]
    ends = [123, 134, 144, 154, 163]
    skills = [parse_skill(d, s, e, level='D', branch='D級紅馬尾戰士技能樹') for s, e in zip(starts, ends)]
    d.c(164)
    d.c(165)
    item = new_skill(d.c(165), level=None, branch='專屬物品')
    item['price'] = val(d, 168, '價格')
    item['text'] = d.t(*range(166, 172))
    item['effect'] = d.t(*range(172, 178))
    skills.append(item)
    data['sections'].append(skills_sec(skills, '紅馬尾戰士技能樹／專屬物品'))
    return d, data


# ==========================================================================
# 17. 希望育成計劃（多才能樹）
# ==========================================================================

def build_xiwang():
    d = Doc('特異本質改造/希望育成計劃', 'gaizao_希望育成計劃', '希望育成計劃')
    d.c(1)
    data = base(d, essence=val(d, 2, '本質'), prerequisite=val(d, 3, '前提'),
                summary=val(d, 4, '描述') + '\n\n' + d.c(5))
    data['sections'].append(prose_sec('特殊', strip_label(d.c(6), '特殊') + '\n\n' + d.t(*range(7, 14))))
    tiers = [(14, 'D', 15, 119), (120, 'C', 121, 191), (192, 'B', 193, 322),
             (323, 'A', 324, 357), (358, 'S', 359, 372), (373, 'SS', 374, 382)]
    rows, feats = [], []
    for h, tier, lo, hi in tiers:
        tier_label = d.c(h).rstrip('：:').strip()
        starts = []
        for i in range(lo, hi + 1):
            if i + 1 <= hi and d.raw[i].lstrip().startswith('價格') and \
                    not re.match(r'^(價格|前提|動作|能耗|消耗|射程|範圍|目標|持續|威力值|威力|專業|關鍵字|成分|成份|描述|效果|特性|特殊|屬性|能量池|技能樹)[：:]', d.raw[i - 1]) and \
                    '：' not in d.raw[i - 1] and len(cv(d.raw[i - 1])) < 50:
                if not starts or i - starts[-1] > 1:
                    starts.append(i)
        assert starts, (tier, lo, hi)
        for k, st in enumerate(starts):
            en = (starts[k + 1] - 1) if k + 1 < len(starts) else hi
            name = d.c(st)
            fields = {}
            for n in range(st + 1, en + 1):
                t = d.raw[n - 1]
                m = re.match(r'^(價格|前提|屬性|能量池|技能樹|特性|特殊|描述)[：:]', t)
                if m and m.group(1) not in fields:
                    fields[m.group(1)] = n
            assert '價格' in fields and '特性' in fields, (tier, name)
            traits = parse_traits(val(d, fields['特性'], '特性'))
            desc_blocks = []
            if '描述' in fields:
                for n in range(fields['描述'], en + 1):
                    t = cv(d.raw[n - 1])
                    if t.startswith('描述：'):
                        desc_blocks.append(n)
                    elif any(re.match(r'^' + re.escape(tr['name']) + r'\s*[：:]', t) for tr in traits):
                        break
                    elif any(x.startswith(re.escape(tr['name'])) for tr in traits for x in [t]) and False:
                        break
                    else:
                        desc_blocks.append(n)
            attr_txt = val(d, fields['屬性'], '屬性') if '屬性' in fields else None
            missing = {}
            for tr in traits:
                if tr['name'] not in [x['name'] for x in []]:
                    pass
            row = build_row(d, tier, tier_label,
                            price=fields.get('價格'), attr=fields.get('屬性'), pool=fields.get('能量池'),
                            trees=fields.get('技能樹'), traits=traits,
                            special=[fields['特殊']] if '特殊' in fields else None,
                            desc=desc_blocks, pre=fields.get('前提'), branch=name)
            # feature region: first trait heading to en
            f0 = en + 1
            for n in range(st + 1, en + 1):
                t = cv(d.raw[n - 1])
                if any(re.match(r'^' + re.escape(tr['name']) + r'\s*[：:]', t) for tr in traits):
                    f0 = n
                    break
            if f0 <= en:
                items = feature_items(d, tier, f0, en, traits, branch=name,
                                      missing={tr['name']: attr_txt for tr in traits if attr_txt})
            else:
                items = []
                for tr in traits:
                    items.append({'name': tr['name'], 'level': tier, 'rank': tr['rank'],
                                  'text': attr_txt or name, 'branch': name})
            feats += items
            rows.append(row)
    data['sections'].append(levels_sec(rows))
    data['sections'].append(features_sec(feats))
    return d, data


# ==========================================================================
# 18. 技能製造軟件（D–A＋技能樹）
# ==========================================================================

def build_jineng():
    d = Doc('特異本質改造/技能製造軟件', 'gaizao_技能製造軟件', '技能製造軟件')
    d.c(1)
    data = base(d, essence=val(d, 2, '本質'), prerequisite=val(d, 3, '前提'),
                summary=d.c(4), once_price=None)
    d.c(5)
    data['sections'].append(prose_sec('特殊', val(d, 5, '特殊')))
    specs = [
        {'level': 'D', 'head': 6, 'price': 7, 'attr': 8, 'pool': 9, 'trees': 10, 'traits_line': 11,
         'special': 12, 'desc': [13], 'feat': (14, 19)},
        {'level': 'C', 'head': 20, 'price': 21, 'attr': 22, 'trees': 23, 'traits_line': 24,
         'special': 25, 'desc': [26], 'feat': (27, 32)},
        {'level': 'B', 'head': 33, 'price': 34, 'attr': 35, 'trees': 36, 'traits_line': 37,
         'special': 38, 'desc': [39], 'feat': (40, 61)},
        {'level': 'A', 'label': d.c(63), 'price': 64, 'attr': 65, 'trees': 66,
         'traits_line': 67, 'special': 68, 'feat': (69, 71)},
    ]
    add_levels(d, data, specs)
    d.c(62)
    tree_head = d.c(72)
    data['sections'].append(prose_sec(tree_head.rstrip('：:').strip(), d.c(73)))
    d.mark(178, 190, 224)  # C級：/B級：/A級： 樹內小標
    ranges = [(74, 87, 'D'), (88, 99, 'D'), (100, 111, 'D'), (112, 124, 'D'), (125, 141, 'D'),
              (142, 152, 'D'), (153, 166, 'D'), (167, 177, 'D'), (179, 189, 'C'),
              (191, 204, 'B'), (205, 223, 'B'), (225, 235, 'A')]
    skills = [parse_skill(d, a, b, level=lv, branch='Angel Player技能樹') for a, b, lv in ranges]
    data['sections'].append(skills_sec(skills, 'Angel Player技能樹'))
    return d, data


# ==========================================================================
# 19. 足球機械人GGO（一次性＋裝備＋殺人足球技能樹）
# ==========================================================================

def build_zuqiu():
    d = Doc('特異本質改造/足球機械人GGO', 'gaizao_足球機械人GGO', '足球機械人GGO')
    d.c(1)
    data = base(d, essence=val(d, 2, '本質'), prerequisite=val(d, 3, '前提'),
                once_price=val(d, 5, '價格'), summary=val(d, 4, '總描述'))
    traits = parse_traits(val(d, 8, '特性'))
    row = build_row(d, '一次性', '一次性改造', price=5, attr=6, trees=7, traits=traits,
                    special=9)
    feats = feature_items(d, '一次性', 10, 13, traits, missing={'屬性自由分配': val(d, 6, '屬性')})
    data['sections'] += [levels_sec([row], once=True), features_sec(feats)]
    d.c(14)
    skills = []

    def item(base_name, start, end, price_line, note_line=None, stat_lines=(), desc_lines=(), effect_lines=()):
        d.c(start)
        s = new_skill(base_name, level=None, branch='專屬裝備')
        if price_line is not None:
            t = d.c(price_line)
            m = re.match(r'^\s*價格\s*[：:]\s*(.+?)\s*$', t, re.S)
            if m:
                s['price'] = m.group(1).strip()
            else:
                m2 = re.search(r'支付\s*(.+?)\s*升級', t)
                assert m2, t
                s['price'] = re.sub(r'\s+', '', m2.group(1))
            if note_line is not None:
                s['note'] = t
        if note_line is not None and price_line is None:
            s['note'] = d.c(note_line)
        txt = [d.c(n) for n in stat_lines]
        for n in desc_lines:
            t = d.c(n)
            t = strip_label(t, '描述') if t.startswith('描述：') else t
            txt.append(t)
        s['text'] = '\n\n'.join(txt) if txt else None
        eff = [d.c(n) for n in effect_lines]
        s['effect'] = '\n\n'.join(eff) if eff else None
        return s

    # 足球腰帶
    skills.append(item('足球腰帶', 15, 21, 17, stat_lines=(16, 18), desc_lines=(19,), effect_lines=(20, 21)))
    skills.append(item('足球腰帶', 22, 26, 22, note_line=22, desc_lines=(23,), effect_lines=(24, 25, 26)))
    skills.append(item('足球腰帶', 27, 31, 27, note_line=27, desc_lines=(28,), effect_lines=(29, 30, 31)))
    skills.append(item('足球腰帶', 32, 36, 32, note_line=32, desc_lines=(33,), effect_lines=(34, 35, 36)))
    # 腳力增強鞋
    skills.append(item('腳力增強鞋', 37, 43, 39, stat_lines=(38, 40), desc_lines=(41,), effect_lines=(42, 43)))
    skills.append(item('腳力增強鞋', 44, 47, 44, note_line=44, desc_lines=(45,), effect_lines=(46, 47)))
    skills.append(item('腳力增強鞋', 48, 52, 48, note_line=48, desc_lines=(49,), effect_lines=(50, 51, 52)))
    data['sections'].append(prose_sec(d.c(53), d.t(54, 55, 56)))
    # 技能樹
    cur = None
    heads = {}
    for n in range(57, 333):
        t = d.c(n)
        m = re.match(r'^([DCBAS])\s*級(.+?)技能樹[：:]?\s*$', t)
        if m:
            cur = (m.group(2).strip(), m.group(1))
            heads[n] = cur
            continue
        # skill start
        if skill_start_candidate(d, n, 332):
            # find end
            end = 332
            for m2 in range(n + 1, 333):
                nt = cv(d.raw[m2 - 1])
                if re.match(r'^([DCBAS])\s*級.+?技能樹[：:]?\s*$', nt):
                    end = m2 - 1
                    break
                if skill_start_candidate(d, m2, 332):
                    end = m2 - 1
                    break
            assert cur, n
            skills.append(parse_skill(d, n, end, level=cur[1], branch=cur[0]))
    data['sections'].append(skills_sec(skills, '殺人足球技能樹'))
    return d, data


# ==========================================================================
# 20. 貝薩因都（D–S＋常規技能樹＋類法術域技能樹＋專屬物品＋使徒/生物兵器）
# ==========================================================================

def build_beisai():
    d = Doc('特異本質改造/貝薩因都', 'gaizao_貝薩因都', '貝薩因都')
    d.c(1)
    d.c(2)  # 來源（不輸出）
    d.c(4)  # 作者（不輸出）
    data = base(d, essence=val(d, 3, '本質'), summary=d.t(5, 6))
    data['sections'].append(prose_sec('特殊', val(d, 7, '特殊') + '\n\n' + val(d, 10, '特殊')))
    lost = val(d, 8, '失去瞳術')
    chao = val(d, 9, '超位生命體')
    base_missing = {'失去瞳術': lost, '超位生命體': chao}
    specs = [
        {'level': 'D', 'head': 11, 'price': 12, 'attr': 13, 'pool': 14, 'trees': 15, 'traits_line': 16,
         'special': 17, 'desc': [18], 'feat': (19, 28),
         'missing': dict(base_missing, **{'自由屬性分配': val(d, 13, '屬性')}),
         'alt': {'提升——入侵者細胞': ['入侵者細胞'], '提升——沒有終點的進化': ['沒有終點的進化'],
                 '提升——超位生命體': ['超位生命體']}},
        {'level': 'C', 'head': 29, 'price': 30, 'attr': 31, 'trees': 32, 'traits_line': 33,
         'special': 34, 'desc': [35], 'feat': (36, 43),
         'missing': dict(base_missing, **{'自由屬性分配': val(d, 31, '屬性')}),
         'alt': {'提升——入侵者細胞': ['入侵者細胞'], '提升——沒有終點的進化': ['沒有終點的進化']}},
        {'level': 'B', 'head': 44, 'price': 45, 'attr': 46, 'trees': 47, 'traits_line': 48,
         'special': 49, 'desc': [50], 'feat': (51, 52),
         'missing': dict(base_missing, **{'自由屬性分配': val(d, 46, '屬性')}),
         'alt': {'提升——入侵者細胞': ['入侵者細胞'], '提升——沒有終點的進化': ['沒有終點的進化']}},
        {'level': 'A', 'head': 53, 'price': 54, 'attr': 55, 'trees': 56, 'traits_line': 57,
         'special': 58, 'desc': [59], 'feat': (60, 65),
         'missing': dict(base_missing, **{'自由屬性分配': val(d, 55, '屬性')}),
         'alt': {'提升——入侵者細胞': ['入侵者細胞'], '提升——沒有終點的進化': ['沒有終點的進化'],
                 '提升——超位生命體': ['超位生命體']}},
        {'level': 'S', 'head': 66, 'price': 67, 'attr': 68, 'trees': 69, 'traits_line': 70,
         'special': 71, 'desc': [72], 'feat': (73, 77),
         'missing': dict(base_missing, **{'自由屬性分配': val(d, 68, '屬性')})},
    ]
    rows, feats = add_levels(d, data, specs)
    # S 可選特性
    d.c(78)
    opt1 = new_skill('x')
    opt1 = {'name': '終將歸於沉寂', 'level': 'S', 'rank': '可選特性',
            'text': strip_label(d.c(79), '終將歸於沉寂') + '\n\n' + d.c(80)}
    opt2 = {'name': '愛與寬容', 'level': 'S', 'rank': '可選特性',
            'text': strip_label(d.c(81), '愛與寬容（當ST和PC都同意開啓難覓歸途及終將歸於沉寂特性時，此特性開放）') + '\n\n' + d.t(*range(82, 88))}
    data['sections'][-1]['items'] += [opt1, opt2]
    # 常規技能樹
    data['sections'].append(prose_sec(d.c(88).rstrip('：:').strip(), d.t(89, 90)))
    skills = []
    skills += collect_beisai_tree(d, 91, 661, '貝薩因都常規技能樹',
                                  re.compile(r'^(?:貝薩因都)?([DCBAS])級(?:貝薩因都)?技能樹$'))
    # 類法術域技能樹
    data['sections'].append(prose_sec(d.c(662), d.t(*range(663, 667))))
    skills += collect_beisai_tree(d, 667, 1123, '貝薩因都類法術域能力技能樹',
                                  re.compile(r'^([DCBAS])級貝薩因都(?:類法術域能力)?技能樹$'))
    # 專屬物品
    data['sections'].append(prose_sec(d.c(1124), d.c(1124))) if False else None
    d.c(1124)
    items = [(1125, 1131, 'h2101藥劑', 1127, 'C+1000'),
             (1132, 1144, '星艦瓦爾哈拉', 1133, 'A+8000'),
             (1145, 1171, '黑炎之章', 1146, 'S+12000')]
    for st, en, nm, pn, pv in items:
        d.c(st)
        it = new_skill(nm, level=None, branch='貝薩因都專屬物品')
        it['price'] = pv
        d.c(pn)
        # 保留物品本質/分類等欄位行原文
        lines = []
        for n in range(st + 1, en + 1):
            if n == pn:
                continue
            t = d.c(n)
            lines.append(t)
        it['text'] = '\n\n'.join(lines)
        skills.append(it)
    # 貝薩因都神文
    skills.append(parse_skill(d, 1172, 1177, level=None, branch='貝薩因都神文'))
    # 選開
    data['sections'].append(prose_sec('選開規則', d.t(1178, 1179)))
    # 使徒
    u_starts = [1180, 1198, 1216, 1233, 1249, 1264]
    u_ends = [1197, 1215, 1232, 1248, 1263, 1278]
    for st, en in zip(u_starts, u_ends):
        title = d.c(st)
        m = re.match(r'^(第[一二三四五六]使徒.+?)\s*[（(]\s*([^（）()]+?)\s*[）)]\s*$', title)
        if m:
            it = new_skill(m.group(1).strip(), level=None, branch='使徒')
            it['price'] = m.group(2).strip()
            it['text'] = d.t(*range(st + 1, en + 1))
            skills.append(it)
        else:
            skills.append(parse_skill(d, st, en, level=None, branch='使徒'))
    # 其他生物兵器
    d.c(1279)
    b_starts = [1280, 1308, 1334, 1360, 1387]
    b_ends = [1307, 1333, 1359, 1386, 1415]
    for st, en in zip(b_starts, b_ends):
        skills.append(parse_skill(d, st, en, level=None, branch='其他生物兵器'))
    data['sections'].append(skills_sec(skills, '技能樹／專屬物品／使徒／生物兵器'))
    return d, data


def collect_beisai_tree(d, lo, hi, branch, head_re):
    skills = []
    cur = None
    n = lo
    while n <= hi:
        t = d.c(n)
        m = head_re.match(t)
        if m:
            cur = m.group(1)
            n += 1
            continue
        # skill start?
        if skill_start_candidate(d, n, hi):
            en = hi
            for m2 in range(n + 1, hi + 1):
                nt = cv(d.raw[m2 - 1])
                if head_re.match(nt):
                    en = m2 - 1
                    break
                if skill_start_candidate(d, m2, hi):
                    en = m2 - 1
                    break
            assert cur, ('no level for skill', d.id, n, t[:40])
            skills.append(parse_skill(d, n, en, level=cur, branch=branch))
            n = en + 1
        else:
            n += 1
    return skills


# ==========================================================================
# audits
# ==========================================================================

def audit_texts(data):
    out = [('summary', data.get('summary') or '')]
    for s in data['sections']:
        k = s['kind']
        if k == 'levels':
            for r in s['rows']:
                for f in ('text', 'special', 'attributes', 'label', 'price'):
                    if r.get(f):
                        out.append(('row.' + f, r[f]))
        elif k == 'features':
            for it in s['items']:
                out.append(('feature.text', it.get('text', '')))
        elif k == 'skills':
            for it in s['items']:
                for f in ('text', 'effect', 'note'):
                    if it.get(f):
                        out.append(('skill.' + f, it[f]))
        elif k == 'attachments':
            for it in s['items']:
                out.append(('attachment.text', it.get('text', '')))
        elif k == 'prose':
            out.append(('prose.text', s.get('text', '')))
    return out


def audit(doc, data):
    issues = []
    feats = {}
    for s in data['sections']:
        if s['kind'] == 'features':
            for it in s['items']:
                key = (it.get('branch'), it['level'], it['name'])
                if key in feats:
                    issues.append(('duplicate feature', key))
                feats[key] = it['rank']
    nt = 0
    for s in data['sections']:
        if s['kind'] == 'levels':
            for r in s['rows']:
                for t in r['traits']:
                    nt += 1
                    key = (r.get('branch'), r['level'], t['name'])
                    if key not in feats:
                        issues.append(('orphan trait', key))
                    elif feats[key] != t['rank']:
                        issues.append(('rank mismatch', key, t['rank'], feats[key]))
    blob = json.dumps(data, ensure_ascii=False)
    for m in BAD_RE.finditer(blob):
        issues.append(('bad regex', m.group(0)))
    rawn = [norm(cv(b)) for b in doc.raw]
    nseg = 0
    for field, text in audit_texts(data):
        for seg in text.split('\n\n'):
            if not seg.strip():
                continue
            nseg += 1
            if not any(norm(seg) in rb for rb in rawn):
                issues.append(('not substring of source', field, seg[:60]))
    unused = doc.unused()
    if unused:
        issues.append(('unused blocks', unused))
    return {'traits': nt, 'features': len(feats), 'segments': nseg,
            'blocks': len(doc.raw), 'issues': issues}


BUILDERS = [
    build_yihime, build_tucao, build_routi, build_kesulu, build_xiwang,
    build_jineng, build_jiuji, build_beisai, build_zuqiu, build_xieshen,
    build_naiya, build_wuzhong, build_xingmai, build_duye, build_hongmawei,
    build_meishi, build_shinao, build_bingdu, build_maliou, build_weida,
]


def main(only=None):
    os.makedirs(OUT, exist_ok=True)
    all_ok = True
    summary_rows = []
    for fn in BUILDERS:
        doc, data = fn()
        if only and doc.id not in only:
            continue
        issues = audit(doc, data)['issues']
        path = os.path.join(OUT, doc.id + '.json')
        with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write('\n')
        info = audit(doc, data)
        counts = {s['kind']: len(s.get('rows', s.get('items', [None]))) if s['kind'] in
                  ('levels', 'features', 'skills', 'attachments') else 1 for s in data['sections']}
        summary_rows.append((doc.id, info, counts, len(data['summary']), issues))
        if issues:
            all_ok = False
            print('ISSUES', doc.id)
            for it in issues[:20]:
                print('   ', it)
        print('built', doc.id, 'blocks', info['blocks'], 'traits', info['traits'],
              'features', info['features'], 'segments', info['segments'], 'counts', counts)
    print('ALL OK' if all_ok else 'HAS ISSUES')
    return 0 if all_ok else 1


if __name__ == '__main__':
    sys.exit(main(set(sys.argv[1:]) if len(sys.argv) > 1 else None))
