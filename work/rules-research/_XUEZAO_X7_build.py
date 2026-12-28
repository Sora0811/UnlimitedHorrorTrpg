# -*- coding: utf-8 -*-
"""血統批次 X7（17 檔）→ data/bloodline/<id>.json

玩家文字一律取自原文 blocks（build/rule_digest.parse_blocks），
程式化抽字；只去欄位前綴、段內換行併單空格。md-v2 僅互證（見報告）。
用法：python work/rules-research/_XUEZAO_X7_build.py [--report]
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
REPORT = os.path.join(ROOT, 'work', 'rules-research', '_XUEZAO_X7_report.md')
MD_DIR = os.path.join(ROOT, 'md-v2', '資源', '血統')

LEVEL_RE = re.compile(r'^([DCBAS])\s*級?\s*(?:[：:]\s*(.*))?$')


def norm_ws(s):
    s = s.replace('\r\n', '\n').replace('\r', '\n').replace('\n', ' ')
    s = re.sub(r'[ \t\u3000]+', ' ', s)
    return s.strip()


def load(rel):
    blocks = R.parse_blocks(SRC + rel)
    B = [None] + [norm_ws(t) for (_, _, t) in blocks]
    crlf = [i for i, (_, _, t) in enumerate(blocks, 1) if '\n' in t or '\r' in t]
    assert [b[0] for b in blocks] == list(range(1, len(blocks) + 1))
    return B, len(blocks), crlf


def strip(B, idx, prefix):
    s = B[idx]
    assert s.startswith(prefix), (idx, prefix, s[:40])
    return s[len(prefix):].strip()


def parse_trait_item(part):
    part = part.strip().strip('、，,')
    if not part:
        return None
    m = re.match(r'^(.+?)\s*（([^（）]+)）$', part)
    if m:
        return {'name': m.group(1).strip(), 'rank': m.group(2).strip()}
    return {'name': part, 'rank': '無'}


def split_trait_line(s):
    s = norm_ws(s).strip()
    s = re.sub(r'）\s*(?=[^\s、，,）])', '）、', s)
    if '、' in s:
        parts = s.split('、')
    else:
        parts = s.split('，')
    out = [x for x in (parse_trait_item(p) for p in parts) if x]
    return out


def match_trait_name(fname, tname):
    f = re.sub(r'\s+', '', fname)
    t = re.sub(r'\s+', '', tname)
    if f == t:
        return True
    if len(f) >= 2 and t.endswith(f):
        return True
    for p in ('提升――', '提升——', '提升--', '提升-'):
        if t.startswith(p) and t[len(p):] == f:
            return True
    return False


def feature_header(s, traits):
    m = re.match(r'^([^：]{1,40})：', s)
    if not m:
        return None
    nm = m.group(1).strip()
    for t in traits:
        if match_trait_name(nm, t['name']):
            return nm, m.end(1) + 1
    return None


def align(level, traits, feats, attrs):
    """traits↔features 同名同級：先模糊對名，剩餘等量再依序對；仍無對應 trait 以
    屬性句（或 trait 名）合成 feature。回傳 (ordered_features, renames, synth, extras)。"""
    mapping, used = {}, set()
    for ti, t in enumerate(traits):
        for fi, f in enumerate(feats):
            if fi in used:
                continue
            if match_trait_name(f['name'], t['name']):
                mapping[ti] = fi
                used.add(fi)
                break
    left_t = [ti for ti in range(len(traits)) if ti not in mapping]
    left_f = [fi for fi in range(len(feats)) if fi not in used]
    if left_t and len(left_t) == len(left_f):
        for ti, fi in zip(left_t, left_f):
            mapping[ti] = fi
            used.add(fi)
    ordered, renames, synth = [], [], []
    for ti, t in enumerate(traits):
        if ti in mapping:
            f = feats[mapping[ti]]
            if f['name'] != t['name']:
                renames.append((t['name'], f['name']))
            t['name'] = f['name']
            f['rank'] = t['rank']
            ordered.append(f)
        else:
            text = attrs if (attrs and t['name'] in ('自由屬性分配', '屬性自由分配')) else t['name']
            ordered.append({'name': t['name'], 'level': level,
                            'rank': t['rank'], 'text': text})
            synth.append((t['name'], level, text))
    extras = [f for fi, f in enumerate(feats) if fi not in used]
    ordered += extras
    return ordered, renames, synth, extras


def parse_levels(B, start, end, branch_map=None, traits_override=None,
                 force_level=None, extra_feature_names=None):
    rows, feats, reports = [], [], []
    i = start
    while i < end:
        if force_level is not None:
            level, label = force_level
            force_level = None
        else:
            m = LEVEL_RE.match(B[i])
            assert m, ('expected level head', i, B[i][:60])
            level = m.group(1)
            label = B[i].strip()
            if label.endswith('：') or label.endswith(':'):
                label = label[:-1]
            i += 1
        row = {'level': level, 'label': label, 'price': None, 'pool': None,
               'trees': [], 'traits': [], 'special': None, 'text': None}
        attrs = None
        traits_raw = []
        desc = []
        feats_here = []
        cur = None
        state = 'head'
        while i < end and not LEVEL_RE.match(B[i]):
            s = B[i]
            if state == 'head':
                if s.startswith('價格：'):
                    row['price'] = strip(B, i, '價格：') or None
                    i += 1
                    continue
                if s.startswith('屬性：'):
                    attrs = strip(B, i, '屬性：')
                    if attrs == '':
                        attrs = None
                    i += 1
                    continue
                if s.startswith('能量池：') or s.startswith('能量：'):
                    key = '能量池：' if s.startswith('能量池：') else '能量：'
                    v = strip(B, i, key)
                    row['pool'] = None if v in ('無', '') else v
                    i += 1
                    continue
                if s.startswith('技能樹：') or s.startswith('技能：'):
                    key = '技能樹：' if s.startswith('技能樹：') else '技能：'
                    v = strip(B, i, key)
                    row['trees'] = [] if v in ('無', '') else [v]
                    i += 1
                    continue
                if s.startswith('特性：'):
                    traits_raw.append(strip(B, i, '特性：'))
                    i += 1
                    continue
                if s.startswith('特殊：'):
                    v = strip(B, i, '特殊：')
                    row['special'] = None if v in ('無', '') else v
                    i += 1
                    continue
                if s.startswith('描述：'):
                    v = strip(B, i, '描述：')
                    if v:
                        desc.append(v)
                    state = 'text'
                    i += 1
                    continue
            # features are matched against the traits parsed so far
            traits_now = []
            if traits_raw:
                raw = ' '.join(traits_raw)
                ov = (traits_override.get(level) or traits_override.get(label)) if traits_override else None
                if ov:
                    for item in ov:
                        traits_now.append(parse_trait_item(item))
                else:
                    traits_now = split_trait_line(raw)
            fh = feature_header(s, traits_now)
            if fh is None and extra_feature_names:
                ex_names = extra_feature_names.get(level) or extra_feature_names.get(label) or []
                m_ex = re.match(r'^([^：]{1,40})：', s)
                if m_ex and m_ex.group(1).strip() in ex_names:
                    fh = (m_ex.group(1).strip(), m_ex.end(1) + 1)
            if fh:
                nm, off = fh
                cur = {'name': nm, 'level': level, 'rank': '無',
                       '_parts': ([s[off:].strip()] if s[off:].strip() else [])}
                feats_here.append(cur)
                state = 'feature'
                i += 1
                continue
            if state == 'feature':
                cur['_parts'].append(s)
                i += 1
                continue
            if state == 'text':
                desc.append(s)
                i += 1
                continue
            raise AssertionError(('unrecognised block in level head', i, s[:80]))
        # finalize level
        if traits_override and (level in traits_override or label in traits_override):
            traits = [parse_trait_item(x) for x in (traits_override.get(level) or traits_override.get(label))]
        else:
            traits = split_trait_line(' '.join(traits_raw)) if traits_raw else []
        text = '\n\n'.join(desc) if desc else None
        if text == '無':
            text = None
        row['text'] = text
        if attrs is not None:
            row['attributes'] = attrs
        for f in feats_here:
            f['text'] = '\n\n'.join(f.pop('_parts'))
            assert f['text'].strip()
        aligned, renames, synth, extras = align(level, traits, feats_here, attrs)
        if branch_map and label in branch_map:
            row['branch'] = branch_map[label]
        row['traits'] = [{'name': t['name'], 'rank': t['rank']} for t in traits]
        rows.append(row)
        feats.extend(aligned)
        reports.append({'level': level, 'label': label, 'renames': renames,
                        'synth': synth, 'extras': [f['name'] for f in extras]})
    assert i == end, ('level parse did not consume range', i, end)
    return rows, feats, reports


SKILL_META = {
    '價格': 'price', '動作': 'action', '能耗': 'cost', '消耗': 'cost',
    '射程': 'range', '目標': 'target', '範圍': 'area', '持續': 'duration',
    '描述': 'text', '效果': 'effect', '威力值': 'power', '威力': 'power',
    '專業': 'profession', '成分': 'components', '前提': 'prerequisite',
}
SKILL_TAIL = {'增幅', '升階', '升級', '特殊', '被動效果', '研發'}


def new_skill(name, level):
    return {'name': name, 'level': level, 'price': None, 'action': None,
            'cost': None, 'dc': None, 'range': None, 'area': None,
            'target': None, 'duration': None, 'text': None, 'effect': None,
            'note': None, 'prerequisite': None, 'produces': None}


def parse_skills(B, header, start, end, level, names, nested=(), equipment=(), level_overrides=None):
    assert B[header].strip() not in names, ('tree header looks like skill', header)
    items = []
    i = start
    cur = None
    equip = False
    last = None
    parts = {}
    k = 0
    nested_mode = False
    while i < end:
        s = B[i].strip()
        if k < len(names) and s == names[k]:
            k += 1
            nested_mode = False
            if cur is not None:
                finalize_skill(cur, parts)
            cur = new_skill(s, (level_overrides or {}).get(s, level))
            items.append(cur)
            equip = s in equipment
            cur['_equip'] = equip
            parts = {'text': [], 'effect': [], 'components': [], 'power': [], 'profession': []}
            last = None
            i += 1
            continue
        assert cur is not None, ('skill content before first skill', i, s[:40])
        if nested_mode:
            parts['effect'].append(B[i])
            i += 1
            continue
        if s in nested:
            parts['effect'].append(B[i])
            nested_mode = True
            last = 'effect'
            i += 1
            continue
        if equip:
            if s.startswith('價格：'):
                cur['price'] = strip(B, i, '價格：') or None
            elif s.startswith('前提：'):
                cur['prerequisite'] = strip(B, i, '前提：') or None
            else:
                parts['text'].append(B[i])
            i += 1
            continue
        m = re.match(r'^([^：]{1,10})：(.*)$', s)
        lab = m.group(1).strip() if m else None
        if lab in SKILL_META:
            key = SKILL_META[lab]
            val = m.group(2).strip()
            if key in ('text', 'effect', 'components', 'power', 'profession'):
                parts[key].append(val)
                last = key
            else:
                if cur[key] is None:
                    cur[key] = val
                else:
                    cur[key] = cur[key] + '\n\n' + val
                last = key
        elif lab in SKILL_TAIL:
            parts['effect'].append(s)
            last = 'effect'
        else:
            if last == 'text':
                parts['text'].append(B[i])
            elif last in ('effect', None):
                parts['effect'].append(B[i])
                last = 'effect'
            elif last in parts and last not in ('effect', 'text'):
                parts[last].append(B[i])
            else:
                raise AssertionError(('unhandled skill continuation', i, s[:60], last))
        i += 1
    if cur is not None:
        finalize_skill(cur, parts)
    assert i == end, ('skill parse did not consume range', i, end)
    for it in items:
        m_lv = re.match(r'^\s*([DCBAS])\s*\+', it['price'] or '')
        if m_lv:
            it['level'] = m_lv.group(1)
    assert [it['name'] for it in items] == list(names), (
        'skill order mismatch', [it['name'] for it in items], list(names))
    return items


def finalize_skill(cur, parts):
    for key in ('text', 'effect', 'components', 'power', 'profession'):
        v = '\n\n'.join(parts[key]) if parts[key] else None
        if v is not None and not v.strip():
            v = None
        if v is not None:
            cur[key] = v
    cur.pop('_equip', None)
    # keep only populated optional fields for the power family (appended at end)
    for key in ('power', 'profession', 'components'):
        if cur.get(key) is None:
            cur.pop(key, None)


def R_(a, b):
    return [(i, None) for i in range(a, b)]


def join_text(B, items):
    out = []
    for idx, prefix in items:
        s = B[idx]
        if prefix:
            assert s.startswith(prefix), (idx, prefix, s[:30])
            s = s[len(prefix):].strip()
        if s:
            out.append(s)
    return '\n\n'.join(out)


# ---------------------------------------------------------------- specs
def specs():
    S = []

    def add(**kw):
        S.append(kw)

    add(rel='非人類/科技本質/人造人', id='bloodline_人造人', name='人造人',
        meta=[1, 2],
        summary=[(3, '描述：')],
        levels=[dict(rng=(4, 35))],
        prose=[dict(title='電力', hdr=35, items=R_(36, 46))])

    add(rel='非人類/科技本質/資訊統合思念體', id='bloodline_資訊統合思念體', name='資訊統合思念體',
        meta=[1, 2, 3],
        summary=[(4, '描述：')],
        levels=[dict(rng=(5, 40))],
        prose=[dict(title='信息量', hdr=40, items=R_(41, 46))],
        skills=[dict(hdr=46, start=47, end=78, level='D', names=['資訊記錄', '資訊抹除', '資訊覆蓋']),
                dict(hdr=78, start=79, end=132, level='C', names=['思念體', '信息進化', '資訊擴充', '對象調整']),
                dict(hdr=132, start=133, end=192, level='B', names=['資訊行者', '資訊掩蓋', '資訊糾纏傳輸', '現實編譯', '虛過程']),
                dict(hdr=192, start=193, end=269, level='A', names=['資訊領域', '資訊統合思念體', '資訊凍結', '修改現實', '世界重置'], level_overrides={'世界重置': 'S'})])

    add(rel='非人類/魔幻本質/其他生物/上古之血', id='bloodline_上古之血', name='上古之血',
        meta=[1, 2],
        summary=[],
        prose=[dict(title='背景', items=R_(3, 16)),
               dict(title='特殊', items=[(16, '特殊：')]),
               dict(title='唯一', items=[(17, '唯一：')])],
        levels=[dict(rng=(18, 50), traits_override={
            'S': ['飄渺不定（雙特性）', '先發制人', '單屬性上限突破']},
            extra_features={'S': ['無所遁形']})],
        skills=[dict(hdr=50, start=51, end=68, level='D', names=['相位移動', '先發制人']),
                dict(hdr=68, start=69, end=92, level='C', names=['閃擊', '瞬斬', '極速回避']),
                dict(hdr=92, start=93, end=111, level='B', names=['閃電穿刺', '斬']),
                dict(hdr=111, start=112, end=127, level='A', names=['能量暴走'])])

    add(rel='非人類/魔幻本質/其他生物/人偶', id='bloodline_人偶', name='人偶',
        meta=[1, 2],
        summary=[],
        levels=[dict(rng=(3, 46))])

    add(rel='非人類/魔幻本質/其他生物/冥靈', id='bloodline_冥靈', name='冥靈',
        meta=[1, 2],
        summary=[],
        prose=[dict(title='背景', items=R_(3, 6)),
               dict(title='熵池', hdr=31, items=R_(32, 39))],
        levels=[dict(rng=(6, 31))],
        skills=[dict(hdr=39, start=40, end=58, level='D', names=['靈壓', '陰影天幕']),
                dict(hdr=58, start=59, end=84, level='C', names=['死亡喪鐘', '縛靈', '浮靈']),
                dict(hdr=84, start=85, end=140, level='B', names=['駭人外貌', '噩夢尖叫', '浮文咒刻', '魂之附體', '附體之魂'])])

    add(rel='非人類/魔幻本質/其他生物/告死鴉', id='bloodline_告死鴉', name='告死鴉',
        meta=[1, 2],
        summary=[(3, '總描述：')] + R_(4, 10),
        prose=[dict(title='S級', items=[(92, 'S級：'), (93, None)]),
               dict(title='負能量池', hdr=130, items=R_(131, 136))],
        levels=[dict(rng=(10, 92)),
                dict(rng=(94, 130), branch_map={'S級：教皇': '教皇', 'S級：告死天使': '告死天使'}, traits_override={'S級：告死天使': ['死亡天使（雙特性）', '吹響末日之號角（雙特性）']})],
        skills=[dict(hdr=136, start=137, end=183, level='D',
                     names=['卡拉爾斬劍', '注銀十字架', '悼亡者牧師袍', '銀白聖水', '負能量衝擊'],
                     equipment=['卡拉爾斬劍', '注銀十字架', '悼亡者牧師袍', '銀白聖水']),
                dict(hdr=183, start=184, end=246, level='C',
                     names=['疲乏之觸', '無傷詠唱', '霜覆禱言', '沉默禱言', '天使聖歌']),
                dict(hdr=246, start=247, end=348, level='B',
                     names=['水銀之血I', '水銀轉化II', '水銀洗禮III', '水銀軀體IV', '不滅之體V',
                            '灰燼新星', '內臟凍結', '葬禮詠唱', '洗禮詠唱', '絕望禱言', '衰亡詠唱']),
                dict(hdr=348, start=349, end=362, level='A', names=['起源覺醒：流動', '起源：穩固'])])

    add(rel='非人類/魔幻本質/其他生物/夜行神龍', id='bloodline_夜行神龍', name='夜行神龍',
        meta=[1, 2],
        summary=[],
        levels=[dict(rng=(3, 30))])

    add(rel='非人類/魔幻本質/其他生物/巨龍', id='bloodline_巨龍', name='巨龍',
        meta=[1, 2],
        summary=[(3, '描述：')],
        levels=[dict(rng=(4, 47))])

    add(rel='非人類/魔幻本質/其他生物/幽靈_精怪', id='bloodline_幽靈_精怪', name='幽靈_精怪',
        meta=[1, 2],
        summary=[(3, '描述：')] + R_(4, 6),
        prose=[dict(title='注意事項', items=[(6, '注意事項：'), (7, None)]),
               dict(title='精氣', hdr=54, items=R_(55, 63)),
               dict(title='守護執念-五色聖龍/復仇執念-大口繩', items=R_(316, 319))],
        levels=[dict(rng=(8, 54))],
        skills=[dict(hdr=63, start=64, end=193, level='D',
                     names=['冷顫思念', '怒火思念', '雄嚎思念', '遊魂尖鳴', '遊魂攫奪', '飛掠擾神',
                            '鬼霧傳令', '提燈女神', '幻靈本影', '花叢幻靈', '鬼刃幻靈'],
                     equipment=['提燈女神']),
                dict(hdr=193, start=194, end=244, level='C',
                     names=['霧中靈', '幽靈披風', '百戰幻靈', '永火幻靈'],
                     equipment=['幽靈披風'], nested=['百戰靈鎧']),
                dict(hdr=244, start=245, end=262, level='B', names=['重塑形體', '菁華異變']),
                dict(hdr=262, start=263, end=314, level='A',
                     names=['冥界渡橋', '來生', '盛歡幻靈', '巧辭幻靈']),
                dict(hdr=314, start=319, end=406, level='S',
                     names=['輝龍陽星（Yosei，the morning star）', '玄龍黑瘴（KoKusho，the Evening Star）',
                            '赤龍流星（Ryusei,the Falling Star）', '碧龍珠眼（Jugan,the Rising star）',
                            '蒼龍京河', '復仇主教大口繩（O-Kagachi，Vengeful Kami）', '無暇靈魂'])])

    add(rel='非人類/魔幻本質/其他生物/律者血統/擬似第四律者，毒之律者',
        id='bloodline_擬似第四律者_毒之律者', name='擬似第四律者，毒之律者',
        essence_default='魔幻本質', meta=[1], summary=[],
        levels=[dict(rng=(2, 12), force_level=('B', 'B級'),
                     doubt='原文無等級標題、無本質；依律者系列體例與總綱（最大到B級）定 B級，本質依目錄。')])

    add(rel='非人類/魔幻本質/其他生物/律者血統/第一律者，理之律者',
        id='bloodline_第一律者_理之律者', name='第一律者，理之律者',
        essence_default='魔幻本質', meta=[1], summary=[],
        levels=[dict(rng=(2, 26))],
        skills=[dict(hdr=26, start=27, end=38, level='B', names=['僞相'])])

    add(rel='非人類/魔幻本質/其他生物/律者血統/第七律者，炎之律者',
        id='bloodline_第七律者_炎之律者', name='第七律者，炎之律者',
        essence_default='魔幻本質', meta=[1], summary=[],
        levels=[dict(rng=(2, 19))])

    add(rel='非人類/魔幻本質/其他生物/律者血統/第三律者，雷之律者',
        id='bloodline_第三律者_雷之律者', name='第三律者，雷之律者',
        essence_default='魔幻本質', meta=[1], summary=[],
        levels=[dict(rng=(2, 19))],
        skills=[dict(hdr=19, start=20, end=42, level='B', names=['強電磁脈衝', '電能汲取'])])

    add(rel='非人類/魔幻本質/其他生物/律者血統/第二律者，空之律者',
        id='bloodline_第二律者_空之律者', name='第二律者，空之律者',
        essence_default='魔幻本質', meta=[1], summary=[],
        levels=[dict(rng=(2, 17))],
        skills=[dict(hdr=17, start=18, end=45, level='B', names=['虛數彎曲', '虛數扭曲', '虛數躍遷']),
                dict(hdr=45, start=46, end=68, level='A', names=['虛數能量', '虛數'])])

    add(rel='非人類/魔幻本質/其他生物/律者血統/第六律者，死之律者',
        id='bloodline_第六律者_死之律者', name='第六律者，死之律者',
        essence_default='魔幻本質', meta=[1], summary=[],
        levels=[dict(rng=(2, 25))])

    add(rel='非人類/魔幻本質/其他生物/律者血統/第四律者，風之律者',
        id='bloodline_第四律者_風之律者', name='第四律者，風之律者',
        essence_default='魔幻本質', meta=[1], summary=[],
        levels=[dict(rng=(2, 16), traits_override={
            'A': ['風啊，伴我左右（提升）（三特性）', '風兒，悄無聲息']})],
        skills=[dict(hdr=16, start=17, end=60, level='B',
                     names=['理想流體', '理想流體環', '奧義・龍捲'], nested=['理想流體'])])

    add(rel='非人類/魔幻本質/其他生物/律者血統/總綱', id='bloodline_律者血統_總綱', name='律者血統（總綱）',
        essence_default='魔幻本質', meta=[1, 2, 3], summary=[(4, '描述：')] + R_(5, 12),
        levels=[dict(rng=(12, 56))],
        prose=[dict(title='崩壞能', hdr=56, items=R_(57, 72))])
    return S


def build_one(sp):
    B, N, crlf = load(sp['rel'])
    consumed = set(sp.get('meta', []))
    for idx, _ in sp.get('summary', []):
        consumed.add(idx)
    summary = join_text(B, sp.get('summary', []))
    # essence
    if sp.get('essence_default') is not None:
        essence = sp.get('essence_default')
    else:
        found = [strip(B, i, '本質：') for i in sp.get('meta', []) if B[i].startswith('本質：')]
        assert len(found) == 1, (sp['id'], found)
        essence = found[0]
    all_rows, all_feats, lvl_reports = [], [], []
    for lv in sp.get('levels', []):
        a, b = lv['rng']
        rows, feats, rep = parse_levels(B, a, b, branch_map=lv.get('branch_map'),
                                        traits_override=lv.get('traits_override'),
                                        force_level=lv.get('force_level'),
                                        extra_feature_names=lv.get('extra_features'))
        all_rows += rows
        all_feats += feats
        lvl_reports += rep
        consumed.update(range(a, b))
    skill_items = []
    for sk in sp.get('skills', []):
        items = parse_skills(B, sk['hdr'], sk['start'], sk['end'], sk['level'], sk['names'],
                             nested=set(sk.get('nested', ())), equipment=set(sk.get('equipment', ())),
                             level_overrides=sk.get('level_overrides'))
        skill_items += items
        consumed.update(range(sk['hdr'], sk['end']))
    prose_secs = []
    for pr in sp.get('prose', []):
        text = join_text(B, pr['items'])
        assert text
        prose_secs.append({'kind': 'prose', 'title': pr['title'], 'text': text})
        for idx, _ in pr['items']:
            consumed.add(idx)
        if pr.get('hdr') is not None:
            consumed.add(pr['hdr'])
    uncovered = [i for i in range(1, N + 1) if i not in consumed]
    assert not uncovered, (sp['id'], 'uncovered blocks', uncovered, [B[i][:30] for i in uncovered])

    sections = []
    if all_rows:
        sections.append({'kind': 'levels', 'title': '主體等級', 'rows': all_rows})
    if all_feats:
        sections.append({'kind': 'features', 'title': '特性詳述', 'items': all_feats})
    if skill_items:
        sections.append({'kind': 'skills', 'title': '技能樹', 'items': skill_items})
    sections += prose_secs
    assert sections

    data = {
        'schema': 'uhtrpg-resource/1',
        'id': sp['id'],
        'type': '血統',
        'name': sp['name'],
        'source': SRC + sp['rel'],
        'essence': essence,
        'prerequisite': None,
        'oncePrice': None,
        'summary': summary,
        'sections': sections,
        'notes': [],
    }
    return data, {'N': N, 'crlf': crlf, 'uncovered': uncovered, 'levels': all_rows,
                  'features': all_feats, 'skills': skill_items, 'prose': prose_secs,
                  'lvl_reports': lvl_reports, 'sp': sp}


# ---------------------------------------------------------------- checks
BAD_RE = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄')


def iter_strings(data):
    yield 'summary', data['summary']
    for sec in data['sections']:
        k = sec['kind']
        if k == 'levels':
            for r in sec['rows']:
                yield 'levels.label', r['label']
                for key in ('price', 'pool', 'special', 'text', 'attributes', 'note'):
                    if r.get(key):
                        yield 'levels.' + key, r[key]
                for t in r['trees']:
                    yield 'levels.trees', t
                for t in r['traits']:
                    yield 'levels.trait', t['rank']
                    if t['name'] != '無':
                        yield 'levels.trait', t['name']
        elif k == 'features':
            for it in sec['items']:
                for key in ('name', 'text'):
                    yield 'feature.' + key, it[key]
                yield 'feature.rank', it['rank']
        elif k == 'skills':
            for it in sec['items']:
                for key in ('name', 'price', 'action', 'cost', 'dc', 'range', 'area', 'target',
                            'duration', 'text', 'effect', 'note', 'prerequisite', 'produces',
                            'power', 'profession', 'components'):
                    if it.get(key):
                        yield 'skill.' + key, it[key]
        elif k == 'prose':
            yield 'prose.title', sec['title']
            yield 'prose.text', sec['text']


SYNTH_TITLES = {'主體等級', '特性詳述', '技能樹', '背景', 'S級', '唯一'}


def check_output(data, stat, B):
    errs, warn = [], []
    # traits <-> features (same level+name), orphan both ways
    trait_keys = []
    for r in stat['levels']:
        for t in r['traits']:
            trait_keys.append((r['level'], t['name']))
    feat_keys = [(f['level'], f['name']) for f in stat['features']]
    miss_feat = [k for k in trait_keys if k not in set(feat_keys)]
    extra_feat = [k for k in feat_keys if k not in set(trait_keys)]
    dup_t = [k for k in set(trait_keys) if trait_keys.count(k) > 1]
    dup_f = [k for k in set(feat_keys) if feat_keys.count(k) > 1]
    if miss_feat:
        errs.append('trait without feature: %s' % miss_feat)
    if extra_feat:
        warn.append('feature without trait: %s' % extra_feat)
    if dup_t:
        errs.append('duplicate trait keys: %s' % dup_t)
    if dup_f:
        warn.append('duplicate feature keys: %s' % dup_f)
    # rank consistent
    for r in stat['levels']:
        for t in r['traits']:
            fs = [f for f in stat['features'] if f['level'] == r['level'] and f['name'] == t['name']]
            if fs and fs[0]['rank'] != t['rank']:
                errs.append('rank mismatch %s/%s: %s vs %s' % (r['level'], t['name'], t['rank'], fs[0]['rank']))
    # regex & hygiene
    for where, s in iter_strings(data):
        if BAD_RE.search(s):
            errs.append('bad regex in %s: %s' % (where, BAD_RE.search(s).group(0)))
        if 'ref' in s and where.startswith('skill'):
            pass
    for sec in data['sections']:
        for it in sec.get('items', []) + sec.get('rows', []):
            if 'ref' in it:
                errs.append('ref key present')
    if data['notes'] != []:
        errs.append('notes not empty')
    # fidelity: every paragraph is a substring of a normalized original block
    norm_blocks = [norm_ws(x) for x in B[1:]]
    synthetic_ok = SYNTH_TITLES | {'無', '特殊', 'D', 'C', 'B', 'A', 'S',
                                   'B級', '教皇', '告死天使'}
    bad_sub = []
    for where, s in iter_strings(data):
        if where in ('prose.title', 'levels.label') and (s in synthetic_ok or s in SYNTH_TITLES):
            continue
        for para in s.split('\n\n'):
            para = norm_ws(para)
            if not para:
                continue
            if para in synthetic_ok:
                continue
            if any(para in nb for nb in norm_blocks):
                continue
            bad_sub.append((where, para[:50]))
    if bad_sub:
        errs.append('non-original text: %s' % bad_sub[:8])
    return errs, warn


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    stats = []
    all_errs = 0
    for sp in specs():
        data, stat = build_one(sp)
        B, N, _ = load(sp['rel'])
        errs, warn = check_output(data, stat, B)
        path = os.path.join(OUT_DIR, sp['id'] + '.json')
        with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write('\n')
        n_lv = len(stat['levels']); n_ft = len(stat['features']); n_sk = len(stat['skills'])
        n_pr = len(stat['prose'])
        print('%s  blocks=%d levels=%d features=%d skills=%d prose=%d summary=%d crlf=%s' % (
            sp['id'], N, n_lv, n_ft, n_sk, n_pr, len(data['summary']), stat['crlf']))
        for rep in stat['lvl_reports']:
            if rep['renames']:
                print('   rename %s: %s' % (rep['label'], rep['renames']))
            if rep['synth']:
                print('   synth  %s: %s' % (rep['label'], [(x[0], x[2][:24]) for x in rep['synth']]))
            if rep['extras']:
                print('   extra  %s: %s' % (rep['label'], rep['extras']))
        for w in warn:
            print('   WARN', w)
        for e in errs:
            print('   ERROR', e)
        all_errs += len(errs)
        stat['errs'] = errs
        stat['warn'] = warn
        stat['data'] = data
        stats.append(stat)
    if all_errs:
        print('TOTAL ERRORS', all_errs)
        sys.exit(1)
    print('ALL 17 OK (errors 0)')
    return stats


if __name__ == '__main__':
    main()
