# -*- coding: utf-8 -*-
"""技藝批次 J3 建檔：parse_blocks → data/jiyi/<id>.json

玩家文字一律取自原文 blocks（build.rule_digest.parse_blocks / parse_strays），
只去欄位前綴；不摘要、不改字、不補原文沒有的規則。無 REG、不寫 ref。
段內換行（<br>）依 brief 合併單空格；少數整頁擠在單一 block 的檔（六脈神劍、
三球法術、現代魔法、哈利波特、五極天式等）按原文行切分後逐行抽字。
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

SRC = '資源/技藝/'
OUT_DIR = os.path.join(ROOT, 'data', 'jiyi')

SK_CORE = ['name', 'level', 'price', 'branch', 'action', 'cost', 'dc', 'range', 'area',
           'target', 'duration', 'text', 'effect', 'note', 'prerequisite', 'produces']
SK_EXTRA = ('power', 'profession', 'components', 'opposed', 'keywords')


def clean(t):
    # parse_blocks 保留 HTML 原始換行；原文段內換行只屬排版，合併為一個空格。
    return re.sub(r'[ \t\u3000]*[\r\n]+[ \t\u3000]*', ' ', t).strip()


def strip_pref(text, labels, required=True):
    if isinstance(labels, (list, tuple)):
        pat = r'^\s*(?:' + '|'.join(re.escape(x) for x in labels) + r')\s*[：:；;]\s*'
    else:
        pat = r'^\s*' + re.escape(labels) + r'\s*[：:；;]\s*'
    m = re.match(pat, text)
    if not m:
        assert not required, (labels, text[:80])
        return text
    return text[m.end():]


def split_name_price(s):
    """'言葉無限欺 C+1000' → ('言葉無限欺', 'C+1000')"""
    m = re.match(r'^(.*?)\s+((?:[A-Za-z]{1,6})\s*\+\s*\d+|\d+)\s*$', s)
    assert m, s
    name = m.group(1).strip()
    price = m.group(2).strip()
    return name, price


def price_level(price):
    if not price:
        return None
    m = re.match(r'^([A-Za-z]{1,6})\s*\+', price.strip())
    if m:
        return m.group(1).upper()
    return None


def sk(name, **kw):
    d = {k: None for k in SK_CORE}
    d['name'] = name
    for k, v in kw.items():
        assert k in SK_CORE or k in SK_EXTRA, k
        d[k] = v
    if d['level'] is None and d.get('price'):
        d['level'] = price_level(d['price'])
    return d


def ft(name, text, level=None, rank='無', tree=None):
    d = {'name': name, 'level': level, 'rank': rank, 'text': text}
    if tree:
        d['tree'] = tree
    return d


def pr(title, text):
    return {'kind': 'prose', 'title': title, 'text': text}


def skills(title, items):
    return {'kind': 'skills', 'title': title, 'items': items}


def features(items, title='特性'):
    return {'kind': 'features', 'title': title, 'items': items}


class Page:
    def __init__(self, rel):
        self.rel = rel
        raw = R.parse_blocks(SRC + rel)
        self.raw = [t for _, _, t in raw]
        self.blocks = [clean(t) for t in self.raw]
        self.stray_raw = [s[3] for s in R.parse_strays(SRC + rel)]
        self.strays = [clean(t) for t in self.stray_raw]
        self.used = set()
        self.sused = set()

    def b(self, i):
        return self.blocks[i - 1]

    def r(self, i):
        return self.raw[i - 1]

    def mark(self, *idxs):
        for i in idxs:
            if isinstance(i, range):
                self.used.update(i)
            elif isinstance(i, (list, tuple, set)):
                self.used.update(i)
            else:
                self.used.add(i)

    def t(self, a, b=None, strip=None):
        if b is None:
            b = a
        parts = [self.b(i) for i in range(a, b + 1)]
        if strip is not None:
            parts[0] = strip_pref(parts[0], strip)
        return '\n\n'.join(p for p in parts if p)

    def lines(self, a, b=None):
        """原文 block 內以 <br> 分行；回傳 [(block_no, line)]，略過空行。"""
        if b is None:
            b = a
        out = []
        for i in range(a, b + 1):
            for ln in self.raw[i - 1].split('\n'):
                s = ln.strip()
                if s:
                    out.append((i, s))
        return out

    def assert_covered(self):
        miss = sorted(set(range(1, len(self.blocks) + 1)) - self.used)
        assert not miss, (self.rel, 'uncovered blocks', miss)
        assert len(self.sused) == len(self.strays), (self.rel, 'unused strays')


# ---------------------------------------------------------------- 1 藥王經
def build_yaowang(pg, d):
    pg.mark(1, 2, 3, 4)
    d['essence'] = strip_pref(pg.b(2), '本質')
    d['prerequisite'] = strip_pref(pg.b(4), '前提')
    d['summary'] = pg.b(3)
    items = []
    pg.mark(5, 6, 7, 8)
    items.append(sk(pg.b(5), price=strip_pref(pg.b(6), '價格'),
                    action=strip_pref(pg.b(7), '動作'),
                    effect=strip_pref(pg.b(8), '效果')))
    for s in (9, 15, 21):
        pg.mark(range(s, s + 6))
        items.append(sk(pg.b(s), price=strip_pref(pg.b(s + 1), '價格'),
                        prerequisite=strip_pref(pg.b(s + 2), '前提'),
                        action=strip_pref(pg.b(s + 3), '動作'),
                        text=strip_pref(pg.b(s + 4), '描述'),
                        effect=strip_pref(pg.b(s + 5), '效果')))
    d['sections'] = [skills('技能', items)]


# ---------------------------------------------------------------- 2 言葉無限欺
def build_yanzhe(pg, d):
    pg.mark(range(1, 46))
    name, price = split_name_price(pg.b(1))
    d['summary'] = pg.t(2, 3)
    body = [pg.b(7)] + [pg.b(i) for i in range(9, 46)] + [pg.strays[0]]
    pg.sused.add(0)
    item = sk(name, price=price, prerequisite=strip_pref(pg.b(4), '前置'),
              target=strip_pref(pg.b(5), '目標'), action=strip_pref(pg.b(6), '動作'),
              range=strip_pref(pg.b(8), '射程'), effect='\n\n'.join(body))
    d['sections'] = [skills('技能', [item])]


# ---------------------------------------------------------------- 3 跑路三神技
def build_paolu(pg, d):
    pg.mark(range(1, 28))
    items = [
        sk(pg.b(2), price=strip_pref(pg.b(3), '價格'), text=strip_pref(pg.b(4), '描述'),
           action=strip_pref(pg.b(5), '動作'), cost=strip_pref(pg.b(6), '消耗'),
           target=strip_pref(pg.b(7), '目標'), range=strip_pref(pg.b(8), '射程'),
           duration=strip_pref(pg.b(9), '持續'), effect=strip_pref(pg.b(10), '效果')),
        sk(pg.b(11), price=strip_pref(pg.b(12), '價格'), text=strip_pref(pg.b(13), '描述'),
           action=strip_pref(pg.b(14), '動作'), cost=strip_pref(pg.b(15), '消耗'),
           target=strip_pref(pg.b(16), '目標'), duration=strip_pref(pg.b(17), '持續'),
           effect=strip_pref(pg.b(18), '效果')),
        sk(pg.b(19), price=strip_pref(pg.b(20), '價格'), text=strip_pref(pg.b(21), '描述'),
           action=strip_pref(pg.b(22), '動作'), cost=strip_pref(pg.b(23), '消耗'),
           target=strip_pref(pg.b(24), '目標'), duration=strip_pref(pg.b(25), '持續'),
           effect=strip_pref(pg.b(26), '效果'), note=pg.b(27)),
    ]
    d['sections'] = [skills('技能', items)]


# ---------------------------------------------------------------- 4 通感
def build_tonggan(pg, d):
    pg.mark(1, 2, 3)
    d['summary'] = pg.b(3)
    pg.mark(4, 5, 6, 7, 8)
    rows = []
    for m in re.finditer(r'([A-Z]{1,2})\+(\d+)\s+(\S+)', pg.b(5)):
        lv, num, label = m.groups()
        rows.append({'level': lv, 'label': label, 'price': '%s+%s' % (lv, num), 'pool': None,
                     'trees': [], 'traits': [], 'special': None, 'text': ''})
    m = re.match(r'([A-Z]+)\+(\d+)\s+(\S+)', pg.b(7))
    rows.append({'level': m.group(1), 'label': m.group(3),
                 'price': '%s+%s' % (m.group(1), m.group(2)), 'pool': None,
                 'trees': [], 'traits': [], 'special': None, 'text': pg.b(8)})
    pg.mark(9, range(10, 12), 12, range(13, 18), 18, range(19, 30), 30, range(31, 36))
    d['sections'] = [
        {'kind': 'levels', 'title': '定價', 'rows': rows},
        pr('定價', pg.b(6)),
        pr('詳述', pg.t(10, 11)),
        pr('額外加值表', pg.t(13, 17)),
        pr('兩感互通的能力', pg.t(19, 29)),
        pr('六感全通', pg.b(30) + '\n\n' + pg.t(31, 35)),
    ]


# ---------------------------------------------------------------- 5 開太極_廣場舞
def build_kaitai(pg, d):
    pg.mark(range(1, 9))
    h1, p1 = split_name_price(pg.b(1))
    h2, p2 = split_name_price(pg.b(4))
    items = [
        sk(h1, price=p1, cost=strip_pref(pg.b(2), '消耗'), text=pg.b(3)),
        sk(h2, price=p2, cost=strip_pref(pg.b(5), '消耗'), text=pg.b(6), note=pg.t(7, 8)),
    ]
    d['sections'] = [skills('技能', items)]


# ---------------------------------------------------------------- 6 霸氣
def build_baqi(pg, d):
    pg.mark(1, 2, 3, 4)
    d['essence'] = strip_pref(pg.b(2), '本質')
    d['summary'] = strip_pref(pg.b(4), '描述')
    prose = [pr('分類', strip_pref(pg.b(3), '分類'))]
    items = []

    def buckets(gname, specs):
        for s, e in specs:
            pg.mark(range(s, e + 1))
            level = re.sub(r'[級：:\s]', '', pg.b(s))
            items.append(sk(gname, level=level, branch=gname,
                            price=strip_pref(pg.b(s + 1), '價格'),
                            action=strip_pref(pg.b(s + 2), '動作'),
                            cost=strip_pref(pg.b(s + 3), '能耗'),
                            range=strip_pref(pg.b(s + 4), '射程'),
                            target=strip_pref(pg.b(s + 5), '目標'),
                            area=strip_pref(pg.b(s + 6), '範圍'),
                            duration=strip_pref(pg.b(s + 7), '持續'),
                            effect=pg.t(s + 8, e, strip='效果')))

    # 武裝色霸氣
    pg.mark(5, 6)
    prose.append(pr('武裝色霸氣', strip_pref(pg.b(6), '描述')))
    buckets('武裝色霸氣', [(7, 16), (17, 27), (28, 38), (39, 48)])
    # 見聞色霸氣
    pg.mark(49, 50)
    prose.append(pr('見聞色霸氣', strip_pref(pg.b(50), '描述')))
    buckets('見聞色霸氣', [(51, 66), (67, 77), (78, 88), (89, 99)])
    # 霸王色霸氣
    pg.mark(100, 101, 102, 103, range(104, 110))
    prose.append(pr('霸王色霸氣', strip_pref(pg.b(103), '描述')))
    items.append(sk('霸王色霸氣', level='S', branch='霸王色霸氣',
                    price=strip_pref(pg.b(101), '價格'),
                    prerequisite=strip_pref(pg.b(102), '前提'),
                    effect=pg.t(104, 109)))
    d['sections'] = prose + [skills('技能', items)]


# ---------------------------------------------------------------- 7 饕餮盛宴
def build_taotie(pg, d):
    pg.mark(range(1, 11))  # [10]「技能樹：」作為 skills section 標題
    d['essence'] = strip_pref(pg.b(3), '本質')
    d['oncePrice'] = strip_pref(pg.b(2), '價格')
    d['summary'] = strip_pref(pg.b(5), '描述') + '\n\n' + pg.b(6)
    secs = [pr('技能', strip_pref(pg.b(4), '技能'))]
    secs.append(features([
        ft('烹飪大師', strip_pref(pg.b(8), '烹飪大師')),
        ft('嘗百草', strip_pref(pg.b(9), '嘗百草')),
    ]))
    items = []
    for s, e in [(11, 21), (22, 32), (33, 44), (45, 56), (57, 67), (68, 79)]:
        pg.mark(range(s, e + 1))
        items.append(sk(pg.b(s), price=strip_pref(pg.b(s + 1), '價格'),
                        action=strip_pref(pg.b(s + 2), '動作'),
                        cost=strip_pref(pg.b(s + 3), '能耗'),
                        range=strip_pref(pg.b(s + 4), '射程'),
                        target=strip_pref(pg.b(s + 5), '目標'),
                        area=strip_pref(pg.b(s + 6), '範圍'),
                        duration=strip_pref(pg.b(s + 7), '持續'),
                        text=strip_pref(pg.b(s + 8), '描述'),
                        effect=pg.t(s + 9, e, strip='效果')))
    secs.append(skills('技能樹', items))
    d['sections'] = secs


# ---------------------------------------------------------------- 8 黑暗之力
def build_heian(pg, d):
    pg.mark(range(1, 23))
    items = [
        sk(pg.b(1), prerequisite=strip_pref(pg.b(2), '前提'),
           price=strip_pref(pg.b(3), '價格'), text=pg.b(4), effect=pg.t(5, 6)),
        sk(pg.b(7), prerequisite=strip_pref(pg.b(8), '前提'),
           price=strip_pref(pg.b(9), '價格'), text=pg.b(10), effect=pg.b(11)),
        sk(pg.b(12), prerequisite=strip_pref(pg.b(13), '前提'),
           price=strip_pref(pg.b(14), '價格'), text=pg.t(15, 16), effect=pg.b(17)),
        sk(pg.b(18), prerequisite=strip_pref(pg.b(19), '前提'),
           price=strip_pref(pg.b(20), '價格'), effect=pg.t(21, 22)),
    ]
    d['sections'] = [skills('技能', items)]


# ---------------------------------------------------------------- 9 先天無相指劍
def build_xianxian(pg, d):
    pg.mark(1, 2, 3)
    d['summary'] = pg.t(2, 3)
    items = []
    # 精武指
    pg.mark(range(4, 15))
    n, p = split_name_price(pg.b(4))
    items.append(sk(n, price=p, prerequisite=strip_pref(pg.b(6), '先決'), text=pg.b(5),
                    effect=pg.b(7) + '\n\n' + pg.t(8, 9) + '\n\n' + pg.b(10) + '\n\n' + pg.t(11, 14)))
    # 先天無相指劍
    pg.mark(range(15, 28))
    n, p = split_name_price(pg.b(15))
    items.append(sk(n, price=p, prerequisite=strip_pref(pg.b(17), '先決'), text=pg.b(16),
                    effect=pg.b(18) + '\n\n' + pg.t(19, 27)))
    # 各指劍與進化
    def add(name_i, text_range=None, effect_range=None, prereq_i=None, note_i=None):
        pg.mark(range(name_i, (effect_range[1] if effect_range else (text_range[1] if text_range else (prereq_i or note_i or name_i))) + 1))
        items.append(sk(pg.b(name_i),
                        prerequisite=strip_pref(pg.b(prereq_i), '前提') if prereq_i else None,
                        text=pg.t(*text_range) if text_range else None,
                        effect=pg.t(*effect_range) if effect_range else None,
                        note=pg.b(note_i) if note_i else None))

    add(28, text_range=(29, 29), effect_range=(30, 33))
    pg.mark(34, 35, 36)
    items.append(sk(pg.b(34), note=pg.b(35), effect=pg.b(36)))
    add(37, text_range=(38, 38), effect_range=(39, 41))
    pg.mark(42, 43, 44, 45)
    items.append(sk(pg.b(42), note=pg.b(43), effect=pg.t(44, 45)))
    add(46, text_range=(47, 47), effect_range=(48, 52))
    pg.mark(53, 54, 55)
    items.append(sk(pg.b(53), note=pg.b(54), effect=pg.b(55)))
    add(56, text_range=(57, 57), effect_range=(58, 60))
    pg.mark(range(61, 68))
    items.append(sk(pg.b(61), prerequisite=strip_pref(pg.b(62), '前提'),
                    note=pg.b(63), effect=pg.t(64, 67)))
    add(68, text_range=(69, 69), effect_range=(70, 72))
    pg.mark(73, 74, 75)
    items.append(sk(pg.b(73), note=pg.b(74), effect=pg.b(75)))
    # 破體無形劍氣
    pg.mark(range(76, 84))
    n, p = split_name_price(pg.b(76))
    items.append(sk(n, price=p, prerequisite=strip_pref(pg.b(78), '前提'),
                    text=pg.b(77) + '\n\n' + pg.b(79),
                    effect=pg.b(80) + '\n\n' + pg.t(81, 83)))
    d['sections'] = [skills('技能', items)]


# ---------------------------------------------------------------- 10 六脈神劍
def build_liumai(pg, d):
    pg.mark(1, 2)
    L = [s for _, s in pg.lines(1, 1)]
    base = sk(L[0], price=re.sub(r'\s+', '', L[1]), prerequisite=strip_pref(L[2], '先決'),
              text=L[3],
              effect='\n\n'.join(L[4:11]))
    items = [base]
    sword_starts = [i for i, s in enumerate(L) if s.startswith('六脈神劍之')]
    branch = None
    for n, k in enumerate(sword_starts):
        end = sword_starts[n + 1] if n + 1 < len(sword_starts) else len(L)
        if k >= 2 and L[k - 1].startswith('右手劍'):
            branch = '右手劍'
        if k >= 2 and L[k - 1].startswith('左手劍'):
            branch = '左手劍'
        items.append(sk(L[k], branch=branch, price=re.sub(r'\s+', '', L[k + 1]),
                        text=L[k + 2], effect='\n\n'.join(L[k + 3:end])))
    # 最後一招（少澤劍）的效果不要吃進下一個區塊的「左手劍/雙手發劍」；上面以 sword_starts 切到 L 尾端，
    # 尾端只有少澤劍的效果行，安全。
    L2 = [s for _, s in pg.lines(2, 2)]
    items.append(sk(L2[0], prerequisite=strip_pref(L2[1], '專長要求'),
                    text='\n\n'.join(L2[2:])))
    d['sections'] = [skills('技能', items)]


# ---------------------------------------------------------------- 11 基本指法
def build_jiben(pg, d):
    pg.mark(range(1, 23))
    items = []
    n, p = split_name_price(pg.b(1))
    items.append(sk(n, price=p, text=pg.b(2)))
    n, p = split_name_price(pg.b(3))
    items.append(sk(n, price=p, prerequisite=strip_pref(pg.b(4), '要求'),
                    text=pg.b(5), note=pg.b(6) + '\n\n' + pg.b(7)))
    m = re.match(r'^乾陽神指[：:]\s*([A-Za-z]+\s*\+\s*\d+)\s*(.*)$', pg.b(8))
    assert m
    items.append(sk('乾陽神指', price=m.group(1).strip(), text=m.group(2)))
    n, p = split_name_price(pg.b(9))
    items.append(sk(n, price=p, prerequisite=strip_pref(pg.b(10), '要求'),
                    text=pg.b(11), note=pg.b(12)))
    for s in (13, 15, 17, 19, 21):
        name, price = split_name_price(pg.b(s))
        items.append(sk(name, price=price, text=pg.b(s + 1)))
    d['sections'] = [skills('技能', items)]


# ---------------------------------------------------------------- 12 驚神指
def build_jingshen(pg, d):
    pg.mark(range(1, 11))
    n, p = split_name_price(pg.b(1))
    items = [sk(n, price=p, text=pg.b(2))]
    for i in (3, 4, 5, 6):
        t = pg.b(i)
        nm = t.split('：', 1)[0]
        items.append(sk(nm, text=strip_pref(t, nm)))
    m = re.match(r'^(.*?)[：:]\s*([A-Za-z]+\+\d+)\s*$', pg.b(7))
    assert m
    items.append(sk(m.group(1), price=m.group(2), prerequisite=strip_pref(pg.b(8), '前提'),
                    text=pg.b(9), effect=pg.b(10)))
    d['sections'] = [skills('技能', items)]


# ------------------------------------------- 共用的「標籤行」法術解析
LABEL_FIELD = {
    '威力': 'power', '威力值': 'power', '專業': 'profession', '等級': 'level',
    '花費': 'cost', '能耗': 'cost', '成分': 'components', '成份': 'components',
    '動作': 'action', '射程': 'range', '距離': 'range', '範圍': 'area', '目標': 'target',
    '持續': 'duration', '持續時間': 'duration', '對抗': 'opposed', '施展時間': 'action',
    '價格': 'price',
}
LINE_RE = re.compile(r'^([^：:]{1,6})[：:]\s*(.*)$')


def fill_from_lines(item, lines, keep_note_label=None):
    """lines: [(text)]，逐行填 meta / text / effect。回傳 (item, unparsed)。"""
    cur = None
    unparsed = []
    for ln in lines:
        m = LINE_RE.match(ln)
        lab, val = (m.group(1), m.group(2).strip()) if m else (None, ln)
        if lab in ('描述',):
            item['text'] = (item['text'] + '\n\n' if item.get('text') else '') + val
            cur = 'text'
        elif lab == '效果':
            item['effect'] = (item['effect'] + '\n\n' if item.get('effect') else '') + val
            cur = 'effect'
        elif lab == '增幅':
            item['effect'] = (item['effect'] + '\n\n' if item.get('effect') else '') + ln
            cur = 'effect'
        elif lab in LABEL_FIELD and lab != '價格':
            key = LABEL_FIELD[lab]
            if val == '':
                val = None
            item[key] = val
            cur = None
        else:
            # 無標籤段落（含未收錄的類標籤，如「進化：…」）依上下文併入 text/effect
            if cur == 'effect':
                item['effect'] = (item['effect'] + '\n\n' if item.get('effect') else '') + ln
            elif cur == 'text':
                item['text'] = (item['text'] + '\n\n' if item.get('text') else '') + ln
            else:
                item['text'] = (item['text'] + '\n\n' if item.get('text') else '') + ln
                cur = 'text'
    return item


# ---------------------------------------------------------------- 13 三球法術
def build_sanqiu(pg, d):
    pg.mark(range(1, 22))
    L1 = [s for _, s in pg.lines(1, 1)]
    L2 = [s for _, s in pg.lines(2, 2)]
    pre = strip_pref(L2[0], '前提')
    d['prerequisite'] = pre
    base = sk(L1[0], price=strip_pref(L1[1], '價格'), prerequisite=pre,
              text='\n\n'.join(L2[1:]))
    L6 = [s for _, s in pg.lines(6, 6)]
    idx_bao = L6.index('奧術寶典')
    elem = sk(L6[0], price=re.sub(r'\s+', '', L6[1]), effect='\n\n'.join(L6[2:idx_bao]))
    # 元素球
    elem_ball = '\n\n'.join(s for _, s in pg.lines(4, 5))
    # 奧術寶典前言（block6 尾 + block7/8 + block9 首行）
    bao_rules = [L6[idx_bao + 1]] + [pg.b(7), pg.b(8)]
    L9 = [s for _, s in pg.lines(9, 9)]
    bao_rules.append(L9[0])  # 除了特殊說明…
    # 法術行流
    names = ['急速冷卻', '幽靈漫步', '強襲颶風', '電磁脈衝', '靈動迅捷', '混沌隕石',
             '陽炎衝擊', '熔爐精靈', '寒冰之牆', '超震聲波']
    stream = [s for _, s in pg.lines(9, 21)]
    # 從第一個法術標題開始
    start = None
    for i, s in enumerate(stream):
        if any(s.startswith(n + '：') or s.startswith(n + ':') for n in names):
            start = i
            break
    assert start is not None
    spells = []
    cur = None
    for s in stream[start:]:
        if any(s.startswith(n + '：') or s.startswith(n + ':') for n in names):
            cur = sk(s)
            spells.append((cur, []))
        else:
            spells[-1][1].append(s)
    spell_items = []
    for it, lines in spells:
        fill_from_lines(it, lines)
        spell_items.append(it)
    d['sections'] = [
        skills('技能', [base, elem]),
        pr('元素球', elem_ball),
        pr('奧術寶典', '\n\n'.join(bao_rules)),
        skills('奧術寶典', spell_items),
    ]


# ---------------------------------------------------------------- 14 五極天式
def build_wuji(pg, d):
    pg.mark(range(1, 180))
    d['summary'] = pg.t(2, 5)
    starts = [6, 32, 60, 89, 120, 150]
    ends = [31, 59, 88, 119, 149, 179]
    items = []
    for s, e in zip(starts, ends):
        it = sk(pg.b(s))
        cur = None
        for i in range(s + 1, e + 1):
            t = pg.b(i)
            m = LINE_RE.match(t)
            lab, val = (m.group(1), m.group(2).strip()) if m else (None, t)
            if lab == '描述':
                it['text'] = (it['text'] + '\n\n' if it.get('text') else '') + val
                cur = 'text'
            elif lab == '效果':
                it['effect'] = (it['effect'] + '\n\n' if it.get('effect') else '') + val
                cur = 'effect'
            elif lab == '增幅':
                it['effect'] = (it['effect'] + '\n\n' if it.get('effect') else '') + t
                cur = 'effect'
            elif lab in LABEL_FIELD and lab != '價格':
                it[LABEL_FIELD[lab]] = val or None
                cur = None
            elif lab == '價格':
                it['price'] = val
                cur = None
            else:
                if cur == 'effect':
                    it['effect'] = (it['effect'] + '\n\n' if it.get('effect') else '') + t
                else:
                    it['text'] = (it['text'] + '\n\n' if it.get('text') else '') + t
                    cur = 'text'
        if not it.get('level'):
            it['level'] = price_level(it.get('price'))
        items.append(it)
    d['sections'] = [skills('技能', items)]


# ---------------------------------------------------------------- 15 元素論
def build_yuansu(pg, d):
    pg.mark(range(1, 78))
    # 原文頁首標題「元素論・四大咒法」與名單 name「元素論」不同，保留為 prose 標題。
    intro = pr(pg.b(1), pg.t(2, 7))
    items = []
    for s, e, quote in [(8, 27, 27), (28, 42, None), (43, 54, None), (55, 77, None)]:
        it = sk(pg.b(s))
        cur = None
        for i in range(s + 1, e + 1):
            t = pg.b(i)
            m = LINE_RE.match(t)
            lab, val = (m.group(1), m.group(2).strip()) if m else (None, t)
            if lab == '描述':
                it['text'] = (it['text'] + '\n\n' if it.get('text') else '') + val
                cur = 'text'
            elif lab == '效果':
                it['effect'] = (it['effect'] + '\n\n' if it.get('effect') else '') + val
                cur = 'effect'
            elif lab in LABEL_FIELD and lab != '價格':
                it[LABEL_FIELD[lab]] = val or None
                cur = None
            elif lab == '價格':
                it['price'] = val
                cur = None
            else:
                # 效果條列段落（含開頭的 ・/―― 行）都併入 effect
                if cur == 'effect' or i > s + 1:
                    it['effect'] = (it['effect'] + '\n\n' if it.get('effect') else '') + t
                    cur = 'effect'
                else:
                    it['text'] = (it['text'] + '\n\n' if it.get('text') else '') + t
                    cur = 'text'
        if not it.get('level'):
            it['level'] = price_level(it.get('price'))
        items.append(it)
    d['sections'] = [intro, skills('技能', items)]


# ---------------------------------------------------------------- 16 哈利波特
HP_FIELD = {'花費': 'cost', '範圍': 'area', '成分': 'components', '專業': 'profession',
            '對抗': 'opposed', '持續時間': 'duration', '施展時間': 'action'}
HP_HEAD = re.compile(r'^(.+?)[：:]\s*((?:AA|SS|BB|CC|DD|[DCSBAE])\+\d+)\s*(.*)$')


def build_harry(pg, d):
    pg.mark(range(1, 301))
    d['summary'] = pg.t(1, 3)
    items = []
    cur = None
    i = 4
    while i <= 257:
        t = pg.b(i)
        m = HP_HEAD.match(t)
        if m:
            cur = sk(m.group(1).strip(), price=m.group(2))
            if m.group(3).strip():
                cur['text'] = m.group(3).strip()
            items.append(cur)
        else:
            m2 = re.match(r'^(花費|範圍|成分|專業|對抗|專有|持續時間|施展時間)[：:]\s*(.*)$', t)
            assert cur is not None, (i, t[:40])
            if m2:
                lab, val = m2.group(1), m2.group(2).strip()
                if lab == '專有':
                    cur['note'] = (cur['note'] + '\n\n' if cur.get('note') else '') + '專有：' + val
                else:
                    cur[HP_FIELD[lab]] = val or None
            else:
                cur['text'] = (cur['text'] + '\n\n' if cur.get('text') else '') + t
        i += 1
    other = pg.t(259, 268)
    common = pg.t(269, 300)
    d['sections'] = [
        skills('法術', items),
        pr('其他備選咒語', other),
        pr('常用咒語篇', common),
    ]


# ---------------------------------------------------------------- 17 現代魔法
XD_FIELD = {'花費': 'cost', '成份': 'components', '範圍': 'area', '距離': 'range',
            '專業': 'profession', '對抗': 'opposed', '持續時間': 'duration', '施展時間': 'action'}


def build_xiandai(pg, d):
    pg.mark(range(1, 85))
    name, price = split_name_price(pg.b(1))
    d['summary'] = pg.t(2, 6)
    base = sk(name, price=price)
    secs = [
        skills('技能', [base]),
        pr('缺陷', pg.t(8, 10)),
        pr('優勢', pg.t(12, 15)),
        pr('通用魔法', pg.t(16, 22)),
    ]
    items = []
    cur = None
    for i in range(24, 85):
        t = pg.b(i)
        m = re.match(r'^(.*?)\s+((?:[A-Za-z]{1,6})\+\d+)\s*$', t)
        if m and i in (24, 38, 52, 69):
            cur = sk(m.group(1).strip(), price=m.group(2))
            items.append(cur)
            continue
        m2 = re.match(r'^(花費|成份|範圍|距離|專業|對抗|專有|持續時間|施展時間)[：:]\s*(.*)$', t)
        assert cur is not None, (i, t[:40])
        if m2:
            lab, val = m2.group(1), m2.group(2).strip()
            if lab == '專有':
                cur['note'] = (cur['note'] + '\n\n' if cur.get('note') else '') + '專有：' + val
            else:
                cur[XD_FIELD[lab]] = val or None
        else:
            cur['text'] = (cur['text'] + '\n\n' if cur.get('text') else '') + t
    # 游離段：矢量箭增幅
    cur0 = items[0]
    cur0['text'] = cur0['text'] + '\n\n' + pg.strays[0]
    pg.sused.add(0)
    secs.append(skills('現代魔法的通用魔法', items))
    d['sections'] = secs


# ---------------------------------------------------------------- 18 謀略之印
def build_moulue(pg, d):
    pg.mark(range(1, 10))
    d['essence'] = strip_pref(pg.b(2), '本質')
    d['oncePrice'] = strip_pref(pg.b(3), '價格')
    d['prerequisite'] = strip_pref(pg.b(4), '前提')
    d['summary'] = strip_pref(pg.b(6), '描述')
    d['sections'] = [features([ft('刻印', pg.t(7, 9, strip='刻印'))], title='特性')]


# ---------------------------------------------------------------- 19 輝石法咒
def build_huishi(pg, d):
    pg.mark(range(1, 117))
    d['oncePrice'] = pg.b(2)
    d['prerequisite'] = strip_pref(pg.b(3), '需要')
    d['summary'] = pg.t(4, 14)

    def mk(name_i, req_i=None):
        n, p = split_name_price(pg.b(name_i))
        return sk(n, price=p, prerequisite=strip_pref(pg.b(req_i), '需要') if req_i else None)

    items = []
    a = mk(15, 16)
    a['text'] = '\n\n'.join(pg.b(i) for i in range(17, 23))
    items.append(a)
    b = mk(23, 24)
    b['text'] = '\n\n'.join(pg.b(i) for i in range(25, 32))
    items.append(b)
    c = mk(32, 33)
    c['text'] = '\n\n'.join(pg.b(i) for i in range(34, 45))
    items.append(c)
    for s, e in [(45, 51), (52, 60), (61, 68), (69, 78), (79, 86), (87, 96), (97, 103), (104, 109)]:
        it = sk(pg.b(s))
        it['text'] = '\n\n'.join(pg.b(i) for i in range(s + 1, e + 1))
        items.append(it)
    z = mk(110, 111)
    z['text'] = '\n\n'.join(pg.b(i) for i in range(112, 117))
    items.append(z)
    d['sections'] = [skills('技能', items)]


# ---------------------------------------------------------------- 20 近戰施法者
def build_jinzhan(pg, d):
    pg.mark(range(1, 19))
    d['essence'] = strip_pref(pg.b(2), '本質')
    d['prerequisite'] = strip_pref(pg.b(5), '前提')
    d['sections'] = [
        pr('作者', strip_pref(pg.b(3), '作者')),
        skills('技能', [
            sk(pg.b(1), price=strip_pref(pg.b(4), '價格'),
               prerequisite=strip_pref(pg.b(5), '前提'),
               text=pg.t(6, 10, strip='描述'),
               effect=strip_pref(pg.b(11), '效果')),
            sk(pg.b(12), price=strip_pref(pg.b(14), '價格'),
               prerequisite=strip_pref(pg.b(13), '前提'),
               text=strip_pref(pg.b(15), '描述'),
               effect=strip_pref(pg.b(16), '效果'),
               note=pg.t(17, 18)),
        ]),
    ]


# ---------------------------------------------------------------- spec
SPEC = [
    ('其他能力/藥王經', 'jiyi_藥王經', '藥王經', build_yaowang),
    ('其他能力/言葉無限欺', 'jiyi_言葉無限欺', '言葉無限欺', build_yanzhe),
    ('其他能力/跑路三神技', 'jiyi_跑路三神技', '跑路三神技', build_paolu),
    ('其他能力/通感', 'jiyi_通感', '通感', build_tonggan),
    ('其他能力/開太極_廣場舞', 'jiyi_開太極_廣場舞', '開太極_廣場舞', build_kaitai),
    ('其他能力/霸氣', 'jiyi_霸氣', '霸氣', build_baqi),
    ('其他能力/饕餮盛宴', 'jiyi_饕餮盛宴', '饕餮盛宴', build_taotie),
    ('其他能力/黑暗之力', 'jiyi_黑暗之力', '黑暗之力', build_heian),
    ('指法/先天無相指劍', 'jiyi_先天無相指劍', '先天無相指劍', build_xianxian),
    ('指法/六脈神劍', 'jiyi_六脈神劍', '六脈神劍', build_liumai),
    ('指法/基本指法', 'jiyi_基本指法', '基本指法', build_jiben),
    ('指法/驚神指', 'jiyi_驚神指', '驚神指', build_jingshen),
    ('施法能力/三球法術', 'jiyi_三球法術', '三球法術', build_sanqiu),
    ('施法能力/五極天式', 'jiyi_五極天式', '五極天式', build_wuji),
    ('施法能力/元素論', 'jiyi_元素論', '元素論', build_yuansu),
    ('施法能力/哈利波特', 'jiyi_哈利波特', '哈利波特', build_harry),
    ('施法能力/現代魔法', 'jiyi_現代魔法', '現代魔法', build_xiandai),
    ('施法能力/謀略之印', 'jiyi_謀略之印', '謀略之印', build_moulue),
    ('施法能力/輝石法咒', 'jiyi_輝石法咒', '輝石法咒', build_huishi),
    ('施法能力/近戰施法者', 'jiyi_近戰施法者', '近戰施法者', build_jinzhan),
]

PLAYER_RE = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄')


def norm_ws(s):
    return re.sub(r'\s+', ' ', s).strip()


def iter_player_strings(d):
    yield 'summary', d.get('summary') or ''
    for k in ('essence', 'prerequisite', 'oncePrice'):
        yield k, d.get(k) or ''
    for s in d['sections']:
        k = s['kind']
        if k == 'levels':
            for r in s['rows']:
                for key in ('label', 'price', 'pool', 'special', 'attributes', 'text', 'note'):
                    yield key, r.get(key) or ''
                for t in r.get('trees') or []:
                    yield 'trees', t
                for t in r.get('traits') or []:
                    yield 'trait.name', t.get('name') or ''
        elif k in ('features', 'skills', 'attachments'):
            for it in s['items']:
                for key, v in it.items():
                    if isinstance(v, str) and key not in ('rank', 'ref'):
                        yield key, v
        elif k == 'prose':
            yield 'prose', s.get('text') or ''
        elif k == 'matrix':
            for row in s['rows']:
                for c in row:
                    yield 'matrix', c


def verify(d, pg):
    # 玩家向衛生
    for label, s in iter_player_strings(d):
        m = PLAYER_RE.search(s)
        assert not m, (pg.rel, label, s[max(0, m.start() - 20):m.end() + 20])
    assert d.get('notes') == []
    assert 'ref' not in json.dumps(d, ensure_ascii=False)
    # 原文保真：玩家文字切段皆為原文（空白正規化）子串
    hay = norm_ws(' '.join(pg.raw + pg.stray_raw))
    for label, s in iter_player_strings(d):
        if label == 'level':
            continue  # 等級字母為結構欄位（如 price 'c+1200' → level 'C'），另行披露
        for chunk in s.split('\n'):
            c = norm_ws(chunk)
            if not c:
                continue
            assert c in hay, (pg.rel, label, c[:100])
    # orphan：有 levels 時 traits ↔ features 同名同級同 rank
    levels = [r for s in d['sections'] if s['kind'] == 'levels' for r in s['rows']]
    feats = [it for s in d['sections'] if s['kind'] == 'features' for it in s['items']]
    if levels:
        for r in levels:
            for t in r['traits']:
                match = [f for f in feats if f['name'] == t['name'] and f.get('level') == r['level']
                         and f.get('rank') == t['rank']]
                assert match, ('trait orphan', r['level'], t)
        for f in feats:
            match = [t for r in levels if f.get('level') == r['level']
                     for t in r['traits'] if t['name'] == f['name'] and t['rank'] == f.get('rank')]
            assert match, ('feature orphan', f['name'], f.get('level'))


def count_secs(d):
    c = {'levels': 0, 'features': 0, 'skills': 0, 'prose': 0, 'attachments': 0}
    for s in d['sections']:
        k = s['kind']
        if k == 'levels':
            c['levels'] += len(s['rows'])
        elif k in ('features', 'skills', 'attachments'):
            c[k] += len(s['items'])
        elif k == 'prose':
            c['prose'] += 1
    return c


def md2_info(pg):
    p = os.path.join(ROOT, 'md-v2', '資源', '技藝', pg.rel + '.md')
    if not os.path.exists(p):
        return 'md-v2 缺檔'
    md = io.open(p, encoding='utf-8').read()
    hay = norm_ws(md)
    miss = [i for i, b in enumerate(pg.blocks) if norm_ws(b) not in hay]
    src_len = sum(len(b) for b in pg.blocks)
    md_len = len(re.sub(r'[#*`>\-\s]', '', md))
    return 'md-v2 字數≈%d（原文%d），原文段未見於md-v2：%d/%d' % (md_len, src_len, len(miss), len(pg.blocks))


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    stats = {}
    for rel, id_, name, fn in SPEC:
        pg = Page(rel)
        d = {'schema': 'uhtrpg-resource/1', 'id': id_, 'type': '技藝', 'name': name,
             'source': SRC + rel, 'essence': None, 'prerequisite': None, 'oncePrice': None,
             'summary': '', 'sections': [], 'notes': []}
        fn(pg, d)
        pg.assert_covered()
        verify(d, pg)
        path = os.path.join(OUT_DIR, id_ + '.json')
        io.open(path, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
        c = count_secs(d)
        stats[id_] = {'rel': rel, 'blocks': len(pg.blocks), 'strays': len(pg.strays),
                      'summary_len': len(d['summary']), **c, 'md2': md2_info(pg)}
        print('WROTE', id_, c, 'blocks', len(pg.blocks), 'strays', len(pg.strays))
    print('files', len(stats))


if __name__ == '__main__':
    main()
