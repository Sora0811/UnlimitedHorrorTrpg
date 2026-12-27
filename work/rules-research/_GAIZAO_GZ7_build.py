# -*- coding: utf-8 -*-
"""GAIZAO GZ7（19 檔）builder。

玩家文字一律由原文 blocks（build.rule_digest.parse_blocks）程式化抽取；
只去欄位前綴、CRLF 併單空格，其餘一字不改。
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R  # noqa: E402

SRC = '資源/改造/特異本質改造/'
OUT_DIR = os.path.join(ROOT, 'data', 'gaizao')
FIELD_KEYS = [
    '本質', '作者', '價格', '屬性', '能量池', '技能樹', '特性', '特殊', '描述', '前提', '動作',
    '能耗', '消耗', '靈力DC', '射程', '目標', '範圍', '持續時間', '持續', '效果', '增幅', '研發',
    '升級', '分類', '體積', '武器基本屬性', '武器特殊屬性', '被動效果', '被動', '無雙挑戰',
]
FIELD_KEYS.sort(key=len, reverse=True)


class BuildError(Exception):
    pass


def norm(t):
    t = re.sub(r'[ \t]*\r\n[ \t]*', ' ', t)
    t = re.sub(r'[ \t]*\r[ \t]*', ' ', t)
    return t.strip()


def get_blocks(name, expand=False):
    raw = [norm(t) for _, _, t in R.parse_blocks(SRC + name)]
    if not expand:
        return raw
    out = []
    for t in raw:
        out.extend([x.strip() for x in t.split('\n') if x.strip()])
    return out


def strip_label(text, label):
    pat = r'^\s*' + re.escape(label) + r'\s*[：:]\s*'
    m = re.match(pat, text)
    if not m:
        raise BuildError('label %r not at start: %r' % (label, text[:60]))
    return text[m.end():]


def jn(*parts):
    return '\n\n'.join(p for p in parts if p)


def field_parts(t):
    for k in FIELD_KEYS:
        m = re.match(r'^\s*' + re.escape(k) + r'\s*[：:]', t)
        if m:
            return k, t[m.end():].strip()
    return None, None


def parse_traits(s):
    parts = []
    buf = ''
    quote = False
    for ch in s:
        if ch in '“”':
            quote = not quote
            buf += ch
        elif not quote and ch in '，,、；;':
            if buf.strip():
                parts.append(buf.strip())
            buf = ''
        else:
            buf += ch
    if buf.strip():
        parts.append(buf.strip())
    traits = []
    for raw in parts:
        m = re.match(r'^(.*?)\s*（([^（）]+)）\s*$', raw)
        if m:
            name, rank = m.group(1).strip(), m.group(2).strip()
        else:
            name, rank = raw.strip(), '無'
        if '——' in name and rank == '無':
            pre, name = name.split('——', 1)
            rank = pre.strip()
            name = name.strip()
        traits.append({'name': name, 'rank': rank})
    return traits


def traits_of(b, n):
    return parse_traits(strip_label(b[n - 1], '特性'))


def rank_of(traits, name):
    for t in traits:
        if t['name'] == name:
            return t['rank']
    raise BuildError('no trait ' + name)


def feature(name, level, rank, text, tree=None):
    it = {'name': name, 'level': level, 'rank': rank, 'text': text}
    if tree:
        it['tree'] = tree
    return it


def row(level, label, price, pool, trees, traits, special, text, attributes=None, **extra):
    r = {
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
        r['attributes'] = attributes
    r.update(extra)
    return r


def special_join(blocks):
    vals = []
    for t in blocks:
        v = strip_label(t, '特殊')
        if v and v != '無':
            vals.append(v)
    return '\n\n'.join(vals) if vals else None


def span_text(b, s, e, name=None, alias=None):
    """1-based inclusive block range -> text; strips feature heading prefix on first block."""
    parts = []
    for idx in range(s - 1, e):
        txt = b[idx]
        if idx == s - 1 and name:
            txt = strip_feature_prefix(txt, name, alias)
        if txt:
            parts.append(txt)
    return '\n\n'.join(parts)


def strip_feature_prefix(txt, name, alias=None):
    names = [name] + ([alias] if alias else [])
    for n in names:
        m = re.match(r'^\s*' + re.escape(n) + r'\s*(?:（[^（）]*）)?\s*[：:]\s*', txt)
        if m:
            return txt[m.end():]
    m = re.match(r'^[^：:]*[：:]\s*', txt)
    if m:
        return txt[m.end():]
    return txt


def heading_name(t):
    m = re.match(r'^(.+?)(?:（[^（）]*）)?\s*[：:]', t)
    if not m:
        return None
    return m.group(1).strip()


def extract_features(b, content, traits, aliases, spans):
    if spans:
        out = {}
        for t in traits:
            nm = t['name']
            if nm in spans:
                s, e = spans[nm]
                out[nm] = span_text(b, s, e, nm, aliases.get(nm))
        return out
    name_to_trait = {}
    for t in traits:
        nm = t['name']
        name_to_trait[nm] = nm
        if nm in aliases:
            name_to_trait[aliases[nm]] = nm
    cur = None
    out = {}
    for idx, txt in content:
        nm = heading_name(txt)
        if nm and nm in name_to_trait:
            cur = name_to_trait[nm]
            out[cur] = [strip_feature_prefix(txt, cur, aliases.get(cur))]
        else:
            if cur is None:
                raise BuildError('stray content before feature: %r' % txt[:60])
            out[cur].append(txt)
    return {k: '\n\n'.join(v) for k, v in out.items()}


def parse_level(b, a, e, level, label, *, heading_text=None, rename=None, aliases=None,
                placeholders=None, spans=None, price_override=None, attributes_override=None,
                text_override=None):
    rename = rename or {}
    fields = {}
    content = []
    for idx in range(a, e):
        t = b[idx]
        k, v = field_parts(t)
        if k in ('價格', '屬性', '能量池', '技能樹', '特性', '特殊', '描述'):
            fields.setdefault(k, []).append(v)
        elif k in ('本質', '前提'):
            if k == '前提':
                fields.setdefault('前提', []).append(v)
        else:
            content.append((idx, t))
    price = price_override if price_override is not None else (fields['價格'][0] if '價格' in fields else None)
    attrs = attributes_override if attributes_override is not None else (fields['屬性'][0] if '屬性' in fields else None)
    pool = None
    if '能量池' in fields:
        v = fields['能量池'][0]
        pool = None if v == '無' else v
    trees = []
    if '技能樹' in fields:
        v = fields['技能樹'][0]
        trees = [] if v == '無' else [v]
    traits = []
    for v in fields.get('特性', []):
        for t in parse_traits(v):
            t['name'] = rename.get(t['name'], t['name'])
            traits.append(t)
    sp = [x for x in fields.get('特殊', []) if x and x != '無']
    special = '\n\n'.join(sp) if sp else None
    desc = '\n\n'.join(fields.get('描述', []))
    parts = []
    if heading_text:
        parts.append(heading_text)
    if desc:
        parts.append(desc)
    text = '\n\n'.join(parts) if parts else None
    if text_override is not None:
        text = text_override
    feat_texts = extract_features(b, content, traits, aliases or {}, spans or {})
    feats = []
    for t in traits:
        nm = t['name']
        if nm in feat_texts:
            txt = feat_texts[nm]
        elif nm in (placeholders or {}):
            txt = placeholders[nm]
        else:
            raise BuildError('missing feature %r in level %r' % (nm, label))
        feats.append(feature(nm, level, t['rank'], txt))
    r = row(level, label, price, pool, trees, traits, special, text, attrs)
    if '前提' in fields:
        r['prerequisite'] = '\n\n'.join(fields['前提'])
    return r, feats


def doc(idname, display, essence, prerequisite, once_price, summary, sections):
    return {
        'schema': 'uhtrpg-resource/1',
        'id': idname,
        'type': '改造',
        'name': display,
        'source': SRC + display if idname.split('_', 1)[-1] == display else SRC + idname.split('_', 1)[-1],
        'essence': essence,
        'prerequisite': prerequisite,
        'oncePrice': once_price,
        'summary': summary,
        'sections': sections,
        'notes': [],
    }


def doc_src(idname, display, srcname, essence, prerequisite, once_price, summary, sections):
    return {
        'schema': 'uhtrpg-resource/1',
        'id': idname,
        'type': '改造',
        'name': display,
        'source': SRC + srcname,
        'essence': essence,
        'prerequisite': prerequisite,
        'oncePrice': once_price,
        'summary': summary,
        'sections': sections,
        'notes': [],
    }


GRADE_HEAD = re.compile(r'^([DCBAS]+)\s*級\s*(?:[：:]\s*(.*))?$')
GRADE_HEAD_SP = re.compile(r'^([DCBAS]+)\s*級(?:\s*[：:]\s*|\s+)(.+)$')
GRADE_HEAD_SP2 = re.compile(r'^([DCBAS]+)\s*級\s+(.+)$')


def parse_head(t):
    m = re.match(r'^((?:AA|S|A|B|C|D)+)\s*級\s*(?:[：:]\s*(.*))?$', t)
    if m:
        return m.group(1), m.group(2)
    m = re.match(r'^((?:AA|S|A|B|C|D)+)\s*級\s+(.+)$', t)
    if m:
        return m.group(1), m.group(2)
    return None, None


def infer_level(price):
    if not price:
        return None
    m = re.match(r'^((?:AA|S|A|B|C|D)+)\s*\+', price)
    return m.group(1) if m else None


# ------------------------------------------------------------------ skills

META_KEYS = {'動作': 'action', '能耗': 'cost', '消耗': 'cost', '靈力DC': 'dc', '射程': 'range',
             '範圍': 'area', '目標': 'target', '持續': 'duration', '持續時間': 'duration',
             '前提': 'prerequisite'}
EFFECT_LABELS = ['增幅', '研發', '升級', '特殊', '被動效果', '被動', '無雙挑戰', '分類',
                 '武器基本屬性', '武器特殊屬性', '本質']


def parse_skill_segment(b, h, e, branch, *, default_price=None, default_level=None):
    name = b[h].strip()
    meta = {}
    desc = []
    effect = []
    last = None
    price = None
    for idx in range(h + 1, e):
        t = b[idx]
        k, v = field_parts(t)
        if k == '價格':
            price = v
        elif k in META_KEYS:
            meta.setdefault(META_KEYS[k], []).append(v)
            last = 'meta'
        elif k == '描述':
            desc.append(v)
            last = 'desc'
        elif k == '效果':
            effect.append(v)
            last = 'effect'
        elif k in EFFECT_LABELS:
            effect.append((k + '：' + v) if v else (k + '：'))
            last = 'effect'
        else:
            if last == 'desc':
                desc.append(t)
            else:
                effect.append(t)
                last = 'effect'
    if price is None:
        price = default_price
    lv = infer_level(price) or default_level
    it = {
        'name': name,
        'level': lv,
        'price': price,
        'branch': branch,
        'prerequisite': '\n\n'.join(meta['prerequisite']) if 'prerequisite' in meta else None,
        'action': '\n\n'.join(meta['action']) if 'action' in meta else None,
        'cost': '\n\n'.join(meta['cost']) if 'cost' in meta else None,
        'dc': '\n\n'.join(meta['dc']) if 'dc' in meta else None,
        'range': '\n\n'.join(meta['range']) if 'range' in meta else None,
        'area': '\n\n'.join(meta['area']) if 'area' in meta else None,
        'target': '\n\n'.join(meta['target']) if 'target' in meta else None,
        'duration': '\n\n'.join(meta['duration']) if 'duration' in meta else None,
        'text': '\n\n'.join(desc) if desc else None,
        'effect': '\n\n'.join(effect) if effect else None,
        'note': None,
    }
    return it


def find_heads_price(b, s, e):
    heads = []
    for i in range(s, e):
        if field_parts(b[i])[0] is not None:
            continue
        j = i + 1
        ok = False
        steps = 0
        while j < e and steps < 4:
            k, _ = field_parts(b[j])
            if k == '價格':
                ok = True
                break
            if k in ('本質', '前提'):
                j += 1
                steps += 1
                continue
            break
        if ok:
            heads.append(i)
    return heads


def find_heads_action(b, s, e):
    heads = []
    for i in range(s, e - 1):
        if field_parts(b[i])[0] is not None:
            continue
        k, _ = field_parts(b[i + 1])
        if k == '動作':
            heads.append(i)
    return heads


def skills_from_heads(b, s, e, heads, branch, **kw):
    items = []
    for n, h in enumerate(heads):
        nxt = heads[n + 1] if n + 1 < len(heads) else e
        items.append(parse_skill_segment(b, h, nxt, branch, **kw))
    return items


# ================================================================== builders


def build_jishengshou():
    b = get_blocks('寄生獸')
    assert len(b) == 33
    tr = traits_of(b, 7)
    feats = [
        feature('寄生獸之卵', '一次性', rank_of(tr, '寄生獸之卵'), span_text(b, 9, 11, '寄生獸之卵')),
        feature('生理強化', '一次性', rank_of(tr, '生理強化'), span_text(b, 12, 15, '生理強化')),
        feature('人格', '一次性', rank_of(tr, '人格'), span_text(b, 16, 20)),
        feature('武器化', '一次性', rank_of(tr, '武器化'), span_text(b, 21, 25, '武器化')),
        feature('身體同化', '一次性', rank_of(tr, '身體同化'), span_text(b, 26, 33, '身體同化')),
    ]
    r = row('一次性', '一次性改造', strip_label(b[2], '價格'), None, [], tr,
            special_join([b[5], b[7]]), None)
    return doc_src('gaizao_寄生獸', '寄生獸', '寄生獸', strip_label(b[1], '本質'), None,
                   strip_label(b[2], '價格'), strip_label(b[3], '描述'),
                   [{'kind': 'levels', 'title': '一次性', 'rows': [r]},
                    {'kind': 'features', 'title': '特性詳述', 'items': feats}])


def build_yixing():
    b = get_blocks('異形')
    assert len(b) == 44
    heads = []
    i = 3
    while i < len(b):
        if re.match(r'^[DCBAS]+\s*級\s*[：:]', b[i]):
            heads.append(i)
            i += 1
        else:
            i += 1
    rows, feats = [], []
    for n, h in enumerate(heads):
        e = heads[n + 1] if n + 1 < len(heads) else len(b)
        level, epi = parse_head(b[h])
        attrs_override = None
        price_override = None
        a = h + 1
        # A 級：原文「屬性： A+4000」實為價格
        if n == len(heads) - 1:
            for j in range(a, e):
                if b[j].startswith('屬性：'):
                    v = strip_label(b[j], '屬性')
                    if re.match(r'^[DCBAS]+\+', v):
                        price_override = v
                        attrs_override = None
        r, f = parse_level(b, a, e, level, level + ' 級', heading_text=epi,
                           price_override=price_override, attributes_override=attrs_override)
        if price_override:
            r.pop('attributes', None)
        rows.append(r)
        feats += f
    return doc_src('gaizao_異形', '異形', '異形', strip_label(b[1], '本質'), None, None,
                   strip_label(b[2], '描述'),
                   [{'kind': 'levels', 'title': '主體等級', 'rows': rows},
                    {'kind': 'features', 'title': '特性詳述', 'items': feats}])


def build_zuidiaozhiren():
    b = get_blocks('最屌之人')
    assert len(b) == 61
    names = ['葉良辰', '李殺神', '王誅魔', '劉斬仙', '龍傲天', '魔神·趙日天']
    heads = [b.index(n) for n in names]
    rows, feats = [], []
    for n, h in enumerate(heads):
        e = heads[n + 1] if n + 1 < len(heads) else len(b)
        # price block
        price = None
        for j in range(h + 1, e):
            if b[j].startswith('價格：'):
                price = strip_label(b[j], '價格')
                break
        lv = infer_level(price)
        placeholders = {'人類限定': '人類限定', '絕不後退': '絕不後退'} if names[n] == '葉良辰' else None
        r, f = parse_level(b, h + 1, e, lv, names[n], placeholders=placeholders)
        rows.append(r)
        feats += f
    prereq = strip_label(b[3], '前提')
    special_text = strip_label(b[4], '特殊') + '\n\n' + b[5]
    xuankai = strip_label(b[6], '選開')
    return doc_src('gaizao_最屌之人', '最屌之人', '最屌之人', strip_label(b[1], '本質'), prereq, None,
                   strip_label(b[2], '描述'),
                   [{'kind': 'prose', 'title': '特殊', 'text': special_text},
                    {'kind': 'levels', 'title': '主體等級', 'rows': rows},
                    {'kind': 'features', 'title': '特性詳述', 'items': feats},
                    {'kind': 'prose', 'title': '選開', 'text': xuankai}])


def build_zuicaizhiren():
    b = get_blocks('最蔡之人')
    assert len(b) == 42
    heads = [i for i, t in enumerate(b) if re.match(r'^[DCBAS]+\s*級\s*[：:]', t)]
    rows, feats = [], []
    rename = {'“你XX像蔡徐坤”': '“你XX像蔡徐坤！”'}
    for n, h in enumerate(heads):
        e = heads[n + 1] if n + 1 < len(heads) else len(b)
        level, epi = parse_head(b[h])
        r, f = parse_level(b, h + 1, e, level, level + '級', heading_text=epi, rename=rename)
        rows.append(r)
        feats += f
    author = strip_label(b[2], '作者')
    return doc_src('gaizao_最蔡之人', '最蔡之人', '最蔡之人', strip_label(b[1], '本質'), None, None,
                   b[3],
                   [{'kind': 'prose', 'title': '作者', 'text': author},
                    {'kind': 'levels', 'title': '主體等級', 'rows': rows},
                    {'kind': 'features', 'title': '特性詳述', 'items': feats}])


def build_zuisuzhiren():
    b = get_blocks('最蘇之人')
    assert len(b) == 43
    heads = [i for i, t in enumerate(b) if re.match(r'^[DCBAS]+\s*級\s*[：: ]', t)]
    rows, feats = [], []
    for n, h in enumerate(heads):
        e = heads[n + 1] if n + 1 < len(heads) else len(b)
        level, epi = parse_head(b[h])
        r, f = parse_level(b, h + 1, e, level, level + '級', heading_text=epi)
        rows.append(r)
        feats += f
    author = strip_label(b[2], '作者')
    prereq = strip_label(b[4], '前提') + '\n\n' + b[5]
    return doc_src('gaizao_最蘇之人', '最蘇之人', '最蘇之人', strip_label(b[1], '本質'), prereq, None,
                   b[3],
                   [{'kind': 'prose', 'title': '作者', 'text': author},
                    {'kind': 'levels', 'title': '主體等級', 'rows': rows},
                    {'kind': 'features', 'title': '特性詳述', 'items': feats}])


def build_fujiang():
    b = get_blocks('富江')
    assert len(b) == 50
    heads = [i for i, t in enumerate(b) if re.match(r'^[DCBAS]+級$', t)]
    rows, feats = [], []
    rename = {'加值變化': '加值轉換'}
    placeholders = {'黑暗生物': '黑暗生物'}
    for n, h in enumerate(heads):
        e = heads[n + 1] if n + 1 < len(heads) else len(b)
        if n == len(heads) - 1:
            e = b.index('你可以申請將“重生”替換爲“重生複製”。')
        level = b[h][0]
        r, f = parse_level(b, h + 1, e, level, b[h], rename=rename, placeholders=placeholders)
        rows.append(r)
        feats += f
    s = b.index('你可以申請將“重生”替換爲“重生複製”。')
    alt = b[s] + '\n\n' + '\n\n'.join(b[s + 1:])
    return doc_src('gaizao_富江', '富江', '富江', strip_label(b[1], '本質'), None, None,
                   strip_label(b[2], '描述'),
                   [{'kind': 'levels', 'title': '主體等級', 'rows': rows},
                    {'kind': 'features', 'title': '特性詳述', 'items': feats},
                    {'kind': 'prose', 'title': '重生複製', 'text': alt}])


def build_tishenshizhe():
    b = get_blocks('替身使者')
    assert len(b) == 116
    tr = traits_of(b, 6)
    spans = {
        '幽波紋': (9, 11), '隱形惡靈': (12, 12), '構裝生物': (13, 13),
        '生命共享': (14, 14), '成長性': (29, 29), '替身技能': (15, 22), '基本形態': (23, 28),
    }
    feats = [feature(t['name'], '一次性', t['rank'], span_text(b, *spans[t['name']], t['name']))
             for t in tr]
    r = row('一次性', '一次性改造', strip_label(b[2], '價格'), None, [], tr,
            special_join([b[6]]), None, strip_label(b[3], '屬性'))
    table = '\n\n'.join(b[30:86])
    example = '\n\n'.join(b[87:116])
    return doc_src('gaizao_替身使者', '替身使者', '替身使者', strip_label(b[1], '本質'), None,
                   strip_label(b[2], '價格'), strip_label(b[7], '描述'),
                   [{'kind': 'levels', 'title': '一次性', 'rows': [r]},
                    {'kind': 'features', 'title': '特性詳述', 'items': feats},
                    {'kind': 'prose', 'title': '替身進化特性表', 'text': table},
                    {'kind': 'prose', 'title': '示例', 'text': example}])


def build_zhirushi():
    b = get_blocks('植入式主角光環')
    assert len(b) == 44
    heads = [i for i, t in enumerate(b) if re.match(r'^[DCBAS]+\s*級\s*[：:]', t)]
    rows, feats = [], []
    for n, h in enumerate(heads):
        e = heads[n + 1] if n + 1 < len(heads) else len(b)
        level, epi = parse_head(b[h])
        r, f = parse_level(b, h + 1, e, level, level + '級', heading_text=epi)
        rows.append(r)
        feats += f
    return doc_src('gaizao_植入式主角光環', '植入式主角光環', '植入式主角光環',
                   strip_label(b[1], '本質'), None, None, strip_label(b[2], '描述'),
                   [{'kind': 'levels', 'title': '主體等級', 'rows': rows},
                    {'kind': 'features', 'title': '特性詳述', 'items': feats}])


def build_menghua():
    b = get_blocks('萌化')
    assert len(b) == 85
    base_tr = traits_of(b, 8)
    feats = [
        feature('超強社交', '一次性', rank_of(base_tr, '超強社交'), span_text(b, 10, 10, '超強社交')),
        feature('加值轉換', '一次性', rank_of(base_tr, '加值轉換'), span_text(b, 11, 11, '加值轉換')),
    ]
    base_row = row('一次性', '一次性改造', strip_label(b[2], '價格'), None,
                   [strip_label(b[6], '技能樹')], base_tr, strip_label(b[8], '特殊'), None,
                   strip_label(b[4], '屬性'))
    base_text = '\n\n'.join(b[11:14])
    # options: (name, head_block_1based, last_block_1based)
    opts = [
        ('腹黑', 15, 21), ('傲嬌', 22, 28), ('天然呆', 29, 34), ('女僕 / 執事', 35, 41),
        ('雙色瞳', 42, 47), ('強氣', 48, 54), ('弱氣', 55, 61), ('元氣', 62, 68),
        ('黑化', 69, 75), ('三無', 77, 85),
    ]
    rows, ofeats = [], []
    for name, h, last in opts:
        a = h          # 0-based index of first field block (block h+1)
        e = last       # 0-based exclusive end (block last)
        price = None
        for j in range(a, e):
            if b[j].startswith('價格：'):
                price = strip_label(b[j], '價格')
                break
        lv = infer_level(price)
        prereq_text = None
        for j in range(a, e):
            if b[j].startswith('前提：'):
                prereq_text = b[j]
                break
        r, f = parse_level(b, a, e, lv, name,
                           placeholders={'加值類型改變': '加值類型改變'})
        if name == '三無':
            r['label'] = '可選：三無'
        if prereq_text:
            r['text'] = jn(prereq_text, r.get('text'))
            r['prerequisite'] = strip_label(prereq_text, '前提')
        rows.append(r)
        ofeats += f
    return doc_src('gaizao_萌化', '萌化', '萌化', strip_label(b[1], '本質'), None,
                   strip_label(b[2], '價格'), strip_label(b[3], '描述'),
                   [{'kind': 'levels', 'title': '主體等級', 'rows': [base_row]},
                    {'kind': 'features', 'title': '特性詳述', 'items': feats + ofeats},
                    {'kind': 'levels', 'title': '萌化能力', 'rows': rows},
                    {'kind': 'prose', 'title': '萌化能力', 'text': base_text}])


def build_zuzhouzhizi():
    b = get_blocks('詛咒之子')
    assert len(b) == 202
    heads = [i for i, t in enumerate(b) if re.match(r'^[DCBAS]+\s*級\s*[：:]', t)]
    cut = b.index('專屬物品')
    rows, feats = [], []
    lost = strip_label(b[6], '失去瞳術')
    placeholders = {'人類限定': '人類限定', '失去瞳術': lost}
    for n, h in enumerate(heads):
        e = heads[n + 1] if n + 1 < len(heads) else cut
        level, epi = parse_head(b[h])
        r, f = parse_level(b, h + 1, e, level, level + '級', heading_text=epi,
                           placeholders=placeholders)
        rows.append(r)
        feats += f
    attach_text = '\n\n'.join(b[195:202])
    return doc_src('gaizao_詛咒之子', '詛咒之子', '詛咒之子', strip_label(b[1], '本質'),
                   strip_label(b[5], '強化前提'), None,
                   strip_label(b[3], '描述') + '\n\n' + b[4],
                   [{'kind': 'prose', 'title': '作者', 'text': strip_label(b[2], '作者')},
                    {'kind': 'levels', 'title': '主體等級', 'rows': rows},
                    {'kind': 'features', 'title': '特性詳述', 'items': feats},
                    {'kind': 'attachments', 'title': '專屬物品',
                     'items': [{'name': b[194], 'relation': '專屬物品', 'text': attach_text}]}])


def build_huazhiwu():
    b = get_blocks('黑暗獵手改造-花之舞')
    assert len(b) == 12
    tr = traits_of(b, 7)
    order = ['花之舞', '生命湧流', '死亡綻放', '獵手概念']
    spans = {'花之舞': (9, 9), '生命湧流': (10, 10), '死亡綻放': (11, 11), '獵手概念': (12, 12)}
    feats = [feature(n, '一次性', rank_of(tr, n), span_text(b, *spans[n], n)) for n in order]
    r = row('一次性', '一次性改造', strip_label(b[2], '價格'), None, [], tr,
            strip_label(b[7], '特殊'), None, strip_label(b[3], '屬性'))
    return doc_src('gaizao_黑暗獵手改造-花之舞', '黑暗獵手改造-花之舞', '黑暗獵手改造-花之舞',
                   strip_label(b[1], '本質'), None, strip_label(b[2], '價格'), '',
                   [{'kind': 'levels', 'title': '一次性', 'rows': [r]},
                    {'kind': 'features', 'title': '特性詳述', 'items': feats}])


def build_ailishazhigu():
    b = get_blocks('愛莉莎之骨')
    assert len(b) == 50
    names = ['極限患者', '瘟疫行者', '戰爭騎士', '飢餓詩人']
    heads = [b.index(n) for n in names]
    rows, feats = [], []
    for n, h in enumerate(heads):
        e = heads[n + 1] if n + 1 < len(heads) else len(b)
        price = None
        for j in range(h + 1, e):
            if b[j].startswith('價格：'):
                price = strip_label(b[j], '價格')
                break
        lv = infer_level(price)
        r, f = parse_level(b, h + 1, e, lv, names[n])
        rows.append(r)
        feats += f
    return doc_src('gaizao_愛莉莎之骨', '愛莉莎之骨', '愛莉莎之骨', strip_label(b[1], '本質'), None,
                   None, strip_label(b[2], '描述'),
                   [{'kind': 'levels', 'title': '主體等級', 'rows': rows},
                    {'kind': 'features', 'title': '特性詳述', 'items': feats}])


def build_yuanjihua():
    b = get_blocks('源計劃')
    assert len(b) == 170
    tr = traits_of(b, 7)
    feats = [
        feature('鋼鐵身軀', '一次性', rank_of(tr, '鋼鐵身軀'), span_text(b, 16, 16, '鋼鐵身軀')),
        feature('數據裝甲', '一次性', rank_of(tr, '數據裝甲'), span_text(b, 17, 17, '數據裝甲')),
        feature('核心模塊重組', '一次性', rank_of(tr, '核心模塊重組'), span_text(b, 18, 18, '核心模塊重組')),
    ]
    r = row('一次性', '一次性改造', strip_label(b[2], '價格'), None,
            [strip_label(b[5], '技能樹')], tr, strip_label(b[7], '特殊'), None,
            strip_label(b[3], '屬性'))
    summary = strip_label(b[8], '描述') + '\n\n' + '\n\n'.join(b[9:15])
    armor = '\n\n'.join(b[19:38])
    s = b.index('進階模塊：') + 1
    adv_intro = '\n\n'.join(b[s:s + 3])
    adv_h = b.index('再生能量渦流')
    ult_h = b.index('動力系統超限')
    t_h = b.index('終極模塊')
    adv_heads = find_heads_action(b, adv_h, t_h)
    adv = skills_from_heads(b, adv_h, t_h, adv_heads, '進階模塊', default_price='C+1000', default_level='C')
    ult_heads = find_heads_action(b, ult_h, len(b))
    ult = skills_from_heads(b, ult_h, len(b), ult_heads, '終極模塊', default_price='B+2000', default_level='B')
    ult_intro = '\n\n'.join(b[t_h + 1:t_h + 4])
    return doc_src('gaizao_源計劃', '源計劃', '源計劃', strip_label(b[1], '本質'), None,
                   strip_label(b[2], '價格'), summary,
                   [{'kind': 'levels', 'title': '一次性', 'rows': [r]},
                    {'kind': 'features', 'title': '特性詳述', 'items': feats},
                    {'kind': 'skills', 'title': '源計劃技能樹', 'items': adv + ult},
                    {'kind': 'prose', 'title': '數據裝甲基本屬性', 'text': armor},
                    {'kind': 'prose', 'title': '進階模塊', 'text': adv_intro},
                    {'kind': 'prose', 'title': '終極模塊', 'text': ult_intro}])


def build_naoneixianzhi():
    b = get_blocks('腦內限制解除')
    assert len(b) == 21
    tr = traits_of(b, 6)
    order = ['鋼鐵之軀', '以力破巧', '完美防禦', '箭在弦上']
    spans = {'鋼鐵之軀': (16, 18), '以力破巧': (19, 19), '完美防禦': (20, 20), '箭在弦上': (21, 21)}
    feats = [feature(n, '一次性', rank_of(tr, n), span_text(b, *spans[n], n)) for n in order]
    r = row('一次性', '一次性改造', strip_label(b[2], '價格'), None, [], tr,
            strip_label(b[6], '特殊'), None, strip_label(b[3], '屬性'))
    summary = strip_label(b[7], '描述') + '\n\n' + '\n\n'.join(b[8:15])
    return doc_src('gaizao_腦內限制解除', '腦內限制解除', '腦內限制解除', strip_label(b[1], '本質'),
                   None, strip_label(b[2], '價格'), summary,
                   [{'kind': 'levels', 'title': '一次性', 'rows': [r]},
                    {'kind': 'features', 'title': '特性詳述', 'items': feats}])


def build_zhanjijuechang():
    b = get_blocks('戰姬絕唱')
    assert len(b) == 299
    spans_by_level = {
        'D': {'非適格者': (12, 13), '戰姬甲': (14, 21), '可變式武器': (22, 25), '聖遺物': (26, 26),
              '戰場歌姬': (27, 28), '逆神兵裝': (29, 30)},
        'C': {'提升 - 戰姬甲': (37, 39), '提升 - 可變式武器': (40, 43)},
        'B': {'提升 - 戰姬甲': (50, 53), '提升 - 可變式武器': (54, 57)},
        'A': {'提升 - 戰姬甲': (65, 68), '提升 - 可變式武器': (69, 72)},
    }
    aliases_by_level = {'A': {'提升 - 戰姬甲': '戰姬甲'}}
    rename = {'提升 - 可變武器': '提升 - 可變式武器'}
    heads = [b.index(t) for t in ['戰姬絕唱'][0:1]]
    # level heads: blocks 5,31,44,58 (1-based)
    heads = [4, 30, 43, 57]
    rows, feats = [], []
    for n, h in enumerate(heads):
        e = heads[n + 1] if n + 1 < len(heads) else b.index('能量池：')
        price = None
        for j in range(h + 1, e):
            if b[j].startswith('價格：'):
                price = strip_label(b[j], '價格')
                break
        lv = infer_level(price)
        r, f = parse_level(b, h + 1, e, lv, '戰姬絕唱', rename=rename,
                           aliases=aliases_by_level.get(lv), spans=spans_by_level[lv])
        rows.append(r)
        feats += f
    summary = strip_label(b[2], '描述') + '\n\n' + b[3]
    # 能量池 prose
    pool_title_idx = b.index('能量池：')
    item_idx = b.index('特殊購買物品：')
    pool_text = '\n\n'.join(b[pool_title_idx + 1:item_idx])
    # attachment linker
    linker = b.index('linker')
    skill_head = b.index('技能樹：')
    linker_text = '\n\n'.join(b[linker + 1:skill_head])
    # skill tree general rules
    rule2 = b.index('以下所有提到的武器皆是與本改造綁定的武器，非綁定武器不可使用以下招數。')
    g1 = b.index('D 級技能樹：')
    skill_intro = '\n\n'.join(b[rule2:g1])
    groups = [('D 級技能樹', g1), ('C 級技能樹', b.index('C 級技能樹：')),
              ('B 級技能樹', b.index('B 級技能樹：')), ('A 級技能樹', b.index('A 級技能樹：'))]
    skills = []
    for gi, (gname, gh) in enumerate(groups):
        s = gh + 1
        e = groups[gi + 1][1] if gi + 1 < len(groups) else len(b)
        heads2 = find_heads_price(b, s, e)
        lv = gname[0]
        skills += skills_from_heads(b, s, e, heads2, gname, default_level=lv)
    return doc_src('gaizao_戰姬絕唱', '戰姬絕唱', '戰姬絕唱', strip_label(b[1], '本質'), None, None,
                   summary,
                   [{'kind': 'levels', 'title': '主體等級', 'rows': rows},
                    {'kind': 'features', 'title': '特性詳述', 'items': feats},
                    {'kind': 'attachments', 'title': '特殊購買物品',
                     'items': [{'name': 'linker', 'relation': '特殊購買物品', 'text': linker_text}]},
                    {'kind': 'skills', 'title': '技能樹', 'items': skills},
                    {'kind': 'prose', 'title': '能量池', 'text': pool_text},
                    {'kind': 'prose', 'title': '技能樹', 'text': skill_intro}])


def build_jiguanren():
    b = get_blocks('機關人')
    assert len(b) == 11
    tr = traits_of(b, 6)
    order = ['機關之體', '魔抗鋼皮', '冰冷心靈', '加值轉換']
    spans = {'機關之體': (8, 8), '魔抗鋼皮': (9, 9), '冰冷心靈': (10, 10), '加值轉換': (11, 11)}
    feats = [feature(n, '一次性', rank_of(tr, n), span_text(b, *spans[n], n)) for n in order]
    r = row('一次性', '一次性改造', strip_label(b[2], '價格'), None, [], tr,
            strip_label(b[6], '特殊'), None, strip_label(b[3], '屬性'))
    return doc_src('gaizao_機關人', '機關人', '機關人', strip_label(b[1], '本質'), None,
                   strip_label(b[2], '價格'), '',
                   [{'kind': 'levels', 'title': '一次性', 'rows': [r]},
                    {'kind': 'features', 'title': '特性詳述', 'items': feats}])


def build_shuangyi():
    b = get_blocks('雙一', expand=True)
    assert len(b) == 82, len(b)
    # levels: D head idx 3, C idx 13, B idx 22; skills start at idx 31 ("D級：")
    ranges = [('D', 'D級', 3, 13), ('C', 'C級', 13, 22), ('B', 'B級', 22, 31)]
    rows, feats = [], []
    for level, label, h, e in ranges:
        r, f = parse_level(b, h + 1, e, level, label)
        rows.append(r)
        feats += f
    skills = []
    s = 31
    groups = [('D級', s, b.index('C級：')), ('C級', b.index('C級：'), len(b))]
    for gi, (gname, gh, ge) in enumerate(groups):
        st = gh + 1
        en = ge
        hs = find_heads_price(b, st, en)
        skills += skills_from_heads(b, st, en, hs, gname)
    return doc_src('gaizao_雙一', '雙一', '雙一', strip_label(b[1], '本質'), None, None,
                   strip_label(b[2], '描述'),
                   [{'kind': 'levels', 'title': '主體等級', 'rows': rows},
                    {'kind': 'features', 'title': '特性詳述', 'items': feats},
                    {'kind': 'skills', 'title': '技能樹', 'items': skills}])


def build_mohuayigou():
    b = get_blocks('魔化異構')
    assert len(b) == 40
    tr = traits_of(b, 12)
    order = ['化身物品', '活化物體', '自我增益']
    spans = {'化身物品': (14, 17), '活化物體': (18, 18), '自我增益': (19, 25)}
    feats = [feature(n, '一次性', rank_of(tr, n), span_text(b, *spans[n], n)) for n in order]
    r = row('一次性', '一次性改造', strip_label(b[2], '價格'), None, [], tr,
            strip_label(b[12], '特殊'), None, strip_label(b[3], '屬性'))
    prereq = strip_label(b[5], '前提') + '\n\n' + '\n\n'.join(b[6:8])
    summary = strip_label(b[8], '描述') + '\n\n' + '\n\n'.join(b[9:11])
    k1 = b.index('化身掌控（1～2）')
    k2 = b.index('化身強化（1～3）')
    lead = b[k1 - 1]
    p1 = lead + '\n\n' + '\n\n'.join(b[k1 + 1:k2])
    p2 = '\n\n'.join(b[k2 + 1:])
    return doc_src('gaizao_魔化異構', '魔化異構', '魔化異構', strip_label(b[1], '本質'), prereq,
                   strip_label(b[2], '價格'), summary,
                   [{'kind': 'levels', 'title': '一次性', 'rows': [r]},
                    {'kind': 'features', 'title': '特性詳述', 'items': feats},
                    {'kind': 'prose', 'title': '化身掌控（1～2）', 'text': p1},
                    {'kind': 'prose', 'title': '化身強化（1～3）', 'text': p2}])


def build_oneforall():
    b = get_blocks('One·for·All')
    assert len(b) == 81
    summary = strip_label(b[4], '描述') + '\n\n' + b[5] + '\n\n' + b[6]
    prereq = strip_label(b[2], '前提')
    top_special = strip_label(b[7], '特殊') + '\n\n' + b[8] + '\n\n' + b[9]
    tr = traits_of(b, 14)
    feats = [
        feature('英雄意志', 'C', rank_of(tr, '英雄意志'), span_text(b, 17, 17, '英雄意志')),
        feature('傳承的力量', 'C', rank_of(tr, '傳承的力量'), span_text(b, 18, 19, '傳承的力量')),
    ]
    special = top_special + '\n\n' + strip_label(b[14], '特殊')
    r = row('C', 'C級', strip_label(b[3], '價格'), None, [strip_label(b[12], '技能樹')], tr,
            special, strip_label(b[15], '描述'), strip_label(b[11], '屬性'))
    sh = b.index('One・for・All技能樹：')
    hs = find_heads_price(b, sh + 1, len(b))
    skills = skills_from_heads(b, sh + 1, len(b), hs, 'One・for・All技能樹')
    return doc_src('gaizao_One·for·All', 'One·for·All', 'One·for·All', strip_label(b[1], '本質'),
                   prereq, strip_label(b[3], '價格'), summary,
                   [{'kind': 'levels', 'title': '主體等級', 'rows': [r]},
                    {'kind': 'features', 'title': '特性詳述', 'items': feats},
                    {'kind': 'skills', 'title': 'One・for·All技能樹', 'items': skills}])


BUILDERS = [
    build_jishengshou, build_yixing, build_zuidiaozhiren, build_zuicaizhiren, build_zuisuzhiren,
    build_fujiang, build_tishenshizhe, build_zhirushi, build_menghua, build_zuzhouzhizi,
    build_huazhiwu, build_ailishazhigu, build_yuanjihua, build_naoneixianzhi, build_zhanjijuechang,
    build_jiguanren, build_shuangyi, build_mohuayigou, build_oneforall,
]


def dump(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


BAD_RE = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄')


def walk_strings(obj, skip_keys=()):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in skip_keys:
                continue
            yield from walk_strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from walk_strings(v)
    elif isinstance(obj, str):
        yield obj


def covered_line(line, blob):
    line = line.strip()
    if not line:
        return True
    if line in blob:
        return True
    if line[-1] in '：:' and line[:-1].strip() in blob:
        return True
    m = re.match(r'^([^：:]{1,14})[：:]\s*(.*)$', line)
    if m:
        body = m.group(2)
        if body and body in blob:
            return True
        if m.group(1) == '特性':
            ok = True
            for t in parse_traits(body):
                nm = t['name']
                nm = nm.replace('加值變化', '加值轉換')
                nm = nm.replace('提升 - 可變武器', '提升 - 可變式武器')
                nm = nm.replace('“你XX像蔡徐坤”', '“你XX像蔡徐坤！”')
                if nm not in blob:
                    ok = False
            if ok:
                return True
    m = re.match(r'^((?:AA|S|A|B|C|D)+)\s*級\s*(?:[：:]\s*|\s+)(.+)$', line)
    if m and m.group(2) in blob:
        return True
    return False


def audit():
    ok_all = True
    for fn in BUILDERS:
        data = fn()
        did = data['id']
        srcname = data['source'][len(SRC):]
        blocks = [norm(t) for _, _, t in R.parse_blocks(SRC + srcname)]
        blob = '\n'.join(walk_strings(data, skip_keys=('source', 'schema', 'id')))
        # regex
        hits = BAD_RE.findall(blob)
        # orphan
        rows = []
        feats = []
        for s in data['sections']:
            if s['kind'] == 'levels':
                rows += s['rows']
            elif s['kind'] == 'features':
                feats += s['items']
        fkeys = [(f['level'], f['name']) for f in feats]
        orphan_t = []
        for r in rows:
            for t in r['traits']:
                matches = [f for f in feats if f['level'] == r['level'] and f['name'] == t['name']]
                if not matches:
                    orphan_t.append((r['level'], t['name']))
                elif not any(f['rank'] == t['rank'] for f in matches):
                    orphan_t.append((r['level'], t['name'], 'rank', [f['rank'] for f in matches], t['rank']))
        tkeys = set()
        for r in rows:
            for t in r['traits']:
                tkeys.add((r['level'], t['name']))
        orphan_f = [k for k in fkeys if k not in tkeys]
        # coverage
        unc = []
        for bi, t in enumerate(blocks, 1):
            lines = [x.strip() for x in t.split('\n') if x.strip()]
            title_ok = (bi == 1 and (data['name'] in t or t in data['name']))
            if not title_ok and not all(covered_line(x, blob) for x in lines):
                unc.append((bi, t[:70]))
        good = not hits and not orphan_t and not orphan_f and not unc
        ok_all = ok_all and good
        print(('OK  ' if good else 'BAD ') + did,
              'regex=%d orphanT=%d orphanF=%d uncovered=%d' % (len(hits), len(orphan_t), len(orphan_f), len(unc)))
        if hits:
            print('    regex:', hits[:8])
        if orphan_t:
            print('    orphanT:', orphan_t[:8])
        if orphan_f:
            print('    orphanF:', orphan_f[:8])
        if unc:
            for bi, t in unc[:8]:
                print('    uncovered[%d]: %r' % (bi, t))
    print('AUDIT', 'PASS' if ok_all else 'FAIL')


def main():
    if '--audit' in sys.argv:
        audit()
        return
    os.makedirs(OUT_DIR, exist_ok=True)
    for fn in BUILDERS:
        data = fn()
        path = os.path.join(OUT_DIR, data['id'] + '.json')
        dump(path, data)
        cnt = {}
        for s in data['sections']:
            k = s['kind']
            cnt[k] = cnt.get(k, 0) + (len(s.get('rows', s.get('items', []))) if k != 'prose' else 1)
        print('wrote', data['id'], cnt)


if __name__ == '__main__':
    main()
