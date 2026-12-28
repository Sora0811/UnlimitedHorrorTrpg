# -*- coding: utf-8 -*-
"""技藝批次 J9（19 檔）→ data/jiyi/*.json

玩家文字全部取自原文 blocks（build.rule_digest.parse_blocks；游離段 parse_strays），
md-v2 僅互證；程式化抽字，只去欄位前綴、段內換行合併單空格，不改字。
"""
from __future__ import annotations

import io
import json
import os
import re
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R  # noqa: E402

SRC = '資源/技藝/'
OUT_DIR = os.path.join(ROOT, 'data', 'jiyi')

FILES = [
    ('jiyi_海軍六式', '海軍六式', '特殊招式/海軍六式'),
    ('jiyi_無敵風火輪', '無敵風火輪', '特殊招式/無敵風火輪'),
    ('jiyi_獅子吼', '獅子吼', '特殊招式/獅子吼'),
    ('jiyi_獅子咆哮彈', '獅子咆哮彈', '特殊招式/獅子咆哮彈'),
    ('jiyi_童虎流暴甲術', '童虎流暴甲術', '特殊招式/童虎流暴甲術'),
    ('jiyi_箜篌曲', '箜篌曲', '特殊招式/箜篌曲'),
    ('jiyi_精神指令', '精神指令', '特殊招式/精神指令'),
    ('jiyi_裝逼之影能力組', '裝逼之影能力組', '特殊招式/裝逼之影能力組'),
    ('jiyi_詩詞歌賦', '詩詞歌賦', '特殊招式/詩詞歌賦'),
    ('jiyi_鐵球迴轉', '鐵球迴轉', '特殊招式/鐵球迴轉'),
    ('jiyi_雪乃流奧義', '雪乃流奧義', '特殊招式/雪乃流奧義'),
    ('jiyi_風行天下', '風行天下', '特殊招式/風行天下'),
    ('jiyi_飛龍探雲手', '飛龍探雲手', '特殊招式/飛龍探雲手'),
    ('jiyi_乙太棉身（護身勁）', '乙太棉身（護身勁）', '白家武學/乙太棉身（護身勁）'),
    ('jiyi_光電腿（身法）', '光電腿（身法）', '白家武學/光電腿（身法）'),
    ('jiyi_核融拳', '核融拳', '白家武學/核融拳'),
    ('jiyi_無相訣（心法）', '無相訣（心法）', '白家武學/無相訣（心法）'),
    ('jiyi_金剛壓元功', '金剛壓元功', '白家武學/金剛壓元功'),
    ('jiyi_雙重禁咒曲', '雙重禁咒曲', '白家武學/雙重禁咒曲'),
]

SKILL_KEYS = ('name', 'level', 'price', 'branch', 'action', 'cost', 'dc', 'range',
              'area', 'target', 'duration', 'text', 'effect', 'note', 'prerequisite', 'produces')


def flat(t: str) -> str:
    """段內換行合併單空格（不改字）。"""
    return ' '.join(x.strip() for x in t.replace('\r', '').split('\n') if x.strip()).strip()


def slabel(text: str, label: str) -> str:
    """去掉行首的「欄位：」前綴。"""
    return re.sub(r'^' + re.escape(label) + r'\s*[：:]\s*', '', text, count=1)


def mk_skill(name, **kw):
    item = {k: kw.get(k) for k in SKILL_KEYS}
    item['name'] = name
    return item


def mk_level(level, label, price, text=None, **kw):
    row = {
        'level': level, 'label': label, 'price': price, 'pool': kw.get('pool'),
        'trees': kw.get('trees') or [], 'traits': kw.get('traits') or [],
        'special': kw.get('special'), 'text': text,
    }
    return row


def sec(kind, title, **payload):
    s = {'kind': kind, 'title': title}
    s.update(payload)
    return s


def sec_skills(title, items):
    return sec('skills', title, items=items)


def sec_prose(title, text):
    return sec('prose', title, text=text)


def sec_levels(rows, title='主體等級'):
    return sec('levels', title, rows=rows)


def sec_attachments(title, items):
    return sec('attachments', title, items=items)


def level_from_price(price):
    if not price:
        return None
    m = re.match(r'^\s*([A-Z]+)\s*(?:[＋+]|\d)', price)
    if not m:
        return None
    return m.group(1)


class Doc:
    def __init__(self, id_, name, rel):
        self.id = id_
        self.name = name
        self.rel = rel
        src = SRC + rel
        self.blocks = R.parse_blocks(src)
        self.strays = R.parse_strays(src)
        self.bm = {n: t for n, _o, t in self.blocks}
        self.raw = {n: t for n, _o, t in self.blocks}
        self.used = set()
        self.stray_used = set()
        self.stray_map = {}
        for a, sub, _off, t in self.strays:
            self.stray_map.setdefault(a, []).append((sub, t))

    def B(self, n, strip=None):
        self.used.add(n)
        t = flat(self.bm[n])
        if strip:
            t = slabel(t, strip)
        return t

    def skip(self, n):
        self.used.add(n)

    def T(self, nums, strip=None):
        parts = []
        for n in nums:
            t = self.B(n)
            if strip:
                t = slabel(t, strip)
            if t:
                parts.append(t)
        return '\n\n'.join(parts)

    def L(self, n):
        """取 block 的原始行（每行 flat），用於原文把多個小節塞進同一 <p> 的頁面。"""
        self.used.add(n)
        return [flat(x) for x in self.raw[n].splitlines() if flat(x)]

    def strays_after(self, anchor):
        out = []
        for sub, t in self.stray_map.get(anchor, []):
            self.stray_used.add((anchor, sub))
            out.append(flat(t))
        return out


# ---------------------------------------------------------------- builders

def b_haijun(d):
    d.skip(1)
    essence = d.B(2, '本質')
    once = d.B(3, '價格')
    summary = d.T(list(range(4, 16)))
    for n in (16, 41, 66):
        d.skip(n)  # 攻擊：／防守：／行動力： 小標（作 branch）
    skills = []

    def one(h, end, group=None, price=None, lvl=None):
        name = d.B(h)
        text = None
        eff = []
        for n in range(h + 1, end + 1):
            t = d.B(n)
            m = re.match(r'^描述\s*[：:]\s*(.*)$', t)
            if m and text is None:
                text = m.group(1).strip()
                continue
            m = re.match(r'^效果\s*[：:]\s*(.*)$', t)
            if m:
                eff.append(m.group(1).strip())
                continue
            eff.append(t)
        skills.append(mk_skill(name, level=lvl, price=price, branch=group,
                               text=text, effect='\n\n'.join(x for x in eff if x) or None))

    for h, end, grp in [(17, 28, '攻擊'), (29, 40, '攻擊'), (42, 53, '防守'),
                        (54, 65, '防守'), (67, 78, '行動力'), (79, 90, '行動力')]:
        one(h, end, grp, 'C+2000', 'C')
    for h, end in [(91, 93), (94, 96), (97, 100)]:
        one(h, end)
    return dict(essence=essence, prerequisite=None, oncePrice=once, summary=summary,
                sections=[sec_skills('技能', skills)])


def b_wudifeng(d):
    d.skip(1)  # 標題
    summary = d.B(2)
    d.skip(10)  # 配套裝備：
    skills = []
    skills.append(mk_skill(d.B(1), price=d.B(4), note=d.B(3), text=d.T([5, 6, 7, 8, 9])))
    skills.append(mk_skill(d.B(20), level='D', price=d.B(23), note=d.B(22),
                           text=d.T([21, 24, 25, 26])))
    branch = d.B(27)
    note = d.B(29)
    skills.append(mk_skill(d.B(30), level='D', price=d.B(31), branch=branch, note=note,
                           text=d.T([28, 32, 33])))
    skills.append(mk_skill(d.B(34), level='D', price=d.B(36), branch=branch, note=note,
                           prerequisite=d.B(35, '前提'), text=d.T([37, 38, 39, 40])))
    att = {'name': d.B(11), 'relation': '配套裝備', 'text': d.T(list(range(12, 20)))}
    return dict(essence=None, prerequisite=None, oncePrice=None, summary=summary,
                sections=[sec_skills('技能', skills),
                          sec_attachments('配套裝備', [att])])


def b_shizihou(d):
    d.skip(1)
    essence = d.B(2, '本質')
    note = d.B(3)
    prereq = d.B(4, '前提')
    price = d.B(5, '價格')
    action = d.B(6, '動作')
    cost = d.B(7, '能耗')
    rng = d.B(8, '射程')
    area = d.B(9, '範圍')
    dur = d.B(10, '持續')
    text = d.B(11, '描述')
    eff = [d.B(12, '效果')] + [d.B(n) for n in range(13, 29)]
    sk = mk_skill('獅子吼', level='C', price=price, action=action, cost=cost, range=rng,
                  area=area, duration=dur, text=text, note=note, prerequisite=prereq,
                  effect='\n\n'.join(x for x in eff if x))
    return dict(essence=essence, prerequisite=prereq, oncePrice=price, summary=text,
                sections=[sec_skills('技能', [sk])])


def b_shizipaoxiao(d):
    title = d.B(1)
    m = re.match(r'^(獅子咆哮彈)\s+([A-Z]+\+\d+)$', title)
    assert m, title
    price = m.group(2)
    prereq = d.B(2, '前提')
    sk1 = mk_skill(m.group(1), level='C', price=price, prerequisite=prereq,
                   text='\n\n'.join([d.B(3), d.B(4)]),
                   effect=d.T(list(range(5, 10))))
    sk2 = mk_skill('獅子咆哮彈（完成型）', price='16 點 XP',
                   effect=d.T(list(range(10, 13))))
    return dict(essence=None, prerequisite=prereq, oncePrice=price, summary=d.B(3),
                sections=[sec_skills('技能', [sk1, sk2])])


def _name_price(text):
    m = re.match(r'^(.*?)\s+([A-Z]+\+\d+|\d+\s*XP)$', text)
    assert m, text
    return m.group(1).strip(), m.group(2).strip()


def b_tonghu(d):
    d.skip(1)
    summary = d.B(2)
    d.skip(10)  # 後續修煉：
    skills = []
    nm, price = _name_price(d.B(3))
    skills.append(mk_skill(nm, level='D', price=price, text=d.B(4),
                           effect=d.T(list(range(5, 10)))))
    for h in (11, 14, 16, 19):
        nm, price = _name_price(d.B(h))
        if h == 11:
            skills.append(mk_skill(nm, price=price, branch='後續修煉',
                                   effect=d.T([12, 13])))
        elif h == 14:
            skills.append(mk_skill(nm, price=price, branch='後續修煉',
                                   effect=d.T([15])))
        elif h == 16:
            skills.append(mk_skill(nm, price=price, branch='後續修煉', text=d.B(17),
                                   effect=d.T([18])))
        else:
            skills.append(mk_skill(nm, price=price, branch='後續修煉', text=d.B(20),
                                   effect=d.T([21])))
    nm, price = _name_price(d.B(22))
    skills.append(mk_skill(nm, level='C', price=price, text=d.B(23),
                           effect=d.T([24])))
    return dict(essence=None, prerequisite=None, oncePrice=None, summary=summary,
                sections=[sec_skills('技能', skills)])


def b_konghou(d):
    l1 = d.L(1)
    essence = slabel(l1[1], '本質')
    l2 = d.L(2)
    prereq = None
    summary_parts = []
    for s in l2:
        if s.startswith('前提'):
            prereq = slabel(s, '前提')
        elif s == '曲目':
            pass
        else:
            summary_parts.append(s)
    summary = '\n\n'.join(summary_parts)
    skills = []
    d.skip(3)  # 沉水潤心
    l4 = d.L(4)
    skills.append(mk_skill('沉水潤心', level='C', price=slabel(l4[0], '價格'),
                           text=slabel(l4[1], '描述'),
                           effect='\n\n'.join(l4[2:])))
    l5, l6, l7, l8, l9 = d.L(5), d.L(6), d.L(7), d.L(8), d.L(9)
    assert l9[-1] == '終章織夢行雲', l9[-1]
    skills.append(mk_skill(l5[0], level='C', price='C+1000',
                           text='\n\n'.join(l5[1:] + l6 + l7 + l8 + l9[:-1])))
    l10 = d.L(10)
    skills.append(mk_skill('終章織夢行雲', level='C', price=slabel(l10[0], '價格'),
                           text='\n\n'.join(l10[1:])))
    return dict(essence=essence, prerequisite=prereq, oncePrice=None, summary=summary,
                sections=[sec_skills('曲目', skills)])


def b_jingshen(d):
    d.skip(1)
    essence = d.B(2, '本質')
    summary = d.B(3, '總描述')
    heads = []
    for n in range(4, len(d.blocks) + 1):
        t = flat(d.bm[n])
        nxt = flat(d.bm[n + 1]) if n + 1 in d.bm else ''
        if re.match(r'^價格\s*[：:]', nxt) and '：' not in t and ':' not in t:
            heads.append(n)
    names = [flat(d.bm[h]) for h in heads]
    assert len(heads) == 13, names
    skills = []
    for i, h in enumerate(heads):
        end = heads[i + 1] - 1 if i + 1 < len(heads) else len(d.blocks)
        name = d.B(h)
        it = mk_skill(name)
        eff = []
        cur = None
        for n in range(h + 1, end + 1):
            t = d.B(n)
            m = re.match(r'^(價格|動作|能耗|射程|目標|範圍|持續|效果|升級|增幅)\s*[：:]\s*(.*)$', t)
            if m:
                lab, val = m.group(1), m.group(2).strip()
                if lab == '價格':
                    it['price'] = val
                    it['level'] = level_from_price(val)
                    cur = None
                elif lab == '動作':
                    it['action'] = val
                    cur = None
                elif lab == '能耗':
                    it['cost'] = val
                    cur = None
                elif lab == '射程':
                    it['range'] = val
                    cur = None
                elif lab == '目標':
                    it['target'] = val
                    cur = None
                elif lab == '範圍':
                    it['area'] = val
                    cur = None
                elif lab == '持續':
                    it['duration'] = val
                    cur = None
                else:
                    if lab == '效果':
                        eff.append(val)
                    else:
                        eff.append(t)
                    cur = 'effect'
                continue
            if cur == 'effect':
                eff.append(t)
            else:
                eff.append(t)
                cur = 'effect'
        it['effect'] = '\n\n'.join(x for x in eff if x) or None
        skills.append(it)
    return dict(essence=essence, prerequisite=None, oncePrice=None, summary=summary,
                sections=[sec_skills('技能', skills)])


def b_zhuangbi(d):
    d.skip(1)
    essence = d.B(2, '本質')
    price = d.B(3, '價格')
    summary = d.B(4, '描述') + '\n\n' + d.B(5)
    heads = [n for n in range(6, len(d.blocks) + 1)
             if flat(d.bm[n]) and '：' not in flat(d.bm[n]) and ':' not in flat(d.bm[n])
             and n + 1 in d.bm and re.match(r'^描述\s*[：:]', flat(d.bm[n + 1]))]
    assert len(heads) == 7, [flat(d.bm[h]) for h in heads]
    skills = []
    for i, h in enumerate(heads):
        end = heads[i + 1] - 1 if i + 1 < len(heads) else len(d.blocks)
        name = d.B(h)
        text, eff, cur = [], [], None
        for n in range(h + 1, end + 1):
            t = d.B(n)
            m = re.match(r'^(描述|效果)\s*[：:]\s*(.*)$', t)
            if m:
                if m.group(1) == '描述':
                    text.append(m.group(2).strip())
                    cur = 'text'
                else:
                    eff.append(m.group(2).strip())
                    cur = 'effect'
                continue
            (text if cur == 'text' else eff).append(t)
        skills.append(mk_skill(name, price=price, text='\n\n'.join(x for x in text if x) or None,
                               effect='\n\n'.join(x for x in eff if x) or None))
    return dict(essence=essence, prerequisite=None, oncePrice=price, summary=summary,
                sections=[sec_skills('技能', skills)])


def b_shici(d):
    l1 = d.L(1)
    summary = '\n\n'.join(l1[1:])
    l2 = d.L(2)
    tiers = []
    i = 0
    while i < len(l2):
        s = l2[i]
        m = re.match(r'^歌賦總決 - 出縣\s+([A-Z]+\+\d+)$', s)
        if m:
            tiers.append({'name': '歌賦總決 - 出縣', 'price': m.group(1), 'hstart': i,
                          'cstart': i + 1})
            i += 1
            continue
        if s in ('達府', '鳴州', '鎮國'):
            pm = re.match(r'^([A-Z]+\+\d+)$', l2[i + 1])
            assert pm, l2[i + 1]
            tiers.append({'name': s, 'price': pm.group(1), 'hstart': i, 'cstart': i + 2})
            i += 2
            continue
        i += 1
    assert [t['name'] for t in tiers] == ['歌賦總決 - 出縣', '達府', '鳴州', '鎮國'], tiers
    tier_skills = []
    for k, t in enumerate(tiers):
        end = tiers[k + 1]['hstart'] if k + 1 < len(tiers) else len(l2)
        body = l2[t['cstart']:end]
        tier_skills.append(mk_skill(t['name'], level=level_from_price(t['price']),
                                    price=t['price'], text='\n\n'.join(body)))
    prose_rule = d.B(3)
    poems = []
    nm, price = d.B(4), d.B(6)
    poems.append(mk_skill(nm, level=level_from_price(price), price=price,
                          text='\n\n'.join([d.B(5)] + [d.B(n) for n in range(7, 21)])))
    nm, price = _name_price(d.B(21))
    poems.append(mk_skill(nm, level=level_from_price(price), price=price,
                          text=d.T(list(range(22, 30)))))
    l30 = d.L(30)
    m = re.match(r'^(人民解放軍解放南京)\s+([A-Z]+\+\d+)\s+(.*)$', l30[0])
    assert m, l30[0]
    poems.append(mk_skill(m.group(1), level=level_from_price(m.group(2)), price=m.group(2),
                          prerequisite=m.group(3).strip(), text='\n\n'.join(l30[1:])))
    nm, price = _name_price(d.B(31))
    poems.append(mk_skill(nm, level=level_from_price(price), price=price,
                          text=d.T(list(range(32, 37)))))
    return dict(essence=None, prerequisite=None, oncePrice=None, summary=summary,
                sections=[sec_skills('五經注我', tier_skills),
                          sec_prose('以招施意', prose_rule),
                          sec_skills('我注五經', poems)])


def b_tieqiu(d):
    d.skip(1)
    summary = d.T([2, 3, 4])
    atts = []
    atts.append({'name': d.B(5), 'relation': d.B(8, '分類').rstrip('、').strip(),
                 'text': d.T(list(range(6, 15)))})
    atts.append({'name': d.B(15), 'relation': d.B(18, '分類').strip(),
                 'text': d.T(list(range(16, 23)))})
    lessons = []
    for h, pn, lv, nums in [
        (23, 24, None, [25, 26, 27]),
        (28, 29, 'D', list(range(30, 36))),
        (36, 37, 'C', list(range(38, 42))),
        (42, 43, 'B', list(range(44, 51))),
        (51, 52, 'A', list(range(53, 60))),
    ]:
        lessons.append(mk_skill(d.B(h), level=lv, price=d.B(pn), text=d.T(nums)))
    tech = []
    for hn, hp, hq, a, b in [
        (61, 62, 63, 64, 65), (66, 67, 68, 69, 69), (70, 71, 72, 73, 74),
        (75, 76, 77, 78, 79), (80, 81, 82, 83, 86), (87, 88, 89, 90, 91),
        (92, 93, 94, 95, 96), (97, 98, 99, 100, 104), (105, 106, 107, 108, 109),
        (110, 111, 112, 113, 114), (115, 116, 117, 118, 126),
        (127, 128, 129, 130, 130), (131, 132, 133, 134, 135),
    ]:
        price = d.B(hp)
        tech.append(mk_skill(d.B(hn), level=level_from_price(price), price=price,
                             text=d.B(hq), effect=d.T(list(range(a, b + 1)))))
    d.skip(60)  # 鐵球迴轉技能樹 小標（作 section title）
    return dict(essence=None, prerequisite=None, oncePrice=None, summary=summary,
                sections=[sec_attachments('裝備', atts),
                          sec_skills('鐵球迴轉', lessons),
                          sec_skills('鐵球迴轉技能樹', tech)])


def b_xuenai(d):
    d.skip(1)
    summary = d.B(2)
    prose = sec_prose('特殊', d.T([3, 4, 5], strip='特殊'))
    specs = [
        # h, price_idx, flavor/text block, effect range
        (6, 7, 12, 13, 16),
        (17, 18, 23, 24, 25),
        (26, 27, 32, 33, 34),
        (35, 36, None, 42, 45),
        (46, 47, None, 53, 55),
    ]
    # 欄位只在前四個欄位區塊（h..text 前），逐個手工指定
    heads = {6: [8, 9, 10, 11], 17: [19, 20, 21, 22], 26: [28, 29, 30, 31],
             35: [37, 38, 39, 40, 41], 46: [48, 49, 50, 51, 52]}
    skills = []
    for h, pn, tblock, a, b in specs:
        name = d.B(h)
        price = d.B(pn)
        action = dc = dur = note = prereq = None
        for n in heads[h]:
            t = d.B(n)
            m = re.match(r'^使用時間\s*[：:]\s*(.*)$', t)
            if m:
                action = m.group(1).strip()
                continue
            m = re.match(r'^意志\s*DC\s*[：:]\s*(.*)$', t)
            if m:
                dc = m.group(1).strip()
                continue
            m = re.match(r'^持續\s*[：:]\s*(.*)$', t)
            if m:
                dur = m.group(1).strip()
                continue
            m = re.match(r'^特殊\s*[：:]\s*(.*)$', t)
            if m:
                note = m.group(1).strip()
                continue
            m = re.match(r'^前提\s*[：:]\s*(.*)$', t)
            if m:
                prereq = m.group(1).strip()
                continue
            raise ValueError((d.rel, n, t[:60]))
        text = d.B(tblock) if tblock else None
        eff = d.T(list(range(a, b + 1)))
        skills.append(mk_skill(name, level=level_from_price(price), price=price,
                               action=action, dc=dc, duration=dur, note=note,
                               prerequisite=prereq, text=text, effect=eff))
    return dict(essence=None, prerequisite=None, oncePrice=None, summary=summary,
                sections=[sec_skills('雪乃流奧義', skills), prose])


def b_fengxing(d):
    d.skip(1)
    summary = d.B(2)
    specs = [
        (3, 4, 7), (8, 9, 10), (11, 12, 12), (13, 14, 14),
        (15, 16, 18), (19, 20, 21), (22, 23, 29),
    ]
    rows = []
    for h, a, b in specs:
        t = d.B(h)
        m = re.match(r'^(第.+式[：:].+?)\s+([A-Z]+\+\d+)$', t)
        assert m, t
        rows.append(mk_level(level_from_price(m.group(2)), m.group(1), m.group(2),
                             text=d.T(list(range(a, b + 1)))))
    return dict(essence=None, prerequisite=None, oncePrice=None, summary=summary,
                sections=[sec_levels(rows)])


def b_feilong(d):
    d.skip(1)
    summary = d.B(2, '描述')
    prose = sec_prose('特殊', d.T([3, 4, 5]))
    rows = []
    for h, a, b in [(6, 7, 10), (11, 12, 13), (14, 15, 17), (18, 19, 21)]:
        t = d.B(h)
        m = re.match(r'^(第.+層)\s*[：:]\s*([A-Z]+\+\d+)$', t)
        assert m, t
        rows.append(mk_level(level_from_price(m.group(2)), m.group(1), m.group(2),
                             text=d.T(list(range(a, b + 1)))))
    return dict(essence=None, prerequisite=None, oncePrice=None, summary=summary,
                sections=[sec_levels(rows), prose])


def _baijia_prose(d, nums):
    return sec_prose('白家入門', d.T(nums))


def b_yitai(d):
    prose = _baijia_prose(d, list(range(1, 9)))
    d.skip(9)
    summary = d.B(10)
    rows = []
    for h, a, b in [(11, 12, 16), (17, 18, 21), (22, 23, 27), (28, 29, 32)]:
        t = d.B(h)
        m = re.match(r'^([DCBAS])\s*級\s*[：:]\s*(.+)$', t)
        assert m, t
        label = re.split(r'[：:]', t)[0].strip()
        rows.append(mk_level(m.group(1), label, m.group(2).strip(),
                             text=d.T(list(range(a, b + 1)))))
    price = d.B(34)
    m = re.match(r'^[（(]\s*(.+?)\s*[）)]$', price)
    assert m, price
    label = d.B(33)
    label = re.split(r'[（(]', label)[0].strip()
    rows.append(mk_level(level_from_price(m.group(1)), label, m.group(1).strip(),
                         text=d.T(list(range(35, 44)))))
    return dict(essence=None, prerequisite=None, oncePrice=None, summary=summary,
                sections=[sec_levels(rows), prose])


def b_guangdian(d):
    prose = _baijia_prose(d, list(range(1, 9)))
    d.skip(9)
    summary = d.B(10)
    rows = []
    for h, a, b in [(11, 12, 17), (18, 19, 25), (26, 27, 42)]:
        t = d.B(h)
        m = re.match(r'^(入門|強化)\s*[：:]\s*([A-Z]+\+\d+)$', t)
        assert m, t
        rows.append(mk_level(level_from_price(m.group(2)), m.group(1), m.group(2),
                             text=d.T(list(range(a, b + 1)))))
    return dict(essence=None, prerequisite=None, oncePrice=None, summary=summary,
                sections=[sec_levels(rows), prose])


def b_herong(d):
    prose = _baijia_prose(d, [])
    stray_text = d.strays_after(0)
    txt = d.T(list(range(1, 8)))
    prose['text'] = '\n\n'.join([x for x in stray_text if x] + [txt])
    d.skip(8)
    d.skip(9)  # 簡介：
    summary = d.B(10)
    rows = []
    for h, a, b in [(11, 12, 13), (14, 15, 27), (28, 29, 45), (46, 47, 55),
                    (56, 57, 67), (68, 69, 78)]:
        t = d.B(h)
        m = re.match(r'^(基礎|入門|強化|掌握|精通|超限)\s*[：:]\s*(.+)$', t)
        assert m, t
        price = m.group(2).strip()
        rows.append(mk_level(level_from_price(price), m.group(1), price,
                             text=d.T(list(range(a, b + 1)))))
    return dict(essence=None, prerequisite=None, oncePrice=None, summary=summary,
                sections=[sec_levels(rows), prose])


def b_wuxiang(d):
    prose = _baijia_prose(d, list(range(1, 9)))
    d.skip(9)
    summary = d.B(10)
    rows = []
    for h, a, b in [(11, 12, 36), (37, 38, 44), (45, 46, 49), (50, 51, 54),
                    (55, 56, 75)]:
        t = d.B(h)
        m = re.match(r'^(入門|強化|掌握|精通|武中無相)\s*[：:]\s*([A-Z]+\+\d+)$', t)
        assert m, t
        rows.append(mk_level(level_from_price(m.group(2)), m.group(1), m.group(2),
                             text=d.T(list(range(a, b + 1)))))
    return dict(essence=None, prerequisite=None, oncePrice=None, summary=summary,
                sections=[sec_levels(rows), prose])


def b_jingang(d):
    prose = _baijia_prose(d, list(range(1, 9)))
    d.skip(9)
    summary = d.B(10)
    d.skip(11)  # 注：
    note_prose = sec_prose('注', d.T(list(range(12, 17))))
    rows = []
    for h, a, b in [(17, 18, 23), (24, 25, 31), (32, 33, 38), (39, 40, 50)]:
        t = d.B(h)
        m = re.match(r'^(入門|強化|掌握|精通)\s*[：:]\s*([A-Z]+\+\d+)$', t)
        assert m, t
        rows.append(mk_level(level_from_price(m.group(2)), m.group(1), m.group(2),
                             text=d.T(list(range(a, b + 1)))))
    return dict(essence=None, prerequisite=None, oncePrice=None, summary=summary,
                sections=[sec_levels(rows), note_prose, prose])


def b_shuangchong(d):
    d.skip(1)
    d.skip(2)  # 作者：趙離
    prereq = d.B(3, '前提')
    summary = d.B(4)
    rows = []
    for h, a, b in [(5, 6, 9), (10, 11, 16), (17, 18, 23), (24, 25, 30),
                    (31, 32, 36)]:
        t = d.B(h)
        m = re.match(r'^([DCBAS])\s*級\s*[：:]\s*(.+)$', t)
        assert m, t
        label = re.split(r'[：:]', t)[0].strip()
        rows.append(mk_level(m.group(1), label, m.group(2).strip(),
                             text=d.T(list(range(a, b + 1)))))
    return dict(essence=None, prerequisite=prereq, oncePrice=None, summary=summary,
                sections=[sec_levels(rows)])


BUILDERS = {
    'jiyi_海軍六式': b_haijun,
    'jiyi_無敵風火輪': b_wudifeng,
    'jiyi_獅子吼': b_shizihou,
    'jiyi_獅子咆哮彈': b_shizipaoxiao,
    'jiyi_童虎流暴甲術': b_tonghu,
    'jiyi_箜篌曲': b_konghou,
    'jiyi_精神指令': b_jingshen,
    'jiyi_裝逼之影能力組': b_zhuangbi,
    'jiyi_詩詞歌賦': b_shici,
    'jiyi_鐵球迴轉': b_tieqiu,
    'jiyi_雪乃流奧義': b_xuenai,
    'jiyi_風行天下': b_fengxing,
    'jiyi_飛龍探雲手': b_feilong,
    'jiyi_乙太棉身（護身勁）': b_yitai,
    'jiyi_光電腿（身法）': b_guangdian,
    'jiyi_核融拳': b_herong,
    'jiyi_無相訣（心法）': b_wuxiang,
    'jiyi_金剛壓元功': b_jingang,
    'jiyi_雙重禁咒曲': b_shuangchong,
}


def build(id_, name, rel):
    d = Doc(id_, name, rel)
    data = {'schema': 'uhtrpg-resource/1', 'id': id_, 'type': '技藝', 'name': name,
            'source': SRC + rel, 'essence': None, 'prerequisite': None, 'oncePrice': None,
            'summary': '', 'sections': [], 'notes': []}
    extra = BUILDERS[id_](d)
    data.update(extra)
    return data, d


# ---------------------------------------------------------------- checks

FORBIDDEN = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG')
SKIP_KEYS = {'schema', 'id', 'type', 'source', 'name', 'notes', 'ref', 'kind',
             'relation', 'title', 'essence', 'level', 'rank', 'label', 'pool', 'oncePrice',
             'group_by'}


def walk_strings(v, path='$'):
    if isinstance(v, dict):
        for k, x in v.items():
            yield from walk_strings(x, path + '.' + k)
    elif isinstance(v, list):
        for i, x in enumerate(v):
            yield from walk_strings(x, f'{path}[{i}]')
    elif isinstance(v, str):
        yield path, v


def regex_hits(data):
    hits = []
    refs = []
    for path, s in walk_strings(data):
        m = FORBIDDEN.search(s)
        if m:
            hits.append((path, m.group(0), s[:80]))
        if path.endswith('.ref'):
            refs.append(path)
    return hits, refs


def norm(s):
    return re.sub(r'\s+', '', s)


def substring_check(data, stripes):
    hay = [norm(flat(t)) for t in stripes]
    bad = []
    for path, text in walk_strings(data):
        key = path.split('.')[-1].split('[')[0]
        if key in SKIP_KEYS:
            continue
        for para in text.split('\n\n'):
            np = norm(para)
            if len(np) >= 4 and not any(np in h for h in hay):
                bad.append((path, para[:100]))
    return bad


def mdv2_check(rel, blocks):
    path = os.path.join(ROOT, 'md-v2', '資源', '技藝', rel + '.md')
    if not os.path.exists(path):
        return {'exists': False, 'missing': []}
    md = io.open(path, encoding='utf-8').read()
    md_norm = norm(md)
    missing, missing_lenient = [], []
    for n, _o, raw in blocks:
        t = flat(raw)
        cands = [t]
        m = re.match(r'^([^\s：:]{1,40})[：:]\s*(.*)$', t)
        if m:
            cands.append(m.group(2))
        if any(c and norm(c) in md_norm for c in cands):
            continue
        ok = False
        for c in cands:
            if c and norm(c).replace('：', '').replace(':', '') in norm(md).replace('：', '').replace(':', ''):
                ok = True
                break
        if ok:
            missing_lenient.append(n)
        else:
            missing.append(n)
    return {'exists': True, 'missing': missing, 'missing_format': missing_lenient}


def dump(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


def main():
    stats = {}
    for id_, name, rel in FILES:
        data, d = build(id_, name, rel)
        dump(os.path.join(OUT_DIR, id_ + '.json'), data)
        all_blocks = {n for n, _o, _t in d.blocks}
        missing = sorted(all_blocks - d.used)
        stray_all = {(a, sub) for a, sub, _o, _t in d.strays}
        stray_missing = sorted(stray_all - d.stray_used)
        hits, refs = regex_hits(data)
        bad = substring_check(data, [t for _n, _o, t in d.blocks] + [s[3] for s in d.strays])
        traits = Counter()
        features = Counter()
        n_levels = n_features = n_skills = n_prose = n_attach = 0
        for s in data['sections']:
            if s['kind'] == 'levels':
                n_levels += len(s['rows'])
                for r in s['rows']:
                    for t in r['traits']:
                        traits[(r['level'], t['name'], t['rank'])] += 1
            elif s['kind'] == 'features':
                n_features += len(s['items'])
                for f in s['items']:
                    features[(f['level'], f['name'], f['rank'])] += 1
            elif s['kind'] == 'skills':
                n_skills += len(s['items'])
            elif s['kind'] == 'prose':
                n_prose += 1
            elif s['kind'] == 'attachments':
                n_attach += len(s['items'])
        mdv2 = mdv2_check(rel, d.blocks)
        stats[id_] = {
            'rel': rel, 'blocks': len(d.blocks), 'strays': len(d.strays),
            'summary_chars': len(data['summary']),
            'levels': n_levels, 'features': n_features, 'skills': n_skills,
            'prose': n_prose, 'attachments': n_attach,
            'missing_blocks': missing, 'missing_strays': stray_missing,
            'regex_hits': hits, 'refs': refs,
            'only_traits': [list(k) + [v] for k, v in (traits - features).items()],
            'only_features': [list(k) + [v] for k, v in (features - traits).items()],
            'substring_bad': bad, 'mdv2_missing': mdv2['missing'],
            'mdv2_missing_format': mdv2.get('missing_format', []),
            'mdv2_exists': mdv2['exists'],
            'oncePrice': data['oncePrice'], 'essence': data['essence'],
            'prerequisite': data['prerequisite'],
        }
        print(id_, 'L', n_levels, 'F', n_features, 'S', n_skills, 'P', n_prose, 'A', n_attach,
              'blocks', len(d.blocks), 'missing', missing, 'stray_missing', stray_missing,
              'orphan', len(traits - features) + len(features - traits),
              'regex', len(hits), 'refs', len(refs), 'subbad', len(bad),
              'mdmiss', len(mdv2['missing']))
    out = os.path.join(os.environ.get('TEMP', ROOT), '_JIYI_J9_stats.json')
    with io.open(out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print('stats', out)


if __name__ == '__main__':
    main()
