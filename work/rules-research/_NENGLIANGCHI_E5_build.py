# -*- coding: utf-8 -*-
"""能量池 E5 批次建檔：Resource parse_blocks → data/nengliangchi/<id>.json

玩家文字一律取自原文 blocks（build.rule_digest.parse_blocks）或同一 block
內之原文行；只去欄位前綴，原文段內換行合併單空格，段落之間 \\n\\n。
parse_strays 照收（鬥氣 3 條：D+1200 / B+3600 / 鬥氣盔甲）。
不摘要、不改字、不補價格。無 REG、不寫 ref、notes 一律 []。

E5 7 檔：
  靈力/靈力概述、靈力/靈力通用技能、靈力/靈感體質、靈能、鬥氣、
  魔力/法術列表/A級S級以上通用法術、魔力/法術列表/通用B級法術。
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
SEP_RE = re.compile(r'^[=\-—_·．.＝\s]+$')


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


def join(parts, sep='\n\n'):
    parts = [p for p in parts if p]
    return sep.join(parts) if parts else None


def infer_level(price):
    if not price:
        return None
    p = price.translate(FULLWIDTH)
    m = re.match(r'^' + LEVEL + r'(?![A-Za-z0-9])', p.strip())
    return m.group(0) if m else None


def strip_spaces(v):
    return v.translate(FULLWIDTH).replace(' ', '').replace('\u3000', '')


class Page:
    def __init__(self, rel):
        self.rel = rel
        raw = R.parse_blocks(SRC + rel)
        self.raw = [t for _, _, t in raw]
        self.blocks = [clean(t) for t in self.raw]
        self.items = []          # [(block_no, line_text)]，去掉純分隔線
        for n, t in enumerate(self.raw, 1):
            t = t.replace('\r\n', '\n').replace('\r', '\n')
            for line in t.split('\n'):
                s = re.sub(r'[ \t\u3000]+', ' ', line).strip()
                if not s or SEP_RE.fullmatch(s):
                    continue
                self.items.append((n, s))
        self.block_items = {}
        for i, (bn, _) in enumerate(self.items):
            self.block_items.setdefault(bn, []).append(i)
        strays = R.parse_strays(SRC + rel)
        self.strays = [s for s in strays]
        self.stray_texts = [clean(s[-1]) for s in strays]
        self.item_cover = {}
        self.stray_cover = {}

    def b(self, n):
        return self.blocks[n - 1]

    # -- 覆蓋 -----------------------------------------------------------------
    def mark_item(self, i, dest):
        assert 0 <= i < len(self.items), (self.rel, i)
        self.item_cover.setdefault(i, [])
        if dest not in self.item_cover[i]:
            self.item_cover[i].append(dest)

    def mark_span(self, a, b, dest):
        assert 0 <= a <= b < len(self.items), (self.rel, a, b, len(self.items))
        for i in range(a, b + 1):
            self.mark_item(i, dest)

    def mark(self, a, b, dest):
        """以 block 範圍標記（含該 block 全部原文行）。"""
        for n in range(a, b + 1):
            for i in self.block_items.get(n, []):
                self.mark_item(i, dest)

    def mark_stray(self, anchor, sub, dest):
        key = 's%d+%d' % (anchor, sub)
        self.stray_cover.setdefault(key, [])
        if dest not in self.stray_cover[key]:
            self.stray_cover[key].append(dest)

    def assert_covered(self):
        missing = [i for i in range(len(self.items)) if i not in self.item_cover]
        assert not missing, (self.rel, 'uncovered lines', missing[:20],
                             [self.items[i][1][:30] for i in missing[:5]])
        missing_st = [k for k in ('s%d+%d' % (a, s) for a, s, _, _ in self.strays)
                      if k not in self.stray_cover]
        assert not missing_st, (self.rel, 'uncovered strays', missing_st)

    def coverage_rows(self):
        rows = []
        for n in range(1, len(self.blocks) + 1):
            dests = []
            for i in self.block_items.get(n, []):
                for d in self.item_cover.get(i, []):
                    if d not in dests:
                        dests.append(d)
            rows.append((n, dests))
        for a, s, _, _ in self.strays:
            rows.append(('s%d+%d' % (a, s), self.stray_cover['s%d+%d' % (a, s)]))
        return rows

    def find_skill_starts(self, names, start_at=0):
        """依原文順序找技能起始行；支援「名稱：X」。"""
        starts = []
        cur = start_at
        for nm in names:
            found = None
            for i in range(cur, len(self.items)):
                s = self.items[i][1]
                if s == nm or s == '名稱：' + nm or s == '名稱:' + nm:
                    found = i
                    break
            assert found is not None, (self.rel, 'skill name not found', nm)
            starts.append(found)
            cur = found + 1
        return starts


# ---------------------------------------------------------------------------
# 技能欄位
# ---------------------------------------------------------------------------
LABEL_RE = re.compile(r'^([^：:]{1,12})[：:]\s*(.*)$')
LABELS = {
    '關鍵字': 'keywords', '關鍵詞': 'keywords',
    '專業': 'profession', '威力值': 'power', '威力': 'power',
    '價格': 'price', '等級': 'level', '名稱': 'name',
    '動作': 'action', '施法時間': 'action', '施展時間': 'action',
    '能耗': 'cost', '消耗': 'cost', '花費': 'cost',
    '成份': 'components', '成分': 'components', '法術成分': 'components',
    '射程': 'range', '距離': 'range', '目標': 'target',
    '範圍': 'area', '影響區域': 'area', '區域': 'area',
    '持續': 'duration', '持續時間': 'duration', '對抗': 'opposed',
    '描述': 'text', '效果': 'effect',
    '增幅': 'effect', '升階': 'effect', '研發': 'effect', '進化': 'effect',
    '被動': 'effect',
    '特殊': 'note', '例': 'note', '例子': 'note',
    '類別': 'note', '類型': 'note', '專有': 'note', '咒文': 'note',
    '前提': 'prerequisite', '先決條件': 'prerequisite',
    '啓動 DC': 'dc', '意志 DC': 'dc', 'DC': 'dc',
}
# 這些欄位合併時保留原文標籤前綴（含冒號與原空白）
PRESERVE_PREFIX = {'增幅', '升階', '研發', '進化', '特殊', '例', '例子', '被動',
                   '類別', '類型', '專有', '咒文'}
META_FIELDS = {'price', 'level', 'action', 'cost', 'dc', 'range', 'area',
               'target', 'duration', 'keywords', 'profession', 'power',
               'components', 'opposed', 'prerequisite'}


def parse_skill(pg, a, b, name):
    """解析 [a,b] 原文行切片為欄位群；回傳 groups（依原文順序）。"""
    first_bn, first = pg.items[a]
    heading_rest = None
    if first == name:
        pass
    elif first == '名稱：' + name or first == '名稱:' + name:
        pass
    else:
        raise AssertionError((pg.rel, 'bad heading', name, first))

    groups = []
    cur = None

    def new_group(label, field, prefix, had_val):
        nonlocal cur
        cur = {'label': label, 'field': field, 'prefix': prefix,
               'had_val': had_val, 'paras': [], 'last_bn': None}
        groups.append(cur)
        return cur

    seq = pg.items[a + 1:b + 1]
    for oi, (bn, line) in enumerate(seq):
        m = LABEL_RE.match(line)
        if m and m.group(1).strip() in LABELS:
            lab = m.group(1).strip()
            field = LABELS[lab]
            if field == 'name':
                # 「名稱：X」只會出現在起始行；若在段中出現則視為原文續行
                pass
            else:
                val = m.group(2).strip()
                prefix = line[:m.start(2)] if lab in PRESERVE_PREFIX else ''
                new_group(lab, field, prefix, bool(val))
                if val:
                    cur['paras'].append(val)
                    cur['last_bn'] = bn
                continue
        # 非標籤行
        if cur is None:
            new_group(None, 'text', '', False)
        elif cur['field'] in META_FIELDS or cur['label'] in ('類別', '類型'):
            # 欄位欄之後的無標籤原文（例：力場之劍、鋼筋鐵骨）歸效果；
            # 靈能「類別」後的無標籤正文亦歸效果（心靈傳感）
            new_group(None, 'effect', '', False)
        elif (cur['label'] == '特殊' and oi + 1 < len(seq) and
              seq[oi + 1][1].startswith('本質：')):
            # 斷罪之劍：特殊之後接武器數據塊（本質：），歸效果
            new_group(None, 'effect', '', False)
        if cur['last_bn'] == bn and cur['paras']:
            cur['paras'][-1] = cur['paras'][-1] + ' ' + line
        else:
            cur['paras'].append(line)
        cur['last_bn'] = bn
    return groups, heading_rest


def gval(g):
    paras = [p for p in g['paras'] if p]
    if not paras:
        return None
    if g['prefix']:
        if g['had_val']:
            paras[0] = g['prefix'] + paras[0]
        else:
            paras.insert(0, g['prefix'].strip())
    return '\n\n'.join(paras)


def gather(groups, field):
    out = []
    for g in groups:
        if g['field'] != field:
            continue
        v = gval(g)
        if v and v not in out:
            out.append(v)
    return out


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
    for k in ('keywords', 'profession', 'power', 'components', 'opposed'):
        v = extra.get(k)
        if v is not None:
            d[k] = v
    return d


def build_skill(pg, a, b, name, level=None, price=None, prerequisite=None,
                page_level=None):
    groups, heading_rest = parse_skill(pg, a, b, name)

    def one(field):
        got = gather(groups, field)
        assert len(got) <= 1, (pg.rel, name, field, got)
        return got[0] if got else None

    def cost_one():
        got = gather(groups, 'cost')
        if not got:
            return None
        if len(got) == 1:
            return got[0]
        # 原文明列「能耗」與「花費」兩種同義標籤時取帶單位的較完整值
        return max(got, key=lambda v: (('魔力' in v) or ('點' in v) or
                                       ('能量' in v), len(v)))

    src_price = one('price')
    if price is not None:
        assert src_price is None, (pg.rel, name, 'unexpected source price', src_price)
        price = price.translate(FULLWIDTH).replace(' ', '')
    else:
        price = strip_spaces(src_price) if src_price else None
        if price:
            assert PRICE_RE.fullmatch(price), (pg.rel, name, price)

    explicit_level = one('level')
    if explicit_level:
        explicit_level = explicit_level.strip()
    lv = level if level is not None else (explicit_level or infer_level(price))
    if level is None and lv is None and page_level:
        lv = page_level
    # 原文明示：「雖然需要BB購買，但解除魔法/爆破是一個5級（B級）法術」
    if name in BB_AS_B and lv == 'BB':
        lv = 'B'

    text_parts = []
    if heading_rest:
        text_parts.append(heading_rest)
    text_parts += gather(groups, 'text')
    text = join(text_parts)
    # 力牆術原文有兩個「範圍：」：第一個是範圍，第二個實為效果正文
    area_vals = gather(groups, 'area')
    area = area_vals[0] if area_vals else None
    extra_area = area_vals[1:]
    effect = join(gather(groups, 'effect') + extra_area)
    note = join(gather(groups, 'note'))
    pre = prerequisite if prerequisite is not None else one('prerequisite')
    return mk_skill(
        name=name, level=lv, price=price, action=one('action'), cost=cost_one(),
        dc=one('dc'), range_=one('range'), area=area, target=one('target'),
        duration=one('duration'), text=text, effect=effect, note=note,
        prerequisite=pre, keywords=one('keywords'),
        profession=one('profession'), power=one('power'),
        components=one('components'), opposed=one('opposed'))


# ---------------------------------------------------------------------------
# JSON 結構
# ---------------------------------------------------------------------------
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
# 靈力概述（20 段；prose only）
# ---------------------------------------------------------------------------
def build_lingli_overview():
    pg = Page('靈力/靈力概述')
    assert pg.b(1) == '靈力', pg.b(1)
    pg.mark(1, 1, 'title')
    essence = must_strip(pg.b(2), '本質')
    assert essence == '魔幻本質', essence
    pg.mark(2, 2, 'essence')
    summary = must_strip(pg.b(3), '描述')
    pg.mark(3, 3, 'summary')
    t5, _ = split_title(pg.b(5))
    t6, _ = split_title(pg.b(6))
    t13, _ = split_title(pg.b(13))
    t14, _ = split_title(pg.b(14))
    t16, _ = split_title(pg.b(16))
    t17, _ = split_title(pg.b(17))
    assert (t5, t6, t13, t14, t16, t17) == (
        '靈力池', '使用靈力', '能量兼容', '能量抵消', '靈力的基礎用法',
        '恢復靈感疲勞'), (t5, t6, t13, t14, t16, t17)
    secs = [
        prose_section('介紹', pg.b(4)),
        prose_section(t5, strip_prefix(pg.b(5), t5)),
        prose_section(t6, join([strip_prefix(pg.b(6), t6)] +
                               [pg.b(n) for n in range(7, 13)])),
        prose_section(t13, strip_prefix(pg.b(13), t13)),
        prose_section(t14, join([strip_prefix(pg.b(14), t14), pg.b(15)])),
        prose_section(t16, strip_prefix(pg.b(16), t16)),
        prose_section(t17, join([strip_prefix(pg.b(17), t17)] +
                                [pg.b(n) for n in range(18, 21)])),
    ]
    for a, b, dest in ((4, 4, 'prose:介紹'), (5, 5, 'prose:靈力池'),
                       (6, 12, 'prose:使用靈力'), (13, 13, 'prose:能量兼容'),
                       (14, 15, 'prose:能量抵消'),
                       (16, 16, 'prose:靈力的基礎用法'),
                       (17, 20, 'prose:恢復靈感疲勞')):
        pg.mark(a, b, dest)
    data = doc('nengliangchi_靈力概述', '靈力概述', '靈力/靈力概述',
               essence, None, None, summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 靈力通用技能（147 行；prose 頁首說明 + 10 張 skill）
# ---------------------------------------------------------------------------
LINGLI_SKILLS = ['靈火', '側擊碟', '光榮之手', '瞬步', '咒玩', '靈丸',
                 '靈光劍', '超加速', '念動螺旋', '被封印的房間']


def build_lingli_skills():
    pg = Page('靈力/靈力通用技能')
    assert pg.b(1) == '通用靈力技能：', pg.b(1)
    assert pg.b(2) == '所有本頁下的技能皆爲魔幻本質。', pg.b(2)
    pg.mark(1, 2, 'prose:通用靈力技能')
    starts = pg.find_skill_starts(LINGLI_SKILLS)
    assert starts[0] == 2, starts
    items = []
    for i, nm in enumerate(LINGLI_SKILLS):
        a = starts[i]
        b = starts[i + 1] - 1 if i + 1 < len(starts) else len(pg.items) - 1
        pg.mark_span(a, b, 'skill:' + nm)
        items.append(build_skill(pg, a, b, nm))
    secs = [
        prose_section('通用靈力技能', pg.b(2)),
        skills_section('靈力通用技能', items),
    ]
    data = doc('nengliangchi_靈力通用技能', '靈力通用技能', '靈力/靈力通用技能',
               None, None, None, '', secs)
    return pg, data


# ---------------------------------------------------------------------------
# 靈感體質（8 段；本質/價格/能量池/技能樹/特性；prose only）
# ---------------------------------------------------------------------------
def build_linggan():
    pg = Page('靈力/靈感體質')
    assert pg.b(1) == '靈感體質', pg.b(1)
    pg.mark(1, 1, 'title')
    essence = must_strip(pg.b(2), '本質')
    pg.mark(2, 2, 'essence')
    once = must_strip(pg.b(3), '價格')
    once = once.translate(FULLWIDTH).replace(' ', '')
    assert once == 'D+1000', once
    pg.mark(3, 3, 'oncePrice')
    t7, v7 = split_title(pg.b(7))
    t8, v8 = split_title(pg.b(8))
    assert (t7, t8) == ('靈異第六感', '感知靈體'), (t7, t8)
    assert v7 and v8
    secs = [
        prose_section('能量池與技能樹', join([pg.b(4), pg.b(5), pg.b(6)])),
        prose_section(t7, v7),
        prose_section(t8, v8),
    ]
    pg.mark(4, 8, 'prose:能量池/技能樹/特性')
    data = doc('nengliangchi_靈感體質', '靈感體質', '靈力/靈感體質',
               essence, None, once, '', secs)
    return pg, data


# ---------------------------------------------------------------------------
# 靈能（240 段；prose 規則/現象/價表 + 5 派系 20 個等級 skills 段）
# ---------------------------------------------------------------------------
LINGNENG_NAMES = [
    '傳心術', '無視我', '激發勇氣', '詛咒機魂', '暗示', '心靈震爆',
    '生物閃電', '電光一閃', '封印創傷', '強化感官', '痙攣',
    '吸除毒素', '焚血咒', '壓縮肢體', '鋼筋鐵骨', '鮮血奔湧', '細胞控制',
    '生命虹吸', '亞空間之速', '預知精準', '探尋事物', '完美時刻', '白噪音',
    '厄運降臨', '觸物占卜', '一孔之見', '高瞻遠矚', '預知警覺', '預知將來',
    '非凡射擊', '全知全能', '傳感護盾', '力場箭', '意念撞擊', '心靈傳感',
    '力場彈幕', '棄絕機身', '無限之門', '念動天幕', '衝擊波',
    '聖吉列斯之盾', '黑暗恐懼', '狂怒釋放', '縛魂', '聖吉列斯之翼',
    '沸騰之血', '英雄之力', '鮮血長槍', '聖吉列斯之劍',
]
LINGNENG_PRICES = {'D': 'D+1000', 'C': 'C+2000', 'B': 'B+4000',
                   'A': 'A+8000', 'S': 'S+12000'}
LINGNENG_LEVEL_RE = re.compile(r'^([DCBAS])\s*級$')


def build_lingneng():
    pg = Page('靈能')
    assert pg.b(1) == '靈能', pg.b(1)
    pg.mark(1, 1, 'title')
    summary = pg.b(2)
    pg.mark(2, 2, 'summary')
    pre = pg.b(4)
    assert pre.startswith('靈能無法自行開啓'), pre
    pg.mark(3, 4, 'prose:能量池規則')
    # 價表
    price_table = {}
    for n in range(60, 65):
        t = pg.b(n)
        m = re.match(r'^([DCBAS])級：(' + LEVEL + r'\+\d+)$', t)
        assert m, (n, t)
        price_table[m.group(1)] = m.group(2)
    assert price_table == LINGNENG_PRICES, price_table
    t5, _ = split_title(pg.b(5))
    t9, _ = split_title(pg.b(9))
    assert (t5, t9) == ('靈能的基礎用法', '靈能的恢復'), (t5, t9)

    secs = [
        prose_section('能量池規則', join([pg.b(3), pg.b(4)])),
        prose_section(t5, join([strip_prefix(pg.b(5), t5)] +
                               [pg.b(n) for n in range(6, 9)])),
        prose_section(t9, strip_prefix(pg.b(9), t9)),
        prose_section('可選：靈能現象', join([pg.b(n) for n in range(10, 59)])),
        prose_section('價格', join([pg.b(n) for n in range(59, 65)])),
    ]
    for a, b, dest in ((3, 4, 'prose:能量池規則'), (5, 8, 'prose:靈能的基礎用法'),
                       (9, 9, 'prose:靈能的恢復'), (10, 58, 'prose:靈能現象'),
                       (59, 64, 'prose:價格')):
        pg.mark(a, b, dest)

    # 派系標題行
    faction_idx = []
    for i, (bn, s) in enumerate(pg.items):
        if (s.startswith('通用靈能') and s.endswith('系')) or s == '血天使靈能':
            faction_idx.append(i)
    assert len(faction_idx) == 5, [pg.items[i][1] for i in faction_idx]
    names_starts = pg.find_skill_starts(LINGNENG_NAMES)
    start_map = {i: nm for nm, i in zip(LINGNENG_NAMES, names_starts)}

    for fi, fidx in enumerate(faction_idx):
        fend = faction_idx[fi + 1] if fi + 1 < len(faction_idx) else len(pg.items)
        faction = pg.items[fidx][1]
        pg.mark_item(fidx, 'section heading')
        region_a = fidx + 1
        region_b = fend - 1
        # 事件：等級標題 / 技能起始
        events = []
        for i in range(region_a, region_b + 1):
            s = pg.items[i][1]
            m = LINGNENG_LEVEL_RE.match(s)
            if m:
                events.append(('level', i, m.group(1)))
            elif i in start_map:
                events.append(('skill', i, start_map[i]))
        assert events and events[0][0] == 'level', (faction, events[:2])
        covered = set()
        for ei, ev in enumerate(events):
            if ev[0] == 'level':
                pg.mark_item(ev[1], 'section heading')
                covered.add(ev[1])
        level_items = {}
        level_order = []
        cur_level = None
        for ei, ev in enumerate(events):
            if ev[0] == 'level':
                cur_level = ev[2]
                if cur_level not in level_order:
                    level_order.append(cur_level)
                continue
            assert cur_level, (faction, ev)
            a = ev[1]
            b = events[ei + 1][1] - 1 if ei + 1 < len(events) else region_b
            for i in range(a, b + 1):
                assert i not in covered or i in start_map, (pg.rel, 'overlap', i)
                covered.add(i)
            baseline = None
            if faction == '血天使靈能':
                assert pg.items[fidx + 1][1] == '只有血天使可以開啓並選擇此靈能派系'
                baseline = pg.items[fidx + 1][1]
            nm = ev[2]
            item = build_skill(pg, a, b, nm, level=cur_level,
                               price=price_table[cur_level],
                               prerequisite=baseline)
            pg.mark_span(a, b, 'skill:%s:%s' % (faction, nm))
            level_items.setdefault(cur_level, []).append(item)
        # 派系區內未被事件涵蓋的行（血天使條件句）
        rest = [i for i in range(region_a, region_b + 1) if i not in covered]
        if rest:
            assert faction == '血天使靈能' and len(rest) == 1, (faction, rest)
            cond = pg.items[rest[0]][1]
            assert cond == '只有血天使可以開啓並選擇此靈能派系', cond
            pg.mark_item(rest[0], 'prose:血天使靈能')
            secs.append(prose_section('血天使靈能', cond))
        for lv in level_order:
            lst = level_items.get(lv)
            assert lst, (faction, lv)
            secs.append(skills_section('%s %s 級' % (faction, lv), lst))

    data = doc('nengliangchi_靈能', '靈能', '靈能', None, pre, None,
               summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 鬥氣（68 段 + 3 strays；prose only；等級價 D/C/B/A 為本體成長，入 prose）
# ---------------------------------------------------------------------------
def build_douqi():
    pg = Page('鬥氣')
    assert pg.b(1) == '鬥氣', pg.b(1)
    pg.mark(1, 1, 'title')
    summary = pg.b(2)
    pg.mark(2, 2, 'summary')
    assert [t for _, _, _, t in pg.strays] == ['D+1200', 'B+3600', '鬥氣盔甲']
    stray = {('s%d+%d' % (a, s)): t for a, s, _, t in pg.strays}
    for a, s, _, _ in pg.strays:
        pg.mark_stray(a, s, 'prose:鬥氣等級')
    t6, _ = split_title(pg.b(6))
    t9, _ = split_title(pg.b(9))
    assert (t6, t9) == ('鬥氣的恢復', '鬥氣的基本用法'), (t6, t9)
    secs = [
        prose_section('能量池規則', join([pg.b(3), pg.b(4), pg.b(5)])),
        prose_section(t6, join([strip_prefix(pg.b(6), t6), pg.b(7), pg.b(8)])),
        prose_section(t9, join([strip_prefix(pg.b(9), t9), pg.b(10), pg.b(11)])),
        prose_section('D 級鬥氣', join([stray['s11+1']] +
                                       [pg.b(n) for n in range(12, 15)])),
        prose_section('C 級鬥氣', join([pg.b(n) for n in range(15, 20)])),
        prose_section('B 級鬥氣', join([stray['s19+1']] +
                                       [pg.b(n) for n in range(20, 24)] +
                                       [stray['s23+1']] +
                                       [pg.b(n) for n in range(24, 30)])),
        prose_section('A 級鬥氣', join([pg.b(n) for n in range(30, 36)])),
        prose_section('鬥氣類型', join([pg.b(n) for n in range(37, 69)])),
    ]
    for a, b, dest in ((3, 5, 'prose:能量池規則'), (6, 8, 'prose:鬥氣的恢復'),
                       (9, 11, 'prose:鬥氣的基本用法'), (12, 14, 'prose:D 級'),
                       (15, 19, 'prose:C 級'), (20, 29, 'prose:B 級'),
                       (30, 35, 'prose:A 級'), (36, 68, 'prose:鬥氣類型')):
        pg.mark(a, b, dest)
    data = doc('nengliangchi_鬥氣', '鬥氣', '鬥氣', None, None, None,
               summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 通用法術清單（A級S級以上 27 招 / B級 52 招）
# ---------------------------------------------------------------------------
A_NAMES = [
    '殲星射線', '四天聖精奉還', '心靈屏障', '斷罪之劍', '神智之蝕', '末日浩劫',
    '造物術', '奧術彈幕', '真知術', '死亡法陣', '鋼筋鐵骨', '力場之劍', '副意識',
    '七鍵守護神', '壺中天地', '法術恆定術', '次級時間倒退', '九極星神變',
    '星光破壞炮', '無序空間', '死亡預兆', '超原子崩壞勵起', '死亡黑核爆裂地獄',
    '時間靜止', '博雷爾猿猴打字時空', '次元天衣', '奇蹟術',
]
B_NAMES = [
    '反魔法力場', '引力重壓', '星體禁錮', '陣地作成', '旅人之袍', '旅人之鏡',
    '睡魔之瞳', '投影魔術', '戰鬥之歌', '烈陽光束', '幻化靈體', '極度強化',
    '萬葉冥響', '以血還血', '精魂返回', '聖痕十字', '晝夢者擊殺術', '心智破壞',
    '形態操控', '氣化形體', '力牆術', '旋風術', '融身入林', '虹光噴射', '護身掌',
    '透視術', '幻像身影', '術式兵裝', '蔓陀羅詛咒', '虛空避難所', '奧能脈衝',
    '能量之座', '寒冰閃耀-冰尖柱爆裂', '霜寒刺骨', '冰川風暴', '咆哮術', '緩慢術',
    '音鳴爆', '凍寒之觸', '祕法眼', '連環閃電', '冰封法球', '魔封法球', '碧波之牢',
    '怒濤之嘯', '法師鎖鏈', '謳歌生命月之輝', '任意門',
    '解除魔法（普里米爾虛無魔法）', '爆破（普里米爾虛無魔法）', '月靈髓液',
    '肉體侵蝕術',
]


def build_a():
    pg = Page('魔力/法術列表/A級S級以上通用法術')
    assert pg.b(1) == '通用黑魔法系列：', pg.b(1)
    assert pg.b(2).startswith('只要學會操弄這些神祕的力量'), pg.b(2)
    pg.mark(1, 2, 'prose:通用黑魔法系列')
    starts = pg.find_skill_starts(A_NAMES)
    assert starts[0] == 2, starts[:3]
    items = []
    for i, nm in enumerate(A_NAMES):
        a = starts[i]
        b = starts[i + 1] - 1 if i + 1 < len(starts) else len(pg.items) - 1
        pg.mark_span(a, b, 'skill:' + nm)
        items.append(build_skill(pg, a, b, nm))
    secs = [
        prose_section('通用黑魔法系列', pg.b(2)),
        skills_section('A級S級以上通用法術', items),
    ]
    data = doc('nengliangchi_A級S級以上通用法術', 'A級S級以上通用法術',
               '魔力/法術列表/A級S級以上通用法術', None, None, None, '', secs)
    return pg, data


def build_b():
    pg = Page('魔力/法術列表/通用B級法術')
    starts = pg.find_skill_starts(B_NAMES)
    assert starts[0] == 0, starts[:3]
    items = []
    for i, nm in enumerate(B_NAMES):
        a = starts[i]
        b = starts[i + 1] - 1 if i + 1 < len(starts) else len(pg.items) - 1
        pg.mark_span(a, b, 'skill:' + nm)
        items.append(build_skill(pg, a, b, nm, page_level='B'))
    secs = [skills_section('通用B級法術', items)]
    data = doc('nengliangchi_通用B級法術', '通用B級法術',
               '魔力/法術列表/通用B級法術', None, None, None, '', secs)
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
META_FIELDS_AUDIT = ('price', 'action', 'cost', 'dc', 'range', 'area', 'target',
                     'duration', 'keywords', 'profession', 'power',
                     'components', 'opposed', 'prerequisite')
# 原文明確：「雖然需要BB購買，但解除魔法/爆破是一個5級（B級）法術」
BB_AS_B = {'解除魔法（普里米爾虛無魔法）', '爆破（普里米爾虛無魔法）'}


def audit(data, pg):
    pg.assert_covered()
    assert data['notes'] == []
    hay = list(pg.blocks) + list(pg.stray_texts)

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
                if it.get('level') != infer_level(it['price']):
                    assert (it['name'] in BB_AS_B and
                            it['level'] == infer_level(it['price']).replace('BB', 'B')), (
                        data['id'], it['name'], it['price'], it['level'])
                assert it['price'] in ' '.join(hay), (
                    data['id'], 'price not in source', it['price'])
            else:
                assert it.get('level') is None or it.get('level') in (
                    'B', 'A', 'S'), (data['id'], it['name'], it['level'])
            for f in META_FIELDS_AUDIT:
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
                assert not any(p.startswith(b['name'] + '：') or
                               p.startswith(b['name'] + ':')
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
    ('nengliangchi_靈力概述', build_lingli_overview),
    ('nengliangchi_靈力通用技能', build_lingli_skills),
    ('nengliangchi_靈感體質', build_linggan),
    ('nengliangchi_靈能', build_lingneng),
    ('nengliangchi_鬥氣', build_douqi),
    ('nengliangchi_A級S級以上通用法術', build_a),
    ('nengliangchi_通用B級法術', build_b),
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
            'id': pid, 'blocks': len(pg.blocks), 'items': len(pg.items),
            'strays': len(pg.strays), 'levels': st['levels'],
            'features': st['features'], 'skills': st['skills'],
            'prose': st['prose'], 'sections': len(data['sections']),
            'summary': len(data['summary'] or ''),
            'oncePrice': data['oncePrice'], 'essence': data['essence'],
            'prerequisite': data['prerequisite'],
            'coverage': pg.coverage_rows(),
        }
        results.append(rec)
        print('built', pid, {k: v for k, v in rec.items()
                             if k not in ('coverage', 'prerequisite')})
    print('TOTAL', len(results))
    with io.open(os.path.join(os.environ.get('TEMP', '.'),
                              'nengliangchi_e5_stats.json'),
                 'w', encoding='utf-8', newline='\n') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
