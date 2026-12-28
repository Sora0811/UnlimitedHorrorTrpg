# -*- coding: utf-8 -*-
"""X6 血統批次建檔（21 檔）。
原文 blocks 為權威；只去欄位前綴，不改字、不摘要、不補規則。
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

OUT_DIR = os.path.join(ROOT, 'data', 'bloodline')
SRC_PREFIX = '資源/血統/'

PAGES = [
    ('bloodline_BLACKLIGHT原型體', 'BLACKLIGHT原型體', '非人類/特異本質/其他生物/BLACKLIGHT原型體'),
    ('bloodline_Vendread', 'Vendread', '非人類/特異本質/其他生物/Vendread'),
    ('bloodline_不可視狼人', '不可視狼人', '非人類/特異本質/其他生物/不可視狼人'),
    ('bloodline_凶兆先生', '凶兆先生', '非人類/特異本質/其他生物/凶兆先生'),
    ('bloodline_月之民', '月之民', '非人類/特異本質/其他生物/月之民'),
    ('bloodline_現人神', '現人神', '非人類/特異本質/其他生物/現人神'),
    ('bloodline_知識與歷史的半獸變化', '知識與歷史的半獸變化', '非人類/特異本質/其他生物/知識與歷史的半獸變化'),
    ('bloodline_觀察者效應綜合症', '觀察者效應綜合症', '非人類/特異本質/其他生物/觀察者效應綜合症'),
    ('bloodline_觸手怪', '觸手怪', '非人類/特異本質/其他生物/觸手怪'),
    ('bloodline_雙王血統', '雙王血統', '非人類/特異本質/其他生物/雙王血統'),
    ('bloodline_九重', '九重', '非人類/特異本質/動物/九重'),
    ('bloodline_雷娘（lang）龍', '雷娘（lang）龍', '非人類/特異本質/動物/雷娘（lang）龍'),
    ('bloodline_鴿子', '鴿子', '非人類/特異本質/動物/鴿子'),
    ('bloodline_光石網絡守護者', '光石網絡守護者', '非人類/特異本質/外星生物/光石網絡守護者'),
    ('bloodline_原始異蟲', '原始異蟲', '非人類/特異本質/外星生物/原始異蟲'),
    ('bloodline_夜兔', '夜兔', '非人類/特異本質/外星生物/夜兔'),
    ('bloodline_神族PROTOSS', '神族PROTOSS', '非人類/特異本質/外星生物/神族PROTOSS'),
    ('bloodline_賽亞人', '賽亞人', '非人類/特異本質/外星生物/賽亞人'),
    ('bloodline_鐵血戰士', '鐵血戰士', '非人類/特異本質/外星生物/鐵血戰士'),
    ('bloodline_巨噬蠕蟲', '巨噬蠕蟲', '非人類/特異本質/神話/巨噬蠕蟲'),
    ('bloodline_黃衣之王', '黃衣之王', '非人類/特異本質/神話/黃衣之王'),
]

# 個別頁的 tail 起點（主體等級/特性詳述只到此前）
TAIL_MARKERS = {
    'BLACKLIGHT原型體': ['D 級黑光病毒技能樹'],
    '觀察者效應綜合症': ['D 級觀察者技能樹'],
    '觸手怪': ['D 級觸手怪技能樹'],
    '雷娘（lang）龍': ['雷狼龍專屬改造'],
    '鴿子': ['C 級鴿子技能樹'],
    '神族PROTOSS': ['C 級神族專屬物品'],
    '原始異蟲': ['D級變異技能樹'],
}

SPLIT_LINES = {'觀察者效應綜合症', 'BLACKLIGHT原型體'}

LEVEL_FIELDS = ('屬性', '能量池', '技能樹', '特性', '特殊', '描述', '價格')
META_FIELDS = (
    '本質', '價格', '分類', '體積', '前提', '屬性', '能量池', '能量', '技能樹', '特性',
    '特殊', '描述', '總描述', '使用前提', '動作', '能耗', '花費', '射程', '範圍',
    '目標', '持續', '效果', '詳述', '關鍵字', '威力值', '專業', '成分', '增幅',
    '進階', '研發', '升階', '被動', '主動', '注', '武器基本屬性', '武器特殊屬性',
    '盔甲基本屬性', '盔甲特殊屬性',
)
FIELD_RE = re.compile(r'^\s*(' + '|'.join(map(re.escape, META_FIELDS)) + r')\s*[：:]\s*(.*)$', re.S)
TRAIT_RANKED_RE = re.compile(
    r'([^\s，,、；;（）()]+(?:\s*(?:-|–|—|―|－)\s*[^\s，,、；;（）()]+)*)'
    r'\s*[（(]([^（）()]*?(?:特性|可選)[^（）()]*?)[）)]'
)

# 原文特性名與詳述段名有異字者（以 trait 名為鍵）
HEADER_ALIASES = {
    ('九重', 'D', '機械操控'): '機械操縱',
    ('巨噬蠕蟲', 'D', '粗糙外皮'): '粗糙表皮',
}


def clean(t):
    return re.sub(r'[ \t]*[\r\n]+[ \t]*', ' ', t).strip()


def strip_field(text, label):
    m = re.match(r'^\s*' + re.escape(label) + r'\s*[：:]\s*', text, re.S)
    return text[m.end():].strip() if m else None


def split_header(atom):
    """回傳 (名稱, 冒號後文字)；沒有冒號則 (None, atom)。"""
    m = re.match(r'^(.{1,60}?)\s*[：:]\s*(.*)$', atom, re.S)
    if not m:
        return None, atom
    return m.group(1).strip(), m.group(2).strip()


def canon_name(name):
    s = re.sub(r'\s+', '', name)
    s = re.sub(r'[–—―－]', '-', s)
    s = re.sub(r'[「」『』（）()\[\]【】《》<>“”"\'‘’]', '', s)
    s = re.sub(r'[！!？?。，,、；;：:]', '', s)
    s = s.replace('・', '').replace('·', '')
    s = s.replace('的', '')
    s = re.sub(r'^提升[-]*', '', s)
    return s


def header_canon(name):
    # 有些詳述段標題把特性 rank 一併寫入括號（如「阻礙導體 ( 負特性 )」）。
    s = re.sub(r'\s*[（(][^（）()]*(?:特性|可選)[^（）()]*[）)]\s*$', '', name)
    return canon_name(s)


def match_level(text):
    if '技能樹' in text or '專屬物品' in text or '專屬改造' in text:
        return None
    m = re.match(r'^(AA|[DCBAS])\s*(?:級|层|層)?\s*[：:]\s*(.*)$', text, re.S)
    if m:
        return m.group(1), m.group(2).strip()
    m = re.match(r'^(AA|[DCBAS])\s*(?:級|层|層)\s*$', text)
    if m:
        return m.group(1), ''
    return None


def is_field(atom, names=META_FIELDS):
    m = re.match(r'^\s*(' + '|'.join(map(re.escape, names)) + r')\s*[：:]', atom)
    return m.group(1) if m else None


def is_section_heading(text):
    if is_field(text):
        return False
    if match_level(text):
        return False
    t = text.strip()
    if len(t) > 60:
        return False
    return bool(re.search(r'(?:技能樹|專屬物品|專屬改造)\s*[：:]?\s*$', t))


def parse_traits(raw):
    out = []
    raw = raw.strip()

    def add_unranked(s):
        s = re.sub(r'[。；;.]+$', '', s.strip()).strip()
        if not s:
            return
        # 名稱自帶英文別名括號（如「基質獨立頭腦 (SIM)」）：不可拆成兩個 trait。
        if re.match(r'^[^\s].*\s+\([A-Za-z0-9._-]+\)$', s):
            out.append({'name': s, 'rank': '無'})
            return
        if re.search(r'\s[-–—―－]\s', s):
            out.append({'name': s, 'rank': '無'})
            return
        for part in re.split(r'\s+', s):
            part = part.strip('，,、。；;')
            if part:
                out.append({'name': part, 'rank': '無'})

    # 先以逗號/頓號/換行切成 chunk，再在 chunk 內找「名稱（rank）」。
    for chunk in [c.strip() for c in re.split(r'[，,、；;\r\n]+', raw) if c.strip()]:
        pos = 0
        for m in TRAIT_RANKED_RE.finditer(chunk):
            if m.start() > pos:
                add_unranked(chunk[pos:m.start()])
            name = m.group(1).strip()
            rank = m.group(2).strip()
            if name:
                out.append({'name': name, 'rank': rank})
            pos = m.end()
        if pos < len(chunk):
            add_unranked(chunk[pos:])
    return out


class Page:
    def __init__(self, name, rel):
        self.name = name
        self.rel = rel
        raw = R.parse_blocks(SRC_PREFIX + rel)
        self.source_count = len(raw)
        self.source_texts = [t for _, _, t in raw]
        self.strays = R.parse_strays(SRC_PREFIX + rel)
        self.atoms = []
        for no, _, t in raw:
            if name in SPLIT_LINES:
                for line in re.split(r'\r\n|\r|\n', t):
                    line = line.strip()
                    if not line or re.fullmatch(r'[=\-—_·．.\s]+', line):
                        continue
                    self.atoms.append({'src': no, 'text': clean(line)})
            else:
                ct = clean(t)
                if ct:
                    self.atoms.append({'src': no, 'text': ct})
        self.used = set()
        self.used_src = set()
        self.warnings = []
        self.summary = ''
        self.essence = None
        self.prerequisite = None
        self.levels = []
        self.features = []
        self.skills = []
        self.attachments = []
        self.attachment_sections = []
        self.prose = []

    def mark(self, idx):
        self.used.add(idx)
        self.used_src.add(self.atoms[idx]['src'])

    def mark_range(self, a, b):
        for i in range(a, b + 1):
            self.mark(i)

    def text_of(self, a, b, first_label=None):
        parts = []
        for i in range(a, b + 1):
            s = self.atoms[i]['text']
            if i == a and first_label:
                v = strip_field(s, first_label)
                if v is not None:
                    s = v
            if s:
                parts.append(s)
        return '\n\n'.join(parts)

    def add_prose(self, title, parts):
        parts = [p for p in parts if p]
        if parts:
            self.prose.append({'kind': 'prose', 'title': title, 'text': '\n\n'.join(parts)})


def parse_level(page, head_idx):
    level, rest = match_level(page.atoms[head_idx]['text'])
    label = page.atoms[head_idx]['text'].strip()
    row = {
        'level': level,
        'label': label,
        'price': None,
        'pool': None,
        'trees': [],
        'traits': [],
        'special': None,
        'text': None,
    }
    page.mark(head_idx)
    attrs = None
    desc_parts = []
    desc_active = False
    last_field = None
    i = head_idx + 1
    while i < len(page.atoms):
        t = page.atoms[i]['text']
        if match_level(t):
            break
        m = FIELD_RE.match(t)
        if m:
            fname, val = m.group(1), m.group(2).strip()
            if fname == '屬性':
                attrs = val
                last_field = '屬性'
                desc_active = False
                page.mark(i)
                i += 1
                continue
            if fname in ('能量池', '能量'):
                row['pool'] = None if val == '無' else (val or None)
                last_field = fname; desc_active = False; page.mark(i); i += 1; continue
            if fname == '技能樹':
                row['trees'] = [] if val == '無' else ([val] if val else [])
                last_field = fname; desc_active = False; page.mark(i); i += 1; continue
            if fname == '特性':
                row['traits'].extend(parse_traits(val))
                last_field = fname; desc_active = False; page.mark(i); i += 1; continue
            if fname == '特殊':
                row['special'] = None if val == '無' else (val or None)
                last_field = fname; desc_active = False; page.mark(i); i += 1; continue
            if fname == '描述':
                if val:
                    desc_parts.append(val)
                desc_active = True
                last_field = fname
                page.mark(i)
                i += 1
                continue
            if fname == '價格':
                row['price'] = val or None
                last_field = fname; desc_active = False; page.mark(i); i += 1; continue
        # 觀察者 屬性 被拆行：續行只接屬性
        if last_field == '屬性' and re.match(r'^(?:力量|敏捷|耐力|智力|感知|決心|風度|操控|沉着|血統)', t):
            attrs = ((attrs + ' ') if attrs else '') + t
            page.mark(i); i += 1; continue
        if desc_active:
            # 描述後續、無欄位前綴的原文段
            if re.match(r'^[^：:]{1,40}[：:]', t):
                break
            desc_parts.append(t)
            page.mark(i); i += 1; continue
        break
    if attrs is not None:
        row['attributes'] = attrs
    row['text'] = '\n\n'.join(desc_parts) if desc_parts else None
    return row, i


def find_body_bounds(page):
    first_level = next((i for i, a in enumerate(page.atoms) if match_level(a['text'])), None)
    if first_level is None:
        raise ValueError('no level head: ' + page.name)
    body_end = len(page.atoms) - 1
    markers = TAIL_MARKERS.get(page.name, [])
    if markers:
        for i in range(first_level, len(page.atoms)):
            t = page.atoms[i]['text']
            if any(t.startswith(mk) for mk in markers):
                body_end = i - 1
                break
    return first_level, body_end


def build_features(page, head_indices, body_end):
    # 先找出所有可用作特性詳述標題的 atom（名稱：...）。
    # 掃描範圍含 level 前段，以收原文放在本質後、D級前的共用特性規則（原始異蟲）。
    candidates = []
    for i in range(0, body_end + 1):
        t = page.atoms[i]['text']
        if match_level(t) or is_section_heading(t) or is_field(t):
            continue
        nm, content = split_header(t)
        if nm:
            candidates.append((i, nm, header_canon(nm)))

    trait_recs = []
    for li, (row, hi, end) in enumerate(page.levels_info):
        for t in row['traits']:
            trait_recs.append({'level': row['level'], 'trait': t, 'row': row,
                               'range': (hi, end)})

    used_headers = set()
    for rec in trait_recs:
        alias = HEADER_ALIASES.get((page.name, rec['level'], rec['trait']['name']))
        target = canon_name(alias or rec['trait']['name'])
        hi, end = rec['range']
        found = None
        # 優先：同級範圍內未用 → 其後未用 → 全頁未用 → 同級範圍已用（同名共用）→ 全頁已用
        passes = [
            lambda i: hi <= i <= end and i not in used_headers,
            lambda i: hi <= i <= body_end and i not in used_headers,
            lambda i: i not in used_headers,
            lambda i: hi <= i <= end,
            lambda i: True,
        ]
        for pred in passes:
            for i, nm, cn in candidates:
                if cn == target and pred(i):
                    found = (i, nm)
                    break
            if found:
                break
        if found is None:
            page.warnings.append('無詳述 trait: %s / %s' % (rec['level'], rec['trait']['name']))
            continue
        idx, actual_nm = found
        used_headers.add(idx)
        rec['header_idx'] = idx

    # 以所有配對到的 header 作為段落邊界
    header_indices = sorted(used_headers)
    for rec in trait_recs:
        name = rec['trait']['name']
        idx = rec.get('header_idx')
        if idx is None:
            text = name
            if ('屬性' in name and '分配' in name) and rec['row'].get('attributes'):
                text = rec['row']['attributes']
            page.features.append({
                'name': name, 'level': rec['level'], 'rank': rec['trait']['rank'],
                'text': text,
            })
            continue
        end = body_end
        for other in header_indices:
            if other > idx:
                end = min(end, other - 1)
                break
        for i in range(idx + 1, end + 1):
            t = page.atoms[i]['text']
            if match_level(t):
                end = i - 1
                break
            if page.name == '神族PROTOSS' and t.startswith('可選：'):
                end = i - 1
                break
        nm, content = split_header(page.atoms[idx]['text'])
        parts = []
        if content:
            parts.append(content)
        for j in range(idx + 1, end + 1):
            parts.append(page.atoms[j]['text'])
        page.mark_range(idx, end)
        text = '\n\n'.join(p for p in parts if p)
        if not text:
            text = name
            page.warnings.append('空詳述 trait: %s / %s' % (rec['level'], name))
        page.features.append({
            'name': name,
            'level': rec['level'],
            'rank': rec['trait']['rank'],
            'text': text,
        })


def build_levels_and_features(page, first_level, body_end):
    # level heads within main body
    heads = []
    for i in range(first_level, body_end + 1):
        if match_level(page.atoms[i]['text']):
            heads.append(i)
    # 從每個 head 開始解析，遇到下一級 head 為界
    info = []
    for hi in heads:
        row, stop = parse_level(page, hi)
        info.append((row, hi, stop - 1))
    page.levels_info = info
    page.levels = [x[0] for x in info]
    build_features(page, heads, body_end)
    return heads


def build_metadata(page, first_level):
    # title
    if first_level > 0:
        page.mark(0)
    # 本質 / 前提
    for i in range(0, first_level):
        t = page.atoms[i]['text']
        if page.essence is None and re.match(r'^本質\s*[：:]', t):
            page.essence = strip_field(t, '本質'); page.mark(i)
        elif page.prerequisite is None and re.match(r'^前提\s*[：:]', t):
            page.prerequisite = strip_field(t, '前提'); page.mark(i)
    if page.essence is None:
        page.essence = '特異本質'
        page.warnings.append('原文無本質，依目錄填特異本質')
    # summary：第一個「總描述/描述」欄位，後續無欄位段落併入，遇欄位/等級停
    summ_found = False
    tmp_used = set()
    for i in range(first_level):
        t = page.atoms[i]['text']
        if re.match(r'^(?:總描述|描述)\s*[：:]', t):
            parts = []
            val = strip_field(t, '總描述')
            if val is None:
                val = strip_field(t, '描述')
            if val:
                parts.append(val)
            j = i + 1
            while j < first_level:
                nt = page.atoms[j]['text']
                if match_level(nt) or is_field(nt) or is_section_heading(nt):
                    break
                parts.append(nt)
                tmp_used.add(j)
                j += 1
            page.summary = '\n\n'.join(p for p in parts if p)
            page.mark(i)
            for k in tmp_used:
                page.mark(k)
            summ_found = True
            break
    if not summ_found:
        page.summary = ''
    # 其他 level 前段 → prose（依出現順序合併；原文無小標時用總述）
    leftover = []
    for i in range(0, first_level):
        if i not in page.used:
            leftover.append((i, page.atoms[i]['text']))
    if leftover:
        # 原始異蟲把兩個共用特性寫在 D 級之前；留給 build_features 配對，不放 prose。
        if page.name == '原始異蟲':
            leftover = [(i, t) for i, t in leftover
                        if not (t.startswith('原始抗拒：') or t.startswith('基因編輯：'))]
        # 依「特殊：」拆出 prose；其餘合為總述。
        groups = []
        cur_title, cur = '總述', []
        for i, t in leftover:
            if re.match(r'^特殊\s*[：:]', t):
                if cur:
                    groups.append((cur_title, cur))
                cur_title = '特殊'
                cur = []
                val = strip_field(t, '特殊')
                if val:
                    cur.append(val)
                page.mark(i)
                continue
            cur.append(t)
            page.mark(i)
        if cur:
            groups.append((cur_title, cur))
        for title, parts in groups:
            page.add_prose(title, parts)
    # level 前 title 以外的未使用 atom，若仍有，逐一出現在 prose（安全網）
    rest = [page.atoms[i]['text'] for i in range(first_level) if i not in page.used]
    if page.name == '原始異蟲':
        rest = [t for t in rest if not (t.startswith('原始抗拒：') or t.startswith('基因編輯：'))]
    if rest:
        page.warnings.append('level 前未對應段 %d' % len(rest))


def build_skills(page, first_level, body_end):
    """主體之後的技能樹；以技能樹 heading 為 section，價格為每 skills entry 的錨點。"""
    idxs = [i for i in range(first_level, len(page.atoms))
            if (is_section_heading(page.atoms[i]['text'])
                and '技能樹' in page.atoms[i]['text'])
            or (page.name == '神族PROTOSS' and page.atoms[i]['text'].strip() == '可選：')]
    for k, hi in enumerate(idxs):
        # section 到下一技能樹 heading（或下一個非技能 section heading）
        end = len(page.atoms) - 1
        for j in range(hi + 1, len(page.atoms)):
            if is_section_heading(page.atoms[j]['text']):
                end = j - 1
                break
        title = re.sub(r'\s*[：:]\s*$', '', page.atoms[hi]['text']).strip()
        page.mark(hi)
        content = list(range(hi + 1, end + 1))
        prices = [i for i in content if page.atoms[i]['text'].startswith('價格')]
        if not prices:
            page.warnings.append('技能樹無價格: ' + title)
            continue
        defs = []
        for p in prices:
            j = p - 1
            while j > hi and is_field(page.atoms[j]['text']):
                j -= 1
            if j <= hi:
                page.warnings.append('技能找不到名稱: ' + page.atoms[p]['text'])
                continue
            raw_name = re.sub(r'\s*[：:]\s*$', '', page.atoms[j]['text']).strip()
            defs.append({'name_idx': j, 'price_idx': p, 'name': raw_name})
        for di, d in enumerate(defs):
            start = d['name_idx']
            item_end = defs[di + 1]['name_idx'] - 1 if di + 1 < len(defs) else end
            fields = {'price': None, 'prerequisite': None, 'action': None,
                      'cost': None, 'range': None, 'area': None, 'target': None,
                      'duration': None}
            text_parts, effect_parts = [], []
            current = None
            current_parts = []
            def flush():
                nonlocal current, current_parts
                if current is None:
                    return
                val = '\n\n'.join(p for p in current_parts if p)
                if current in ('描述', '詳述'):
                    if val:
                        text_parts.append(val)
                elif current == '效果':
                    if val:
                        effect_parts.append(val)
                elif current == '價格':
                    fields['price'] = val or None
                elif current == '前提':
                    fields['prerequisite'] = val or None
                elif current == '動作':
                    fields['action'] = val or None
                elif current in ('能耗', '花費'):
                    fields['cost'] = val or None
                elif current == '射程':
                    fields['range'] = val or None
                elif current == '範圍':
                    fields['area'] = val or None
                elif current == '目標':
                    fields['target'] = val or None
                elif current == '持續':
                    fields['duration'] = val or None
                else:
                    if val:
                        effect_parts.append(current + '：' + val)
                current = None
                current_parts = []
            for j in range(start, item_end + 1):
                t = page.atoms[j]['text']
                if j == start:
                    page.mark(j)
                    continue
                m = FIELD_RE.match(t)
                if m:
                    flush()
                    current, v = m.group(1), m.group(2).strip()
                    current_parts = [v] if v else []
                else:
                    if current is None:
                        current = '描述'
                    current_parts.append(t)
                page.mark(j)
            flush()
            price = fields['price']
            lvl = None
            if price:
                mm = re.match(r'^(AA|[DCBAS])\+', price)
                if mm:
                    lvl = mm.group(1)
            page.skills.append({
                'name': d['name'],
                'level': lvl,
                'price': price,
                'branch': title,
                'prerequisite': fields['prerequisite'],
                'action': fields['action'],
                'cost': fields['cost'],
                'range': fields['range'],
                'area': fields['area'],
                'target': fields['target'],
                'duration': fields['duration'],
                'text': '\n\n'.join(text_parts) if text_parts else None,
                'effect': '\n\n'.join(effect_parts) if effect_parts else None,
                'note': None,
            })


def build_tail(page, first_level):
    """主體以外、技能樹以外的專屬改造/物品。"""
    def find_atom(prefix, start=0):
        for i in range(start, len(page.atoms)):
            if page.atoms[i]['text'].startswith(prefix):
                return i
        return None

    def find_exact(text, start=0):
        for i in range(start, len(page.atoms)):
            if page.atoms[i]['text'] == text:
                return i
        return None

    if page.name == '神族PROTOSS':
        hi = find_atom('C 級神族專屬物品', first_level)
        if hi is not None:
            title = re.sub(r'\s*[：:]\s*$', '', page.atoms[hi]['text']).strip()
            page.mark(hi)
            end = len(page.atoms) - 1
            for j in range(hi + 1, len(page.atoms)):
                if is_section_heading(page.atoms[j]['text']) or match_level(page.atoms[j]['text']):
                    end = j - 1
                    break
            prices = [i for i in range(hi + 1, end + 1)
                      if page.atoms[i]['text'].startswith('價格')]
            items = []
            for p in prices:
                j = p - 1
                while j > hi and is_field(page.atoms[j]['text']):
                    j -= 1
                if j <= hi:
                    continue
                items.append({'name_idx': j,
                              'name': re.sub(r'\s*[：:]\s*$', '', page.atoms[j]['text']).strip()})
            for k, it in enumerate(items):
                ie = items[k + 1]['name_idx'] - 1 if k + 1 < len(items) else end
                page.mark_range(it['name_idx'], ie)
                parts = [page.atoms[j]['text'] for j in range(it['name_idx'] + 1, ie + 1)]
                items[k] = {'name': it['name'], 'relation': title,
                            'text': '\n\n'.join(parts)}
            if items:
                page.attachment_sections.append({'kind': 'attachments',
                                                 'title': title, 'items': items})
        return

    if page.name == '雷娘（lang）龍':
        hi = find_atom('雷狼龍專屬改造', first_level)
        if hi is not None:
            page.mark(hi)
            intro = page.atoms[hi + 1]['text'] if hi + 1 < len(page.atoms) else ''
            if intro:
                page.mark(hi + 1)
            page.add_prose('雷狼龍專屬改造', [intro])
            # 極吼雷狼龍 (55..65), 獄娘龍 (66..77)
            a = find_atom('極吼雷狼龍', hi)
            b = find_atom('獄娘龍', a + 1)
            c = find_atom('雷光蟲', b + 1)
            if a is not None and b is not None:
                item_texts = []
                for name_i, end_i in ((a, b - 1), (b, (c - 1) if c is not None else len(page.atoms) - 1)):
                    page.mark_range(name_i, end_i)
                    parts = [page.atoms[j]['text'] for j in range(name_i + 1, end_i + 1)]
                    item_texts.append({'name': page.atoms[name_i]['text'],
                                       'relation': '血統專屬改造',
                                       'text': '\n\n'.join(parts)})
                page.attachment_sections.append({'kind': 'attachments',
                                                 'title': '雷狼龍專屬改造',
                                                 'items': item_texts})
            if c is not None:
                # 第一段「雷光蟲」是規則說明，第二段「雷光蟲」是裝備數據
                second = find_exact('雷光蟲', c + 1)
                end_rule = (second - 1) if second is not None else len(page.atoms) - 1
                page.mark(c)
                page.mark_range(c + 1, end_rule)
                rule_parts = [page.atoms[j]['text'] for j in range(c + 1, end_rule + 1)]
                page.add_prose('雷光蟲', rule_parts)
                if second is not None:
                    page.mark_range(second, len(page.atoms) - 1)
                    spec_parts = [page.atoms[j]['text'] for j in range(second + 1, len(page.atoms))]
                    page.attachment_sections.append({
                        'kind': 'attachments', 'title': '雷光蟲',
                        'items': [{'name': '雷光蟲', 'relation': '血統專屬物品',
                                   'text': '\n\n'.join(spec_parts)}]})
        return

    unused = [i for i in range(len(page.atoms)) if i not in page.used]
    if unused:
        page.warnings.append('未處理 atoms: ' + ','.join(str(page.atoms[i]['src']) for i in unused[:12]) +
                             ('...' if len(unused) > 12 else ''))


def build_page(id_, name, rel):
    page = Page(name, rel)
    first_level, body_end = find_body_bounds(page)
    build_metadata(page, first_level)
    build_levels_and_features(page, first_level, body_end)
    build_skills(page, first_level, body_end)
    build_tail(page, first_level)
    # 同級多分支（神族PROTOSS 的 A/S 分支）以 branch 標明。
    level_counts = {}
    for row in page.levels:
        level_counts[row['level']] = level_counts.get(row['level'], 0) + 1
    for row in page.levels:
        if level_counts.get(row['level'], 0) > 1 and 'branch' not in row:
            m = re.match(r'^[^：:]+[：:]\s*(.+)$', row['label'])
            row['branch'] = m.group(1).strip() if m and m.group(1).strip() else row['label']
    sections = [
        {'kind': 'levels', 'title': '主體等級', 'rows': page.levels},
        {'kind': 'features', 'title': '特性詳述', 'items': page.features},
    ]
    # skills grouped by branch/title, in occurrence order
    skills_by_branch = []
    for s in page.skills:
        br = s['branch']
        for sec in skills_by_branch:
            if sec['title'] == br:
                sec['items'].append(s)
                break
        else:
            skills_by_branch.append({'kind': 'skills', 'title': br, 'items': [s]})
    sections.extend(skills_by_branch)
    # curated attachments/prose added by per-page hooks
    if page.attachments:
        sections.append({'kind': 'attachments', 'title': '裝備規格', 'items': page.attachments})
    sections.extend(page.attachment_sections)
    sections.extend(page.prose)
    data = {
        'schema': 'uhtrpg-resource/1',
        'id': id_, 'type': '血統', 'name': name,
        'source': SRC_PREFIX + rel,
        'essence': page.essence, 'prerequisite': page.prerequisite,
        'oncePrice': None, 'summary': page.summary,
        'sections': sections, 'notes': [],
    }
    return data, page


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for id_, name, rel in PAGES:
        data, page = build_page(id_, name, rel)
        path = os.path.join(OUT_DIR, id_ + '.json')
        with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write('\n')
        missing = [i for i in range(len(page.atoms)) if i not in page.used]
        print('WROTE', id_, 'src', page.source_count, 'atoms', len(page.atoms),
              'used', len(page.used), 'missing_atoms', len(missing),
              'levels', len(page.levels), 'features', len(page.features),
              'skills', len(page.skills), 'prose', len(page.prose))
        for w in page.warnings[:20]:
            print('  WARN', w)
        if missing:
            for i in missing[:25]:
                print('  MISS', page.atoms[i]['src'], repr(page.atoms[i]['text'][:150]))


if __name__ == '__main__':
    main()
