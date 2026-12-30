# -*- coding: utf-8 -*-
"""能量池 E1 批次建檔：Resource parse_blocks → data/nengliangchi/<id>.json

11 檔：佛力、內力心法、內力概述、通用武學、劍氣、妖力概述、妖力通用技能、
        念力、恥力、星辰力、仙術。

玩家文字一律取自原文 blocks（build.rule_digest.parse_blocks）或同一 block
內以 <br> 分行之原文行；只去欄位前綴，原文段內換行合併單空格，段落之間
\\n\\n。parse_strays 的游離文字（念力 3 段）照收。不摘要、不改字、不補價格。
無 REG、不寫 ref、notes 一律 []。

規則：price/oncePrice 原文有才填（如佛力「D 600」照原樣保留，不改成 D+600）；
原文無價 → null。level 依原文價格字樣（無 → null）。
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

SRC = '資源/能量池/'
OUT_DIR = os.path.join(ROOT, 'data', 'nengliangchi')

FULLWIDTH = str.maketrans(
    'ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺ＋０１２３４５６７８９',
    'ABCDEFGHIJKLMNOPQRSTUVWXYZ+0123456789')

LEVEL = r'(?:AA|BB|CC|DD|[DCBAS])'
PRICE_RE = re.compile(r'^' + LEVEL + r'\s*(?:\+\s*)?\d+$')
PRICE_IN_TEXT = r'(' + LEVEL + r'\s*\+\s*\d+)'
NAME_PRICE_SPACE = re.compile(r'^(.+?)\s+' + PRICE_IN_TEXT + r'$')
NAME_PRICE_COLON = re.compile(r'^(.+?)\s*[︰:]\s*' + PRICE_IN_TEXT + r'$')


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


def split_parenthetical_name(text):
    m = re.match(r'^(.+?)（前提：(.+?)）\s*$', text)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    return text.strip(), None


def name_price_space(text):
    m = NAME_PRICE_SPACE.match(text)
    assert m, text
    return m.group(1).strip(), m.group(2).strip()


def name_price_colon(text):
    m = NAME_PRICE_COLON.match(text)
    assert m, text
    return m.group(1).strip(), m.group(2).strip()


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

    def stray(self, anchor, sub):
        for a, s, _, t in self.strays:
            if a == anchor and s == sub:
                return t
        raise KeyError((self.rel, anchor, sub))

    def mark(self, a, b, dest):
        if isinstance(a, (list, tuple)):
            nums = a
        else:
            nums = range(a, b + 1)
        for n in nums:
            assert 1 <= n <= len(self.blocks), (self.rel, n)
            self.cover.setdefault(n, [])
            if dest not in self.cover[n]:
                self.cover[n].append(dest)

    def mark_stray(self, anchor, sub, dest):
        self.cover.setdefault('s%d+%d' % (anchor, sub), [])
        if dest not in self.cover['s%d+%d' % (anchor, sub)]:
            self.cover['s%d+%d' % (anchor, sub)].append(dest)

    def assert_covered(self):
        missing = sorted(set(range(1, len(self.blocks) + 1)) - set(self.cover))
        assert not missing, (self.rel, 'uncovered blocks', missing)
        missing_st = [k for k in self.stray_keys
                      if ('s%d+%d' % k) not in self.cover]
        assert not missing_st, (self.rel, 'uncovered strays', missing_st)

    def coverage_rows(self):
        rows = []
        for n in range(1, len(self.blocks) + 1):
            rows.append((n, self.cover[n]))
        for a, s, _, _ in self.strays:
            rows.append(('s%d+%d' % (a, s), self.cover['s%d+%d' % (a, s)]))
        return rows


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
    return {'kind': 'prose', 'title': title, 'text': text}


def skills_section(title, items):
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


def parse_fields(pg, start, end, spec):
    """start 為技能名稱 block；解析 start+1..end 的欄位標籤。
    spec: raw label -> (field, mode)；mode='strip' 去前綴、'keep' 保留整段原文。
    無標籤的續行歸入當前欄位。回傳 field -> 以 \\n\\n 連接的字串。
    """
    out = {}
    cur = None
    for n in range(start + 1, end + 1):
        t = pg.b(n)
        m = re.match(r'^([^：:；;]{1,6})[：:；;]\s*(.*)$', t)
        if m and m.group(1).strip() in spec:
            lab = m.group(1).strip()
            key, mode = spec[lab]
            cur = key
            out.setdefault(key, [])
            if mode == 'keep':
                out[key].append(t)
            else:
                val = m.group(2).strip()
                if val:
                    out[key].append(val)
        else:
            assert cur, ('orphan line', pg.rel, n, t[:60])
            out[cur].append(t)
    return {k: join(v) for k, v in out.items()}


def make_skill_from_fields(name, fields):
    return mk_skill(
        name=name, level=infer_level(fields.get('price')),
        price=fields.get('price'), action=fields.get('action'),
        cost=fields.get('cost'), range_=fields.get('range'),
        area=fields.get('area'), target=fields.get('target'),
        duration=fields.get('duration'), text=fields.get('text'),
        effect=fields.get('effect'), note=fields.get('note'),
        prerequisite=fields.get('prerequisite'),
        **{k: fields[k] for k in ('profession', 'power', 'components',
                                  'opposed', 'keywords') if fields.get(k)})


# ---------------------------------------------------------------------------
# 佛力（315 段；本體規則＋明王／六神通／大手印／拙火定／九字真言）
# ---------------------------------------------------------------------------
NINE_SPEC = {
    '消耗': ('cost', 'strip'), '動作': ('action', 'strip'),
    '射程': ('range', 'strip'), '目標': ('target', 'strip'),
    '描述': ('text', 'strip'), '效果': ('effect', 'strip'),
    '手印': ('note', 'keep'), '咒語': ('note', 'keep'),
    '額外': ('note', 'keep'),
}


def build_foli():
    pg = Page('佛力')
    summary = pg.b(1)
    pg.mark(1, 1, 'summary')
    root_pre = must_strip(pg.b(2), '四皈依')
    pg.mark(2, 2, 'prose:四皈依')
    secs = [prose_section('四皈依', root_pre)]

    pg.mark(3, 3, 'prose:具有以下功能 title')
    pg.mark(4, 14, 'prose:具有以下功能')
    secs.append(prose_section('具有以下功能',
                              join([pg.b(n) for n in range(4, 15)])))

    # 明王本尊價格表
    pg.mark(15, 15, 'prose:明王本尊 title')
    pg.mark(16, 19, 'prose:明王本尊')
    secs.append(prose_section('明王本尊',
                              join([pg.b(n) for n in range(16, 20)])))

    # 愛染明王（D 600）
    a, b = 20, 28
    nm, pre_a = split_parenthetical_name(pg.b(a))
    assert (nm, pre_a) == ('愛染明王變化', '四皈依'), pg.b(a)
    it = mk_skill(
        name=nm, level=infer_level('D 600'), price='D 600',
        prerequisite=pre_a, text=must_strip(pg.b(21), '描述'),
        effect=join([must_strip(pg.b(22), '效果')]
                    + [pg.b(n) for n in range(23, 29)]))
    pg.mark(a, b, 'skill:' + nm)
    secs.append(skills_section('明王本尊', [it]))

    # 四大明王
    pg.mark(29, 29, 'prose:四大明王變化')
    secs.append(prose_section('四大明王變化', pg.b(29)))
    pre4 = split_parenthetical_name(pg.b(29))[1]
    assert pre4, pg.b(29)

    def mingwang(nm, price, a, b, prereq, text=None, first_effect=None):
        if first_effect:
            eff = join([must_strip(pg.b(a), first_effect)]
                       + [pg.b(n) for n in range(a + 1, b + 1)])
        else:
            eff = join([pg.b(n) for n in range(a, b + 1)])
        pg.mark(a if text is None else a - 1, b, 'skill:' + nm)
        return mk_skill(name=nm, level=infer_level(price), price=price,
                        prerequisite=prereq, text=text, effect=eff)

    four = [
        mingwang('大輪明王變化', 'C 1500', 30, 38, pre4, None),
        mingwang('馬頭明王變化', 'C 1500', 39, 46, pre4, None),
        mingwang('無能勝明王變化', 'C 1500', 47, 56, pre4, None),
        mingwang('步擲明王變化', 'C 1500', 57, 66, pre4, None),
    ]
    secs.append(skills_section('四大明王變化', four))

    pg.mark(67, 68, 'prose:切換明王變化')
    secs.append(prose_section('切換明王變化', join([pg.b(67), pg.b(68)])))

    pg.mark(69, 69, 'prose:五大明王變化')
    secs.append(prose_section('五大明王變化', pg.b(69)))
    pre5 = split_parenthetical_name(pg.b(69))[1]
    assert pre5, pg.b(69)
    five = [
        mingwang('不動明王', 'B 3000', 70, 84, pre5, None),
        mingwang('降三世明王', 'B 3000', 85, 94, pre5, None),
        mingwang('軍荼利明王', 'B 3000', 95, 99, pre5, None),
        mingwang('大威德明王', 'B 3000', 100, 103, pre5, None),
        mingwang('金剛夜叉明王', 'B 3000', 104, 117, pre5, None),
    ]
    secs.append(skills_section('五大明王變化', five))

    pg.mark(118, 119, 'prose:切換明王變化')
    secs.append(prose_section('切換明王變化', join([pg.b(118), pg.b(119)])))

    # 孔雀明王（A 10000）
    nm, pre_k = split_parenthetical_name(pg.b(120))
    assert nm == '孔雀明王變化', nm
    it = mk_skill(
        name=nm, level=infer_level('A 10000'), price='A 10000',
        prerequisite=pre_k,
        effect=join([pg.b(n) for n in range(121, 131)]))
    pg.mark(120, 130, 'skill:' + nm)
    secs.append(skills_section('孔雀明王變化', [it]))

    pg.mark(131, 132, 'prose:切換明王變化')
    secs.append(prose_section('切換明王變化', join([pg.b(131), pg.b(132)])))

    # 佛家六神通（每個 B+4000）
    pg.mark(133, 133, 'prose:佛家六神通規則')
    pg.mark(134, 134, 'prose:佛家六神通規則')
    secs.append(prose_section('佛家六神通規則',
                              join([pg.b(133), pg.b(134)])))
    starts = [135, 139, 143, 147, 151, 155]
    names = ['神境通', '天眼通', '天耳通', '他心通', '宿命通', '漏盡通']
    powers = []
    for s, nm in zip(starts, names):
        e = s + 3
        nm_src = pg.b(s).rstrip('：:').strip()
        assert nm_src == nm, (nm_src, nm)
        pre = must_strip(pg.b(s + 1), '前提')
        powers.append(mk_skill(
            name=nm, level='B', price='B+4000', prerequisite=pre,
            text=pg.b(s + 2), effect=must_strip(pg.b(s + 3), '效果')))
        pg.mark(s, e, 'skill:' + nm)
    secs.append(skills_section('佛家六神通', powers))

    # 大手印
    pg.mark(159, 159, 'skills:大手印 title')
    mudras = []

    def mudra(nm, price, a, b, has_pre, has_note=False):
        pre = must_strip(pg.b(a + 1), '前提') if has_pre else None
        p = a + 2 if has_pre else a + 1
        pg.mark(a, b, 'skill:' + nm)
        mudras.append(mk_skill(
            name=nm, level=infer_level(price), price=price,
            prerequisite=pre, text=pg.b(p),
            effect=pg.b(p + 1),
            note=pg.b(p + 2) if has_note else None))

    nm, price = name_price_space(pg.b(160))
    assert nm == '無畏印', nm
    mudra(nm, price, 160, 162, False)
    nm, price = name_price_space(pg.b(163))
    assert nm == '願印', nm
    mudra(nm, price, 163, 167, True, has_note=True)
    nm, price = name_price_space(pg.b(168))
    assert nm == '觸地印', nm
    mudra(nm, price, 168, 171, True)
    nm, price = name_price_space(pg.b(172))
    assert nm == '說法印', nm
    mudra(nm, price, 172, 175, True)
    nm, price = name_price_space(pg.b(176))
    assert nm == '禪定印', nm
    mudra(nm, price, 176, 179, True)
    secs.append(skills_section('大手印', mudras))

    # 拙火定：五相
    pg.mark(180, 180, 'prose:拙火定 title')
    pg.mark(181, 183, 'prose:拙火定')
    secs.append(prose_section('拙火定',
                              join([pg.b(181), pg.b(182), pg.b(183)])))
    starts = [184, 187, 191, 195, 199]
    names = ['煙霧相', '陽焰相', '螢火相', '燈焰相', '無雲青天相']
    phases = []
    for s, nm in zip(starts, names):
        nm_src, price = name_price_colon(pg.b(s))
        assert nm_src == nm, (nm_src, nm)
        has_pre = s != 184
        pre = must_strip(pg.b(s + 1), '前提') if has_pre else None
        p = s + 2 if has_pre else s + 1
        phases.append(mk_skill(
            name=nm, level=infer_level(price), price=price,
            prerequisite=pre, text=pg.b(p),
            effect=pg.b(p + 1)))
        pg.mark(s, p + 1, 'skill:' + nm)
    secs.append(skills_section('拙火五相', phases))

    # 拙火八功德
    pg.mark(203, 203, 'prose:拙火八功德')
    secs.append(prose_section('拙火八功德', pg.b(203)))
    starts = [204, 206, 208, 210, 212, 214, 216, 218]
    names = ['牢精', '潤澤', '暖盛', '輕安', '不顯', '潔淨', '不見', '無礙']
    merits = []
    for s, nm in zip(starts, names):
        txt = pg.b(s)
        m = re.match(r'^(.+?)\s*[︰:]\s*(.+)$', txt)
        assert m and m.group(1).strip() == nm, (txt[:40], nm)
        merits.append(mk_skill(
            name=nm, level='D', price='D+500',
            prerequisite='至少擁有煙霧相', text=m.group(2).strip(),
            effect=pg.b(s + 1)))
        pg.mark(s, s + 1, 'skill:' + nm)
    secs.append(skills_section('拙火八功德', merits))

    # 九字真言
    pg.mark(220, 220, 'prose:九字真言 title')
    pg.mark(221, 224, 'prose:九字真言')
    secs.append(prose_section('九字真言',
                              join([pg.b(n) for n in range(221, 225)])))
    starts = [225, 236, 245, 255, 265, 276, 286, 296, 307]
    ends = [235, 244, 254, 264, 275, 285, 295, 306, 315]
    mantras = []
    for s, e in zip(starts, ends):
        nm = pg.b(s)
        f = parse_fields(pg, s, e, NINE_SPEC)
        it = make_skill_from_fields(nm, f)
        if not it.get('price'):
            it['price'] = 'C+1000'
            it['level'] = 'C'
        mantras.append(it)
        pg.mark(s, e, 'skill:' + nm)
    secs.append(skills_section('九字真言', mantras))

    data = doc('nengliangchi_佛力', '佛力', '佛力', None, root_pre, None,
               summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 內力心法（4 個等級節點）
# ---------------------------------------------------------------------------
def build_neili_xinfa():
    pg = Page('內力/內力心法')
    pg.mark(1, 1, 'skills:內力心法 title')
    items = []
    # D
    nm = pg.b(2).rstrip('：:').strip()
    price = must_strip(pg.b(3), '價格')
    txt = join([pg.b(n) for n in range(4, 11)])
    pg.mark(2, 10, 'skill:' + nm)
    items.append(mk_skill(name=nm, level=infer_level(price), price=price,
                          text=txt))
    # C（單一 block 內以 <br> 分行）
    nm = pg.ln(11, 0).rstrip('：:').strip()
    price = must_strip(pg.ln(11, 1), '價格')
    txt = pg.lines(11, [3, 4, 6, 8, 10, 11])
    pg.mark(11, 11, 'skill:' + nm)
    items.append(mk_skill(name=nm, level=infer_level(price), price=price,
                          text=txt))
    # B
    nm = pg.b(12).rstrip('：:').strip()
    price = must_strip(pg.b(13), '價格')
    txt = join([pg.b(n) for n in range(14, 20)])
    pg.mark(12, 19, 'skill:' + nm)
    items.append(mk_skill(name=nm, level=infer_level(price), price=price,
                          text=txt))
    # A
    nm = pg.b(20).rstrip('：:').strip()
    price = must_strip(pg.b(21), '價格')
    txt = join([pg.b(n) for n in range(22, 38)])
    pg.mark(20, 37, 'skill:' + nm)
    items.append(mk_skill(name=nm, level=infer_level(price), price=price,
                          text=txt))
    secs = [skills_section('內力心法', items)]
    data = doc('nengliangchi_內力心法', '內力心法', '內力/內力心法',
               None, None, None, '', secs)
    return pg, data


# ---------------------------------------------------------------------------
# 內力概述
# ---------------------------------------------------------------------------
def build_neili_gaishu():
    pg = Page('內力/內力概述')
    summary = join([pg.b(1), pg.b(2), pg.b(3)])
    pg.mark(1, 3, 'summary')
    secs = []
    t, body = split_title(pg.b(4))
    assert body, pg.b(4)
    pg.mark(4, 4, 'prose:' + t)
    secs.append(prose_section(t, body))
    t, body = split_title(pg.b(5))
    assert body, pg.b(5)
    pg.mark(5, 5, 'prose:' + t)
    secs.append(prose_section(t, body))
    data = doc('nengliangchi_內力概述', '內力概述', '內力/內力概述',
               None, None, None, summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 通用武學
# ---------------------------------------------------------------------------
WUXUE_SPEC = {
    '價格': ('price', 'strip'), '前提': ('prerequisite', 'strip'),
    '動作': ('action', 'strip'), '消耗': ('cost', 'strip'),
    '能耗': ('cost', 'strip'), '射程': ('range', 'strip'),
    '範圍': ('area', 'strip'), '目標': ('target', 'strip'),
    '持續': ('duration', 'strip'),
    '特殊': ('note', 'keep'), '描述': ('text', 'strip'),
    '效果': ('effect', 'strip'), '增幅': ('effect', 'keep'),
    '研發': ('note', 'keep'),
}


def build_tongyong_wuxue():
    pg = Page('內力/通用武學')
    summary = must_strip(pg.b(3), '描述')
    pg.mark(1, 1, 'prose:通用武功 title')
    pg.mark(2, 2, 'prose:通用武功')
    pg.mark(3, 3, 'summary')
    secs = [prose_section('通用武功', pg.b(2))]
    starts = [4, 14, 24, 36, 47, 56, 65]
    ends = [13, 23, 35, 46, 55, 64, 82]
    items = []
    for s, e in zip(starts, ends):
        nm = pg.b(s)
        f = parse_fields(pg, s, e, WUXUE_SPEC)
        items.append(make_skill_from_fields(nm, f))
        pg.mark(s, e, 'skill:' + nm)
    secs.append(skills_section('通用武功', items))
    data = doc('nengliangchi_通用武學', '通用武學', '內力/通用武學',
               '特異本質', None, None, summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 劍氣
# ---------------------------------------------------------------------------
def build_jianqi():
    pg = Page('劍氣')
    summary = join([pg.b(1), pg.b(2)])
    pg.mark(1, 2, 'summary')
    pg.mark(3, 4, 'prose:劍氣規則')
    secs = [prose_section('劍氣規則', join([pg.b(3), pg.b(4)]))]
    t, body = split_title(pg.b(5))
    assert body is None, pg.b(5)
    pg.mark(5, 5, 'prose:劍氣的基礎用法 title')
    pg.mark(6, 11, 'prose:劍氣的基礎用法')
    secs.append(prose_section(t, join([pg.b(n) for n in range(6, 12)])))
    t, body = split_title(pg.b(12))
    pg.mark(12, 12, 'prose:劍氣的恢復 title')
    pg.mark(13, 15, 'prose:劍氣的恢復')
    secs.append(prose_section(t, join([pg.b(n) for n in range(13, 16)])))
    data = doc('nengliangchi_劍氣', '劍氣', '劍氣', None, None, None,
               summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 妖力概述
# ---------------------------------------------------------------------------
def build_yaoli_gaishu():
    pg = Page('妖力/妖力概述')
    summary = join([pg.b(n) for n in range(1, 5)])
    pg.mark(1, 4, 'summary')
    t, body = split_title(pg.b(5))
    assert body is None, pg.b(5)
    pg.mark(5, 5, 'prose:妖力的基礎用法 title')
    pg.mark(6, 6, 'prose:妖力的基礎用法')
    secs = [prose_section(t, pg.b(6))]
    t, body = split_title(pg.b(7))
    assert body is None, pg.b(7)
    pg.mark(7, 7, 'prose:妖力的恢復 title')
    pg.mark(8, 8, 'prose:妖力的恢復')
    secs.append(prose_section(t, pg.b(8)))
    data = doc('nengliangchi_妖力概述', '妖力概述', '妖力/妖力概述',
               None, None, None, summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 妖力通用技能
# ---------------------------------------------------------------------------
YAOLI_SPEC = {
    '價格': ('price', 'strip'), '前提': ('prerequisite', 'strip'),
    '本質': ('text', 'keep'), '消耗': ('cost', 'strip'),
    '能耗': ('cost', 'strip'), '動作': ('action', 'strip'),
    '目標': ('target', 'strip'), '射程': ('range', 'strip'),
    '範圍': ('area', 'strip'), '持續': ('duration', 'strip'),
    '持續時間': ('duration', 'strip'), '描述': ('text', 'strip'),
    '效果': ('effect', 'strip'), '增幅': ('effect', 'keep'),
    '被動': ('effect', 'keep'), '升級': ('effect', 'keep'),
}


def build_yaoli_jineng():
    pg = Page('妖力/妖力通用技能')
    secs = []

    def section(title, title_block, starts, ends):
        pg.mark(title_block, title_block, 'skills:' + title + ' title')
        items = []
        for s, e in zip(starts, ends):
            nm = pg.b(s)
            f = parse_fields(pg, s, e, YAOLI_SPEC)
            items.append(make_skill_from_fields(nm, f))
            pg.mark(s, e, 'skill:' + nm)
        secs.append(skills_section(title, items))

    section('D 級技能樹', 1, [2, 12, 22], [11, 21, 31])
    section('C 級技能樹', 32, [33, 43, 53, 65, 76],
            [42, 52, 64, 75, 86])
    section('B 級技能樹', 87, [88, 98], [97, 108])
    # 炎殺黑龍波（A+4000）原文未加「A 級技能樹」小標，另立 section。
    items = []
    s, e = 109, 130
    nm = pg.b(s)
    f = parse_fields(pg, s, e, YAOLI_SPEC)
    items.append(make_skill_from_fields(nm, f))
    pg.mark(s, e, 'skill:' + nm)
    secs.append(skills_section('妖力通用技能', items))

    data = doc('nengliangchi_妖力通用技能', '妖力通用技能',
               '妖力/妖力通用技能', None, None, None, '', secs)
    return pg, data


# ---------------------------------------------------------------------------
# 念力（含 3 段 strays）
# ---------------------------------------------------------------------------
def build_nianli():
    pg = Page('念力')
    summary = pg.b(2)
    pg.mark(2, 2, 'summary')
    pg.mark(1, 1, 'prose:念力 title')
    st1 = pg.stray(2, 1)
    st2 = pg.stray(2, 2)
    st3 = pg.stray(5, 1)
    pg.mark_stray(2, 1, 'prose:念力')
    pg.mark_stray(2, 2, 'prose:念力')
    pg.mark(3, 5, 'prose:念力')
    secs = [prose_section('念力', join([st1, st2, pg.b(3), pg.b(4), pg.b(5)]))]
    title = st3.rstrip('：:').strip()
    pg.mark_stray(5, 1, 'prose:' + title + ' title')
    pg.mark(6, 6, 'prose:' + title)
    secs.append(prose_section(title, pg.b(6)))
    pg.mark(7, 7, 'prose:被動效果 title')
    pg.mark(8, 10, 'prose:被動效果')
    secs.append(prose_section('被動效果',
                              join([pg.b(8), pg.b(9), pg.b(10)])))
    pg.mark(11, 11, 'prose:主動效果 title')
    pg.mark(12, 23, 'prose:主動效果')
    secs.append(prose_section('主動效果',
                              join([pg.b(n) for n in range(12, 24)])))
    pg.mark(24, 24, 'prose:念力的恢復方式 title')
    pg.mark(25, 25, 'prose:念力的恢復方式')
    secs.append(prose_section('念力的恢復方式', pg.b(25)))
    data = doc('nengliangchi_念力', '念力', '念力', None, None, None,
               summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 恥力
# ---------------------------------------------------------------------------
def build_chili():
    pg = Page('恥力')
    m = re.match(r'^(.+?)\s+(' + LEVEL + r'\s*\+\s*\d+)$', pg.b(1))
    assert m, pg.b(1)
    move, price = m.group(1), m.group(2)
    assert price == 'C+2000', price
    summary = join([move, pg.b(2), pg.b(3), pg.b(4)])
    pg.mark(1, 4, 'name/oncePrice/summary')
    pre = join([pg.b(6), pg.b(7)])
    pg.mark(5, 5, 'prose:學習的先決條件 title')
    pg.mark(6, 7, 'prose:學習的先決條件')
    secs = [prose_section('學習的先決條件', pre)]
    pg.mark(8, 11, 'prose:恥力規則')
    secs.append(prose_section('恥力規則',
                              join([pg.b(n) for n in range(8, 12)])))
    t, body = split_title(pg.b(12))
    pg.mark(12, 12, 'prose:' + t + ' title')
    pg.mark(13, 15, 'prose:' + t)
    secs.append(prose_section(t, join([pg.b(n) for n in range(13, 16)])))
    t, body = split_title(pg.b(16))
    pg.mark(16, 16, 'prose:' + t + ' title')
    pg.mark(17, 21, 'prose:' + t)
    secs.append(prose_section(t, join([pg.b(n) for n in range(17, 22)])))
    t, body = split_title(pg.b(22))
    pg.mark(22, 22, 'prose:' + t + ' title')
    pg.mark(23, 27, 'prose:' + t)
    secs.append(prose_section(t, join([pg.b(n) for n in range(23, 28)])))
    data = doc('nengliangchi_恥力', '恥力', '恥力', None, pre, price,
               summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 星辰力
# ---------------------------------------------------------------------------
def build_xingchenli():
    pg = Page('星辰力')
    summary = join([pg.b(1), pg.b(2), pg.b(3)])
    pg.mark(1, 3, 'summary')
    secs = []
    for n, title, prefix in [
            (4, '描述', '描述'), (5, '星辰力的基本用法', '星辰力的基本用法'),
            (6, '星辰力的恢復', '星辰力的恢復'), (7, '特殊', '特殊')]:
        body = must_strip(pg.b(n), prefix)
        pg.mark(n, n, 'prose:' + title)
        secs.append(prose_section(title, body))
    data = doc('nengliangchi_星辰力', '星辰力', '星辰力', None, None, None,
               summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 仙術
# ---------------------------------------------------------------------------
XIANSHU_SPEC = {
    '前提': ('prerequisite', 'strip'), '專業': ('profession', 'strip'),
    '威力值': ('power', 'strip'), '價格': ('price', 'strip'),
    '動作': ('action', 'strip'), '能耗': ('cost', 'strip'),
    '成分': ('components', 'strip'), '射程': ('range', 'strip'),
    '目標': ('target', 'strip'), '範圍': ('area', 'strip'),
    '持續': ('duration', 'strip'), '描述': ('text', 'strip'),
    '效果': ('effect', 'strip'),
}


def build_xianshu():
    pg = Page('查克拉/忍術/仙術')
    pg.mark(1, 1, 'skills:仙術 title')
    starts = [2, 16, 31]
    ends = [15, 30, 45]
    items = []
    for s, e in zip(starts, ends):
        nm = pg.b(s)
        f = parse_fields(pg, s, e, XIANSHU_SPEC)
        items.append(make_skill_from_fields(nm, f))
        pg.mark(s, e, 'skill:' + nm)
    secs = [skills_section('仙術', items)]
    data = doc('nengliangchi_仙術', '仙術', '查克拉/忍術/仙術',
               None, None, None, '', secs)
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
            # 原文有價才填；level 與價格字頭一致
            if it.get('price') is not None:
                assert PRICE_RE.fullmatch(it['price']), (data['id'], it['name'],
                                                         it['price'])
                assert it['level'] == infer_level(it['price']), (
                    data['id'], it['name'], it['price'], it['level'])
                assert it['price'] in ' '.join(hay), (
                    data['id'], 'price not in source', it['price'])
            else:
                assert it.get('level') is None, (data['id'], it['name'],
                                                 it['level'])
            # 每個技能名／各欄位值都可在原文找到（已由 walk 檢查字串）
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
    ('nengliangchi_佛力', build_foli),
    ('nengliangchi_內力心法', build_neili_xinfa),
    ('nengliangchi_內力概述', build_neili_gaishu),
    ('nengliangchi_通用武學', build_tongyong_wuxue),
    ('nengliangchi_劍氣', build_jianqi),
    ('nengliangchi_妖力概述', build_yaoli_gaishu),
    ('nengliangchi_妖力通用技能', build_yaoli_jineng),
    ('nengliangchi_念力', build_nianli),
    ('nengliangchi_恥力', build_chili),
    ('nengliangchi_星辰力', build_xingchenli),
    ('nengliangchi_仙術', build_xianshu),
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
    with io.open(os.path.join(os.environ.get('TEMP', '.'), 'nengliangchi_e1_stats.json'),
                 'w', encoding='utf-8', newline='\n') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
