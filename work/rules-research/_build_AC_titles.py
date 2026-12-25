# -*- coding: utf-8 -*-
"""Build the three branch/option titles skipped by convert_title_reg.py.

Burst Linker / Soul Trigger / Hidden Weapon User.
Inputs: v6 REG tables + md-v2 verbatim prose (via Resource HTML blocks).
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REG_DIR = os.path.join(ROOT, 'work', 'experiment', 'v6', 'reg')
OUT_DIR = os.path.join(ROOT, 'data', 'title')
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R  # noqa: E402

SKIP_VALUES = ('', '原文無此欄', '—', '-', '－')
LEVEL_ORDER = ['D', 'C', 'B', 'A']


def norm(t):
    return re.sub(r'\s+', ' ', str(t).replace('\r', ' ').replace('\n', ' ')).strip()


def clean(v):
    v = (v or '').strip()
    return None if v in SKIP_VALUES else v


def parse_tables(sec):
    tables = []
    lines = sec.split('\n')
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith('|'):
            block = []
            while i < len(lines) and lines[i].lstrip().startswith('|'):
                block.append(lines[i].strip())
                i += 1
            if len(block) >= 2:
                hdr = [c.strip() for c in block[0].strip('|').split('|')]
                rows = []
                for l in block[1:]:
                    if set(l.replace('|', '').replace(' ', '')) <= set('-:'):
                        continue
                    rows.append([c.strip() for c in l.strip('|').split('|')])
                tables.append((hdr, rows))
        else:
            i += 1
    return tables


def reg_parts(name):
    s = io.open(os.path.join(REG_DIR, f'title_{name}.md'), encoding='utf-8').read()
    bounds = {}
    for key in ('1.', '2.', '3.', '4.', '5.', '6.'):
        bounds[key] = s.find('## ' + key)
    return s, bounds


def reg_identity(s):
    source = re.search(r'^- source:\s*(.+?)\s*$', s, re.M).group(1)
    sec1 = s[s.find('## 1.'):s.find('## 2.')]
    out = {'source': source, 'essence': None, 'prerequisite': None, 'oncePrice': None}
    for hdr, rows in parse_tables(sec1):
        for r in rows:
            if len(r) >= 2:
                if r[0] == '本質':
                    out['essence'] = clean(r[1])
                elif r[0] == '前提':
                    out['prerequisite'] = clean(r[1])
                elif r[0] == '一次性價格':
                    out['oncePrice'] = clean(r[1])
    return out


def reg_features(s):
    sec = s[s.find('## 3.'):s.find('## 4.')]
    out = []
    for hdr, rows in parse_tables(sec):
        idx = {h: k for k, h in enumerate(hdr)}
        if '特性名' not in idx:
            continue
        for r in rows:
            lv = clean(r[idx.get('級（區段）', idx.get('級'))]) or ''
            m = re.match(r'^(AA|S|A|B|C|D)(?:（(.*?)）)?', lv)
            level = m.group(1) if m else lv
            branch = m.group(2) if m and m.group(2) else None
            out.append({
                'name': clean(r[idx['特性名']]),
                'level': level,
                'rank': clean(r[idx['標記']]) or '無',
                'ref': clean(r[idx['段號']]) if '段號' in idx else None,
                'branch': branch,
            })
    return out


def source_blocks(rel):
    return [(no, norm(t)) for no, _off, t in R.parse_blocks(rel)]


def level_ranges(bt, headings):
    marks = []
    for lv, htext in headings:
        i = next(k for k, (_no, t) in enumerate(bt) if t == htext)
        marks.append((i, lv))
    out = {}
    for j, (i, lv) in enumerate(marks):
        end = marks[j + 1][0] if j + 1 < len(marks) else len(bt)
        out[lv] = bt[i + 1:end]
    return out


def strip_q(t):
    return t[1:].lstrip() if t.startswith('?') else t


def trim_ranges(by_level, pattern):
    rx = re.compile(pattern)
    out = {}
    for lv, blocks in by_level.items():
        cut = len(blocks)
        for i, (_no, t) in enumerate(blocks):
            if rx.match(t):
                cut = i
                break
        out[lv] = blocks[:cut]
    return out


def extract_features(feats, by_level, labels, strip_question=False):
    """feats: REG feature dicts (ordered). by_level: level -> source blocks."""
    result = []
    levels = {}
    for i, f in enumerate(feats):
        levels.setdefault(f['level'], []).append((i, f))
    for i, f in enumerate(feats):
        blks = by_level[f['level']]
        label = labels(f)
        order = levels[f['level']]
        pos_in_level = [k for k, (ix, _ff) in enumerate(order) if ix == i][0]
        starts = []
        for j, (_no, t) in enumerate(blks):
            tt = strip_q(t) if strip_question else t
            if tt.startswith(label + '：') or (' ' + label + '：') in tt:
                starts.append((j, tt))
        if not starts:
            raise RuntimeError(f'feature not found: {f["level"]} {f["name"]} label={label}')
        st = starts[0][0]
        end = len(blks)
        # next distinct source block that starts any later feature in this level
        later_starts = []
        for ix, ff in order[pos_in_level + 1:]:
            lb = labels(ff)
            for j, (_no, t) in enumerate(blks):
                tt = strip_q(t) if strip_question else t
                if tt.startswith(lb + '：') or (' ' + lb + '：') in tt:
                    later_starts.append(j)
                    break
        if later_starts:
            end = min([x for x in later_starts if x > st] or [end])
        parts = []
        for j in range(st, end):
            t = blks[j][1]
            if strip_question:
                t = strip_q(t)
            if j == st:
                p = t.find(label + '：')
                t = t[p + len(label) + 1:]
            parts.append(t.strip())
        text = '\n\n'.join(x for x in parts if x)
        # shared paragraph: cut at the next feature's label
        if pos_in_level + 1 < len(order):
            nxt = labels(order[pos_in_level + 1][1])
            marker = nxt + '：'
            if marker in text:
                text = text.split(marker, 1)[0]
        it = {
            'name': f['name'],
            'level': f['level'],
            'rank': f['rank'],
            'text': text.strip(),
            'ref': f['ref'],
        }
        result.append(it)
    return result


# ---------------------------------------------------------------------------
# Burst Linker
# ---------------------------------------------------------------------------
COLORS = [('紅', '遠程攻擊'), ('藍', '近距攻擊'), ('黃', '間接攻擊'), ('紫', '中距攻擊'),
          ('綠', '防守'), ('橙', '遠程間接'), ('黑', '吸收'), ('白', '偏轉'), ('金屬', '異常免疫')]
BL_REL = '資源/稱號/技巧類/超頻連線者（Burst Linker）'


def build_bl():
    s, b = reg_parts('超頻連線者（Burst Linker）')
    ident = reg_identity(s)
    bt = source_blocks(BL_REL)
    by_level_blocks = level_ranges(bt, [('D', 'D級：Rank.I'), ('C', 'C級：Rank.II'),
                                        ('B', 'B級：Rank.III'), ('A', 'A級：Rank.VI')])
    by_level_blocks = trim_ranges(by_level_blocks, r'^特殊物品：')
    regf = reg_features(s)
    feats = extract_features(regf, by_level_blocks, lambda f: f['name'])
    # summary: all page-head narrative (p3-p7), color table rendered line by line
    raw = R.parse_blocks(BL_REL)
    def raw_text(no):
        return raw[no - 1][2]
    p3 = norm(raw_text(3))
    p4 = norm(raw_text(4))
    p5p6 = norm(raw_text(5)) + norm(raw_text(6))
    color_lines = [norm(x) for x in raw_text(7).splitlines() if x.strip()]
    summary = p3 + '\n\n' + p4 + '\n\n' + p5p6 + '\n\n' + '\n'.join(color_lines)
    # levels
    rows = []
    labels = {'D': 'Rank.I', 'C': 'Rank.II', 'B': 'Rank.III', 'A': 'Rank.VI'}
    for lv in LEVEL_ORDER:
        tr = [{'name': f['name'], 'rank': f['rank']} for f in feats if f['level'] == lv]
        special = '由於沒有能量池，額外獲得1個特性' if lv == 'D' else None
        rows.append({
            'level': lv, 'label': labels[lv], 'price': f'{lv}+' + {'D': '1000', 'C': '2000', 'B': '4000', 'A': '8000'}[lv],
            'pool': None, 'trees': [f'開啓{lv}級超頻技能樹'], 'traits': tr,
            'special': special, 'text': None, 'branch': None,
        })
    # skills from REG §5 tables
    sec5 = s[b['5.']:b['6.']]
    skills = []
    for part in re.split(r'\n(?=### )', sec5):
        mt = re.match(r'###\s+(.*)', part)
        if not mt:
            continue
        br = re.sub(r'（[^（）]*）$', '', mt.group(1)).strip()
        for hdr, trows in parse_tables(part):
            if '名稱' not in hdr:
                continue
            idx = {h: k for k, h in enumerate(hdr)}
            for r in trows:
                def g(key):
                    k = idx.get(key)
                    return clean(r[k]) if k is not None and k < len(r) else None
                it = {
                    'name': g('名稱'), 'level': g('級'), 'price': g('價格'), 'branch': br,
                    'action': g('動作'), 'cost': g('消耗'), 'range': g('射程'), 'area': g('範圍'),
                    'target': g('目標'), 'duration': g('持續'), 'text': g('描述'),
                    'effect': g('效果'), 'note': None, 'ref': g('段號'),
                }
                if g('前提'):
                    it['prerequisite'] = g('前提')
                if it['name'] == '強化外裝・武器/防具/載具':
                    it['note'] = ('特殊：你能選擇一把你已有的武器/防具/載具，轉化爲強化外裝，'
                                  '能在變身成對戰虛擬角色時應用投資在此強化外裝上的強化改造。\n\n'
                                  '你可以重複獲得本能力。')
                skills.append(it)
    # BIC attachment
    bic_text = '\n\n'.join(bt[k][1] for k in range(36, 41))  # 本質..連接
    attachments = [{'kind': 'attachments', 'title': '特殊物品：BIC', 'items': [
        {'name': 'BIC', 'relation': '裝備', 'text': bic_text, 'ref': 'p35–p41'}]}]
    # options
    opt = {
        'kind': 'options', 'title': '顏色選擇', 'choose': 1,
        'note': '購買稱號時必須從下列顏色中選定一項，選定後不可更改；強化項目僅限對應顏色或共通。'
                '此頁選擇顏色後只顯示該顏色與共通的強化項目（未選＝全部預覽）。',
        'rule': '「按顏色分類，購買稱號時必須選擇其中一個顏色：」「你只能購買對戰虛擬角色強化樹內對應你的對戰虛擬角色顏色或共通的強化項目。」',
        'allowMulti': False,
        'options': [{'id': c, 'name': c, 'benefits': {'特色': text}} for c, text in COLORS],
    }
    matrix = {
        'kind': 'matrix', 'title': '顏色→特色與強化樹開啓矩陣',
        'headers': ['顏色', '特色', '顏色強化樹', '共通強化樹', '互斥'],
        'rows': [[c, text, 'D／C／B／A 級', 'D／C 級',
                  '購買稱號時 9 選 1，選定後不可更改；僅可購買同色或共通項目'] for c, text in COLORS],
    }
    prose = {'kind': 'prose', 'title': '對戰虛擬角色強化樹規則',
             'text': bt[42][1] + '\n\n' + bt[43][1]}
    sections = [
        prose, matrix, opt,
        {'kind': 'levels', 'title': '主體等級', 'rows': rows},
        {'kind': 'features', 'title': '特性詳述', 'items': feats},
        *attachments,
        {'kind': 'skills', 'title': '對戰虛擬角色強化樹', 'branch': None, 'items': skills},
    ]
    d = {
        'schema': 'uhtrpg-resource/1', 'id': 'title_超頻連線者（Burst Linker）',
        'type': '稱號', 'name': '超頻連線者（Burst Linker）', **ident,
        'summary': summary, 'sections': sections,
    }
    return d


# ---------------------------------------------------------------------------
# Soul Trigger
# ---------------------------------------------------------------------------
ST_REL = '資源/稱號/戰士類/靈魂觸發者'
ST_STYLES = ['刀鋒', '戰刀', '撞針', '權杖', '加農', '大鐮', '戰斧']


def build_st():
    s, b = reg_parts('靈魂觸發者')
    ident = reg_identity(s)
    bt = source_blocks(ST_REL)
    raw = R.parse_blocks(ST_REL)
    by_level_blocks = level_ranges(bt, [('D', 'D 級'), ('C', 'C 級'), ('B', 'B 級'), ('A', 'A 級')])
    by_level_blocks = trim_ranges(
        by_level_blocks, r'^(現在開始你可以對魂技進行|刀鋒：?$|戰刀：?$|撞針：?$|權杖：?$|加農：?$|大鐮：?$|戰斧：?$)')
    regf = reg_features(s)
    feats = extract_features(regf, by_level_blocks, lambda f: f['name'], strip_question=True)
    summary = norm(raw[1][2])
    # levels: shared row + 7 style rows per level
    rows = []
    general_text = {
        'D': bt[5][1] + '\n\n' + bt[6][1],
        'C': '根據你選擇的風格，你的標準魂力武器提升至 C 級，並且你對應獲得以下特性：',
        'B': '根據你選擇的風格，你的標準魂力武器提升至 B 級，並且你對應獲得以下特性：',
        'A': '根據你選擇的風格，你的標準魂力武器提升至 A 級，並且你對應獲得以下特性：',
    }
    prices = {'D': 'D+1000', 'C': 'C+2000', 'B': 'B+4000', 'A': 'A+8000'}
    for lv in LEVEL_ORDER:
        rows.append({
            'level': lv, 'label': f'{lv} 級', 'price': prices[lv],
            'pool': '魂力' if lv == 'D' else None, 'trees': [], 'traits': [],
            'special': None, 'text': general_text[lv], 'branch': None,
        })
        for st in ST_STYLES:
            rows.append({
                'level': lv, 'label': f'{lv} 級風格', 'price': None, 'pool': None,
                'trees': [f'{st}技能樹'], 'traits': [{'name': st, 'rank': '無'}],
                'special': None, 'text': None, 'branch': st,
            })
    # skills from REG §5 for metadata, source blocks for verbatim performance/charge text
    sec5 = s[b['5.']:b['6.']]
    reg_skills = []
    for part in re.split(r'\n(?=### )', sec5):
        mt = re.match(r'###\s+(.*)', part)
        if not mt:
            continue
        br = re.sub(r'技能樹$', '', mt.group(1)).strip()
        for hdr, trows in parse_tables(part):
            if '名稱' not in hdr:
                continue
            idx = {h: k for k, h in enumerate(hdr)}
            for r in trows:
                def g(key):
                    k = idx.get(key)
                    return clean(r[k]) if k is not None and k < len(r) else None
                reg_skills.append({'name': g('名稱'), 'level': g('級'), 'price': g('價格'),
                                   'branch': br, 'ref': g('段號'), 'a': g('動作'), 'c': g('消耗')})
    names = {x['name'] for x in reg_skills}
    stop_re = re.compile(r'^(AA|S|A|B|C|D)\s*級')
    style_re = re.compile(r'^(刀鋒|戰刀|撞針|權杖|加農|大鐮|戰斧)：?$')
    def is_stop(t):
        return bool(stop_re.match(t)) or bool(style_re.match(t)) or t in ('技能樹：', '魂力武器：')
    def is_name(t):
        return any(t == n or (t.startswith(n + ' ') and len(t) - len(n) <= 40) for n in names)
    start_idx = {}
    for i, (_no, t) in enumerate(bt):
        for n in names:
            if (t == n or (t.startswith(n + ' ') and len(t) - len(n) <= 40)) and n not in start_idx:
                start_idx[n] = i
    skills = []
    for meta in reg_skills:
        n = meta['name']
        i = start_idx[n]
        j = i + 1
        body = []
        while j < len(bt) and not is_stop(bt[j][1]) and not is_name(bt[j][1]):
            body.append(bt[j][1])
            j += 1
        cost = effect = overload = special = toxdef = None
        charge = []
        in_charge = False
        k = 0
        while k < len(body):
            t = body[k]
            if t.startswith('魂力消耗：'):
                cost = t.split('：', 1)[1].strip()
            elif t.startswith('技能性能：'):
                effect = t.split('：', 1)[1].strip()
            elif t.startswith('充能效果'):
                in_charge = True
            elif t.startswith('OVER LOAD'):
                in_charge = False
                rest = t.split('：', 1)[1].strip() if '：' in t else ''
                if not rest and k + 1 < len(body):
                    rest = body[k + 1]
                    k += 1
                overload = rest
            elif t.startswith('特殊：'):
                special = t
            elif t.startswith('（毒素：'):
                toxdef = t
            elif in_charge and t.startswith('?'):
                charge.append(t)
            elif t == '?':
                pass  # stray page-end artifact p616
            else:
                raise RuntimeError(f'unrecognised skill block {n}: {t}')
            k += 1
        note_parts = []
        if charge:
            note_parts.append('充能效果：\n' + '\n'.join(charge))
        if overload is not None:
            note_parts.append('OVER LOAD：' + overload)
        if special:
            note_parts.append(special)
        if toxdef:
            note_parts.append(toxdef)
        skills.append({
            'name': n, 'level': meta['level'], 'price': meta['price'], 'branch': meta['branch'],
            'action': '標準動作', 'cost': f'{cost} 點魂力' if cost else None,
            'range': None, 'area': None, 'target': None, 'duration': None,
            'text': None, 'effect': effect, 'note': '\n\n'.join(note_parts) or None,
            'ref': meta['ref'],
        })
    # options benefits from the 28 style traits
    fmap = {(f['level'], f['name']): f['text'] for f in feats}
    opt = {
        'kind': 'options', 'title': '魂力風格選擇', 'choose': 1,
        'note': 'D 級時從下列魂力風格中選定一項並獲得；選定後不可更改，之後的每一級都只能選擇這個風格。'
                '所選風格決定可購買的標準魂力武器與魂技技能樹。此頁選擇風格後只顯示該風格的魂技（未選＝全部預覽）。',
        'rule': '「你需從以下幾個魂力風格中選擇一個獲得，選擇之後不可更改，之後的每一級都只能選擇這個風格。」',
        'allowMulti': False,
        'options': [{'id': st, 'name': st, 'benefits': {lv: fmap[(lv, st)] for lv in LEVEL_ORDER}}
                    for st in ST_STYLES],
    }
    # matrix with weapon growth
    sec4 = s[b['4.']:b['5.']]
    att_rows = []
    for hdr, trows in parse_tables(sec4):
        if '名稱' not in hdr:
            continue
        idx = {h: k for k, h in enumerate(hdr)}
        for r in trows:
            att_rows.append({
                'style': clean(r[idx['所屬區段']]), 'name': clean(r[idx['名稱']]),
                'ref': clean(r[idx['段號範圍']]), 'price': clean(r[idx['價格']]),
            })
    weapon = {(a['style'], a['name']): (a['name'], a['ref'], a['price']) for a in att_rows}
    # derive level from price prefix
    def wname(style, lv):
        for a in att_rows:
            if a['style'] == style and a['price'] and a['price'].startswith(lv + '+'):
                return a['name']
        raise RuntimeError(f'weapon not found {style}/{lv}')
    matrix = {
        'kind': 'matrix', 'title': '風格→魂力武器與技能樹矩陣',
        'headers': ['風格', 'D 級魂力武器', 'C 級魂力武器', 'B 級魂力武器', 'A 級魂力武器', '技能樹', '互斥'],
        'rows': [[st] + [wname(st, lv) for lv in LEVEL_ORDER] + [f'{st}技能樹',
                 '與其餘 6 風格互斥（7 選 1），選定後不可更改'] for st in ST_STYLES],
    }
    # attachments: full weapon specs from source blocks
    weapon_blks = []
    for i, (_no, t) in enumerate(bt):
        if t == '魂力武器：':
            # collect until '技能樹：'
            j = i + 1
            while j < len(bt) and bt[j][1] != '技能樹：':
                weapon_blks.append(bt[j])
                j += 1
    head_re = re.compile(r'^(AA|S|A|B|C|D)\s*級：\s*(.+?)\s*（\s*([A-Z]{1,2}\+\d+)\s*）$')
    form_heads = []
    for i, (_no, t) in enumerate(weapon_blks):
        m = head_re.match(t)
        if m:
            form_heads.append((i, m.group(1), m.group(2).strip(), m.group(3)))
    forms = []
    for j, (i, lv, nm, price) in enumerate(form_heads):
        end = form_heads[j + 1][0] if j + 1 < len(form_heads) else len(weapon_blks)
        text = '\n\n'.join(weapon_blks[k][1] for k in range(i + 1, end)).strip()
        forms.append({'level': lv, 'name': nm, 'price': price, 'text': text})
    # attach refs from REG §4 by name
    refmap = {a['name']: a['ref'] for a in att_rows}
    style_of_name = {a['name']: a['style'] for a in att_rows}
    att_sections = []
    for st in ST_STYLES:
        items = []
        for f in forms:
            if style_of_name.get(f['name']) != st:
                continue
            items.append({'name': f['name'], 'relation': '構成', 'text': f['text'],
                          'ref': refmap.get(f['name'])})
        att_sections.append({'kind': 'attachments', 'title': f'{st}魂力武器', 'items': items})
    prose1 = {'kind': 'prose', 'title': '魂技充能與過載', 'text': bt[2][1]}
    prose2 = {'kind': 'prose', 'title': '魂技發動', 'text': bt[3][1]}
    sections = [
        prose1, prose2, matrix, opt,
        {'kind': 'levels', 'title': '主體等級', 'rows': rows},
        {'kind': 'features', 'title': '特性詳述', 'items': feats},
        *att_sections,
        {'kind': 'skills', 'title': '魂技技能樹', 'branch': None, 'items': skills},
    ]
    d = {
        'schema': 'uhtrpg-resource/1', 'id': 'title_靈魂觸發者', 'type': '稱號', 'name': '靈魂觸發者',
        **ident, 'summary': summary, 'sections': sections,
    }
    return d


# ---------------------------------------------------------------------------
# Hidden Weapon User
# ---------------------------------------------------------------------------
AQ_REL = '資源/稱號/戰士類/暗器使'
AQ_STYLES = ['體流', '技流', '器流']


def build_aq():
    s, b = reg_parts('暗器使')
    ident = reg_identity(s)
    bt = source_blocks(AQ_REL)
    raw = R.parse_blocks(AQ_REL)
    by_level_blocks = level_ranges(bt, [('D', 'D級：'), ('C', 'C級：'), ('B', 'B級')])
    by_level_blocks = trim_ranges(by_level_blocks, r'^開啓暗器師')
    regf = reg_features(s)
    def label(f):
        return f['name'][3:] if f['name'].startswith('提升-') else f['name']
    feats = extract_features(regf, by_level_blocks, label)
    summary = '\n\n'.join([norm(raw[3][2]).split('：', 1)[1], norm(raw[4][2]), norm(raw[5][2]),
                           norm(raw[6][2]), norm(raw[7][2]), norm(raw[8][2])])
    # levels
    rows = []
    prices = {'D': 'D+1000', 'C': 'C+2000', 'B': 'B+4000'}
    texts = {
        'D': '小李飛刀，例無虛發。',
        'C': '"何爲暗器，暗中使用，克敵制勝的特殊武器方爲暗器。如果敵人已知你要使用它，那麼他就不再是暗器，而是明器。" ——唐門六訓其一。',
        'B': '天下的暗器共有三百六十餘種，但其中最成功、最可怕的就是孔雀翎。\n\n從外表看來，孔雀翎是個由純金鑄成、閃閃發光的圓筒，上面有兩道樞紐，按下樞紐，筒裏的暗器便飛射而出，據說這些暗器發出來時，美麗得就像孔雀開屏一樣，輝煌燦爛，然而，就在你被這種驚人的生靈感動得目瞪神迷時，它已經要了你的性命。——《孔雀翎》',
    }
    for lv in ('D', 'C', 'B'):
        rows.append({
            'level': lv, 'label': f'{lv} 級', 'price': prices[lv], 'pool': None,
            'trees': [f'你選擇一個流派，開啓暗器使對應流派{lv}級技能樹'],
            'traits': [{'name': f['name'], 'rank': f['rank']} for f in feats if f['level'] == lv],
            'special': '由於沒有能量池，額外獲得一個特性。' if lv == 'D' else None,
            'text': texts[lv], 'branch': None,
        })
    # skills from REG §5
    sec5 = s[b['5.']:b['6.']]
    skills = []
    for part in re.split(r'\n(?=### )', sec5):
        mt = re.match(r'###\s+(.*)', part)
        if not mt:
            continue
        heading = mt.group(1)
        m = re.match(r'^(\S+?)技能樹', heading)
        br = m.group(1) if m else heading
        for hdr, trows in parse_tables(part):
            if '名稱' not in hdr:
                continue
            idx = {h: k for k, h in enumerate(hdr)}
            for r in trows:
                def g(key):
                    k = idx.get(key)
                    return clean(r[k]) if k is not None and k < len(r) else None
                it = {
                    'name': g('名稱'), 'level': g('級'), 'price': g('價格'), 'branch': br,
                    'action': g('動作'), 'cost': g('消耗'), 'range': g('射程'), 'area': g('範圍'),
                    'target': g('目標'), 'duration': g('持續'), 'text': g('描述'),
                    'effect': g('效果'), 'note': None, 'ref': g('段號'),
                }
                if g('前提'):
                    it['prerequisite'] = g('前提')
                extras = []
                for h in hdr:
                    if h in ('名稱', '級', '價格', '前提', '動作', '消耗', '射程', '目標', '範圍',
                             '持續', '描述', '效果', '段號', '產生實體'):
                        continue
                    v = g(h)
                    if v:
                        extras.append(f'{h}：{v}')
                if extras:
                    it['note'] = '\n'.join(extras)
                skills.append(it)
    opt = {
        'kind': 'options', 'title': '流派選擇', 'choose': 1,
        'note': '獲得本稱號時必須在體流、技流、器流中選擇一條路線，選定後不得變更，每級獲得對應流派效果；'
                '可重複購買本稱號以學習其他流派：第二次購買分數減半，第三次購買無需花費分數。'
                '此頁勾選多項＝預覽已掌握的多個流派（未選＝全部預覽）。',
        'rule': '「一名暗器使需要選擇他的戰鬥風格，在獲得暗器使訓練時，他必須在三條路線中選擇一條，不得變更，每級獲得對應流派的效果。但是他也可以重複購買此稱號，來學習其他兩個流派的戰鬥風格，第二次購買時，分數減半，第三次購買時，無需花費分數。」',
        'allowMulti': True, 'previewMulti': True,
        'options': [{'id': st, 'name': st, 'benefits': {'簡介': bt[{ '體流': 6, '技流': 7, '器流': 8 }[st]][1].split('：', 1)[1]}}
                    for st in AQ_STYLES],
    }
    matrix = {
        'kind': 'matrix', 'title': '流派→技能樹開啓矩陣',
        'headers': ['流派', 'D 級開啓', 'C 級開啓', 'B 級開啓', '互斥／重購'],
        'rows': [[st, f'{st} D 級技能樹', f'{st} C 級技能樹', f'{st} B 級技能樹',
                  '首購 3 選 1，選定後不得變更；可重購稱號學習其他流派（第二次分數減半、第三次免費）']
                 for st in AQ_STYLES],
    }
    prose = {'kind': 'prose', 'title': '全頁特殊規則',
             'text': bt[9][1] + '\n\n' + bt[10][1] + '\n\n' + bt[11][1]}
    skills_sec = {'kind': 'skills', 'title': '暗器使技能樹', 'branch': None, 'items': skills}
    sections = [
        prose, matrix, opt,
        {'kind': 'levels', 'title': '主體等級', 'rows': rows},
        {'kind': 'features', 'title': '特性詳述', 'items': feats},
        skills_sec,
    ]
    d = {
        'schema': 'uhtrpg-resource/1', 'id': 'title_暗器使', 'type': '稱號', 'name': '暗器使',
        **ident, 'summary': summary, 'sections': sections,
    }
    return d


def main():
    for name, fn in [('超頻連線者（Burst Linker）', build_bl), ('靈魂觸發者', build_st), ('暗器使', build_aq)]:
        d = fn()
        path = os.path.join(OUT_DIR, f'title_{name}.json')
        io.open(path, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
        counts = {}
        for sec in d['sections']:
            k = sec['kind']
            if k == 'levels':
                counts['levels_rows'] = counts.get('levels_rows', 0) + len(sec['rows'])
            elif k == 'features':
                counts['features'] = counts.get('features', 0) + len(sec['items'])
            elif k == 'skills':
                counts['skills'] = counts.get('skills', 0) + len(sec['items'])
            elif k == 'attachments':
                counts['attachments'] = counts.get('attachments', 0) + len(sec['items'])
            elif k == 'options':
                counts['options'] = len(sec['options'])
            elif k == 'matrix':
                counts['matrices'] = counts.get('matrices', 0) + 1
            elif k == 'prose':
                counts['prose'] = counts.get('prose', 0) + 1
        print(name, counts, 'chars', len(json.dumps(d, ensure_ascii=False)))


if __name__ == '__main__':
    main()
