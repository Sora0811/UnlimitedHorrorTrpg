# -*- coding: utf-8 -*-
"""GZ5（16 檔）改造 build：原文 blocks 為權威，程式化抽字，不改字。

輸出：data/gaizao/gaizao_<id>.json（id 由 _GAIZAO_BATCHES.md GZ5 名單給定）。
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


def cv(text):
    # parse_blocks 保留 HTML 原始換行；原文段內換行只是排版，合併為單一空格。
    return re.sub(r'[ \t]*[\r\n]+[ \t]*', ' ', text).strip()


def norm(text):
    return re.sub(r'\s+', '', text)


def strip_label(text, label):
    pat = r'^\s*' + re.escape(label) + r'\s*[：:]\s*'
    out = re.sub(pat, '', text, count=1)
    assert out != text, (label, text[:60])
    return out


def parse_traits(line):
    out = []
    for part in line.split('，'):
        part = part.strip()
        if not part:
            continue
        m = re.match(r'^(.+?)\s*（([^（）]+)）\s*$', part)
        if m:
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

    def unused(self):
        return sorted(set(range(1, len(self.raw) + 1)) - self.used)


def split_head_price(raw_text):
    m = re.match(r'^\s*(.+?)\s+([DCBAS]\+[0-9]+)\s*$', raw_text)
    assert m, raw_text
    return m.group(1).strip(), m.group(2).strip()


def head_label(text):
    # 原文等級標題（保留原字；S：LV5-超能力 → LV5-超能力）
    text = text.strip()
    if text.startswith('S：'):
        text = text[2:].strip()
    return text.rstrip('：').strip()


def parse_level_head(doc, n):
    return head_label(doc.c(n))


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


def row_from(doc, level, label, *, price=None, price_text=None, attr=None, pool=None,
             pool_label='能量池', trees=None, traits=None, traits_text=None,
             special=None, special_text=None, desc=(), pre=None):
    row = {'level': level, 'label': label}
    if price_text is not None:
        row['price'] = price_text
    elif price:
        row['price'] = strip_label(doc.c(price), '價格').strip()
    else:
        row['price'] = None
    row['pool'] = None
    if pool:
        v = strip_label(doc.c(pool), pool_label).strip()
        row['pool'] = None if v == '無' else v
    row['trees'] = []
    if trees:
        v = strip_label(doc.c(trees), '技能樹').strip()
        row['trees'] = [] if v == '無' else [v]
    if traits is None:
        traits = parse_traits(strip_label(doc.c(traits_text), '特性'))
    row['traits'] = traits
    if special_text is not None:
        row['special'] = special_text
    elif special:
        row['special'] = strip_label(doc.c(special), '特殊')
    else:
        row['special'] = None
    parts = []
    if pre:
        parts.append('前提：' + strip_label(doc.c(pre), '前提'))
    for n in desc:
        t = doc.c(n)
        if t.startswith('描述：'):
            t = strip_label(t, '描述')
        parts.append(t)
    row['text'] = '\n\n'.join(parts) if parts else None
    if attr:
        row['attributes'] = strip_label(doc.c(attr), '屬性')
    return row


def prefix_candidates(name, alt):
    cands = [name]
    if name.startswith('提升-'):
        cands.append(name[3:])
    if alt and name in alt:
        cands.append(alt[name])
    return sorted(set(cands), key=len, reverse=True)


def make_features(doc, level, frm, to, traits, alt=None, cont=None):
    alt = alt or {}
    cont = cont or {}
    by = {}
    cur = None
    for n in range(frm, to + 1):
        t = doc.c(n)
        if n in cont:
            owner = cont[n]
            assert any(tr['name'] == owner for tr in traits), (n, owner)
            by.setdefault(owner, {'parts': []})['parts'].append(t)
            cur = owner
            continue
        matched = None
        for tr in traits:
            for pc in prefix_candidates(tr['name'], alt):
                if t.startswith(pc + '：'):
                    matched = (tr, pc)
                    break
            if matched:
                break
        if matched:
            tr, pc = matched
            assert tr['name'] not in by, ('duplicate feature', tr['name'])
            body = strip_label(t, pc)
            parts = [body] if body else []
            by[tr['name']] = {'parts': parts}
            cur = tr['name']
        else:
            assert cur is not None, ('block before any feature', n, t[:50])
            if t.startswith('特殊：'):
                t = strip_label(t, '特殊')
            by[cur]['parts'].append(t)
    missing = [tr['name'] for tr in traits if tr['name'] not in by]
    assert not missing, ('missing feature bodies', level, missing)
    return [{
        'name': tr['name'],
        'level': level,
        'rank': tr['rank'],
        'text': '\n\n'.join(p for p in by[tr['name']]['parts'] if p),
    } for tr in traits]


def add_levels(doc, data, specs, once=False):
    rows, feats = [], []
    for lv in specs:
        traits = lv.get('traits')
        kw = dict(lv)
        kw.pop('level')
        kw.pop('label')
        if traits is not None:
            kw.pop('traits')
        if 'feat' in kw:
            frm, to = kw.pop('feat')
            alt = kw.pop('alt', None)
            cont = kw.pop('cont', None)
        else:
            frm = to = None
        row = row_from(doc, lv['level'], lv['label'], traits=traits, **kw)
        rows.append(row)
        if frm is not None:
            feats.extend(make_features(doc, lv['level'], frm, to, row['traits'], alt, cont))
    data['sections'].append(levels_sec(rows, once=once))
    if feats:
        data['sections'].append(features_sec(feats))
    return rows, feats


def skill_item(name, level, price, *, branch, prerequisite, text, effect=None, note=None):
    return {
        'name': name, 'level': level, 'price': price, 'branch': branch,
        'prerequisite': prerequisite, 'action': None, 'cost': None, 'dc': None,
        'range': None, 'area': None, 'target': None, 'duration': None,
        'text': text, 'effect': effect, 'note': note, 'produces': None,
    }


def clean_text(parts):
    return '\n\n'.join(p for p in parts if p)


# ==========================================================================
# 變種人系列
# ==========================================================================

def build_shiliang():
    rel = '特異本質改造/變種人系列/矢量操作_一方通行'
    d = Doc(rel, 'gaizao_矢量操作_一方通行', '矢量操作_一方通行')
    data = base(d, essence=strip_label(d.c(2), '本質'),
                prerequisite=strip_label(d.c(3), '前提'),
                summary=strip_label(d.c(4), '描述'))
    d.c(1)  # 原頁標題（name 由批次名單給定）
    req = d.c(5)
    req_title = '特殊要求，全程科學'
    data['sections'].append(prose_sec('特殊要求，全程科學',
                                      strip_label(req, '特殊要求，全程科學')))
    data['sections'].append(prose_sec('特殊', d.c(6)[len('特殊：'):] + '\n\n' + d.c(7)))
    specs = [
        dict(level='D', label='LV1-低能力', price=9, pre=10, attr=11, pool=12, trees=13,
             traits_text=14, special=15, desc=[16], feat=(17, 19)),
        dict(level='C', label='LV2-異能力', price=21, pre=22, attr=23, trees=24,
             traits_text=25, special=26, desc=[27], feat=(28, 31)),
        dict(level='B', label='LV3-強能力', price=33, pre=34, attr=35, trees=36,
             traits_text=37, special=38, desc=[39], feat=(40, 44)),
        dict(level='A', label='LV4-大能力', price=46, pre=47, attr=48, trees=49,
             traits_text=50, special=51, desc=[52], feat=(53, 56)),
        dict(level='S', label='LV5-超能力', price=58, pre=59, attr=60, trees=61,
             traits_text=62, special=63, desc=[64, 65, 66], feat=(67, 71)),
    ]
    for lv, head in zip(specs, (8, 20, 32, 45, 57)):
        assert parse_level_head(d, head) == lv['label'], (d.c(head), lv['label'])
    add_levels(d, data, specs)
    return d, data


def build_shifa():
    rel = '特異本質改造/變種人系列/式發使'
    d = Doc(rel, 'gaizao_式發使', '式發使')
    d.c(1)
    data = base(d, essence=strip_label(d.c(2), '本質'),
                prerequisite=strip_label(d.c(3), '前提'),
                summary=strip_label(d.c(4), '描述') + '\n\n' + d.c(5) + '\n\n' + d.c(6))
    specs = [
        dict(level='D', label=parse_level_head(d, 7), price=8, attr=9, traits_text=10,
             trees=11, special=12, feat=(13, 15)),
        dict(level='C', label=parse_level_head(d, 16), price=17, attr=18, traits_text=20,
             trees=19, special=21, feat=(22, 23)),
        dict(level='B', label=parse_level_head(d, 24), price=25, attr=26, traits_text=28,
             trees=27, special=29, feat=(30, 33)),
        dict(level='A', label=parse_level_head(d, 34), price=35, attr=36, traits_text=38,
             trees=37, special=39, feat=(40, 42)),
    ]
    add_levels(d, data, specs)
    return d, data


def build_gudu():
    rel = '特異本質改造/變種人系列/孤獨王者'
    d = Doc(rel, 'gaizao_孤獨王者', '孤獨王者')
    d.c(1)
    data = base(d, essence=strip_label(d.c(2), '本質'),
                prerequisite=strip_label(d.c(3), '前提'),
                summary=strip_label(d.c(4), '描述'))
    data['sections'].append(prose_sec('血量', strip_label(d.c(5), '血量')))
    specs = [
        dict(level='D', label=parse_level_head(d, 6), price=7, attr=8, pool=9, pool_label='能量',
             trees=10, traits_text=11, special=12, feat=(13, 14)),
        dict(level='C', label=parse_level_head(d, 15), price=16, attr=17, trees=18,
             traits_text=19, special=20, feat=(21, 22)),
        dict(level='B', label=parse_level_head(d, 23), price=24, attr=25, trees=26,
             traits_text=27, special=28, feat=(29, 31)),
        dict(level='A', label=parse_level_head(d, 32), price=33, attr=34, trees=35,
             traits_text=36, special=37, feat=(38, 38)),
        dict(level='S', label=parse_level_head(d, 39), price=40, attr=41, trees=42,
             traits_text=43, special=44, feat=(45, 69)),
    ]
    add_levels(d, data, specs)
    return d, data


def build_nianli():
    rel = '特異本質改造/變種人系列/念力'
    d = Doc(rel, 'gaizao_念力', '念力')
    d.c(1)
    data = base(d, essence=strip_label(d.c(2), '本質'),
                summary=strip_label(d.c(3), '描述') + '\n\n' + d.c(4) + '\n\n' + d.c(5))
    specs = []
    for head, attr, pool, traits, special, frm, to in (
            (6, 7, 8, 9, 10, 11, 13), (14, 15, None, 16, 17, 18, 19),
            (20, 21, None, 22, 23, 24, 25)):
        label, price = split_head_price(d.c(head))
        lv = dict(level=price[0], label=label, price_text=price, attr=attr, traits_text=traits,
                  special=special, feat=(frm, to))
        if pool:
            lv['pool'] = pool
        specs.append(lv)
    add_levels(d, data, specs)
    return d, data


def build_faze():
    rel = '特異本質改造/變種人系列/法則洞察'
    d = Doc(rel, 'gaizao_法則洞察', '法則洞察')
    d.c(1)
    data = base(d, essence=strip_label(d.c(2), '本質'),
                summary=strip_label(d.c(3), '描述') + '\n\n' + d.c(4))
    specs = []
    for head, attr, pool, trees, traits, special, frm, to in (
            (5, 6, 7, 8, 9, 10, 11, 13), (14, 15, None, 16, 17, 18, 19, 21),
            (22, 23, None, 24, 25, 26, 27, 28), (29, 30, None, 31, 32, 33, 34, 35)):
        label, price = split_head_price(d.c(head))
        lv = dict(level=price[0], label=label, price_text=price, attr=attr, trees=trees,
                  traits_text=traits, special=special, feat=(frm, to))
        if pool:
            lv['pool'] = pool
        specs.append(lv)
    add_levels(d, data, specs)
    return d, data


def build_caonengh():
    rel = '特異本質改造/變種人系列/操能使'
    d = Doc(rel, 'gaizao_操能使', '操能使')
    d.c(1)
    summary = strip_label(d.c(3), '描述') + '\n\n' + d.t(4, 5, 6, 7, 8)
    data = base(d, essence=strip_label(d.c(2), '本質'), summary=summary)
    specs = []
    for head, attr, pool, traits, special, desc, frm, to in (
            (9, 10, 11, 12, 13, [14, 15, 16, 17, 18], 19, 22),
            (23, 24, None, 25, 26, [], 27, 35),
            (36, 37, None, 38, 39, [], 40, 48),
            (49, 50, None, 51, 52, [], 53, 61)):
        label, price = split_head_price(d.c(head))
        lv = dict(level=price[0], label=label, price_text=price, attr=attr,
                  traits_text=traits, special=special, desc=desc, feat=(frm, to))
        if pool:
            lv['pool'] = pool
        specs.append(lv)
    add_levels(d, data, specs)
    return d, data


# ==========================================================================
# X戰警系列
# ==========================================================================

def build_huan_ying():
    rel = '特異本質改造/X戰警系列/幻影貓'
    d = Doc(rel, 'gaizao_幻影貓', '幻影貓')
    d.c(1)
    data = base(d, once_price=strip_label(d.c(2), '價格').strip())
    row = row_from(d, '一次性', '一次性改造', price=2, attr=3, traits_text=4,
                   special=5)
    feats = make_features(d, '一次性', 6, 6, row['traits'])
    data['sections'].append(levels_sec([row], once=True))
    data['sections'].append(features_sec(feats))
    return d, data


def build_bingren():
    rel = '特異本質改造/X戰警系列/冰人'
    d = Doc(rel, 'gaizao_冰人', '冰人')
    d.c(1)
    data = base(d)
    specs = [
        dict(level='D', label='D級', price=2, attr=3, pool=4, traits_text=5, special=6, feat=(7, 8)),
        dict(level='C', label='C級', price=9, attr=10, traits_text=11, special=12, feat=(13, 14)),
        dict(level='B', label='B級', price=15, attr=16, traits_text=17, special=18, feat=(19, 20)),
    ]
    add_levels(d, data, specs)
    return d, data


def build_sishi():
    rel = '特異本質改造/X戰警系列/死侍'
    d = Doc(rel, 'gaizao_死侍', '死侍')
    d.c(1)
    data = base(d, once_price=strip_label(d.c(2), '價格').strip())
    row = row_from(d, '一次性', '一次性改造', price=2, attr=3, trees=4, traits_text=5,
                   special=6)
    feats = make_features(d, '一次性', 7, 12, row['traits'],
                          alt={'超級神經病': '超級精神病'})
    data['sections'].append(levels_sec([row], once=True))
    data['sections'].append(features_sec(feats))
    # 韋德裝備包（技能樹）
    d.c(13)
    pack = skill_item(
        '韋德裝備包', 'C', strip_label(d.c(15), '價格').strip(),
        branch='韋德裝備包', prerequisite=strip_label(d.c(14), '前提'),
        text=clean_text([d.c(16), d.c(17)]),
    )
    data['sections'].append({'kind': 'skills', 'title': '韋德裝備包', 'items': [pack]})
    # 裝備規格
    d.c(18)
    k = d.c(19)
    assert k.startswith('本質：') and d.c(27) == '特種手槍'
    weapons = [
        {'name': '冷鋼太刀', 'relation': '韋德裝備包內含裝備', 'text': d.t(19, 20, 21, 22, 23, 24, 25, 26)},
        {'name': '特種手槍', 'relation': '韋德裝備包內含裝備', 'text': d.t(28, 29, 30, 31, 32, 33, 34, 35)},
    ]
    data['sections'].append({'kind': 'attachments', 'title': '裝備規格', 'items': weapons})
    return d, data


def build_jinganglang():
    rel = '特異本質改造/X戰警系列/金剛狼'
    d = Doc(rel, 'gaizao_金剛狼', '金剛狼')
    d.c(1)
    data = base(d)
    specs = [
        dict(level='D', label='D級', price=2, attr=3, pool=4, trees=5, traits_text=6,
             special=7, feat=(8, 11), alt={'野性直覺': '野獸直覺'}),
        dict(level='C', label='C級', price=12, attr=13, trees=14, traits_text=15,
             special=16, feat=(17, 19)),
        dict(level='B', label='B級', price=20, attr=21, trees=22, traits_text=23,
             special=24, feat=(25, 28)),
    ]
    add_levels(d, data, specs)
    assert strip_label(d.c(29), '金剛狼技能樹') == ''
    tree = '金剛狼技能樹'
    d.c(30)
    tiegu = skill_item(
        '金剛狼鐵骨', 'C', strip_label(d.c(32), '價格').strip(), branch=tree,
        prerequisite=strip_label(d.c(31), '前置'),
        text=clean_text([strip_label(d.c(33), '描述'), d.c(34)]),
        effect=d.t(35, 36, 37, 38, 39, 40, 41, 42, 43),
    )
    d.c(44)
    kuangzhan = skill_item(
        '狂戰士之怒', 'C', strip_label(d.c(46), '價格').strip(), branch=tree,
        prerequisite=strip_label(d.c(45), '前置'),
        text=strip_label(d.c(47), '描述'),
        effect=clean_text([strip_label(d.c(48), '效果')]),
    )
    data['sections'].append({'kind': 'skills', 'title': tree, 'items': [tiegu, kuangzhan]})
    return d, data


def build_fengbao():
    rel = '特異本質改造/X戰警系列/風暴'
    d = Doc(rel, 'gaizao_風暴', '風暴')
    d.c(1)
    data = base(d)
    specs = [
        dict(level='D', label='D級', price=2, attr=3, pool=4, traits_text=5, special=6, feat=(7, 8)),
        dict(level='C', label='C級', price=9, attr=10, traits_text=11, special=12, feat=(13, 14)),
        dict(level='B', label='B級', price=15, attr=16, traits_text=17, special=18, feat=(19, 20)),
    ]
    add_levels(d, data, specs)
    return d, data


def build_wanci():
    rel = '特異本質改造/X戰警系列/萬磁王'
    d = Doc(rel, 'gaizao_萬磁王', '萬磁王')
    d.c(1)
    data = base(d)
    specs = [
        dict(level='D', label='D級', price=2, attr=3, pool=4, trees=5, traits_text=6,
             special=7, feat=(8, 9)),
        dict(level='C', label='C級', price=10, attr=11, trees=12, traits_text=13,
             special=14, feat=(15, 17)),
        dict(level='B', label='B級', price=18, attr=19, trees=20, traits_text=21,
             special=22, feat=(23, 25)),
        dict(level='A', label='A級', price=26, attr=27, trees=28, traits_text=29,
             special=30, feat=(31, 34), cont={33: '金屬破壞', 34: '金屬破壞'}),
    ]
    add_levels(d, data, specs)
    return d, data


def build_ganglisshi():
    rel = '特異本質改造/X戰警系列/鋼力士'
    d = Doc(rel, 'gaizao_鋼力士', '鋼力士')
    d.c(1)
    data = base(d, once_price=strip_label(d.c(2), '價格').strip())
    traits_line = d.c(4)
    assert traits_line == '特性：鋼筋鐵骨（三特性）堅定信念 忠誠衛士', traits_line
    traits = [
        {'name': '鋼筋鐵骨', 'rank': '三特性'},
        {'name': '堅定信念', 'rank': '無'},
        {'name': '忠誠衛士', 'rank': '無'},
    ]
    row = row_from(d, '一次性', '一次性改造', price=2, attr=3, traits=traits, special=5)
    feats = make_features(d, '一次性', 6, 8, row['traits'])
    data['sections'].append(levels_sec([row], once=True))
    data['sections'].append(features_sec(feats))
    return d, data


def build_zonggang():
    rel = '特異本質改造/X戰警系列/總綱'
    d = Doc(rel, 'gaizao_X戰警系列_總綱', 'X戰警系列（總綱）')
    summary = d.t(1, 2, 3, 4, 5, 6, 7, 8, 9)
    data = base(d, summary=summary)
    assert d.c(16).startswith('變種人裝備：')
    assert d.c(17).startswith('變種人戰衣：')
    assert d.c(19).startswith('變種人抑制裝置：')
    text_ya = clean_text([strip_label(d.c(10), '變種人（ Mutant ）亞種')] + [d.c(n) for n in range(11, 16)])
    data['sections'].append(prose_sec('變種人（ Mutant ）亞種', text_ya))
    data['sections'].append(prose_sec('變種人裝備', strip_label(d.c(16), '變種人裝備')))
    data['sections'].append(prose_sec('變種人戰衣',
                                      clean_text([strip_label(d.c(17), '變種人戰衣'), d.c(18)])))
    data['sections'].append(prose_sec('變種人抑制裝置', strip_label(d.c(19), '變種人抑制裝置')))
    return d, data


def build_landevi():
    rel = '特異本質改造/X戰警系列/藍魔鬼'
    d = Doc(rel, 'gaizao_藍魔鬼', '藍魔鬼')
    d.c(1)
    data = base(d, summary=d.c(2))
    row_d = row_from(d, 'D', 'D級', price=3, attr=4, pool=5, traits_text=6, special=7)
    feats_d = make_features(d, 'D', 8, 8, row_d['traits'])
    line = d.c(11)
    assert line == '特性：空間滑動（雙特性），由於沒有技能樹，額外獲得2點屬性。', line
    traits_c = [{'name': '空間滑動', 'rank': '雙特性'}]
    row_c = row_from(d, 'C', 'C級', price=9, attr=10, traits=traits_c,
                     special_text='由於沒有技能樹，額外獲得2點屬性。')
    feats_c = make_features(d, 'C', 12, 14, traits_c)
    data['sections'].append(levels_sec([row_d, row_c]))
    data['sections'].append(features_sec(feats_d + feats_c))
    return d, data


def build_kai():
    rel = '特異本質改造/X戰警系列/鎧'
    d = Doc(rel, 'gaizao_鎧', '鎧')
    d.c(1)
    data = base(d)
    specs = [
        dict(level='D', label='D級', price=2, attr=3, pool=4, traits_text=5, special=6, feat=(7, 7)),
        dict(level='C', label='C級', price=8, attr=9, traits_text=10, special=11, feat=(12, 14)),
        dict(level='B', label='B級', price=15, attr=16, traits_text=17, special=18, feat=(19, 21)),
    ]
    add_levels(d, data, specs)
    return d, data


BUILDERS = [
    build_shiliang, build_shifa, build_gudu, build_nianli, build_faze, build_caonengh,
    build_huan_ying, build_bingren, build_sishi, build_jinganglang, build_fengbao,
    build_wanci, build_ganglisshi, build_zonggang, build_landevi, build_kai,
]


# ==========================================================================
# audits
# ==========================================================================

def audit_texts(data):
    out = [('summary', data.get('summary') or '')]
    for s in data['sections']:
        k = s['kind']
        if k == 'levels':
            for r in s['rows']:
                for f in ('text', 'special', 'attributes'):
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
    # 1) traits <-> features 同名同級同 rank
    feats = {}
    for s in data['sections']:
        if s['kind'] == 'features':
            for it in s['items']:
                feats[(it['level'], it['name'])] = it['rank']
    nt = 0
    for s in data['sections']:
        if s['kind'] == 'levels':
            for r in s['rows']:
                for t in r['traits']:
                    nt += 1
                    key = (r['level'], t['name'])
                    if key not in feats:
                        issues.append(('orphan trait', key))
                    elif feats[key] != t['rank']:
                        issues.append(('rank mismatch', key, t['rank'], feats[key]))
    # 2) 玩家文字 regex
    blob = json.dumps(data, ensure_ascii=False)
    for m in BAD_RE.finditer(blob):
        issues.append(('bad regex', m.group(0)))
    # 3) 玩家段落皆為原文 block 子串
    rawn = [norm(cv(b)) for b in doc.raw]
    nseg = 0
    for field, text in audit_texts(data):
        for seg in text.split('\n\n'):
            if not seg.strip():
                continue
            nseg += 1
            if not any(norm(seg) in rb for rb in rawn):
                issues.append(('not substring of source', field, seg[:50]))
    # 4) block 覆蓋
    unused = doc.unused()
    if unused:
        issues.append(('unused blocks', unused))
    return {'traits': nt, 'features': len(feats), 'segments': nseg,
            'blocks': len(doc.raw), 'issues': issues}


def main():
    os.makedirs(OUT, exist_ok=True)
    all_ok = True
    summary_rows = []
    for fn in BUILDERS:
        doc, data = fn()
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
            for it in issues[:12]:
                print('   ', it)
        print('built', doc.id, 'blocks', info['blocks'], 'traits', info['traits'],
              'features', info['features'], 'segments', info['segments'], 'counts', counts)
    print('ALL OK' if all_ok else 'HAS ISSUES')
    return 0 if all_ok else 1


if __name__ == '__main__':
    sys.exit(main())
