# -*- coding: utf-8 -*-
"""GZ4：惡魔果實 15 檔（14 果實 + 總綱）→ data/gaizao/*.json

玩家文字一律由原文 blocks（build.rule_digest.parse_blocks）程式化抽取；
md-v2 只用來互證。原文段內的 LF/CRLF 只作排版換行處理（CRLF 併為空白、
LF 拆為邏輯行；重組時用 \\n\\n），不改字。
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R  # noqa: E402

SRC_DIR = '資源/改造/特異本質改造/惡魔果實/'
OUT_DIR = os.path.join(ROOT, 'data', 'gaizao')
MD_DIR = os.path.join(ROOT, 'md-v2', '資源', '改造')

FRUITS = [
    ('自然系/火焰果實', 'gaizao_火焰果實', '火焰果實'),
    ('自然系/冰霜果實', 'gaizao_冰霜果實', '冰霜果實'),
    ('自然系/沙之果實', 'gaizao_沙之果實', '沙之果實'),
    ('自然系/閃光果實', 'gaizao_閃光果實', '閃光果實'),
    ('自然系/熔岩果實', 'gaizao_熔岩果實', '熔岩果實'),
    ('自然系/響雷果實', 'gaizao_響雷果實', '響雷果實'),
    ('動物系/人人果實', 'gaizao_人人果實', '人人果實'),
    ('超人系/刀刃果實', 'gaizao_刀刃果實', '刀刃果實'),
    ('超人系/幽靈果實', 'gaizao_幽靈果實', '幽靈果實'),
    ('超人系/炸彈果實', 'gaizao_炸彈果實', '炸彈果實'),
    ('超人系/甜甜果實', 'gaizao_甜甜果實', '甜甜果實'),
    ('超人系/荷爾蒙果實', 'gaizao_荷爾蒙果實', '荷爾蒙果實'),
    ('超人系/震震果實', 'gaizao_震震果實', '震震果實'),
    ('超人系/橡膠果實', 'gaizao_橡膠果實', '橡膠果實'),
]

TOTAL = ('總綱', 'gaizao_惡魔果實_總綱', '惡魔果實（總綱）')

# 個別頁面的特殊結構；一般頁面走通用 parser。
SPECIAL = {
    '甜甜果實': {'feature_alias': {'非凡美貌': '傾城之貌'}},
    '炸彈果實': {'extra_skills': ['呼吸爆炸', '惡性爆炸']},
    '橡膠果實': {'extra_skills': ['覺醒']},
    '震震果實': {'extra_prose': ['說明']},
    '閃光果實': {'attachment': {'start': '光能天叢雲劍', 'relation': '生成'}},
}

# 總綱：依原文小標分 prose 段（block 號為 1-based，含首尾）。
TOTAL_PROSE = [
    ('公共特性', 4, 8),
    ('超人系果實', 9, 12),
    ('自然系果實', 13, 15),
    ('元素化', 16, 18),
    ('動物系果實', 19, 26),
    ('變身', 27, 32),
    ('藍波球', 33, 37),
    ('動物系增強', 38, 38),
    ('動物系失控', 39, 47),
    ('動物系暴走', 48, 48),
    ('藥效', 49, 49),
    ('智力強化形態', 50, 51),
    ('腳力強化形態', 52, 53),
    ('重量強化形態', 54, 55),
    ('腕力強化形態', 56, 57),
    ('跳躍強化形態', 58, 59),
    ('角力強化形態', 60, 61),
    ('皮毛強化形態', 62, 63),
    ('暴走狀態', 64, 70),
]

BAD_RE = re.compile(
    r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG'
)


def raw_blocks(rel):
    return [b[2] for b in R.parse_blocks(SRC_DIR + rel)]


def make_lines(raw):
    lines = []
    for bi, text in enumerate(raw, 1):
        # 原文塊內 CRLF 是排版換行（連同前後空白併為單一空白）；LF 用來切開相連的小標/特性。
        t = re.sub(r'[ \t]*\r\n[ \t]*', ' ', text).replace('\r', ' ')
        for part in t.split('\n'):
            part = part.strip()
            if part:
                lines.append({'text': part, 'block': bi})
    return lines


def strip_prefix(text, prefix):
    assert text.startswith(prefix), (prefix, text[:80])
    return text[len(prefix):].lstrip()


def strip_colon(text):
    return text.strip().rstrip('：:').strip()


def tier_from_price(price):
    if not price:
        return None
    p = re.sub(r'\s+', '', price)
    m = re.match(r'^(AA|S|A|B|C|D)\+', p)
    return m.group(1) if m else None


def extract_subtype(title):
    m = re.search(r'[（(]([^（）()]+)[）)]\s*$', title)
    return m.group(1).strip() if m else ''


def parse_traits(text):
    text = text.strip()
    if text.endswith('。'):
        text = text[:-1]
    out = []
    for item in re.split(r'[，,]', text):
        item = item.strip()
        if not item:
            continue
        m = re.match(r'^(.+?)\s*[（(]([^（）()]+)[）)]\s*$', item)
        if m:
            out.append({'name': m.group(1).strip(), 'rank': m.group(2).strip()})
        else:
            out.append({'name': item, 'rank': '無'})
    return out


def norm_ws(s):
    return re.sub(r'\s+', '', s)


def walk_strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from walk_strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from walk_strings(v)


def compress_blocks(block_dests):
    """block 號 → 去向；連續同去向合併成 1-3 形式。"""
    items = []
    for b in sorted(block_dests):
        label = ' + '.join(sorted(block_dests[b]))
        items.append((b, label))
    out = []
    i = 0
    while i < len(items):
        start, label = items[i]
        end = start
        i += 1
        while i < len(items) and items[i][1] == label and items[i][0] == end + 1:
            end = items[i][0]
            i += 1
        rng = str(start) if start == end else f'{start}–{end}'
        out.append(f'{rng}→{label}')
    return '；'.join(out)


def find_first_label(texts, prefix):
    for i, t in enumerate(texts):
        if t.startswith(prefix):
            return i
    return None


def find_exact_or_prefix(texts, name):
    return [i for i, t in enumerate(texts)
            if t == name or t.startswith(name + '：') or t.startswith(name + ':')]


def build_fruit(rel, ident, name):
    raw = raw_blocks(rel)
    lines = make_lines(raw)
    texts = [l['text'] for l in lines]
    assert texts, rel
    used = set()
    dests = {}

    def mark(i, dest):
        used.add(i)
        dests.setdefault(i, set()).add(dest)

    # 標題行：name 用名單名；括號中的系別作 row.label；標題異名列報告。
    mark(0, 'name+label')
    title = texts[0]
    label = extract_subtype(title)

    price_idxs = [i for i, t in enumerate(texts) if t.startswith('價格：')]
    assert price_idxs, rel
    top_price_i = price_idxs[0]
    price = strip_prefix(texts[top_price_i], '價格：').strip()
    mark(top_price_i, 'oncePrice/levels.price')
    level = tier_from_price(price)
    assert level, (rel, price)

    attr_i = find_first_label(texts, '屬性：')
    attr = None
    if attr_i is not None:
        attr = strip_prefix(texts[attr_i], '屬性：').strip()
        mark(attr_i, 'levels.attributes')

    pool_i = find_first_label(texts, '能量池：')
    pool = None
    if pool_i is not None:
        v = strip_prefix(texts[pool_i], '能量池：').strip()
        pool = None if v == '無' else v
        mark(pool_i, 'levels.pool')

    tree_i = find_first_label(texts, '技能樹：')
    trees = []
    tree_name = None
    if tree_i is not None:
        v = strip_prefix(texts[tree_i], '技能樹：').strip()
        if v != '無':
            trees = [v]
            tree_name = re.sub(r'^開啓\s*', '', v).strip()
        mark(tree_i, 'levels.trees')

    trait_i = find_first_label(texts, '特性：')
    assert trait_i is not None, rel
    traits = parse_traits(strip_prefix(texts[trait_i], '特性：'))
    mark(trait_i, 'levels.traits')
    trait_names = [t['name'] for t in traits]
    aliases = SPECIAL.get(name, {}).get('feature_alias', {})
    detail_names = {t['name']: aliases.get(t['name'], t['name']) for t in traits}

    special_i = find_first_label(texts, '特殊：')
    special = None
    if special_i is not None:
        special = strip_prefix(texts[special_i], '特殊：').strip()
        mark(special_i, 'levels.special')

    desc_i = find_first_label(texts, '描述：')
    assert desc_i is not None, rel
    summary_parts = [strip_prefix(texts[desc_i], '描述：').strip()]
    mark(desc_i, 'summary')
    heading_prefixes = {detail_names[n] + '：' for n in trait_names}
    stop_prefixes = ('價格：', '屬性：', '能量池：', '技能樹：', '特性：', '特殊：', '修煉：', '描述：')
    j = desc_i + 1
    while j < len(texts):
        s = texts[j]
        if s.startswith(stop_prefixes) or any(s.startswith(h) for h in heading_prefixes):
            break
        summary_parts.append(s)
        mark(j, 'summary')
        j += 1
    summary = '\n\n'.join(p for p in summary_parts if p)
    assert summary.strip(), rel

    # 技能起點：所有後續「價格：」的前一行，再加上原文無價的能力標題。
    skill_starts = [pi - 1 for pi in price_idxs[1:]]
    for extra_name in SPECIAL.get(name, {}).get('extra_skills', []):
        cands = find_exact_or_prefix(texts, extra_name)
        assert len(cands) == 1, (rel, extra_name, cands)
        skill_starts.append(cands[0])
    skill_starts = sorted(set(skill_starts))

    att_conf = SPECIAL.get(name, {}).get('attachment')
    att_start = None
    if att_conf:
        cands = [i for i, t in enumerate(texts) if t == att_conf['start']]
        assert len(cands) == 1, (rel, att_conf, cands)
        att_start = cands[0]

    extra_prose_starts = []
    for pname in SPECIAL.get(name, {}).get('extra_prose', []):
        cands = find_exact_or_prefix(texts, pname)
        assert len(cands) == 1, (rel, pname, cands)
        extra_prose_starts.append(cands[0])

    cult_i = find_first_label(texts, '修煉：')
    cut_points = sorted(set(
        skill_starts
        + ([cult_i] if cult_i is not None else [])
        + ([att_start] if att_start is not None else [])
        + extra_prose_starts
    ))
    features_end = cut_points[0] if cut_points else len(texts)
    assert features_end > trait_i, (rel, features_end, trait_i)

    # 特性詳述：以特性行為準；詳細段標題可能與特性名不同（甜甜 非凡美貌→傾城之貌）。
    heading_list = []
    for t in traits:
        dn = detail_names[t['name']]
        cands = [i for i, s in enumerate(texts[:features_end]) if s.startswith(dn + '：')]
        assert len(cands) == 1, (rel, t['name'], dn, cands)
        heading_list.append((cands[0], t))
    heading_list.sort()

    features = []
    for k, (hi, t) in enumerate(heading_list):
        next_hi = heading_list[k + 1][0] if k + 1 < len(heading_list) else features_end
        dn = detail_names[t['name']]
        body = strip_prefix(texts[hi], dn + '：').strip()
        parts = [body] if body else []
        mark(hi, 'features')
        for x in range(hi + 1, next_hi):
            parts.append(texts[x])
            mark(x, 'features')
        ftext = '\n\n'.join(parts)
        assert ftext.strip(), (rel, t['name'])
        features.append({
            'name': t['name'],
            'level': level,
            'rank': t['rank'],
            'text': ftext,
        })

    # 技能（含無價的覺醒/呼吸爆炸/惡性爆炸；升階/增幅等留在 effect）。
    skills = []
    for s in skill_starts:
        end = next((c for c in cut_points if c > s), len(texts))
        heading = texts[s]
        inline = ''
        if '：' in heading:
            nm, rest = heading.split('：', 1)
            nm = nm.strip()
            rest = rest.strip()
            inline = rest
        else:
            nm = heading.strip()
        assert nm, (rel, heading)
        sk_price = None
        desc_parts = []
        prereq = None
        effect_parts = []
        if inline:
            effect_parts.append(inline)
        mark(s, 'skills')
        for x in range(s + 1, end):
            t = texts[x]
            if t.startswith('價格：'):
                sk_price = strip_prefix(t, '價格：').strip()
            elif t.startswith('描述：'):
                desc_parts.append(strip_prefix(t, '描述：').strip())
            elif t.startswith('前提：'):
                prereq = strip_prefix(t, '前提：').strip()
            else:
                effect_parts.append(t)
            mark(x, 'skills')
        skills.append({
            'name': nm,
            'level': tier_from_price(sk_price),
            'price': sk_price,
            'branch': tree_name,
            'prerequisite': prereq,
            'action': None,
            'cost': None,
            'dc': None,
            'range': None,
            'area': None,
            'target': None,
            'duration': None,
            'text': '\n\n'.join(desc_parts) if desc_parts else None,
            'effect': '\n\n'.join(effect_parts) if effect_parts else None,
            'note': None,
        })

    # 修煉（原文的全頁原則；炸彈的 X/XP 門檻也在此）。
    prose_sections = []
    if cult_i is not None:
        end = next((c for c in cut_points if c > cult_i), len(texts))
        body = strip_prefix(texts[cult_i], '修煉：').strip()
        parts = [body] if body else []
        mark(cult_i, 'prose:修煉')
        for x in range(cult_i + 1, end):
            parts.append(texts[x])
            mark(x, 'prose:修煉')
        ptext = '\n\n'.join(parts)
        assert ptext.strip(), rel
        prose_sections.append({'kind': 'prose', 'title': '修煉', 'text': ptext})

    for ep in extra_prose_starts:
        end = next((c for c in cut_points if c > ep), len(texts))
        heading = texts[ep]
        if '：' in heading:
            ptitle, body = heading.split('：', 1)
            ptitle, body = ptitle.strip(), body.strip()
        else:
            ptitle, body = heading.strip(), ''
        parts = [body] if body else []
        mark(ep, 'prose:' + ptitle)
        for x in range(ep + 1, end):
            parts.append(texts[x])
            mark(x, 'prose:' + ptitle)
        ptext = '\n\n'.join(parts)
        assert ptext.strip(), (rel, ptitle)
        prose_sections.append({'kind': 'prose', 'title': ptitle, 'text': ptext})

    attachments = []
    if att_start is not None:
        end = next((c for c in cut_points if c > att_start), len(texts))
        aname = texts[att_start].strip()
        atext = '\n\n'.join(texts[att_start:end])
        for x in range(att_start, end):
            mark(x, 'attachments')
        attachments.append({
            'name': aname,
            'relation': att_conf['relation'],
            'text': atext,
        })

    unused = [i for i in range(len(texts)) if i not in used]
    assert not unused, [(rel, i, texts[i]) for i in unused]

    row = {
        'level': level,
        'label': label,
        'price': price,
        'pool': pool,
        'trees': trees,
        'traits': traits,
        'special': special,
        'text': None,
    }
    if attr is not None:
        row['attributes'] = attr

    sections = [
        {'kind': 'levels', 'title': '主體等級', 'rows': [row]},
        {'kind': 'features', 'title': '特性詳述', 'items': features},
    ]
    if skills:
        sections.append({'kind': 'skills', 'title': tree_name or '技能樹', 'items': skills})
    if attachments:
        sections.append({'kind': 'attachments', 'title': '附屬', 'items': attachments})
    sections.extend(prose_sections)

    data = {
        'schema': 'uhtrpg-resource/1',
        'id': ident,
        'type': '改造',
        'name': name,
        'source': SRC_DIR + rel,
        'essence': '特異本質',
        'prerequisite': None,
        'oncePrice': price,
        'summary': summary,
        'sections': sections,
        'notes': [],
    }

    block_dests = {}
    for i, l in enumerate(lines):
        block_dests.setdefault(l['block'], set()).update(dests[i])
    assert sorted(block_dests) == list(range(1, len(raw) + 1)), (rel, len(raw), len(block_dests))
    audit = {
        'raw_blocks': len(raw),
        'logical_lines': len(lines),
        'unused': 0,
        'coverage': compress_blocks(block_dests),
    }
    return data, audit


def build_total():
    rel, ident, name = TOTAL
    raw = raw_blocks(rel)
    assert len(raw) == 70, len(raw)
    used = set()
    dests = {}

    def mark(i, dest):
        used.add(i)
        dests.setdefault(i, set()).add(dest)

    mark(0, 'name+type')
    essence = strip_prefix(raw[1], '本質：').strip()
    mark(1, 'essence')
    summary = strip_prefix(raw[2], '描述：').strip()
    mark(2, 'summary')

    sections = []
    for title, start, end in TOTAL_PROSE:
        parts = []
        for bi in range(start, end + 1):
            if bi == start:
                first = raw[bi - 1]
                if first == title:
                    mark(bi - 1, 'prose:' + title)
                    continue
                if first.startswith(title + '：'):
                    first = strip_prefix(first, title + '：').strip()
                parts.append(first)
            else:
                parts.append(raw[bi - 1])
            mark(bi - 1, 'prose:' + title)
        text = '\n\n'.join(p for p in parts if p)
        assert text.strip(), (title, start, end)
        sections.append({'kind': 'prose', 'title': title, 'text': text})

    unused = [i for i in range(len(raw)) if i not in used]
    assert not unused, [(rel, i + 1, raw[i]) for i in unused]

    data = {
        'schema': 'uhtrpg-resource/1',
        'id': ident,
        'type': '改造',
        'name': name,
        'source': SRC_DIR + rel,
        'essence': essence,
        'prerequisite': None,
        'oncePrice': None,
        'summary': summary,
        'sections': sections,
        'notes': [],
    }
    block_dests = {}
    for i in range(1, len(raw) + 1):
        block_dests[i] = set(dests[i - 1])
    audit = {
        'raw_blocks': len(raw),
        'logical_lines': len(raw),
        'unused': 0,
        'coverage': compress_blocks(block_dests),
    }
    return data, audit, raw


def mdv2_missing(rel, lines):
    """md-v2 把許多「小標：正文」拆成標題＋正文，故逐邏輯行用正文互證。"""
    path = os.path.join(MD_DIR, rel + '.md')
    md = io.open(path, encoding='utf-8').read()
    nmd = norm_ws(md)
    missing = set()
    for line in lines:
        t = line['text']
        if '：' in t:
            name, body = t.split('：', 1)
            candidates = [body.strip()] if body.strip() else [name, t]
        else:
            candidates = [t]
        if not any(norm_ws(c) in nmd for c in candidates if c):
            missing.add(line['block'])
    return sorted(missing)


def audit_player(data, lines, rel):
    strings = list(walk_strings({k: v for k, v in data.items() if k not in ('notes',)}))
    bad = sorted({m.group(0) for s in strings for m in BAD_RE.finditer(s)})
    assert not bad, (rel, bad)

    levels = [s for s in data['sections'] if s['kind'] == 'levels']
    features = [s for s in data['sections'] if s['kind'] == 'features']
    if levels:
        assert len(levels) == 1, rel
        rows = levels[0]['rows']
        assert len(rows) == 1, rel
        row = rows[0]
        trait_keys = sorted((row['level'], t['name'], t['rank']) for t in row['traits'])
        feat_items = features[0]['items'] if features else []
        feat_keys = sorted((f['level'], f['name'], f['rank']) for f in feat_items)
        assert trait_keys == feat_keys, (rel, trait_keys, feat_keys)
    else:
        assert not features, rel

    missing = mdv2_missing(rel, lines)
    return {
        'regex': 0,
        'orphan': 0,
        'mdv2_missing': missing,
        'levels': sum(len(s['rows']) for s in data['sections'] if s['kind'] == 'levels'),
        'features': sum(len(s['items']) for s in data['sections'] if s['kind'] == 'features'),
        'skills': sum(len(s['items']) for s in data['sections'] if s['kind'] == 'skills'),
        'attachments': sum(len(s['items']) for s in data['sections'] if s['kind'] == 'attachments'),
        'prose': sum(1 for s in data['sections'] if s['kind'] == 'prose'),
        'summary_chars': len(data['summary']),
    }


def dump(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    audits = []
    for rel, ident, name in FRUITS:
        span = '特異本質改造/惡魔果實/' + rel
        data, cov = build_fruit(rel, ident, name)
        raw = raw_blocks(rel)
        a = audit_player(data, make_lines(raw), span)
        a.update(cov)
        dump(os.path.join(OUT_DIR, ident + '.json'), data)
        audits.append((ident, a))
        print('wrote', ident, a)

    rel, ident, name = TOTAL
    data, cov, raw = build_total()
    a = audit_player(data, make_lines(raw), '特異本質改造/惡魔果實/總綱')
    a.update(cov)
    dump(os.path.join(OUT_DIR, ident + '.json'), data)
    audits.append((ident, a))
    print('wrote', ident, a)

    print('\nCOVERAGE')
    for ident, a in audits:
        print(ident, a['raw_blocks'], 'blocks,', a['logical_lines'], 'lines,', a['coverage'])
    print('\nSUMMARY')
    print('files', len(audits),
          'orphan 0:', all(a['orphan'] == 0 for _, a in audits),
          'regex 0:', all(a['regex'] == 0 for _, a in audits),
          'mdv2_missing:', sum(len(a['mdv2_missing']) for _, a in audits))


if __name__ == '__main__':
    main()
