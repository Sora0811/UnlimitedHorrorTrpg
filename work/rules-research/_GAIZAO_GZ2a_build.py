# -*- coding: utf-8 -*-
"""GZ2a：人機改造 9 檔 → data/gaizao/*.json

原文權威：R.parse_blocks()；循環系統另有兩個 HTML 游離段（parse_strays），
僅補回原文 HTML 已存在、但不在 <p> 內的字（獨立心臟：／雷因斯聖血）。
玩家文字全部由原文行切出；只去除欄位名前綴／特性名前綴，不改字。
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R  # noqa: E402

SRC = '資源/改造/科技本質改造/人機改造/'
OUT = os.path.join(ROOT, 'data', 'gaizao')

MANIFEST = [
    ('生殖系統', 'gaizao_生殖系統', '生殖系統'),
    ('呼吸系統', 'gaizao_呼吸系統', '呼吸系統'),
    ('消化系統', 'gaizao_消化系統', '消化系統'),
    ('神經系統', 'gaizao_神經系統', '神經系統'),
    ('循環系統', 'gaizao_循環系統', '循環系統'),
    ('插件', 'gaizao_插件', '插件'),
    ('義肢與義體', 'gaizao_義肢與義體', '義肢與義體'),
    ('運動系統', 'gaizao_運動系統', '運動系統'),
    ('總綱', 'gaizao_人機改造_總綱', '人機改造（總綱）'),
]

FIELD_LINE_RE = re.compile(r'^(.{1,24}?)[：:]+\s*(.*)$')
PRICE_LEVEL_RE = re.compile(r'^\s*([DCBAS])(?:\+|\s)')


def clean_line(s):
    return s.replace('\r', ' ').replace('\n', ' ').strip()


def blocks_for(rel):
    return [(b[0], clean_text(b[2])) for b in R.parse_blocks(SRC + rel)]


def clean_text(text):
    return text.replace('\r\n', '\n').replace('\r', '\n').strip()


def strip_label(text, label):
    pat = r'^\s*' + re.escape(label) + r'\s*[：:；;]\s*'
    out = re.sub(pat, '', text, count=1)
    assert out != text, (label, text[:80])
    return out


def value_after_label(line, label):
    if not line.startswith(label):
        return None
    # 依原文欄名列；「前提；」也接受（運動系統的原文如此）
    return line[len(label):].lstrip('：:；; \t\u3000')


def parse_traits(text):
    out = []
    for raw in re.split(r'[、，,]', text):
        raw = raw.strip()
        if not raw:
            continue
        m = re.match(r'^(.*?)\s*[（(]([^（）()]+)[）)]\s*$', raw)
        if m:
            name, rank = m.group(1).strip(), m.group(2).strip()
        else:
            name, rank = raw, '無'
        out.append({'name': name, 'rank': rank})
    return out


def level_for_price(price):
    m = PRICE_LEVEL_RE.match(price)
    if not m:
        return '無'
    return m.group(1)


def label_for_level(level):
    # 原文無等級軸（如純數字價格的插件）不造「無級」字樣；label 留空，
    # 由 level 欄的「無」呈現。
    return '' if level == '無' else level + '級'


def match_field(line):
    """回傳 (field, payload)；只認欄位名（避開「人工胃：」等特性）。"""
    for label in ('價格', '屬性', '能量池', '位置', '前提', '本質', '描述',
                  '特性', '特殊', '能源', '效果'):
        # 欄位名可能直接接冒號（或半形冒號）
        m = re.match(r'^' + re.escape(label) + r'\s*[：:]\s*(.*)$', line)
        if m:
            return label, m.group(1)
        # 前提； timeout
        if label == '前提':
            m = re.match(r'^前提\s*[；;]\s*(.*)$', line)
            if m:
                return label, m.group(1)
    if line.startswith('負效'):
        m = re.match(r'^負效\s*[：:]\s*(.*)$', line)
        if m:
            return '負效', m.group(1)
    return None


def parse_item(tok_lines, item_index, branch_prefix=None):
    """tok_lines: [(block_no, line)]；全部行消費，否則 assert。"""
    assert len(tok_lines) >= 2, tok_lines
    name = tok_lines[0][1]
    used = {0}
    price = None
    attr = None
    pool = None
    pos = None
    prereq = None
    essence = None
    energy = None
    desc = []
    special = None
    traits = []
    traits_seen = False
    negative = False
    effect_started = False
    post_trait_desc = False
    body = []

    for idx, (bno, line) in enumerate(tok_lines[1:], 1):
        used.add(idx)
        if negative and not effect_started:
            mf = match_field(line)
            field = mf[0] if mf else None
            if field == '能源':
                energy = mf[1]
            elif field == '位置':
                pos = mf[1]
            elif field == '描述':
                desc.append(mf[1])
            elif field == '效果':
                effect_started = True
                body.append(line)
            else:
                desc.append(line)
            continue

        if negative and effect_started:
            body.append(line)
            continue

        if not traits_seen:
            mf = match_field(line)
            if mf:
                field, val = mf
                if field == '價格':
                    price = val
                elif field == '屬性':
                    attr = val
                elif field == '能量池':
                    pool = None if val == '無' else val
                elif field == '位置':
                    pos = val
                elif field == '前提':
                    prereq = val
                elif field == '本質':
                    essence = val
                elif field == '描述':
                    desc.append(val)
                elif field == '特性':
                    traits = parse_traits(val)
                    traits_seen = True
                elif field == '特殊':
                    special = None if val == '無' else val
                elif field == '能源':
                    energy = val
                elif field == '負效':
                    negative = True
                    traits_seen = True
                    traits = [{'name': '負效', 'rank': val or '無'}]
                else:
                    # 特性段以前的雜項（例：拿天/白家的描述續段）不能無聲丟失
                    desc.append(line)
            else:
                # 描述續段、或特性前的小標引文（如「它只有一個作用：…」）
                desc.append(line)
        else:
            mf = match_field(line)
            if mf and mf[0] == '描述' and not body:
                # 原文罕見地把「描述」放在「特性」之後（白家完美戰士大腦改造）。
                post_trait_desc = True
                desc.append(mf[1])
            elif post_trait_desc and not body:
                m = re.match(r'^(.{1,32}?)[：:]+\s*(.*)$', line, re.S)
                trait_names = {t['name'] for t in traits}
                bases = {n[3:] if n.startswith(('提升-', '提升―')) else n for n in trait_names}
                h = m.group(1).strip() if m else None
                if m and (h in trait_names or h in bases):
                    post_trait_desc = False
                    body.append(line)
                else:
                    desc.append(line)
            elif mf and mf[0] == '特殊' and special is None:
                special = None if mf[1] == '無' else mf[1]
            else:
                body.append(line)

    assert len(used) == len(tok_lines), (name, len(used), len(tok_lines))
    assert price is not None, (name, 'no price')
    # 以行內欄位名重新對原文取值，避免任何欄位值被截掉。
    level = level_for_price(price)
    if level == '無':
        label = ''
    else:
        label = label_for_level(level)
    text_parts = []
    if essence:
        text_parts.append('本質：' + essence)
    if energy:
        text_parts.append('能源：' + energy)
    if pos:
        text_parts.append('位置：' + pos)
    if prereq:
        text_parts.append('前提：' + prereq)
    text_parts.extend(desc)
    text = '\n\n'.join(text_parts) if text_parts else None

    row = {
        'level': level,
        'label': label,
        'price': price,
        'pool': pool,
        'trees': [],
        'traits': traits,
        'special': special,
        'text': text,
        'attributes': attr,
        'branch': ((branch_prefix or '') + name),
    }
    item = {
        'name': name,
        'row': row,
        'body': body,
        'essence': essence,
        'index': item_index,
    }
    return item


def parse_items(tokens, branch_prefixes=None):
    """依「名稱行＋下一行價格」切 item；所有 token 都必須落在 item 內。"""
    items = []
    starts = []
    for i in range(len(tokens) - 1):
        if match_field(tokens[i][1]) is not None:
            continue
        if tokens[i + 1][1].startswith('價格'):
            starts.append(i)
        elif (i + 2 < len(tokens) and tokens[i + 1][1].startswith('本質')
              and tokens[i + 2][1].startswith('價格')):
            # 人工丹田／龍晶核心：名稱→本質：→價格：
            starts.append(i)
    assert starts, 'no item'
    starts_set = set(starts)
    for pos, s in enumerate(starts):
        e = starts[pos + 1] if pos + 1 < len(starts) else len(tokens)
        # 下一個 start 的名字若被算進上一段，從 e 開始才是下個 item；所有中間行必須消費。
        lines = tokens[s:e]
        prefix = branch_prefixes(pos) if branch_prefixes else None
        items.append(parse_item(lines, pos, prefix))
    # 所有 token 必須被某個 item 覆蓋（starts 之前/之間不能有殘行）。
    covered = set()
    for s_idx, start in enumerate(starts):
        end = starts[s_idx + 1] if s_idx + 1 < len(starts) else len(tokens)
        covered.update(range(start, end))
    assert covered == set(range(len(tokens))), [(i, tokens[i][1]) for i in range(len(tokens)) if i not in covered]
    return items


def build_feature_map(traits, extra_heading_to_trait=None, row_attr=None):
    """回傳 heading→trait 名；支援提升-X與原文小名的差異。"""
    names = [t['name'] for t in traits]
    h2t = {}
    for t in traits:
        n = t['name']
        h2t[n] = n
        if n.startswith('提升-') or n.startswith('提升―'):
            h2t[n[3:]] = n
            h2t[n[2:]] = n
    if '耗能' not in names and '能耗' in names:
        h2t['耗能'] = '能耗'
    if '能耗' not in names and '耗能' in names:
        h2t['能耗'] = '耗能'
    if '差價升級' in names:
        h2t['差價補全'] = '差價升級'
    if '人造肌肉' in names:
        h2t['強力肌肉'] = '人造肌肉'
    if extra_heading_to_trait:
        h2t.update(extra_heading_to_trait)
    return h2t


def build_features(item):
    row = item['row']
    traits = row['traits']
    if not traits:
        assert not item['body'], (item['name'], item['body'])
        return []
    h2t = build_feature_map(traits)
    chunks = {t['name']: [] for t in traits}
    current = traits[0]['name']
    for line in item['body']:
        m = re.match(r'^(.{1,32}?)[：:]+\s*(.*)$', line, re.S)
        if m:
            h = m.group(1).strip()
            rest = m.group(2)
            if h in h2t:
                current = h2t[h]
                if rest:
                    chunks[current].append(rest)
                continue
        chunks[current].append(line)

    items = []
    fallback_names = []
    for t in traits:
        name = t['name']
        paras = chunks.get(name, [])
        text = '\n\n'.join(paras).strip()
        if not text:
            # 原文只有特性名而沒有詳述。只用原文中既有的字，不造規則。
            if name == '本質改變' and item.get('essence'):
                text = item['essence']
            else:
                text = name
                fallback_names.append(name)
        items.append({
            'name': name,
            'level': row['level'],
            'rank': t['rank'],
            'text': text,
            'branch': row['branch'],
        })
    if fallback_names:
        print('  no-detail fallback:', item['name'], fallback_names)
    return items


def make_file(rel, id_, name, essence, summary, items=None, prose=None,
              once_price=None, prerequisite=None, branch_prefixes=None,
              title_name=None):
    items = items or []
    levels = [it['row'] for it in items]
    features = []
    for it in items:
        features.extend(build_features(it))
    sections = []
    if levels:
        sections.append({'kind': 'levels', 'title': '主體等級', 'rows': levels})
        sections.append({'kind': 'features', 'title': '特性詳述', 'items': features})
    sections.extend(prose or [])
    return {
        'schema': 'uhtrpg-resource/1',
        'id': id_,
        'type': '改造',
        'name': name,
        'source': SRC + rel,
        'essence': essence,
        'prerequisite': prerequisite,
        'oncePrice': once_price,
        'summary': summary,
        'sections': sections,
        'notes': [],
    }


def prose(title, text):
    assert text and text.strip(), (title, text)
    return {'kind': 'prose', 'title': title, 'text': text}


def block_lines(blocks, nums):
    out = []
    for n in nums:
        text = blocks[n - 1][1]
        out.extend([x.strip() for x in text.splitlines() if x.strip()])
    return out


def blocks_text(blocks, nums, sep='\n\n'):
    return sep.join(blocks[n - 1][1] for n in nums)


def strip_marker(text, marker):
    t = text.strip()
    assert t.startswith(marker), (marker, text[:80])
    return t[len(marker):].lstrip('：:；; \t\u3000')


def tokens_from_blocks(blocks, exclude=(), strays=None):
    """回傳 [(block_no, stripped_line)]；可插入指定游離原文行（block_no=anchor）。"""
    toks = []
    for bno, text in blocks:
        if bno in exclude:
            continue
        for ln in text.splitlines():
            s = ln.strip()
            if s:
                toks.append((bno, s))
    if strays:
        for anchor, order, _pos, text in strays:
            # parse_strays 的錨是「之前最後一個有效 block」；插在該錨之後、下一 block 之前。
            insert_at = None
            for i, (bno, s) in enumerate(toks):
                if bno > anchor:
                    insert_at = i
                    break
            if insert_at is None:
                insert_at = len(toks)
            toks.insert(insert_at, (anchor, text.strip()))
    return toks


def merge_yorha(tokens):
    out = []
    i = 0
    while i < len(tokens):
        s = tokens[i][1]
        if s == 'YoRHa' and i + 1 < len(tokens) and tokens[i + 1][1].startswith('Type '):
            out.append((tokens[i][0], s + ' ' + tokens[i + 1][1]))
            i += 2
        else:
            out.append(tokens[i])
            i += 1
    return out


def build():
    all_data = {}

    # 1. 生殖系統 -----------------------------------------------------------
    b = blocks_for('生殖系統')
    assert len(b) == 2
    toks = tokens_from_blocks(b, exclude={1})  # block1 是頁名
    its = parse_items(toks)
    # 此頁沒有分級軸，只有單一改造；比照 pilot 的一次性改造呈現。
    its[0]['row']['level'] = '一次性'
    its[0]['row']['label'] = ''
    data = make_file('生殖系統', 'gaizao_生殖系統', '生殖系統', None, '', its,
                     once_price=its[0]['row']['price'])
    all_data[data['id']] = data

    # 2. 呼吸系統 -----------------------------------------------------------
    b = blocks_for('呼吸系統')
    assert len(b) == 51
    toks = tokens_from_blocks(b, exclude={1, 2, 3})
    its = parse_items(toks)
    data = make_file('呼吸系統', 'gaizao_呼吸系統', '呼吸系統', '科技本質', '', its,
                     prose=[prose(b[0][1], b[2][1])])
    all_data[data['id']] = data

    # 3. 消化系統 -----------------------------------------------------------
    b = blocks_for('消化系統')
    assert len(b) == 39
    toks = tokens_from_blocks(b, exclude={1, 2, 3})
    its = parse_items(toks)
    data = make_file('消化系統', 'gaizao_消化系統', '消化系統', '科技本質', '', its,
                     prose=[prose(b[0][1], b[2][1])])
    all_data[data['id']] = data

    # 4. 神經系統 -----------------------------------------------------------
    b = blocks_for('神經系統')
    assert len(b) == 158
    prose_n = [
        prose(b[0][1], b[1][1]),
        prose(b[51][1], b[52][1]),
        prose(b[79][1], b[80][1]),
        prose(b[97][1], b[98][1]),
        prose('獨立腦子', strip_marker(b[67][1], '請注意')),
    ]
    # 上面 b[67] 是 block 68（請注意）；block 67 是「獨立腦子：」。
    assert b[66][1].startswith('獨立腦子')
    toks = tokens_from_blocks(b, exclude={1, 2, 52, 53, 80, 81, 98, 99, 67, 68})
    its = parse_items(toks)
    data = make_file('神經系統', 'gaizao_神經系統', '神經系統', '科技本質', '', its, prose=prose_n)
    all_data[data['id']] = data

    # 5. 循環系統 -----------------------------------------------------------
    b = blocks_for('循環系統')
    assert len(b) == 47
    strays = R.parse_strays(SRC + '循環系統')
    stray_text = {s[3].strip() for s in strays}
    assert '獨立心臟：' in stray_text and '雷因斯聖血' in stray_text, stray_text
    toks = tokens_from_blocks(b, exclude={1, 2, 3, 31}, strays=strays)
    # 獨立心臟： heading 是游離段，不屬任何 item；移除該行（上面 exclude block31 只排請注意）。
    toks = [(bn, s) for bn, s in toks if s != '獨立心臟：']
    its = parse_items(toks)
    data = make_file('循環系統', 'gaizao_循環系統', '循環系統', '科技本質', '', its,
                     prose=[prose(b[0][1], b[2][1]), prose('獨立心臟', b[30][1])])
    all_data[data['id']] = data

    # 6. 插件 ---------------------------------------------------------------
    b = blocks_for('插件')
    assert len(b) == 95
    toks = tokens_from_blocks(b, exclude={x for x in range(1, 13)} | {77, 78, 79})
    its = parse_items(toks)
    plasma_text = blocks_text(b, [79])
    data = make_file('插件', 'gaizao_插件', '插件', '科技本質', '', its,
                     prose=[prose(b[0][1], blocks_text(b, list(range(2, 13)))),
                            prose(b[76][1], plasma_text)])
    all_data[data['id']] = data

    # 7. 義肢與義體 ---------------------------------------------------------
    b = blocks_for('義肢與義體')
    assert len(b) == 82
    toks = merge_yorha(tokens_from_blocks(b, exclude={1, 2, 3, 30, 31, 32}))
    its = parse_items(toks, branch_prefixes=lambda i: ('義肢：' if i < 3 else '義體：'))
    data = make_file('義肢與義體', 'gaizao_義肢與義體', '義肢與義體', '科技本質', '', its,
                     prose=[prose('義體', blocks_text(b, [31, 32]))])
    all_data[data['id']] = data

    # 8. 運動系統 -----------------------------------------------------------
    b = blocks_for('運動系統')
    assert len(b) == 104
    toks = tokens_from_blocks(b, exclude={1, 2, 50, 51, 80, 81})
    its = parse_items(toks)
    prose_s = [
        prose(b[0][1], b[1][1]),
        prose(b[49][1], b[50][1]),
        prose(b[79][1], b[80][1]),
    ]
    data = make_file('運動系統', 'gaizao_運動系統', '運動系統', '科技本質', '', its, prose=prose_s)
    all_data[data['id']] = data

    # 9. 總綱 ---------------------------------------------------------------
    b = blocks_for('總綱')
    assert len(b) == 16
    summary = strip_label(b[2][1], '描述')
    prose_z = [
        prose('分類', strip_label(b[3][1], '分類')),
        prose('改造', strip_label(b[4][1], '改造')),
        prose('插件', strip_label(b[5][1], '插件')),
        prose('義體', strip_label(b[6][1], '義體')),
        prose('人機改造的特殊性', '\n\n'.join(b[8 + i][1] for i in range(8))),
    ]
    data = make_file('總綱', 'gaizao_人機改造_總綱', '人機改造（總綱）', '科技本質', summary, prose=prose_z)
    all_data[data['id']] = data

    return all_data


def dump(path, data):
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


def main():
    os.makedirs(OUT, exist_ok=True)
    data = build()
    for rel, id_, name in MANIFEST:
        d = data[id_]
        path = os.path.join(OUT, id_ + '.json')
        dump(path, d)
        levels = sum(1 for s in d['sections'] if s['kind'] == 'levels')
        rows = sum(len(s['rows']) for s in d['sections'] if s['kind'] == 'levels')
        feats = sum(len(s['items']) for s in d['sections'] if s['kind'] == 'features')
        prose_n = sum(1 for s in d['sections'] if s['kind'] == 'prose')
        print('wrote', os.path.basename(path), 'rows', rows, 'features', feats, 'prose', prose_n)


if __name__ == '__main__':
    main()
