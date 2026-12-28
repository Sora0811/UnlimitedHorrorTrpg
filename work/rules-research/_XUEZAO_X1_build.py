# -*- coding: utf-8 -*-
"""血統 X1（一次性血統，23 檔）建檔腳本。

玩家文字一律取自原文 blocks（build.rule_digest.parse_blocks），只去欄位前綴；
不改字、不摘要、不補規則。無 REG，故不寫 ref。腳本同時輸出 orphan/regex 摘要。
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

SRC = '資源/血統/一次性血統/'
OUT_DIR = os.path.join(ROOT, 'data', 'bloodline')
LEVEL = '一次性'
LABEL = '一次性血統'

NAMES = [
    '二觭人變化', '亞維', '使徒系列', '光影血脈——帝皇俠', '厄蘭', '原力敏感者',
    '古代安其爾人血統', '夜魔俠', '大熊貓', '天賦英豪', '岩石巨人', '巨魔血統',
    '惡作劇的三妖精', '惡靈騎士', '斯克萊亞變化', '死神', '火霧戰士', '綠巨人',
    '蜘蛛俠', '超人', '門之守護者血脈', '隱形人', '鳶女變化',
]


def clean(t):
    return re.sub(r'[ \t\u3000]*[\r\n]+[ \t\u3000]*', ' ', t).strip()


def blocks(name):
    return [clean(t) for _, _, t in R.parse_blocks(SRC + name)]


def B(bs, n):
    return bs[n - 1]


def strip_prefix(text, label):
    m = re.match(r'^\s*' + re.escape(label) + r'\s*[：:]\s*', text)
    assert m, (label, text[:80])
    return text[m.end():]


def strip_any(text, labels):
    for label in labels:
        m = re.match(r'^\s*' + re.escape(label) + r'\s*[：:]\s*', text)
        if m:
            return text[m.end():]
    return text


def split_block(text, label):
    m = re.search(r'\s*' + re.escape(label) + r'\s*[：:]\s*', text)
    assert m, (label, text[:100])
    return text[:m.start()].rstrip(), text[m.end():]


def parse_traits(raw):
    raw = raw.strip()
    if not raw:
        return []
    if re.search(r'[，,、；;]', raw):
        parts = re.split(r'[，,、；;]\s*', raw)
    else:
        parts = re.split(r'\s+', raw)
    out = []
    for part in parts:
        part = re.sub(r'[。；;，,、.]+$', '', part.strip()).strip()
        if not part:
            continue
        m = re.match(r'^(.+?)\s*[（(]([^（）()]+)[）)]$', part)
        if m:
            out.append({'name': m.group(1).strip(), 'rank': m.group(2).strip()})
        else:
            out.append({'name': part, 'rank': '無'})
    return out


def traits_from(bs, n):
    return parse_traits(strip_prefix(B(bs, n), '特性'))


def rank_of(traits, name):
    for t in traits:
        if t['name'] == name:
            return t['rank']
    raise KeyError(name)


def join_blocks(bs, a, b, first_label=None):
    parts = []
    for i in range(a, b + 1):
        s = B(bs, i)
        if i == a and first_label:
            s = strip_any(s, [first_label])
        parts.append(s)
    return '\n\n'.join(x for x in parts if x)


def make_feature(bs, name, level, rank, ranges=None, branch=None, text_override=None,
                 strip_each=False):
    if text_override is not None:
        text = text_override
    else:
        parts = []
        for a, b in ranges:
            for i in range(a, b + 1):
                s = B(bs, i)
                if i == a or strip_each:
                    s = strip_any(s, [name])
                parts.append(s)
        text = '\n\n'.join(x for x in parts if x)
    d = {'name': name, 'level': level, 'rank': rank, 'text': text}
    if branch:
        d['branch'] = branch
    return d


def make_row(level, label, price, attributes=None, pool=None, trees=None, traits=None,
             special=None, text=None, branch=None):
    d = {
        'level': level,
        'label': label,
        'price': price,
        'pool': None if pool in (None, '無') else pool,
        'trees': [] if trees in (None, '無') else list(trees),
        'traits': traits or [],
        'special': special,
        'text': text,
    }
    if attributes is not None:
        d['attributes'] = attributes
    if branch:
        d['branch'] = branch
    return d


def sections(levels_rows=None, features=None, skills=None, attachments=None, prose=None):
    out = []
    if levels_rows:
        out.append({'kind': 'levels', 'title': '主體等級', 'rows': levels_rows})
    if features:
        out.append({'kind': 'features', 'title': '特性詳述', 'items': features})
    if skills:
        for sec in skills:
            out.append(sec)
    if attachments:
        for sec in attachments:
            out.append(sec)
    if prose:
        for sec in prose:
            out.append(sec)
    return out


def doc(name, essence, prerequisite, once_price, summary, secs):
    return {
        'schema': 'uhtrpg-resource/1',
        'id': 'bloodline_' + name,
        'type': '血統',
        'name': name,
        'source': SRC + name,
        'essence': essence,
        'prerequisite': prerequisite,
        'oncePrice': once_price,
        'summary': summary,
        'sections': secs,
        'notes': [],
    }


def psec(title, text):
    return {'kind': 'prose', 'title': title, 'text': text}


def attachment_items(bs, ranges, relations=None):
    out = []
    for idx, (a, b) in enumerate(ranges):
        name = B(bs, a).strip()
        rel = None
        if relations and idx < len(relations) and relations[idx]:
            rel = relations[idx]
        else:
            for i in range(a + 1, b + 1):
                s = B(bs, i)
                m = re.match(r'^分類\s*[：:]\s*(.+)$', s)
                if m:
                    rel = m.group(1).strip()
                    break
        assert rel, (name, 'no relation')
        text = '\n\n'.join(B(bs, i) for i in range(a + 1, b + 1))
        out.append({'name': name, 'relation': rel, 'text': text})
    return out


def infer_level(price):
    if not price:
        return None
    m = re.match(r'^(SSS|AA|[DCBAS])\+', price.strip())
    return m.group(1) if m else None


SKILL_META = {'前提', '價格', '動作', '能耗', '射程', '目標', '範圍', '持續',
              '描述', '效果', '增幅', '意志DC', '使用時間'}


def parse_skill_items(bs, starts, end, branch=None, unlabeled_after_desc_to_effect=False,
                      end_overrides=None):
    out = []
    end_overrides = end_overrides or {}
    for pos, start in enumerate(starts):
        last = end_overrides.get(start, starts[pos + 1] - 1 if pos + 1 < len(starts) else end)
        name = re.sub(r'[：:]\s*$', '', B(bs, start)).strip()
        fields = {}
        text_parts = []
        effect_parts = []
        saw_desc = False
        saw_effect = False
        for i in range(start + 1, last + 1):
            s = B(bs, i)
            m = re.match(r'^(意志\s*DC|使用時間|前提|價格|動作|能耗|射程|目標|範圍|持續|描述|效果|增幅)\s*[：:]\s*', s)
            if m:
                lab = re.sub(r'\s+', '', m.group(1))
                body = s[m.end():]
                if lab == '價格':
                    fields['price'] = body
                elif lab == '動作':
                    fields['action'] = body
                elif lab == '使用時間':
                    fields['action'] = body
                elif lab == '能耗':
                    fields['cost'] = body
                elif lab == '射程':
                    fields['range'] = body
                elif lab == '目標':
                    fields['target'] = body
                elif lab == '範圍':
                    fields['area'] = body
                elif lab == '持續':
                    fields['duration'] = body
                elif lab == '前提':
                    fields['prerequisite'] = body
                elif lab == '意志DC':
                    fields['dc'] = body
                elif lab == '描述':
                    text_parts.append(body)
                    saw_desc = True
                elif lab == '效果':
                    effect_parts.append(body)
                    saw_effect = True
                elif lab == '增幅':
                    effect_parts.append(s)
            else:
                if effect_parts:
                    effect_parts.append(s)
                elif saw_desc:
                    if unlabeled_after_desc_to_effect:
                        effect_parts.append(s)
                        saw_effect = True
                    else:
                        text_parts.append(s)
                else:
                    effect_parts.append(s)
                    saw_effect = True
        price = fields.get('price')
        text = '\n\n'.join(x for x in text_parts if x) or None
        effect = '\n\n'.join(x for x in effect_parts if x) or None
        item = {
            'name': name,
            'level': infer_level(price),
            'price': price,
            'branch': branch,
            'prerequisite': fields.get('prerequisite'),
            'action': fields.get('action'),
            'cost': fields.get('cost'),
            'dc': fields.get('dc'),
            'range': fields.get('range'),
            'area': fields.get('area'),
            'target': fields.get('target'),
            'duration': fields.get('duration'),
            'text': text,
            'effect': effect,
            'note': None,
        }
        out.append(item)
    return out


def skill_sec(title, items, group_by='branch'):
    return {'kind': 'skills', 'title': title, 'group_by': group_by, 'items': items}


def build_erlong():
    name = '二觭人變化'
    bs = blocks(name)
    traits = traits_from(bs, 6)
    special = strip_prefix(B(bs, 7), '特殊') + '\n\n' + strip_prefix(B(bs, 27), '特殊')
    feats = make_features_with_ranks(bs, traits, [('觸手', [(9, 26)])])
    return doc(name, strip_prefix(B(bs, 2), '本質'), strip_prefix(B(bs, 3), '前提'),
               strip_prefix(B(bs, 4), '價格'), strip_prefix(B(bs, 8), '描述'),
               sections([make_row(LEVEL, LABEL, strip_prefix(B(bs, 4), '價格'),
                                  strip_prefix(B(bs, 5), '屬性'), None, [], traits, special)],
                        feats))


def make_features_with_ranks(bs, traits, specs):
    out = []
    for spec in specs:
        if len(spec) == 2:
            nm, ranges = spec
            kw = {}
        else:
            nm, ranges, kw = spec
        rank = rank_of(traits, nm) if not kw.get('rank') else kw['rank']
        out.append(make_feature(bs, nm, LEVEL, rank, ranges, **{k: v for k, v in kw.items() if k != 'rank'}))
    return out


def build_yawei():
    name = '亞維'
    bs = blocks(name)
    traits = traits_from(bs, 5)
    feats = make_features_with_ranks(bs, traits, [
        ('空識知覺', [(8, 9)]), ('亞維正義', [(10, 10)]), ('低重力體質', [(11, 11)]),
    ])
    atts = attachment_items(bs, [(17, 23), (24, 31), (32, 39), (40, 47)])
    return doc(name, strip_prefix(B(bs, 2), '本質'), None,
               strip_prefix(B(bs, 3), '價格'), strip_prefix(B(bs, 7), '描述'),
               sections([make_row(LEVEL, LABEL, strip_prefix(B(bs, 3), '價格'),
                                  strip_prefix(B(bs, 4), '屬性'), None, [], traits,
                                  strip_prefix(B(bs, 6), '特殊'))],
                        feats,
                        attachments=[{'kind': 'attachments', 'title': '亞維族物品', 'items': atts}],
                        prose=[psec('亞維族物品', '\n\n'.join(B(bs, i) for i in range(13, 17)))]))


def build_elan():
    name = '厄蘭'
    bs = blocks(name)
    traits = traits_from(bs, 10)
    feats = make_features_with_ranks(bs, traits, [
        ('無限制的生命跨度', [(12, 12)]), ('天生異能', [(13, 14)]), ('抗力', [(15, 15)]),
    ])
    feats.append(make_feature(bs, '減傷', LEVEL, '無', [(16, 16)]))
    return doc(name, strip_prefix(B(bs, 2), '本質'), None,
               strip_prefix(B(bs, 3), '價格'), join_blocks(bs, 4, 6, '總描述'),
               sections([make_row(LEVEL, LABEL, strip_prefix(B(bs, 3), '價格'),
                                  strip_prefix(B(bs, 7), '屬性'),
                                  strip_prefix(B(bs, 8), '能量池'),
                                  [strip_prefix(B(bs, 9), '技能樹')]
                                  if strip_prefix(B(bs, 9), '技能樹') != '無' else [],
                                  traits, strip_prefix(B(bs, 11), '特殊'))],
                        feats))


def build_yuanli():
    name = '原力敏感者'
    bs = blocks(name)
    traits = traits_from(bs, 7)
    special = strip_prefix(B(bs, 8), '特殊') + '\n\n' + strip_prefix(B(bs, 12), '特殊')
    feats = make_features_with_ranks(bs, traits, [
        ('原力親和', [(9, 9)]), ('原力知覺', [(10, 10)]), ('原力指引', [(11, 11)]),
    ])
    return doc(name, strip_prefix(B(bs, 2), '本質'), None,
               strip_prefix(B(bs, 3), '價格'), '',
               sections([make_row(LEVEL, LABEL, strip_prefix(B(bs, 3), '價格'),
                                  strip_prefix(B(bs, 4), '屬性'),
                                  strip_prefix(B(bs, 5), '能量池'), [], traits, special)],
                        feats))


def build_anqier():
    name = '古代安其爾人血統'
    bs = blocks(name)
    traits = traits_from(bs, 6)
    feats = make_features_with_ranks(bs, traits, [
        ('完美基因', [(9, 10)]), ('靈力之軀', [(11, 14)]),
    ])
    skills = parse_skill_items(bs, [17, 25, 33, 40, 47], 54,
                               branch='安其爾人專有技能樹',
                               unlabeled_after_desc_to_effect=True)
    return doc(name, strip_prefix(B(bs, 2), '本質'), None,
               strip_prefix(B(bs, 3), '價格'), strip_prefix(B(bs, 8), '描述'),
               sections([make_row(LEVEL, LABEL, strip_prefix(B(bs, 3), '價格'),
                                  strip_prefix(B(bs, 4), '屬性'), None,
                                  [strip_prefix(B(bs, 5), '技能樹')], traits,
                                  strip_prefix(B(bs, 7), '特殊'))],
                        feats,
                        skills=[skill_sec('安其爾人專有技能樹', skills)],
                        prose=[psec('四型靈力掌控', strip_prefix(B(bs, 16), '四型靈力掌控'))]))


def build_yemoxia():
    name = '夜魔俠'
    bs = blocks(name)
    traits = traits_from(bs, 5)
    special = strip_prefix(B(bs, 6), '特殊') + '\n\n' + strip_prefix(B(bs, 11), '特殊')
    feats = make_features_with_ranks(bs, traits, [
        ('盲感提升', [(7, 7)]), ('棍術精通', [(8, 8)]), ('天主的惡魔', [(9, 10)]),
    ])
    return doc(name, strip_prefix(B(bs, 2), '本質'), None,
               strip_prefix(B(bs, 3), '價格'), '',
               sections([make_row(LEVEL, LABEL, strip_prefix(B(bs, 3), '價格'),
                                  strip_prefix(B(bs, 4), '屬性'), None, [], traits, special)],
                        feats))


def build_xiongmao():
    name = '大熊貓'
    bs = blocks(name)
    traits = traits_from(bs, 6)
    feats = make_features_with_ranks(bs, traits, [
        ('大熊貓', [(9, 9)]), ('萌貨', [(10, 11)]), ('熊人族無所畏懼！', [(12, 12)]),
        ('熊掌', [(13, 15)]),
    ])
    return doc(name, strip_prefix(B(bs, 2), '本質'), None,
               strip_prefix(B(bs, 3), '價格'), strip_prefix(B(bs, 8), '描述'),
               sections([make_row(LEVEL, LABEL, strip_prefix(B(bs, 3), '價格'),
                                  strip_prefix(B(bs, 4), '屬性'), None, [], traits,
                                  strip_prefix(B(bs, 7), '特殊'))],
                        feats))


def build_tianfu():
    name = '天賦英豪'
    bs = blocks(name)
    traits = traits_from(bs, 5)
    special = strip_prefix(B(bs, 6), '特殊') + '\n\n' + strip_prefix(B(bs, 11), '特殊')
    feats = make_features_with_ranks(bs, traits, [
        ('蠻勇', [(8, 8)]), ('粗放', [(9, 9)]), ('飛毛腿', [(10, 10)]),
    ])
    return doc(name, strip_prefix(B(bs, 2), '本質'), None,
               strip_prefix(B(bs, 3), '價格'), strip_prefix(B(bs, 7), '描述'),
               sections([make_row(LEVEL, LABEL, strip_prefix(B(bs, 3), '價格'),
                                  strip_prefix(B(bs, 4), '屬性'), None, [], traits, special)],
                        feats))


def build_yanshi():
    name = '岩石巨人'
    bs = blocks(name)
    traits = traits_from(bs, 5)
    feats = make_features_with_ranks(bs, traits, [
        ('岩石外表', [(9, 9)]), ('岩石化身', [(10, 10)]), ('行走的大地', [(11, 11)]),
    ])
    return doc(name, strip_prefix(B(bs, 2), '本質'), None,
               strip_prefix(B(bs, 3), '價格'), strip_prefix(B(bs, 8), '描述'),
               sections([make_row(LEVEL, LABEL, strip_prefix(B(bs, 3), '價格'),
                                  strip_prefix(B(bs, 4), '屬性'), None, [], traits,
                                  strip_prefix(B(bs, 7), '特殊'))],
                        feats))


def build_jumo():
    name = '巨魔血統'
    bs = blocks(name)
    traits = traits_from(bs, 5)
    feats = make_features_with_ranks(bs, traits, [
        ('泥漿皮膚', [(7, 7)]), ('斷肢再生', [(8, 8)]), ('火酸易傷', [(9, 9)]),
        ('天生銳爪', [(10, 10)]), ('巨魔感官', [(11, 11)]),
    ])
    return doc(name, strip_prefix(B(bs, 2), '本質'), None,
               strip_prefix(B(bs, 3), '價格'), '',
               sections([make_row(LEVEL, LABEL, strip_prefix(B(bs, 3), '價格'),
                                  strip_prefix(B(bs, 4), '屬性'), None, [], traits,
                                  strip_prefix(B(bs, 6), '特殊'))],
                        feats))


def build_emo():
    name = '惡作劇的三妖精'
    bs = blocks(name)
    rows = []
    feats = []
    variants = [
        ('太陽的妖精', 5, 6, 7, 8, 9, 10, 11, 12, 13, 16, 17,
         [('折射光線程度的能力', [(12, 14)]), ('閃耀的日之光', [(15, 16)]), ('重複強化', [(17, 17)])]),
        ('月之妖精', 18, 19, 20, 21, 22, 23, 24, 25, 26, 29, 30,
         [('消除聲音程度的能力', [(25, 27)]), ('靜謐的月之光', [(28, 29)]), ('重複強化', [(30, 30)])]),
        ('星之妖精', 31, 32, 33, 34, 35, 36, 37, 38, 39, 41, 42,
         [('感應到活動事物程度的能力', [(38, 40)]), ('傾瀉而下的星之光', [(41, 41)]), ('重複強化', [(42, 42)])]),
    ]
    for (branch, hi, ei, pi, ai, po, ti, si, di, fstart, f2, f3, specs) in variants:
        # f2/f3 retained for explicit source-order documentation; feature ranges below are authoritative.
        assert B(bs, hi) == branch
        traits = traits_from(bs, ti)
        rows.append(make_row(LEVEL, LABEL, strip_prefix(B(bs, pi), '價格'),
                             strip_prefix(B(bs, ai), '屬性'),
                             strip_prefix(B(bs, po), '能量池'), [], traits,
                             strip_prefix(B(bs, si), '特殊'), branch=branch))
        for nm, ranges in specs:
            feats.append(make_feature(bs, nm, LEVEL, rank_of(traits, nm), ranges, branch=branch))
    prose = psec('血統：惡作劇的三妖精', '\n\n'.join([B(bs, 2), B(bs, 3), B(bs, 4)]))
    return doc(name, '魔幻本質', None,
               strip_prefix(B(bs, 7), '價格'), '',
               sections(rows, feats, prose=[prose]))


def build_eling():
    name = '惡靈騎士'
    bs = blocks(name)
    traits = traits_from(bs, 5)
    feats = make_features_with_ranks(bs, traits, [
        ('復仇天使', [(7, 7)]), ('地獄騎士', [(8, 13)]), ('煉獄活力', [(14, 14)]),
        ('審判之眼', [(15, 15)]), ('地獄之火', [(16, 18)]),
    ])
    return doc(name, strip_prefix(B(bs, 2), '本質'), None,
               strip_prefix(B(bs, 3), '價格'), '',
               sections([make_row(LEVEL, LABEL, strip_prefix(B(bs, 3), '價格'),
                                  strip_prefix(B(bs, 4), '屬性'), None, [], traits,
                                  strip_prefix(B(bs, 6), '特殊'))],
                        feats))


def build_sikelaiya():
    name = '斯克萊亞變化'
    bs = blocks(name)
    traits = traits_from(bs, 6)
    left, desc = split_block(strip_prefix(B(bs, 7), '特殊'), '描述')
    feats = make_features_with_ranks(bs, traits, [
        ('能量感知', [(8, 8)]), ('資料統合', [(9, 9)]), ('雪貂形態', [(10, 11)]),
    ])
    return doc(name, strip_prefix(B(bs, 2), '本質'), None,
               strip_prefix(B(bs, 3), '價格'), desc,
               sections([make_row(LEVEL, LABEL, strip_prefix(B(bs, 3), '價格'),
                                  strip_prefix(B(bs, 4), '屬性'),
                                  strip_prefix(B(bs, 5), '能量池'), [], traits, left)],
                        feats))


def build_sishen():
    name = '死神'
    bs = blocks(name)
    traits = traits_from(bs, 6)
    feats = [
        make_feature(bs, '靈壓', LEVEL, rank_of(traits, '靈壓'), [(8, 8)]),
        make_feature(bs, '死神武裝', LEVEL, rank_of(traits, '死神武裝'), [(9, 22)]),
        make_feature(bs, '自由屬性分配', LEVEL, rank_of(traits, '自由屬性分配'),
                     text_override=strip_prefix(B(bs, 4), '屬性')),
    ]
    return doc(name, strip_prefix(B(bs, 2), '本質'), None,
               strip_prefix(B(bs, 3), '價格'), '',
               sections([make_row(LEVEL, LABEL, strip_prefix(B(bs, 3), '價格'),
                                  strip_prefix(B(bs, 4), '屬性'),
                                  strip_prefix(B(bs, 5), '能量池'), [], traits,
                                  strip_prefix(B(bs, 7), '特殊'))],
                        feats))


def build_huowu():
    name = '火霧戰士'
    bs = blocks(name)
    traits = traits_from(bs, 5)
    feats = make_features_with_ranks(bs, traits, [
        ('兩界嗣子', [(13, 14)]), ('戰鬥之庭', [(15, 16)]), ('紅世眷屬', [(17, 19)]),
    ])
    return doc(name, strip_prefix(B(bs, 2), '本質'), None,
               strip_prefix(B(bs, 3), '價格'), join_blocks(bs, 7, 12, '描述'),
               sections([make_row(LEVEL, LABEL, strip_prefix(B(bs, 3), '價格'),
                                  strip_prefix(B(bs, 4), '屬性'), None, [], traits,
                                  strip_prefix(B(bs, 6), '特殊'))],
                        feats))


def build_lvjuren():
    name = '綠巨人'
    bs = blocks(name)
    traits = traits_from(bs, 5)
    special = strip_prefix(B(bs, 6), '特殊') + '\n\n' + strip_prefix(B(bs, 13), '特殊')
    feats = make_features_with_ranks(bs, traits, [('變身', [(7, 12)])])
    return doc(name, strip_prefix(B(bs, 2), '本質'), None,
               strip_prefix(B(bs, 3), '價格'), '',
               sections([make_row(LEVEL, LABEL, strip_prefix(B(bs, 3), '價格'),
                                  strip_prefix(B(bs, 4), '屬性'), None, [], traits, special)],
                        feats))


def build_zhizhu():
    name = '蜘蛛俠'
    bs = blocks(name)
    traits = parse_traits(strip_prefix(B(bs, 5), '特性'))
    special = strip_prefix(B(bs, 6), '特殊') + '\n\n' + strip_prefix(B(bs, 14), '特殊')
    feats = make_features_with_ranks(bs, traits, [
        ('蜘蛛敏銳', [(7, 7)]), ('蛛絲運動', [(8, 8)]), ('蛛絲', [(9, 13)]),
    ])
    # 原文特性行作「蛛絲運動」，詳述小標作「蜘蛛運動」；名稱照特性行，去除詳述欄位前綴
    for f in feats:
        if f['name'] == '蛛絲運動':
            f['text'] = strip_prefix(f['text'], '蜘蛛運動')
    return doc(name, strip_prefix(B(bs, 2), '本質'), None,
               strip_prefix(B(bs, 3), '價格'), '',
               sections([make_row(LEVEL, LABEL, strip_prefix(B(bs, 3), '價格'),
                                  strip_prefix(B(bs, 4), '屬性'), None, [], traits, special)],
                        feats))


def build_chaoren():
    name = '超人'
    bs = blocks(name)
    traits = traits_from(bs, 6)
    special = strip_prefix(B(bs, 7), '特殊') + '\n\n' + strip_prefix(B(bs, 16), '特殊')
    feats = []
    for t in traits[:2]:
        feats.append(make_feature(bs, t['name'], LEVEL, t['rank'], text_override=t['name']))
    feats.extend(make_features_with_ranks(bs, traits, [
        ('超級負重', [(9, 9)]), ('超級飛行', [(10, 10)]), ('超級體質', [(11, 11)]),
        ('超級戰鬥', [(12, 14)]), ('氪石', [(15, 15)]),
    ]))
    return doc(name, strip_prefix(B(bs, 2), '本質'), None,
               strip_prefix(B(bs, 3), '價格'), strip_prefix(B(bs, 8), '描述'),
               sections([make_row(LEVEL, LABEL, strip_prefix(B(bs, 3), '價格'),
                                  strip_prefix(B(bs, 4), '屬性'), None, [], traits, special)],
                        feats))


def build_yinxing():
    name = '隱形人'
    bs = blocks(name)
    traits = traits_from(bs, 5)
    special = strip_prefix(B(bs, 6), '特殊') + '\n\n' + strip_prefix(B(bs, 9), '特殊')
    feats = make_features_with_ranks(bs, traits, [('永久隱形', [(8, 8)])])
    return doc(name, strip_prefix(B(bs, 2), '本質'), None,
               strip_prefix(B(bs, 3), '價格'), strip_prefix(B(bs, 7), '描述'),
               sections([make_row(LEVEL, LABEL, strip_prefix(B(bs, 3), '價格'),
                                  strip_prefix(B(bs, 4), '屬性'), None, [], traits, special)],
                        feats))


def build_yuannv():
    name = '鳶女變化'
    bs = blocks(name)
    traits = traits_from(bs, 6)
    feats = make_features_with_ranks(bs, traits, [
        ('半人半鳥', [(10, 11)]), ('迴旋戰法', [(12, 12)]), ('永不爲奴', [(13, 13)]),
    ])
    return doc(name, strip_prefix(B(bs, 3), '本質'), strip_prefix(B(bs, 2), '前提'),
               strip_prefix(B(bs, 4), '價格'), join_blocks(bs, 8, 9, '描述'),
               sections([make_row(LEVEL, LABEL, strip_prefix(B(bs, 4), '價格'),
                                  strip_prefix(B(bs, 5), '屬性'), None, [], traits,
                                  strip_prefix(B(bs, 7), '特殊'))],
                        feats))


def parse_variant_header(bs, h):
    assert re.match(r'^(?:第[一二三四五六七八九十]+使徒|新劇場版第.+使徒)', B(bs, h)), B(bs, h)
    price = strip_prefix(B(bs, h + 1), '價格')
    attributes = strip_prefix(B(bs, h + 2), '屬性')
    traits = parse_traits(strip_prefix(B(bs, h + 3), '特性'))
    trees_raw = strip_prefix(B(bs, h + 4), '技能樹')
    desc = strip_prefix(B(bs, h + 5), '描述')
    special = strip_prefix(B(bs, h + 6), '特殊')
    return B(bs, h), price, attributes, traits, trees_raw, desc, special


def build_shitu():
    name = '使徒系列'
    bs = blocks(name)
    summary = join_blocks(bs, 2, 5, '描述')
    common_at = make_feature(bs, 'AT 力場', LEVEL, '雙特性', [(7, 15)])
    common_s2 = make_feature(bs, 'S2 機關', LEVEL, '無', [(16, 18)])

    # heading index, branch name, unique feature specs (name, ranges, strip_each)
    variants = [
        (19, '第一使徒 Adam 亞當', [
            ('強化 AT 力場', [(26, 26)], False), ('心靈防護', [(27, 27)], False),
            ('光之巨人', [(28, 28)], False)]),
        (33, '第三使徒 Sachiel 水天使', [('使徒之軀', [(40, 52)], False)]),
        (53, '第四使徒 Shamshel 書天使', [('水母體', [(60, 67)], False)]),
        (68, '第五使徒 Ramiel 雷天使', [
            ('S2 機關', [(75, 75)], False), ('鑽頭', [(76, 76), (78, 83)], False),
            ('加粒子炮', [(77, 77), (84, 90)], False)]),
        (91, '第六使徒 Gaghiel 魚天使', [('鯨吞', [(98, 98)], False)]),
        (99, '第七使徒 Israfel 音樂天使', [
            ('雙 S2 機關', [(106, 106)], False), ('粒子炮', [(107, 114)], False),
            ('分體', [(115, 117)], False)]),
        (120, '第八使徒 Sandalphon 胎兒天使', [('快速成長', [(127, 128)], True)]),
        (129, '第九使徒 Matriel 雨天使', [('淚流滿面', [(136, 140)], False)]),
        (141, '第十使徒 Sahaquiel 空天使', [
            ('包裹物質', [(148, 148)], False), ('司空之眼', [(149, 149)], False),
            ('空降飛撲', [(150, 180)], False)]),
        (181, '第十一使徒 Iroul 恐怖天使', [('病毒化', [(188, 190)], False)]),
        (191, '第十二使徒 Leliel 夜天使', [
            ('反轉 AT 力場', [(198, 199)], False), ('狄拉克之海', [(200, 205)], False)]),
        (206, '第十三使徒 Bardiel 霞天使', [
            ('侵蝕', [(213, 216), (219, 219)], False), ('肉體強化', [(217, 217)], False),
            ('微生物集羣', [(218, 218)], False)]),
        (220, '第十四使徒 Zeruel 力天使', [
            ('多重 AT 力場', [(227, 228)], False), ('體內 S2 機關', [(229, 229)], False),
            ('天生裝甲', [(230, 237)], False), ('使徒武裝', [(238, 248)], False)]),
        (249, '第十五使徒 Arael 鳥天使', [
            ('鳥之詩', [(256, 256)], False), ('心靈掃描', [(257, 257)], False)]),
        (260, '第十七使徒 Tabris 自由天使', [('自由意志', [(267, 267)], False)]),
    ]

    rows = []
    feats = [common_at, common_s2]
    for h, expected, fs in variants:
        branch, price, attributes, traits, trees_raw, desc, special = parse_variant_header(bs, h)
        assert branch == expected, (h, branch, expected)
        rows.append(make_row(LEVEL, LABEL, price, attributes, None, [], traits, special,
                             text=desc, branch=branch))
        for nm, ranges, strip_each in fs:
            feat = make_feature(bs, nm, LEVEL, rank_of(traits, nm), ranges,
                                branch=branch, strip_each=strip_each)
            # 原文特性行作「自由意志」，詳述小標作「自由天使」；名稱照特性行，去除詳述欄位前綴
            if nm == '自由意志':
                feat['text'] = strip_prefix(feat['text'], '自由天使')
            feats.append(feat)

    prose = [
        psec('使徒血統', B(bs, 6)),
        psec('第二使徒 Lilith 莉莉斯', B(bs, 30)),
        psec('新劇場版第三使徒', B(bs, 32)),
        psec('新劇場版第七使徒', B(bs, 119)),
        psec('第十六使徒 Almisael 子宮天使', B(bs, 259)),
    ]
    return doc(name, None, None, None, summary,
               sections(rows, feats, prose=prose))


def build_men():
    name = '門之守護者血脈'
    bs = blocks(name)
    traits = parse_traits(strip_prefix(B(bs, 15), '能量池'))
    special = strip_prefix(B(bs, 18), '特殊') + '\n\n' + strip_prefix(B(bs, 12), '特殊')
    feats = make_features_with_ranks(bs, traits, [
        ('門間跳躍', [(19, 19)]), ('複製之門', [(20, 21)]), ('能量池提升', [(22, 22)]),
        ('血脈傳承', [(23, 23)]),
    ])
    skills = parse_skill_items(bs, [32, 41, 50, 60, 70, 79, 89, 100], 109,
                               branch='門之守護者技能樹')
    prose = [
        psec('門之力', '\n\n'.join([
            B(bs, 25), B(bs, 26), B(bs, 27), B(bs, 28), B(bs, 29), B(bs, 30)
        ])),
    ]
    return doc(name, strip_prefix(B(bs, 2), '本質'), None,
               strip_prefix(B(bs, 3), '價格'), join_blocks(bs, 4, 11, '描述'),
               sections([make_row(LEVEL, '門之守護者血統', strip_prefix(B(bs, 3), '價格'),
                                  strip_prefix(B(bs, 14), '屬性'), '門之力',
                                  [strip_prefix(B(bs, 17), '技能樹')], traits, special)],
                        feats,
                        skills=[skill_sec('門之守護者技能樹', skills)],
                        prose=prose))


def build_dihuang():
    name = '光影血脈——帝皇俠'
    bs = blocks(name)
    traits = traits_from(bs, 13)
    special = strip_prefix(B(bs, 14), '特殊')
    feats = make_features_with_ranks(bs, traits, [
        ('鎧甲召喚', [(15, 15)]), ('身體健康', [(16, 16)]), ('意志堅定', [(17, 17)]),
    ])
    # 原文特性行作「鎧甲召喚」，詳述小標作「盔甲召喚」；名稱照特性行，去除詳述欄位前綴
    for f in feats:
        if f['name'] == '鎧甲召喚':
            f['text'] = strip_prefix(f['text'], '盔甲召喚')
    atts = attachment_items(bs, [(18, 30), (31, 40), (41, 50), (51, 64), (65, 76), (77, 91)],
                            ['重甲', '長劍', '輕盾', '機械類輕型載具', '戟', '機械類重型載具'])
    skills = parse_skill_items(bs, [93, 103, 113, 126, 136, 149, 159, 169, 179, 189, 199, 211],
                               229, branch='帝皇俠技能樹', end_overrides={103: 111, 136: 146})
    branches = ['帝皇俠技能樹', '帝皇俠技能樹', '極光聚能術系列', '極光聚能術系列',
                '極光聚能術系列', '五行必殺技系列', '五行必殺技系列', '五行必殺技系列',
                '五行必殺技系列', '五行必殺技系列', '五行必殺技系列', '帝皇俠技能樹']
    for it, br in zip(skills, branches):
        it['branch'] = br
    prose = [
        psec('來源', strip_prefix(B(bs, 3), '來源')),
        psec('說明', B(bs, 5) + '\n\n' + B(bs, 6)),
        psec('五行必殺技系列', B(bs, 148)),
    ]
    return doc(name, strip_prefix(B(bs, 2), '本質'), None,
               strip_prefix(B(bs, 9), '價格'), strip_prefix(B(bs, 4), '描述'),
               sections([make_row(LEVEL, 'D級 五行血脈', strip_prefix(B(bs, 9), '價格'),
                                  strip_prefix(B(bs, 10), '屬性'),
                                  strip_prefix(B(bs, 11), '能量池'),
                                  [strip_prefix(B(bs, 12), '技能樹')], traits, special)],
                        feats,
                        skills=[skill_sec('帝皇俠技能樹', skills)],
                        attachments=[{'kind': 'attachments', 'title': '專屬裝備', 'items': atts}],
                        prose=prose))


BUILDERS = {
    '二觭人變化': build_erlong,
    '亞維': build_yawei,
    '使徒系列': build_shitu,
    '光影血脈——帝皇俠': build_dihuang,
    '厄蘭': build_elan,
    '原力敏感者': build_yuanli,
    '古代安其爾人血統': build_anqier,
    '夜魔俠': build_yemoxia,
    '大熊貓': build_xiongmao,
    '天賦英豪': build_tianfu,
    '岩石巨人': build_yanshi,
    '巨魔血統': build_jumo,
    '惡作劇的三妖精': build_emo,
    '惡靈騎士': build_eling,
    '斯克萊亞變化': build_sikelaiya,
    '死神': build_sishen,
    '火霧戰士': build_huowu,
    '綠巨人': build_lvjuren,
    '蜘蛛俠': build_zhizhu,
    '超人': build_chaoren,
    '門之守護者血脈': build_men,
    '隱形人': build_yinxing,
    '鳶女變化': build_yuannv,
}


def dump(path, data):
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


def all_player_strings(d):
    out = []
    for key in ('name', 'summary'):
        if isinstance(d.get(key), str):
            out.append(d[key])
    for sec in d.get('sections', []):
        kind = sec.get('kind')
        if kind == 'levels':
            for r in sec.get('rows', []):
                for k in ('label', 'price', 'pool', 'attributes', 'special', 'text', 'branch'):
                    if isinstance(r.get(k), str):
                        out.append(r[k])
                out.extend(r.get('trees') or [])
                for t in r.get('traits') or []:
                    out.extend([t.get('name', ''), t.get('rank', '')])
        elif kind == 'features':
            for it in sec.get('items', []):
                for k in ('name', 'text', 'rank', 'branch', 'tree'):
                    if isinstance(it.get(k), str):
                        out.append(it[k])
        elif kind == 'skills':
            for it in sec.get('items', []):
                for k in ('name', 'level', 'price', 'branch', 'prerequisite', 'action',
                          'cost', 'dc', 'range', 'area', 'target', 'duration', 'text',
                          'effect', 'note'):
                    if isinstance(it.get(k), str):
                        out.append(it[k])
        elif kind == 'attachments':
            for it in sec.get('items', []):
                for k in ('name', 'relation', 'text'):
                    if isinstance(it.get(k), str):
                        out.append(it[k])
        elif kind == 'prose':
            for k in ('title', 'text'):
                if isinstance(sec.get(k), str):
                    out.append(sec[k])
        else:
            out.extend([str(v) for v in sec.values() if isinstance(v, str)])
    return out


def audit(data, name):
    text = '\n'.join(all_player_strings(data))
    bad = re.findall(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄', text)
    # trait -> feature (branch-specific first, then branchless common)
    feats = [it for s in data['sections'] if s.get('kind') == 'features' for it in s.get('items', [])]
    fmap = {}
    for f in feats:
        fmap[(f.get('branch'), f.get('level'), f.get('name'))] = f
    orphan = []
    used = set()
    for s in data['sections']:
        if s.get('kind') != 'levels':
            continue
        for r in s.get('rows', []):
            for t in r.get('traits', []):
                f = fmap.get((r.get('branch'), r.get('level'), t['name']))
                if f is None:
                    f = fmap.get((None, r.get('level'), t['name']))
                if f is None:
                    orphan.append(('trait->feature', r.get('level'), r.get('branch'), t['name']))
                else:
                    used.add(id(f))
                    if f.get('rank') != t.get('rank'):
                        orphan.append(('rank', r.get('level'), r.get('branch'), t['name'],
                                       t.get('rank'), f.get('rank')))
    extra = [f.get('name') for f in feats if id(f) not in used]
    return bad, orphan, extra


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for name in NAMES:
        data = BUILDERS[name]()
        path = os.path.join(OUT_DIR, data['id'] + '.json')
        dump(path, data)
        bad, orphan, extra = audit(data, name)
        counts = {}
        for sec in data['sections']:
            k = sec.get('kind')
            if k == 'levels':
                counts['levels'] = counts.get('levels', 0) + len(sec.get('rows', []))
            elif k in ('features', 'skills', 'attachments'):
                counts[k] = counts.get(k, 0) + len(sec.get('items', []))
            elif k == 'prose':
                counts['prose'] = counts.get('prose', 0) + 1
        print('wrote', os.path.basename(path), counts,
              'summary', len(data['summary']),
              'regex', len(bad), 'orphan', len(orphan),
              'extra', extra)


if __name__ == '__main__':
    main()
