# -*- coding: utf-8 -*-
"""技藝批次 J11 建檔：Resource parse_blocks → data/jiyi/<id>.json

玩家文字一律取自原文 blocks（build.rule_digest.parse_blocks），只去欄位前綴；
原文段內 CRLF 合併單空格，段落之間 \n\n。無 REG、不寫 ref、notes 一律 []。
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

SRC = '資源/技藝/肉搏技藝/'
OUT_DIR = os.path.join(ROOT, 'data', 'jiyi')


# ---------------------------------------------------------------------------
# 基本工具
# ---------------------------------------------------------------------------
LEVELS = r'(?:AA|BB|CC|DD|[DCBAS])'
PRICE_NUM = r'(?:\d[\d,\s]*\d|\d)'
PRICE = r'(?:' + LEVELS + r'\s*[+＋]\s*' + PRICE_NUM + r'|' + PRICE_NUM + r')'

META_RE = re.compile(
    r'^(價格|前提|前置|先決條件|先決|要求|需求|需要|動作|施展時間|能耗|消耗|花費|'
    r'射程|範圍|目標|持續時間|持續|分類|DC|dc)\s*[：:]\s*(.*)$')
DESC_RE = re.compile(r'^描述\s*[：:]\s*(.*)$')
EFFECT_RE = re.compile(r'^(?:效果|招數效果|招术效果)\s*[：:]\s*(.*)$')
META_MAP = {
    '價格': 'price', '前提': 'prerequisite', '前置': 'prerequisite',
    '先決條件': 'prerequisite', '先決': 'prerequisite', '要求': 'prerequisite',
    '需求': 'prerequisite', '需要': 'prerequisite',
    '動作': 'action', '施展時間': 'action',
    '能耗': 'cost', '消耗': 'cost', '花費': 'cost',
    '射程': 'range', '範圍': 'area', '目標': 'target',
    '持續時間': 'duration', '持續': 'duration',
    '分類': 'note', 'DC': 'dc', 'dc': 'dc',
}


def clean(t):
    """原文段內 CRLF 合併單空格（不改字）。"""
    return re.sub(r'[ \t]*[\r\n]+[ \t]*', ' ', t).strip()


def split_lines(t):
    return [l.strip() for l in re.split(r'[\r\n]+', t) if l.strip()]


def strip_prefix(text, label):
    m = re.match(r'^\s*' + re.escape(label) + r'\s*[：:]\s*', text)
    return text[m.end():].strip() if m else text


def must_strip(text, label):
    out = strip_prefix(text, label)
    assert out != text, (label, text[:90])
    return out


def join(parts):
    parts = [p for p in parts if p]
    return '\n\n'.join(parts) if parts else None


def field(text, label):
    return must_strip(text, label)


def infer_level(price):
    if not price:
        return None
    p = re.sub(r'\s+', '', price)
    m = re.match(r'^(AA|BB|CC|DD|[DCBAS])[+＋]', p, re.I)
    return m.group(1).upper() if m else None


def split_head_price(s):
    """技能名與價格同段：name price / name（price）/ name（已批准）（price）。"""
    t = s.strip()
    m = re.match(r'^(?P<n>.+?)\s*[（(]\s*(?P<p>' + PRICE + r')\s*[）)]\s*'
                 r'(?:[（(]已批准[）)]\s*)?$', t, re.I)
    if m:
        return m.group('n').strip(), m.group('p').strip()
    m = re.match(r'^(?P<n>.+?)\s+(?P<p>' + PRICE + r')\s*$', t, re.I)
    if m:
        return m.group('n').strip(), m.group('p').strip()
    raise AssertionError(('not head+price', t))


def split_head_separator(s):
    """name ― price / name - price（長破折號或連字號作分隔符）。"""
    t = s.strip()
    m = re.match(r'^(?P<n>.+?)\s*[-―–—]\s*(?P<p>' + PRICE + r'\s*(?:分)?)\s*$', t, re.I)
    if m:
        return m.group('n').strip(), m.group('p').strip()
    raise AssertionError(('not head-sep-price', t))


class Page:
    def __init__(self, rel):
        self.rel = rel
        raw = R.parse_blocks(SRC + rel)
        self.blocks = [clean(t) for _, _, t in raw]
        self.raw = [t for _, _, t in raw]
        self.strays = R.parse_strays(SRC + rel)
        self.used = set()
        self.used_strays = set()
        self.assign = {}

    def b(self, n):
        return self.blocks[n - 1]

    def lines(self, n):
        return split_lines(self.raw[n - 1])

    def mark(self, a, b=None, dest=''):
        if b is None:
            b = a
        assert 1 <= a <= b <= len(self.blocks), (self.rel, a, b)
        for n in range(a, b + 1):
            self.used.add(n)
            self.assign[n] = dest

    def mark_stray(self, i, dest=''):
        self.used_strays.add(i)
        self.assign['stray%d' % i] = dest


def mk_skill(name, level=None, price=None, branch=None, action=None, cost=None,
             dc=None, range_=None, area=None, target=None, duration=None,
             text=None, effect=None, note=None, prerequisite=None, produces=None):
    return {
        'name': name,
        'level': level,
        'price': price,
        'branch': branch,
        'action': action,
        'cost': cost,
        'dc': dc,
        'range': range_,
        'area': area,
        'target': target,
        'duration': duration,
        'text': text,
        'effect': effect,
        'note': note,
        'prerequisite': prerequisite,
        'produces': produces,
    }


def units_of_block(pg, j):
    """回傳一個 block 的解析單位。

    大部份情況整段視為一行（CRLF 合併單空格）。只有當同一段內有兩行以上
    各自以欄位標籤開頭（例：<br> 併欄位的「目標：…／範圍：…」）才分行，
    避免把兩個欄位黏成一個值。
    """
    lines = pg.lines(j)
    if len(lines) > 1 and sum(1 for x in lines if META_RE.match(x)) >= 2:
        return lines
    return [pg.b(j)]


def parse_skill(pg, a, b, name, price=None, level=None, content_start=None,
                branch=None, prerequisite_override=None):
    """以原文 lines 解析技能：只去欄位前綴；效果後（含增幅）整段併 effect。"""
    start = content_start if content_start is not None else a + 1
    units = []
    for j in range(start, b + 1):
        for line in units_of_block(pg, j):
            units.append((j, line))

    fields = {}
    text_parts = []
    effect_parts = []
    mode = 'pre'
    last_meta = None
    last_block = None
    for j, line in units:
        if mode == 'eff':
            effect_parts.append(line)
            continue
        m = EFFECT_RE.match(line)
        if m:
            mode = 'eff'
            val = m.group(1).strip()
            if val:
                effect_parts.append(val)
            last_meta = None
            continue
        m = META_RE.match(line)
        if m:
            key = META_MAP[m.group(1)]
            val = m.group(2).strip()
            if key not in fields:
                fields[key] = val
            else:
                fields[key] = (fields[key] + ' ' + val).strip()
            last_meta = key
            last_block = j
            continue
        m = DESC_RE.match(line)
        if m:
            val = m.group(1).strip()
            if val:
                text_parts.append(val)
            last_meta = None
            continue
        if last_meta is not None and last_block == j:
            fields[last_meta] = (fields[last_meta] + ' ' + line).strip()
            continue
        text_parts.append(line)
        last_meta = None

    price = price if price is not None else fields.get('price')
    level = level if level is not None else infer_level(price)
    prereq = (prerequisite_override if prerequisite_override is not None
              else fields.get('prerequisite'))
    return mk_skill(
        name=name, level=level, price=price, branch=branch,
        action=fields.get('action'), cost=fields.get('cost'), dc=fields.get('dc'),
        range_=fields.get('range'), area=fields.get('area'),
        target=fields.get('target'), duration=fields.get('duration'),
        text=join(text_parts), effect=join(effect_parts),
        note=fields.get('note'), prerequisite=prereq)


def split_label_text(s):
    m = re.match(r'^(.+?)\s*[：:]\s*(.*)$', s, re.S)
    assert m, ('no label colon', s[:80])
    return m.group(1).strip(), m.group(2).strip()


def prose(title, text):
    return {'kind': 'prose', 'title': title, 'text': text}


def skills(title, items):
    return {'kind': 'skills', 'title': title, 'items': items}


def levels(rows, title='主體等級'):
    return {'kind': 'levels', 'title': title, 'rows': rows}


def features(items, title='特性詳述'):
    return {'kind': 'features', 'title': title, 'items': items}


def attachments(items, title='附件'):
    return {'kind': 'attachments', 'title': title, 'items': items}


def mk_level(level, label, price, text=None, traits=None, trees=None, special=None,
             pool=None):
    return {
        'level': level, 'label': label, 'price': price, 'pool': pool,
        'trees': trees or [], 'traits': traits or [], 'special': special,
        'text': text,
    }


def doc(pid, name, rel, essence, prerequisite, once_price, summary, sections):
    return {
        'schema': 'uhtrpg-resource/1',
        'id': pid,
        'type': '技藝',
        'name': name,
        'source': SRC + rel,
        'essence': essence,
        'prerequisite': prerequisite,
        'oncePrice': once_price,
        'summary': summary,
        'sections': sections,
        'notes': [],
    }


# ---------------------------------------------------------------------------
# J11-01 CQC格鬥技
# ---------------------------------------------------------------------------
def build_cqc():
    rel = 'CQC格鬥技'
    pg = Page(rel)
    pg.mark(1, 1, 'skill title/price')
    nm, price = split_head_separator(pg.b(1))
    assert nm == 'CQC 格鬥技', (rel, nm)
    pg.mark(2, 3, 'summary')
    pg.mark(4, 9, 'skill:CQC 格鬥技')
    base = mk_skill(nm, level=infer_level(price), price=price,
                    text=join(pg.blocks[3:9]))
    pg.mark(10, 17, 'skill:完美 CQC 格鬥')
    nm2, price2 = split_head_separator(pg.b(10))
    assert nm2 == '完美 CQC 格鬥', (rel, nm2)
    perfect = mk_skill(
        nm2, level=infer_level(price2), price=price2,
        prerequisite='這個技能不能通過經驗值學習，你只有學會了 CQC 後才能學習這個技能。',
        text=join(pg.blocks[10:13]), effect=join(pg.blocks[13:17]))
    data = doc('jiyi_CQC格鬥技', 'CQC格鬥技', rel, None, None, price,
               join(pg.blocks[1:3]), [skills('技能', [base, perfect])])
    return pg, data


# ---------------------------------------------------------------------------
# J11-02 佈雷格利德流血鬥術
# ---------------------------------------------------------------------------
def build_breigled():
    rel = '佈雷格利德流血鬥術'
    pg = Page(rel)
    pg.mark(1, 1, 'title')
    pg.mark(2, 2, 'essence')
    pg.mark(3, 3, 'summary')
    pg.mark(4, 4, 'prose:特殊')
    pg.mark(5, 14, 'attachment:佈雷格利德流血十字拳套')
    pg.mark(15, 25, 'skill:11 式 旋迴式連突')
    pg.mark(26, 36, 'skill:13 式 破滅式重突')
    pg.mark(37, 48, 'skill:02 式 散彈式連突')
    pg.mark(49, 60, 'skill:39 式 血楔防壁陣')
    pg.mark(61, 72, 'skill:95 式 血環圍殺陣')

    def sk(a, b, pr, cs):
        return parse_skill(pg, a, b, pg.b(a), price=strip_prefix(pg.b(pr), '價格'),
                           content_start=cs)

    items = [
        sk(15, 25, 16, 17),
        sk(26, 36, 27, 28),
        sk(37, 48, 39, 38),
        sk(49, 60, 50, 51),
        sk(61, 72, 62, 63),
    ]
    att = {'name': '佈雷格利德流血十字拳套', 'relation': '拳套',
           'text': join(pg.blocks[5:14])}
    secs = [
        prose('特殊', strip_prefix(pg.b(4), '特殊')),
        attachments([att], '拳套'),
        skills('技能', items),
    ]
    data = doc('jiyi_佈雷格利德流血鬥術', '佈雷格利德流血鬥術', rel,
               strip_prefix(pg.b(2), '本質'), None, None,
               strip_prefix(pg.b(3), '描述'), secs)
    return pg, data


# ---------------------------------------------------------------------------
# J11-03 八極拳
# ---------------------------------------------------------------------------
def build_bajiquan():
    rel = '八極拳'
    pg = Page(rel)
    pg.mark(1, 1, 'title')
    pg.mark(2, 5, 'summary')
    pg.mark(6, 6, 'prose:內力消耗')
    pg.mark(7, 7, 'skills title')
    pg.mark(8, 8, 'skills title:八極拳入門')
    pg.mark(9, 9, 'prose title:六大開')
    pg.mark(10, 10, 'prose:六大開')
    pg.mark(11, 29, 'skills:八極拳入門')
    pg.mark(30, 30, 'skills title:八極拳初步')
    pg.mark(31, 39, 'skills:八極拳初步')
    pg.mark(40, 40, 'skills title:八極拳小成')
    pg.mark(41, 57, 'skills:八極拳小成')
    pg.mark(58, 58, 'prose:八極拳大成')

    d = [('頂', 11, 13), ('抱', 14, 17), ('擔', 18, 20),
         ('提', 21, 23), ('挎', 24, 26), ('纏', 27, 29)]
    c = [('聽勁', 31, 33), ('活步', 34, 36), ('寸勁', 37, 39)]
    b = [('六力合一', 41, 49), ('疾步', 50, 53), ('疊勁', 54, 57)]

    def group(specs, price):
        return [parse_skill(pg, a, z, nm, price=price, content_start=a + 1)
                for nm, a, z in specs]

    secs = [
        prose('內力消耗', pg.b(6)),
        prose('六大開', pg.b(10)),
        skills('八極拳入門', group(d, 'D+500')),
        skills('八極拳初步', group(c, 'C+1000')),
        skills('八極拳小成', group(b, 'B+2000')),
        prose('八極拳大成', strip_prefix(pg.b(58), '八極拳大成')),
    ]
    data = doc('jiyi_八極拳', '八極拳', rel, None, None, None,
               join(pg.blocks[1:5]), secs)
    return pg, data


# ---------------------------------------------------------------------------
# J11-04 六合拳
# ---------------------------------------------------------------------------
def build_liuhe():
    rel = '六合拳'
    pg = Page(rel)
    for a, b in [(1, 3), (4, 6), (7, 11), (12, 14), (15, 18)]:
        pg.mark(a, b, 'skill')
    specs = [(1, 3), (4, 6), (7, 11), (12, 14), (15, 18)]
    items = []
    for a, b in specs:
        nm, price = split_head_price(pg.b(a))
        sk = parse_skill(pg, a, b, nm, price=price, content_start=a + 1)
        if sk['text']:
            m = re.search(r'(要施展[^，。]*[，,][^，。]*?)(?=[，,。])', sk['text'])
            if m:
                sk['prerequisite'] = m.group(1)
        items.append(sk)
    data = doc('jiyi_六合拳', '六合拳', rel, None, None, None, '', [skills('技能', items)])
    return pg, data


# ---------------------------------------------------------------------------
# J11-05 制空圈
# ---------------------------------------------------------------------------
def build_zhikong():
    rel = '制空圈'
    pg = Page(rel)
    pg.mark(1, 3, 'skill:制空圈')
    pg.mark(4, 10, 'skill:流水制空圈')
    m = re.match(r'^(?P<n>.+?)（技能。需要(?P<req>.+?)，\s*(?P<p>' + PRICE + r')\s*）$',
                 pg.b(1))
    assert m, (rel, pg.b(1))
    sk1 = mk_skill(m.group('n'), level=infer_level(m.group('p')),
                   price=m.group('p'), prerequisite=m.group('req').strip(),
                   text=join(pg.blocks[1:3]))
    m2 = re.match(r'^(?P<n>.+?)（技能。前提：(?P<req>.+?)，兌換價格\s*(?P<p>' + PRICE + r')\s*）$',
                  pg.b(4))
    assert m2, (rel, pg.b(4))
    sk2 = mk_skill(m2.group('n'), level=infer_level(m2.group('p')),
                   price=m2.group('p'), prerequisite=m2.group('req').strip(),
                   text=join(pg.blocks[4:10]))
    data = doc('jiyi_制空圈', '制空圈', rel, None, None, None, '',
               [skills('技能', [sk1, sk2])])
    return pg, data


# ---------------------------------------------------------------------------
# J11-06 創作術式-睦月
# ---------------------------------------------------------------------------
def build_mutsuki():
    rel = '創作術式-睦月'
    pg = Page(rel)
    pg.mark(1, 6, 'header/summary/prose')
    pg.mark(7, 13, 'skill:彌生月')
    pg.mark(14, 21, 'skill:如月')
    pg.mark(22, 30, 'skill:睦月')
    items = [
        parse_skill(pg, 7, 13, pg.b(7), price=None, level='D', content_start=8),
        parse_skill(pg, 14, 21, pg.b(14), price=None, level='D', content_start=15),
        parse_skill(pg, 22, 30, pg.b(22), price=None, level='D', content_start=23),
    ]
    data = doc('jiyi_創作術式-睦月', '創作術式-睦月', rel,
               strip_prefix(pg.b(2), '本質'), strip_prefix(pg.b(4), '前提'),
               strip_prefix(pg.b(3), '價格'), strip_prefix(pg.b(5), '描述'),
               [prose('能量池', pg.b(6)), skills('技能', items)])
    return pg, data


# ---------------------------------------------------------------------------
# J11-07 勁柔拳
# ---------------------------------------------------------------------------
def build_jinrou():
    rel = '勁柔拳'
    pg = Page(rel)
    pg.mark(1, 1, 'summary')
    specs = [(2, 5, '柔勁拳入門'), (6, 10, '外式 ・ 穿'), (11, 15, '裏式 ・ 疾'),
             (16, 20, '外式 ・ 削'), (21, 25, '裏式 ・ 溯'),
             (26, 30, '始式 ・ 流刃'), (31, 35, '終式 ・ 無痕')]
    items = []
    for a, b, nm in specs:
        pg.mark(a, b, 'skill:' + nm)
        name, price = split_head_price(pg.b(a))
        assert name == nm, (rel, name, nm)
        items.append(parse_skill(pg, a, b, nm, price=price, content_start=a + 1))
    data = doc('jiyi_勁柔拳', '勁柔拳', rel, None, None, None, pg.b(1),
               [skills('技能', items)])
    return pg, data


# ---------------------------------------------------------------------------
# J11-08 友情破顏拳
# ---------------------------------------------------------------------------
def build_youqing():
    rel = '友情破顏拳'
    pg = Page(rel)
    pg.mark(1, 1, 'title')
    # block 2「類型：技藝」與 schema type 重複，不進玩家資料（DROPPED）
    pg.mark(3, 3, 'summary title')
    pg.mark(4, 4, 'summary')
    pg.mark(5, 5, 'prose title:變體')
    pg.mark(6, 8, 'prose:變體')
    pg.mark(9, 9, 'prerequisite')
    pg.mark(10, 10, 'prose title:效果')
    pg.mark(11, 13, 'prose:效果')
    starts = [14, 17, 21, 24, 27, 30, 34, 37, 40]
    rows = []
    for k, a in enumerate(starts):
        b = starts[k + 1] - 1 if k + 1 < len(starts) else len(pg.blocks)
        pg.mark(a, b, 'level')
        m = re.match(r'^(?P<label>第[一二三四五六七八九]層)\s*[（(]\s*'
                     r'(?P<p>[^（）()]+?)\s*[）)]\s*[：:]?\s*$', pg.b(a))
        assert m, (rel, a, pg.b(a))
        price = m.group('p').strip()
        rows.append(mk_level(infer_level(price), m.group('label'), price,
                             join(pg.blocks[a:b])))
    secs = [prose('變體', join(pg.blocks[5:8])), prose('效果', join(pg.blocks[10:13])),
            levels(rows)]
    data = doc('jiyi_友情破顏拳', '友情破顏拳', rel, None,
               strip_prefix(pg.b(9), '前提'), None, pg.b(4), secs)
    return pg, data


# ---------------------------------------------------------------------------
# J11-09 基礎拳法
# ---------------------------------------------------------------------------
def build_jichu():
    rel = '基礎拳法'
    pg = Page(rel)
    pg.mark(1, 3, 'prose:基礎武學系列')
    pg.mark(4, 5, 'skill:基本拳法')
    pg.mark(6, 10, 'skill:金玉拳')
    pg.mark(11, 11, 'skill:金玉滿堂')
    pg.mark(12, 13, 'skill:基本掌法')
    pg.mark(14, 17, 'skill:五羅輕煙掌')

    items = []
    for a, b in [(4, 5), (6, 10), (12, 13), (14, 17)]:
        name, price = split_head_price(pg.b(a))
        if a == 6:
            items.append(parse_skill(pg, a, b, name, price=price,
                                     content_start=a + 1))
        elif a == 4:
            items.append(parse_skill(pg, a, b, name, price=price,
                                     content_start=a + 1))
        elif a == 12:
            items.append(parse_skill(pg, a, b, name, price=price,
                                     content_start=a + 1))
        else:
            items.append(parse_skill(pg, a, b, name, price=price,
                                     content_start=a + 1))
    m = re.match(r'^金玉滿堂\s+C\+1000\s+(.+)$', pg.b(11), re.S)
    assert m, (rel, pg.b(11))
    items.insert(2, mk_skill('金玉滿堂', level='C', price='C+1000', text=m.group(1)))
    secs = [prose('基礎武學系列', join(pg.blocks[1:3])), skills('技能', items)]
    data = doc('jiyi_基礎拳法', '基礎拳法', rel, None, None, None, '', secs)
    return pg, data


# ---------------------------------------------------------------------------
# J11-10 太平拳
# ---------------------------------------------------------------------------
def build_taiping():
    rel = '太平拳'
    pg = Page(rel)
    pg.mark(1, 1, 'level')
    pg.mark(2, 2, 'summary')
    pg.mark(3, 3, 'prerequisite')
    pg.mark(4, 9, 'features')
    m = re.match(r'^太平拳\s*[：:]\s*(?P<p>' + PRICE + r')\s*$', pg.b(1))
    assert m, (rel, pg.b(1))
    price = m.group('p').strip()

    f1n, f1t = split_label_text(pg.b(4))
    f2n, f2t = split_label_text(pg.b(5))
    f3n, f3t = split_label_text(pg.b(6))
    f4n, f4t = split_label_text(pg.b(8))
    items = [
        {'name': f1n, 'level': 'B', 'rank': '無', 'text': f1t},
        {'name': f2n, 'level': 'B', 'rank': '無', 'text': f2t},
        {'name': f3n, 'level': 'B', 'rank': '無', 'text': join([f3t, pg.b(7)])},
        {'name': f4n, 'level': 'B', 'rank': '無', 'text': join([f4t, pg.b(9)])},
    ]
    traits = [{'name': x['name'], 'rank': '無'} for x in items]
    row = mk_level('B', '太平拳', price, None, traits)
    secs = [levels([row]), features(items)]
    data = doc('jiyi_太平拳', '太平拳', rel, None,
               strip_prefix(pg.b(3), '前提'), price, pg.b(2), secs)
    return pg, data


# ---------------------------------------------------------------------------
# J11-11 太極拳
# ---------------------------------------------------------------------------
def build_taiji():
    rel = '太極拳'
    pg = Page(rel)
    pg.mark(1, 1, 'title')
    pg.mark(2, 4, 'summary')

    rows = []
    for price_i, head_i, ts, te, lv in [
            (5, 6, 7, 9, 'D'), (10, 11, 12, 16, 'C'),
            (17, 18, 19, 23, 'B'), (24, 25, 26, 30, 'A')]:
        pg.mark(price_i, te, 'level:' + lv)
        price = pg.b(price_i)
        hl = pg.lines(head_i)
        label = hl[0]
        req_line = hl[1]
        assert req_line.startswith('前提'), (rel, head_i, hl)
        rows.append(mk_level(lv, label, price,
                             join([req_line] + pg.blocks[ts - 1:te])))

    pg.mark(31, 31, 'skills title:太極拳技能')

    def parse_tai(h, end):
        m = re.match(r'^(?P<n>.+?)\s*[（(]\s*(?P<p>' + PRICE + r')\s*[）)]\s*'
                     r'(?:前提\s*[：:]\s*(?P<req>.+?))?\s*$', pg.b(h))
        assert m, (rel, h, pg.b(h))
        return parse_skill(pg, h, end, m.group('n').strip(), price=m.group('p').strip(),
                           prerequisite_override=(m.group('req') or '').strip() or None)

    first = [(32, 34), (35, 37), (38, 39), (40, 41), (42, 43), (44, 45), (46, 47)]
    for a, b in first:
        pg.mark(a, b, 'skill')
    items = [parse_tai(a, b) for a, b in first]

    pg.mark(48, 48, 'prose title:太極八勁')
    pg.mark(49, 50, 'prose:太極八勁')
    bag = []
    for j in range(51, 59):
        pg.mark(j, j, 'skill')
        s = pg.b(j)
        m = re.match(r'^(?P<n>[^（：:]+?)（\s*(?P<p>' + PRICE + r')\s*）\s*[：:]\s*(?P<rest>.+)$', s)
        if m:
            name = m.group('n').strip()
            price = m.group('p').strip()
            rest = m.group('rest').strip()
        else:
            m = re.match(r'^(?P<n>[^（：:]+?)[：:]\s*(?P<rest>.+)$', s)
            assert m, (rel, j, s)
            name = m.group('n').strip()
            price = 'D+600'
            rest = m.group('rest').strip()
        bag.append(mk_skill(name, level=infer_level(price), price=price,
                            prerequisite='太極拳入門', text=rest))

    last = [(59, 60), (61, 62)]
    last_items = []
    for a, b in last:
        pg.mark(a, b, 'skill')
        last_items.append(parse_tai(a, b))

    secs = [
        levels(rows),
        skills('太極拳技能', items),
        prose('太極八勁', join(pg.blocks[48:50])),
        skills('太極八勁', bag),
        skills('太極拳技能（續）', last_items),
    ]
    data = doc('jiyi_太極拳', '太極拳', rel, None, None, None,
               join(pg.blocks[1:4]), secs)
    return pg, data


# ---------------------------------------------------------------------------
# J11-12 居合拳
# ---------------------------------------------------------------------------
def build_juhe():
    rel = '居合拳'
    pg = Page(rel)
    pg.mark(1, 1, 'title')
    pg.mark(2, 2, 'prerequisite')
    pg.mark(3, 3, 'summary')
    pg.mark(4, 4, 'prose:使用')
    items = []
    for j in (5, 6, 7):
        pg.mark(j, j, 'skill:居合拳')
        m = re.match(r'^(?P<lv>[abc])\s*級\s*[：:]\s*(?P<body>.*)'
                     r'[（(]\s*(?P<p>\d[\d,]*)\s*[）)]\s*$', pg.b(j), re.S)
        assert m, (rel, j, pg.b(j))
        price = m.group('p').strip()
        items.append(mk_skill('居合拳', level=m.group('lv').upper(), price=price,
                              prerequisite='肉博技能', effect=m.group('body').strip()))
    pg.mark(8, 8, 'skill title:豪殺居合拳')
    pg.mark(9, 11, 'skill:豪殺居合拳')
    name, price = split_head_price(pg.b(8))
    items.append(mk_skill(name, level=infer_level(price), price=price,
                          prerequisite=strip_prefix(pg.b(10), '前提'),
                          text=pg.b(9), effect=pg.b(11)))
    secs = [prose('使用', pg.b(4)), skills('技能', items)]
    data = doc('jiyi_居合拳', '居合拳', rel, None,
               strip_prefix(pg.b(2), '前提'), None, pg.b(3), secs)
    return pg, data


# ---------------------------------------------------------------------------
# J11-13 廣播體操殺人拳
# ---------------------------------------------------------------------------
def build_guangbo():
    rel = '廣播體操殺人拳'
    pg = Page(rel)
    pg.mark(1, 1, 'skill title/price:廣播體操殺人拳')
    pg.mark(2, 2, 'prerequisite')
    pg.mark(3, 3, 'summary')
    pg.mark(4, 4, 'skill:廣播體操殺人拳')
    prereq = strip_prefix(pg.b(2), '需要')
    name, price = split_head_price(pg.b(1))
    assert name == '廣播體操殺人拳', (rel, name)
    items = [mk_skill(name, level=infer_level(price), price=price,
                      prerequisite=prereq, text=pg.b(4))]
    ranges = [(5, 11), (12, 18), (19, 24), (25, 33), (34, 39),
              (40, 46), (47, 51), (52, 57), (58, 62)]
    for a, b in ranges:
        pg.mark(a, b, 'skill:' + pg.b(a))
        nm, p = split_head_price(pg.b(a))
        items.append(parse_skill(pg, a, b, nm, price=p, content_start=a + 1))
    secs = [skills('技能', items)]
    data = doc('jiyi_廣播體操殺人拳', '廣播體操殺人拳', rel, None, prereq,
               price, pg.b(3), secs)
    return pg, data


# ---------------------------------------------------------------------------
# J11-14 心佛掌
# ---------------------------------------------------------------------------
def build_xinfo():
    rel = '心佛掌'
    pg = Page(rel)
    pg.mark(1, 1, '全文（<br> 分行解析）')
    lines = pg.lines(1)
    assert lines[0] == '心佛掌', (rel, lines[0])
    prereq = strip_prefix(lines[1], '前提')
    summary = lines[2]
    i_special = lines.index('特殊：')
    i_skill = lines.index('非常無常')
    prose_text = join(lines[i_special + 1:i_skill])

    starts = [10, 15, 20, 24, 33, 37, 42]
    items = []
    for k, i in enumerate(starts):
        end = starts[k + 1] if k + 1 < len(starts) else len(lines)
        cost_i = next(j for j in range(i + 1, end) if lines[j].startswith('花費：'))
        name = lines[i]
        desc = join(lines[i + 1:cost_i])
        cost = strip_prefix(lines[cost_i], '花費')
        effect = join(lines[cost_i + 1:end])
        items.append(mk_skill(name, level='C', price='C+1000', cost=cost,
                              text=desc, effect=effect))
    secs = [prose('特殊', prose_text), skills('技能', items)]
    data = doc('jiyi_心佛掌', '心佛掌', rel, None, prereq, None, summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# J11-15 木葉體術（忍術）
# ---------------------------------------------------------------------------
def build_muye():
    rel = '木葉體術（忍術）'
    pg = Page(rel)
    pg.mark(1, 5, 'skill:木葉體術')
    name, price = split_head_price(pg.b(1))
    assert name == '木葉體術', (rel, name)
    items = [parse_skill(pg, 1, 5, name, price=price, content_start=2)]
    specs = [(6, 10), (11, 14), (15, 17), (18, 23), (24, 26),
             (27, 29), (30, 32)]
    for a, b in specs:
        pg.mark(a, b, 'skill')
        nm, p = split_head_price(pg.b(a))
        items.append(parse_skill(pg, a, b, nm, price=p, content_start=a + 1))
    data = doc('jiyi_木葉體術（忍術）', '木葉體術（忍術）', rel, None, None,
               price, '', [skills('技能', items)])
    return pg, data


# ---------------------------------------------------------------------------
# 組裝 + 自檢
# ---------------------------------------------------------------------------
BUILDERS = [
    ('jiyi_CQC格鬥技', build_cqc),
    ('jiyi_佈雷格利德流血鬥術', build_breigled),
    ('jiyi_八極拳', build_bajiquan),
    ('jiyi_六合拳', build_liuhe),
    ('jiyi_制空圈', build_zhikong),
    ('jiyi_創作術式-睦月', build_mutsuki),
    ('jiyi_勁柔拳', build_jinrou),
    ('jiyi_友情破顏拳', build_youqing),
    ('jiyi_基礎拳法', build_jichu),
    ('jiyi_太平拳', build_taiping),
    ('jiyi_太極拳', build_taiji),
    ('jiyi_居合拳', build_juhe),
    ('jiyi_廣播體操殺人拳', build_guangbo),
    ('jiyi_心佛掌', build_xinfo),
    ('jiyi_木葉體術（忍術）', build_muye),
]

# 已核對後有意不進玩家資料的段（報告列明）
DROPPED = {
    'jiyi_友情破顏拳': {2: '「類型：技藝」與 schema type 重複'},
}

BAD_RE = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|'
                    r'原文無此欄|自檢|段號|節錄|REG')
SKIP_PATHS = {'id', 'schema', 'source', 'type', 'name'}
SKIP_SUFFIX = ('.title', '.kind', '.level', '.branch')


def audit(data, pg, dropped=()):
    dropped = set(dropped)
    missing = set(range(1, len(pg.blocks) + 1)) - pg.used
    assert missing <= dropped, (pg.rel, 'uncovered blocks', sorted(missing))
    miss_stray = set(range(len(pg.strays))) - pg.used_strays
    assert not miss_stray, (pg.rel, 'unused strays', miss_stray)

    # trait↔feature orphan（本批只有 太平拳 有 traits/features；仍全批實測）
    feats = {}
    for s in data['sections']:
        if s['kind'] == 'features':
            for f in s['items']:
                key = (f.get('level'), f['name'])
                assert key not in feats, ('dup feature', data['id'], key)
                feats[key] = f['rank']
    seen = set()
    orphan = 0
    for s in data['sections']:
        if s['kind'] == 'levels':
            for r in s['rows']:
                for t in r['traits']:
                    key = (r['level'], t['name'])
                    if key not in feats or feats[key] != t['rank']:
                        orphan += 1
                    seen.add(key)
    orphan += len(set(feats) - seen)
    assert orphan == 0, (data['id'], 'orphan', orphan)

    hay = list(pg.blocks) + [clean(s[3]) for s in pg.strays]

    def check_str(v, path):
        if not isinstance(v, str):
            return
        if path in SKIP_PATHS or path.endswith(SKIP_SUFFIX):
            return
        m = BAD_RE.search(v)
        assert not m, ('regex hit', data['id'], path, m.group(0), v[:100])
        for part in v.split('\n\n'):
            part = part.strip()
            if not part:
                continue
            assert any(part in blk for blk in hay), (
                'not source substring', data['id'], path, part[:110])

    def walk(v, path=''):
        if isinstance(v, str):
            check_str(v, path)
        elif isinstance(v, dict):
            for k, x in v.items():
                walk(x, path + '.' + k if path else k)
        elif isinstance(v, list):
            for i, x in enumerate(v):
                walk(x, path + '[%d]' % i)
    walk(data)
    assert data['notes'] == []
    assert all('ref' not in s for s in data['sections'])
    blob = json.dumps(data, ensure_ascii=False)
    assert not BAD_RE.search(blob), ('regex hit in json', data['id'],
                                     BAD_RE.search(blob).group(0))


def stats_of(data):
    c = {'levels': 0, 'features': 0, 'skills': 0, 'prose': 0, 'attachments': 0}
    for s in data['sections']:
        if s['kind'] == 'levels':
            c['levels'] += len(s['rows'])
        elif s['kind'] in ('features', 'skills', 'attachments'):
            c[s['kind']] += len(s['items'])
        elif s['kind'] == 'prose':
            c['prose'] += 1
    return c


def dump_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


def main():
    results = []
    for pid, fn in BUILDERS:
        pg, data = fn()
        assert data['id'] == pid, (data['id'], pid)
        audit(data, pg, DROPPED.get(pid, {}).keys())
        out = os.path.join(OUT_DIR, pid + '.json')
        dump_json(out, data)
        st = stats_of(data)
        rec = {
            'id': pid, 'blocks': len(pg.blocks), 'used': len(pg.used),
            'strays': len(pg.strays), 'strays_used': len(pg.used_strays),
            'levels': st['levels'], 'features': st['features'],
            'skills': st['skills'], 'prose': st['prose'],
            'attachments': st['attachments'],
            'summary': len(data['summary'] or ''),
            'sections': len(data['sections']),
            'unmapped': sorted(set(range(1, len(pg.blocks) + 1)) - pg.used),
        }
        results.append(rec)
        print('built', pid, rec)
    print('TOTAL', len(results))


if __name__ == '__main__':
    main()
