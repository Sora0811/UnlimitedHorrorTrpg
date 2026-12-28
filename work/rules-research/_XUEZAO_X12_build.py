# -*- coding: utf-8 -*-
"""X12 血統批次建檔（18 檔）。

原文 `Resource/資源/血統/.../index.html` 的 <p> blocks 為權威；
所有玩家文字由 blocks 程式化抽取，只去欄位前綴，不改字、不摘要。
md-v2 僅作互證，不讀作玩家文字來源。無 REG，不寫 ref。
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

SRC_PREFIX = '資源/血統/黑暗生物/'
OUT_DIR = os.path.join(ROOT, 'data', 'bloodline')
STATS_PATH = os.path.join(ROOT, 'work', 'rules-research', '_xuezao_x12_stats.json')

META_FIELDS = (
    '本質', '價格', '分類', '體積', '前提', '使用前提', '屬性', '能量池', '能量',
    '技能樹', '技能', '特性', '特殊', '描述', '總描述', '簡介', '動作', '能耗',
    '花費', '射程', '範圍', '目標', '持續', '效果', '詳述', '關鍵字', '威力值',
    '威力', '專業', '成分', '增幅', '進階', '研發', '二次研發', '升階', '被動效果',
    '主動效果', '類型', '注', '需求', '儲物', '儲能', '能量增益', '傷害削弱',
    '盔甲改造', '可選', '原典', '作者', '出自', '稱號', '關鍵屬性', '靈力DC',
    '武器基本屬性', '武器特殊屬性', '盔甲基本屬性', '盔甲特殊屬性', '成長',
    '升級', '消耗', '對象', '對抗', '難度', '時間',
)
META_FIELDS = tuple(sorted(set(META_FIELDS), key=len, reverse=True))
FIELD_RE = re.compile(r'^\s*(' + '|'.join(map(re.escape, META_FIELDS)) + r')\s*[：:]\s*(.*)$', re.S)
PRICE_RE = re.compile(r'^\s*價格\s*[：:]')
UNRANKED_FIELDS = set(META_FIELDS)


def clean(t):
    return re.sub(r'[ \t]*[\r\n]+[ \t]*', ' ', t).strip()


def strip_field(text, label):
    m = re.match(r'^\s*' + re.escape(label) + r'\s*[：:]\s*', text, re.S)
    return text[m.end():].strip() if m else None


def split_header(atom):
    m = re.match(r'^(.{1,60}?)\s*[：:]\s*(.*)$', atom, re.S)
    if not m:
        return None, atom
    return m.group(1).strip(), m.group(2).strip()


def canon(name):
    s = re.sub(r'\s+', '', name)
    s = re.sub(r'[–—―－]', '-', s)
    s = re.sub(r'[（(]\s*(?:[^（）()]*(?:特性|可選)[^（）()]*)\s*[）)]\s*$', '', s)
    s = re.sub(r'^提升(?:特性)?-?', '', s)
    return s


def parse_traits(raw):
    out = []
    raw = raw.strip().strip('，,')
    for part in re.split(r'[，,、；;]+', raw):
        part = part.strip().strip('。').strip()
        if not part:
            continue
        m = re.match(r'^(.+?)\s*[（(]([^（）()]*)[）)]$', part)
        if m:
            out.append({'name': m.group(1).strip(), 'rank': m.group(2).strip()})
        else:
            out.append({'name': part, 'rank': '無'})
    return out


# ---------------------------------------------------------------------------
# 每頁設定
# ---------------------------------------------------------------------------
PAGES = [
    dict(id='bloodline_斯卡雷特之血族', name='斯卡雷特之血族', rel='斯卡雷特之血族',
         summary='描述',
         skills=[('D 級斯卡雷特技能樹', 57, 87), ('C 級斯卡雷特技能樹', 88, 118),
                 ('B 級斯卡雷特技能樹', 119, 151), ('A 級斯卡雷特技能樹', 152, 173)],
         prose=[dict(title='血量', head=45, a=46, b=56)],
         stops=[('exact', '血量')]),
    dict(id='bloodline_斯巴達之子', name='斯巴達之子', rel='斯巴達之子',
         summary='總描述', split_all=True,
         skills=[('D級斯巴達之子技能樹', 32, 52), ('C級斯巴達之子技能樹', 53, 108),
                 ('B級斯巴達之子技能樹', 109, 133), ('A級斯巴達之子技能樹', 134, 200),
                 ('S級斯巴達之子技能樹', 201, 245)],
         prose=[dict(title='注', a=31, b=31, strip='注')],
         stops=[('prefix', '注：'), ('prefix', '注:')]),
    dict(id='bloodline_死亡騎士', name='死亡騎士', rel='死亡騎士',
         summary='描述',
         skills=[('C 級死亡騎士技能樹', 57, 87)],
         prose=[dict(title='可選', a=4, b=4, strip='可選'),
                dict(title='可選', a=55, b=56, strip='可選')],
         stops=[('prefix', '可選：'), ('prefix', '可選:')]),
    dict(id='bloodline_殭屍', name='殭屍', rel='殭屍', summary='描述'),
    dict(id='bloodline_深潛者', name='深潛者', rel='深潛者', summary='描述',
         aliases={('C 級 / 年長的深潛者', '神話生物特性增強'): '神話生物增強'}),
    dict(id='bloodline_狼人', name='狼人', rel='狼人', summary=None,
         aliases={('初級狼人強化', '敏銳感知'): '感官敏銳',
                  ('狼王強化', '狼王姿態'): '狼人變身'}),
    dict(id='bloodline_真祖', name='真祖', rel='真祖', summary='描述'),
    dict(id='bloodline_萬物支配者', name='萬物支配者', rel='萬物支配者',
         summary='描述', split_blocks=[190],
         skills=[('D級技能樹', 75, 225), ('C級技能樹', 288, 377)],
         attachments=[
             dict(title='專屬物品', head=None, items=[
                 ('不潔密修會指環（標準）', 226, 256),
                 ('不潔密修會指環（達爾版）', 257, 266),
                 ('黑鴉病菌', 267, 273), ('支配病菌', 274, 281),
                 ('食金病菌', 282, 287)]),
             dict(title='萬物支配者專屬物品', head=378, items=[
                 ('能量武裝', 379, 406), ('聖化寶石', 407, 417)]),
         ],
         prose=[dict(title='干涉力', head=69, a=70, b=74)],
         stops=[('exact', '干涉力')]),
    dict(id='bloodline_血咒者', name='血咒者', rel='血咒者',
         summary='描述', split_blocks=[30],
         skills=[('D 級咒術技能樹', 54, 142), ('C 級咒術技能樹', 143, 186),
                 ('B 級咒術技能樹', 187, 213)],
         attachments=[dict(title='專屬物品', head=None,
                           items=[('人皮口袋', 32, 53)])],
         extra_features=[('C 級：純真的咒術布偶', '儀式', '無'),
                         ('B 級：老巫師的羽毛', '無絕', '無')],
         stops=[('exact', '人皮口袋')]),
    dict(id='bloodline_血族', name='血族', rel='血族', summary=None,
         skills=[('D 級血族異能技能樹', 118.5, 499), ('C 級血族異能技能樹', 500, 831),
                 ('B 級血族異能技能樹', 832, 1038),
                 ('A 級血族異能技能樹', 1039, 1192)],
         prose=[dict(title='D 級氏族屬性', a=14, b=30),
                dict(title='C 級氏族屬性', a=38, b=52),
                dict(title='B 級氏族屬性', a=62, b=76),
                dict(title='A 級氏族屬性', a=90, b=104),
                dict(title='血量', head=105, a=106, b=116),
                dict(title='血族異能說明', head=117, a=118, b=118)],
         stops=[('exact', '血量'), ('prefix', '當兌換血族血統時'),
                ('prefix', '根據你在 D 級選擇的氏族')]),
    dict(id='bloodline_血祭支配者', name='血祭支配者', rel='血祭支配者',
         summary=None, split_blocks=[67],
         skills=[('血祭支配者D級技能樹', 44, 100),
                 ('血祭支配者C級技能樹', 101, 155),
                 ('血祭支配者B級技能樹', 156, 177)]),
    dict(id='bloodline_西行寺之殤', name='西行寺之殤', rel='西行寺之殤',
         summary='簡介', split_all=True,
         skills=[('西行寺之殤D級技能樹', 44, 106),
                 ('西行寺之殤 C 級技能樹', 107, 213, [(108, 130)]),
                 ('西行寺之殤 B 級技能樹', 214, 263),
                 ('西行寺之殤 A 級技能樹', 264, 326)],
         attachments=[
             dict(title='預設武器', head=108, items=[('摯友的贈禮·地獄繪卷', 109, 121)]),
             dict(title='預設防具', head=122, items=[('生前的羈絆·不再被觸碰的洋裝', 123, 130)]),
         ],
         aliases={('A級：冥界の王女', '衆神眷戀的幻想之鄉'):
                  '衆神眷戀的幻想之鄉，衆神眷戀的亡靈公主'}),
    dict(id='bloodline_超自然災害源假定種類', name='超自然災害源假定種類',
         rel='超自然災害源假定種類', summary=None),
    dict(id='bloodline_遠野血脈', name='遠野血脈', rel='遠野血脈', summary='描述'),
    dict(id='bloodline_餓鬼', name='餓鬼', rel='餓鬼', summary=None,
         skills=[('D 級鬼族技能樹', 49.5, 89), ('C 級鬼族技能樹', 90, 118),
                 ('B 級能力', 128, 163)],
         attachments=[dict(title='專屬物品', head=None,
                           items=[('金剛角', 119, 127)])],
         aliases={('C 級 / 食人鬼變化', '畏懼佛力'): '畏懼佛法'},
         prose=[dict(title='生氣', head=40, a=41, b=45),
                dict(title='鬼族技能樹', head=46, a=47, b=49)],
         stops=[('prefix', '生氣：'), ('prefix', '生氣:')]),
    dict(id='bloodline_骷髏', name='骷髏', rel='骷髏', summary='描述'),
    dict(id='bloodline_魔人', name='魔人', rel='魔人', summary='描述',
         split_blocks=[15]),
    dict(id='bloodline_魔鬼', name='魔鬼', rel='魔鬼', summary='描述'),
]

# 等級標題：以原文為準；部分頁面格式特殊，於下另判
CUSTOM_LEVEL = {
    '狼人': re.compile(r'^(初級狼人強化|中級狼人強化|高級狼人強化|狼王強化|先祖之狼強化)\s*[：:]?\s*$'),
    '超自然災害源假定種類': re.compile(r'^超自然災害源假定種類\s+([DCBAS])$'),
}


def match_level(page_name, text):
    t = text.strip()
    if page_name in CUSTOM_LEVEL:
        m = CUSTOM_LEVEL[page_name].match(t)
        if m:
            if page_name == '狼人':
                return m.group(1), t
            return m.group(1), t
        return None
    m = re.match(r'^(AA|[DCBAS])\s*級\s*[：:]\s*(.+)$', t)
    if m:
        return m.group(1), t
    m = re.match(r'^(AA|[DCBAS])\s*級\s*/\s*(.+)$', t)
    if m:
        return m.group(1), t
    m = re.match(r'^(AA|[DCBAS])\s*級\s*[：:]\s*$', t)
    if m:
        return m.group(1), t
    m = re.match(r'^(AA|[DCBAS])\s*級\s*$', t)
    if m:
        return m.group(1), t
    m = re.match(r'^(AA|[DCBAS])\s*級\s*(.+)$', t)
    if m:
        return m.group(1), t
    m = re.match(r'^(AA|[DCBAS])$', t)
    if m:
        return m.group(1), t
    return None


def label_key(label):
    return label.rstrip('：: ').strip()


class Page:
    def __init__(self, cfg):
        self.cfg = cfg
        self.name = cfg['name']
        raw = R.parse_blocks(SRC_PREFIX + cfg['rel'])
        self.block_count = len(raw)
        self.blocks = [clean(t) for _, _, t in raw]
        self.atoms = []
        split_all = cfg.get('split_all', False)
        split_blocks = set(cfg.get('split_blocks', []))
        for no, _, t in raw:
            if split_all or no in split_blocks:
                lines = [clean(x) for x in re.split(r'\r\n|\r|\n', t)]
                lines = [x for x in lines if x]
                if not lines:
                    lines = ['']
                for k, line in enumerate(lines):
                    self.atoms.append({'src': no, 'sub': k, 'text': line})
            else:
                self.atoms.append({'src': no, 'sub': 0, 'text': clean(t)})
        self.strays = []
        for anchor, sub, off, txt in R.parse_strays(SRC_PREFIX + cfg['rel']):
            txt = clean(txt)
            if not txt:
                continue
            self.strays.append(txt)
            self.atoms.append({'src': anchor + 0.5, 'sub': sub, 'text': txt})
        self.atoms.sort(key=lambda a: (a['src'], a['sub']))
        self.used = set()
        self.warnings = []
        self.used_header_atoms = set()
        self.summary = ''
        self.essence = None
        self.prerequisite = None
        self.levels = []
        self.rows = []
        self.features = []
        self.skills = []
        self.attach_sections = []
        self.prose = []

    # -- helpers --
    def mark(self, idx):
        self.used.add(idx)

    def mark_src(self, src):
        for i, a in enumerate(self.atoms):
            if a['src'] == src:
                self.mark(i)

    def text(self, a, b, strip=None, exclude=()):
        parts = []
        for i, atom in enumerate(self.atoms):
            if not (a <= atom['src'] <= b):
                continue
            if any(x <= atom['src'] <= y for x, y in exclude):
                continue
            t = atom['text']
            if i == self.first_index(a, exclude) and strip:
                v = strip_field(t, strip)
                if v is not None:
                    t = v
            if t:
                parts.append(t)
        return '\n\n'.join(parts)

    def first_index(self, a, exclude=()):
        for i, atom in enumerate(self.atoms):
            if atom['src'] >= a and not any(x <= atom['src'] <= y for x, y in exclude):
                return i
        return -1

    def atoms_in(self, a, b, exclude=()):
        return [(i, atom) for i, atom in enumerate(self.atoms)
                if a <= atom['src'] <= b and not any(x <= atom['src'] <= y for x, y in exclude)]


def build_page(cfg):
    pg = Page(cfg)
    atoms = pg.atoms
    name = cfg['name']

    # --- section heading srcs (skills / attachments) ---
    heading_srcs = set()
    for spec in cfg.get('skills', []):
        heading_srcs.add(spec[1])
    for att in cfg.get('attachments', []):
        if att.get('head') is not None:
            heading_srcs.add(att['head'])
    section_starts = sorted(heading_srcs)
    min_section = min(section_starts) if section_starts else None
    main_end_idx = len(atoms)
    if min_section is not None:
        for i, self_atom in enumerate(atoms):
            if self_atom['src'] >= min_section:
                main_end_idx = i
                break

    # --- level heads ---
    head_indices = []
    head_map = {}
    for i in range(main_end_idx):
        atom = atoms[i]
        if atom['src'] in heading_srcs:
            continue
        m = match_level(name, atom['text'])
        if not m:
            continue
        level, label = m
        head_indices.append(i)
        head_map[i] = (level, label)
    first_level_idx = head_indices[0] if head_indices else main_end_idx
    first_level_src = atoms[first_level_idx]['src'] if head_indices else 10 ** 9

    # --- title / essence / prerequisite / summary ---
    if atoms:
        pg.mark(0)  # page title
    for i in range(first_level_idx):
        t = atoms[i]['text']
        if pg.essence is None:
            v = strip_field(t, '本質')
            if v is not None:
                pg.essence = v
                pg.mark(i)
        if pg.prerequisite is None:
            v = strip_field(t, '前提')
            if v is not None:
                pg.prerequisite = v
                pg.mark(i)
    summ_label = cfg.get('summary')
    if summ_label:
        for i in range(first_level_idx):
            t = atoms[i]['text']
            v = strip_field(t, summ_label)
            if v is not None:
                parts = [v] if v else []
                pg.mark(i)
                j = i + 1
                while j < first_level_idx:
                    nt = atoms[j]['text']
                    if FIELD_RE.match(nt):
                        break
                    if match_level(name, nt):
                        break
                    if nt.startswith('可選'):
                        break
                    parts.append(nt)
                    pg.mark(j)
                    j += 1
                pg.summary = '\n\n'.join(p for p in parts if p)
                break
    if pg.essence is None:
        pg.essence = '特異本質'
        pg.warnings.append('原文無本質，依目錄填特異本質')

    # --- row ranges ---
    rows_info = []
    for k, hi in enumerate(head_indices):
        end_idx = head_indices[k + 1] - 1 if k + 1 < len(head_indices) else main_end_idx - 1
        level, label = head_map[hi]
        row = {
            'level': level, 'label': label, 'price': None, 'pool': None,
            'trees': [], 'traits': [], 'special': None, 'text': None,
        }
        rows_info.append({'row': row, 'head_idx': hi, 'end_idx': end_idx,
                          'level': level, 'label': label})

    # --- parse levels (fields / traits / description) ---
    for info in rows_info:
        row = info['row']
        hi, ei = info['head_idx'], info['end_idx']
        pg.mark(hi)
        desc_mode = False
        seen_field = False
        desc_parts = []
        intro_parts = []
        i = hi + 1
        while i <= ei:
            atom = atoms[i]
            t = atom['text']
            if i in head_indices or match_level(name, t):
                break
            m = FIELD_RE.match(t)
            if m:
                label, val = m.group(1), m.group(2).strip()
                if label == '屬性':
                    row['attributes'] = val
                    desc_mode = False
                    seen_field = True
                    pg.mark(i)
                elif label in ('能量池', '能量'):
                    row['pool'] = None if val == '無' else (val or None)
                    desc_mode = False
                    seen_field = True
                    pg.mark(i)
                elif label == '技能樹' or (label == '技能' and name == '遠野血脈'):
                    row['trees'] = [] if val == '無' else ([val] if val else [])
                    desc_mode = False
                    seen_field = True
                    pg.mark(i)
                elif label == '特性':
                    row['traits'].extend(parse_traits(val))
                    desc_mode = False
                    seen_field = True
                    pg.mark(i)
                elif label == '特殊':
                    row['special'] = None if val == '無' else (val or None)
                    desc_mode = False
                    seen_field = True
                    pg.mark(i)
                elif label == '價格':
                    row['price'] = val or None
                    desc_mode = False
                    seen_field = True
                    pg.mark(i)
                elif label == '描述':
                    if val:
                        desc_parts.append(val)
                    desc_mode = True
                    seen_field = True
                    pg.mark(i)
                else:
                    break
                i += 1
                continue
            if re.match(r'^[^：:]{1,40}[：:]', t):
                break  # 特性標題或其他新單元
            if desc_mode:
                if t:
                    desc_parts.append(t)
                pg.mark(i)
                i += 1
                continue
            if not seen_field:
                intro_parts.append(t)
                pg.mark(i)
                i += 1
                continue
            break
        if name == '遠野血脈' and info['level'] == 'A':
            row['attributes'] = re.sub(r'^A\s*級\s*[：:]\s*', '', info['label']).strip()
        text_parts = intro_parts + desc_parts
        row['text'] = '\n\n'.join(p for p in text_parts if p) or None
        pg.rows.append(row)

    # --- pass 1: collect feature headers matched to traits / extras ---
    all_header_indices = set()
    row_matches = []
    for info in rows_info:
        row = info['row']
        hi, ei = info['head_idx'], info['end_idx']
        matches = {}
        extras = []
        used_here = set()
        aliases = cfg.get('aliases', {})
        for ti, trait in enumerate(row['traits']):
            target = aliases.get((label_key(info['label']), trait['name']), trait['name'])
            tc = canon(target)
            found = None
            for i in range(hi + 1, ei + 1):
                if i in used_here:
                    continue
                nm, _ = split_header(atoms[i]['text'])
                if not nm or FIELD_RE.match(atoms[i]['text']):
                    continue
                if match_level(name, atoms[i]['text']):
                    continue
                if canon(nm) == tc:
                    found = i
                    break
            if found is not None:
                matches[ti] = found
                used_here.add(found)
                all_header_indices.add(found)
            else:
                pg.warnings.append('無詳述 trait: %s / %s' % (info['level'], trait['name']))
        for (xlabel, xname, xrank) in cfg.get('extra_features', []):
            if label_key(xlabel) != label_key(info['label']):
                continue
            xc = canon(xname)
            found = None
            for i in range(hi + 1, ei + 1):
                if i in used_here:
                    continue
                nm, _ = split_header(atoms[i]['text'])
                if not nm or FIELD_RE.match(atoms[i]['text']):
                    continue
                if canon(nm) == xc:
                    found = i
                    break
            if found is None:
                pg.warnings.append('找不到 extra feature: %s / %s' % (info['level'], xname))
                continue
            extras.append((found, xname, xrank))
            used_here.add(found)
            all_header_indices.add(found)
        row_matches.append({'trait': matches, 'extras': extras})

    # --- boundary indices for feature texts ---
    boundary_indices = set(all_header_indices)
    boundary_indices.update(head_indices)
    for src in heading_srcs:
        for i, atom in enumerate(atoms):
            if atom['src'] == src:
                boundary_indices.add(i)
    stop_specs = cfg.get('stops', [])
    for i, atom in enumerate(atoms):
        t = atom['text'].strip()
        for kind, val in stop_specs:
            if (kind == 'exact' and t == val) or (kind == 'prefix' and t.startswith(val)):
                boundary_indices.add(i)
    for att in cfg.get('attachments', []):
        for (_iname, iname_src, _iend) in att['items']:
            for i, atom in enumerate(atoms):
                if atom['src'] == iname_src:
                    boundary_indices.add(i)

    # --- features ---
    def feature_text(header_idx):
        nm, content = split_header(atoms[header_idx]['text'])
        parts = [content] if content else []
        j = header_idx + 1
        while j < len(atoms):
            if j in boundary_indices:
                break
            if atoms[j]['text']:
                parts.append(atoms[j]['text'])
            j += 1
        for k in range(header_idx, j):
            pg.mark(k)
        return '\n\n'.join(p for p in parts if p), j - 1

    for ri, info in enumerate(rows_info):
        row = info['row']
        matches = row_matches[ri]
        for ti, trait in enumerate(row['traits']):
            if ti in matches['trait']:
                h = matches['trait'][ti]
                ftext, _ = feature_text(h)
                if not ftext:
                    ftext = trait['name']
                    pg.warnings.append('空詳述 trait: %s / %s' % (info['level'], trait['name']))
                pg.features.append({'name': trait['name'], 'level': info['level'],
                                    'rank': trait['rank'], 'text': ftext})
            else:
                attrs = row.get('attributes')
                if ('屬性' in trait['name'] and '分配' in trait['name'] and attrs
                        and '見下' not in attrs):
                    ftext = attrs
                else:
                    ftext = trait['name']
                pg.features.append({'name': trait['name'], 'level': info['level'],
                                    'rank': trait['rank'], 'text': ftext})
        for (h, xname, xrank) in matches['extras']:
            ftext, _ = feature_text(h)
            pg.features.append({'name': xname, 'level': info['level'],
                                'rank': xrank, 'text': ftext})
            pg.warnings.append('extra feature（traits 未列）: %s / %s' %
                               (info['level'], xname))

    # --- skills ---
    for spec in cfg.get('skills', []):
        title, a, b = spec[0], spec[1], spec[2]
        exclude = spec[3] if len(spec) > 3 else []
        atoms_sel = pg.atoms_in(a, b, exclude)
        if not atoms_sel:
            pg.warnings.append('空技能樹: ' + title)
            continue
        # mark heading atom (first)
        hi, heading = atoms_sel[0]
        pg.mark(hi)
        # price anchors
        price_pos = [k for k, (i, atom) in enumerate(atoms_sel) if PRICE_RE.match(atom['text'])]
        defs = []
        for pi in price_pos:
            j = pi - 1
            while j >= 0:
                ti = atoms_sel[j][0]
                tx = atoms_sel[j][1]['text']
                if FIELD_RE.match(tx) or not tx:
                    j -= 1
                    continue
                break
            if j < 0:
                pg.warnings.append('技能找不到名稱: ' + atoms_sel[pi][1]['text'])
                continue
            name_idx, name_atom = atoms_sel[j]
            nm = re.sub(r'\s*[：:]\s*$', '', name_atom['text']).strip()
            defs.append({'name': nm, 'name_idx': name_idx, 'name_pos': j})
        for di, d in enumerate(defs):
            start_pos = d['name_pos']
            end_pos = (defs[di + 1]['name_pos'] - 1) if di + 1 < len(defs) else len(atoms_sel) - 1
            fields = dict(price=None, prerequisite=None, action=None, cost=None, dc=None,
                          range=None, area=None, target=None, duration=None)
            text_parts, effect_parts = [], []
            effect_mode = False
            for k in range(start_pos + 1, end_pos + 1):
                ai, atom = atoms_sel[k]
                t = atom['text']
                if not t:
                    continue
                pg.mark(ai)
                m = FIELD_RE.match(t)
                if m:
                    label, val = m.group(1), m.group(2).strip()
                    if label == '價格':
                        fields['price'] = val or None
                        continue
                    if label == '前提':
                        fields['prerequisite'] = val or None
                        continue
                    if label == '動作':
                        fields['action'] = val or None
                        continue
                    if label in ('能耗', '花費'):
                        fields['cost'] = val or None
                        continue
                    if label == '靈力DC':
                        fields['dc'] = val or None
                        continue
                    if label == '射程':
                        fields['range'] = val or None
                        continue
                    if label == '範圍':
                        fields['area'] = val or None
                        continue
                    if label == '目標':
                        fields['target'] = val or None
                        continue
                    if label == '持續':
                        fields['duration'] = val or None
                        continue
                    if label == '描述' or label == '詳述':
                        if val:
                            (effect_parts if effect_mode else text_parts).append(val)
                        continue
                    if label == '效果':
                        effect_mode = True
                        if val:
                            effect_parts.append(val)
                        continue
                if effect_mode:
                    effect_parts.append(t)
                else:
                    text_parts.append(t)
            price = fields['price']
            level = None
            if price:
                mm = re.match(r'^(AA|[DCBAS])\s*\+', price)
                if mm:
                    level = mm.group(1)
            pg.mark(d['name_idx'])
            pg.skills.append({
                'name': d['name'], 'level': level, 'price': price,
                'branch': title,
                'prerequisite': fields['prerequisite'], 'action': fields['action'],
                'cost': fields['cost'], 'dc': fields['dc'], 'range': fields['range'],
                'area': fields['area'], 'target': fields['target'],
                'duration': fields['duration'],
                'text': '\n\n'.join(p for p in text_parts if p) or None,
                'effect': '\n\n'.join(p for p in effect_parts if p) or None,
                'note': None,
            })

    # --- attachments ---
    for att in cfg.get('attachments', []):
        title = att['title']
        if att.get('head') is not None:
            for i, atom in enumerate(atoms):
                if atom['src'] == att['head']:
                    pg.mark(i)
                    htitle = re.sub(r'\s*[：:]\s*$', '', atom['text']).strip()
                    if htitle:
                        title = htitle
        items = []
        for iname, a, b in att['items']:
            for i, atom in enumerate(atoms):
                if atom['src'] == a:
                    pg.mark(i)
                    break
            parts = [atom['text'] for idx, atom in enumerate(atoms)
                     if a < atom['src'] <= b]
            for idx, atom in enumerate(atoms):
                if a < atom['src'] <= b:
                    pg.mark(idx)
            items.append({'name': iname, 'relation': title,
                          'text': '\n\n'.join(p for p in parts if p)})
        pg.attach_sections.append({'kind': 'attachments', 'title': title, 'items': items})

    # --- prose ---
    for spec in cfg.get('prose', []):
        title = spec['title']
        if spec.get('head') is not None:
            for i, atom in enumerate(atoms):
                if atom['src'] == spec['head']:
                    pg.mark(i)
                    break
        parts = []
        first = True
        for idx, atom in enumerate(atoms):
            if spec['a'] <= atom['src'] <= spec['b']:
                pg.mark(idx)
                t = atom['text']
                if first and spec.get('strip'):
                    v = strip_field(t, spec['strip'])
                    if v is not None:
                        t = v
                first = False
                if t:
                    parts.append(t)
        pg.prose.append({'kind': 'prose', 'title': title,
                         'text': '\n\n'.join(p for p in parts if p)})

    # --- auto prose for leftover atoms before first level ---
    leftover = [(i, a) for i, a in enumerate(atoms)
                if i not in pg.used and a['src'] < first_level_src]
    if leftover:
        groups = []
        cur = []
        cur_title = '總述'
        for i, a in leftover:
            t = a['text']
            m = re.match(r'^(可選|原典|作者|出處)\s*[：:]', t)
            if cur and m:
                groups.append((cur_title, cur))
                cur = []
            if not cur and m:
                cur_title = m.group(1)
            cur.append(i)
        if cur:
            groups.append((cur_title, cur))
        for title, idxs in groups:
            parts = []
            for k, i in enumerate(idxs):
                t = atoms[i]['text']
                if k == 0:
                    v = strip_field(t, title)
                    if v is not None:
                        t = v
                if t:
                    parts.append(t)
                pg.mark(i)
            pg.prose.append({'kind': 'prose', 'title': title,
                             'text': '\n\n'.join(p for p in parts if p)})

    # --- sections ---
    sections = [
        {'kind': 'levels', 'title': '主體等級', 'rows': pg.rows},
        {'kind': 'features', 'title': '特性詳述', 'items': pg.features},
    ]
    # group skills by branch title in configured order
    by_branch = []
    for s in pg.skills:
        for sec in by_branch:
            if sec['title'] == s['branch']:
                sec['items'].append(s)
                break
        else:
            by_branch.append({'kind': 'skills', 'title': s['branch'], 'items': [s]})
    # include configured empty skill sections? none
    sections.extend(by_branch)
    sections.extend(pg.attach_sections)
    sections.extend(pg.prose)
    data = {
        'schema': 'uhtrpg-resource/1',
        'id': cfg['id'], 'type': '血統', 'name': name,
        'source': SRC_PREFIX + cfg['rel'],
        'essence': pg.essence, 'prerequisite': pg.prerequisite,
        'oncePrice': None, 'summary': pg.summary,
        'sections': sections, 'notes': [],
    }
    return data, pg


def stats_of(data, pg):
    c = {'levels': 0, 'features': 0, 'skills': 0, 'attachments': 0, 'prose': 0}
    for s in data['sections']:
        if s['kind'] == 'levels':
            c['levels'] += len(s['rows'])
        elif s['kind'] == 'features':
            c['features'] += len(s['items'])
        elif s['kind'] == 'skills':
            c['skills'] += len(s['items'])
        elif s['kind'] == 'attachments':
            c['attachments'] += len(s['items'])
        elif s['kind'] == 'prose':
            c['prose'] += 1
    missing_atoms = [i for i in range(len(pg.atoms)) if i not in pg.used]
    covered_blocks = set()
    for i in pg.used:
        src = pg.atoms[i]['src']
        if float(src).is_integer():
            covered_blocks.add(int(src))
    return {
        'id': data['id'], 'name': data['name'], 'blocks': pg.block_count,
        'atoms': len(pg.atoms), 'strays': len(pg.strays),
        'used_atoms': len(pg.used), 'missing_atoms': len(missing_atoms),
        'covered_blocks': len(covered_blocks), **c,
        'summary_chars': len(data['summary'] or ''),
        'sections': len(data['sections']),
        '_missing': missing_atoms,
    }


BAD_RE = re.compile(
    r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG')
SKIP_SUBSTR_KEYS = {'schema', 'id', 'type', 'kind', 'title', 'level', 'source', 'relation', 'rank'}
STRUCTURAL = {'schema', 'id', 'type', 'name', 'source', 'level', 'branch', 'kind', 'title',
              'rank', 'oncePrice', 'price', 'pool', 'trees', 'action', 'cost', 'dc',
              'range', 'area', 'target', 'duration', 'prerequisite', 'relation', 'note'}


def audit(data, pg, stats):
    errs = []
    # 1) coverage
    if stats['missing_atoms']:
        errs.append('missing atoms: ' + str(stats['_missing'][:20]))
    if stats['covered_blocks'] != pg.block_count:
        errs.append('blocks covered %d/%d' % (stats['covered_blocks'], pg.block_count))
    # 2) traits <-> features
    feat_map = {}
    for f in pg.features:
        key = (f['level'], f['name'])
        feat_map.setdefault(key, []).append(f)
    used_feat = set()
    for r in pg.rows:
        for t in r['traits']:
            key = (r['level'], t['name'])
            cands = [f for f in feat_map.get(key, []) if f['rank'] == t['rank']]
            pick = None
            for f in cands:
                if id(f) not in used_feat:
                    pick = f
                    break
            if pick is None:
                errs.append('orphan trait: %s' % (key,))
            else:
                used_feat.add(id(pick))
    for (level, nm), fl in feat_map.items():
        for f in fl:
            if id(f) not in used_feat:
                stats.setdefault('extra_feature_count', 0)
                stats['extra_feature_count'] += 1
    # 3) regex
    def walk(v, path=''):
        if isinstance(v, str):
            if path not in ('id', 'schema', 'source'):
                m = BAD_RE.search(v)
                if m:
                    errs.append('regex hit %s %r in %r' % (path, m.group(0), v[:80]))
        elif isinstance(v, dict):
            for k, x in v.items():
                walk(x, path + '.' + k if path else k)
        elif isinstance(v, list):
            for i, x in enumerate(v):
                walk(x, path + '[%d]' % i)
    walk(data)
    # 4) substring audit
    hay_parts = []
    for t in pg.blocks:
        hay_parts.append(t)
    hay_parts.extend(pg.strays)
    hay = '\n'.join(hay_parts)
    def check_text(text, path):
        if not text:
            return
        for para in text.split('\n\n'):
            para = para.strip()
            if para and para not in hay:
                errs.append('not substring %s: %r' % (path, para[:80]))
    def walk_text(v, path='', key=None):
        if isinstance(v, str):
            if key in SKIP_SUBSTR_KEYS:
                return
            if path.startswith('sections') and key == 'name' and ('attachments' in path or 'skills' in path):
                # names are still original text; check them too
                pass
            check_text(v, path)
        elif isinstance(v, dict):
            for k, x in v.items():
                if k in ('traits',):
                    for t in x:
                        check_text(t['name'], path + '.traits.name')
                    continue
                walk_text(x, path + '.' + k, k)
        elif isinstance(v, list):
            for i, x in enumerate(v):
                walk_text(x, path + '[%d]' % i, key)
    walk_text(data)
    return errs


def walk_words(data):
    """Collect all player-facing strings for word-count style audit (unused)."""
    out = []
    def walk(v):
        if isinstance(v, str):
            out.append(v)
        elif isinstance(v, dict):
            for x in v.values():
                walk(x)
        elif isinstance(v, list):
            for x in v:
                walk(x)
    walk(data)
    return out


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass
    os.makedirs(OUT_DIR, exist_ok=True)
    all_stats = []
    failures = 0
    for cfg in PAGES:
        data, pg = build_page(cfg)
        st = stats_of(data, pg)
        errs = audit(data, pg, st)
        out = os.path.join(OUT_DIR, cfg['id'] + '.json')
        with io.open(out, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write('\n')
        print('WROTE', cfg['id'], 'blocks', st['blocks'], 'atoms', st['atoms'],
              'levels', st['levels'], 'features', st['features'],
              'skills', st['skills'], 'att', st['attachments'], 'prose', st['prose'],
              'missing', st['missing_atoms'], 'summary', st['summary_chars'])
        for w in pg.warnings:
            print('  WARN', w)
        for e in errs:
            failures += 1
            print('  ERR', e)
        st2 = {k: v for k, v in st.items() if not k.startswith('_')}
        st2['warnings'] = pg.warnings
        st2['errors'] = errs
        all_stats.append(st2)
    with io.open(STATS_PATH, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(all_stats, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print('TOTAL', len(all_stats), 'files; audit errors:', failures)


if __name__ == '__main__':
    main()
