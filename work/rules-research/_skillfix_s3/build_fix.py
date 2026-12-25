# -*- coding: utf-8 -*-
"""S3：補回 哈迪倫暗殺術／二天一流／老惡棍／華山劍派／預言之子 技能內文。"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
# build_fix.py 位於 work/rules-research/_skillfix_s3/ → ROOT = rulebook
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R

DATA = os.path.join(ROOT, 'data', 'title')


def clean(s):
    lines = [l.strip() for l in s.replace('\r', '').split('\n')]
    while lines and not lines[0]:
        lines.pop(0)
    while lines and not lines[-1]:
        lines.pop()
    return '\n'.join(lines)


def get_blocks(src):
    blocks = R.parse_blocks(src)
    by = {no: text for no, off, text in blocks}
    return by


def strip_label(text, label):
    m = re.match(r'^' + re.escape(label) + r'\s*[：:]\s*(.*)$', text, re.S)
    if not m:
        raise AssertionError('label %r not found in %r' % (label, text[:40]))
    return m.group(1).strip()


KNOWN = ['價格', '動作', '啓動DC', '射程', '目標', '範圍', '持續', '描述', '效果', '增幅',
         '消耗', '能耗', '特殊', '備註', '前提', '需求', '升級', '等級']
MAPPED = {'動作': 'action', '射程': 'range', '目標': 'target', '範圍': 'area',
          '持續': 'duration', '描述': 'text', '效果': 'effect'}
SKIP = {'價格', '啓動DC', '等級'}


def parse_range(by, a, b):
    fields = {}
    order = []
    cur = None
    for p in range(a, b + 1):
        t = (by.get(p) or '').strip()
        if not t:
            continue
        if p == a:
            continue  # 名稱段
        mk = re.match(r'^([^：:]{1,12})\s*[：:]\s*(.*)$', t, re.S)
        key = mk.group(1).strip() if mk and mk.group(1).strip() in KNOWN else None
        if key:
            cur = key
            fields.setdefault(cur, []).append(mk.group(2).strip())
            order.append(key)
        elif cur:
            fields[cur].append(t)
    return fields, order


def build_item(it, fields, prereq_field=None):
    def j(k, sep='\n'):
        return (sep.join(x for x in fields.get(k, []) if x)).strip() or None

    for k, dst in MAPPED.items():
        if k in fields:
            it[dst] = j(k)
    if '消耗' in fields or '能耗' in fields:
        vals = [x for x in fields.get('消耗', []) + fields.get('能耗', []) if x]
        it['cost'] = '\n'.join(vals) or None
    eff = j('效果') or ''
    if fields.get('增幅'):
        eff = (eff + '\n\n增幅：' + '\n'.join(x for x in fields['增幅'] if x)).strip()
    if eff:
        it['effect'] = eff
    extras = []
    for k in fields:
        if k in ('價格', '動作', '啓動DC', '射程', '目標', '範圍', '持續', '描述', '效果', '增幅',
                 '消耗', '能耗', '等級'):
            continue
        vals = [x for x in fields[k] if x]
        if not vals:
            continue
        if k == '升級':
            extras.extend('升級：' + x for x in vals)
        elif k == '前提' and prereq_field:
            # 已由 items[].prerequisite 保留（依既有 JSON 慣例不重複）
            continue
        else:
            extras.append(k + '：' + '\n'.join(vals))
    if extras:
        it['note'] = '；'.join(extras)


def load(title):
    p = os.path.join(DATA, 'title_%s.json' % title)
    d = json.load(io.open(p, encoding='utf-8'))
    return p, d


def skills_section(d):
    secs = [s for s in d['sections'] if s.get('kind') == 'skills']
    assert len(secs) == 1, (len(secs), d.get('name'))
    return secs[0]


# ---------------------------------------------------------------- 哈迪倫暗殺術
def fix_hadilun():
    title = '哈迪倫暗殺術'
    p, d = load(title)
    by = get_blocks(d['source'])
    spans = {
        '月光鋸': (14, 24), '威武軍刀': (25, 34), '眼之斬': (35, 43),
        'X 口徑炮': (44, 52), 'V 字金鋸': (53, 62), '漩渦發射器': (63, 72),
        '頸部錯位': (73, 82), '旋轉火花': (87, 96), '黑登謝幕': (97, 106),
        '重力風暴': (107, 116),
    }
    for it in skills_section(d)['items']:
        a, b = spans[it['name']]
        fields, _ = parse_range(by, a, b)
        build_item(it, fields)
        if it['name'] == '頸部錯位':
            # p83–p86 是頸部錯位的兩個升級（原文位於本技能與「旋轉火花」之間；ref 只到 p82）
            ups = []
            cur = None
            for n in (83, 84, 85, 86):
                t = clean(by[n])
                if t == '升級：':
                    continue
                m = re.match(r'^([^：:]{1,20})[：:]\s*(.*)$', t, re.S)
                assert m, t
                ups.append('升級：%s：%s' % (m.group(1), m.group(2)))
            base = it.get('note') or ''
            it['note'] = '；'.join(([base] if base else []) + ups)
    dump(p, d)


# ---------------------------------------------------------------- 老惡棍
def fix_laoegun():
    title = '老惡棍'
    p, d = load(title)
    by = get_blocks(d['source'])
    spans = {
        '飛燕迴翔': (38, 42),
        '食（xian）人（yu）魚（tu）打（ci）擊': (43, 47),
        '快撩': (48, 58), '唯快不破': (60, 69), '削弱式攻擊': (70, 74),
        '最強的自己': (76, 86), '獨狼': (87, 98), '雲晃旋': (99, 109),
    }
    for it in skills_section(d)['items']:
        a, b = spans[it['name']]
        fields, _ = parse_range(by, a, b)
        build_item(it, fields)
    dump(p, d)


# ---------------------------------------------------------------- 華山劍派
def fix_huashan():
    title = '華山劍派'
    p, d = load(title)
    by = get_blocks(d['source'])
    spans = {
        '鐵線劍式': (31, 36), '希夷劍法': (37, 42), '養吾劍法': (43, 48),
        '太嶽三青峯': (49, 59), '奪命連環三仙劍': (61, 71),
        '朝陽一氣劍': (72, 83), '無雙無對，寧氏一劍': (84, 91),
    }
    for it in skills_section(d)['items']:
        a, b = spans[it['name']]
        fields, _ = parse_range(by, a, b)
        build_item(it, fields, prereq_field=it.get('prerequisite'))
    dump(p, d)


# ---------------------------------------------------------------- 二天一流
def drop_head(s, name):
    s = clean(s)
    lines = s.split('\n')
    assert lines[0].strip().strip('：:') == name, (lines[0], name)
    return clean('\n'.join(lines[1:]))


def split_at(s, marker):
    i = s.index(marker)
    return clean(s[:i]), clean(s[i:])


def fix_nitenichi():
    title = '二天一流'
    p, d = load(title)
    by = get_blocks(d['source'])
    out = {}

    # 鉗斬 / 犀回
    for name, n in (('鉗斬', 8), ('犀回', 9)):
        s = drop_head(by[n], name)
        text, effect = split_at(s, '標準動作使用')
        out[name] = {'text': text, 'effect': effect}

    p11 = by[11]
    i_sijie = p11.index('四戒')
    i_nilun = p11.index('逆輪')
    i_shuang = p11.index('雙重扇形斬')
    # 四戒
    s = drop_head(p11[i_sijie:i_nilun], '四戒')
    text, effect = split_at(s, '被動 -')
    out['四戒'] = {'text': text, 'effect': effect}
    # 逆輪
    s = drop_head(p11[i_nilun:i_shuang], '逆輪')
    text, effect = split_at(s, '使用標準動作')
    out['逆輪'] = {'text': text, 'effect': effect}
    # 雙重扇形斬
    s = drop_head(p11[i_shuang:], '雙重扇形斬')
    text, effect = split_at(s, '全回合動作發動')
    out['雙重扇形斬'] = {'text': text, 'effect': effect}

    # 先先之先
    s = drop_head(by[13], '先先之先')
    text, effect = split_at(s, '使用標準動作')
    out['先先之先'] = {'text': text, 'effect': effect}
    # 先之先
    s = drop_head(by[14], '先之先')
    text, effect = split_at(s, '當有目標在向你的觸及範圍內進行攻擊時')
    out['先之先'] = {'text': text, 'effect': effect}
    # 後之先
    s = drop_head(by[15], '後之先')
    text, effect = split_at(s, '被動 -')
    out['後之先'] = {'text': text, 'effect': effect}
    # 星爆氣流斬
    s = drop_head(by[17], '星爆氣流斬')
    i_req = s.index('需求：')
    text = clean(s[:i_req])
    rest = s[i_req:]
    m = re.match(r'^需求：\s*(.*)$', rest.split('\n')[0].strip())
    assert m
    req = m.group(1).strip()
    # 移除需求那行，剩餘為效果
    rest2 = rest[len(rest.split('\n')[0]):]
    effect = clean(rest2)
    out['星爆氣流斬'] = {'text': text, 'effect': effect, 'note': '需求：' + req}

    for it in skills_section(d)['items']:
        for k, v in out[it['name']].items():
            it[k] = v
    dump(p, d)


# ---------------------------------------------------------------- 預言之子
def fix_yuyan():
    title = '預言之子'
    p, d = load(title)
    by = get_blocks(d['source'])
    vals = {
        '避矢祝福': {'text': by[19], 'effect': by[20]},
        '敏銳思維': {'text': None, 'effect': by[22]},
        '不屈意志': {'text': by[24], 'effect': by[25]},
        '敏銳感官': {'text': None, 'effect': by[28]},
        '眷戀之翼': {'text': '你的身軀被一雙無形的羽翼守護着。',
                    'effect': '消耗一點意志。在未來的 24 小時內，你獲得等於你決心值的偏斜防禦。'},
        '化身形態': {'text': None, 'effect': by[33]},
        '技能大師': {'text': None, 'effect': by[36], 'note': '前提：敏銳思維'},
    }
    for it in skills_section(d)['items']:
        for k, v in vals[it['name']].items():
            it[k] = v
    dump(p, d)


def dump(path, d):
    # 與原檔相同：UTF-8、CRLF、結尾無換行
    s = json.dumps(d, ensure_ascii=False, indent=2)
    with open(path, 'wb') as f:
        f.write(s.replace('\n', '\r\n').encode('utf-8'))


if __name__ == '__main__':
    fix_hadilun()
    fix_nitenichi()
    fix_laoegun()
    fix_huashan()
    fix_yuyan()
    print('done')
