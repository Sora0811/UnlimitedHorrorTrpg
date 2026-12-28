# -*- coding: utf-8 -*-
"""技藝批次 J12 建檔：Resource parse_blocks → data/jiyi/<id>.json

玩家文字一律取自原文 blocks（build.rule_digest.parse_blocks）或同一 block 內以
<br> 分行之原文行；只去欄位前綴，原文段內換行合併單空格，段落之間 \n\n。
不摘要、不改字、不補原文沒有的規則。無 REG、不寫 ref。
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

FULLWIDTH = str.maketrans(
    'ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺ＋０１２３４５６７８９',
    'ABCDEFGHIJKLMNOPQRSTUVWXYZ+0123456789')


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


def join(parts):
    parts = [p for p in parts if p]
    return '\n\n'.join(parts) if parts else None


def infer_level(price):
    if not price:
        return None
    p = price.translate(FULLWIDTH)
    m = re.match(r'^(AA|BB|CC|DD|[DCBAS])\s*\+', p.strip())
    return m.group(1) if m else None


def strip_cost(s):
    m = re.match(r'^消耗\s*[：:]?\s*', s)
    assert m, s[:60]
    return s[m.end():].strip()


class Page:
    def __init__(self, rel):
        self.rel = rel
        raw = R.parse_blocks(SRC + rel)
        self.blocks = [clean(t) for _, _, t in raw]
        self.raw = [t for _, _, t in raw]
        # 原文 <br> 行號 → clean 後 block 的字元區間；區間切片保證是原文子串。
        self.spans = [self._line_spans(t, b) for t, b in zip(self.raw, self.blocks)]
        self.strays = R.parse_strays(SRC + rel)
        self.used = set()
        self.assign = {}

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
        """同一 block 內原文行 a..b（0 起算，空行略過），回傳 clean 後 block
        的連續切片（保留原文行間換行合併後的空格，必為原文子串）。"""
        if b is None:
            b = a
        sp = [x for x in self.spans[n - 1][a:b + 1] if x]
        if not sp:
            return None
        return self.blocks[n - 1][sp[0][0]:sp[-1][1]]

    def mark(self, a, b=None, dest=''):
        if b is None:
            b = a
        assert 1 <= a <= b <= len(self.blocks), (self.rel, a, b)
        for n in range(a, b + 1):
            self.used.add(n)
            self.assign[n] = dest

    def assert_covered(self):
        missing = sorted(set(range(1, len(self.blocks) + 1)) - self.used)
        assert not missing, (self.rel, 'uncovered blocks', missing)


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


def make_row(level, label, price, pool, trees, traits, special, text,
             attributes=None):
    row = {
        'level': level,
        'label': label,
        'price': price,
        'pool': pool,
        'trees': trees,
        'traits': traits,
        'special': special,
        'text': text,
    }
    if attributes is not None:
        row['attributes'] = attributes
    return row


def prose_section(title, text):
    return {'kind': 'prose', 'title': title, 'text': text}


def skills_section(title, items):
    return {'kind': 'skills', 'title': title, 'items': items}


def levels_section(rows, title='主體等級'):
    return {'kind': 'levels', 'title': title, 'rows': rows}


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
# 氣掌握（17 段）
# ---------------------------------------------------------------------------
def build_qizhangwo():
    rel = '氣掌握'
    pg = Page(rel)
    assert pg.b(1) == '氣掌握'
    summary = must_strip(pg.b(2), '描述')
    heads = [(3, 'D'), (11, 'C'), (14, 'B'), (16, 'A')]
    head_re = re.compile(r'^([DCBAS])\s*級\s*\+(\d+)\s*[：:]\s*(.*)$')
    rows = []
    for k, (i, lv) in enumerate(heads):
        m = head_re.match(pg.b(i))
        assert m and m.group(1) == lv, (pg.b(i), lv)
        end = heads[k + 1][0] - 1 if k + 1 < len(heads) else len(pg.blocks)
        text = join([m.group(3).strip()] +
                    [pg.b(n) for n in range(i + 1, end + 1)])
        rows.append(make_row(lv, '%s 級' % lv, '%s 級 +%s' % (lv, m.group(2)),
                             None, [], [], None, text))
        pg.mark(i, end, 'levels/%s 級' % lv)
    pg.mark(1, 1, 'title')
    pg.mark(2, 2, 'summary')
    data = doc('jiyi_氣掌握', '氣掌握', rel, None, None, None, summary,
               [levels_section(rows)])
    return pg, data


# ---------------------------------------------------------------------------
# 波動拳（25 段）
# ---------------------------------------------------------------------------
def build_bodongquan():
    rel = '波動拳'
    pg = Page(rel)
    assert pg.b(1) == '波動拳'
    price = pg.b(2).strip()
    prereq = must_strip(pg.b(3), '前提')
    items = [
        mk_skill('波動拳', level=infer_level(price), price=price,
                 prerequisite=prereq, text=join(pg.blocks[3:6])),
        mk_skill('真・波動拳', price=pg.b(8).strip(),
                 prerequisite=must_strip(pg.b(9), '前提'), text=pg.b(10)),
        mk_skill('豪波動', level=infer_level(pg.b(12)), price=pg.b(12).strip(),
                 prerequisite=must_strip(pg.b(13), '前提'),
                 text=join(pg.blocks[13:15])),
        mk_skill('龜派氣功波動拳', price=pg.b(17).strip(),
                 prerequisite=must_strip(pg.b(18), '前提'),
                 text=join(pg.blocks[18:20])),
        mk_skill('真空波動拳', level=infer_level(pg.b(22)), price=pg.b(22).strip(),
                 prerequisite=must_strip(pg.b(23), '前提'),
                 text=join(pg.blocks[23:25])),
    ]
    pg.mark(1, len(pg.blocks), '全頁')
    data = doc('jiyi_波動拳', '波動拳', rel, None, prereq, price, '',
               [skills_section('技能', items)])
    return pg, data


# ---------------------------------------------------------------------------
# 海虎爆破拳（22 段）
# ---------------------------------------------------------------------------
def build_haihubao():
    rel = '海虎爆破拳'
    pg = Page(rel)
    m = re.match(r'^海虎爆破拳（(.+)）$', pg.b(1))
    assert m, pg.b(1)
    category = m.group(1)
    summary = pg.b(2)
    rows = [
        make_row('D', '氣灌雙拳', pg.b(4).strip(), None, [], [], None,
                 join(pg.blocks[4:6])),
        make_row('C', 'C', pg.b(7).strip(), None, [], [], None,
                 join(pg.blocks[7:10])),
        make_row('B', 'B', pg.b(11).strip(), None, [], [], None,
                 join(pg.blocks[11:15])),
        make_row('A', 'A', pg.b(16).strip(), None, [], [], None,
                 join(pg.blocks[16:22])),
    ]
    pg.mark(1, len(pg.blocks), '全頁')
    data = doc('jiyi_海虎爆破拳', '海虎爆破拳', rel, None, None, None, summary,
               [prose_section('分類', category), levels_section(rows)])
    return pg, data


# ---------------------------------------------------------------------------
# 無名肉搏技（5 段）
# ---------------------------------------------------------------------------
def build_wumingroubo():
    rel = '無名肉搏技'
    pg = Page(rel)
    first = pg.b(1)
    m = re.search(r'每個價值\s*([A-Z]{1,2}\+\d+)', first)
    assert m, first
    price = m.group(1)
    items = []
    for ni, ti in ((2, 3), (4, 5)):
        name = pg.b(ni).rstrip('：:').strip()
        items.append(mk_skill(name, level=infer_level(price), price=price,
                              text=pg.b(ti)))
    pg.mark(1, len(pg.blocks), '全頁')
    data = doc('jiyi_無名肉搏技', '無名肉搏技', rel, None, None, price, '',
               [prose_section('無名武功系列', first),
                skills_section('技能', items)])
    return pg, data


# ---------------------------------------------------------------------------
# 無限拳（27 段）
# ---------------------------------------------------------------------------
def build_wuxianquan():
    rel = '無限拳'
    pg = Page(rel)
    m = re.match(r'^無限拳\s*[：:]\s*(D\+\d+)$', pg.b(1))
    assert m, pg.b(1)
    base_price = m.group(1)
    prereq = must_strip(pg.b(2), '前提')
    items = [mk_skill('無限拳', level='D', price=base_price, prerequisite=prereq,
                      text=join(pg.blocks[2:6]))]
    heads = [7, 11, 18, 23]
    for k, h in enumerate(heads):
        mm = re.match(r'^(.+?)\s*（\s*([A-Z]{1,2}\+\d+)\s*）\s*[：:]?\s*$', pg.b(h))
        assert mm, (h, pg.b(h))
        name, price = mm.group(1).strip(), mm.group(2)
        end = heads[k + 1] - 1 if k + 1 < len(heads) else len(pg.blocks)
        items.append(mk_skill(name, level=infer_level(price), price=price,
                              text=join([pg.b(n) for n in range(h + 1, end + 1)])))
    pg.mark(1, len(pg.blocks), '全頁')
    data = doc('jiyi_無限拳', '無限拳', rel, None, prereq, base_price, '',
               [skills_section('技能', items)])
    return pg, data


# ---------------------------------------------------------------------------
# 獸王拳（34 段）
# ---------------------------------------------------------------------------
def build_shouwangquan():
    rel = '獸王拳'
    pg = Page(rel)
    m = re.match(r'^獸王拳（(.+)）$', pg.b(1))
    assert m, pg.b(1)
    category = m.group(1)
    summary = pg.b(2)
    notes = join(pg.blocks[2:5])
    heads = [6, 9, 17, 25]
    head_re = re.compile(r'^([DCBAS])\s*級\s*[：:]\s*（\s*(\d+)\s*）$')
    rows = []
    for k, h in enumerate(heads):
        mm = head_re.match(pg.b(h))
        assert mm, (h, pg.b(h))
        lv, price = mm.group(1), mm.group(2)
        end = heads[k + 1] - 1 if k + 1 < len(heads) else len(pg.blocks)
        rows.append(make_row(lv, '%s 級' % lv, price, None, [], [], None,
                             join([pg.b(n) for n in range(h + 1, end + 1)])))
    pg.mark(1, len(pg.blocks), '全頁')
    data = doc('jiyi_獸王拳', '獸王拳', rel, None, None, None, summary,
               [prose_section('分類', category), prose_section('修習說明', notes),
                levels_section(rows)])
    return pg, data


# ---------------------------------------------------------------------------
# 真釋迦擲象功（6 段）
# ---------------------------------------------------------------------------
def build_shijia():
    rel = '真釋迦擲象功'
    pg = Page(rel)
    assert pg.ln(1, 0) == '真 ・ 釋迦擲象功', pg.ln(1, 0)
    essence = must_strip(pg.ln(1, 1), '本質')
    summary = ' '.join([pg.ln(3, 0, 0), pg.ln(3, 2, 3)])
    category = must_strip(pg.b(2), '分類')

    def S(name, price, prereq, text):
        return mk_skill(name, level=infer_level(price), price=price,
                        prerequisite=prereq, text=text)

    def field(block, a, label):
        return must_strip(pg.ln(block, a), label)

    items = [
        S(pg.ln(3, 5), field(3, 7, '價格'), field(3, 8, '前提'),
          pg.ln(3, 9)),
        S(pg.ln(3, 11), field(3, 13, '價格'), field(3, 14, '前提'),
          pg.ln(3, 16)),
        S(pg.ln(4, 0), field(4, 1, '價格'), field(4, 3, '強化前提'),
          pg.ln(4, 5, 8)),
        S(pg.ln(4, 10), field(4, 11, '價格'), field(4, 13, '前提'),
          join([pg.ln(4, 15), pg.ln(4, 17)])),
        S(pg.ln(4, 19), field(4, 20, '價格'), field(4, 22, '前提'),
          pg.ln(4, 24)),
        S(pg.ln(4, 26), field(4, 27, '價格'), field(4, 29, '前提'),
          join([strip_prefix(pg.ln(4, 31), '描述').strip(),
                pg.ln(4, 33, 37)])),
        S(pg.ln(4, 39), field(4, 41, '價格'), field(4, 42, '前提'),
          join([strip_prefix(pg.ln(4, 44), '描述').strip(),
                pg.ln(4, 46, 48), pg.b(5)])),
        S(pg.ln(6, 0), field(6, 1, '價格'), field(6, 3, '前提'),
          pg.ln(6, 5)),
        S(pg.ln(6, 8), field(6, 9, '價格'), field(6, 10, '前提'),
          pg.ln(6, 11, 16)),
    ]
    assert len(items) == 9
    pg.mark(1, len(pg.blocks), '全頁')
    data = doc('jiyi_真釋迦擲象功', '真釋迦擲象功', rel, essence, None, None,
               summary, [prose_section('分類', category),
                         skills_section('技能', items)])
    return pg, data


# ---------------------------------------------------------------------------
# 究極亡靈踢（8 段）
# ---------------------------------------------------------------------------
def build_jiujiwangling():
    rel = '究極亡靈踢'
    pg = Page(rel)
    assert pg.b(1) == '究極亡靈踢'
    price = pg.b(3).strip()
    req = must_strip(pg.b(6), '基本需求')
    cost = must_strip(pg.b(7), '消耗')
    effect = strip_prefix(pg.b(8), '效果').strip()
    item = mk_skill('究極亡靈踢', level=infer_level(price), price=price,
                    prerequisite=req, cost=cost,
                    text=join(pg.blocks[3:5]), effect=effect)
    pg.mark(1, len(pg.blocks), '全頁')
    data = doc('jiyi_究極亡靈踢', '究極亡靈踢', rel, None, req, price, '',
               [prose_section('分類', pg.b(2)),
                skills_section('技能', [item])])
    return pg, data


# ---------------------------------------------------------------------------
# 聖堂防身術（81 段）
# ---------------------------------------------------------------------------
def build_shengtang():
    rel = '聖堂防身術'
    pg = Page(rel)
    assert pg.b(1) == '聖堂防身術'
    summary = pg.b(2)
    heads = [5, 12, 19, 26, 33, 40, 47, 54, 61, 68, 75]
    items = []
    for k, h in enumerate(heads):
        end = heads[k + 1] - 1 if k + 1 < len(heads) else len(pg.blocks)
        name = pg.b(h).strip()
        price = pg.b(h + 1).strip()
        flavor = pg.b(h + 2)
        prereq = must_strip(pg.b(h + 3), '先決')
        bonus = pg.b(h + 4)
        eff_parts = [strip_prefix(pg.b(h + 5), '招式效果').strip()]
        eff_parts += [pg.b(n) for n in range(h + 6, end + 1)]
        items.append(mk_skill(name, level=infer_level(price), price=price,
                              prerequisite=prereq, text=flavor,
                              effect=join(eff_parts), note=bonus))
        pg.mark(h, end, 'skills/%s' % name)
    pg.mark(1, 1, 'title')
    pg.mark(2, 2, 'summary')
    pg.mark(3, 3, 'prose/精神集中')
    pg.mark(4, 4, 'prose/變體')
    data = doc('jiyi_聖堂防身術', '聖堂防身術', rel, None, None, None, summary,
               [prose_section('精神集中', pg.b(3)),
                prose_section('變體', must_strip(pg.b(4), '變體')),
                skills_section('技能', items)])
    return pg, data


# ---------------------------------------------------------------------------
# 花神七式（33 段）
# ---------------------------------------------------------------------------
def build_huashenqishi():
    rel = '花神七式'
    pg = Page(rel)
    m = re.match(r'^花神七式\s+(CC\+\d+)\s*\(\s*(.+?)\s*\)$', pg.b(1))
    assert m, pg.b(1)
    once_price, single_note = m.group(1), m.group(2)
    ms = re.search(r'價格是\s*(D\+\d+)', single_note)
    assert ms, single_note
    single_price = ms.group(1)
    prereq = must_strip(pg.b(2), '前提')
    summary = pg.b(3)
    state = pg.b(5)
    mt = re.match(r'^\s*"\s*花飛花\s*"\s*[：:]\s*(.*)$', state)
    assert mt, state
    heads = [7, 11, 15, 19, 24, 27, 30]
    items = []
    for k, h in enumerate(heads):
        name = pg.b(h).strip().strip('【】').strip()
        end = heads[k + 1] - 1 if k + 1 < len(heads) else len(pg.blocks)
        cost = must_strip(pg.b(h + 1), '消耗')
        body = [pg.b(n) for n in range(h + 2, end + 1)]
        note = None
        if name == '花須蝶芒':
            note = body[-1]
            body = body[:-1]
        items.append(mk_skill(name, level=infer_level(single_price),
                              price=single_price, cost=cost,
                              text=join(body), note=note))
        pg.mark(h, end, 'skills/%s' % name)
    pg.mark(1, 1, 'title/oncePrice')
    pg.mark(2, 2, 'prerequisite')
    pg.mark(3, 3, 'summary')
    pg.mark(4, 4, 'prose/特殊的')
    pg.mark(5, 5, 'prose/花飛花')
    pg.mark(6, 6, 'prose/狀態持續時間')
    data = doc('jiyi_花神七式', '花神七式', rel, None, prereq, once_price,
               summary,
               [prose_section('單招價格', single_note),
                prose_section('特殊的', must_strip(pg.b(4), '特殊的')),
                prose_section('花飛花', mt.group(1)),
                prose_section('狀態持續時間', pg.b(6)),
                skills_section('花神七式', items)])
    return pg, data


# ---------------------------------------------------------------------------
# 蛇咬之拳（34 段）
# ---------------------------------------------------------------------------
def build_sheyaozhiquan():
    rel = '蛇咬之拳'
    pg = Page(rel)
    assert pg.b(1) == '蛇咬之拳'
    summary = pg.b(2)
    heads = [5, 12, 19, 27]
    head_re = re.compile(r'^([DCBAS])\s*級・(.+?)（\s*(\+\d+)\s*分\s*）$')
    rows = []
    for k, h in enumerate(heads):
        m = head_re.match(pg.b(h))
        assert m, (h, pg.b(h))
        lv, name, price = m.group(1), m.group(2).strip(), m.group(3) + ' 分'
        end = heads[k + 1] - 1 if k + 1 < len(heads) else len(pg.blocks)
        rows.append(make_row(lv, name, price, None, [], [], None,
                             join([pg.b(n) for n in range(h + 1, end + 1)])))
        pg.mark(h, end, 'levels/%s 級' % lv)
    pg.mark(1, 1, 'title')
    pg.mark(2, 2, 'summary')
    pg.mark(3, 3, 'prose/注 1')
    pg.mark(4, 4, 'prose/注 2')
    data = doc('jiyi_蛇咬之拳', '蛇咬之拳', rel, None, None, None, summary,
               [prose_section('注 1', must_strip(pg.b(3), '注 1')),
                prose_section('注 2', must_strip(pg.b(4), '注 2')),
                levels_section(rows)])
    return pg, data


# ---------------------------------------------------------------------------
# 蠻子也學得會的初級法術（10 段）
# ---------------------------------------------------------------------------
def build_manzi():
    rel = '蠻子也學得會的初級法術'
    pg = Page(rel)
    assert pg.b(1) == rel
    essence = must_strip(pg.b(2), '本質')
    category = must_strip(pg.ln(3, 0), '分類')
    summary = pg.ln(3, 1, 14)

    def spell(name, price, prereq, desc, effect):
        return mk_skill(name, level=infer_level(price), price=price,
                        prerequisite=prereq, text=desc, effect=effect)

    items = [
        spell('飛翔術', must_strip(pg.ln(5, 0), '價格'),
              must_strip(pg.ln(5, 1), '前置'),
              strip_prefix(pg.ln(5, 3, 4), '描述').strip(),
              must_strip(pg.b(6), '效果')),
        spell('風刃術', must_strip(pg.ln(8, 0), '價格'),
              must_strip(pg.ln(8, 1), '前置'),
              strip_prefix(pg.ln(8, 3, 5), '描述').strip(),
              must_strip(pg.ln(8, 7), '效果')),
        spell('粉碎術', must_strip(pg.ln(10, 0), '價格'),
              must_strip(pg.ln(10, 1), '前置'),
              strip_prefix(pg.ln(10, 3), '描述').strip(),
              join([must_strip(pg.ln(10, 5), '效果'),
                    pg.ln(10, 6), pg.ln(10, 7)])),
    ]
    prereqs = {i['prerequisite'] for i in items}
    assert len(prereqs) == 1, prereqs
    pg.mark(1, len(pg.blocks), '全頁')
    data = doc('jiyi_蠻子也學得會的初級法術', rel, rel, essence, prereqs.pop(),
               None, summary, [prose_section('分類', category),
                               skills_section('技能', items)])
    return pg, data


# ---------------------------------------------------------------------------
# 釘拳（3 段）
# ---------------------------------------------------------------------------
def build_dingquan():
    rel = '釘拳'
    pg = Page(rel)
    assert pg.ln(1, 0) == '釘拳'
    prereq = must_strip(pg.ln(1, 1), '前提')
    summary = pg.ln(1, 2)
    assert pg.ln(3, 0) == '釘拳'
    price = must_strip(pg.ln(3, 1), '價格')
    nature = pg.ln(3, 2)
    energy = must_strip(pg.ln(3, 3), '能量')
    effect = join([must_strip(pg.ln(3, 4), '效果')] +
                  [pg.ln(3, i) for i in range(5, 13)])
    item = mk_skill('釘拳', level=infer_level(price), price=price,
                    cost=energy, prerequisite=prereq, effect=effect,
                    note=nature)
    pg.mark(1, len(pg.blocks), '全頁')
    data = doc('jiyi_釘拳', '釘拳', rel, None, prereq, price, summary,
               [prose_section('畫面效果', must_strip(pg.b(2), '畫面效果')),
                skills_section('技能', [item])])
    return pg, data


# ---------------------------------------------------------------------------
# 雷電神腿（51 段）
# ---------------------------------------------------------------------------
def build_leidian():
    rel = '雷電神腿'
    pg = Page(rel)
    m = re.match(r'^(雷電神腿)（(.+?)）\s*([Ａ-ＺA-Z]{1,2}＋\d+)$', pg.b(1))
    assert m, pg.b(1)
    name, category, price = m.group(1), m.group(2), m.group(3)
    summary = pg.b(2)
    assert pg.b(7) == '技能樹：', pg.b(7)
    base = mk_skill(name, level=infer_level(price), price=price,
                    effect=join(pg.blocks[2:6]))
    moves = []
    for h, fl, cb, eb in [
            (9, None, 10, [11]),
            (12, 13, 14, [15, 16]),
            (17, None, 18, [19]),
            (20, None, 21, [22, 23, 24, 25]),
            (31, 32, 33, [34, 35, 36, 37]),
            (38, 39, 40, [41, 42, 43, 44, 45]),
            (46, 47, 48, [49, 50, 51])]:
        mm = re.match(r'^(.+?)\s+([Ａ-ＺA-Z]{1,2}＋\d+)$', pg.b(h))
        assert mm, (h, pg.b(h))
        nm, pr = mm.group(1).strip(), mm.group(2)
        moves.append(mk_skill(nm, level=infer_level(pr), price=pr,
                              cost=strip_cost(pg.b(cb)),
                              text=pg.b(fl) if fl else None,
                              effect=join([pg.b(n) for n in eb])))
        if h == 20:
            me = re.match(r'^２１ＸＰ進化―(.+?)：(.+)$', pg.b(26))
            assert me, pg.b(26)
            moves.append(mk_skill(
                me.group(1), price='２１ＸＰ進化',
                cost=strip_cost(pg.b(27)), text=me.group(2),
                effect=join(pg.blocks[27:30])))
    pg.mark(1, len(pg.blocks), '全頁')
    data = doc('jiyi_雷電神腿', '雷電神腿', rel, None, None, price, summary,
               [prose_section('分類', category),
                skills_section('雷電神腿', [base]),
                prose_section('技能樹說明', pg.b(8)),
                skills_section('技能樹', moves)])
    return pg, data


# ---------------------------------------------------------------------------
# 組裝 + 自檢
# ---------------------------------------------------------------------------
BUILDERS = [
    ('jiyi_氣掌握', build_qizhangwo),
    ('jiyi_波動拳', build_bodongquan),
    ('jiyi_海虎爆破拳', build_haihubao),
    ('jiyi_無名肉搏技', build_wumingroubo),
    ('jiyi_無限拳', build_wuxianquan),
    ('jiyi_獸王拳', build_shouwangquan),
    ('jiyi_真釋迦擲象功', build_shijia),
    ('jiyi_究極亡靈踢', build_jiujiwangling),
    ('jiyi_聖堂防身術', build_shengtang),
    ('jiyi_花神七式', build_huashenqishi),
    ('jiyi_蛇咬之拳', build_sheyaozhiquan),
    ('jiyi_蠻子也學得會的初級法術', build_manzi),
    ('jiyi_釘拳', build_dingquan),
    ('jiyi_雷電神腿', build_leidian),
]

BAD_RE = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|'
                    r'原文無此欄|自檢|段號|節錄')
BAD_RE_FULL = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|'
                         r'原文無此欄|自檢|段號|節錄|REG')
SKIP_PATHS = {'id', 'schema', 'source', 'type', 'name'}
SKIP_SUFFIX = ('.title', '.kind', '.level', '.branch')


def audit(data, pg):
    pg.assert_covered()
    assert not pg.strays, (data['id'], 'strays', pg.strays[:3])

    # trait↔feature orphan（本批無 traits；仍實測）
    feats = {}
    for s in data['sections']:
        if s['kind'] == 'features':
            for f in s['items']:
                feats[(f.get('level'), f['name'])] = f['rank']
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

    hay = list(pg.blocks)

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
    # 玩家 regex 另掃全部字串（含 title/level）
    blob = json.dumps(data, ensure_ascii=False)
    assert not BAD_RE_FULL.search(blob), ('regex hit in json', data['id'],
                                          BAD_RE_FULL.search(blob).group(0))
    # 不得有 ref
    assert '"ref"' not in blob, (data['id'], 'has ref')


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
            'assign': pg.assign,
        }
        results.append(rec)
        print('built', pid, {k: v for k, v in rec.items() if k != 'assign'})
    print('TOTAL', len(results))
    with io.open(os.path.join(os.environ.get('TEMP', '.'), 'j12_stats.json'), 'w',
                 encoding='utf-8', newline='\n') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
