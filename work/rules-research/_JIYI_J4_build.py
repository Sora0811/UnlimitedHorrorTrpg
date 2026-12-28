# -*- coding: utf-8 -*-
"""技藝批次 J4（16 檔）→ data/jiyi/*.json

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
    ('jiyi_一字電劍', '一字電劍', '劍法_刀法/一字電劍'),
    ('jiyi_三劍三刀', '三劍三刀', '劍法_刀法/三劍三刀'),
    ('jiyi_仙劍術', '仙劍術', '劍法_刀法/仙劍術'),
    ('jiyi_兇星計都', '兇星計都', '劍法_刀法/兇星計都'),
    ('jiyi_六翼刀法', '六翼刀法', '劍法_刀法/六翼刀法'),
    ('jiyi_劍道十三章', '劍道十三章', '劍法_刀法/劍道十三章'),
    ('jiyi_古之六劍', '古之六劍', '劍法_刀法/古之六劍'),
    ('jiyi_唐門絕技-金蛇捕影', '唐門絕技-金蛇捕影', '劍法_刀法/唐門絕技-金蛇捕影'),
    ('jiyi_墨子劍法', '墨子劍法', '劍法_刀法/墨子劍法'),
    ('jiyi_太刀七雷斬', '太刀七雷斬', '劍法_刀法/太刀七雷斬'),
    ('jiyi_太玄鑲華劍譜', '太玄鑲華劍譜', '劍法_刀法/太玄鑲華劍譜'),
    ('jiyi_心煉劍印術', '心煉劍印術', '劍法_刀法/心煉劍印術'),
    ('jiyi_末日劍法', '末日劍法', '劍法_刀法/末日劍法'),
    ('jiyi_氣魔劍', '氣魔劍', '劍法_刀法/氣魔劍'),
    ('jiyi_泰坦八法', '泰坦八法', '劍法_刀法/泰坦八法'),
    ('jiyi_無名劍法', '無名劍法', '劍法_刀法/無名劍法'),
]

SKILL_KEYS = ('name', 'level', 'price', 'branch', 'action', 'cost', 'dc', 'range',
              'area', 'target', 'duration', 'text', 'effect', 'note', 'prerequisite', 'produces')

FW_LEVEL = {'Ｄ': 'D', 'Ｃ': 'C', 'Ｂ': 'B', 'Ａ': 'A', 'Ｓ': 'S'}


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


def mk_level(level, label, price, traits=None, pool=None, trees=None, special=None, text=None):
    return {
        'level': level, 'label': label, 'price': price, 'pool': pool,
        'trees': trees or [], 'traits': traits or [], 'special': special, 'text': text,
    }


def sec(kind, title, **payload):
    s = {'kind': kind, 'title': title}
    s.update(payload)
    return s


def sec_skills(title, items, **kw):
    return sec('skills', title, items=items, **kw)


def sec_prose(title, text):
    return sec('prose', title, text=text)


class Doc:
    def __init__(self, id_, name, rel):
        self.id = id_
        self.name = name
        self.rel = rel
        self.blocks = R.parse_blocks(SRC + rel)
        self.strays = R.parse_strays(SRC + rel)
        self.bm = {n: t for n, _o, t in self.blocks}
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

    def strays_after(self, anchor):
        out = []
        for sub, t in self.stray_map.get(anchor, []):
            self.stray_used.add((anchor, sub))
            out.append(flat(t))
        return out

    def TS(self, nums):
        """blocks（可與 strays 交錯）→ 段落。"""
        parts = []
        for n in nums:
            t = self.B(n)
            if t:
                parts.append(t)
            parts.extend(self.strays_after(n))
        return '\n\n'.join(parts)


# ---------------------------------------------------------------- builders

def b_yizidianjian(d):
    d.skip(1)
    d.skip(2)
    summary = d.T([3, 4, 5])
    prereq = d.B(7, '前提')
    sk = mk_skill(d.name, price=d.B(6, '價格'), prerequisite=prereq,
                  text=d.T([8, 9, 10]), effect=d.T([11, 12, 13, 14, 15]))
    return dict(prerequisite=prereq, oncePrice=sk['price'], summary=summary,
                sections=[sec_skills('技能', [sk])])


def b_sanjiansandao(d):
    d.skip(1)
    summary = d.T([2, 3])
    headers = []
    for n in range(4, 60):
        m = re.match(r'^(.*?)\s+([DCBAS]\+\d+)\s*（招式）$', flat(d.bm[n]))
        if m:
            headers.append((n, m.group(1), m.group(2)))
    skills = []
    for i, (hn, nm, price) in enumerate(headers):
        end = headers[i + 1][0] if i + 1 < len(headers) else 60
        cost = action = None
        texts, effects = [], []
        cur = None
        for n in range(hn + 1, end):
            t = d.B(n)
            m = re.match(r'^(消耗|動作|效果)\s*[：:]\s*(.*)$', t)
            if m:
                lab, val = m.group(1), m.group(2).strip()
                if lab == '消耗':
                    cost = val
                    cur = None
                elif lab == '動作':
                    action = val
                    cur = None
                else:
                    effects.append(val)
                    cur = 'effect'
                continue
            (effects if cur == 'effect' else texts).append(t)
        d.skip(hn)
        skills.append(mk_skill(nm, level=price[0], price=price, action=action, cost=cost,
                               text='\n\n'.join(x for x in texts if x) or None,
                               effect='\n\n'.join(x for x in effects if x) or None))
    return dict(prerequisite=None, oncePrice=None, summary=summary,
                sections=[sec_skills('技能', skills)])


def b_xianjianshu(d):
    d.skip(1)
    essence = d.B(2, '本質')
    summary = d.B(3, '描述')
    prereq = d.B(4, '前提')
    sections = []
    skills = []
    headers = [6, 12, 18, 24]
    for i, hn in enumerate(headers):
        end = headers[i + 1] if i + 1 < len(headers) else 31
        name = d.B(hn)
        price = action = None
        texts, effects = [], []
        cur = None
        for n in range(hn + 1, end):
            t = d.B(n)
            m = re.match(r'^(價格|動作|描述|效果)\s*[：:]\s*(.*)$', t)
            if m:
                lab, val = m.group(1), m.group(2).strip()
                if lab == '價格':
                    price = val
                    cur = None
                elif lab == '動作':
                    action = val
                    cur = None
                elif lab == '描述':
                    texts.append(val)
                    cur = None
                else:
                    effects.append(val)
                    cur = 'effect'
                continue
            (effects if cur == 'effect' else texts).append(t)
        skills.append(mk_skill(name, level=price[0] if price else None, price=price,
                               action=action,
                               text='\n\n'.join(x for x in texts if x) or None,
                               effect='\n\n'.join(x for x in effects if x) or None))
    sections.append(sec_skills('技能', skills))
    sections.append(sec_prose('特殊', d.B(5, '特殊')))
    return dict(essence=essence, prerequisite=prereq, oncePrice=None, summary=summary,
                sections=sections)


def b_xiongxingjidu(d):
    d.skip(1)
    title = d.B(1)
    m = re.search(r'([DCBAS]+\+\d+)', title)
    once_price = m.group(1) if m else None
    summary = d.T([2, 3, 4, 5])
    prereq = d.B(12, '前提')
    d.skip(10)
    upgrade = d.T([6, 7, 8, 9], strip='升級')
    sword = d.T([11, 13, 14, 15, 16, 17, 18])
    headers = []
    for n in range(19, 57):
        t = flat(d.bm[n])
        if re.match(r'^[^，。]{2,12}――[^，。]{2,12}：$', t):
            headers.append((n, t.rstrip('：').strip()))
    price_by_level = {'D': 'D+500', 'C': 'C+1000', 'B': 'B+2000', 'A': 'A+4000', 'S': 'S+8000'}
    if len(headers) != 16:
        raise ValueError('xiongxing headers %d: %r' % (len(headers), headers))
    skills = []
    for i, (hn, nm) in enumerate(headers):
        if i < 6:
            lv = 'D'
        elif i < 9:
            lv = 'C'
        elif i < 14:
            lv = 'B'
        elif i == 14:
            lv = 'A'
        else:
            lv = 'S'
        end = headers[i + 1][0] if i + 1 < len(headers) else 57
        d.skip(hn)
        texts, effects = [], []
        for n in range(hn + 1, end):
            t = d.B(n)
            if t.startswith('進化：') or t.startswith('進化:'):
                effects.append(t)
            elif effects:
                effects.append(t)
            else:
                texts.append(t)
        skills.append(mk_skill(nm, level=lv, price=price_by_level[lv],
                               text='\n\n'.join(texts) or None,
                               effect='\n\n'.join(effects) or None))
    sections = [
        sec_prose('升級', upgrade),
        sec_prose('兇星劍訣', sword),
        sec_skills('兇星劍訣', skills),
    ]
    return dict(prerequisite=prereq, oncePrice=once_price, summary=summary, sections=sections)


def b_liuyidaofa(d):
    d.skip(1)
    summary = d.B(2)
    rows = []
    for hn in [3, 6, 9, 12]:
        t = d.B(hn)
        m = re.match(r'^([DCBAS])\s*級\s*[：:]\s*（\s*([^（）]+?)\s*）$', t)
        label = re.split(r'[：:]', t)[0].strip()
        rows.append(mk_level(m.group(1), label, m.group(2), text=d.T([hn + 1, hn + 2])))
    return dict(prerequisite=None, oncePrice=None, summary=summary,
                sections=[sec('levels', '主體等級', rows=rows)])


def b_jiandaoshisanzhang(d):
    d.skip(1)
    summary = d.B(2)
    table = d.T([3, 4, 5, 6, 7, 8, 9])
    chapter_heads = []
    for n in range(10, 60):
        t = flat(d.bm[n])
        m = re.match(r'^(第一二章|第三四章|第五六章|第七八章|第九十章|最後三章)(?:\s+(.+))?$', t)
        if m:
            chapter_heads.append((n, m.group(1), m.group(2)))
    levels = {'第一二章': 'D', '第三四章': 'C', '第五六章': 'B',
              '第七八章': 'A', '第九十章': 'AA', '最後三章': 'SSS'}
    first_price = re.search(r'([DCBAS]+\+\d+)', d.B(1)).group(1)
    chapters = []
    for i, (hn, label, price) in enumerate(chapter_heads):
        if label == '第一二章' and not price:
            price = first_price
        end = chapter_heads[i + 1][0] if i + 1 < len(chapter_heads) else 60
        # skill headers in this chapter
        skill_heads = []
        for n in range(hn + 1, end):
            if flat(d.bm[n]).startswith('劍・'):
                skill_heads.append(n)
        chapters.append((hn, label, levels[label], price, end, skill_heads))
    skills = []
    for hn, label, lv, price, end, skill_heads in chapters:
        d.skip(hn)
        for j, sh in enumerate(skill_heads):
            send = skill_heads[j + 1] if j + 1 < len(skill_heads) else end
            nm = d.B(sh)
            text = d.TS(list(range(sh + 1, send)))
            skills.append(mk_skill(nm, level=lv, price=price, branch=label, text=text))
    sections = [sec_skills('技能', skills, group_by='level'), sec_prose('天道劍勢 花間遊', table)]
    return dict(prerequisite=None, oncePrice=None, summary=summary, sections=sections)


def _units_split_headers(d, start, end, sub_headers):
    """把 blocks 內每行當一 unit，並把行尾的招式小標切出來。"""
    units = []
    for n in range(start, end + 1):
        d.used.add(n)
        for line in d.bm[n].split('\n'):
            t = line.strip()
            if not t:
                continue
            hit = None
            for h in sub_headers:
                if t == h:
                    hit = ('exact', h, None)
                    break
                if t.endswith(h) and t[:-len(h)].strip():
                    hit = ('end', h, t[:-len(h)].strip())
                    break
            if hit is None:
                units.append((n, t))
            elif hit[0] == 'exact':
                units.append((n, h))
            else:
                units.append((n, hit[2]))
                units.append((n, h))
    return units


def b_guzhiliujian(d):
    d.skip(1)
    essence = d.B(2, '本質')
    summary = d.B(3)
    sub_headers = ['返古', '警醒', '夏夢', '夏之風暴', '心之壁壘', '暗之戀']
    main_headers = [flat(d.bm[n]) for n in [4, 7, 24, 39, 47]]
    header_names = set(main_headers) | set(sub_headers)
    units = _units_split_headers(d, 4, 48, sub_headers)
    skills = []
    cur = None
    for _n, t in units:
        if t in header_names:
            cur = mk_skill(t)
            skills.append(cur)
            continue
        if cur is None:
            continue
        m = re.match(r'^(價格|花費)\s*[：:]?\s*(.+)$', t)
        if m:
            cur['price'] = m.group(2).strip()
            pm = re.match(r'^([DCBAS])\+', cur['price'])
            if pm:
                cur['level'] = pm.group(1)
            continue
        m = re.match(r'^前提\s*[：:]\s*(.*)$', t)
        if m:
            cur['prerequisite'] = m.group(1).strip()
            continue
        m = re.match(r'^描述\s*[：:]\s*(.*)$', t)
        if m:
            cur['text'] = m.group(1).strip()
            continue
        cur['effect'] = (cur['effect'] + '\n\n' + t) if cur['effect'] else t
    return dict(essence=essence, prerequisite=None, oncePrice=None, summary=summary,
                sections=[sec_skills('六劍', skills)])


def b_tangmen_jinshe(d):
    d.skip(1)
    essence = d.B(2, '本質')
    summary = d.B(3)
    att = {'name': d.B(4), 'relation': d.B(7, '分類'), 'text': d.T(list(range(5, 18)))}
    header_blocks = [18, 19, 21, 22, 23, 25, 26]
    header_names = set()
    for n in header_blocks:
        for line in d.bm[n].split('\n'):
            if line.strip():
                header_names.add(line.strip())
                break
    units = _units_split_headers(d, 18, 28, [])
    skills = []
    cur = None
    for _n, t in units:
        if t in header_names and (cur is None or t != cur['name']):
            # 招式名只出現在該段首行
            cur = mk_skill(t)
            skills.append(cur)
            continue
        if cur is None:
            continue
        m = re.match(r'^價格\s*[：:]\s*(.+)$', t)
        if m:
            cur['price'] = m.group(1).strip()
            cur['level'] = cur['price'][0] if re.match(r'^[DCBAS]\+', cur['price']) else None
            continue
        m = re.match(r'^描述\s*[：:]\s*(.*)$', t)
        if m:
            cur['text'] = m.group(1).strip()
            continue
        cur['effect'] = (cur['effect'] + '\n\n' + t) if cur['effect'] else t
    return dict(essence=essence, prerequisite=None, oncePrice=None, summary=summary,
                sections=[
                    sec_skills('技能', skills),
                    sec('attachments', '金蛇刺', items=[att]),
                ])


def b_mozijianfa(d):
    d.skip(1)
    title = d.B(1)
    once_price = re.search(r'([DCBAS]+\+\d+)', title).group(1)
    summary = d.T(list(range(2, 12)))
    headers = []
    for n in range(12, 28):
        t = flat(d.bm[n])
        if re.match(r'^【.+】$', t):
            headers.append((n, t))
    skills = []
    for i, (hn, nm) in enumerate(headers):
        end = headers[i + 1][0] if i + 1 < len(headers) else 28
        d.skip(hn)
        cost = None
        texts = []
        for n in range(hn + 1, end):
            t = d.B(n)
            m = re.match(r'^消耗\s*[：:]\s*(.*)$', t)
            if m:
                cost = m.group(1).strip()
                continue
            texts.append(t)
        skills.append(mk_skill(nm, cost=cost, text='\n\n'.join(texts)))
    return dict(prerequisite=None, oncePrice=once_price, summary=summary,
                sections=[sec_skills('技能', skills)])


def b_taidaoqileizhan(d):
    d.skip(1)
    title = d.B(1)
    once_price = re.search(r'([ＢＣＡＤＳ]＋[０-９0-9]+)', title).group(1)
    summary = d.B(2)
    learn = d.T([4, 5, 6, 7, 8])
    headers = []
    for n in range(9, 36):
        t = flat(d.bm[n])
        m = re.match(r'^(.+?)\s+([０-９0-9]+ＸＰ)$', t)
        if m:
            headers.append((n, m.group(1), m.group(2)))
    skills = []
    for i, (hn, nm, price) in enumerate(headers):
        end = headers[i + 1][0] if i + 1 < len(headers) else 36
        d.skip(hn)
        effects = [d.B(n) for n in range(hn + 1, end)]
        skills.append(mk_skill(nm, price=price, effect='\n\n'.join(effects)))
    sections = [
        sec_skills('技能', skills),
        sec_prose(d.B(3), learn),
    ]
    return dict(prerequisite=None, oncePrice=once_price, summary=summary, sections=sections)


def b_taixuanxianghua(d):
    d.skip(1)
    summary = d.B(2)
    prereq = d.B(3, '要求')
    once_price = re.search(r'(CC\+\d+)', d.B(11)).group(1)
    skills = []
    header_nums = [18, 23, 28, 33, 38, 45, 50]
    for i, hn in enumerate(header_nums):
        end = header_nums[i + 1] if i + 1 < len(header_nums) else 55
        nm = d.B(hn).rstrip('：:').strip()
        cost = None
        texts, effects = [], []
        for n in range(hn + 1, end):
            t = d.B(n)
            m = re.match(r'^花費\s*[：:]\s*(.*)$', t)
            if m:
                cost = m.group(1).strip()
                continue
            m = re.match(r'^說明\s*[：:]\s*(.*)$', t)
            if m:
                effects.append(m.group(1).strip())
                continue
            m = re.match(r'^(升級|特殊|增幅|太玄劍網)\s*[：:]', t)
            if m:
                effects.append(t)
                continue
            texts.append(t)
        skills.append(mk_skill(nm, level='D', price='D+600', cost=cost,
                               text='\n\n'.join(texts) or None,
                               effect='\n\n'.join(effects) or None))
    sections = [
        sec_skills('技能', skills),
        sec_prose('特性', d.B(4, '特性')),
        sec_prose('技能', d.B(5, '技能')),
        sec_prose('特殊', d.T([7, 8, 9])),
        sec_prose('太玄鑲華劍法技能樹', d.T([11, 12])),
        sec_prose('太玄', d.T([14, 15, 16, 17])),
    ]
    for n in [6, 10, 13]:
        d.skip(n)
    return dict(prerequisite=prereq, oncePrice=once_price, summary=summary, sections=sections)


def b_xinlianjianyin(d):
    d.skip(1)
    summary = d.T([2, 3, 4])
    price = re.search(r'([DCBAS]+\+\d+)', d.B(4)).group(1)
    cfg = [
        (5, None, [6, 7], [], True),
        (8, [9], [10, 11], [12, 13], False),
        (14, [15], [16, 17], [18, 19], False),
        (20, [21], [22], [23, 24], False),
        (25, [26], [27, 28], [29, 30], False),
        (31, [32], [33], [34, 35], False),
        (36, [37], [38], [39], False),
        (40, [41], [42], [43, 44], False),
        (45, [46], [47], [48, 49], False),
    ]
    skills = []
    for hn, prereq_nums, text_nums, effect_nums, with_strays in cfg:
        nm = d.B(hn)
        prereq = d.T(prereq_nums) if prereq_nums else None
        if with_strays:
            text = d.TS(text_nums)
        else:
            text = d.T(text_nums)
        effect = d.T(effect_nums) if effect_nums else None
        skills.append(mk_skill(nm, level='C', price=price, prerequisite=prereq,
                               text=text or None, effect=effect or None))
    for n in range(1, 50):
        d.used.add(n)
    return dict(prerequisite=None, oncePrice=None, summary=summary,
                sections=[sec_skills('心煉劍印術', skills)])


def b_morijianfa(d):
    d.skip(1)
    once_price = re.search(r'([ＤＣＢＡＳ]＋[０-９0-9]+)', d.B(1)).group(1)
    summary = d.T([2, 3])
    uses = '\n\n'.join(d.B(n, '使用') for n in [4, 5, 6])
    return dict(prerequisite=None, oncePrice=once_price, summary=summary,
                sections=[sec_prose('使用', uses)])


def b_qimojian(d):
    d.skip(1)
    summary = d.B(2)
    skills = []
    for n in range(3, 9):
        t = d.B(n)
        m = re.match(r'^形態\s*[：:]\s*(\S+)\s+([DCBAS]\+\d+)\s+(.*)$', t)
        if not m:
            raise ValueError('qimojian line: ' + t[:80])
        skills.append(mk_skill(m.group(1), level=m.group(2)[0], price=m.group(2),
                               text=m.group(3).strip()))
    return dict(prerequisite=None, oncePrice=None, summary=summary,
                sections=[sec_skills('氣魔劍', skills)])


def b_taitanbafa(d):
    d.skip(1)
    once_price = re.search(r'([ＢＣＡＤＳ]＋[０-９0-9]+)', d.B(1)).group(1)
    summary = d.T(list(range(2, 10)))
    learn = d.T([11, 12])
    d.skip(10)
    headers = []
    for n in range(13, 126):
        t = flat(d.bm[n])
        m = re.match(r'^(泰坦八法・.+?)\s+([ＢＣＡＤＳ]＋[０-９0-9]+)$', t)
        if m:
            headers.append((n, m.group(1), m.group(2)))
    if len(headers) != 8:
        raise ValueError('taitan headers %d' % len(headers))
    skills = []
    for i, (hn, nm, price) in enumerate(headers):
        end = headers[i + 1][0] if i + 1 < len(headers) else 126
        d.skip(hn)
        flavor = d.B(hn + 1)
        effects = [d.B(n) for n in range(hn + 2, end)]
        skills.append(mk_skill(nm, level=FW_LEVEL.get(price[0]), price=price,
                               text=flavor, effect='\n\n'.join(effects)))
    sections = [
        sec_skills('泰坦八法', skills),
        sec_prose('招式・學習', learn),
    ]
    return dict(prerequisite=None, oncePrice=once_price, summary=summary, sections=sections)


def b_wumingjianfa(d):
    d.skip(1)
    t = d.B(1)
    m = re.match(r'^(無名劍法)\s*[：:]\s*([A-Z]+\+\d+)\s*[，,]\s*(.*)$', t)
    if not m:
        raise ValueError('wuming: ' + t[:80])
    sk = mk_skill(m.group(1), price=m.group(2), action=m.group(3).strip(), text=d.B(2))
    return dict(prerequisite=None, oncePrice=m.group(2), summary='',
                sections=[sec_skills('技能', [sk])])


BUILDERS = {
    'jiyi_一字電劍': b_yizidianjian,
    'jiyi_三劍三刀': b_sanjiansandao,
    'jiyi_仙劍術': b_xianjianshu,
    'jiyi_兇星計都': b_xiongxingjidu,
    'jiyi_六翼刀法': b_liuyidaofa,
    'jiyi_劍道十三章': b_jiandaoshisanzhang,
    'jiyi_古之六劍': b_guzhiliujian,
    'jiyi_唐門絕技-金蛇捕影': b_tangmen_jinshe,
    'jiyi_墨子劍法': b_mozijianfa,
    'jiyi_太刀七雷斬': b_taidaoqileizhan,
    'jiyi_太玄鑲華劍譜': b_taixuanxianghua,
    'jiyi_心煉劍印術': b_xinlianjianyin,
    'jiyi_末日劍法': b_morijianfa,
    'jiyi_氣魔劍': b_qimojian,
    'jiyi_泰坦八法': b_taitanbafa,
    'jiyi_無名劍法': b_wumingjianfa,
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
    md_np = norm(md).replace('：', '').replace(':', '')
    missing, missing_lenient = [], []
    for n, _o, raw in blocks:
        t = flat(raw)
        cands = [t]
        m = re.match(r'^([^\s：:]{1,40})[：:]\s*(.*)$', t)
        if m:
            cands.append(m.group(2))
        if any(c and norm(c) in md_norm for c in cands):
            continue
        # 寬鬆比對：忽略欄位冒號（md-v2 會把「價格：」獨立成行或改為標題）
        cands2 = list(cands) + [t.rstrip('：:'), t.rstrip('：:') + '：']
        ok = False
        for c in cands2:
            if c and norm(c).replace('：', '').replace(':', '') in md_np:
                ok = True
                break
            if c:
                m2 = re.match(r'^([^\s：:]{1,40})[：:]?\s*(.*)$', c)
                if m2 and norm(m2.group(2)).replace('：', '').replace(':', '') in md_np:
                    ok = True
                    break
        if not ok:
            # 標題與價格被 md-v2 拆成兩行（如「兇星劍 計都」/「價格：C+3000」）
            for tok in re.split(r'\s+', t):
                if len(norm(tok)) >= 4 and norm(tok).replace('：', '').replace(':', '') in md_np:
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
    out = os.path.join(os.environ.get('TEMP', ROOT), '_JIYI_J4_stats.json')
    with io.open(out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print('stats', out)


if __name__ == '__main__':
    main()
