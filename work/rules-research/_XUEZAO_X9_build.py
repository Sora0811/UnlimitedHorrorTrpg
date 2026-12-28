# -*- coding: utf-8 -*-
"""血統批次 X9（18 檔）→ data/bloodline/*.json

玩家文字全部取自原文 blocks（build.rule_digest.parse_blocks；游離段另收 parse_strays），
md-v2 僅互證；程式化抽字，不改字（只去欄位前綴、合併段內換行）。
"""
from __future__ import annotations

import io
import json
import os
import re
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R  # noqa: E402

SRC = '資源/血統/'
OUT_DIR = os.path.join(ROOT, 'data', 'bloodline')

FILES = [
    ('bloodline_迦樓羅', '迦樓羅', '非人類/魔幻本質/神話/迦樓羅'),
    ('bloodline_閻魔', '閻魔', '非人類/魔幻本質/神話/閻魔'),
    ('bloodline_龍魂', '龍魂', '非人類/魔幻本質/神話/龍魂'),
    ('bloodline_三眼族', '三眼族', '非人類/魔幻本質/類人生物/三眼族'),
    ('bloodline_勇者與神魔裔血統', '勇者與神魔裔血統', '非人類/魔幻本質/類人生物/勇者與神魔裔血統'),
    ('bloodline_半人馬', '半人馬', '非人類/魔幻本質/類人生物/半人馬'),
    ('bloodline_吸血鬼獵人', '吸血鬼獵人', '非人類/魔幻本質/類人生物/吸血鬼獵人'),
    ('bloodline_深海娜迦', '深海娜迦', '非人類/魔幻本質/類人生物/深海娜迦'),
    ('bloodline_獸族勇士', '獸族勇士', '非人類/魔幻本質/類人生物/獸族勇士'),
    ('bloodline_矮人', '矮人', '非人類/魔幻本質/類人生物/矮人'),
    ('bloodline_精靈', '精靈', '非人類/魔幻本質/類人生物/精靈'),
    ('bloodline_紅魔族', '紅魔族', '非人類/魔幻本質/類人生物/紅魔族'),
    ('bloodline_羽人', '羽人', '非人類/魔幻本質/類人生物/羽人'),
    ('bloodline_裂魂人', '裂魂人', '非人類/魔幻本質/類人生物/裂魂人'),
    ('bloodline_隱形刺客_力丸', '隱形刺客_力丸', '非人類/魔幻本質/類人生物/隱形刺客_力丸'),
    ('bloodline_雅娜斯特', '雅娜斯特', '非人類/魔幻本質/類人生物/雅娜斯特'),
    ('bloodline_魔女', '魔女', '非人類/魔幻本質/類人生物/魔女'),
    ('bloodline_黑暗精靈', '黑暗精靈', '非人類/魔幻本質/類人生物/黑暗精靈'),
]

CFG = {
    'bloodline_龍魂': {
        'levels_end_num': 19,
        'skill_trees': [19, 27, 47],
        'feature_aliases': {
            'D': {'龍魂寄體': '龍魂加護'},
            'C': {'龍鱗鐵筋': '鱗皮化龍（提升）――龍鱗鐵筋'},
        },
    },
    'bloodline_三眼族': {
        'levels_end_num': 27,
        'skill_trees': [27],
        'skills_end_num': 48,
        'attachment_title': '三眼族科技造物',
        'attachment_title_num': 48,
        'attachments': [
            {'name': '紅色神鷹', 'relation': '三眼族獨特造物', 'start': 49, 'end': 62},
            {'name': '魔彈球', 'relation': '三眼族獨特造物', 'start': 63, 'end': 73},
            {'name': '古代魔神卡隆', 'relation': '三眼族獨特造物', 'start': 74, 'end': 91},
        ],
    },
    'bloodline_勇者與神魔裔血統': {
        'inject': [{'before': 4, 'text': 'D 級', 'tag': '勇者D級'}],
        'branch_heads': {'A': {'神裔：': '神裔', '魔裔：': '魔裔'}},
        'feature_aliases': {'A': {'妖力覺醒': '妖力爆發'}},
        'attribute_feature_fallback': ['全屬性自由分配'],
    },
    'bloodline_閻魔': {
        'level_exclude': [(16, 28), (29, 43), (83, 92)],
        'attachments': [
            {'name': '淨琉璃之鏡', 'relation': 'D 級特性「淨琉璃之鏡」贈予的神器', 'start': 16, 'end': 28},
            {'name': '悔悟之棒', 'relation': 'D 級特性「悔悟之棒」贈予的神器', 'start': 29, 'end': 43},
            {'name': '天雷', 'relation': 'S 級特性「夜摩天之神力」贈予的神器', 'start': 83, 'end': 92},
        ],
    },
    'bloodline_深海娜迦': {
        'inject': [{'before': 97, 'text': '毒擊', 'tag': '娜迦毒擊'}],
        'levels_end_num': 40,
        'skill_trees': [40, 74, 116, 150],
    },
    'bloodline_獸族勇士': {
        'feature_aliases': {'D': {'狂野戰鬥': '獸血'}},
    },
    'bloodline_矮人': {
        'dash_traits': True,
    },
    'bloodline_精靈': {
        'levels_end_num': 22,
        'skill_trees': [27, 60, 109],
        'prose': [
            {'title': '生命之力', 'title_num': 22, 'start': 23, 'end': 26},
        ],
    },
    'bloodline_紅魔族': {
        'levels_end_num': 30,
        'skill_trees': [30, 120, 243],
        'feature_aliases': {'B': {'唯氣勢不可或缺': '唯氣勢不可缺'}},
    },
    'bloodline_羽人': {
        'extra_features': {'D': {'可選'}, 'C': {'可選'}},
    },
    'bloodline_隱形刺客_力丸': {
        'feature_aliases': {'A': {'等級天賦': '等級天賦（ 25 級）'}},
    },
    'bloodline_雅娜斯特': {
        'levels_end_num': 56,
        'skill_trees': [59, 160, 180, 238, 279, 330, 363, 395, 460, 508, 616, 671],
        'prose': [
            {'title': '雅娜斯特的技能樹', 'title_num': 56, 'start': 57, 'end': 58},
            {'title': '元素共生契約', 'title_num': 59, 'start': 60, 'end': 75, 'strip': '描述'},
        ],
    },
    'bloodline_魔女': {
        'feature_aliases': {'B': {'魔女之夜': '夜宴'}},
    },
    'bloodline_黑暗精靈': {
        'trait_lists': {
            'C': ['雙武巧手', '法術親和'],
            'B': ['藉機攻擊（雙特性）', '刀鋒之舞', '玲瓏巧手'],
            'A': ['雙持大師', '宗師之身', '傳奇遊俠'],
        },
    },
}

FIELD_LABELS = {
    '本質', '前提', '限定', '作者', '可選規則', '總描述', '描述', '屬性', '能量池', '能量',
    '技能樹', '特性', '特殊', '價格', '動作', '能耗', '消耗', '射程', '目標', '範圍', '持續',
    '效果', '被動效果', '增幅', '進化', '升級', '選開', '研發', '關鍵詞', '關鍵字', '專業',
    '威力值', '成分', '對抗', 'DC', '分類', '體積', '生命', '護甲', '硬度', '速度', '加速度',
    '載員', '載員情況', '出力', '機動', '能源', '生物特性', '附加裝置', '武器裝備', '其他裝備',
    '特殊能力', '盾牌基本屬性', '盾牌特殊屬性', '武器基本屬性', '武器特殊屬性', '備註', '成長性',
    '唯一性', '展現', '佔用', '契約', '升級', '行動', '使用', '價格',
}
LEVEL_HEAD_RE = re.compile(r'^([DCBAS])\s*(?:級(?=\s|[：:]|$)|[：:])')
LINE_LABEL_RE = re.compile(r'^([^\s：:，。；;]{1,30})[：:]')
HALF_LABEL_RE = re.compile(r'^([^：:]{1,80}?)\s*[：:]')
TRAIT_DELIMS_RE = re.compile(r'[，,、丶]')
RANK_HINT_RE = re.compile(r'^[正負雙三一四五六單提升特性0-9\s]+$')
UPGRADE_DASH_RE = re.compile(r'^提升(?:[正負雙三一四五六單]?特性)?\s*[－—\-–―]+')
UPGRADE_BASE_RE = re.compile(r'^提升(?:[正負雙三一四五六單]?特性)?\s*[－—\-–―]+\s*')
SKILL_META_FIELDS = {
    '關鍵字', '關鍵詞', '專業', '威力值', '成分', '動作', '能耗', '消耗', '射程', '目標',
    '範圍', '持續', '描述', '效果', '前提', '對抗', '被動效果',
}
SKILL_FIELD_RE = re.compile(
    r'^(前提|價格|動作|能耗|消耗|射程|目標|範圍|持續|描述|效果|被動效果|增幅|進化|研發|'
    r'特殊|升階|選開|升級|注|專業|威力值|成分|關鍵字|關鍵詞|對抗|DC)\s*[：:]\s*(.*)$')


def flat(t: str) -> str:
    t = t.replace('\r\n', '\n').replace('\r', '\n')
    t = re.sub(r'[ \t\u3000]*\n[ \t\u3000]*', ' ', t)
    t = re.sub(r'[ \t\u3000]+', ' ', t)
    return t.strip()


def is_boundary_line(s: str) -> bool:
    if LEVEL_HEAD_RE.match(s):
        return True
    # 原文常把欄位與特性詳述放在同一 <p> 內；只要行首是「無空格標籤：」就切開。
    return bool(LINE_LABEL_RE.match(s))


def is_headingish(s: str) -> bool:
    return is_boundary_line(s) or bool(re.match(r'^(?:[DCBAS]\s*級\s*)?.*(?:技能樹|法術)\s*[：:]?$', s))


def make_units(blocks, cfg):
    """把每個 block 依「欄位／標題行」切開，但保留段內換行→單空格。

    回傳 [{'num': int|None, 'text': str, 'stray': bool, 'tag': str|None}].
    """
    units = []
    inject = sorted(cfg.get('inject', []), key=lambda x: x['before'])
    ii = 0
    for num, _off, raw in blocks:
        while ii < len(inject) and inject[ii]['before'] <= num:
            inj = inject[ii]
            units.append({'num': None, 'text': inj['text'], 'stray': True, 'tag': inj['tag']})
            ii += 1
        lines = raw.replace('\r\n', '\n').replace('\r', '\n').split('\n')
        cur = []
        had_blank = False

        def flush():
            nonlocal cur, had_blank
            if cur:
                units.append({'num': num, 'text': flat(' '.join(cur)), 'stray': False, 'tag': None})
            cur = []
            had_blank = False

        for line in lines:
            s = line.strip()
            if not s:
                had_blank = True
                continue
            boundary = is_boundary_line(s)
            if cur and (boundary or (had_blank and is_headingish(cur[0]))):
                flush()
            cur.append(s)
            had_blank = False
        flush()
    while ii < len(inject):
        inj = inject[ii]
        units.append({'num': None, 'text': inj['text'], 'stray': True, 'tag': inj['tag']})
        ii += 1
    return units


def level_header(text):
    m = LEVEL_HEAD_RE.match(text.strip())
    if not m:
        return None
    return m.group(1), text.strip()


def parse_rank(raw: str):
    """回傳 (name, rank)。只剝掉括號內的 rank 標記。"""
    raw = raw.strip()
    m = re.search(r'（([^（）]*)）\s*$', raw)
    if m:
        inner = m.group(1).strip()
        if '特性' in inner and RANK_HINT_RE.match(inner):
            nm = raw[:m.start()].strip()
            if nm:
                return nm, inner
    return raw, '無'


def trait_base(name: str) -> str:
    s = name.strip()
    s = UPGRADE_BASE_RE.sub('', s)
    return re.sub(r'\s+', '', s)


def parse_traits(value: str, level: str, cfg):
    if level in cfg.get('trait_lists', {}):
        raws = list(cfg['trait_lists'][level])
    else:
        raws = [x.strip() for x in TRAIT_DELIMS_RE.split(value) if x.strip()]
    out = []
    for raw in raws:
        if cfg.get('dash_traits') and '――' in raw and raw.startswith('提升'):
            prefix, tail = raw.split('――', 1)
            out.append({'name': tail.strip(), 'rank': prefix.strip()})
            continue
        name, rank = parse_rank(raw)
        out.append({'name': name, 'rank': rank})
    return out


def pre_parse(units, blocks, cfg):
    """處理等級前的標題欄位；回傳 essence/prereq/summary/prose/used_nums。"""
    essence = None
    prereq = None
    summary = []
    prose = []
    used = set()
    for u in units:
        t = u['text']
        if u['stray']:
            summary.append(t)
            continue
        used.add(u['num'])
        m = re.match(r'^本質\s*[：:]\s*(.*)$', t)
        if m:
            val = m.group(1).strip()
            # 本質值偶爾與後文同段（段內 CRLF 被合併）；只取已知本質詞。
            known = re.match(r'^(魔幻本質|特異本質|科技本質|光明生物|黑暗生物|非人類)\s*(.*)$', val)
            if known:
                essence = known.group(1)
                if known.group(2).strip():
                    summary.append(known.group(2).strip())
            else:
                essence = val
            continue
        m = re.match(r'^(前提|限定)\s*[：:]\s*(.*)$', t)
        if m:
            if m.group(1) == '限定':
                prereq = prereq or m.group(2).strip()
            else:
                prereq = m.group(2).strip()
            continue
        m = re.match(r'^(描述|總描述)\s*[：:]\s*(.*)$', t)
        if m:
            summary.append(m.group(2).strip())
            continue
        m = re.match(r'^(特殊|作者|可選規則)\s*[：:]\s*(.*)$', t)
        if m:
            prose.append({'kind': 'prose', 'title': m.group(1), 'text': m.group(2).strip()})
            continue
        if t in ('作者',) or t.startswith('作者：') or t.startswith('作者:'):
            continue
        summary.append(t)
    if essence is None:
        essence = '魔幻本質'
    return essence, prereq, '\n\n'.join([s for s in summary if s]).strip(), prose, used


def feature_header_match(text, traits, level, cfg):
    """若 text 是某 trait 的詳述段，回傳 (trait, header, rest)。"""
    m = HALF_LABEL_RE.match(text)
    if not m:
        return None
    header = m.group(1).strip()
    rest = text[m.end():].strip()
    # exact / 去提升前綴
    for tr in traits:
        if header == tr['name'] or trait_base(header) == trait_base(tr['name']):
            return tr, header, rest
    # 魔女、龍魂、獸族等：原文明稱不同，或詳述名不含提升前綴
    aliases = cfg.get('feature_aliases', {}).get(level, {})
    target = aliases.get(header)
    if target:
        for tr in traits:
            if tr['name'] == target or trait_base(tr['name']) == trait_base(target):
                return tr, header, rest
    # 獸族：trait 獸血 vs 詳述 狂野戰鬥
    if level == 'D' and header == '狂野戰鬥':
        for tr in traits:
            if tr['name'] == '獸血':
                return tr, header, rest
    return None


def parse_rows(level_units, cfg):
    """由已切好的等級 units 解析 rows/features。"""
    # 找 header
    heads = []
    for i, u in enumerate(level_units):
        h = level_header(u['text'])
        if h:
            heads.append((i, h[0], h[1]))
    rows = []
    features = []
    extras = []
    placeholders = []

    for hi, (h_idx, lvl, label) in enumerate(heads):
        next_h = heads[hi + 1][0] if hi + 1 < len(heads) else len(level_units)
        h_u = level_units[h_idx]
        if not h_u['stray']:
            pass
        branches = cfg.get('branch_heads', {}).get(lvl)
        if branches:
            # 找分支頭
            bpos = []
            for i in range(h_idx + 1, next_h):
                if level_units[i]['text'].strip() in branches:
                    bpos.append((i, branches[level_units[i]['text'].strip()]))
            if bpos:
                for bi, (pos, brname) in enumerate(bpos):
                    end = bpos[bi + 1][0] if bi + 1 < len(bpos) else next_h
                    row, feats, extra, ph = build_one_row(
                        level_units[pos + 1:end], lvl, label, brname, cfg)
                    row['branch'] = brname
                    rows.append(row)
                    features.extend(feats)
                    extras.extend(extra)
                    placeholders.extend(ph)
                continue
        row, feats, extra, ph = build_one_row(level_units[h_idx + 1:next_h], lvl, label, None, cfg)
        rows.append(row)
        features.extend(feats)
        extras.extend(extra)
        placeholders.extend(ph)
    return rows, features, extras, placeholders


def build_one_row(span, lvl, label, branch, cfg):
    # 先取得 trait 清單
    traits = []
    for u in span:
        m = re.match(r'^特性\s*[：:]\s*(.*)$', u['text'])
        if m:
            traits = parse_traits(m.group(1), lvl, cfg)
            break

    row = {
        'level': lvl,
        'label': label,
        'price': None,
        'pool': None,
        'trees': [],
        'traits': traits,
        'special': None,
        'text': None,
    }
    extras = []
    placeholders = []
    if branch:
        row['branch'] = branch
    desc = []
    feat_entries = []  # {trait, header, pieces}
    current = None
    seen_field = False
    extra_names = cfg.get('extra_features', {}).get(lvl, set())

    for u in span:
        t = u['text']
        m = re.match(r'^(屬性|能量池|能量|技能樹|特性|特殊|描述|價格)\s*[：:]\s*(.*)$', t)
        if m:
            lab, val = m.group(1), m.group(2).strip()
            if lab == '屬性':
                row['attributes'] = val
            elif lab in ('能量池', '能量'):
                row['pool'] = None if val in ('無', '') else val
            elif lab == '技能樹':
                row['trees'] = [] if val in ('無', '') else [val]
            elif lab == '特殊':
                row['special'] = None if val in ('無', '') else val
            elif lab == '描述':
                if val:
                    desc.append(val)
            elif lab == '價格':
                row['price'] = val
            current = None
            seen_field = True
            continue

        fm = feature_header_match(t, traits, lvl, cfg)
        if fm:
            tr, header, rest = fm
            current = {'trait': tr, 'header': header, 'pieces': [rest] if rest else []}
            feat_entries.append(current)
            continue

        mm = HALF_LABEL_RE.match(t)
        if mm and mm.group(1).strip() in extra_names:
            header = mm.group(1).strip()
            rest = t[mm.end():].strip()
            current = {'trait': None, 'header': header, 'pieces': [rest] if rest else [], 'extra': True}
            feat_entries.append(current)
            continue

        if current is not None:
            current['pieces'].append(t)
        else:
            desc.append(t)

    row['text'] = '\n\n'.join([d for d in desc if d]).strip() or None

    # trait 對應 feature
    used_entries = set()
    feats = []
    for tr in traits:
        ent = None
        for ei, e in enumerate(feat_entries):
            if ei in used_entries or e.get('extra'):
                continue
            if e['trait'] is tr:
                ent = (ei, e)
                break
        if ent is not None:
            ei, e = ent
            used_entries.add(ei)
            text = '\n\n'.join([p for p in e['pieces'] if p]).strip()
            if not text:
                text = tr['name']
        else:
            text = None
            if tr['name'] in cfg.get('attribute_feature_fallback', []):
                text = row.get('attributes') or tr['name']
            if not text:
                placeholders.append((lvl, tr['name']))
                text = tr['name']
        feats.append({
            'name': tr['name'], 'level': lvl, 'rank': tr['rank'], 'text': text,
        })
    # 額外 feature
    for ei, e in enumerate(feat_entries):
        if ei in used_entries or not e.get('extra'):
            continue
        text = '\n\n'.join([p for p in e['pieces'] if p]).strip()
        feats.append({'name': e['header'], 'level': lvl, 'rank': '無', 'text': text or e['header']})
        extras.append((lvl, e['header']))
    return row, feats, extras, placeholders


def get_injected_tags(units):
    return {u['tag'] for u in units if u.get('stray') and u.get('tag')}


def build_levels_and_features(units, cfg):
    first = None
    for i, u in enumerate(units):
        if level_header(u['text']):
            first = i
            break
    if first is None:
        return None, None, None, None, None
    end = len(units)
    lim = cfg.get('levels_end_num')
    if lim is not None:
        for i in range(first, len(units)):
            n = units[i]['num']
            if n is not None and n >= lim:
                end = i
                break
    excl = cfg.get('level_exclude', [])
    def excluded(u):
        n = u['num']
        if n is None:
            return False
        return any(a <= n <= b for a, b in excl)
    span = [u for u in units[first:end] if not excluded(u)]
    rows, feats, extras, placeholders = parse_rows(span, cfg)
    return first, rows, feats, extras, placeholders


def join_blocks(blocks, a, b):
    parts = []
    for num, _off, raw in blocks:
        if a <= num <= b:
            parts.append(flat(raw))
    return '\n\n'.join(parts)


def strip_prefix(text, label):
    return re.sub(r'^' + re.escape(label) + r'\s*[：:]\s*', '', text, count=1)


def find_unit_index(units, num, text_pred=None):
    for i, u in enumerate(units):
        if u['num'] == num and (text_pred is None or text_pred(u['text'])):
            return i
    return None


def parse_skill_item(seg_units, tree_level):
    # 第一項為技能名
    name = seg_units[0]['text'].strip()
    item = {
        'name': name, 'level': tree_level, 'price': None, 'action': None, 'cost': None,
        'dc': None, 'range': None, 'area': None, 'target': None, 'duration': None,
        'text': None, 'effect': None, 'note': None, 'prerequisite': None, 'produces': None,
    }
    cur = None
    for u in seg_units[1:]:
        t = u['text']
        m = SKILL_FIELD_RE.match(t)
        if m:
            lab, val = m.group(1), m.group(2).strip()
            if lab == '前提':
                item['prerequisite'] = val
                cur = 'prerequisite'
            elif lab == '價格':
                item['price'] = val
                pm = re.match(r'^(AA|S|A|B|C|D)\s*\+', val)
                if pm:
                    item['level'] = pm.group(1)
                cur = None
            elif lab == '動作':
                item['action'] = val
                cur = None
            elif lab in ('能耗', '消耗'):
                item['cost'] = val
                cur = None
            elif lab == '射程':
                item['range'] = val
                cur = None
            elif lab == '目標':
                item['target'] = val
                cur = None
            elif lab == '範圍':
                item['area'] = val
                cur = None
            elif lab == '持續':
                item['duration'] = val
                cur = None
            elif lab == 'DC':
                item['dc'] = val
                cur = None
            elif lab == '描述':
                item['text'] = val if not item['text'] else item['text'] + '\n\n' + val
                cur = 'text'
            elif lab == '效果':
                item['effect'] = val if not item['effect'] else item['effect'] + '\n\n' + val
                cur = 'effect'
            elif lab in ('關鍵字', '關鍵詞'):
                item['keywords'] = val
                cur = None
            elif lab == '專業':
                item['profession'] = val
                cur = None
            elif lab == '威力值':
                item['power'] = val
                cur = None
            elif lab == '成分':
                item['components'] = val
                cur = None
            elif lab == '對抗':
                item['opposed'] = val
                cur = None
            else:
                # 增幅、進化、研發、特殊、升階、選開、升級、被動效果、注：整段併 effect 尾
                item['effect'] = t if not item['effect'] else item['effect'] + '\n\n' + t
                cur = 'effect'
            continue
        # 續段
        if cur == 'text':
            item['text'] = t if not item['text'] else item['text'] + '\n\n' + t
        elif cur == 'prerequisite':
            item['prerequisite'] = (item['prerequisite'] or '') + '\n\n' + t
        else:
            item['effect'] = t if not item['effect'] else item['effect'] + '\n\n' + t
            cur = 'effect'
    for k in ('text', 'effect'):
        if item[k] is not None:
            item[k] = item[k].strip() or None
    return item


def parse_skill_trees(units, cfg, blocks):
    tree_nums = cfg.get('skill_trees', [])
    if not tree_nums:
        return [], []
    skill_sections = []
    intro_prose = []
    used = set()
    starts = []
    for idx, num in enumerate(tree_nums):
        # 標題 unit
        hi = find_unit_index(units, num)
        if hi is None:
            continue
        starts.append((hi, idx, num))
    # 建立每棵樹範圍
    end_lim = cfg.get('skills_end_num')
    end_all = len(units)
    if end_lim is not None:
        for i, u in enumerate(units):
            if u['num'] is not None and u['num'] >= end_lim:
                end_all = i
                break
    for si, (hi, ti, num) in enumerate(starts):
        nxt = starts[si + 1][0] if si + 1 < len(starts) else end_all
        heading_text = units[hi]['text'].strip()
        title = heading_text.rstrip('：:').strip()
        # 標題格式：xx技能樹／xx法術；技能樹名稱用原文
        tree_lvl = None
        m = LEVEL_HEAD_RE.match(heading_text)
        if m:
            tree_lvl = m.group(1)
        seg = units[hi + 1:nxt]
        # 每個價格前回走到技能名
        price_positions = []
        for i, u in enumerate(seg):
            if re.match(r'^價格\s*[：:]', u['text']):
                price_positions.append(i)
        skill_starts = []
        for p in price_positions:
            q = p - 1
            while q >= 0 and re.match(r'^(?:' + '|'.join(re.escape(x) for x in sorted(SKILL_META_FIELDS, key=len, reverse=True)) + r')\s*[：:]', seg[q]['text']):
                q -= 1
            if q >= 0:
                skill_starts.append(q)
        skill_starts = sorted(set(skill_starts))
        # 記 used
        used.add(hi)
        for u in seg:
            if u['num'] is not None:
                used.add(u['num'])
        if not skill_starts:
            # 沒有技能項目：規則段進 prose
            if seg:
                intro_prose.append({
                    'kind': 'prose', 'title': title,
                    'text': '\n\n'.join(u['text'] for u in seg),
                })
            continue
        first_start = skill_starts[0]
        if first_start > 0:
            # 前言規則（若 cfg 已另列 prose，仍輸出成標題段會重複，交給 cfg prose）
            pass
        items = []
        for k, s in enumerate(skill_starts):
            e = skill_starts[k + 1] if k + 1 < len(skill_starts) else len(seg)
            item = parse_skill_item(seg[s:e], tree_lvl)
            items.append(item)
        if items:
            skill_sections.append({'kind': 'skills', 'title': title, 'items': items})
    return skill_sections, intro_prose


def build(id_, name, rel):
    blocks = R.parse_blocks(SRC + rel)
    strays = R.parse_strays(SRC + rel)
    cfg = CFG.get(id_, {})
    units = make_units(blocks, cfg)
    used = {1}
    used_strays = set()

    # 等級與等級前資料
    first_idx, rows, feats, extras, placeholders = build_levels_and_features(units, cfg)
    if first_idx is None:
        raise ValueError('no level header: ' + id_)
    # 第 1 段是原文標題（標題由名單 name 給定，不進 summary）
    pre_units = [u for u in units[:first_idx] if u['num'] != 1]
    essence, prereq, summary, pre_prose, pre_used = pre_parse(pre_units, blocks, cfg)
    used |= pre_used
    for u in pre_units:
        if u.get('stray'):
            used_strays.add(u['tag'])
    # 標題段（少數檔案第一段不是標題？）固定 b1
    # 等級範圍內所有 unit 標記 used
    level_lim = cfg.get('levels_end_num')
    level_end = len(units)
    if level_lim is not None:
        for i in range(first_idx, len(units)):
            n = units[i]['num']
            if n is not None and n >= level_lim:
                level_end = i
                break
    excl = cfg.get('level_exclude', [])
    for u in units[first_idx:level_end]:
        if u['num'] is not None:
            n = u['num']
            if any(a <= n <= b for a, b in excl):
                continue
            used.add(n)
        elif u.get('stray'):
            # 只有等級內 stray（勇者D）才算等級用
            used_strays.add(u['tag'])

    # skills
    skill_sections, intro_prose = parse_skill_trees(units, cfg, blocks)
    # 由 skills 內的單元再補 used（parse_skill_trees 已回傳 used 嗎？重算）
    for tree in cfg.get('skill_trees', []):
        hi = find_unit_index(units, tree)
        if hi is None:
            continue
        # 找下一個 tree 或 end
        nexts = []
        for t2 in cfg.get('skill_trees', []):
            j = find_unit_index(units, t2)
            if j is not None and j > hi:
                nexts.append(j)
        nxt = min(nexts) if nexts else len(units)
        if cfg.get('skills_end_num') is not None:
            lim = cfg['skills_end_num']
            for i in range(hi, len(units)):
                n = units[i]['num']
                if n is not None and n >= lim:
                    nxt = min(nxt, i)
                    break
        for u in units[hi:nxt]:
            if u['num'] is not None:
                used.add(u['num'])
            elif u.get('stray'):
                used_strays.add(u['tag'])

    # prose
    prose = list(pre_prose)
    for p in cfg.get('prose', []):
        if 'title_num' in p:
            used.add(p['title_num'])
        text = join_blocks(blocks, p['start'], p['end'])
        if p.get('strip'):
            text = strip_prefix(text, p['strip'])
        prose.append({'kind': 'prose', 'title': p['title'], 'text': text})
        for n in range(p['start'], p['end'] + 1):
            used.add(n)

    # attachments
    attachments = []
    if cfg.get('attachments'):
        for a in cfg['attachments']:
            attachments.append({
                'name': a['name'], 'relation': a['relation'],
                'text': join_blocks(blocks, a['start'], a['end']),
            })
            for n in range(a['start'], a['end'] + 1):
                used.add(n)
        if cfg.get('attachment_title_num'):
            used.add(cfg['attachment_title_num'])

    # 建立 sections
    sections = []
    if rows:
        sections.append({'kind': 'levels', 'title': '主體等級', 'rows': rows})
    if feats:
        sections.append({'kind': 'features', 'title': '特性詳述', 'items': feats})
    sections.extend(skill_sections)
    if attachments:
        sections.append({'kind': 'attachments', 'title': cfg.get('attachment_title', '附件'), 'items': attachments})
    sections.extend(prose)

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
    all_ints = {n for n, _o, _t in blocks}
    missing = sorted(all_ints - used)
    # 來自 strays 齊全？
    stray_used_all = {s[3] for s in strays}
    stats = {
        'blocks': len(blocks),
        'summary_chars': len(summary),
        'n_levels': sum(len(s['rows']) for s in sections if s['kind'] == 'levels'),
        'n_features': sum(len(s['items']) for s in sections if s['kind'] == 'features'),
        'n_skills': sum(len(s['items']) for s in sections if s['kind'] == 'skills'),
        'n_prose': sum(1 for s in sections if s['kind'] == 'prose'),
        'n_attach': len(attachments),
        'missing': missing,
        'strays': [s[3] for s in strays],
        'used_strays': sorted(x for x in used_strays if x),
        'placeholders': placeholders,
        'extras': extras,
        'sections': [(s['kind'], s.get('title'), len(s.get('items', s.get('rows', [])))) for s in sections],
        'trait_counts': Counter((r['level'], t['name'], t['rank']) for r in rows for t in r['traits']),
        'feature_counts': Counter((f['level'], f['name'], f['rank']) for f in feats),
    }
    return data, stats, blocks


def strip_prefix_for_check(text):
    return text


def check_player_texts(data):
    """檢查玩家欄位的字串出現順序及 regex/ref。"""
    regex = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG')
    hits = []
    refs = []

    def walk(v, path):
        if isinstance(v, dict):
            for k, x in v.items():
                if k == 'ref':
                    refs.append(path + '.ref')
                walk(x, path + '.' + k)
        elif isinstance(v, list):
            for i, x in enumerate(v):
                walk(x, f'{path}[{i}]')
        elif isinstance(v, str):
            m = regex.search(v)
            if m:
                hits.append((path, m.group(0), v[:80]))
    walk(data, '$')
    return hits, refs


def collect_leaves(v, out, path='$'):
    if isinstance(v, dict):
        for k, x in v.items():
            if k in ('schema', 'id', 'type', 'source', 'name', 'notes', 'ref',
                     'kind', 'relation', 'title', 'essence'):
                continue
            collect_leaves(x, out, path + '.' + k)
    elif isinstance(v, list):
        for i, x in enumerate(v):
            collect_leaves(x, out, f'{path}[{i}]')
    elif isinstance(v, str):
        out.append((path, v))


def norm_compact(s):
    return re.sub(r'\s+', '', s)


def original_substring_check(data, blocks, strays):
    paras = []
    for n, _o, t in blocks:
        paras.append(flat(t))
    for s in strays:
        paras.append(flat(s[3]))
    hay = [norm_compact(x) for x in paras]
    leaves = []
    collect_leaves(data, leaves)
    bad = []
    for path, text in leaves:
        # 我們自己規定的 schema 標題/標籤允許
        if text in ('主體等級', '特性詳述', '附件', '無'):
            continue
        for para in text.split('\n\n'):
            if not para.strip():
                continue
            np = norm_compact(para)
            # 純結構值（等級、價格、rank）等不是長文；長文才檢查
            if len(np) >= 4 and not any(np in h for h in hay):
                bad.append((path, para[:100]))
    return bad


def md_v2_check(id_, name, rel, data, blocks):
    path = os.path.join(ROOT, 'md-v2', '資源', '血統', rel + '.md')
    if not os.path.exists(path):
        return {'exists': False, 'missing': []}
    md = io.open(path, encoding='utf-8').read()
    nmd = norm_compact(md)
    # 以去標籤後的欄位內容比對：對原文 block 內容（特性段去掉「特徵名：」）找 md-v2
    missing = []
    for n, _o, raw in blocks:
        t = flat(raw)
        candidates = [t]
        m = HALF_LABEL_RE.match(t)
        if m:
            candidates.append(t[m.end():].strip())
        if not any(c and norm_compact(c) in nmd for c in candidates):
            missing.append(n)
    return {'exists': True, 'missing': missing}


def dump(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


def main():
    all_stats = {}
    for id_, name, rel in FILES:
        data, st, blocks = build(id_, name, rel)
        path = os.path.join(OUT_DIR, id_ + '.json')
        dump(path, data)
        hits, refs = check_player_texts(data)
        bad_sub = original_substring_check(data, blocks, R.parse_strays(SRC + rel))
        # trait ↔ feature
        only_t = st['trait_counts'] - st['feature_counts']
        only_f = st['feature_counts'] - st['trait_counts']
        st2 = {
            'blocks': st['blocks'], 'summary_chars': st['summary_chars'],
            'n_levels': st['n_levels'], 'n_features': st['n_features'],
            'n_skills': st['n_skills'], 'n_prose': st['n_prose'], 'n_attach': st['n_attach'],
            'missing': st['missing'], 'strays': st['strays'], 'placeholders': st['placeholders'],
            'extras': st['extras'], 'regex_hits': hits, 'refs': refs,
            'only_traits': list(only_t.elements()), 'only_features': list(only_f.elements()),
            'substring_bad': bad_sub,
            'mdv2': md_v2_check(id_, name, rel, data, blocks),
        }
        all_stats[id_] = st2
        print(id_, 'L', st2['n_levels'], 'F', st2['n_features'], 'S', st2['n_skills'],
              'P', st2['n_prose'], 'A', st2['n_attach'], 'blocks', st2['blocks'],
              'missing', st2['missing'], 'onlyT', st2['only_traits'], 'onlyF', st2['only_features'],
              'placeholders', st2['placeholders'], 'regex', len(hits), 'refs', len(refs),
              'subbad', len(bad_sub), 'mdmiss', len(st2['mdv2']['missing']))
    # 僅輸出到系統暫存，不增留批次外檔案
    out = os.path.join(os.environ.get('TEMP', ROOT), '_XUEZAO_X9_stats.json')
    with io.open(out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(all_stats, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print('stats', out)


if __name__ == '__main__':
    main()
