# -*- coding: utf-8 -*-
"""能量池 E4 批次建檔：Resource parse_blocks → data/nengliangchi/<id>.json

E4 12 檔：
  精神力概述、五靈仙術、伏魔真訣、基礎道術、文策、清微八陣劍、
  禾山經、符咒之術、道力概述、道士、電磁力、殺意之波動。

玩家文字一律取自原文 blocks（build.rule_digest.parse_blocks）或同一 block
內以 <br> 分行之原文行；只去欄位前綴，原文段內換行合併單空格，段落之間
\\n\\n。parse_strays 照收（E4 各頁皆 0）。不摘要、不改字、不補價格。
無 REG、不寫 ref、notes 一律 []。

價格規則：price/oncePrice 原文有才填；原文未逐項標價 → null（不推導）。
五靈仙術的「第一個～第六個」是原文明列的各次學習價；清微八陣劍「剩下的
每個需要花費 1XP」是原文明列的加購價，皆照原文填，不自行換算。
"""
from __future__ import annotations

import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R  # noqa: E402

SRC = '資源/能量池/'
OUT_DIR = os.path.join(ROOT, 'data', 'nengliangchi')

FULLWIDTH = str.maketrans(
    'ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺ＋０１２３４５６７８９',
    'ABCDEFGHIJKLMNOPQRSTUVWXYZ+0123456789')
LEVEL = r'(?:AA|BB|CC|DD|[DCBAS])'
PRICE_RE = re.compile(r'^' + LEVEL + r'\s*\+?\s*\d+$')
PRICE_OR_XP_RE = re.compile(r'^' + LEVEL + r'\s*\+\s*\d+\s*或\s*\d+XP$')
LABEL_RE = re.compile(r'^\s*([^：:；;]{1,14})\s*[：:]\s*(.*)$')


# ---------------------------------------------------------------------------
# 基本工具
# ---------------------------------------------------------------------------
def clean(t):
    """原文段內 CRLF 合併單空格（不改字）。"""
    return re.sub(r'[ \t]*[\r\n]+[ \t]*', ' ', t).strip()


def strip_prefix(text, label):
    m = re.match(r'^\s*' + re.escape(label) + r'\s*[：:]\s*', text)
    return text[m.end():] if m else text


def must_strip(text, label):
    out = strip_prefix(text, label)
    assert out != text, (label, text[:90])
    return out.strip()


def split_title(text):
    m = re.match(r'^(.+?)[：:]\s*(.*)$', text)
    if m and m.group(1).strip():
        return m.group(1).strip(), (m.group(2).strip() or None)
    return text.strip(), None


def join(parts):
    parts = [p for p in parts if p]
    return '\n\n'.join(parts) if parts else None


def infer_level(price):
    if not price:
        return None
    p = price.translate(FULLWIDTH)
    m = re.match(r'^' + LEVEL + r'(?![A-Za-z0-9])', p.strip())
    return m.group(0) if m else None


class Page:
    def __init__(self, rel):
        self.rel = rel
        raw = R.parse_blocks(SRC + rel)
        self.blocks = [clean(t) for _, _, t in raw]
        self.raw = [t for _, _, t in raw]
        self.spans = [self._line_spans(t, b) for t, b in zip(self.raw, self.blocks)]
        self.strays = R.parse_strays(SRC + rel)
        self.stray_keys = [(a, s) for a, s, _, _ in self.strays]
        self.cover = {}

    def _line_spans(self, raw, blk):
        spans = []
        pos = 0
        for raw_line in raw.replace('\r\n', '\n').replace('\r', '\n').split('\n'):
            s = re.sub(r'[ \t\u3000]+', ' ', raw_line).strip()
            if not s:
                spans.append(None)
                continue
            j = blk.find(s, pos)
            assert j >= 0, (self.rel, s[:60], blk[pos:pos + 100])
            spans.append((j, j + len(s)))
            pos = j + len(s)
        return spans

    def b(self, n):
        return self.blocks[n - 1]

    def ln(self, n, a, b=None):
        if b is None:
            b = a
        sp = [x for x in self.spans[n - 1][a:b + 1] if x]
        if not sp:
            return None
        return self.blocks[n - 1][sp[0][0]:sp[-1][1]]

    def lines(self, n, ids):
        return join([self.ln(n, i) for i in ids])

    def mark(self, a, b, dest):
        if isinstance(a, (list, tuple)):
            nums = a
        else:
            nums = range(a, (b if b is not None else a) + 1)
        for n in nums:
            assert 1 <= n <= len(self.blocks), (self.rel, n)
            self.cover.setdefault(n, [])
            if dest not in self.cover[n]:
                self.cover[n].append(dest)

    def mark_stray(self, anchor, sub, dest):
        key = 's%d+%d' % (anchor, sub)
        self.cover.setdefault(key, [])
        if dest not in self.cover[key]:
            self.cover[key].append(dest)

    def assert_covered(self):
        missing = sorted(set(range(1, len(self.blocks) + 1)) - set(self.cover))
        assert not missing, (self.rel, 'uncovered blocks', missing)
        missing_st = [k for k in self.stray_keys
                      if ('s%d+%d' % k) not in self.cover]
        assert not missing_st, (self.rel, 'uncovered strays', missing_st)

    def coverage_rows(self):
        rows = [(n, self.cover[n]) for n in range(1, len(self.blocks) + 1)]
        for a, s, _, _ in self.strays:
            rows.append(('s%d+%d' % (a, s), self.cover['s%d+%d' % (a, s)]))
        return rows


# ---------------------------------------------------------------------------
# JSON 結構
# ---------------------------------------------------------------------------
def mk_skill(name, level=None, price=None, branch=None, action=None, cost=None,
             dc=None, range_=None, area=None, target=None, duration=None,
             text=None, effect=None, note=None, prerequisite=None,
             produces=None, **extra):
    d = {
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
    d.update(extra)
    return d


def prose_section(title, text):
    assert text, ('empty prose', title)
    return {'kind': 'prose', 'title': title, 'text': text}


def skills_section(title, items):
    assert items
    return {'kind': 'skills', 'title': title, 'items': items}


def doc(pid, name, rel, essence, prerequisite, once_price, summary, sections):
    return {
        'schema': 'uhtrpg-resource/1',
        'id': pid,
        'type': '能量池',
        'name': name,
        'source': SRC + rel,
        'essence': essence,
        'prerequisite': prerequisite,
        'oncePrice': once_price,
        'summary': summary,
        'sections': sections,
        'notes': [],
    }


# 欄位解析：spec = {原文標籤: (欄位名, 模式)}
# 模式 strip=去前綴, keep=保留整段原文；無標籤句歸入目前欄位；若目前欄位是
# 動作/消耗/射程等 meta，則改歸 effect（避免附表被吃進 cost/action）。
def parse_fields(pg, start, end, spec, default='effect', skip=()):
    out = {}
    cur = None
    skip = set(skip)
    for n in range(start + 1, end + 1):
        if n in skip:
            continue
        t = pg.b(n)
        m = LABEL_RE.match(t)
        lab = m.group(1).strip() if m else None
        if lab in spec:
            field, mode = spec[lab]
            if lab == '前提' and cur is not None:
                # 「前提」若出現在效果中段（例：泰山咒法各進化的前提），
                # 屬該效果的一部分，不可升級為技能 prerequisite。
                key = cur if cur not in ('cost', 'action', 'dc', 'range_', 'area',
                                         'target', 'duration') else 'effect'
                out.setdefault(key, []).append(t)
                cur = key
                continue
            if mode == 'keep':
                out.setdefault(field, []).append(t)
            else:
                out.setdefault(field, []).append(m.group(2).strip())
            cur = field
        else:
            key = cur
            if key is None or key in ('cost', 'action', 'dc', 'range_', 'area',
                                      'target', 'duration', 'prerequisite',
                                      'profession', 'power', 'components', 'note'):
                key = default
            out.setdefault(key, []).append(t)
            cur = key
    return {k: join(v) for k, v in out.items()}


def skill_from_fields(name, f, price, level=None, **extra):
    if level is None:
        level = infer_level(price)
    return mk_skill(
        name=name,
        level=level,
        price=price,
        branch=None,
        action=f.get('action'),
        cost=f.get('cost'),
        dc=f.get('dc'),
        range_=f.get('range_'),
        area=f.get('area'),
        target=f.get('target'),
        duration=f.get('duration'),
        text=f.get('text'),
        effect=f.get('effect'),
        note=f.get('note'),
        prerequisite=f.get('prerequisite'),
        profession=f.get('profession'),
        power=f.get('power'),
        components=f.get('components'),
        opposed=f.get('opposed'),
        keywords=f.get('keywords'),
        produces=None,
        **extra)


# ---------------------------------------------------------------------------
# 精神力概述（20 段；prose only）
# ---------------------------------------------------------------------------
def build_jingshenli_gaishu():
    pg = Page('精神力/精神力概述')
    assert pg.b(1) == '精神力天賦', pg.b(1)
    essence = must_strip(pg.b(2), '本質')
    assert essence == '特異本質', essence
    summary = join([must_strip(pg.b(3), '描述')] + [pg.b(n) for n in range(4, 11)])
    secs = [
        prose_section('精神力規則', join([pg.b(n) for n in range(11, 20)])),
        prose_section('精神力的恢復', pg.b(20)),
    ]
    pg.mark(1, 1, 'title')
    pg.mark(2, 2, 'essence')
    pg.mark(3, 10, 'summary')
    pg.mark(11, 19, 'prose:精神力規則')
    pg.mark(20, 20, 'prose:精神力的恢復')
    data = doc('nengliangchi_精神力概述', '精神力概述', '精神力/精神力概述',
               essence, None, None, summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 道力概述（18 段；prose only）
# ---------------------------------------------------------------------------
def build_daoli_gaishu():
    pg = Page('道力/道力概述')
    assert pg.b(1) == '道力', pg.b(1)
    summary = join([pg.b(n) for n in range(2, 10)])
    secs = [prose_section('道術', join([pg.b(n) for n in range(10, 19)]))]
    pg.mark(1, 1, 'title')
    pg.mark(2, 9, 'summary')
    pg.mark(10, 18, 'prose:道術')
    data = doc('nengliangchi_道力概述', '道力概述', '道力/道力概述',
               None, None, None, summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 五靈仙術（323 段；prose + 5 系 × 6 skills）
# ---------------------------------------------------------------------------
WULING_PRICES = ['D+500', 'DD+1000', 'C+2000', 'CC+3000', 'B+4500', 'BB+6000']
WULING_SPEC = {
    '消耗': ('cost', 'strip'),
    '射程': ('range_', 'strip'),
    '動作': ('action', 'strip'),
    '範圍': ('area', 'strip'),
    '目標': ('target', 'strip'),
    '持續': ('duration', 'strip'),
    '描述': ('text', 'strip'),
    '效果': ('effect', 'strip'),
    '特殊': ('note', 'keep'),
}


def build_wuling():
    pg = Page('道力/五靈仙術')
    pre = must_strip(pg.b(2), '前提')
    summary = pg.b(3)
    secs = [prose_section('五靈仙術', join([pg.b(n) for n in range(4, 20)]))]
    pg.mark(1, 1, 'title')
    pg.mark(2, 2, 'prerequisite')
    pg.mark(3, 3, 'summary')
    pg.mark(4, 19, 'prose:五靈仙術')

    groups = [
        ('水系', 20, [21, 31, 41, 55, 65, 74], 86),
        ('火系', 86, [87, 96, 105, 114, 125, 138], 147),
        ('雷系', 147, [148, 157, 166, 175, 185, 195], 204),
        ('風系', 204, [205, 214, 224, 234, 243, 252], 261),
        ('土系', 261, [262, 272, 285, 294, 304, 314], 324),
    ]
    for title, head, starts, stop in groups:
        h, _ = split_title(pg.b(head))
        assert h == title, (head, h)
        pg.mark(head, head, 'skills:' + title + ' title')
        items = []
        ends = [starts[i + 1] - 1 for i in range(len(starts) - 1)] + [stop - 1]
        for i, (s, e) in enumerate(zip(starts, ends)):
            name = pg.b(s)
            f = parse_fields(pg, s, e, WULING_SPEC)
            price = WULING_PRICES[i]
            items.append(skill_from_fields(name, f, price))
            pg.mark(s, e, 'skill:' + name)
        secs.append(skills_section(title, items))

    data = doc('nengliangchi_五靈仙術', '五靈仙術', '道力/五靈仙術',
               None, pre, None, summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 伏魔真訣（339 段；本體頁 prose + 技能樹 25 skills）
# ---------------------------------------------------------------------------
FUMO_SPEC = {
    '威力值': ('power', 'strip'),
    '價格': ('price', 'strip'),
    '動作': ('action', 'strip'),
    '能耗': ('cost', 'strip'),
    '成分': ('components', 'strip'),
    '射程': ('range_', 'strip'),
    '目標': ('target', 'strip'),
    '範圍': ('area', 'strip'),
    '持續': ('duration', 'strip'),
    '描述': ('text', 'strip'),
    '效果': ('effect', 'strip'),
    '研發': ('note', 'keep'),
    '前提': ('prerequisite', 'strip'),
}


def build_fumo():
    pg = Page('道力/伏魔真訣')
    essence = must_strip(pg.b(2), '本質')
    once = must_strip(pg.b(3), '價格')
    assert essence == '魔幻本質' and once == 'D+1000', (essence, once)
    secs = [prose_section('伏魔真訣', join([pg.b(n) for n in range(2, 26)]))]
    pg.mark(1, 1, 'title')
    pg.mark(2, 2, 'essence')
    pg.mark(3, 3, 'oncePrice')
    pg.mark(4, 25, 'prose:伏魔真訣')
    pg.mark(26, 26, 'skills:伏魔真訣技能樹 title')

    starts = [27, 41, 55, 69, 83, 98, 112, 123, 134, 145, 162, 171,
              179, 195, 203, 212, 219, 234, 248, 263, 277, 282, 298,
              313, 327]
    ends = [s - 1 for s in starts[1:]] + [339]
    items = []
    for s, e in zip(starts, ends):
        name = pg.b(s)
        f = parse_fields(pg, s, e, FUMO_SPEC)
        price = f.pop('price')
        assert price, (name, price)
        items.append(skill_from_fields(name, f, price))
        pg.mark(s, e, 'skill:' + name)
    secs.append(skills_section('伏魔真訣技能樹', items))

    data = doc('nengliangchi_伏魔真訣', '伏魔真訣', '道力/伏魔真訣',
               essence, None, once, '', secs)
    return pg, data


# ---------------------------------------------------------------------------
# 基礎道術（370 段；通則 prose + 4 級價目 prose + 4 級 skills）
# ---------------------------------------------------------------------------
JICHU_SPEC = {
    '專業': ('profession', 'strip'),
    '威力值': ('power', 'strip'),
    '價格': ('price', 'strip'),
    '動作': ('action', 'strip'),
    '能耗': ('cost', 'strip'),
    '消耗': ('cost', 'strip'),
    '成分': ('components', 'strip'),
    '射程': ('range_', 'strip'),
    '目標': ('target', 'strip'),
    '範圍': ('area', 'strip'),
    '持續': ('duration', 'strip'),
    '描述': ('text', 'strip'),
    '效果': ('effect', 'strip'),
    '增幅': ('effect', 'keep'),
    '增副': ('effect', 'keep'),
    '升階': ('effect', 'keep'),
    '可選': ('effect', 'keep'),
    '進化': ('effect', 'keep'),
    '被動': ('effect', 'keep'),
    '特殊': ('note', 'keep'),
    '前提': ('prerequisite', 'strip'),
}


def build_jichu():
    pg = Page('道力/基礎道術')
    title, body = split_title(pg.b(1))
    assert title == '基礎道術' and body, pg.b(1)
    secs = [prose_section(title, body)]
    pg.mark(1, 1, 'prose:基礎道術')

    groups = [
        ('D 級道術', 'D 級道術清單', 2, 139,
         [3, 17, 31, 41, 51, 64, 72, 80, 88, 98, 112], 'D+500'),
        ('C 級道術', 'C 級道術清單', 139, 224,
         [140, 149, 160, 170, 177, 184, 191, 198, 206, 216], 'C+1000'),
        ('B 級道術', 'B 級道術清單', 224, 314,
         [225, 235, 240, 252, 260, 267, 283, 295, 303], 'B+2000'),
        ('A 級道術', 'A 級道術清單', 314, 371,
         [315, 323, 332, 340, 349, 363], 'A+4000'),
    ]
    for ptitle, stitle, head, stop, starts, default_price in groups:
        h, hbody = split_title(pg.b(head))
        assert h == ptitle and hbody, (head, h, hbody)
        secs.append(prose_section(ptitle, hbody))
        pg.mark(head, head, 'prose:' + ptitle + ' price')
        ends = [s - 1 for s in starts[1:]] + [stop - 1]
        items = []
        for s, e in zip(starts, ends):
            name = pg.b(s)
            f = parse_fields(pg, s, e, JICHU_SPEC)
            price = f.pop('price', None) or default_price
            items.append(skill_from_fields(name, f, price))
            pg.mark(s, e, 'skill:' + name)
        secs.append(skills_section(stitle, items))

    data = doc('nengliangchi_基礎道術', '基礎道術', '道力/基礎道術',
               None, None, None, '', secs)
    return pg, data


# ---------------------------------------------------------------------------
# 文策（21 段；prose + 2 skills）
# ---------------------------------------------------------------------------
WENCE_SPEC = {
    '前提': ('prerequisite', 'strip'),
    '消耗': ('cost', 'strip'),
    '動作': ('action', 'strip'),
    '射程': ('range_', 'strip'),
    '範圍': ('area', 'strip'),
    '持續': ('duration', 'strip'),
    '描述': ('text', 'strip'),
    '效果': ('effect', 'strip'),
}


def build_wence():
    pg = Page('道力/文策')
    summary = pg.b(2)
    pre = '道力必須至少達到天師水準，感知和風度不得低於 11 。'
    assert pre in pg.b(3), pg.b(3)
    secs = [prose_section('道術・文策', pg.b(3))]
    pg.mark(1, 1, 'title')
    pg.mark(2, 2, 'summary')
    pg.mark(3, 3, 'prose:道術・文策')

    # b4/b13 內以 <br> 分行：名稱＋價格
    starts = [4, 13]
    ends = [12, 21]
    prices = ['A+6000', 'A+9000']
    items = []
    for s, e, price in zip(starts, ends, prices):
        name = pg.ln(s, 0)
        assert pg.ln(s, 1) == price, (s, pg.ln(s, 1), price)
        f = parse_fields(pg, s, e, WENCE_SPEC)
        items.append(skill_from_fields(name, f, price))
        pg.mark(s, e, 'skill:' + name)
    secs.append(skills_section('文策', items))

    data = doc('nengliangchi_文策', '文策', '道力/文策',
               None, pre, None, summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 清微八陣劍（25 段；本體頁 prose + 8 卦象 skills）
# ---------------------------------------------------------------------------
def build_qingwei():
    pg = Page('道力/清微八陣劍')
    essence = must_strip(pg.b(2), '本質')
    pre = must_strip(pg.b(3), '前提')
    once = must_strip(pg.b(4), '價格')
    summary = must_strip(pg.b(11), '描述')
    assert essence == '魔幻本質' and pre == '擁有道力' and once == 'D+1000', \
        (essence, pre, once)

    secs = [prose_section('清微八陣劍', join(
        [pg.b(n) for n in list(range(5, 11)) + [12, 13, 14, 15, 24, 25]]))]
    pg.mark(1, 1, 'title')
    pg.mark(2, 2, 'essence')
    pg.mark(3, 3, 'prerequisite')
    pg.mark(4, 4, 'oncePrice')
    pg.mark(5, 10, 'prose:清微八陣劍')
    pg.mark(11, 11, 'summary')
    pg.mark(12, 15, 'prose:清微八陣劍')
    pg.mark(24, 25, 'prose:清微八陣劍')

    items = []
    for n in range(16, 24):
        name, body = split_title(pg.b(n))
        assert body, (n, pg.b(n))
        items.append(mk_skill(name=name, level=None, price='1XP', text=body))
        pg.mark(n, n, 'skill:' + name)
    secs.append(skills_section('卦象', items))

    data = doc('nengliangchi_清微八陣劍', '清微八陣劍', '道力/清微八陣劍',
               essence, pre, once, summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 禾山經（187 段；rules prose + 11 法器 skills）
# ---------------------------------------------------------------------------
HESHAN_SPEC = {
    '專業': ('profession', 'strip'),
    '威力': ('power', 'strip'),
    '射程': ('range_', 'strip'),
    '範圍': ('area', 'strip'),
    '持續': ('duration', 'strip'),
}


def build_heshan():
    pg = Page('道力/禾山經')
    secs = [prose_section('禾山經法器煉製', join([pg.b(n) for n in range(2, 17)]))]
    pg.mark(1, 1, 'title')
    pg.mark(2, 16, 'prose:禾山經法器煉製')
    pg.mark(17, 17, 'skills:法器詳述 title')

    starts = [18, 30, 44, 60, 76, 95, 106, 121, 133, 152, 171]
    ends = [s - 1 for s in starts[1:]] + [187]
    items = []
    for s, e in zip(starts, ends):
        raw_name = pg.b(s)
        name = must_strip(raw_name, '名稱') if raw_name.startswith('名稱') else raw_name
        price_raw = must_strip(pg.b(s + 1), '價格')
        m = re.match(r'^' + LEVEL + r'\s*\+\s*\d+', price_raw)
        assert m, (name, price_raw)
        price = m.group(0)
        rest = price_raw[m.end():].strip()
        f = parse_fields(pg, s, e, HESHAN_SPEC, skip={s + 1})
        if rest:
            f['note'] = rest
        item = skill_from_fields(name, f, price)
        items.append(item)
        pg.mark(s, e, 'skill:' + name)
    secs.append(skills_section('法器詳述', items))

    data = doc('nengliangchi_禾山經', '禾山經', '道力/禾山經',
               None, None, None, '', secs)
    return pg, data


# ---------------------------------------------------------------------------
# 符咒之術（122 段；本體頁 prose + 16 skills）
# ---------------------------------------------------------------------------
FUZHOU_SPEC = {
    '繪製 DC': ('dc', 'strip'),
    '消耗': ('cost', 'strip'),
    '效果': ('effect', 'strip'),
    '增幅': ('effect', 'keep'),
    '進化': ('note', 'keep'),
}


def build_fuzhou():
    pg = Page('道力/符咒之術')
    once = pg.b(2)
    summary = join([pg.b(3), pg.b(4)])
    secs = [prose_section('符咒之術', join([pg.b(n) for n in range(5, 16)]))]
    pg.mark(1, 1, 'title')
    pg.mark(2, 2, 'oncePrice')
    pg.mark(3, 4, 'summary')
    pg.mark(5, 15, 'prose:符咒之術')

    starts = [16, 21, 28, 33, 38, 45, 52, 58, 64, 70, 76, 82, 88, 94, 101, 116]
    ends = [s - 1 for s in starts[1:]] + [122]
    items = []
    for s, e in zip(starts, ends):
        name = pg.b(s)
        price = pg.b(s + 1)
        f = parse_fields(pg, s, e, FUZHOU_SPEC, skip={s + 1})
        items.append(skill_from_fields(name, f, price))
        pg.mark(s, e, 'skill:' + name)
    secs.append(skills_section('符咒之術', items))

    data = doc('nengliangchi_符咒之術', '符咒之術', '道力/符咒之術',
               None, None, once, summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 道士（414 段；4 階段 skills + 九字真言 prose/skills + 九字印 prose/skills）
# ---------------------------------------------------------------------------
ZHENYAN_SPEC = {
    '價格': ('price', 'strip'),
    '動作': ('action', 'strip'),
    '描述': ('text', 'strip'),
    '效果': ('effect', 'strip'),
    '升級': ('effect', 'keep'),
    '特殊': ('note', 'keep'),
}


def build_daoshi():
    pg = Page('道力/道士')
    secs = []

    # 四階段
    stages = [1, 7, 11, 15]
    sends = [6, 10, 14, 19]
    items = []
    for s, e in zip(stages, sends):
        m = re.match(r'^(.+?)\s+(' + LEVEL + r'\s*\+\s*\d+)$', pg.b(s))
        assert m, pg.b(s)
        name, price = m.group(1), m.group(2)
        pre = None
        texts = []
        for n in range(s + 1, e + 1):
            t = pg.b(n)
            if t.startswith('前提'):
                pre = must_strip(t, '前提')
            else:
                texts.append(t)
        items.append(mk_skill(name=name, level=infer_level(price), price=price,
                              text=join(texts), prerequisite=pre))
        pg.mark(s, e, 'skill:' + name)
    secs.append(skills_section('道士強化', items))

    # 道門九字真言通則
    secs.append(prose_section('道門九字真言', join([pg.b(n) for n in range(21, 27)])))
    pg.mark(20, 26, 'prose:道門九字真言')
    starts = [27, 42, 59, 71, 83, 97, 109, 121, 134]
    ends = [s - 1 for s in starts[1:]] + [143]
    items = []
    for s, e in zip(starts, ends):
        name = pg.b(s)
        f = parse_fields(pg, s, e, ZHENYAN_SPEC)
        price = f.pop('price')
        items.append(skill_from_fields(name, f, price))
        pg.mark(s, e, 'skill:' + name)
    secs.append(skills_section('九字真言', items))

    # 九字印通則
    secs.append(prose_section('九字印通則', join([pg.b(n) for n in range(145, 153)])))
    pg.mark(144, 152, 'prose:九字印通則')
    starts = [153, 175, 201, 238, 261, 292, 329, 354, 391]
    ends = [s - 1 for s in starts[1:]] + [414]
    items = []
    for s, e in zip(starts, ends):
        name = pg.b(s)
        price = None
        desc_n = None
        for n in range(s + 1, e + 1):
            if pg.b(n).startswith('價格'):
                price = must_strip(pg.b(n), '價格')
            if pg.b(n).startswith('描述'):
                desc_n = n
        assert price and desc_n, (name, price, desc_n)
        desc = must_strip(pg.b(desc_n), '描述')
        rest = []
        for n in range(s + 1, e + 1):
            if n == desc_n or pg.b(n).startswith('價格'):
                continue
            rest.append(pg.b(n))
        items.append(mk_skill(name=name, level=infer_level(price), price=price,
                              text=desc, effect=join(rest)))
        pg.mark(s, e, 'skill:' + name)
    secs.append(skills_section('九字印', items))

    data = doc('nengliangchi_道士', '道士', '道力/道士',
               None, None, None, '', secs)
    return pg, data


# ---------------------------------------------------------------------------
# 電磁力（79 段；強者境界各階段／能力 skills）
# ---------------------------------------------------------------------------
def build_dianci():
    pg = Page('電磁力')
    summary = join([pg.b(n) for n in range(2, 7)])
    pg.mark(1, 1, 'title')
    pg.mark(2, 6, 'summary')

    starts = [7, 11, 16, 20, 24, 28, 33, 37, 41, 45, 49, 52, 56, 60, 65, 74, 78]
    ends = [s - 1 for s in starts[1:]] + [79]
    stage_info = {
        7: ('500', None),
        11: ('D600', 'D'),
        28: ('同 C 級血統', 'C'),
        45: ('B+4000', 'B'),
        65: ('S+22000', 'S'),
    }
    items = []
    for s, e in zip(starts, ends):
        name = pg.b(s)
        price = level = None
        skip = set()
        if s in (45, 65):
            name, price = split_embedded_name_price(name)
            level = infer_level(price)
            assert s not in (45, 65) or (name and price), (s, pg.b(s))
        elif s in stage_info:
            price, level = stage_info[s]
            skip.add(s + 1)
        pre = None
        texts = []
        for n in range(s + 1, e + 1):
            if n in skip:
                continue
            t = pg.b(n)
            if t.startswith('前提'):
                pre = must_strip(t, '前提')
            else:
                texts.append(t)
        items.append(mk_skill(name=name, level=level, price=price,
                              text=join(texts), prerequisite=pre))
        pg.mark(s, e, 'skill:' + name)
    secs = [skills_section('強者境界', items)]

    data = doc('nengliangchi_電磁力', '電磁力', '電磁力',
               None, None, None, summary, secs)
    return pg, data


def split_embedded_name_price(text):
    m = re.match(r'^(.+?)\s+((?:AA|BB|CC|DD|[DCBAS])\s*\+\s*\d+)$', text)
    assert m, text
    return m.group(1).strip(), m.group(2).strip()


# ---------------------------------------------------------------------------
# 殺意之波動（81 段；本體 prose + 7 skills）
# ---------------------------------------------------------------------------
SHAYI_SPEC = {
    '使用時間': ('action', 'strip'),
    '意志 DC': ('dc', 'strip'),
    '特別': ('note', 'keep'),
    '增幅': ('effect', 'keep'),
}


def build_shayi():
    pg = Page('靈力/殺意之波動')
    # 為兼容路徑：Page 位於 靈力/
    m = re.match(r'^(.+?)\s+(D\+2000)$', pg.b(1))
    assert m, pg.b(1)
    once = m.group(2)
    pre = must_strip(pg.b(5), '前提')
    summary = join([pg.b(n) for n in range(2, 5)])
    secs = [prose_section('殺意之波動', join([pg.b(n) for n in range(6, 22)]))]
    pg.mark(1, 1, 'name/oncePrice')
    pg.mark(2, 4, 'summary')
    pg.mark(5, 5, 'prerequisite')
    pg.mark(6, 21, 'prose:殺意之波動')

    starts = [22, 28, 37, 44, 50, 65, 76]
    ends = [s - 1 for s in starts[1:]] + [81]
    items = []
    for s, e in zip(starts, ends):
        name = pg.b(s)
        price = pg.b(s + 1)
        f = parse_fields(pg, s, e, SHAYI_SPEC, default='text', skip={s + 1})
        items.append(skill_from_fields(name, f, price))
        pg.mark(s, e, 'skill:' + name)
    secs.append(skills_section('殺意之波動技能', items))

    data = doc('nengliangchi_殺意之波動', '殺意之波動', '靈力/殺意之波動',
               None, pre, once, summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 檢核
# ---------------------------------------------------------------------------
BAD_RE = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|'
                    r'原文無此欄|自檢|段號|節錄')
BAD_RE_FULL = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|'
                         r'原文無此欄|自檢|段號|節錄|REG')
SKIP_PATHS = {'id', 'schema', 'source', 'type', 'name'}
SKIP_SUFFIX = ('.title', '.kind', '.level', '.branch')


def audit(data, pg):
    pg.assert_covered()
    assert data['notes'] == []
    hay = list(pg.blocks) + [t for _, _, _, t in pg.strays]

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
                'not source substring', data['id'], path, part[:120])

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
    blob = json.dumps(data, ensure_ascii=False)
    assert not BAD_RE_FULL.search(blob), ('regex hit in json', data['id'],
                                          BAD_RE_FULL.search(blob).group(0))
    assert '"ref"' not in blob, (data['id'], 'has ref')

    nskills = 0
    for s in data['sections']:
        if s['kind'] != 'skills':
            continue
        items = s['items']
        nskills += len(items)
        for it in items:
            if it.get('price') is not None:
                assert it['price'] in ' '.join(hay), (
                    data['id'], 'price not in source', it['name'], it['price'])
                if infer_level(it['price']) is not None:
                    assert it['level'] == infer_level(it['price']), (
                        data['id'], it['name'], it['price'], it['level'])
            for f in ('action', 'cost', 'dc', 'range', 'area', 'target',
                      'duration', 'profession', 'power', 'components',
                      'opposed', 'keywords', 'prerequisite'):
                v = it.get(f)
                if v:
                    for part in v.split('\n\n'):
                        assert part.strip() in ' '.join(hay), (
                            data['id'], 'meta not in source', it['name'], f,
                            v[:80])
            assert it['name'] in ' '.join(hay), (
                data['id'], 'skill name not in source', it['name'])
        for a, b in zip(items, items[1:]):
            for f in ('text', 'effect', 'note'):
                for para in (a.get(f) or '').split('\n\n'):
                    p = para.strip()
                    assert p not in (b['name'], b['name'] + '：',
                                     b['name'] + ':'), (
                        data['id'], 'next skill title eaten', a['name'], f,
                        b['name'])
    return nskills


def stats_of(data):
    c = {'levels': 0, 'features': 0, 'skills': 0, 'prose': 0}
    for s in data['sections']:
        if s['kind'] == 'levels':
            c['levels'] += len(s['rows'])
        elif s['kind'] in ('features', 'skills'):
            c[s['kind']] += len(s['items'])
        elif s['kind'] == 'prose':
            c['prose'] += 1
    return c


def dump_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


BUILDERS = [
    ('nengliangchi_精神力概述', build_jingshenli_gaishu),
    ('nengliangchi_五靈仙術', build_wuling),
    ('nengliangchi_伏魔真訣', build_fumo),
    ('nengliangchi_基礎道術', build_jichu),
    ('nengliangchi_文策', build_wence),
    ('nengliangchi_清微八陣劍', build_qingwei),
    ('nengliangchi_禾山經', build_heshan),
    ('nengliangchi_符咒之術', build_fuzhou),
    ('nengliangchi_道力概述', build_daoli_gaishu),
    ('nengliangchi_道士', build_daoshi),
    ('nengliangchi_電磁力', build_dianci),
    ('nengliangchi_殺意之波動', build_shayi),
]


def main():
    results = []
    for pid, fn in BUILDERS:
        pg, data = fn()
        assert data['id'] == pid, (data['id'], pid)
        audit(data, pg)
        out = os.path.join(OUT_DIR, pid + '.json')
        dump_json(out, data)
        st = stats_of(data)
        rec = {
            'id': pid, 'blocks': len(pg.blocks), 'strays': len(pg.strays),
            'levels': st['levels'], 'features': st['features'],
            'skills': st['skills'], 'prose': st['prose'],
            'summary': len(data['summary'] or ''),
            'sections': len(data['sections']),
            'coverage': pg.coverage_rows(),
        }
        results.append(rec)
        print('built', pid, {k: v for k, v in rec.items()
                             if k != 'coverage'})
    print('TOTAL', len(results))
    with io.open(os.path.join(os.environ.get('TEMP', '.'), 'nengliangchi_e4_stats.json'),
                 'w', encoding='utf-8', newline='\n') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
