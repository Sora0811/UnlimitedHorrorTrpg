# -*- coding: utf-8 -*-
"""GZ9（20 檔）：空間震精靈十質點、空間震精靈改造總綱；正義天使、墮落天使、正義星靈總綱；
保護者／烈陽／皎月／暮光／戰爭星靈；星靈改造總綱 → data/gaizao/*.json

玩家文字一律由原文 blocks（build.rule_digest.parse_blocks）程式化抽取，
md-v2 僅作互證；只去欄位前綴，不改字。
用法：
  python _GAIZAO_GZ9_build.py            → 建檔（20 檔）
  python _GAIZAO_GZ9_build.py --inspect ID/rel ...   → 印 blocks
  python _GAIZAO_GZ9_build.py --audit    → 自查（orphan/regex/覆蓋）
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R  # noqa: E402

BASE = '資源/改造/魔幻本質類改造/'
OUT_DIR = os.path.join(ROOT, 'data', 'gaizao')

FILES = [
    ('gaizao_第一質點-王冠', '空間震精靈改造/第一質點-王冠'),
    ('gaizao_第七質點-勝利', '空間震精靈改造/第七質點-勝利'),
    ('gaizao_第九質點-基礎', '空間震精靈改造/第九質點-基礎'),
    ('gaizao_第二質點-智慧', '空間震精靈改造/第二質點-智慧'),
    ('gaizao_第八質點-榮耀', '空間震精靈改造/第八質點-榮耀'),
    ('gaizao_第十質點-王國', '空間震精靈改造/第十質點-王國'),
    ('gaizao_第三質點-理解', '空間震精靈改造/第三質點-理解'),
    ('gaizao_第五質點-嚴厲', '空間震精靈改造/第五質點-嚴厲'),
    ('gaizao_第六質點-平衡', '空間震精靈改造/第六質點-平衡'),
    ('gaizao_第四質點-慈悲', '空間震精靈改造/第四質點-慈悲'),
    ('gaizao_空間震精靈改造_總綱', '空間震精靈改造/總綱'),
    ('gaizao_正義天使', '星靈改造/正義星靈/正義天使'),
    ('gaizao_墮落天使', '星靈改造/正義星靈/墮落天使'),
    ('gaizao_正義星靈_總綱', '星靈改造/正義星靈/總綱'),
    ('gaizao_保護者星靈', '星靈改造/保護者星靈'),
    ('gaizao_烈陽星靈', '星靈改造/烈陽星靈'),
    ('gaizao_皎月星靈', '星靈改造/皎月星靈'),
    ('gaizao_暮光星靈', '星靈改造/暮光星靈'),
    ('gaizao_戰爭星靈', '星靈改造/戰爭星靈'),
    ('gaizao_星靈改造_總綱', '星靈改造/總綱'),
]
BY_ID = dict(FILES)

NAME_OVERRIDE = {
    'gaizao_空間震精靈改造_總綱': '空間震精靈改造（總綱）',
    'gaizao_正義星靈_總綱': '正義星靈（總綱）',
    'gaizao_星靈改造_總綱': '星靈改造（總綱）',
}
PURE_ZONGGANG = ('gaizao_空間震精靈改造_總綱', 'gaizao_星靈改造_總綱')

# 原文缺少特性段首的補位： (id, level, trait 名) -> 原文 block 號（1-based）。
# 第三質點 D 級「天使：刻刻帝」整段（武器長針/短針、刻刻之彈、一之彈、二之彈）
# 原文沒有「天使：刻刻帝：」段首，內容自 block 15「召喚天使後，你獲得武器長針和短針…」起至 block 55。
FEATURE_OVERRIDES = {
    ('gaizao_第三質點-理解', 'D', '天使：刻刻帝'): (15, ''),
    # 正義天使 B 特性行作「聖火飛翼」，正文段首作「天使羽翼：」
    ('gaizao_正義天使', 'B', '聖火飛翼'): (24, '天使羽翼：'),
}
# 特性段落不得吃進後續非特性區塊：正義天使 A 特性後緊接武器「星界之劍“美德”」(block 36)
FEATURE_STOPS = {
    ('gaizao_正義天使', 'A'): 36,
}

LEVEL_HEAD_RE = re.compile(r'^([DCBAS]{1,2})\s*級$')
LEVEL_FIELDS = ('總描述', '價格', '屬性', '能量池', '技能樹', '特性', '特殊', '描述', '前提')
SKILL_FIELD_ORDER = ['威力值', '關鍵字', '啟動DC', '專業', '動作', '能耗', '消耗', '射程', '目標',
                     '範圍', '持續', '描述', '效果', '成分', '成份', '價格', '對抗']
SKILL_KEY = {
    '價格': 'price', '動作': 'action', '能耗': 'cost', '消耗': 'cost', '射程': 'range',
    '目標': 'target', '範圍': 'area', '持續': 'duration', '描述': 'text', '效果': 'effect',
    '威力值': 'power', '專業': 'profession', '關鍵字': 'keywords', '成分': 'components',
    '成份': 'components', '啟動DC': 'dc', '對抗': 'opposed',
}
STRUCT_TITLES = {'主體等級', '特性詳述', '裝備規格', '一次性', '技能樹', '其他特性'}


def name_of(fid, rel):
    if fid in NAME_OVERRIDE:
        return NAME_OVERRIDE[fid]
    return rel.rsplit('/', 1)[-1]


def source_of(rel):
    return BASE + rel


def blocks_for(rel):
    src = source_of(rel)
    return src, [b[2] for b in R.parse_blocks(src)]


def strip_prefix(s, prefix):
    assert s.startswith(prefix), (prefix, s[:40])
    return s[len(prefix):].lstrip()


def norm_key(s):
    s = re.sub(r'\s+', '', s)
    for ch in '—–―－−':
        s = s.replace(ch, '-')
    return s


def is_field_line(s):
    return any(s.startswith(p + '：') for p in LEVEL_FIELDS)


def field_value(s):
    m = re.match(r'^([^：]+)：', s)
    return m.group(1), s[m.end():].lstrip()


def parse_traits(s):
    out = []
    for raw in re.split(r'[，、]', s):
        raw = raw.strip()
        if not raw:
            continue
        m = re.match(r'^(.*?)\s*（([^（）]*特性[^（）]*)）\s*$', raw)
        if m:
            out.append({'name': m.group(1).strip(), 'rank': m.group(2).strip()})
        else:
            out.append({'name': raw, 'rank': '無'})
    return out


def header_match(header, trait_name):
    h = norm_key(header)
    cands = [norm_key(trait_name)]
    tnorm = norm_key(trait_name)
    if tnorm.startswith('提升-'):
        cands.append(tnorm[3:])
    for tn in cands:
        if h == tn:
            return True
        # 原文段首比特性名多了括號內的名字（如 天使：破軍歌姬（Gabriel））
        if h.startswith(tn + '（') and h.endswith('）'):
            return True
    return False


def match_header_offset(block, trait_name):
    for pos, ch in enumerate(block):
        if ch in '：:':
            if header_match(block[:pos], trait_name):
                return pos + 1
    return None


def level_from_price(price):
    m = re.match(r'^\s*([A-Za-z]+)\s*\+', price)
    if not m:
        return None
    code = m.group(1).upper()
    if code in ('D', 'C', 'B', 'A', 'S', 'AA', 'BB'):
        return code
    return None


def is_skill_start(b, j, end):
    """技能名後的第一欄在原文皆為「價格：」或「關鍵字：」（避免把欄位行誤認成技能名）。"""
    if j + 1 >= end:
        return False
    if any(b[j].startswith(p + '：') or b[j].startswith(p + ':') for p in SKILL_FIELD_ORDER):
        return False  # 本身是欄位行（如「關鍵字：」後接「價格：」）
    nxt = b[j + 1]
    return nxt.startswith('價格：') or nxt.startswith('關鍵字：') or nxt.startswith('價格:') or nxt.startswith('關鍵字:')


def parse_skill(name, field_blocks, page_level):
    fields = {}
    cur = None
    for s in field_blocks:
        hit = None
        for p in SKILL_FIELD_ORDER:
            if s.startswith(p + '：') or s.startswith(p + ':'):
                key = SKILL_KEY[p]
                hit = (key, s[len(p) + 1:].lstrip())
                break
        if hit:
            key, val = hit
            fields.setdefault(key, []).append(val)
            cur = key
        else:
            if cur is None:
                cur = 'text'
            fields.setdefault(cur, []).append(s)

    def val(k):
        if k not in fields:
            return None
        t = '\n\n'.join(x for x in fields[k] if x != '')
        return t if t != '' else None

    price = fields.get('price', [None])[0]
    level = None
    if price:
        level = level_from_price(price)
        if level is None and price.strip() in ('D', 'C', 'B', 'A', 'S'):
            level = price.strip()
    item = {
        'name': name,
        'level': level,
        'price': price,
        'branch': None,
        'action': val('action'),
        'cost': val('cost'),
        'dc': val('dc'),
        'range': val('range'),
        'area': val('area'),
        'target': val('target'),
        'duration': val('duration'),
        'text': val('text'),
        'effect': val('effect'),
        'note': None,
        'prerequisite': None,
        'produces': None,
    }
    for extra in ('power', 'profession', 'components', 'keywords', 'opposed'):
        v = val(extra)
        if v is not None:
            item[extra] = v
    return item


def build_structured(fid, rel):
    src, b = blocks_for(rel)
    name = name_of(fid, rel)
    n = len(b)
    heads = [i for i, s in enumerate(b) if LEVEL_HEAD_RE.match(s)]
    first_price = next((i for i, s in enumerate(b) if s.startswith('價格：')), None)
    if heads:
        if first_price is not None and first_price < heads[0]:
            # 首級原文缺級標題（如暮光星靈 D 級）：以第一個「價格：」作為隱式首級
            pre_end = first_price
            starts = [(first_price, False)] + [(h, True) for h in heads]
        else:
            pre_end = heads[0]
            starts = [(h, True) for h in heads]
    else:
        assert first_price is not None
        pre_end = first_price
        starts = [(first_price, False)]

    essence = None
    prereq = None
    summary_parts = []
    for i, s in enumerate(b[:pre_end]):
        if i == 0 and (s == name or fid.endswith('_總綱')):
            continue
        if s.startswith('本質：'):
            essence = strip_prefix(s, '本質：')
        elif s.startswith('前提：'):
            prereq = strip_prefix(s, '前提：')
        elif s.startswith('總描述：'):
            summary_parts.append(strip_prefix(s, '總描述：'))
        elif s.startswith('描述：'):
            summary_parts.append(strip_prefix(s, '描述：'))
        else:
            summary_parts.append(s)

    levels = []
    features = []
    skills = []
    tree_titles = []
    explicit_by_name = {}
    fallback_objs = []
    attrs_by_name = {}

    for li, (start, explicit) in enumerate(starts):
        end = starts[li + 1][0] if li + 1 < len(starts) else n
        if explicit:
            m = LEVEL_HEAD_RE.match(b[start])
            level, label = m.group(1), b[start]
            cur = start + 1
        else:
            level = level_from_price(strip_prefix(b[start], '價格：'))
            assert level, b[start]
            label = level + '級'
            cur = start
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
        attrs = None
        desc = []
        header_end = cur
        while header_end < end and is_field_line(b[header_end]):
            key, val = field_value(b[header_end])
            if key == '價格':
                row['price'] = val
            elif key == '屬性':
                attrs = val
            elif key == '能量池':
                row['pool'] = None if val.strip() == '無' else val
            elif key == '技能樹':
                row['trees'] = [] if val.strip() == '無' else [val]
            elif key == '特性':
                row['traits'] = parse_traits(val)
            elif key == '特殊':
                row['special'] = None if val.strip() == '無' else val
            elif key == '描述':
                desc.append(val)
            elif key == '前提':
                if prereq is None:
                    prereq = val
            header_end += 1
        assert row['price'] is not None, (fid, level, 'no price')
        row['text'] = '\n\n'.join(x for x in desc if x != '') or None
        if attrs is not None:
            row['attributes'] = attrs

        # 技能樹標題位置
        tree_idx = None
        tree_name = None
        tree_off = None
        for t in row['trees']:
            tn = re.sub(r'^[開开]啓\s*', '', t).strip()
            # 技能樹段落可能在整頁最後（所有等級之後），故搜到頁尾
            for j in range(header_end, n):
                s = b[j]
                if norm_key(s) == norm_key(tn):
                    tree_idx, tree_name, tree_off = j, tn, None
                    break
                for pos, ch in enumerate(s):
                    if ch in '：:' and norm_key(s[:pos]) == norm_key(tn):
                        tree_idx, tree_name, tree_off = j, tn, pos + 1
                        break
                if tree_idx is not None:
                    break
            if tree_idx is not None:
                break
        feat_end = min(end, tree_idx) if tree_idx is not None else end
        if (fid, level) in FEATURE_STOPS:
            feat_end = min(feat_end, FEATURE_STOPS[(fid, level)] - 1)

        # 特性段首
        start_map = {}  # pos -> (trait, prefix offset)
        for t in row['traits']:
            for j in range(header_end, feat_end):
                off = match_header_offset(b[j], t['name'])
                if off is not None:
                    start_map[j] = (t['name'], off)
                    break
        for (ofid, olv, otn), (blkno, pref) in FEATURE_OVERRIDES.items():
            if ofid == fid and olv == level:
                blk = b[blkno - 1]
                assert blk.startswith(pref), (fid, level, otn, blk[:30])
                start_map[blkno - 1] = (otn, len(pref))
        sorted_pos = sorted(start_map)

        level_feats = []
        for t in row['traits']:
            pos = None
            off = None
            for p, (tn, o) in start_map.items():
                if tn == t['name']:
                    pos, off = p, o
                    break
            if pos is not None:
                nxt = [p for p in sorted_pos if p > pos]
                fend = nxt[0] if nxt else feat_end
                parts = []
                first = b[pos][off:].lstrip()
                if first:
                    parts.append(first)
                parts.extend(b[pos + 1:fend])
                text = '\n\n'.join(parts)
                explicit_by_name.setdefault(norm_key(t['name']), text)
                fo = {
                    'name': t['name'],
                    'level': level,
                    'rank': t['rank'],
                    'text': text,
                }
            else:
                # 原文無特性詳述：暫取同級「屬性」原文值；稍後若同頁有同名特性全文則改用該全文
                assert attrs, (fid, level, t['name'], 'no feature body and no attributes')
                key = norm_key(t['name'])
                if attrs != '無':
                    attrs_by_name.setdefault(key, attrs)
                fo = {
                    'name': t['name'],
                    'level': level,
                    'rank': t['rank'],
                    'text': attrs if attrs != '無' else attrs_by_name.get(key, attrs),
                }
                fallback_objs.append((fo, key))
            level_feats.append(fo)

        skills_here = []
        if tree_idx is not None:
            assert tree_name
            hrem = ''
            if tree_off is not None:
                hrem = b[tree_idx][tree_off:].lstrip()
            first_skill = None
            for j in range(tree_idx + 1, n):
                if is_skill_start(b, j, n):
                    first_skill = j
                    break
            rule_parts = ([hrem] if hrem else []) + (b[tree_idx + 1:first_skill] if first_skill else b[tree_idx + 1:n])
            rule_text = '\n\n'.join(x for x in rule_parts if x != '')
            if rule_text:
                level_feats.append({
                    'name': tree_name,
                    'level': level,
                    'rank': '無',
                    'tree': tree_name,
                    'text': rule_text,
                })
            if first_skill is not None:
                sk_starts = [j for j in range(first_skill, n) if is_skill_start(b, j, n)]
                for si, j in enumerate(sk_starts):
                    send = sk_starts[si + 1] if si + 1 < len(sk_starts) else n
                    item = parse_skill(b[j], b[j + 1:send], level)
                    item['branch'] = tree_name
                    skills_here.append(item)
                if tree_name not in tree_titles:
                    tree_titles.append(tree_name)

        levels.append(row)
        features.extend(level_feats)
        skills.extend(skills_here)

    for fo, key in fallback_objs:
        if key in explicit_by_name:
            fo['text'] = explicit_by_name[key]
        elif fo['text'] == '無' and key in attrs_by_name:
            fo['text'] = attrs_by_name[key]

    sections = [
        {'kind': 'levels', 'title': '主體等級', 'rows': levels},
        {'kind': 'features', 'title': '特性詳述', 'items': features},
    ]
    if skills:
        title = tree_titles[0] if len(tree_titles) == 1 else '技能樹'
        sections.append({'kind': 'skills', 'title': title, 'items': skills})
    if fid == 'gaizao_正義天使':
        # 星界之劍“美德”：原文可購武器（三階升級），整段入裝備規格
        assert b[35] == '星界之劍“美德”' and b[65] == '正義天使B級技能樹', (b[35], b[65])
        sections.append({
            'kind': 'attachments',
            'title': '裝備規格',
            'items': [{
                'name': b[35],
                'relation': '專屬武器',
                'text': '\n\n'.join(b[36:65]),
            }],
        })
    return {
        'schema': 'uhtrpg-resource/1',
        'id': fid,
        'type': '改造',
        'name': name,
        'source': src,
        'essence': essence,
        'prerequisite': prereq,
        'oncePrice': None,
        'summary': '\n\n'.join(summary_parts),
        'sections': sections,
        'notes': [],
    }


def build_pure(fid, rel):
    src, b = blocks_for(rel)
    name = name_of(fid, rel)
    if fid == 'gaizao_空間震精靈改造_總綱':
        assert len(b) == 17, len(b)
        essence = strip_prefix(b[2], '本質：')
        summary = '\n\n'.join([b[0], b[1], strip_prefix(b[3], '描述：'), b[4], b[5]])
        prose = [
            {'kind': 'prose', 'title': '靈裝的共有特性', 'text': '\n\n'.join(b[7:13])},
            {'kind': 'prose', 'title': '天使的共有特性', 'text': '\n\n'.join(b[14:16])},
            {'kind': 'prose', 'title': '注', 'text': strip_prefix(b[16], '注：')},
        ]
    elif fid == 'gaizao_星靈改造_總綱':
        assert len(b) == 10, len(b)
        essence = strip_prefix(b[1], '本質：')
        summary = '\n\n'.join([b[0], strip_prefix(b[2], '描述：')])
        prose = [
            {'kind': 'prose', 'title': '本改造只收錄了以下星靈', 'text': '\n\n'.join(b[4:10])},
        ]
    else:
        raise AssertionError(fid)
    return {
        'schema': 'uhtrpg-resource/1',
        'id': fid,
        'type': '改造',
        'name': name,
        'source': src,
        'essence': essence,
        'prerequisite': None,
        'oncePrice': None,
        'summary': summary,
        'sections': prose,
        'notes': [],
    }


def dump(path, data):
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


def build_all():
    os.makedirs(OUT_DIR, exist_ok=True)
    for fid, rel in FILES:
        data = build_pure(fid, rel) if fid in PURE_ZONGGANG else build_structured(fid, rel)
        path = os.path.join(OUT_DIR, fid + '.json')
        dump(path, data)
        secs = data['sections']
        cnt = {}
        for s in secs:
            cnt[s['kind']] = cnt.get(s['kind'], 0) + (len(s.get('rows') or s.get('items') or [s]))
        print('wrote', fid, {k: v for k, v in cnt.items()})


def inspect(arg):
    for fid, rel in FILES:
        if arg in (fid, rel, fid.replace('gaizao_', '')):
            src, b = blocks_for(rel)
            print('#', src, '| blocks', len(b))
            for i, s in enumerate(b, 1):
                print('%02d|%s' % (i, s.replace('\n', '\\n')))
            return
    raise SystemExit('not found: ' + arg)


# ---------------- audit ----------------
REGEX = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄')


def walk_strings(obj, out, skip_keys=()):
    if isinstance(obj, str):
        out.append(obj)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k in skip_keys:
                continue
            walk_strings(v, out, skip_keys)
    elif isinstance(obj, list):
        for v in obj:
            walk_strings(v, out, skip_keys)


def audit():
    total_bad = 0
    total_counts = {}
    for fid, rel in FILES:
        path = os.path.join(OUT_DIR, fid + '.json')
        d = json.load(io.open(path, encoding='utf-8'))
        src, b = blocks_for(rel)
        errs = []
        # 結構計數
        cnt = {}
        for s in d['sections']:
            k = s['kind']
            if k == 'prose':
                cnt['prose'] = cnt.get('prose', 0) + 1
            else:
                cnt[k] = cnt.get(k, 0) + len(s.get('rows') or s.get('items') or [])
        # orphan / rank
        traits = []
        feats = []
        for s in d['sections']:
            if s['kind'] == 'levels':
                for r in s['rows']:
                    for t in r['traits']:
                        traits.append((r['level'], t['name'], t['rank']))
            elif s['kind'] == 'features':
                for it in s['items']:
                    feats.append(it)
        fmap = {}
        for it in feats:
            fmap.setdefault((it['level'], it['name']), []).append(it)
        orphan_tr = 0
        rank_mis = 0
        for lv, nm, rk in traits:
            fs = fmap.get((lv, nm))
            if not fs:
                orphan_tr += 1
                errs.append('trait orphan %s %s' % (lv, nm))
            elif not any(f['rank'] == rk for f in fs):
                rank_mis += 1
                errs.append('rank mismatch %s %s %s' % (lv, nm, rk))
        trait_keys = {(lv, nm) for lv, nm, _ in traits}
        orphan_ft = 0
        for it in feats:
            if it.get('tree'):
                continue
            if (it['level'], it['name']) not in trait_keys:
                orphan_ft += 1
                errs.append('feature orphan %s %s' % (it['level'], it['name']))
        # regex（玩家可見文字；排除 id/schema/type/source）
        texts = []
        walk_strings(d, texts, skip_keys=('id', 'schema', 'type', 'source', 'kind'))
        rx_hits = []
        for s in texts:
            for m in REGEX.finditer(s):
                rx_hits.append(s[max(0, m.start() - 12):m.end() + 12])
        origtext = '\n\n'.join(b)
        extra_hits = []
        for s in texts:
            if s in origtext:
                continue  # 原文本身含「記錄／收錄」，非內部字樣
            for pat in ('REG', '錄'):
                if pat in s:
                    extra_hits.append(s[max(0, s.find(pat) - 12):s.find(pat) + 12])
        # 覆蓋
        alltext = '\n\n'.join(texts)
        uncovered = []
        for i, s in enumerate(b, 1):
            if s in alltext:
                continue
            ok = False
            for pos, ch in enumerate(s):
                if ch in '：:':
                    rest = s[pos + 1:].lstrip()
                    if rest == '' or rest == '無' or rest in alltext:
                        ok = True
                        break
            if not ok and s.startswith('特性：'):
                ok = True  # traits 已拆為 name/rank
            if not ok and s in ('技能樹', '特殊'):
                ok = True
            if not ok:
                uncovered.append((i, s[:50]))
        # 非原文文字（切段）
        label_set = set()
        for sec in d['sections']:
            if sec['kind'] == 'levels':
                label_set.update(r['label'] for r in sec['rows'])
        nonorig = []
        for s in texts:
            for seg in s.split('\n\n'):
                seg2 = seg.strip()
                if not seg2:
                    continue
                if seg2 in origtext or seg2 in STRUCT_TITLES:
                    continue
                if seg2 == d.get('name') or seg2 == '專屬武器':
                    continue  # 任務指定 id/名稱；結構性 relation
                if seg2 in label_set:
                    continue  # 原文無級標題時由價格推得之等級標籤
                nonorig.append(seg2[:60])
        for e in errs:
            print('  ERR', fid, e)
        print('%s | blk=%d | %s | summary=%d | traitFeat=%d/%d orphanTr=%d orphanFt=%d rankMis=%d | rx=%d extra=%d | uncov=%d | nonorig=%d' % (
            fid, len(b), ' '.join('%s:%d' % (k, cnt.get(k, 0)) for k in ('levels', 'features', 'skills', 'attachments', 'prose')),
            len(d.get('summary') or ''), len(traits), len(feats), orphan_tr, orphan_ft, rank_mis, len(rx_hits), len(extra_hits),
            len(uncovered), len(nonorig)))
        if uncovered:
            print('   uncovered:', uncovered[:8])
        if nonorig:
            print('   nonorig:', nonorig[:8])
        if rx_hits:
            print('   rx:', rx_hits[:5])
        if extra_hits:
            print('   extra:', extra_hits[:5])
        if errs:
            total_bad += 1
        total_counts[fid] = (len(b), cnt, len(traits), len(feats), orphan_tr, orphan_ft, rank_mis, len(rx_hits))
    print('AUDIT files', len(FILES), 'bad', total_bad)


if __name__ == '__main__':
    if len(sys.argv) >= 2 and sys.argv[1] == '--inspect':
        for a in sys.argv[2:]:
            inspect(a)
    elif len(sys.argv) >= 2 and sys.argv[1] == '--audit':
        audit()
    else:
        build_all()
