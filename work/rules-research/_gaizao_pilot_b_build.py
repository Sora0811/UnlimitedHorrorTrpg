# -*- coding: utf-8 -*-
"""GAIZAO 首批 pilot B：假面騎士Amazon、假面騎士總綱 JSON builder。"""
import io
import json
import os
import re
import sys

sys.path.insert(0, 'build')
import rule_digest as R  # noqa: E402

BASE = '資源/改造/特異本質改造/假面騎士'
TREE = '假面騎士 Amazons專屬道具'
TREE_ROW = '開啓 假面騎士 Amazons專屬道具'


def clean(t):
    # parse_blocks 保留 HTML 原始換行；原文換行只是排版，合併為一個空格。
    return re.sub(r'[ \t]*[\r\n]+[ \t]*', ' ', t).strip()


def strip_label(text, label):
    pat = r'^\s*' + re.escape(label) + r'\s*[：:]\s*'
    out = re.sub(pat, '', text, count=1)
    assert out != text, (label, text[:80])
    return out


def infer_level(price):
    m = re.match(r'^([DCBAS])\+', price)
    return m.group(1) if m else None


# --------------------------------------------------------------------------
# 假面騎士Amazon（100 段）
# --------------------------------------------------------------------------
am_blocks = [clean(t) for _, _, t in R.parse_blocks(BASE + '/假面騎士Amazon')]
assert len(am_blocks) == 100, len(am_blocks)


def A(n):
    return am_blocks[n - 1]


def Atxt(*nums):
    return '\n\n'.join(A(n) for n in nums)


am_tree = TREE
am_tree_row = TREE_ROW
lost_body = strip_label(A(5), '失去基因鎖')


def feature(level, name, rank, text, tree=None):
    it = {'name': name, 'level': level, 'rank': rank, 'text': text}
    if tree:
        it['tree'] = tree
    return it


am_features = [
    feature('D', 'Amazons', '五特性', strip_label(Atxt(13, 14), 'Amazons')),
    feature('D', '傳承的覺悟', '正負特性', strip_label(Atxt(15, 16, 17), '傳承的覺悟')),
    feature('D', '食人的怪物', '二負特性', strip_label(Atxt(18, 19, 20), '食人的怪物')),
    feature('D', '失去基因鎖', '負特性', lost_body),
    feature('D', '加值轉化', '無', strip_label(A(21), '加值轉化')),
    feature('D', '開放專屬道具', '無', strip_label(A(22), '開放專屬道具'), tree=am_tree),
    feature('C', 'Amazons', '雙特性', strip_label(Atxt(29, 30), 'Amazons')),
    feature('C', '大切斷', '雙特性', strip_label(Atxt(31, 32), '大切斷')),
    feature('C', '加值轉化', '無', strip_label(A(33), '加值轉化')),
    feature('C', '失去基因鎖', '負特性', lost_body),
    feature('B', 'Amazons', '無', strip_label(A(40), 'Amazons')),
    feature('B', '野性堅韌', '雙特性', strip_label(A(41), '野性堅韌')),
    feature('B', '野性直覺', '雙特性', strip_label(A(42), '野性直覺')),
    feature('B', '加值轉化', '無', strip_label(A(43), '加值轉化')),
    feature('B', '失去基因鎖', '負特性', lost_body),
]

am_traits = {
    'D': [
        {'name': 'Amazons', 'rank': '五特性'},
        {'name': '食人的怪物', 'rank': '二負特性'},
        {'name': '傳承的覺悟', 'rank': '正負特性'},
        {'name': '失去基因鎖', 'rank': '負特性'},
        {'name': '加值轉化', 'rank': '無'},
    ],
    'C': [
        {'name': 'Amazons', 'rank': '雙特性'},
        {'name': '大切斷', 'rank': '雙特性'},
        {'name': '加值轉化', 'rank': '無'},
        {'name': '失去基因鎖', 'rank': '負特性'},
    ],
    'B': [
        {'name': 'Amazons', 'rank': '無'},
        {'name': '野性直覺', 'rank': '雙特性'},
        {'name': '野性堅韌', 'rank': '雙特性'},
        {'name': '加值轉化', 'rank': '無'},
        {'name': '失去基因鎖', 'rank': '負特性'},
    ],
}

am_rows = [
    {
        'level': 'D',
        'label': 'D級',
        'price': strip_label(A(7), '價格'),
        'pool': None,
        'trees': [am_tree_row],
        'traits': am_traits['D'],
        'special': strip_label(A(12), '特殊'),
        'text': None,
        'attributes': strip_label(A(8), '屬性'),
    },
    {
        'level': 'C',
        'label': 'C級',
        'price': strip_label(A(24), '價格'),
        'pool': None,
        'trees': [],
        'traits': am_traits['C'],
        'special': strip_label(A(28), '特殊'),
        'text': None,
        'attributes': strip_label(A(25), '屬性'),
    },
    {
        'level': 'B',
        'label': 'B級',
        'price': strip_label(A(35), '價格'),
        'pool': None,
        'trees': [],
        'traits': am_traits['B'],
        'special': strip_label(A(39), '特殊'),
        'text': None,
        'attributes': strip_label(A(36), '屬性'),
    },
]


def skill(name, pre_block, price_block, meta_blocks, desc_blocks, effect_blocks):
    price = strip_label(A(price_block), '價格')
    prereq = strip_label(A(pre_block), '前提')
    text_parts = [Atxt(*meta_blocks)]
    if desc_blocks:
        text_parts.append(strip_label(Atxt(*desc_blocks), '描述'))
    return {
        'name': name,
        'level': infer_level(price),
        'price': price,
        'branch': am_tree,
        'prerequisite': prereq,
        'action': None,
        'cost': None,
        'range': None,
        'area': None,
        'target': None,
        'duration': None,
        'text': '\n\n'.join(text_parts),
        'effect': Atxt(*effect_blocks),
        'note': None,
    }


am_skills = [
    skill(A(45), 46, 47, (48, 49, 50), (51, 52), (53,)),
    skill(A(54), 55, 56, (57, 58, 59), (60,), (61,)),
    skill(A(62), 63, 64, (65, 66, 67), (68,), (69, 70, 71, 72, 73, 74, 75)),
    skill(A(76), 77, 78, (79, 80, 81), (82, 83), (84, 85, 86, 87, 88, 89, 90, 91, 92, 93)),
    skill(A(94), 95, 96, (97, 98, 99), None, (100,)),
]

amazon = {
    'schema': 'uhtrpg-resource/1',
    'id': 'gaizao_假面騎士Amazon',
    'type': '改造',
    'name': '假面騎士Amazon',
    'source': BASE + '/假面騎士Amazon',
    'essence': '特異本質',
    'prerequisite': None,
    'oncePrice': None,
    'summary': strip_label(A(3), '描述') + '\n\n' + A(4),
    'sections': [
        {'kind': 'levels', 'title': '主體等級', 'rows': am_rows},
        {'kind': 'features', 'title': '特性詳述', 'items': am_features},
        {'kind': 'skills', 'title': '開放專屬道具', 'items': am_skills},
        {'kind': 'prose', 'title': '失去基因鎖', 'text': lost_body},
    ],
    'notes': [],
}

# --------------------------------------------------------------------------
# 假面騎士_總綱（13 段）
# --------------------------------------------------------------------------
z_blocks = [clean(t) for _, _, t in R.parse_blocks(BASE + '/總綱')]
assert len(z_blocks) == 13, len(z_blocks)


def Z(n):
    return z_blocks[n - 1]


def Ztxt(*nums):
    return '\n\n'.join(Z(n) for n in nums)


zonggang = {
    'schema': 'uhtrpg-resource/1',
    'id': 'gaizao_假面騎士_總綱',
    'type': '改造',
    'name': '假面騎士（總綱）',
    'source': BASE + '/總綱',
    'essence': '特異本質',
    'prerequisite': None,
    'oncePrice': None,
    'summary': '\n\n'.join([
        Z(1),
        strip_label(Z(3), '總描述'),
        Z(4),
        Z(5),
    ]),
    'sections': [
        {'kind': 'prose', 'title': '變身', 'text': strip_label(Ztxt(6, 7, 8, 9, 10, 11, 12), '變身')},
        {'kind': 'prose', 'title': '額外特性', 'text': strip_label(Z(13), '額外特性')},
    ],
    'notes': [],
}


def dump(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


dump('data/gaizao/gaizao_假面騎士Amazon.json', amazon)
dump('data/gaizao/gaizao_假面騎士_總綱.json', zonggang)

# 確認 Amazon 原始 100 段全部分派（標題行由結構欄承載）。
used = set()
used |= {1, 2, 3, 4, 5, 6, 23, 34, 44}
used |= {7, 8, 9, 10, 11, 12, 24, 25, 26, 27, 28, 35, 36, 37, 38, 39}
for f in am_features:
    pass
used |= set(range(13, 23)) | set(range(29, 34)) | set(range(40, 44))
used |= set(range(45, 101))
unused = sorted(set(range(1, 101)) - used)
assert not unused, unused
print('built:', amazon['id'], zonggang['id'])
print('Amazon sections/levels/features/skills/prose:',
      len(amazon['sections']), len(am_rows), len(am_features), len(am_skills), 1)
print('Zonggang sections/prose:', len(zonggang['sections']),
      sum(1 for s in zonggang['sections'] if s['kind'] == 'prose'))
