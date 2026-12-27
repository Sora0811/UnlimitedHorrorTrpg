# -*- coding: utf-8 -*-
"""改造 pilot（無 REG，首批）：不死人、克圖格亞 → data/gaizao/*.json

玩家文字一律取自原文 blocks（build.rule_digest.parse_blocks），
md-v2 僅作互證；欄位文字除指定前綴外一律不重整、不改字。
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


def get_blocks(name):
    return [b[2] for b in R.parse_blocks(SRC + name)]


def strip_prefix(text, prefix):
    assert text.startswith(prefix), (prefix, text)
    return text[len(prefix):]


def price_value(text):
    # 原文為「價格： B+2000」（冒號後有一個空格），只去掉欄位名與其後的填補空白
    return strip_prefix(text, '價格：').lstrip()


def build_busiren():
    b = get_blocks('不死人')
    assert len(b) == 9, len(b)
    assert b[0] == '不死人'
    essence = strip_prefix(b[1], '本質：')
    attr_points = strip_prefix(b[2], '屬性：')
    price = price_value(b[3])
    assert b[4] == '屬性：無'
    traits_line = strip_prefix(b[5], '特性：')
    special = strip_prefix(b[6], '特殊：')
    curse = strip_prefix(b[7], '不死人的詛咒：') + '\n\n' + b[8]
    return {
        'schema': 'uhtrpg-resource/1',
        'id': 'gaizao_不死人',
        'type': '改造',
        'name': '不死人',
        'source': '資源/改造/特異本質改造/不死人',
        'essence': essence,
        'prerequisite': None,
        'oncePrice': price,
        'summary': '',
        'sections': [
            {
                'kind': 'levels',
                'title': '一次性',
                'rows': [
                    {
                        'level': '一次性',
                        'label': '一次性改造',
                        'price': price,
                        'pool': None,
                        'trees': [],
                        'traits': [
                            {'name': '自由屬性分配', 'rank': '無'},
                            {'name': '不死人的詛咒', 'rank': '三特性'},
                        ],
                        'special': special,
                        'text': None,
                        'attributes': attr_points,
                    }
                ],
            },
            {
                'kind': 'features',
                'title': '特性詳述',
                'items': [
                    {
                        'name': '自由屬性分配',
                        'level': '一次性',
                        'rank': '無',
                        'text': attr_points,
                    },
                    {
                        'name': '不死人的詛咒',
                        'level': '一次性',
                        'rank': '三特性',
                        'text': curse,
                    },
                ],
            },
        ],
        'notes': [],
    }, {'traits_line': traits_line, 'second_attr_line': b[4]}


LEVEL_HEAD_RE = re.compile(r'^([DCBAS]) 級：(.+)$')


def parse_traits(traits_line):
    traits = []
    for raw in traits_line.split('，'):
        raw = raw.strip()
        m = re.match(r'^(.+?)\s*（([^（）]+)）$', raw)
        if m:
            traits.append({'name': m.group(1).strip(), 'rank': m.group(2)})
        else:
            traits.append({'name': raw, 'rank': '無'})
    return traits


def build_ketugeya():
    b = get_blocks('克圖格亞')
    assert len(b) == 47, len(b)
    assert b[0] == '克圖格亞'
    essence = strip_prefix(b[1], '本質：')

    levels = []
    i = 2
    while i < len(b):
        m = LEVEL_HEAD_RE.match(b[i])
        assert m, ('expected level head', i, b[i])
        level, epithet = m.group(1), m.group(2)
        row = {
            'level': level,
            'label': level + ' 級',
            'price': None,
            'pool': None,
            'trees': [],
            'traits': [],
            'special': None,
            'text': None,
        }
        desc_parts = []
        in_desc = False
        i += 1
        while i < len(b) and not LEVEL_HEAD_RE.match(b[i]):
            s = b[i]
            is_feature = any(s.startswith(t['name'] + '：') for t in row['traits'])
            if s.startswith('價格：'):
                row['price'] = price_value(s)
                in_desc = False
            elif s.startswith('屬性：'):
                row['attributes'] = strip_prefix(s, '屬性：')
                in_desc = False
            elif s.startswith('能量池：'):
                v = strip_prefix(s, '能量池：')
                row['pool'] = None if v == '無' else v
                in_desc = False
            elif s.startswith('技能樹：'):
                v = strip_prefix(s, '技能樹：')
                row['trees'] = [] if v == '無' else [v]
                in_desc = False
            elif s.startswith('特性：'):
                row['traits'] = parse_traits(strip_prefix(s, '特性：'))
                in_desc = False
            elif s.startswith('特殊：'):
                row['special'] = strip_prefix(s, '特殊：')
                in_desc = False
            elif s.startswith('描述：'):
                desc_parts.append(strip_prefix(s, '描述：'))
                in_desc = True
            elif is_feature:
                # 特性段落由下方 features 區收集，不重複塞進 row.text
                in_desc = False
            elif in_desc:
                # 「描述：」之後的續段（原文多段）
                desc_parts.append(s)
            else:
                # 特性續段等：留給 features，不進 row.text
                assert desc_parts is not None
            i += 1
        for k in ('price', 'attributes', 'special'):
            assert row[k] is not None, (level, k)
        row['text'] = epithet + '\n\n' + '\n\n'.join(desc_parts)
        levels.append(row)

    assert [r['level'] for r in levels] == ['D', 'C', 'B', 'A', 'S']

    # 特性段落：原文「特性名：全文」（多段取到下一欄位／下一級之前）
    features = []
    feature_start = {}
    for idx, s in enumerate(b):
        m = re.match(r'^([^：]{1,20})：', s)
        if not m:
            continue
        nm = m.group(1)
        for row in levels:
            if any(t['name'] == nm for t in row['traits']):
                feature_start[idx] = (row['level'], nm, m.end())
                break
    for idx in sorted(feature_start):
        level, nm, off = feature_start[idx]
        parts = [b[idx][off:]]
        j = idx + 1
        # 續段：不是欄位行、不是特性名行、不是等級標題
        while j < len(b):
            nxt = b[j]
            if LEVEL_HEAD_RE.match(nxt):
                break
            if re.match(r'^(價格|屬性|能量池|技能樹|特性|特殊|描述)：', nxt):
                break
            if re.match(r'^([^：]{1,20})：', nxt):
                break
            parts.append(nxt)
            j += 1
        rank = next(t['rank'] for t in next(r for r in levels if r['level'] == level)['traits'] if t['name'] == nm)
        features.append({
            'name': nm,
            'level': level,
            'rank': rank,
            'text': '\n\n'.join(parts),
        })

    # 每個 trait 都要有同名同級 feature（依 trait 順序輸出）
    by_key = {(f['level'], f['name']): f for f in features}
    ordered = []
    for row in levels:
        for t in row['traits']:
            key = (row['level'], t['name'])
            assert key in by_key, ('orphan trait', key)
            ordered.append(by_key[key])
    assert len(ordered) == len(features) == 10, (len(ordered), len(features))

    return {
        'schema': 'uhtrpg-resource/1',
        'id': 'gaizao_克圖格亞',
        'type': '改造',
        'name': '克圖格亞',
        'source': '資源/改造/特異本質改造/克圖格亞',
        'essence': essence,
        'prerequisite': None,
        'oncePrice': None,
        'summary': '',
        'sections': [
            {'kind': 'levels', 'title': '主體等級', 'rows': levels},
            {'kind': 'features', 'title': '特性詳述', 'items': ordered},
        ],
        'notes': [],
    }, {}


def dump(path, data):
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for name, fn in (('不死人', build_busiren), ('克圖格亞', build_ketugeya)):
        data, extra = fn()
        path = os.path.join(OUT_DIR, 'gaizao_' + name + '.json')
        dump(path, data)
        print('wrote', path, 'sections', [s['kind'] for s in data['sections']])
        if extra:
            print('  helper:', {k: v for k, v in extra.items()})


if __name__ == '__main__':
    main()
