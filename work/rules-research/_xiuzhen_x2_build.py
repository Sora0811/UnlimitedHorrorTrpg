# -*- coding: utf-8 -*-
"""修真批次精修 X2：勾陳殘卷、北辰斬仙雷法、大品天仙訣、大鵬逍遙訣、天河正法。
自原文 parse_blocks 重建玩家文字；只寫這 5 檔 JSON。
"""
import io
import json
import os
import re
import sys

ROOT = r'D:\Codex\UHTRPG rulebook'
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R  # noqa: E402

DATA = os.path.join(ROOT, 'data', 'xiuzhen')
TMP = os.path.join(ROOT, 'work', 'rules-research', '_xiuzhen_x2_tmp')
NAMES = ['勾陳殘卷', '北辰斬仙雷法', '大品天仙訣', '大鵬逍遙訣', '天河正法']


def load_blocks(nm):
    raw = R.parse_blocks('資源/修真/' + nm)
    return {n: t for n, _off, t in raw}


def join_text(vals):
    parts = [str(x).strip() for x in vals if str(x).strip()]
    return '\n\n'.join(parts) if parts else None


def strip_label(text, label):
    for sep in ('：', ':'):
        pref = label + sep
        if text.startswith(pref):
            return text[len(pref):].lstrip()
    raise AssertionError('prefix not found: %r in %r' % (label, text[:40]))


def ref_str(spec):
    if isinstance(spec, int):
        return 'p%d' % spec
    if isinstance(spec, tuple) and len(spec) == 2:
        a, b = spec
        return 'p%d–p%d' % (a, b) if a != b else 'p%d' % a
    if isinstance(spec, list):
        parts = []
        for x in spec:
            s = ref_str(x)
            if parts and parts[-1].startswith('p%d' % (x - 1) + '–') and isinstance(x, int):
                # merge contiguous into ranges
                pass
            parts.append(s)
        return '、'.join(parts)
    raise TypeError(spec)


def make_ref(lead, start, end):
    """特性行段 + 詳述起始–結束。"""
    if start == end:
        return 'p%d、p%d' % (lead, start) if lead else 'p%d' % start
    return 'p%d、p%d–p%d' % (lead, start, end) if lead else 'p%d–p%d' % (start, end)


def feature_text(bl, spec):
    nums = spec['nums']
    text = join_text(bl[n] for n in nums)
    pref = spec.get('prefix')
    if pref:
        text = strip_label(text, pref)
    return text


def build_features(bl, specs):
    out = []
    for s in specs:
        out.append({
            'name': s['name'],
            'level': s['level'],
            'rank': s.get('rank') or '無',
            'text': feature_text(bl, s),
            'ref': s['ref'],
        })
    return out


def traits_for(level, features):
    return [{'name': f['name'], 'rank': f['rank']} for f in features if f['level'] == level]


def load_current(nm):
    return json.load(open(os.path.join(DATA, 'xiuzhen_%s.json' % nm), encoding='utf-8'))


def base_doc(nm):
    cur = load_current(nm)
    d = {}
    for k in ('schema', 'id', 'type', 'name', 'source', 'essence', 'prerequisite', 'oncePrice'):
        d[k] = cur.get(k)
    return d, cur


def feature_spec(name, level, rank, lead, start, end, prefix=None, nums=None):
    if isinstance(start, int) and isinstance(end, int):
        nums = nums or list(range(start, end + 1))
        ref = make_ref(lead, start, end)
    else:
        raise TypeError
    return {'name': name, 'level': level, 'rank': rank, 'nums': nums, 'prefix': prefix, 'ref': ref}


def level_rows_from(cur, new_traits, new_text, label_map=None):
    rows = []
    for r in cur:
        nr = {
            'level': r['level'],
            'label': (label_map or {}).get(r['level'], r['label']),
            'price': r.get('price'),
            'pool': r.get('pool'),
            'trees': r.get('trees') or [],
            'traits': new_traits.get(r['level'], []),
            'special': r.get('special'),
            'text': new_text.get(r['level']) if isinstance(new_text, dict) else new_text,
        }
        if r.get('attributes') is not None:
            nr['attributes'] = r['attributes']
        if r.get('bonus') is not None:
            nr['bonus'] = r['bonus']
        rows.append(nr)
    return rows


def check_traits(rows, features):
    # 同名同級唯一 + 全對上
    seen = set()
    for f in features:
        k = (f['level'], f['name'])
        assert k not in seen, 'duplicate feature %r' % (k,)
        seen.add(k)
    fmap = {(f['level'], f['name']): f for f in features}
    used = set()
    for r in rows:
        for t in r['traits']:
            k = (r['level'], t['name'])
            assert k in fmap, 'orphan trait %r' % (k,)
            assert fmap[k]['rank'] == t['rank'], 'rank mismatch %r %r %r' % (k, t['rank'], fmap[k]['rank'])
            used.add(k)
    orphan = seen - used
    assert not orphan, 'orphan features %r' % (orphan,)


# ---------------------------------------------------------------------------
# 勾陳殘卷（原文每層為一個 <P>，以 <BR> 分行）

GOUCHEN_FEATURE_RE = re.compile(
    r'^(?:神通：)?(長生不死|直覺閃避|異類氣質|煉橫骨|禁忌領域|移山倒嶽|天妖體|長生|妖力|青鱗|再生|架風|盲感|豪力|飛行|不死)[：:]')


def parse_gouchen_level(block):
    lines = [ln.strip() for ln in block.split('\n') if ln.strip()]
    if lines[0].startswith('價格'):
        # 第一層：層名「成精」在 p2，p3 直接由價格行開始
        level_name = None
        body = lines[1:]
    elif len(lines) > 1 and lines[1].startswith('價格'):
        level_name = lines[0]
        body = lines[2:]
    else:
        # 跨段續文（p8 為第五層「長生／豪力」續段，無層名、無價格）
        level_name = None
        body = lines
    desc = None
    feats = []
    cur = None
    for ln in body:
        if desc is None and ln.startswith('描述：'):
            desc = ln.split('：', 1)[1].strip()
            cur = 'desc'
            continue
        m = GOUCHEN_FEATURE_RE.match(ln)
        if m:
            s = ln
            if s.startswith('神通：'):
                s = s[len('神通：'):]
            nm, content = s.split('：', 1)
            feats.append({'name': nm.strip(), 'parts': [content.strip()]})
            cur = 'feat'
            continue
        if cur == 'desc':
            desc += '\n\n' + ln
        elif cur == 'feat':
            feats[-1]['parts'].append(ln)
        else:
            raise AssertionError('unexpected line: %r' % ln)
    return level_name, desc, [{'name': f['name'], 'text': '\n\n'.join(p for p in f['parts'] if p)} for f in feats]


def build_gouchen():
    nm = '勾陳殘卷'
    bl = load_blocks(nm)
    d, cur = base_doc(nm)
    p1_lines = [ln.strip() for ln in bl[1].split('\n') if ln.strip()]
    assert p1_lines[0] == nm
    d['summary'] = join_text(p1_lines[1:])
    levels = ['第一層', '第二層', '第三層', '第四層', '第五層', '第六層', '第七層', '第八層', '第九層']
    blocks = [3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
    # p7–p8 同屬第五層
    level_of_block = {3: '第一層', 4: '第二層', 5: '第三層', 6: '第四層', 7: '第五層', 8: '第五層',
                      9: '第六層', 10: '第七層', 11: '第八層', 12: '第九層'}
    features = []
    texts = {}
    for p, lv in level_of_block.items():
        _n, desc, feats = parse_gouchen_level(bl[p])
        if lv not in texts:
            texts[lv] = desc
        else:
            # p8 為第五層續段，無描述
            assert desc is None
        for f in feats:
            features.append({'name': f['name'], 'level': lv, 'rank': '無', 'text': f['text'], 'ref': 'p%d' % p})
    # 核對 REG §3 清單
    expect = {
        '第一層': ['妖力', '煉橫骨', '異類氣質', '長生'],
        '第二層': ['青鱗', '再生', '長生'],
        '第三層': ['架風', '盲感', '豪力', '長生'],
        '第四層': ['飛行', '青鱗', '再生', '長生'],
        '第五層': ['長生不死', '長生', '豪力'],
        '第六層': ['青鱗', '直覺閃避'],
        '第七層': ['青鱗', '豪力'],
        '第八層': ['不死', '天妖體'],
        '第九層': ['禁忌領域', '移山倒嶽'],
    }
    got = {}
    for f in features:
        got.setdefault(f['level'], []).append(f['name'])
    assert got == expect, (got, expect)
    cur_rows = None
    for s in cur['sections']:
        if s['kind'] == 'levels':
            cur_rows = s['rows']
    traits = {lv: traits_for(lv, features) for lv in levels}
    rows = level_rows_from(cur_rows, traits, texts)
    for i, r in enumerate(rows):
        r['pool'] = cur_rows[i].get('pool')
        r['special'] = None
    check_traits(rows, features)
    secs = [
        {'kind': 'levels', 'title': '修煉層級', 'rows': rows},
        {'kind': 'features', 'title': '特性詳述', 'items': features},
    ]
    d['sections'] = secs
    d['notes'] = []
    return d


# ---------------------------------------------------------------------------
# 北辰斬仙雷法

def build_beichen():
    nm = '北辰斬仙雷法'
    bl = load_blocks(nm)
    d, cur = base_doc(nm)
    d['summary'] = bl[2]
    prose = bl[4]
    levels = ['第一層', '第二層', '第三層', '第四層', '第五層', '第六層', '第七層', '第八層', '第九層', '第十層']
    specs = [
        feature_spec('北辰斬仙雷', '第一層', '無', 5, 6, 8, prefix='北辰斬仙雷法'),
        feature_spec('虛空震盪', '第二層', '無', 10, 11, 11, prefix='虛空雷光法'),
        feature_spec('真元凝鍊', '第三層', '無', 13, 14, 14, prefix='真元凝鍊'),
        feature_spec('咼蛇分身', '第三層', '無', 13, 15, 26, prefix='咼蛇分身'),
        feature_spec('咼蛇雷光符', '第三層', '無', 13, 27, 29, prefix='咼蛇雷光符'),
        feature_spec('分身顯化', '第四層', '無', 31, 32, 32, prefix='分身顯化'),
        feature_spec('凝氣化鎧', '第四層', '無', 31, 33, 38, prefix='凝氣化鎧'),
        feature_spec('分身融合', '第五層', '雙特性', 40, 41, 41, prefix='分身融合'),
        feature_spec('咼蛇雷光符', '第五層', '無', 40, 42, 42, prefix='咼蛇雷光符'),
        feature_spec('魔形顯化', '第六層', '雙特性', 44, 45, 58, prefix='魔形顯化'),
        feature_spec('天魔血脈', '第七層', '無', 62, 63, 63, prefix='天魔血脈'),
        feature_spec('震盪虛空', '第七層', '無', 62, 64, 64, prefix='震盪虛空'),
        feature_spec('肉身淬練', '第八層', '無', 67, 68, 68, prefix='肉身淬練'),
        feature_spec('神魔真身', '第九層', '無', 72, 73, 73, prefix='神魔真身'),
        feature_spec('神魔本原', '第九層', '無', 72, 74, 74, prefix='神魔本原'),
        feature_spec('不死神魔', '第十層', '無', 78, 79, 80, prefix='不死神魔'),
        feature_spec('咼蛇化形', '第十層', '無', 78, 81, 81, prefix='咼蛇化形'),
    ]
    features = build_features(bl, specs)
    cur_rows = [r for s in cur['sections'] if s['kind'] == 'levels' for r in s['rows']]
    assert [r['level'] for r in cur_rows] == levels
    # 原文各層無「描述：」；第七、九、十層有無標籤敘述段，收入該層全文
    texts = {lv: None for lv in levels}
    texts['第七層'] = bl[61]
    texts['第九層'] = bl[71]
    texts['第十層'] = bl[76]
    traits = {lv: traits_for(lv, features) for lv in levels}
    rows = level_rows_from(cur_rows, traits, texts)
    for i, r in enumerate(rows):
        r['pool'] = cur_rows[i].get('pool')
        r['special'] = None
        r['trees'] = cur_rows[i].get('trees') or []
    check_traits(rows, features)
    atts = [
        {'name': '咼蛇分身', 'relation': '生成', 'text': join_text(bl[n] for n in range(15, 27)), 'ref': 'p15–p26'},
        {'name': '咼蛇雷衣', 'relation': '生成', 'text': join_text(bl[n] for n in range(33, 39)), 'ref': 'p33–p38'},
    ]
    d['sections'] = [
        {'kind': 'prose', 'title': '全書規則／說明', 'text': prose},
        {'kind': 'levels', 'title': '修煉層級', 'rows': rows},
        {'kind': 'features', 'title': '特性詳述', 'items': features},
        {'kind': 'attachments', 'title': '附屬', 'items': atts},
    ]
    d['notes'] = []
    return d


# ---------------------------------------------------------------------------
# 大鵬逍遙訣

def build_dapeng():
    nm = '大鵬逍遙訣'
    bl = load_blocks(nm)
    d, cur = base_doc(nm)
    d['summary'] = bl[1]
    prose = join_text([bl[2], bl[5]])
    levels = ['第一層', '第二層', '第三層', '第四層', '第五層', '第六層', '第七層', '第八層', '第九層', '第十層']
    specs = [
        feature_spec('庚金神風', '第一層', '雙特性', 6, 7, 10, prefix='庚金神風'),
        feature_spec('無形真水', '第二層', '無', 13, 14, 14, prefix='無形真水'),
        feature_spec('真元凝鍊', '第三層', '無', 17, 18, 18, prefix='真元凝鍊'),
        feature_spec('天鵬分身', '第三層', '無', 17, 19, 31, prefix='天鵬分身'),
        feature_spec('天鵬十八擊', '第三層', '無', 17, 32, 32, prefix='天鵬十八擊'),
        feature_spec('分身顯化', '第四層', '無', 35, 36, 36, prefix='分身顯化'),
        feature_spec('天鵬戰甲', '第四層', '無', 35, 37, 39, prefix='凝氣化鎧'),
        feature_spec('分身融合', '第五層', '雙特性', 41, 42, 42, prefix='分身融合'),
        feature_spec('天鵬十八擊', '第五層', '無', 41, 43, 43, prefix='天鵬十八擊'),
        feature_spec('魔形顯化', '第六層', '雙特性', 45, 46, 53, prefix='魔形顯化'),
        feature_spec('天魔血脈', '第七層', '無', 58, 59, 59, prefix='天魔血脈'),
        feature_spec('化劍術', '第七層', '無', 58, 61, 61, prefix='片羽化劍'),
        feature_spec('肉身淬練', '第八層', '無', 64, 65, 65, prefix='肉身淬練'),
        feature_spec('神魔真身', '第九層', '無', 69, 70, 73, prefix='神魔真身'),
        feature_spec('神魔本原', '第九層', '無', 69, 74, 74, prefix='神魔本原'),
        feature_spec('不死神魔', '第十層', '無', 78, 79, 82, prefix='不死神魔'),
        feature_spec('天鵬十八擊', '第十層', '無', 78, 83, 83, prefix='天鵬十八擊'),
    ]
    features = build_features(bl, specs)
    cur_rows = [r for s in cur['sections'] if s['kind'] == 'levels' for r in s['rows']]
    assert [r['level'] for r in cur_rows] == levels
    texts = {lv: None for lv in levels}
    texts['第一層'] = bl[4]
    texts['第二層'] = bl[12]
    texts['第三層'] = bl[16]
    texts['第四層'] = bl[34]
    texts['第七層'] = bl[57]
    texts['第九層'] = bl[68]
    texts['第十層'] = bl[76]
    traits = {lv: traits_for(lv, features) for lv in levels}
    rows = level_rows_from(cur_rows, traits, texts)
    for i, r in enumerate(rows):
        r['pool'] = cur_rows[i].get('pool')
        r['special'] = None
        r['trees'] = cur_rows[i].get('trees') or []
    check_traits(rows, features)
    atts = [
        {'name': '天鵬分身', 'relation': '生成', 'text': join_text(bl[n] for n in range(19, 32)), 'ref': 'p19–p31'},
        {'name': '天鵬戰甲', 'relation': '生成', 'text': join_text(bl[n] for n in range(37, 40)), 'ref': 'p37–p39'},
    ]
    d['sections'] = [
        {'kind': 'prose', 'title': '全書規則／說明', 'text': prose},
        {'kind': 'levels', 'title': '修煉層級', 'rows': rows},
        {'kind': 'features', 'title': '特性詳述', 'items': features},
        {'kind': 'attachments', 'title': '附屬', 'items': atts},
    ]
    d['notes'] = []
    return d


# ---------------------------------------------------------------------------
# 大品天仙訣

DAPIN_META = {'動作': 'action', '能耗': 'cost', '消耗': 'cost', '射程': 'range', '範圍': 'area',
              '目標': 'target', '持續': 'duration'}


def parse_dapin_skill(bl, a, b, name=None):
    meta = {}
    text_parts = []
    effect_parts = []
    cur = None
    for n in range(a, b + 1):
        t = bl[n]
        if n == a and name is not None and t.strip() == name:
            continue  # 技能名稱段
        m = re.match(r'^\s*(動作|能耗|消耗|射程|目標|範圍|持續)\s*[：:]\s*(.*)$', t, re.S)
        if m:
            key = DAPIN_META[m.group(1)]
            val = m.group(2).strip()
            assert key not in meta, ('dup meta', key, n)
            meta[key] = val
            cur = 'meta'
            continue
        if re.match(r'^價格\s*[：:]', t):
            cur = 'meta'
            continue
        if re.match(r'^描述\s*[：:]', t):
            text_parts.append(strip_label(t, '描述'))
            cur = 'text'
            continue
        if re.match(r'^效果\s*[：:]', t):
            effect_parts.append(strip_label(t, '效果'))
            cur = 'effect'
            continue
        if cur == 'text':
            text_parts.append(t)
        elif cur == 'effect':
            effect_parts.append(t)
        else:
            raise AssertionError('unexpected paragraph p%d: %r' % (n, t[:40]))
    return meta, join_text(text_parts), join_text(effect_parts)


def build_dapin():
    nm = '大品天仙訣'
    bl = load_blocks(nm)
    d, cur = base_doc(nm)
    d['summary'] = bl[4]
    prose = join_text([bl[3], bl[5], bl[6]])
    levels = ['第一層', '第二層', '第三層', '第四層', '第五層', '第六層', '第七層', '第八層', '第九層']
    specs = [
        feature_spec('陰中超脫', '第一層', '雙特性', 12, 14, 14, prefix='陰中超脫'),
        feature_spec('輪迴不度', '第一層', '無', 12, 15, 15, prefix='輪迴不度'),
        feature_spec('本性圓明', '第二層', '雙特性', 21, 22, 22, prefix='本性圓明'),
        feature_spec('脫胎換骨', '第三層', '雙特性', 26, 29, 29, prefix='脫胎換骨'),
        feature_spec('逢凶化吉', '第三層', '無', 26, 30, 30, prefix='逢凶化吉'),
        feature_spec('存懷一心', '第四層', '無', 34, 37, 37, prefix='存懷一心'),
        feature_spec('日月中成', '第四層', '無', 34, 38, 38, prefix='日月中成'),
        feature_spec('天人渾化', '第五層', '三特性', 42, 44, 44, prefix='天人渾化'),
        feature_spec('無漏成仙體', '第六層', '無', 48, 50, 51, prefix='無漏成仙體'),
        feature_spec('能量控制', '第六層', '無', 48, 52, 54, prefix='能量控制'),
        feature_spec('真元力', '第七層', '無', 58, 60, 60, prefix='真元力'),
        feature_spec('提升——無漏成仙體', '第七層', '雙特性（提升）', 58, 61, 62, prefix='無漏成仙體'),
        feature_spec('提升雙特性—— 無漏成仙體', '第八層', '雙特性（提升）', 66, 69, 70, prefix='無漏成仙體'),
        feature_spec('悟徹菩提真妙理', '第九層', '三特性', 75, 77, 78, prefix='悟徹菩提真妙理'),
        feature_spec('不生不滅', '第九層', '無', 75, 79, 81, prefix='不生不滅'),
    ]
    features = build_features(bl, specs)
    cur_rows = [r for s in cur['sections'] if s['kind'] == 'levels' for r in s['rows']]
    assert [r['level'] for r in cur_rows] == levels
    texts = {
        '第一層': strip_label(bl[13], '描述'),
        '第二層': strip_label(bl[20], '描述'),
        '第三層': strip_label(bl[28], '描述'),
        '第四層': join_text([strip_label(bl[35], '描述'), bl[36]]),
        '第五層': strip_label(bl[43], '描述'),
        '第六層': strip_label(bl[49], '描述'),
        '第七層': strip_label(bl[59], '描述'),
        '第八層': strip_label(bl[68], '描述'),
        '第九層': strip_label(bl[76], '描述'),
    }
    traits = {lv: traits_for(lv, features) for lv in levels}
    rows = level_rows_from(cur_rows, traits, texts)
    # 屬性 / 技能樹 / 特殊 保留 REG 與原文
    for i, r in enumerate(rows):
        r['attributes'] = cur_rows[i].get('attributes') if cur_rows[i].get('attributes') is not None else None
        if r['attributes'] is None:
            r.pop('attributes', None)
        r['trees'] = cur_rows[i].get('trees') or []
        r['pool'] = cur_rows[i].get('pool')
        r['special'] = None
    rows[0]['special'] = None
    rows[8]['special'] = strip_label(bl[74], '特殊')
    check_traits(rows, features)
    atts = [
        {'name': '分身', 'relation': '生成', 'text': join_text(bl[n] for n in range(201, 205)), 'ref': 'p201–p204'},
        {'name': '元神', 'relation': '生成', 'text': join_text(bl[n] for n in range(302, 306)), 'ref': 'p302–p305'},
        {'name': '山神', 'relation': '生成', 'text': join_text(bl[n] for n in range(315, 317)), 'ref': 'p315–p316'},
    ]
    # skills
    cur_sk = [s for s in cur['sections'] if s['kind'] == 'skills'][0]
    skills = []
    for it in cur_sk['items']:
        m = re.match(r'^p(\d+)–p(\d+)$', it['ref'])
        assert m, it['ref']
        a, b = int(m.group(1)), int(m.group(2))
        meta, text, effect = parse_dapin_skill(bl, a, b, it['name'])
        item = {
            'name': it['name'], 'level': it['level'], 'price': it['price'], 'branch': None, 'ref': it['ref'],
        }
        for k in ('action', 'cost', 'range', 'area', 'target', 'duration'):
            if meta.get(k):
                item[k] = meta[k]
        item['text'] = text
        item['effect'] = effect
        if it.get('produces'):
            item['produces'] = it['produces']
            item['note'] = '規格見附屬「%s」。' % '」「'.join(it['produces'].split('、'))
        else:
            item['note'] = None
        skills.append(item)
    d['sections'] = [
        {'kind': 'prose', 'title': '全書規則／說明', 'text': prose},
        {'kind': 'levels', 'title': '修煉層級', 'rows': rows},
        {'kind': 'features', 'title': '特性詳述', 'items': features},
        {'kind': 'attachments', 'title': '附屬', 'items': atts},
        {'kind': 'skills', 'title': '技能', 'branch': None, 'items': skills},
    ]
    d['notes'] = []
    return d


# ---------------------------------------------------------------------------
# 天河正法

def build_tianhe():
    nm = '天河正法'
    bl = load_blocks(nm)
    d, cur = base_doc(nm)
    d['summary'] = join_text([bl[2], bl[3], bl[4]])
    prose = join_text([bl[5], bl[6]])
    levels = ['第一層', '第二層', '第三層', '第四層', '第五層', '第六層', '第七層', '第八層']
    # (level, name, block, prefix)
    fl = [
        ('第一層', '煉氣胎動', 9, '煉氣胎動'), ('第一層', '一元重水', 10, '一元重水'),
        ('第二層', '煉氣入竅', 13, '煉氣入竅'), ('第二層', '天一真水', 14, '天一真水'),
        ('第三層', '煉氣感應', 17, '煉氣感應'), ('第三層', '太陰真水', 18, '太陰真水'),
        ('第四層', '凝煞小成', 21, '凝煞小成'), ('第四層', '玄冥真水', 22, '玄冥真水'),
        ('第四層', '一元重水加持', 23, None),
        ('第五層', '煉罡大成', 26, '煉罡大成'), ('第五層', '真水七種，其質一也', 27, '真水七種，其質一也'),
        ('第五層', '碧落黃泉真水', 28, '碧落黃泉真水'),
        ('第六層', '丹成', 31, '丹成'), ('第六層', '真水七種，其質一也', 32, '真水七種，其質一也'),
        ('第六層', '天河弱水', 33, '天河弱水'), ('第六層', '一元重水加持', 34, None),
        ('第七層', '氣與魂合', 37, '氣與魂合'), ('第七層', '真水七種，其質一也', 38, '真水七種，其質一也'),
        ('第七層', '宙光真水', 39, '宙光真水'),
        ('第八層', '劫火燒煉', 42, '劫火燒煉'), ('第八層', '真水七種，其質一也', 44, '真水七種，其質一也'),
        ('第八層', '一元重水加持', 45, None),
    ]
    features = []
    for lv, name, p, pref in fl:
        if name == '劫火燒煉':
            text = join_text([strip_label(bl[42], '劫火燒煉'), bl[43]])
        elif pref:
            text = strip_label(bl[p], pref)
        else:
            text = bl[p]
        features.append({'name': name, 'level': lv, 'rank': '無', 'text': text, 'ref': 'p%d' % p})
    cur_rows = [r for s in cur['sections'] if s['kind'] == 'levels' for r in s['rows']]
    assert [r['level'] for r in cur_rows] == levels
    label_map = {'第一層': '胎動（D）', '第二層': '入竅（DD）', '第三層': '感應（C）', '第四層': '凝煞（CC）',
                 '第五層': '煉罡（B）', '第六層': '金丹（BB）', '第七層': '道基（A）', '第八層': '脫劫（AA）'}
    texts = {lv: None for lv in levels}
    traits = {lv: traits_for(lv, features) for lv in levels}
    rows = level_rows_from(cur_rows, traits, texts, label_map=label_map)
    for i, r in enumerate(rows):
        r['pool'] = None
        r['special'] = None
        r['trees'] = []
    check_traits(rows, features)
    atts = [
        {'name': '一元重水（武器形態）', 'relation': '生成',
         'text': join_text(bl[n] for n in (10, 23, 34, 45)), 'ref': 'p10、p23、p34、p45'},
    ]
    d['sections'] = [
        {'kind': 'prose', 'title': '全書規則／說明', 'text': prose},
        {'kind': 'levels', 'title': '修煉層級', 'rows': rows},
        {'kind': 'features', 'title': '特性詳述', 'items': features},
        {'kind': 'attachments', 'title': '附屬', 'items': atts},
    ]
    d['notes'] = []
    return d


BUILDERS = {
    '勾陳殘卷': build_gouchen,
    '北辰斬仙雷法': build_beichen,
    '大品天仙訣': build_dapin,
    '大鵬逍遙訣': build_dapeng,
    '天河正法': build_tianhe,
}


def main():
    only = sys.argv[1:]
    names = only or NAMES
    os.makedirs(TMP, exist_ok=True)
    for nm in names:
        d = BUILDERS[nm]()
        out = os.path.join(DATA, 'xiuzhen_%s.json' % nm)
        io.open(out, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
        print('wrote', nm, 'sections', [(s['kind'], len(s.get('rows') or s.get('items') or [])) for s in d['sections']])


if __name__ == '__main__':
    main()
