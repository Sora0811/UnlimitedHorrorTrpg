# -*- coding: utf-8 -*-
"""能量池 E3 批次建檔：Resource parse_blocks → data/nengliangchi/<id>.json

玩家文字一律取自原文 blocks（build.rule_digest.parse_blocks）或同一 block
內以 <br> 分行之原文行；只去欄位前綴，原文段內換行合併單空格，段落之間
\\n\\n。parse_strays 照收（E3 各頁 strays 均 0）。不摘要、不改字、不補價格。
無 REG、不寫 ref、notes 一律 []。

E3 11 檔：
  氣、法力、波紋功法、浩然之氣、犯二能量、真元力、真氣、範、
  精神力/精神力A級以上技能、精神力/精神力B級技能、精神力/精神力D級技能。

價格規則：price/oncePrice 原文有才填；原文未逐項標價 → null（不推導）。
波紋功法「投入 C+2000 可以選擇 2 個」是整組組合價，六招不逐招標 C+2000，
price 留 null、level 取同句 C；「高級波紋能力，每個價值 C+2000」逐招標價，
三招 price=C+2000。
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
PRICE_RE = re.compile(r'^' + LEVEL + r'\s*\+\s*\d+$')
NAME_PRICE_SPACE = re.compile(r'^(.+?)\s+(' + LEVEL + r'\s*\+\s*\d+)$')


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
    """'標題：內文' → ('標題', '內文')；原文標題行 → (title, None)。"""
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


def name_price_space(text):
    m = NAME_PRICE_SPACE.match(text)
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


# ---------------------------------------------------------------------------
# 氣（9 段；prose only）
# ---------------------------------------------------------------------------
def build_qi():
    pg = Page('氣')
    assert pg.b(1) == '氣', pg.b(1)
    summary = pg.b(2)
    pg.mark(1, 1, 'title')
    pg.mark(2, 2, 'summary')
    intro = join([must_strip(pg.b(3), '描述')] + [pg.b(n) for n in range(4, 8)])
    pg.mark(3, 7, 'prose:介紹')
    t1, b1 = split_title(pg.b(8))
    t2, b2 = split_title(pg.b(9))
    assert (t1, t2) == ('氣的基礎用法', '氣的恢復方式'), (t1, t2)
    assert b1 and b2
    pg.mark(8, 8, 'prose:氣的基礎用法')
    pg.mark(9, 9, 'prose:氣的恢復方式')
    secs = [
        prose_section('介紹', intro),
        prose_section(t1, b1),
        prose_section(t2, b2),
    ]
    data = doc('nengliangchi_氣', '氣', '氣', None, None, None, summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 法力（11 段；本質：魔幻本質；prose only）
# ---------------------------------------------------------------------------
def build_fali():
    pg = Page('法力')
    assert pg.b(1) == '法力', pg.b(1)
    pg.mark(1, 1, 'title')
    essence = must_strip(pg.b(2), '本質')
    assert essence == '魔幻本質', essence
    pg.mark(2, 2, 'essence')
    summary = join([pg.b(3), must_strip(pg.b(4), '描述')])
    pg.mark(3, 4, 'summary')
    t1, b1 = split_title(pg.b(7))
    t2, b2 = split_title(pg.b(11))
    assert t1 == '法力的基礎用法', t1
    assert t2 == '法 力的恢復方式', t2
    assert b1 is None and b2
    pg.mark(5, 6, 'prose:法力池')
    pg.mark(7, 10, 'prose:法力的基礎用法')
    pg.mark(11, 11, 'prose:法 力的恢復方式')
    secs = [
        prose_section('法力池', join([pg.b(5), pg.b(6)])),
        prose_section(t1, join([pg.b(8), pg.b(9), pg.b(10)])),
        prose_section(t2, b2),
    ]
    data = doc('nengliangchi_法力', '法力', '法力', essence, None, None,
               summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 波紋功法（39 段；oncePrice D+2000；呼吸法 prose、10 張 skill）
# ---------------------------------------------------------------------------
def build_wenwen():
    pg = Page('波紋功法')
    nm0, once = name_price_space(pg.b(1))
    assert nm0 == '波紋功' and once == 'D+2000', (nm0, once)
    pg.mark(1, 1, 'name/oncePrice')
    summary = join([pg.b(2), pg.b(3)])
    pg.mark(2, 3, 'summary')
    pg.mark(4, 5, 'prose:波紋能量')
    assert pg.b(6) == '呼吸法', pg.b(6)
    pg.mark(6, 6, 'prose:呼吸法 title')
    pg.mark(7, 11, 'prose:呼吸法')

    def sk(name_block, text_blocks, price=None):
        name = pg.b(name_block)
        item = mk_skill(name=name, level=infer_level(price), price=price,
                        text=join([pg.b(n) for n in text_blocks]))
        pg.mark(name_block, max(text_blocks), 'skill:' + name)
        return item

    base = [sk(12, [13])]
    pg.mark(14, 14, 'prose:波紋能力的價格')
    basic = [
        sk(15, [16, 17]), sk(18, [19, 20]), sk(21, [22, 23]),
        sk(24, [25, 26]), sk(27, [28, 29]), sk(30, [31]),
    ]
    for it in basic:
        it['level'] = 'C'
    pg.mark(32, 32, 'prose:高級波紋能力的價格')
    high = [
        sk(33, [34], 'C+2000'), sk(35, [36], 'C+2000'),
        sk(37, [38, 39], 'C+2000'),
    ]
    secs = [
        prose_section('波紋能量', join([pg.b(4), pg.b(5)])),
        prose_section('呼吸法', join([pg.b(n) for n in range(7, 12)])),
        skills_section('波紋功法', base),
        prose_section('波紋能力的價格', pg.b(14)),
        skills_section('波紋能力', basic),
        prose_section('高級波紋能力的價格', pg.b(32)),
        skills_section('高級波紋能力', high),
    ]
    data = doc('nengliangchi_波紋功法', '波紋功法', '波紋功法', None, None,
               once, summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 浩然之氣（2 段；b2 以行切 7 張 skill）
# ---------------------------------------------------------------------------
def build_haoran():
    pg = Page('浩然之氣')
    assert pg.b(1) == '浩然之氣 D+1000', pg.b(1)
    once = 'D+1000'
    pg.mark(1, 1, 'name/oncePrice')

    def L(i):
        return pg.ln(2, i)

    summary = L(0)
    pg.mark(2, 2, 'summary')
    secs = [
        prose_section('介紹', join([L(1), L(2)])),
        prose_section('浩然之氣池', L(3)),
        prose_section('基本用法', L(4)),
        prose_section('恢復', L(5)),
        prose_section('後續用法', L(6)),
    ]
    pg.mark(2, 2, 'prose:介紹/浩然之氣池/基本用法/恢復/後續用法')

    items = []

    def add(name, price, pre, text_lines, note_lines=None):
        assert PRICE_RE.fullmatch(price), price
        items.append(mk_skill(
            name=name, level=infer_level(price), price=price,
            prerequisite=pre, text=join(text_lines),
            note=join(note_lines) if note_lines else None))
        pg.mark(2, 2, 'skill:' + name)

    add(L(8), L(9), must_strip(L(10), '先決條件'), [L(11), L(12)])
    nm, pr = name_price_space(L(14))
    add(nm, pr, must_strip(L(15), '先決條件'), [L(16), L(17)], [L(18)])
    add(L(20), L(21), must_strip(L(22), '先決條件'), [L(23), L(24)],
        [L(25), L(26), L(27)])
    add(L(29), L(30), must_strip(L(31), '先決條件'), [L(32), L(33), L(34)],
        [L(35), L(36), L(37), L(38)])
    add(L(40), L(41), None, [L(42)], [L(43)])
    add(L(45), L(46), None, [L(47)], [L(48)])
    add(L(50), L(51), None, [L(52)], [L(53)])
    assert len(items) == 7
    secs.append(skills_section('浩然之氣用法', items))
    data = doc('nengliangchi_浩然之氣', '浩然之氣', '浩然之氣', None, None,
               once, summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 犯二能量（19 段；oncePrice C+2000；prose only）
# ---------------------------------------------------------------------------
def build_faner():
    pg = Page('犯二能量')
    assert pg.b(1) == '犯二能量 C+2000', pg.b(1)
    once = 'C+2000'
    pg.mark(1, 1, 'name/oncePrice')
    summary = pg.b(2)
    pg.mark(2, 2, 'summary')
    t6, b6 = split_title(pg.b(6))
    t12, b12 = split_title(pg.b(12))
    assert t6 == '你通過以下方式獲得犯二能量' and b6 is None, t6
    assert t12 == '你可以用以下方式使用犯二能量' and b12 is None, t12
    pg.mark(3, 5, 'prose:犯二能量規則')
    pg.mark(6, 6, 'prose:獲得犯二能量 title')
    pg.mark(7, 11, 'prose:獲得犯二能量')
    pg.mark(12, 12, 'prose:使用犯二能量 title')
    pg.mark(13, 19, 'prose:使用犯二能量')
    secs = [
        prose_section('犯二能量規則', join([pg.b(3), pg.b(4), pg.b(5)])),
        prose_section(t6, join([pg.b(n) for n in range(7, 12)])),
        prose_section(t12, join([pg.b(n) for n in range(13, 20)])),
    ]
    data = doc('nengliangchi_犯二能量', '犯二能量', '犯二能量', None, None,
               once, summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 真元力（17 段；prose only）
# ---------------------------------------------------------------------------
def build_zhenyuanli():
    pg = Page('真元力')
    assert pg.b(1) == '真元力：', pg.b(1)
    pg.mark(1, 1, 'title')
    summary = pg.b(2)
    pg.mark(2, 2, 'summary')
    pg.mark(3, 11, 'prose:真元力規則')
    pg.mark(12, 15, 'prose:真元力的用法')
    pg.mark(16, 17, 'prose:補充說明')
    secs = [
        prose_section('真元力規則', join([pg.b(n) for n in range(3, 12)])),
        prose_section('真元力的用法', join([pg.b(n) for n in range(12, 16)])),
        prose_section('補充說明', join([pg.b(16), pg.b(17)])),
    ]
    data = doc('nengliangchi_真元力', '真元力', '真元力', None, None, None,
               summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 真氣（9 段；prose only）
# ---------------------------------------------------------------------------
def build_zhenqi():
    pg = Page('真氣')
    summary = pg.b(1)
    pg.mark(1, 1, 'summary')
    pg.mark(2, 2, 'prose:介紹')
    t3, b3 = split_title(pg.b(3))
    assert t3 == '真氣的回覆通常有四種方式' and b3 is None, t3
    pg.mark(3, 3, 'prose:真氣的回覆通常有四種方式 title')
    pg.mark(4, 8, 'prose:真氣的回覆通常有四種方式')
    pg.mark(9, 9, 'prose:天道')
    secs = [
        prose_section('介紹', pg.b(2)),
        prose_section(t3, join([pg.b(n) for n in range(4, 9)])),
        prose_section('天道', pg.b(9)),
    ]
    data = doc('nengliangchi_真氣', '真氣', '真氣', None, None, None,
               summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 範（67 段；oncePrice B+5000；prerequisite；prose only）
# ---------------------------------------------------------------------------
def build_fan():
    pg = Page('範')
    assert pg.b(1) == '強者專用特殊能量 範 B+5000', pg.b(1)
    once = 'B+5000'
    pg.mark(1, 1, 'name/oncePrice')
    pre = must_strip(pg.b(2), '先決')
    pg.mark(2, 2, 'prerequisite')
    summary = pg.b(3)
    pg.mark(3, 3, 'summary')
    pg.mark(4, 5, 'prose:能量池規則')
    pg.mark(6, 16, 'prose:獲得【範】')
    pg.mark(17, 25, 'prose:失去【範】')
    pg.mark(26, 29, 'prose:【範】跌到負值')
    pg.mark(30, 67, 'prose:【範】值具有以下能力')
    secs = [
        prose_section('能量池規則', join([pg.b(4), pg.b(5)])),
        prose_section('獲得【範】', join([pg.b(n) for n in range(6, 17)])),
        prose_section('失去【範】', join([pg.b(n) for n in range(17, 26)])),
        prose_section('【範】跌到負值', join([pg.b(n) for n in range(26, 30)])),
        prose_section('【範】值具有以下能力',
                      join([pg.b(n) for n in range(30, 68)])),
    ]
    data = doc('nengliangchi_範', '範', '範', None, pre, once, summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 精神力 A/B/D 清單頁（照 pilot 精神力 C 的 blocks 欄位解析）
# ---------------------------------------------------------------------------
LABELS = {
    '價格': 'price', '動作': 'action', '消耗': 'cost', '能耗': 'cost',
    '規則': 'rule', '射程': 'range', '目標': 'target', '範圍': 'area',
    '持續': 'duration', '描述': 'text', '效果': 'effect', '增幅': 'effect',
    '特殊': 'note',
}


def parse_skill_blocks(pg, start, end):
    """把一段（名稱 block 起）解析為欄位群；回傳 (name, labels)。"""
    name = pg.b(start)
    labels = {}
    cur = None
    for n in range(start + 1, end + 1):
        t = pg.b(n)
        m = re.match(r'^([^：:]{1,6})[：:]\s*(.*)$', t)
        if m and m.group(1).strip() in LABELS:
            key = LABELS[m.group(1).strip()]
            raw_label = m.group(1).strip()
            labels.setdefault(key, []).append({
                'raw_label': raw_label, 'label_block': n,
                'parts': [m.group(2).strip()] if m.group(2).strip() else [],
                'block_nos': [n],
            })
            cur = key
        else:
            assert cur, ('orphan line before any label', pg.rel, start, n, t[:40])
            labels[cur][-1]['parts'].append(t)
            labels[cur][-1]['block_nos'].append(n)
    return name, labels


def build_mental_list(pid, name, rel, heads, names):
    pg = Page(rel)
    assert len(heads) == len(names)
    for h, nm in zip(heads, names):
        assert pg.b(h) == nm, (h, pg.b(h), nm)
    items = []
    for i, (h, nm) in enumerate(zip(heads, names)):
        end = (heads[i + 1] - 1) if i + 1 < len(heads) else len(pg.blocks)
        got_name, labels = parse_skill_blocks(pg, h, end)
        assert got_name == nm
        for n in range(h, end + 1):
            pg.mark(n, n, 'skill:' + nm)
        price = labels['price'][0]['parts'][0]
        assert PRICE_RE.fullmatch(price), (pid, nm, price)

        def val(key):
            if key not in labels:
                return None
            return join(labels[key][0]['parts'])

        text = val('text')
        eff_parts = []
        for g in labels.get('effect', []):
            if g['raw_label'] == '增幅':
                # 保留原文「增幅：」前綴與原空白
                eff_parts.append(pg.b(g['label_block']))
                eff_parts.extend(g['parts'][1:])
            else:
                eff_parts.extend(g['parts'])
        effect = join(eff_parts) if eff_parts else None

        note_parts = []
        for key in ('rule', 'note'):
            for g in labels.get(key, []):
                # 保留原文「規則：」「特殊：」前綴與原空白
                note_parts.append(pg.b(g['label_block']))
                note_parts.extend(g['parts'][1:])
        note = join(note_parts) if note_parts else None

        items.append(mk_skill(
            name=nm, level=infer_level(price), price=price,
            action=val('action'), cost=val('cost'), range_=val('range'),
            area=val('area'), target=val('target'), duration=val('duration'),
            text=text, effect=effect, note=note))
    data = doc(pid, name, rel, None, None, None, '', [
        skills_section(name, items)])
    return pg, data


def build_mental_a():
    return build_mental_list(
        'nengliangchi_精神力A級以上技能', '精神力A級以上技能',
        '精神力/精神力A級以上技能',
        [1, 17], ['精神分裂', '奴役術'])


def build_mental_b():
    return build_mental_list(
        'nengliangchi_精神力B級技能', '精神力B級技能',
        '精神力/精神力B級技能',
        [1, 17, 37, 50, 66, 81, 93, 108, 121, 136, 155, 171, 183],
        ['惡意郵件附檔僞裝', '靈魂之矛', '神出鬼沒', '心靈鞭撻', '折光',
         '潛影', '靈能衝擊', '心靈穿刺', '心靈毒藥', '心靈屏障',
         '粉碎心靈屏障', '精神鎖鏈', '心靈鏈接'])


def build_mental_d():
    return build_mental_list(
        'nengliangchi_精神力D級技能', '精神力D級技能',
        '精神力/精神力D級技能',
        [1, 16, 33, 45, 57, 69, 84, 95],
        ['網域服務器快取污染', '堆疊式緩衝區', '思想探針', '心靈指引',
         '神祕之盾', '危險感知', '潛息', '狩獵本能'])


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
                assert PRICE_RE.fullmatch(it['price']), (data['id'], it['name'],
                                                         it['price'])
                assert it['level'] == infer_level(it['price']), (
                    data['id'], it['name'], it['price'], it['level'])
                assert it['price'] in ' '.join(hay), (
                    data['id'], 'price not in source', it['price'])
            else:
                # 波紋功法的六招是整組組合價，原文群組句有 C 級字樣、
                # 無逐招價格 → price null、level C；其他無價者 level null。
                assert it.get('level') in (None, 'C'), (
                    data['id'], it['name'], it['level'])
            # 各欄位值都可在原文找到（已由 walk 檢查字串）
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
                paras = [p.strip() for p in (a.get(f) or '').split('\n\n')]
                assert b['name'] not in paras, (
                    data['id'], 'next skill title eaten', a['name'], f,
                    b['name'])
                assert not any(p == b['name'] + '：' or p == b['name'] + ':'
                               for p in paras if p), (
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
    ('nengliangchi_氣', build_qi),
    ('nengliangchi_法力', build_fali),
    ('nengliangchi_波紋功法', build_wenwen),
    ('nengliangchi_浩然之氣', build_haoran),
    ('nengliangchi_犯二能量', build_faner),
    ('nengliangchi_真元力', build_zhenyuanli),
    ('nengliangchi_真氣', build_zhenqi),
    ('nengliangchi_範', build_fan),
    ('nengliangchi_精神力A級以上技能', build_mental_a),
    ('nengliangchi_精神力B級技能', build_mental_b),
    ('nengliangchi_精神力D級技能', build_mental_d),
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
            'sections': len(data['sections']),
            'summary': len(data['summary'] or ''),
            'oncePrice': data['oncePrice'],
            'essence': data['essence'],
            'prerequisite': data['prerequisite'],
            'coverage': pg.coverage_rows(),
        }
        results.append(rec)
        print('built', pid, {k: v for k, v in rec.items()
                             if k not in ('coverage', 'prerequisite')})
    print('TOTAL', len(results))
    with io.open(os.path.join(os.environ.get('TEMP', '.'),
                              'nengliangchi_e3_stats.json'),
                 'w', encoding='utf-8', newline='\n') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
