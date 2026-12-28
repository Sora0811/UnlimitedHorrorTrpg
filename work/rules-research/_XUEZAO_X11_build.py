# -*- coding: utf-8 -*-
"""血統批次 X11（18 檔）→ data/bloodline/*.json

玩家文字全部取自原文 blocks（build.rule_digest.parse_blocks；天狐游離段另收 parse_strays 並依錨段併回），
md-v2 僅互證；程式化抽字，不改字（只去欄位前綴）。"""
import io
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R  # noqa: E402

SRC = '資源/血統/'
OUT_DIR = os.path.join(ROOT, 'data', 'bloodline')

FILES = [
    ('bloodline_人彘', '人彘', '黑暗生物/妖怪/人彘'),
    ('bloodline_半妖', '半妖', '黑暗生物/妖怪/半妖'),
    ('bloodline_大聖妖族', '大聖妖族', '黑暗生物/妖怪/大聖妖族'),
    ('bloodline_天狐', '天狐', '黑暗生物/妖怪/天狐'),
    ('bloodline_妖族', '妖族', '黑暗生物/妖怪/妖族'),
    ('bloodline_滑頭鬼', '滑頭鬼', '黑暗生物/妖怪/滑頭鬼'),
    ('bloodline_花之妖怪', '花之妖怪', '黑暗生物/妖怪/花之妖怪'),
    ('bloodline_蓬萊的不死鳥', '蓬萊的不死鳥', '黑暗生物/妖怪/蓬萊的不死鳥'),
    ('bloodline_覺', '覺', '黑暗生物/妖怪/覺'),
    ('bloodline_邪眼火妖', '邪眼火妖', '黑暗生物/妖怪/邪眼火妖'),
    ('bloodline_雪女', '雪女', '黑暗生物/妖怪/雪女'),
    ('bloodline_鴉天狗', '鴉天狗', '黑暗生物/妖怪/鴉天狗'),
    ('bloodline_鵺變化', '鵺變化', '黑暗生物/妖怪/鵺變化'),
    ('bloodline_完美生物', '完美生物', '黑暗生物/完美生物'),
    ('bloodline_影族', '影族', '黑暗生物/影族'),
    ('bloodline_復仇死者', '復仇死者', '黑暗生物/復仇死者'),
    ('bloodline_怨憎歸還者', '怨憎歸還者', '黑暗生物/怨憎歸還者'),
    ('bloodline_惡魔', '惡魔', '黑暗生物/惡魔'),
]

CFG = {
    'bloodline_人彘': {
        'pre_prose': [{'title': '原典', 'nums': [5], 'strip_prefix': '原典：'}],
        'expect_levels': 4,
    },
    'bloodline_半妖': {
        'pre_end_num': 4,
        'branch_scopes': [
            ('西之莉芙路', 6, 32),
            ('南之露西愛拉', 35, 61),
            ('北之伊斯雷', 64, 111),
        ],
        'branch_prose': [
            ('西之莉芙路', [4], [5], '描述：'),
            ('南之露西愛拉', [32], [33, 34], None),
            ('北之伊斯雷', [61], [62, 63], None),
        ],
        'expect_levels': 12,
    },
    'bloodline_大聖妖族': {
        'aliases': {'強化-妖族本相': '提升-妖族本相'},
        'expect_levels': 5,
    },
    'bloodline_天狐': {'expect_levels': 5},
    'bloodline_妖族': {
        'skill_start_num': 55,
        'levels_end_num': 55,
        'skill_exclude': [(126, 132)],
        'expect_levels': 4,
    },
    'bloodline_滑頭鬼': {'expect_levels': 3},
    'bloodline_花之妖怪': {
        'pre_prose': [{'title': '特殊', 'nums': [4], 'strip_prefix': '特殊：'}],
        'levels_end_num': 41,
        'expect_levels': 4,
    },
    'bloodline_蓬萊的不死鳥': {
        'pre_prose': [{'title': '特殊', 'nums': [4], 'strip_prefix': '特殊：'}],
        'expect_levels': 5,
    },
    'bloodline_覺': {
        'header_from_price': True,
        'extras': {'D': ['選開']},
        'expect_levels': 4,
    },
    'bloodline_邪眼火妖': {
        'extras': {'B': ['邪王炎殺劍']},
        'expect_levels': 3,
    },
    'bloodline_雪女': {
        'attr_overrides': {27: '風度 +4 ，耐力 +4'},
        'aliases': {'永遠留下的方法（凍住，不許走！）': '永遠留下的方法'},
        'expect_levels': 5,
    },
    'bloodline_鴉天狗': {'expect_levels': 4},
    'bloodline_鵺變化': {
        'aliases': {'不明因子製作': '不明因子製造'},
        'extras': {'A': ['光粒彈幕']},
        'expect_levels': 4,
    },
    'bloodline_完美生物': {
        'aliases': {'神之體': '神之體！'},
        'levels_end_num': 82,
        'expect_levels': 5,
    },
    'bloodline_影族': {'expect_levels': 4},
    'bloodline_復仇死者': {
        'extras': {'B': ['白晝黎明']},
        'levels_end_num': 47,
        'expect_levels': 4,
    },
    'bloodline_怨憎歸還者': {
        'pre_prose': [
            {'title': '外部特徵', 'nums': list(range(5, 14)), 'strip_prefix': '外部特徵：'},
            {'title': '可選', 'nums': [14], 'strip_prefix': '可選：'},
        ],
        'expect_levels': 4,
    },
    'bloodline_惡魔': {
        'pre_prose': [{'title': '罪', 'nums': list(range(5, 26))}],
        'skill_start_num': 59,
        'levels_end_num': 59,
        'expect_levels': 5,
    },
}

LEVEL_HEAD_RE = re.compile(r'^(AA|[DCBAS])\s*級\s*(?:[：:／/]\s*(.*)|\s+(.*))?$')
PRE_FIELD_RE = re.compile(r'^\s*(本質|前提|描述|總描述)\s*[：:]\s*(.*)$')
LV_FIELD_RE = re.compile(
    r'^\s*(屬性|能量池|能量場|能量|技能樹|特性|特殊|描述|價格|前提)\s*[：:]\s*(.*)$')
COLON_RE = re.compile(r'^\s*([^：:]{1,80}?)\s*[：:]')
FIELD_NAMES = ('屬性', '能量池', '能量場', '能量', '技能樹', '特性', '特殊', '描述', '價格', '前提', '本質')
TREE_RE = re.compile(r'^(?:(?P<lvl>AA|[DCBAS])\s*級\s*)?(?P<body>.*?技能樹)\s*[：:]?\s*$')
SKILL_FIELD_RE = re.compile(
    r'^\s*(前提|價格|動作|能耗|射程|目標|範圍|持續|描述|效果|研發|增幅|可選|特殊|被動|注)\s*[：:]\s*(.*)$')

USED = set()
BLOCK_MAP = {}


def norm(t):
    t = t.replace('\r\n', '\n').replace('\r', '\n')
    t = re.sub(r'[ \t\u3000]*\n[ \t\u3000]*', ' ', t)
    return t.strip()


def load_blocks(rel):
    raw = R.parse_blocks(SRC + rel)
    strays = R.parse_strays(SRC + rel)
    by_anchor = {}
    for anchor, k, _off, line in strays:
        by_anchor.setdefault(anchor, []).append(('stray-%s-%s' % (anchor, k), norm(line)))
    out = []
    for sid, line in by_anchor.get(0, []):
        out.append((sid, line))
    for num, _off, t in raw:
        out.append((num, norm(t)))
        for sid, line in by_anchor.get(num, []):
            out.append((sid, line))
    return out, it_strays(strays)


def it_strays(strays):
    return [(anchor, k, norm(line)) for anchor, k, _off, line in strays]


def tnorm(s):
    return re.sub(r'\s+', '', s)


def strip_rank_tail(s):
    s = s.strip()
    while True:
        m = re.search(r'[（(]\s*([^（）()]*?)\s*[）)]\s*$', s)
        if m and any(k in m.group(1) for k in ('特性', '負', '正', '提升')):
            s = s[:m.start()].strip()
        else:
            break
    return s


def tbase(s):
    s = tnorm(strip_rank_tail(s))
    return re.sub(r'^提升(?:特性)?[-—－–―]*', '', s)


def parse_traits(value):
    items = []
    buf = ''
    depth = 0
    for ch in value:
        if ch in '（(':
            depth += 1
        elif ch in '）)':
            depth = max(0, depth - 1)
        if ch in '，,、' and depth == 0:
            items.append(buf)
            buf = ''
        else:
            buf += ch
    items.append(buf)
    out = []
    for raw in items:
        raw = raw.strip()
        if not raw:
            continue
        m = re.search(r'[（(]\s*([^（）()]*?)\s*[）)]\s*$', raw)
        if m and any(k in m.group(1) for k in ('特性', '負', '正', '提升')):
            out.append({'name': raw[:m.start()].strip(), 'rank': m.group(1).strip()})
        else:
            out.append({'name': raw, 'rank': '無'})
    return out


def header_info(blocks, idx, cfg):
    t = blocks[idx][1].strip()
    if cfg.get('header_from_price') and idx + 1 < len(blocks):
        nxt = blocks[idx + 1][1].strip()
        m = re.match(r'^價格\s*[：:]\s*(AA|[DCBAS])\s*\+', nxt)
        if m and '：' not in t and ':' not in t and not t.startswith(
                ('屬性', '能量', '技能樹', '特性', '特殊', '描述', '本質', '前提')):
            return (m.group(1), t)
    m = LEVEL_HEAD_RE.match(t)
    if m:
        return (m.group(1), t)
    return None


def detect_feature(t, traits, level, cfg):
    m = COLON_RE.match(t)
    if not m:
        return None
    nm = m.group(1).strip()
    if nm in FIELD_NAMES:
        return None
    aliases = cfg.get('aliases', {})
    for tr in traits:
        if tnorm(strip_rank_tail(tr['name'])) == tnorm(strip_rank_tail(nm)):
            return tr['name']
    for tr in traits:
        if tbase(tr['name']) == tbase(nm):
            return tr['name']
    target = aliases.get(nm)
    if target:
        for tr in traits:
            if tnorm(strip_rank_tail(tr['name'])) == tnorm(strip_rank_tail(target)):
                return tr['name']
    if nm in cfg.get('extras', {}).get(level, []):
        return nm
    return None


def feature_text_after(t):
    m = COLON_RE.match(t)
    return t[m.end():].strip()


def parse_pre(blocks, first_idx, cfg, unresolved):
    prose_nums = {}
    for item in cfg.get('pre_prose', []):
        for n in item['nums']:
            prose_nums[n] = item
    essence = None
    prereq = None
    summary = []
    for idx in range(1, first_idx):
        num, t = blocks[idx]
        USED.add(num)
        if num in prose_nums:
            continue
        m = PRE_FIELD_RE.match(t)
        if m:
            lab, val = m.group(1), m.group(2).strip()
            if lab == '本質':
                essence = val
            elif lab == '前提':
                prereq = val
            else:
                summary.append(val)
            continue
        summary.append(t)
    prose = []
    for item in cfg.get('pre_prose', []):
        parts = []
        for k, n in enumerate(item['nums']):
            t = BLOCK_MAP[n]
            USED.add(n)
            if k == 0 and item.get('strip_prefix') and t.startswith(item['strip_prefix']):
                t = t[len(item['strip_prefix']):].strip()
            parts.append(t)
        prose.append({'kind': 'prose', 'title': item['title'], 'text': '\n\n'.join(parts)})
    return essence, prereq, '\n\n'.join(summary).strip(), prose


def build_levels(blocks, start_idx, end_idx, cfg, branch, stats):
    headers = []
    for idx in range(start_idx, end_idx):
        h = header_info(blocks, idx, cfg)
        if h:
            headers.append((idx, h[0], h[1]))
    rows = []
    features = []
    stats['headers'].extend([(h[1], h[2]) for h in headers])

    for hi, (hidx, level, label) in enumerate(headers):
        hend = headers[hi + 1][0] if hi + 1 < len(headers) else end_idx
        span = blocks[hidx + 1:hend]
        USED.add(blocks[hidx][0])

        traits = []
        for _num, t in span:
            m = re.match(r'^\s*特性\s*[：:]\s*(.*)$', t)
            if m:
                traits = parse_traits(m.group(1))
                break

        row = {
            'level': level,
            'label': label,
            'price': None,
            'pool': None,
            'trees': [],
            'traits': traits,
            'special': None,
            'text': None,
        }
        row_order_extra = []
        desc_parts = []
        feats = []
        cur = None
        seen_feature = False
        for num, t in span:
            USED.add(num)
            if not seen_feature:
                m = LV_FIELD_RE.match(t)
                if m:
                    lab, val = m.group(1), m.group(2).strip()
                    if lab == '屬性':
                        row['attributes'] = val
                    elif lab in ('能量池', '能量場', '能量'):
                        row['pool'] = None if val in ('無', '') else val
                    elif lab == '技能樹':
                        v = val.rstrip('，,').strip()
                        row['trees'] = [] if v in ('無', '') else [v]
                    elif lab == '特性':
                        pass
                    elif lab == '特殊':
                        row['special'] = None if val in ('無', '') else val
                    elif lab == '價格':
                        row['price'] = val
                    elif lab == '描述':
                        desc_parts.append(val)
                    elif lab == '前提':
                        row['prerequisite'] = val
                    continue
                if num in cfg.get('attr_overrides', {}):
                    row['attributes'] = cfg['attr_overrides'][num]
                    continue
                fname = detect_feature(t, traits, level, cfg)
                if fname is not None:
                    seen_feature = True
                    cur = {'name': fname, 'text': feature_text_after(t),
                           'matched': any(tr['name'] == fname for tr in traits)}
                    feats.append(cur)
                    continue
                if COLON_RE.match(t):
                    stats['unresolved'].append((level, COLON_RE.match(t).group(1).strip()))
                desc_parts.append(t)
            else:
                fname = detect_feature(t, traits, level, cfg)
                if fname is not None:
                    cur = {'name': fname, 'text': feature_text_after(t),
                           'matched': any(tr['name'] == fname for tr in traits)}
                    feats.append(cur)
                else:
                    if COLON_RE.match(t):
                        stats['appended_headers'].append(
                            (level, COLON_RE.match(t).group(1).strip()))
                    if cur is not None:
                        cur['text'] = (cur['text'] + '\n\n' + t) if cur['text'] else t

        row['text'] = '\n\n'.join(p for p in desc_parts if p).strip() or None
        if branch is not None:
            row['branch'] = branch
        rows.append(row)

        byname = {}
        for f in feats:
            byname.setdefault(f['name'], f)
        trait_names = set()
        ordered_feats = []
        for tr in traits:
            trait_names.add(tr['name'])
            f = byname.get(tr['name'])
            if f is None or not f['text']:
                stats['placeholders'].append((level, tr['name']))
                text = tr['name']
            else:
                text = f['text'].strip()
            item = {'name': tr['name'], 'level': level, 'rank': tr['rank'], 'text': text}
            if branch is not None:
                item['branch'] = branch
            ordered_feats.append(item)
        for f in feats:
            if f['name'] in trait_names:
                continue
            stats['extras'].append((level, f['name']))
            item = {'name': f['name'], 'level': level, 'rank': '無',
                    'text': f['text'].strip() or f['name']}
            if branch is not None:
                item['branch'] = branch
            ordered_feats.append(item)
        features.extend(ordered_feats)

    return rows, features


def parse_skill_fields(seg):
    item = {
        'name': seg[0][1].strip(), 'level': None, 'price': None, 'action': None,
        'cost': None, 'dc': None, 'range': None, 'area': None, 'target': None,
        'duration': None, 'text': None, 'effect': None, 'note': None,
        'prerequisite': None, 'produces': None,
    }
    current = None
    for _num, t in seg[1:]:
        m = SKILL_FIELD_RE.match(t)
        if m:
            lab, val = m.group(1), m.group(2).strip()
            if lab == '前提':
                item['prerequisite'] = val
                current = 'prerequisite'
            elif lab == '價格':
                item['price'] = val
                current = 'price'
            elif lab == '動作':
                item['action'] = val
                current = 'action'
            elif lab == '能耗':
                item['cost'] = val
                current = 'cost'
            elif lab == '射程':
                item['range'] = val
                current = 'range'
            elif lab == '目標':
                item['target'] = val
                current = 'target'
            elif lab == '範圍':
                item['area'] = val
                current = 'area'
            elif lab == '持續':
                item['duration'] = val
                current = 'duration'
            elif lab == '描述':
                item['text'] = val if not item['text'] else item['text'] + '\n\n' + val
                current = 'text'
            elif lab == '效果':
                item['effect'] = val if not item['effect'] else item['effect'] + '\n\n' + val
                current = 'effect'
            else:
                item['effect'] = t.strip() if not item['effect'] else item['effect'] + '\n\n' + t.strip()
                current = 'effect'
            continue
        if current in ('text', 'effect'):
            item[current] = (item[current] + '\n\n' + t) if item[current] else t
        elif current == 'prerequisite':
            item[current] += '\n\n' + t
        else:
            item['effect'] = t if not item['effect'] else item['effect'] + '\n\n' + t
            current = 'effect'
    for key in ('text', 'effect'):
        if item[key] is not None:
            item[key] = item[key].strip() or None
    return item


def parse_skills(blocks, start_idx, end_idx, exclude, stats):
    seg_all = []
    for num, t in blocks[start_idx:end_idx]:
        if any(a <= num <= b for a, b in exclude if isinstance(num, int)):
            continue
        seg_all.append((num, t))
        USED.add(num)
    tree_heads = []
    for i, (num, t) in enumerate(seg_all):
        m = TREE_RE.match(t.strip())
        if m:
            tree_heads.append((i, m.group('lvl'), t.strip().rstrip('：:').strip()))
    sections = []
    prose = []
    for k, (hi, lvl, title) in enumerate(tree_heads):
        end = tree_heads[k + 1][0] if k + 1 < len(tree_heads) else len(seg_all)
        seg = seg_all[hi + 1:end]
        starts = []
        for j in range(1, len(seg)):
            m = SKILL_FIELD_RE.match(seg[j][1])
            if m and m.group(1) == '價格':
                p = j - 1
                while p >= 0:
                    m2 = SKILL_FIELD_RE.match(seg[p][1])
                    if not m2:
                        break
                    p -= 1
                if p >= 0:
                    starts.append(p)
        starts = sorted(set(starts))
        first = starts[0] if starts else len(seg)
        intro = seg[:first]
        if intro:
            intro_text = '\n\n'.join(t for _n, t in intro if t)
            ptitle = title if lvl is None else title + '（說明）'
            prose.append({'kind': 'prose', 'title': ptitle, 'text': intro_text})
        if not starts:
            continue
        items = []
        for si, s in enumerate(starts):
            e = starts[si + 1] if si + 1 < len(starts) else len(seg)
            item = parse_skill_fields(seg[s:e])
            item['level'] = lvl
            items.append(item)
        if items:
            sections.append({'kind': 'skills', 'title': title, 'items': items})
            stats['skill_titles'].append((title, len(items)))
    return sections, prose


def join_nums(nums, strip_prefix=None, mark=True):
    parts = []
    for k, n in enumerate(nums):
        if mark:
            USED.add(n)
        t = BLOCK_MAP[n]
        if k == 0 and strip_prefix and t.startswith(strip_prefix):
            t = t[len(strip_prefix):].strip()
        parts.append(t)
    return '\n\n'.join(parts)


def find_idx(blocks, num):
    for i, (n, _t) in enumerate(blocks):
        if n == num:
            return i
    raise KeyError(num)


def find_end_idx(blocks, num):
    for i, (n, _t) in enumerate(blocks):
        if isinstance(n, int) and n >= num:
            return i
    return len(blocks)


def build(id_, name, rel):
    global USED, BLOCK_MAP
    USED = set()
    blocks, strays = load_blocks(rel)
    BLOCK_MAP = {n: t for n, t in blocks}
    cfg = CFG.get(id_, {})
    USED.add(blocks[0][0])
    stats = {
        'id': id_, 'blocks': len(blocks), 'strays': strays,
        'headers': [], 'unresolved': [], 'appended_headers': [],
        'placeholders': [], 'extras': [], 'skill_titles': [],
        'missing': [],
    }

    # 等級前區塊
    if 'branch_scopes' in cfg:
        first_idx = find_idx(blocks, cfg['pre_end_num'])
    else:
        first_idx = None
        for idx in range(1, len(blocks)):
            if header_info(blocks, idx, cfg):
                first_idx = idx
                break
        if first_idx is None:
            raise ValueError('no level header: ' + id_)
    essence, prereq, summary, prose = parse_pre(blocks, first_idx, cfg, stats)

    all_rows = []
    all_features = []
    if 'branch_scopes' in cfg:
        for bname, s_num, e_num in cfg['branch_scopes']:
            s_idx = find_idx(blocks, s_num)
            e_idx = find_end_idx(blocks, e_num)
            rows, feats = build_levels(blocks, s_idx, e_idx, cfg, bname, stats)
            all_rows.extend(rows)
            all_features.extend(feats)
    else:
        if 'levels_end_num' in cfg:
            e_idx = find_end_idx(blocks, cfg['levels_end_num'])
        else:
            e_idx = len(blocks)
        rows, feats = build_levels(blocks, first_idx, e_idx, cfg, None, stats)
        all_rows.extend(rows)
        all_features.extend(feats)
    assert len(all_rows) == cfg.get('expect_levels', len(all_rows)), (id_, len(all_rows))

    skill_sections = []
    skill_prose = []
    if 'skill_start_num' in cfg:
        s_idx = find_idx(blocks, cfg['skill_start_num'])
        skill_sections, skill_prose = parse_skills(
            blocks, s_idx, len(blocks), cfg.get('skill_exclude', []), stats)

    attach_sections = []
    extra_prose = []

    if id_ == 'bloodline_半妖':
        for bname, name_nums, text_nums, strip_prefix in cfg.get('branch_prose', []):
            for n in name_nums:
                USED.add(n)
            extra_prose.append({
                'kind': 'prose', 'title': bname,
                'text': join_nums(text_nums, strip_prefix=strip_prefix),
            })

    if id_ == 'bloodline_妖族':
        USED.add(126)
        attach_sections.append({'kind': 'attachments', 'title': '技能樹附帶物品', 'items': [{
            'name': '酒葫蘆', 'relation': '技能樹附帶物品',
            'text': join_nums(list(range(127, 133))),
        }]})

    if id_ == 'bloodline_花之妖怪':
        USED.add(41)
        USED.add(69)
        flower_specs = [(45, 50, '優質太陽花種'), (51, 56, '優質鈴蘭花種'),
                        (57, 62, '優質勃羅特花種'), (63, 68, '寒月優曇花種')]
        items = []
        for a, b, nm in flower_specs:
            USED.add(a)
            items.append({'name': nm, 'relation': '可培育花種',
                          'text': join_nums(list(range(a + 1, b + 1)))})
        attach_sections.append({'kind': 'attachments', 'title': '預設花種', 'items': items})
        USED.add(70)
        attach_sections.append({'kind': 'attachments', 'title': '預設武器', 'items': [{
            'name': '日冕', 'relation': '專屬武器',
            'text': join_nums(list(range(71, 81))),
        }]})
        extra_prose.append({
            'kind': 'prose', 'title': '預設花種',
            'text': join_nums([42, 43, 44], strip_prefix='特殊：'),
        })

    if id_ == 'bloodline_完美生物':
        USED.add(82)
        extra_prose.append({'kind': 'prose', 'title': '血量',
                            'text': join_nums(list(range(83, 94)))})

    if id_ == 'bloodline_復仇死者':
        USED.add(47)
        extra_prose.append({'kind': 'prose', 'title': '混骸鬼',
                            'text': join_nums(list(range(48, 54)))})

    sections = []
    if all_rows:
        sections.append({'kind': 'levels', 'title': '主體等級', 'rows': all_rows})
    if all_features:
        sections.append({'kind': 'features', 'title': '特性詳述', 'items': all_features})
    sections.extend(skill_sections)
    sections.extend(attach_sections)
    sections.extend(prose)
    sections.extend(skill_prose)
    sections.extend(extra_prose)

    missing = sorted(str(n) for n in (set(BLOCK_MAP) - USED))
    stats['missing'] = missing
    stats['n_levels'] = len(all_rows)
    stats['n_features'] = len(all_features)
    stats['n_skills'] = sum(len(s['items']) for s in skill_sections)
    stats['n_prose'] = len(prose) + len(skill_prose) + len(extra_prose)
    stats['n_attach'] = sum(len(s['items']) for s in attach_sections)
    stats['summary_chars'] = len(summary)
    stats['essence'] = essence
    stats['prerequisite'] = prereq

    data = {
        'schema': 'uhtrpg-resource/1',
        'id': id_,
        'type': '血統',
        'name': name,
        'source': SRC + rel,
        'essence': essence,
        'prerequisite': prereq,
        'oncePrice': None,
        'summary': summary,
        'sections': sections,
        'notes': [],
    }
    return data, stats


def dump(path, data):
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    all_stats = {}
    for id_, name, rel in FILES:
        data, st = build(id_, name, rel)
        path = os.path.join(OUT_DIR, id_ + '.json')
        dump(path, data)
        all_stats[id_] = st
        print('%s levels=%d features=%d skills=%d prose=%d attach=%d blocks=%d missing=%s placeholders=%d extras=%d' % (
            id_, st['n_levels'], st['n_features'], st['n_skills'], st['n_prose'],
            st['n_attach'], st['blocks'], ','.join(st['missing']) or '-',
            len(st['placeholders']), len(st['extras'])))
    sp = os.path.join(os.path.dirname(os.path.abspath(__file__)), '_xuezao_x11_stats.json')
    with io.open(sp, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(all_stats, f, ensure_ascii=False, indent=1)
    print('stats ->', sp)


if __name__ == '__main__':
    main()
