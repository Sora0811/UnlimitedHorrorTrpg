# -*- coding: utf-8 -*-
import json
import re
import sys

sys.path.insert(0, 'build')
import rule_digest as R

REL = '資源/改造/科技本質改造/機裝體'
raw_blocks = R.parse_blocks(REL)
_raw = {n: t for n, _off, t in raw_blocks}


def clean(s):
    return re.sub(r'\s+', ' ', s.replace('\r\n', '\n').replace('\r', '\n')).strip()


B = {n: clean(t) for n, t in _raw.items()}


def body(n, prefix):
    s = B[n]
    assert s.startswith(prefix), (n, s[:80], prefix)
    return s[len(prefix):].strip()


# 微型核聚變引擎在原 HTML 中是一整個多行段，逐行拆出欄位。
engine_lines = [
    clean(x) for x in _raw[134].replace('\r\n', '\n').split('\n') if x.strip()
]
assert engine_lines[0] == '微型核聚變引擎', engine_lines[:2]
assert engine_lines[1] == '價格：B+2000'
assert engine_lines[2] == '前提：電磁引擎'
assert engine_lines[3] == '特性：產能、電力強化，電力瞬移'

features = []


def feat(name, level, rank, text, ref):
    features.append({
        'name': name,
        'level': level,
        'rank': rank,
        'text': text,
        'ref': ref,
    })


# 主體等級特性
feat('鋼鐵義肢', 'D', '無', body(16, '鋼鐵義肢：'), 'p16')
feat('強化骨骼', 'D', '三特性', body(17, '強化骨骼：'), 'p17')
feat('不可改變', 'C', '負特性', body(25, '不可改變：'), 'p25')
feat('移植型動力裝甲', 'C', '雙特性',
     body(26, '移植型動力裝甲：') + '\n\n' + B[27] + '\n\n' + B[28],
     'p26–p28')
feat('強化型人工內臟', 'C', '雙特性',
     body(29, '強化型人工內臟：') + '\n\n' + B[30] + '\n\n' + B[31],
     'p29–p31')
feat('半機械', 'B', '三特性', body(39, '半機械：'), 'p39')

# 技能樹授予／提及的特性
feat('產能', 'D', '無', body(54, '產能：'), 'p54')
feat('電力強化', 'D', '無', body(55, '電力強化：'), 'p55')
feat('自動維修', 'D', '無', body(59, '自動維修：'), 'p59')
feat('軀體附魔', 'D', '無', body(63, '軀體附魔：'), 'p63')
feat('魔法本質', 'D', '無', body(64, '魔法本質：'), 'p64')

feat('產能', 'C', '無', body(70, '產能：'), 'p70')
feat('電力強化', 'C', '無',
     body(71, '電力強化：') + '\n\n' + B[72], 'p71–p72')
feat('盔甲增強', 'C', '無', body(76, '盔甲增強：'), 'p76')
feat('軀體替換', 'C', '無', body(81, '軀體替換：'), 'p81')
feat('軀體改造', 'C', '無', body(85, '軀體改造：'), 'p85')
feat('射程增幅', 'C', '無', body(90, '射程增幅：'), 'p90')
feat('鋼鐵飛拳', 'C', '雙特性', body(91, '鋼鐵飛拳：'), 'p91')
feat('增幅', 'C', '無', body(92, '增幅：'), 'p92')
feat('射線', 'C', '無', body(100, '射線：'), 'p100')
feat('能耗增強', 'C', '無', body(105, '能耗增強：'), 'p105')
feat('破甲強化', 'C', '無', body(106, '破甲強化：'), 'p106')
feat('超級破甲', 'C', '無',
     body(107, '超級破甲：') + '\n\n' + B[108], 'p107–p108')
feat('能耗', 'C', '無',
     body(114, '能耗：') + '\n\n' + body(122, '能耗：') + '\n\n' + body(130, '能耗：'),
     'p114、p122、p130')
feat('寒冷', 'C', '無', body(115, '寒冷：'), 'p115')
feat('組件', 'C', '無',
     body(116, '組件：') + '\n\n' + body(124, '組件：') + '\n\n' + body(132, '組件：'),
     'p116、p124、p132')
feat('光能', 'C', '無', body(123, '光能：'), 'p123')
feat('力場', 'C', '無', body(131, '力場：'), 'p131')

feat('產能', 'B', '無', re.sub(r'^產能：', '', engine_lines[4]), 'p134')
feat('電力強化', 'B', '無',
     re.sub(r'^電力強化：', '', engine_lines[5]) + '\n\n' + engine_lines[6],
     'p134')
feat('電力瞬移', 'B', '無', re.sub(r'^電力瞬移，', '', engine_lines[7]), 'p134')
feat('零件替換', 'B', '無',
     body(138, '零件替換：') + '\n\n' + B[139] + '\n\n' +
     body(143, '零件替換：') + '\n\n' + B[144],
     'p138、p143')

levels = [
    {
        'level': 'D',
        'label': 'D級人機改造',
        'price': 'D+500',
        'pool': '電力',
        'trees': ['D級技能樹'],
        'traits': [
            {'name': '鋼鐵義肢', 'rank': '無'},
            {'name': '強化骨骼', 'rank': '三特性'},
        ],
        'special': '無',
        'text': '屬性：力量+1 敏捷+1 耐力+2\n\n' + body(15, '描述：'),
        'branch': None,
    },
    {
        'level': 'C',
        'label': 'C級人機改造',
        'price': 'C+1000',
        'pool': None,
        'trees': ['C級技能樹'],
        'traits': [
            {'name': '不可改變', 'rank': '負特性'},
            {'name': '移植型動力裝甲', 'rank': '雙特性'},
            {'name': '強化型人工內臟', 'rank': '雙特性'},
        ],
        'special': '無',
        'text': '屬性：力量+2 敏捷+2 耐力+2\n\n' + body(24, '描述：'),
        'branch': None,
    },
    {
        'level': 'B',
        'label': 'B級機裝體改造',
        'price': 'B+2000',
        'pool': None,
        'trees': ['B級技能樹'],
        'traits': [
            {'name': '半機械', 'rank': '三特性'},
        ],
        'special': '無',
        'text': '屬性：力量+3 敏捷+2 耐力+3\n\n' + body(38, '描述：'),
        'branch': None,
    },
]


def skill(name, level, price, branch, *, prerequisite=None, action=None, cost=None,
          range=None, area=None, target=None, duration=None, text=None, effect=None,
          note=None, ref=None):
    return {
        'name': name,
        'level': level,
        'price': price,
        'branch': branch,
        'prerequisite': prerequisite,
        'action': action,
        'cost': cost,
        'range': range,
        'area': area,
        'target': target,
        'duration': duration,
        'text': text,
        'effect': effect,
        'note': note,
        'ref': ref,
    }


skills = [
    # D 級技能樹
    skill('氫電引擎', 'D', 'D+500', 'D級技能樹',
          effect=B[54] + '\n\n' + B[55], ref='p51–p55'),
    skill('納米維修機器人', 'D', 'D+500', 'D級技能樹',
          effect=B[59], ref='p56–p59'),
    skill('密銀之法', 'D', 'D+500', 'D級技能樹',
          effect=B[63] + '\n\n' + B[64], ref='p60–p64'),

    # C 級技能樹
    skill('電磁引擎', 'C', 'C+1000', 'C級技能樹', prerequisite='氫電引擎',
          effect=B[70] + '\n\n' + B[71] + '\n\n' + B[72], ref='p66–p72'),
    skill('電鍍裝甲', 'C', '500', 'C級技能樹',
          effect=B[76], note=B[77], ref='p73–p77'),
    skill('高強度仿生陶瓷', 'C', 'C+1000', 'C級技能樹',
          effect=B[81],
          note='前提：若你擁有“納米維修機器人”能力，則你的快速醫療提升1點。',
          ref='p78–p81'),
    skill('精金保護', 'C', 'C+1000', 'C級技能樹',
          effect=B[85], ref='p82–p85'),
    skill('鋼鐵飛拳', 'C', 'C+2000', 'C級技能樹',
          action='標準動作', cost='5點電力',
          text=body(88, '描述：'),
          effect=B[90] + '\n\n' + B[91] + '\n\n' + B[92],
          ref='p86–p92'),
    skill('射線發生裝置', 'C', 'C+2000', 'C級技能樹',
          cost='1點電力', range='200米',
          text=body(95, '描述：') + '\n\n' + B[96] + '\n\n' + B[97] + '\n\n' + B[98],
          effect=B[99] + '\n\n' + B[100], ref='p93–p100'),
    skill('業子射線發生裝置', 'C', 'C+1000', 'C級技能樹', prerequisite='射線發生裝置',
          text=body(104, '描述：'),
          effect=B[105] + '\n\n' + B[106] + '\n\n' + B[107] + '\n\n' + B[108],
          ref='p101–p108'),
    skill('冰凍射線組件', 'C', 'C+1000', 'C級技能樹', prerequisite='射線發生裝置',
          text=body(112, '描述：'),
          effect=B[114] + '\n\n' + B[115] + '\n\n' + B[116],
          ref='p109–p116'),
    skill('等離子射線組件', 'C', 'C+1000', 'C級技能樹', prerequisite='射線發生裝置',
          text=body(120, '描述：'),
          effect=B[122] + '\n\n' + B[123] + '\n\n' + B[124],
          ref='p117–p124'),
    skill('力場頻率共振組件', 'C', 'C+1000', 'C級技能樹', prerequisite='射線發生裝置',
          text=body(128, '描述：'),
          effect=B[130] + '\n\n' + B[131] + '\n\n' + B[132],
          ref='p125–p132'),

    # B 級技能樹
    skill('微型核聚變引擎', 'B', 'B+2000', 'B級技能樹', prerequisite='電磁引擎',
          effect='\n\n'.join(engine_lines[4:8]), ref='p133–p134'),
    skill('鈦合金零件', 'B', 'D+500', 'B級技能樹',
          effect=B[138], note=B[139], ref='p135–p139'),
    skill('稀土合金零件', 'B', 'D+500', 'B級技能樹',
          effect=B[143], note=B[144], ref='p140–p144'),
]

doc = {
    'schema': 'uhtrpg-resource/1',
    'id': 'title_機裝體',
    'type': '改造',
    'name': '機裝體',
    'source': '資源/改造/科技本質改造/機裝體',
    'essence': '科技本質',
    'prerequisite': None,
    'oncePrice': None,
    'summary': '\n\n'.join(B[n] for n in (3, 4, 5, 6, 7)),
    'sections': [
        {
            'kind': 'levels',
            'title': '主體等級',
            'rows': levels,
        },
        {
            'kind': 'features',
            'title': '特性詳述',
            'items': features,
        },
        {
            'kind': 'prose',
            'title': '電力',
            'text': B[41] + '\n\n' + B[42] + '\n\n' + B[43],
        },
        {
            'kind': 'prose',
            'title': '基本使用方法',
            'text': body(44, '基本使用方法：') + '\n\n' + B[45],
        },
        {
            'kind': 'prose',
            'title': '電力的恢復方法',
            'text': B[47] + '\n\n' + B[48] + '\n\n' + B[49],
        },
        {
            'kind': 'skills',
            'title': '技能樹',
            'items': skills,
        },
    ],
}

out = 'data/title/title_機裝體.json'
with open(out, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(doc, f, ensure_ascii=False, indent=2)
    f.write('\n')

print('written', out)
print('levels', len(levels), 'features', len(features), 'skills', len(skills))
