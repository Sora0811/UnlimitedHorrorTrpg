# -*- coding: utf-8 -*-
"""血統批次 X10（18 檔）→ data/bloodline/*.json

玩家文字全部取自原文 blocks（build.rule_digest.parse_blocks，游離段另收 parse_strays），
md-v2 僅互證；程式化抽字，不改字（只去欄位前綴）。
"""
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

FILES = [
    ('bloodline_不死者', '不死者', '黑暗生物/不死者'),
    ('bloodline_四季契約', '四季契約', '黑暗生物/仙靈/仙靈技能樹/四季契約'),
    ('bloodline_種族契約', '種族契約', '黑暗生物/仙靈/仙靈技能樹/種族契約'),
    ('bloodline_仙靈技能樹_總綱', '仙靈技能樹（總綱）', '黑暗生物/仙靈/仙靈技能樹/總綱'),
    ('bloodline_通用契約', '通用契約', '黑暗生物/仙靈/仙靈技能樹/通用契約'),
    ('bloodline_元素精靈', '元素精靈', '黑暗生物/仙靈/元素精靈'),
    ('bloodline_妖精仙子', '妖精仙子', '黑暗生物/仙靈/妖精仙子'),
    ('bloodline_歐葛饕餮', '歐葛饕餮', '黑暗生物/仙靈/歐葛饕餮'),
    ('bloodline_仙靈_總綱', '仙靈（總綱）', '黑暗生物/仙靈/總綱'),
    ('bloodline_化龍祕術', '化龍祕術', '黑暗生物/化龍祕術'),
    ('bloodline_喪屍', '喪屍', '黑暗生物/喪屍'),
    ('bloodline_噬血狂襲吸血鬼', '噬血狂襲吸血鬼', '黑暗生物/噬血狂襲吸血鬼'),
    ('bloodline_夜之君', '夜之君', '黑暗生物/夜之君'),
    ('bloodline_乾枯大地', '乾枯大地', '黑暗生物/天國神族/乾枯大地'),
    ('bloodline_命運火焰', '命運火焰', '黑暗生物/天國神族/命運火焰'),
    ('bloodline_息吹暴風', '息吹暴風', '黑暗生物/天國神族/息吹暴風'),
    ('bloodline_天國神族_總綱', '天國神族（總綱）', '黑暗生物/天國神族/總綱'),
    ('bloodline_荒狂電光', '荒狂電光', '黑暗生物/天國神族/荒狂電光'),
]

# 每檔建檔模式
KIND = {
    'bloodline_不死者': 'undead',
    'bloodline_四季契約': 'contract',
    'bloodline_種族契約': 'contract',
    'bloodline_仙靈技能樹_總綱': 'prose_skilltree',
    'bloodline_通用契約': 'contract',
    'bloodline_元素精靈': 'xianling',
    'bloodline_妖精仙子': 'xianling',
    'bloodline_歐葛饕餮': 'xianling',
    'bloodline_仙靈_總綱': 'xianling_outline',
    'bloodline_化龍祕術': 'levels',
    'bloodline_喪屍': 'zombie',
    'bloodline_噬血狂襲吸血鬼': 'vampire',
    'bloodline_夜之君': 'nightlord',
    'bloodline_乾枯大地': 'tianguo',
    'bloodline_命運火焰': 'tianguo',
    'bloodline_息吹暴風': 'tianguo',
    'bloodline_天國神族_總綱': 'prose_tianguo',
    'bloodline_荒狂電光': 'tianguo',
}

CFG = {
    'bloodline_四季契約': {'schools': ['暫春', '永春', '暫夏', '永夏', '暫秋', '永秋', '暫冬', '永冬']},
    'bloodline_種族契約': {'schools': ['元素', '虛榮', '岩石']},
    'bloodline_通用契約': {'schools': ['夢境', '歸路', '煙塵', '黑暗', '鏡像']},
    'bloodline_元素精靈': {'auto_features': True, 'prereq_num': 1, 'ignore_nums': [2],
                        'title_first': False, 'essence': '黑暗生物'},
    'bloodline_妖精仙子': {'auto_features': True, 'prereq_num': 1, 'ignore_nums': [2],
                        'title_first': False, 'essence': '黑暗生物'},
    'bloodline_歐葛饕餮': {'auto_features': True, 'prereq_num': 1, 'ignore_nums': [2],
                        'title_first': False, 'essence': '黑暗生物'},
    'bloodline_仙靈_總綱': {'intro_as_summary': True, 'aliases': {'D': {'幻想生靈': '幻象生靈'}},
                         'level_tail': {18: '分支'}, 'essence': '黑暗生物'},
    'bloodline_化龍祕術': {},
    'bloodline_喪屍': {'pre_prose': {'起源': [5, 6, 7, 8]}, 'skip_text_nums': [143]},
    'bloodline_噬血狂襲吸血鬼': {'extras_names': ['血液魔儲']},
    'bloodline_夜之君': {'extras_names': ['蒼血轉 化']},
    'bloodline_乾枯大地': {'essence': '特異本質'},
    'bloodline_命運火焰': {'essence': '特異本質'},
    'bloodline_息吹暴風': {'essence': '特異本質'},
    'bloodline_荒狂電光': {'essence': '特異本質'},
}

USED = set()
ENTRIES = []


def norm(t):
    t = t.replace('\r\n', '\n').replace('\r', '\n')
    t = re.sub(r'[ \t\u3000]*\n[ \t\u3000]*', ' ', t)
    return t.strip()


def strip_spaces(s):
    return re.sub(r'\s+', '', s)


def strip_marker(s):
    s = s.strip()
    while True:
        m = re.search(r'\s*（[^（）]*）\s*$', s)
        if not m:
            break
        inner = m.group(0)
        if '特性' in inner or '提升' in inner:
            s = s[:m.start()].strip()
        else:
            break
    return s


UPGRADE_RE = re.compile(r'^提升[^－—\-–―]*?[－—\-–―]+\s*')


def trait_base(name):
    s = strip_marker(name)
    s = UPGRADE_RE.sub('', s)
    return strip_spaces(s)


def header_base(header):
    s = strip_marker(header)
    s = UPGRADE_RE.sub('', s)
    return strip_spaces(s)


def load(rel):
    global USED, ENTRIES
    raw = R.parse_blocks(SRC + rel)
    strays = R.parse_strays(SRC + rel)
    by_anchor = {}
    for s in strays:
        by_anchor.setdefault(s[0], []).append(norm(s[3]))
    entries = []
    for x in by_anchor.get(0, []):
        entries.append({'num': 0, 'text': x, 'stray': True})
    for n, _off, t in raw:
        entries.append({'num': n, 'text': norm(t), 'stray': False})
        for x in by_anchor.get(n, []):
            entries.append({'num': n, 'text': x, 'stray': True})
    USED = set()
    ENTRIES = entries
    return entries


def mark(i):
    USED.add(i)


def join(idxs):
    return '\n\n'.join(ENTRIES[i]['text'] for i in idxs if ENTRIES[i]['text']).strip()


LEVEL_HDR = re.compile(r'^([DCBAS])\s*(?:級\s*)?(?:[：:]\s*(.*))?$')
LV_FIELD = re.compile(r'^\s*(屬性|能量池|能量|技能樹|特性|特殊|描述|價格|前提|需要)\s*[：:；;]\s*(.*)$')
PRE_FIELD = re.compile(r'^\s*(本質|前提|限定|作者|原典|特殊|描述|總描述)\s*[：:]\s*(.*)$')
COLON_RE = re.compile(r'^\s*([^：:]{1,30}?)\s*[：:]')
FIELD_NAMES = ('屬性', '能量池', '能量', '技能樹', '特性', '特殊', '描述', '價格',
               '前提', '需要', '本質')

RANK_WORDS = ('雙特性', '三特性', '四特性', '五特性', '雙正特性一負特性', '正負特性',
              '負特性', '一負特性', '雙負特性', '開啓', '雙属性', '正特性')


def parse_trait(raw):
    raw = raw.strip().rstrip('。．.；; ')
    rank, name = '無', raw
    m = re.search(r'（([^（）]*)）\s*$', raw)
    if m:
        inner = m.group(1)
        if '特性' in inner or '提升' in inner:
            rank, name = inner, raw[:m.start()].strip()
    if rank == '無':
        m2 = re.match(r'^提升\s*([^－—\-–―]*?)\s*[－—\-–―]+\s*(.+)$', raw)
        if m2:
            mid = m2.group(1).strip()
            if mid in RANK_WORDS:
                rank = mid
    return {'name': name, 'rank': rank}


def parse_traits(value):
    out = []
    for chunk in re.split(r'[，,、]', value):
        for raw in re.split(r'(?<=）)\s+(?=\S)', chunk.strip()):
            raw = raw.strip()
            if raw:
                out.append(parse_trait(raw))
    return out


def find_level_indices(start, end):
    out = []
    for i in range(start, end):
        m = LEVEL_HDR.match(ENTRIES[i]['text'])
        if m:
            out.append((i, m.group(1)))
    return out


def is_feature_start(t, traits, level, cfg):
    m = COLON_RE.match(t)
    if not m:
        return False
    nm = m.group(1).strip()
    if nm in FIELD_NAMES:
        return False
    if nm in cfg.get('extras_names', []):
        return True
    for tr in traits:
        if strip_spaces(nm) == strip_spaces(tr['name']):
            return True
        if header_base(nm) == trait_base(tr['name']):
            return True
    alias = cfg.get('aliases', {}).get(level, {})
    for fname, tname in alias.items():
        if strip_spaces(nm) == strip_spaces(fname) and strip_spaces(tname) in strip_spaces(
                ' '.join(tr['name'] for tr in traits)):
            return True
    if cfg.get('auto_features') and len(nm) <= 8 and not re.search(r'\s', nm):
        return True
    return False


def parse_span(level, header_idx, span, cfg, label=None, branch=None, note=None):
    """解析一個等級（或分支）的 span，回傳 (row, features, extras)。"""
    hdr = ENTRIES[header_idx]['text']
    if label is None:
        label = hdr
    traits = []
    for i in span:
        m = LV_FIELD.match(ENTRIES[i]['text'])
        if m and m.group(1) == '特性':
            traits = parse_traits(m.group(2))
            break
    row = {'level': level, 'label': label, 'price': None, 'pool': None,
           'trees': [], 'traits': traits, 'special': None, 'text': None}
    if branch is not None:
        row['branch'] = branch
    feats = []
    cur = None
    seen = False
    desc = []
    tail_prose = {}
    for i in span:
        t = ENTRIES[i]['text']
        if ENTRIES[i]['num'] in cfg.get('skip_text_nums', []):
            continue
        if ENTRIES[i]['num'] in cfg.get('level_tail', {}):
            tail_prose[ENTRIES[i]['num']] = t
            continue
        if not seen:
            m = LV_FIELD.match(t)
            if m:
                lab, val = m.group(1), m.group(2).strip()
                if lab == '屬性':
                    row['attributes'] = val
                elif lab in ('能量池', '能量'):
                    row['pool'] = None if val == '無' else val
                elif lab == '技能樹':
                    row['trees'] = [] if val == '無' else [val]
                elif lab == '特性':
                    pass
                elif lab == '特殊':
                    row['special'] = None if val == '無' else val
                elif lab == '價格':
                    row['price'] = val
                elif lab in ('前提', '需要'):
                    note = val if note is None else note + '\n\n' + val
                elif lab == '描述':
                    desc.append(val)
                continue
            if is_feature_start(t, traits, level, cfg):
                seen = True
                m = COLON_RE.match(t)
                cur = {'idx': i, 'header': m.group(1).strip(), 'text': t[m.end():].strip()}
                feats.append(cur)
                continue
            if ENTRIES[i]['num'] in cfg.get('level_tail', {}):
                tail_prose[ENTRIES[i]['num']] = t
                continue
            desc.append(t)
        else:
            if is_feature_start(t, traits, level, cfg):
                m = COLON_RE.match(t)
                cur = {'idx': i, 'header': m.group(1).strip(), 'text': t[m.end():].strip()}
                feats.append(cur)
            elif cur is not None:
                cur['text'] = (cur['text'] + '\n\n' + t) if cur['text'] else t
    row['text'] = '\n\n'.join([d for d in desc if d]).strip() or None
    if note is not None:
        row['note'] = note

    # trait ↔ feature 配對
    assigned = {}
    used_f = set()
    alias = cfg.get('aliases', {}).get(level, {})
    for ti, tr in enumerate(traits):
        for fi, f in enumerate(feats):
            if fi in used_f:
                continue
            if strip_spaces(f['header']) == strip_spaces(tr['name']):
                assigned[ti] = fi
                used_f.add(fi)
                break
    for ti, tr in enumerate(traits):
        if ti in assigned:
            continue
        b = trait_base(tr['name'])
        for fi, f in enumerate(feats):
            if fi in used_f:
                continue
            if header_base(f['header']) == b:
                assigned[ti] = fi
                used_f.add(fi)
                break
    for ti, tr in enumerate(traits):
        if ti in assigned:
            continue
        for fname, tname in alias.items():
            if strip_spaces(tname) not in strip_spaces(tr['name']):
                continue
            for fi, f in enumerate(feats):
                if fi in used_f:
                    continue
                if strip_spaces(f['header']) == strip_spaces(fname):
                    assigned[ti] = fi
                    used_f.add(fi)
                    break

    features, extras, placeholders = [], [], []
    for ti, tr in enumerate(traits):
        if ti in assigned:
            text = feats[assigned[ti]]['text'].strip()
        else:
            placeholders.append((level, tr['name']))
            text = tr['name']
        features.append({'name': tr['name'], 'level': level, 'rank': tr['rank'], 'text': text})
    for fi, f in enumerate(feats):
        if fi in used_f:
            continue
        extras.append((level, f['header']))
        features.append({'name': f['header'], 'level': level, 'rank': '無',
                         'text': f['text'].strip()})
    return row, features, extras, placeholders, tail_prose


def parse_head(first_idx, cfg):
    essence = cfg.get('essence')
    prereq = None
    summary = []
    prose = []
    in_desc = False
    name_seen = False
    prose_blocks = cfg.get('pre_prose', {})
    prose_map = {}
    for i in range(0, first_idx):
        t = ENTRIES[i]['text']
        num = ENTRIES[i]['num']
        if i == 0 and cfg.get('title_first', True):
            mark(i)
            continue
        handled = False
        for ptitle, nums in prose_blocks.items():
            if num in nums:
                prose_map.setdefault(ptitle, []).append(i)
                handled = True
                break
        if handled:
            mark(i)
            continue
        if num in cfg.get('ignore_nums', []):
            mark(i)
            continue
        if num == cfg.get('prereq_num'):
            prereq = t
            mark(i)
            continue
        m = PRE_FIELD.match(t)
        if m:
            lab, val = m.group(1), m.group(2).strip()
            if lab == '本質':
                essence = val
            elif lab in ('前提', '限定'):
                prereq = val
            elif lab in ('原典', '特殊', '作者'):
                prose.append({'kind': 'prose', 'title': lab, 'text': val})
            elif lab in ('描述', '總描述'):
                summary.append(val)
                in_desc = True
            mark(i)
            continue
        if cfg.get('intro_as_summary'):
            summary.append(t)
            mark(i)
            continue
        if not name_seen and strip_spaces(t) == strip_spaces(cfg.get('_name', '')):
            name_seen = True
            mark(i)
            continue
        if in_desc:
            summary.append(t)
            mark(i)
            continue
        prose.append({'kind': 'prose', 'title': '說明', 'text': t})
        mark(i)
    for ptitle, nums in prose_blocks.items():
        idxs = prose_map.get(ptitle, [])
        if not idxs:
            continue
        # 若首段即為標題本身（等於 ptitle），當作標題使用
        body = []
        for i in idxs:
            t = ENTRIES[i]['text']
            if strip_spaces(t).rstrip('：:') == strip_spaces(ptitle):
                continue
            body.append(t)
            mark(i)
        if body:
            prose.append({'kind': 'prose', 'title': ptitle, 'text': '\n\n'.join(body)})
    return essence, prereq, '\n\n'.join([s for s in summary if s]).strip(), prose


def parse_skills(start, end, sec_defs, excluded=()):
    """以『價格：』定位技能起點。sec_defs: [(start_idx, level, title)]"""
    excluded = set(excluded)
    idxs = [i for i in range(start, end) if i not in excluded]
    sec_starts = sorted(sec_defs, key=lambda x: x[0])
    skills_sections, prose = [], []
    for si, (sstart, level, title) in enumerate(sec_starts):
        send = sec_starts[si + 1][0] if si + 1 < len(sec_starts) else end
        sub = [i for i in idxs if sstart < i < send]
        if not sub:
            continue
        mark(sstart)
        # 找技能起點
        starts = []
        for k, i in enumerate(sub):
            if re.match(r'^\s*價格\s*[：:]', ENTRIES[i]['text']):
                p = k - 1
                while p >= 0 and SKILL_FIELD_RE.match(ENTRIES[sub[p]]['text']):
                    p -= 1
                if p >= 0:
                    starts.append(p)
        starts = sorted(set(starts))
        # 段首至第一個技能前 = 說明
        first = starts[0] if starts else len(sub)
        intro = sub[:first]
        if intro:
            intro_text = '\n\n'.join(ENTRIES[i]['text'] for i in intro if ENTRIES[i]['text']).strip()
            if intro_text:
                prose.append({'kind': 'prose', 'title': title + '（說明）', 'text': intro_text})
            for i in intro:
                mark(i)
        items = []
        for k, s in enumerate(starts):
            e = starts[k + 1] if k + 1 < len(starts) else len(sub)
            seg = sub[s:e]
            for i in seg:
                mark(i)
            item = parse_skill_item(seg, level)
            items.append(item)
        if items:
            skills_sections.append({'kind': 'skills', 'title': title, 'items': items})
    return skills_sections, prose


SKILL_FIELD_RE = re.compile(
    r'^\s*(價格|動作|能耗|消耗|射程|目標|範圍|持續|描述|效果|前提|關鍵字|本質|被動|增幅|升級|進化|研發|選開|特殊|材料|成分|注|備註|先決)\s*[：:]\s*(.*)$')

SKILL_FIELD_MAP = {
    '價格': 'price', '動作': 'action', '能耗': 'cost', '消耗': 'cost', '射程': 'range',
    '目標': 'target', '範圍': 'area', '持續': 'duration', '描述': 'text', '效果': 'effect',
    '前提': 'prerequisite', '先決': 'prerequisite',
}


def parse_skill_item(seg, level):
    item = {
        'name': ENTRIES[seg[0]]['text'].strip(), 'level': level, 'price': None, 'action': None,
        'cost': None, 'dc': None, 'range': None, 'area': None, 'target': None,
        'duration': None, 'text': None, 'effect': None, 'note': None,
        'prerequisite': None, 'produces': None,
    }
    current = None
    for i in seg[1:]:
        t = ENTRIES[i]['text']
        m = SKILL_FIELD_RE.match(t)
        if m:
            lab, val = m.group(1), m.group(2).strip()
            if lab == '關鍵字':
                item['note'] = t
                current = None
                continue
            key = SKILL_FIELD_MAP.get(lab)
            if key:
                if val:
                    item[key] = (item[key] + '\n\n' + val) if item[key] else val
                current = key if val else None
                continue
            # 其餘（本質/被動/增幅/升級/進化/研發/選開/特殊/材料/成分/注/備註）
            add = t
            item['effect'] = (item['effect'] + '\n\n' + add) if item['effect'] else add
            current = 'effect'
            continue
        if current in ('text', 'effect', 'prerequisite'):
            item[current] = (item[current] + '\n\n' + t) if item[current] else t
        else:
            item['effect'] = (item['effect'] + '\n\n' + t) if item['effect'] else t
            current = 'effect'
    for key in ('text', 'effect'):
        if item[key] is not None:
            item[key] = item[key].strip() or None
    return item


CONTRACT_FIELD_RE = re.compile(
    r'^\s*(威力值|施展時間|消耗|成分|射程|目標|範圍|持續|描述|效果|增幅|研發|材料|特殊|先決|升級|進化)\s*[：:]\s*(.*)$')


def parse_contract_item(seg, level):
    name = re.sub(r'^\d+\s*級\s*[：:]\s*', '', ENTRIES[seg[0]]['text']).strip()
    item = {
        'name': name, 'level': level, 'price': None, 'action': None,
        'cost': None, 'dc': None, 'range': None, 'area': None, 'target': None,
        'duration': None, 'text': None, 'effect': None, 'note': None,
        'prerequisite': None, 'produces': None,
    }
    current = None
    for i in seg[1:]:
        t = ENTRIES[i]['text']
        m = CONTRACT_FIELD_RE.match(t)
        if m:
            lab, val = m.group(1), m.group(2).strip()
            if lab == '威力值':
                item['power'] = val
                current = None
            elif lab == '施展時間':
                item['action'] = val
                current = None
            elif lab == '消耗':
                item['cost'] = val
                current = None
            elif lab == '成分':
                item['components'] = val
                current = None
            elif lab == '射程':
                item['range'] = val
                current = None
            elif lab == '目標':
                item['target'] = val
                current = None
            elif lab == '範圍':
                item['area'] = val
                current = None
            elif lab == '持續':
                item['duration'] = val
                current = None
            elif lab == '描述':
                item['text'] = (item['text'] + '\n\n' + val) if item['text'] else val
                current = 'text'
            elif lab == '效果':
                item['effect'] = (item['effect'] + '\n\n' + val) if item['effect'] else val
                current = 'effect'
            elif lab == '先決':
                item['prerequisite'] = (item['prerequisite'] + '\n\n' + t) if item['prerequisite'] else t
                current = 'prerequisite'
            else:
                item['effect'] = (item['effect'] + '\n\n' + t) if item['effect'] else t
                current = 'effect'
            continue
        if current in ('text', 'effect', 'prerequisite'):
            item[current] = (item[current] + '\n\n' + t) if item[current] else t
        else:
            item['effect'] = (item['effect'] + '\n\n' + t) if item['effect'] else t
            current = 'effect'
    for key in ('text', 'effect'):
        if item[key] is not None:
            item[key] = item[key].strip() or None
    return item


def build_contract(id_, name, rel):
    entries = load(rel)
    cfg = CFG.setdefault(id_, {})
    schools = cfg['schools']
    # 找各校 section
    heads = []
    for i, e in enumerate(entries):
        t = strip_spaces(e['text']).rstrip('：:')
        if e['text'].strip().endswith(('：', ':')) and t in schools:
            heads.append((i, t))
    skills_sections = []
    for hi, (idx, school) in enumerate(heads):
        end = heads[hi + 1][0] if hi + 1 < len(heads) else len(entries)
        mark(idx)
        starts = []
        for i in range(idx + 1, end):
            if re.match(r'^\d+\s*級\s*[：:]\s*\S', entries[i]['text']):
                starts.append(i)
        items = []
        for k, s in enumerate(starts):
            e = starts[k + 1] if k + 1 < len(starts) else end
            seg = list(range(s, e))
            for i in seg:
                mark(i)
            item = parse_contract_item(seg, re.match(r'^(\d+)\s*級', entries[s]['text']).group(1) + ' 級')
            items.append(item)
        # 校內非技能段（理論上無）
        if items:
            skills_sections.append({'kind': 'skills', 'title': school, 'items': items})
    data = make_data(id_, name, rel, cfg.get('essence', '黑暗生物'), None, '', skills_sections,
                     extra_prose=[])
    return data, stats(data, entries)


def build_levels_file(id_, name, rel, end_num, first_num=None, extra_skills=False):
    entries = load(rel)
    cfg = CFG.setdefault(id_, {})
    cfg['_name'] = name
    first_idx = None
    for i, e in enumerate(entries):
        if first_num is not None and e['num'] < first_num:
            continue
        if LEVEL_HDR.match(e['text']):
            first_idx = i
            break
    end_idx = len(entries)
    if end_num is not None:
        for i, e in enumerate(entries):
            if e['num'] >= end_num:
                end_idx = i
                break
    essence, prereq, summary, pre_prose = parse_head(first_idx, cfg)
    hdrs = find_level_indices(first_idx, end_idx)
    rows, features, extras, placeholders = [], [], [], []
    tail_prose = []
    for hi, (hidx, lv) in enumerate(hdrs):
        mark(hidx)
        end = hdrs[hi + 1][0] if hi + 1 < len(hdrs) else end_idx
        span = list(range(hidx + 1, end))
        row, feats, ex, ph, tp = parse_span(lv, hidx, span, cfg)
        for i in span:
            mark(i)
        rows.append(row)
        features.extend(feats)
        extras.extend(ex)
        placeholders.extend(ph)
        for num, t in tp.items():
            tail_prose.append({'kind': 'prose', 'title': cfg['level_tail'][num], 'text': t})
    sections = []
    if rows:
        sections.append({'kind': 'levels', 'title': '主體等級', 'rows': rows})
    if features:
        sections.append({'kind': 'features', 'title': '特性詳述', 'items': features})
    sections.extend(tail_prose)
    data = make_data(id_, name, rel, essence, prereq, summary, sections, extra_prose=pre_prose)
    return data, stats(data, entries)


def make_data(id_, name, rel, essence, prereq, summary, sections, extra_prose=None,
              attachments=None):
    secs = list(sections)
    if attachments:
        secs.append({'kind': 'attachments', 'title': '附件', 'items': attachments})
    for p in (extra_prose or []):
        secs.append(p)
    return {
        'schema': 'uhtrpg-resource/1', 'id': id_, 'type': '血統', 'name': name,
        'source': SRC + rel, 'essence': essence, 'prerequisite': prereq,
        'oncePrice': None, 'summary': summary, 'sections': secs, 'notes': [],
    }


def stats(data, entries):
    return {
        'blocks': len(entries),
        'unused': [entries[i]['text'][:40] + ('…' if len(entries[i]['text']) > 40 else '')
                   for i in sorted(set(range(len(entries))) - USED)],
        'summary_chars': len(data['summary']),
        'sections': [{'kind': s['kind'], 'title': s.get('title'),
                      'n': len(s.get('rows', s.get('items', [])))} for s in data['sections']],
    }


# ---------------------------------------------------------------- special files

def build_xianling(id_, name, rel):
    entries = load(rel)
    cfg = CFG.setdefault(id_, {})
    cfg['_name'] = name
    first_idx = None
    for i, e in enumerate(entries):
        if LEVEL_HDR.match(e['text']):
            first_idx = i
            break
    end_idx = len(entries)
    essence, prereq, summary, pre_prose = parse_head(first_idx, cfg)
    hdrs = find_level_indices(first_idx, end_idx)
    rows, features, extras, placeholders = [], [], [], []
    tail_prose = []
    for hi, (hidx, lv) in enumerate(hdrs):
        mark(hidx)
        end = hdrs[hi + 1][0] if hi + 1 < len(hdrs) else end_idx
        span = list(range(hidx + 1, end))
        row, feats, ex, ph, tp = parse_span(lv, hidx, span, cfg)
        for i in span:
            mark(i)
        rows.append(row)
        features.extend(feats)
        extras.extend(ex)
        placeholders.extend(ph)
        for num, t in tp.items():
            tail_prose.append({'kind': 'prose', 'title': cfg['level_tail'][num], 'text': t})
    sections = []
    if rows:
        sections.append({'kind': 'levels', 'title': '主體等級', 'rows': rows})
    if features:
        sections.append({'kind': 'features', 'title': '特性詳述', 'items': features})
    data = make_data(id_, name, rel, essence, prereq, summary, sections,
                     extra_prose=pre_prose + tail_prose)
    return data, stats(data, entries)


def build_zombie(id_, name, rel):
    entries = load(rel)
    cfg = CFG.setdefault(id_, {})
    cfg['_name'] = name
    first_idx = None
    for i, e in enumerate(entries):
        if LEVEL_HDR.match(e['text']):
            first_idx = i
            break
    essence, prereq, summary, pre_prose = parse_head(first_idx, cfg)
    BRANCH = ('力量型', '敏捷型', '耐力型')
    # 等級標題索引
    lv_heads = []
    for i in range(first_idx, len(entries)):
        m = LEVEL_HDR.match(entries[i]['text'])
        if m:
            lv_heads.append((i, m.group(1)))
    rows, features, extras, placeholders = [], [], [], []
    route_prose = []
    S_ROW_LABEL = None
    for hi, (hidx, lv) in enumerate(lv_heads):
        mark(hidx)
        end = lv_heads[hi + 1][0] if hi + 1 < len(lv_heads) else len(entries)
        br_idx = []
        for i in range(hidx + 1, end):
            if lv != 'S' and entries[i]['text'].strip() in BRANCH:
                br_idx.append(i)
        if lv != 'S' and br_idx:
            # 共同說明
            shared = list(range(hidx + 1, br_idx[0]))
            if shared:
                txt = join(shared)
                if txt:
                    route_prose.append({'kind': 'prose', 'title': lv + ' 級路線', 'text': txt})
                for i in shared:
                    mark(i)
            for bi, b in enumerate(br_idx):
                bname = entries[b]['text'].strip()
                bend = br_idx[bi + 1] if bi + 1 < len(br_idx) else end
                mark(b)
                span = list(range(b + 1, bend))
                label = lv + ' 級：' + bname
                row, feats, ex, ph, tp = parse_span(lv, b, span, cfg, label=label, branch=bname)
                for i in span:
                    mark(i)
                rows.append(row)
                features.extend(feats)
                extras.extend(ex)
                placeholders.extend(ph)
        else:
            span = list(range(hidx + 1, end))
            row, feats, ex, ph, tp = parse_span(
                lv, hidx, span, cfg, label=('S 級：暴君' if lv == 'S' else None))
            for i in span:
                mark(i)
            rows.append(row)
            features.extend(feats)
            extras.extend(ex)
            placeholders.extend(ph)
    sections = [{'kind': 'levels', 'title': '主體等級', 'rows': rows},
                {'kind': 'features', 'title': '特性詳述', 'items': features}]
    data = make_data(id_, name, rel, essence, prereq, summary, sections,
                     extra_prose=pre_prose + route_prose)
    return data, stats(data, entries)


def build_vampire(id_, name, rel):
    entries = load(rel)
    cfg = CFG.setdefault(id_, {})
    cfg['_name'] = name
    first_idx = next(i for i, e in enumerate(entries) if LEVEL_HDR.match(e['text']))
    # levels 區到 block 63（血量）前
    end_idx = next(i for i, e in enumerate(entries) if e['num'] >= 63)
    essence, prereq, summary, pre_prose = parse_head(first_idx, cfg)
    hdrs = find_level_indices(first_idx, end_idx)
    rows, features, extras, placeholders = [], [], [], []
    for hi, (hidx, lv) in enumerate(hdrs):
        mark(hidx)
        end = hdrs[hi + 1][0] if hi + 1 < len(hdrs) else end_idx
        span = list(range(hidx + 1, end))
        row, feats, ex, ph, tp = parse_span(lv, hidx, span, cfg)
        for i in span:
            mark(i)
        rows.append(row)
        features.extend(feats)
        extras.extend(ex)
        placeholders.extend(ph)
    sections = [{'kind': 'levels', 'title': '主體等級', 'rows': rows},
                {'kind': 'features', 'title': '特性詳述', 'items': features}]
    # 規則段
    def num_idx(num):
        return next(i for i, e in enumerate(entries) if e['num'] >= num)
    rules = []
    for title, a, b, skip in [('血量', 63, 75, 1), ('眷獸', 75, 86, 0),
                              ('技能樹', 86, 88, 0)]:
        idxs = list(range(num_idx(a), num_idx(b)))
        detail = idxs[skip:]
        body = join(detail)
        if body:
            rules.append({'kind': 'prose', 'title': title, 'text': body})
        for i in idxs:
            mark(i)
    # 眷獸強化
    a, b = num_idx(232), num_idx(235)
    body = join(list(range(a + 1, b)))
    rules.append({'kind': 'prose', 'title': '眷獸強化', 'text': body})
    for i in range(a, b):
        mark(i)
    # skills
    secs_def = []
    for num, lv, title in [(88, 'D', 'D級噬血狂襲吸血鬼'), (161, 'C', 'C級噬血狂襲吸血鬼'),
                           (189, 'B', 'B級噬血狂襲吸血鬼'),
                           (235, 'D', 'D級噬血狂襲吸血鬼的眷獸技能樹'),
                           (275, 'C', 'C級噬血狂襲吸血鬼的眷獸技能樹'),
                           (315, 'B', 'B級噬血狂襲吸血鬼的眷獸技能樹')]:
        secs_def.append((num_idx(num), lv, entries[num_idx(num)]['text'].rstrip('：:').strip()))
    skill_secs, skill_prose = parse_skills(num_idx(88), len(entries), secs_def)
    sections.extend(skill_secs)
    prose = pre_prose + rules + skill_prose
    data = make_data(id_, name, rel, essence, prereq, summary, sections, extra_prose=prose)
    return data, stats(data, entries)


def build_nightlord(id_, name, rel):
    entries = load(rel)
    cfg = CFG.setdefault(id_, {})
    cfg['_name'] = name
    first_idx = next(i for i, e in enumerate(entries) if LEVEL_HDR.match(e['text']))
    end_idx = next(i for i, e in enumerate(entries) if e['num'] >= 55)
    essence, prereq, summary, pre_prose = parse_head(first_idx, cfg)
    hdrs = find_level_indices(first_idx, end_idx)
    rows, features, extras, placeholders = [], [], [], []
    for hi, (hidx, lv) in enumerate(hdrs):
        mark(hidx)
        end = hdrs[hi + 1][0] if hi + 1 < len(hdrs) else end_idx
        span = list(range(hidx + 1, end))
        row, feats, ex, ph, tp = parse_span(lv, hidx, span, cfg)
        for i in span:
            mark(i)
        rows.append(row)
        features.extend(feats)
        extras.extend(ex)
        placeholders.extend(ph)
    sections = [{'kind': 'levels', 'title': '主體等級', 'rows': rows},
                {'kind': 'features', 'title': '特性詳述', 'items': features}]
    def num_idx(num):
        return next(i for i, e in enumerate(entries) if e['num'] >= num)
    # 武器規格
    att_ranges = [(80, 88, '血鍛武器 - 劍'), (113, 121, '血鍛武器 - 重劍'),
                  (144, 152, '血鍛武器 - 短劍'), (168, 176, '血鍛武器 - 槍'),
                  (199, 207, '血鍛武器 - 戰錘')]
    attachments = []
    excluded = set()
    for a, b, nm in att_ranges:
        aidx, bidx = num_idx(a), num_idx(b)
        idxs = list(range(aidx, bidx))
        excluded.update(idxs)
        attachments.append({'name': nm, 'relation': '技能召喚的武器規格',
                            'text': join(idxs)})
        for i in idxs:
            mark(i)
    secs_def = [(num_idx(55), 'C', '蒼血半妖 C 級技能樹'), (num_idx(221), 'B', '蒼血半妖B級技能樹')]
    skill_secs, skill_prose = parse_skills(num_idx(55), len(entries), secs_def, excluded=excluded)
    sections.extend(skill_secs)
    prose = pre_prose + skill_prose
    data = make_data(id_, name, rel, essence, prereq, summary, sections,
                     extra_prose=prose, attachments=attachments)
    return data, stats(data, entries)


def build_tianguo(id_, name, rel):
    entries = load(rel)
    cfg = CFG.setdefault(id_, {})
    cfg['_name'] = name
    first_idx = next(i for i, e in enumerate(entries) if LEVEL_HDR.match(e['text']))
    end_idx = next(i for i, e in enumerate(entries) if e['num'] >= 59)
    essence, prereq, summary, pre_prose = parse_head(first_idx, cfg)
    hdrs = find_level_indices(first_idx, end_idx)
    rows, features, extras, placeholders = [], [], [], []
    for hi, (hidx, lv) in enumerate(hdrs):
        mark(hidx)
        end = hdrs[hi + 1][0] if hi + 1 < len(hdrs) else end_idx
        span = list(range(hidx + 1, end))
        row, feats, ex, ph, tp = parse_span(lv, hidx, span, cfg)
        for i in span:
            mark(i)
        rows.append(row)
        features.extend(feats)
        extras.extend(ex)
        placeholders.extend(ph)
    sections = [{'kind': 'levels', 'title': '主體等級', 'rows': rows},
                {'kind': 'features', 'title': '特性詳述', 'items': features}]
    def num_idx(num):
        return next(i for i, e in enumerate(entries) if e['num'] >= num)
    secs_def = []
    for i in range(num_idx(59), len(entries)):
        t = entries[i]['text'].strip()
        m = re.match(r'^([DCBAS])\s*級\s*[：:]?\s*$', t) or re.match(r'^([DCBAS])\s*級[^：:]*技能樹\s*[：:]?\s*$', t)
        if m:
            secs_def.append((i, m.group(1), t.rstrip('：:').strip()))
    skill_secs, skill_prose = parse_skills(num_idx(59), len(entries), secs_def)
    sections.extend(skill_secs)
    prose = pre_prose + skill_prose
    data = make_data(id_, name, rel, essence, prereq, summary, sections, extra_prose=prose)
    return data, stats(data, entries)


def build_undead(id_, name, rel):
    entries = load(rel)
    cfg = CFG.setdefault(id_, {})
    cfg['_name'] = name
    first_idx = next(i for i, e in enumerate(entries) if LEVEL_HDR.match(e['text']))
    end_idx = next(i for i, e in enumerate(entries) if e['num'] >= 37)
    essence, prereq, summary, pre_prose = parse_head(first_idx, cfg)
    hdrs = find_level_indices(first_idx, end_idx)
    rows, features, extras, placeholders = [], [], [], []
    for hi, (hidx, lv) in enumerate(hdrs):
        mark(hidx)
        end = hdrs[hi + 1][0] if hi + 1 < len(hdrs) else end_idx
        span = list(range(hidx + 1, end))
        row, feats, ex, ph, tp = parse_span(lv, hidx, span, cfg)
        for i in span:
            mark(i)
        rows.append(row)
        features.extend(feats)
        extras.extend(ex)
        placeholders.extend(ph)
    sections = [{'kind': 'levels', 'title': '主體等級', 'rows': rows},
                {'kind': 'features', 'title': '特性詳述', 'items': features}]
    # 附件：血之燼（游離段 + 37..83）
    att_idx = [i for i in range(end_idx, len(entries))]
    att_text = join(att_idx)
    for i in att_idx:
        mark(i)
    attachments = [{'name': '血之燼', 'relation': '血統附屬成長武器', 'text': att_text}]
    data = make_data(id_, name, rel, essence, prereq, summary, sections,
                     extra_prose=pre_prose, attachments=attachments)
    return data, stats(data, entries)


def build_prose_skilltree(id_, name, rel):
    entries = load(rel)
    cfg = CFG.setdefault(id_, {})
    prose = []
    # 特殊規則仙境
    head1 = entries[0]['text'].rstrip('：:').strip()
    body = join(list(range(1, 3)))
    prose.append({'kind': 'prose', 'title': head1, 'text': body})
    for i in range(0, 3):
        mark(i)
    # 契約
    t4 = entries[3]['text']
    m = re.match(r'^契約\s*[：:]\s*(.*)$', t4)
    text = '\n\n'.join([m.group(1)] + [entries[i]['text'] for i in range(4, 9)])
    prose.append({'kind': 'prose', 'title': '契約', 'text': text})
    for i in range(3, 9):
        mark(i)
    # 教派
    t10 = entries[9]['text']
    m = re.match(r'^教派\s*[：:]\s*(.*)$', t10)
    text = '\n\n'.join([m.group(1)] + [entries[i]['text'] for i in range(10, len(entries))])
    prose.append({'kind': 'prose', 'title': '教派', 'text': text})
    for i in range(9, len(entries)):
        mark(i)
    data = make_data(id_, name, rel, '黑暗生物', None, '', [], extra_prose=prose)
    return data, stats(data, entries)


def build_prose_tianguo(id_, name, rel):
    entries = load(rel)
    summary = join(list(range(2, 6)))
    for i in range(0, 6):
        mark(i)
    text = join([6] + list(range(8, len(entries))))
    for i in [6] + list(range(8, len(entries))):
        mark(i)
    mark(7)
    prose = [{'kind': 'prose', 'title': '總述', 'text': text}]
    data = make_data(id_, name, rel, '特異本質', None, summary, [], extra_prose=prose)
    return data, stats(data, entries)


def build(id_, name, rel):
    kind = KIND[id_]
    if kind == 'contract':
        return build_contract(id_, name, rel)
    if kind == 'xianling':
        return build_xianling(id_, name, rel)
    if kind == 'zombie':
        return build_zombie(id_, name, rel)
    if kind == 'vampire':
        return build_vampire(id_, name, rel)
    if kind == 'nightlord':
        return build_nightlord(id_, name, rel)
    if kind == 'tianguo':
        return build_tianguo(id_, name, rel)
    if kind == 'undead':
        return build_undead(id_, name, rel)
    if kind == 'prose_skilltree':
        return build_prose_skilltree(id_, name, rel)
    if kind == 'prose_tianguo':
        return build_prose_tianguo(id_, name, rel)
    if kind == 'xianling_outline':
        return build_levels_file(id_, name, rel, end_num=None)
    if kind == 'levels':
        return build_levels_file(id_, name, rel, end_num=None)
    raise ValueError(kind)


def dump(path, data):
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    allstats = {}
    for id_, name, rel in FILES:
        data, st = build(id_, name, rel)
        path = os.path.join(OUT_DIR, id_ + '.json')
        dump(path, data)
        allstats[id_] = st
        print(id_, '|', json.dumps(st, ensure_ascii=False))
    with io.open(os.path.join(ROOT, 'work', 'rules-research', '_XUEZAO_X10_stats.json'), 'w',
                 encoding='utf-8', newline='\n') as f:
        json.dump(allstats, f, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
