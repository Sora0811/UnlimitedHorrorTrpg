# -*- coding: utf-8 -*-
"""血統批次 X8（17 檔）→ data/bloodline/*.json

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
    ('bloodline_悲風血統', '悲風血統', '非人類/魔幻本質/其他生物/悲風血統'),
    ('bloodline_戈隆血統', '戈隆血統', '非人類/魔幻本質/其他生物/戈隆血統'),
    ('bloodline_毒茸之侵略者', '毒茸之侵略者', '非人類/魔幻本質/其他生物/毒茸之侵略者'),
    ('bloodline_流魂街居民血統', '流魂街居民血統', '非人類/魔幻本質/其他生物/流魂街居民血統'),
    ('bloodline_清純的黑龍姬', '清純的黑龍姬', '非人類/魔幻本質/其他生物/清純的黑龍姬'),
    ('bloodline_白子之龍', '白子之龍', '非人類/魔幻本質/其他生物/白子之龍'),
    ('bloodline_神血英雄', '神血英雄', '非人類/魔幻本質/其他生物/神血英雄'),
    ('bloodline_聖寶石體質', '聖寶石體質', '非人類/魔幻本質/其他生物/聖寶石體質'),
    ('bloodline_聖戰天使', '聖戰天使', '非人類/魔幻本質/其他生物/聖戰天使'),
    ('bloodline_魔物娘史萊姆', '魔物娘史萊姆', '非人類/魔幻本質/其他生物/魔物娘史萊姆'),
    ('bloodline_猴子人', '猴子人', '非人類/魔幻本質/動物/猴子人'),
    ('bloodline_貓怪之靈', '貓怪之靈', '非人類/魔幻本質/動物/貓怪之靈'),
    ('bloodline_賢狼', '賢狼', '非人類/魔幻本質/動物/賢狼'),
    ('bloodline_仙民血統', '仙民血統', '非人類/魔幻本質/神話/仙民血統'),
    ('bloodline_泰坦', '泰坦', '非人類/魔幻本質/神話/泰坦'),
    ('bloodline_淮陰柳氏', '淮陰柳氏', '非人類/魔幻本質/神話/淮陰柳氏'),
    ('bloodline_牛頭人', '牛頭人', '非人類/魔幻本質/神話/牛頭人'),
]

CFG = {
    'bloodline_悲風血統': {'strays': {'A': ['紳士哲學']}},
    'bloodline_流魂街居民血統': {'header_override': {43: ('S', 'S 級：驕矜的新貴')}},
    'bloodline_清純的黑龍姬': {
        'exclude': [(19, 27)],
        'aliases': {'B': {'幽蘭之火': '幽藍之火'}},
        'extras': ['龍火引爆'],
    },
    'bloodline_神血英雄': {
        'strays': {'B': ['神行凌空']},
        'extras': ['英雄體魄'],
    },
    'bloodline_聖戰天使': {
        'levels_end_num': 139,
        'exclude': [(46, 96)],
        'extras': ['英雄體魄'],
    },
    'bloodline_魔物娘史萊姆': {
        'levels_end_num': 54,
        'exclude': [(54, 82)],
        'extras': ['水中君王'],
    },
}
# 需要 alias 的檔（與 header_override 併入同一 CFG，上面已併）
CFG['bloodline_流魂街居民血統']['aliases'] = {'A': {'聞見的止符': '聞見的異辭'}}
CFG['bloodline_流魂街居民血統']['extras'] = []

GENE_LOCK = ('你失去基因鎖，這在每個血統等級上提供一個負特性。這不會影響你進行基因鎖檢定，'
             '也不會讓你失去基因鎖的超凡表現。')

USED = set()
CUR = ''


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


def load_blocks(rel):
    raw = R.parse_blocks(SRC + rel)
    out = []
    for num, _off, t in raw:
        if '雜食者：' in t and '新生：' in t and '\n 新生：' in t:
            a, b = t.split('\n 新生：', 1)
            out.append((num, norm(a)))
            out.append((num, norm('新生：' + b)))
            continue
        if re.match(r'^\s*特性\s*[：:]', t) and ('\n' in t or '\r' in t):
            t2 = t.replace('\r\n', '\u241F').replace('\r', '\u241F').replace('\n', '\u241F')
            out.append((num, norm(t2)))
        else:
            out.append((num, norm(t)))
    strays = [norm(s[3]) for s in R.parse_strays(SRC + rel)]
    return out, strays


LEVEL_RE = re.compile(
    r'^(?:史萊姆\s*)?([DCBAS])\s*(?:(?:級|级|及)\s*)?'
    r'(?:\s*[：:]\s*(.*)|\s*[／/]\s*(.*)|\s+(.+))?$')
PRE_FIELD_RE = re.compile(r'^\s*(本質|前提|作者|限定|特殊|描述|總描述|可選規則)\s*[：:]\s*(.*)$')
LV_FIELD_RE = re.compile(r'^\s*(屬性|能量池|技能樹|特性|特殊|描述|價格|前提)\s*[：:]\s*(.*)$')
COLON_RE = re.compile(r'^\s*([^：:]{1,60}?)\s*[：:]')
SKILL_FIELD_RE = re.compile(
    r'^\s*(前提|價格|動作|能耗|射程|目標|範圍|持續|描述|效果|研發|增幅|可選|特殊|被動|注)\s*[：:]\s*(.*)$')
TREE_RE = re.compile(r'^(?:(?P<lvl>[DCBAS])\s*級\s*)?(?P<body>.*?技能樹)\s*[：:]?\s*$')

RANK_WORDS = ('雙特性', '三特性', '四特性', '五特性', '雙正特性一負特性', '正負特性', '負特性', '一負特性')
FIELD_NAMES = ('屬性', '能量池', '技能樹', '特性', '特殊', '描述', '價格', '前提', '本質')


def parse_trait(raw):
    raw = raw.strip()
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
    for chunk in re.split(r'[，,\u241F]', value):
        for raw in re.split(r'(?<=）)\s+(?=\S)', chunk.strip()):
            raw = raw.strip()
            if raw:
                out.append(parse_trait(raw))
    return out


def is_excluded(num, cfg):
    for a, b in cfg.get('exclude', []):
        if a <= num <= b:
            return True
    return False


def find_level_header(t, num, cfg):
    if num in cfg.get('header_override', {}):
        return cfg['header_override'][num]
    t = t.strip()
    m = LEVEL_RE.match(t)
    if not m:
        return None
    return (m.group(1), t)


def is_feature_start(t, traits, level, cfg):
    m = COLON_RE.match(t)
    if not m:
        return False
    nm = m.group(1).strip()
    if nm in FIELD_NAMES:
        return False
    if nm in cfg.get('extras', []):
        return True
    if nm.startswith('煌環-'):
        return True
    if nm in cfg.get('aliases', {}).get(level, {}):
        return True
    for tr in traits:
        if strip_spaces(nm) == strip_spaces(tr['name']):
            return True
        if header_base(nm) == trait_base(tr['name']):
            return True
    return False


def parse_pre(blocks, first_idx, id_):
    pre = blocks[1:first_idx]
    essence = None
    prereq = None
    summary = []
    prose = []
    in_desc = False
    for num, t in pre:
        USED.add(num)
        m = PRE_FIELD_RE.match(t)
        if m:
            label, val = m.group(1), m.group(2).strip()
            if label == '本質':
                essence = val
            elif label == '前提':
                prereq = val
            elif label == '限定':
                prereq = prereq or val
            elif label in ('作者', '特殊', '可選規則'):
                prose.append({'kind': 'prose', 'title': label, 'text': val})
                in_desc = False
            elif label in ('描述', '總描述'):
                in_desc = True
                summary.append(val)
        else:
            # 描述之前的導言 / 描述續段
            summary.append(t)
    if essence is None:
        essence = '魔幻本質'
    return essence, prereq, '\n\n'.join([s for s in summary if s]).strip(), prose


def join_blocks(a, b, blocks):
    parts = []
    for num, t in blocks:
        if a <= num <= b:
            USED.add(num)
            parts.append(t)
    return '\n\n'.join(parts)


def build_levels(blocks, first_idx, end_idx, cfg, strays_by_level):
    headers = []
    for idx in range(first_idx, end_idx):
        num, t = blocks[idx]
        if is_excluded(num, cfg):
            continue
        h = find_level_header(t, num, cfg)
        if h:
            headers.append((idx, h[0], h[1]))

    rows = []
    features = []
    extras_report = []
    placeholders = []

    for hpos, (h_idx, level, label) in enumerate(headers):
        h_num = blocks[h_idx][0]
        USED.add(h_num)
        end = headers[hpos + 1][0] if hpos + 1 < len(headers) else end_idx
        span = []
        for idx in range(h_idx + 1, end):
            num, t = blocks[idx]
            if is_excluded(num, cfg):
                continue
            span.append((num, t))

        # 先取特性清單（供特性段辨識）
        traits = []
        for num, t in span:
            m = LV_FIELD_RE.match(t)
            if m and m.group(1) == '特性':
                traits = parse_traits(m.group(2))
                break

        row = {
            'level': level, 'label': label, 'price': None, 'pool': None,
            'trees': [], 'traits': traits, 'special': None, 'text': None,
        }
        desc_parts = []
        feats = []
        cur = None
        seen_feature = False
        in_desc = False
        for num, t in span:
            USED.add(num)
            if not seen_feature:
                m = LV_FIELD_RE.match(t)
                if m:
                    lab, val = m.group(1), m.group(2).strip()
                    if lab == '屬性':
                        row['attributes'] = val
                    elif lab == '能量池':
                        row['pool'] = None if val == '無' else val
                    elif lab == '技能樹':
                        row['trees'] = [] if val == '無' else [val]
                    elif lab == '特性':
                        pass  # traits 已先取
                    elif lab == '特殊':
                        row['special'] = None if val == '無' else val
                    elif lab == '價格':
                        row['price'] = val
                    elif lab == '描述':
                        desc_parts.append(val)
                        in_desc = True
                    elif lab == '前提':
                        pass
                    in_desc = (lab == '描述')
                    continue
                if is_feature_start(t, traits, level, cfg):
                    seen_feature = True
                    m = COLON_RE.match(t)
                    nm = m.group(1).strip()
                    cur = {'num': num, 'header': nm, 'text': t[m.end():].strip()}
                    feats.append(cur)
                    in_desc = False
                    continue
                if in_desc:
                    desc_parts.append(t)
                else:
                    # 特性前其他文字（多為描述續段）
                    desc_parts.append(t)
            else:
                if is_feature_start(t, traits, level, cfg):
                    m = COLON_RE.match(t)
                    nm = m.group(1).strip()
                    cur = {'num': num, 'header': nm, 'text': t[m.end():].strip()}
                    feats.append(cur)
                elif cur is not None:
                    if cur['text']:
                        cur['text'] += '\n\n' + t
                    else:
                        cur['text'] = t

        # 游離段（原文不在 <p>）：合成特性段，參與同一套 trait↔feature 配對
        for stray_name in strays_by_level.get(level, []):
            hit = None
            for f in feats:
                if strip_spaces(f['header']) == strip_spaces(stray_name):
                    hit = f
                    break
            if hit is not None:
                continue
            full = None
            for s in CUR_STRAYS:
                m = COLON_RE.match(s)
                if m and strip_spaces(m.group(1).strip()) == strip_spaces(stray_name):
                    full = s
                    break
            if full is None:
                continue
            m = COLON_RE.match(full)
            feats.append({'num': None, 'header': stray_name, 'text': full[m.end():].strip()})
        row['text'] = '\n\n'.join([p for p in desc_parts if p]).strip() or None
        rows.append(row)

        # 配對 trait ↔ feature（同名 → 去提升前綴同名 → alias）
        assigned = {}
        used_f = set()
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
        alias = cfg.get('aliases', {}).get(level, {})
        for ti, tr in enumerate(traits):
            if ti in assigned:
                continue
            for fi, f in enumerate(feats):
                if fi in used_f:
                    continue
                target = alias.get(f['header'])
                if target and strip_spaces(target) in strip_spaces(tr['name']):
                    assigned[ti] = fi
                    used_f.add(fi)
                    break

        for ti, tr in enumerate(traits):
            if ti in assigned:
                f = feats[assigned[ti]]
                text = f['text']
            else:
                placeholders.append((level, tr['name']))
                if tr['name'] == '自由屬性分配':
                    text = row.get('attributes') or tr['name']
                elif tr['name'] == '失去基因鎖':
                    text = GENE_LOCK
                else:
                    text = tr['name']
            features.append({
                'name': tr['name'], 'level': level, 'rank': tr['rank'], 'text': text,
            })
        for fi, f in enumerate(feats):
            if fi in used_f:
                continue
            extras_report.append((level, f['header']))
            features.append({
                'name': f['header'], 'level': level, 'rank': '無', 'text': f['text'],
            })

    return rows, features, extras_report, placeholders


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
                # 被動 / 研發 / 增幅 / 可選 / 特殊 / 注：原文整行保留標籤併 effect 尾
                add = t.strip()
                item['effect'] = add if not item['effect'] else item['effect'] + '\n\n' + add
                current = 'effect'
            continue
        # 續段
        if current in ('text', 'effect'):
            if item[current]:
                item[current] += '\n\n' + t
            else:
                item[current] = t
        elif current in ('prerequisite',):
            item[current] += '\n\n' + t
        else:
            # 無標籤段落（少見）進 effect
            item['effect'] = t if not item['effect'] else item['effect'] + '\n\n' + t
            current = 'effect'
    return item


def parse_skills(blocks, start_idx, strays):
    seg_all = blocks[start_idx:]
    for num, _t in seg_all:
        USED.add(num)
    tree_heads = []
    for i, (num, t) in enumerate(seg_all):
        m = TREE_RE.match(t.strip())
        if m:
            tree_heads.append((i, m.group('lvl'), t.strip().rstrip('：:').strip()))
    skills_sections = []
    prose = []
    for k, (hi, lvl, title) in enumerate(tree_heads):
        end = tree_heads[k + 1][0] if k + 1 < len(tree_heads) else len(seg_all)
        seg = seg_all[hi + 1:end]
        # 找技能起點：價格前最近的非欄位行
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
            # effect/text 空字串正規化
            for key in ('text', 'effect'):
                if item[key] is not None:
                    item[key] = item[key].strip() or None
            items.append(item)
        if items:
            skills_sections.append({'kind': 'skills', 'title': title, 'items': items})
    return skills_sections, prose


def find_idx_by_num(blocks, num):
    for i, (n, _t) in enumerate(blocks):
        if n >= num:
            return i
    return len(blocks)


def build(id_, name, rel):
    global USED, CUR_STRAYS, CUR
    CUR = id_
    USED = set()
    blocks, strays = load_blocks(rel)
    cfg = CFG.get(id_, {})
    CUR_STRAYS = strays
    USED.add(blocks[0][0])  # 標題

    end_idx = len(blocks)
    if 'levels_end_num' in cfg:
        end_idx = find_idx_by_num(blocks, cfg['levels_end_num'])
    # 先找第一個等級標題
    first_idx = None
    for idx in range(1, end_idx):
        num, t = blocks[idx]
        if is_excluded(num, cfg):
            continue
        if find_level_header(t, num, cfg):
            first_idx = idx
            break
    if first_idx is None:
        raise ValueError('no level header: ' + id_)

    essence, prereq, summary, pre_prose = parse_pre(blocks, first_idx, id_)
    rows, features, extras_report, placeholders = build_levels(
        blocks, first_idx, end_idx, cfg, cfg.get('strays', {}))

    sections = []
    if rows:
        sections.append({'kind': 'levels', 'title': '主體等級', 'rows': rows})
    if features:
        sections.append({'kind': 'features', 'title': '特性詳述', 'items': features})

    skill_sections = []
    skill_prose = []
    if id_ == 'bloodline_聖戰天使':
        skill_start = find_idx_by_num(blocks, 146)
        skill_sections, skill_prose = parse_skills(blocks, skill_start, strays)
    elif id_ == 'bloodline_魔物娘史萊姆':
        skill_start = find_idx_by_num(blocks, 83)
        skill_sections, skill_prose = parse_skills(blocks, skill_start, strays)
    for s in skill_sections:
        sections.append(s)

    attachments = []
    if id_ == 'bloodline_聖戰天使':
        for a, b, nm in [(47, 56, '白刃'), (57, 66, '肉搏'), (67, 76, '槍械'),
                         (77, 86, '弓'), (87, 96, '弩')]:
            attachments.append({
                'name': nm, 'relation': '聖戰天使武器化模板',
                'text': join_blocks(a, b, blocks),
            })
    elif id_ == 'bloodline_清純的黑龍姬':
        attachments.append({
            'name': '龍姬的黑紗扇',
            'relation': 'C 級特性「上一輩的饋贈」贈予的裝備',
            'text': join_blocks(19, 27, blocks),
        })
    elif id_ == 'bloodline_魔物娘史萊姆':
        attachments.append({
            'name': '史萊姆洋裙', 'relation': '專屬裝備',
            'text': join_blocks(54, 82, blocks),
        })
    if attachments:
        sections.append({'kind': 'attachments', 'title': '附件', 'items': attachments})

    prose = []
    prose.extend(pre_prose)
    if id_ == 'bloodline_聖戰天使':
        prose.append({'kind': 'prose', 'title': '聖戰天使武器化後數據',
                      'text': join_blocks(46, 46, blocks)})
        prose.append({'kind': 'prose', 'title': '核石能量',
                      'text': join_blocks(140, 145, blocks)})
        # 標題段 139
        for num, _t in blocks:
            if num == 139:
                USED.add(num)
    prose.extend(skill_prose)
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
    missing = sorted(set(n for n, _t in blocks) - USED)
    return data, {
        'blocks': len(blocks),
        'unique_blocks': len(set(n for n, _t in blocks)),
        'missing': missing,
        'strays': strays,
        'extras': extras_report,
        'placeholders': placeholders,
        'n_levels': len(rows),
        'n_features': len(features),
        'n_skills': sum(len(s['items']) for s in skill_sections),
        'n_prose': len(prose),
        'n_attach': len(attachments),
        'summary_chars': len(summary),
    }


def dump(path, data):
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    stats = {}
    for id_, name, rel in FILES:
        data, st = build(id_, name, rel)
        path = os.path.join(OUT_DIR, id_ + '.json')
        dump(path, data)
        stats[id_] = st
        print(id_, 'levels', st['n_levels'], 'features', st['n_features'],
              'skills', st['n_skills'], 'prose', st['n_prose'], 'attach', st['n_attach'],
              'blocks', st['blocks'], 'missing', st['missing'])

if __name__ == '__main__':
    main()
