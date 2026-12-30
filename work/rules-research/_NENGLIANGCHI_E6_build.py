# -*- coding: utf-8 -*-
"""能量池 E6 批次建檔：Resource parse_blocks → data/nengliangchi/<id>.json

玩家文字一律取自原文 blocks（build.rule_digest.parse_blocks）或同一 block 內
之原文行；只去欄位前綴，原文段內換行合併單空格，段落之間 \n\n。
不摘要、不改字、不補原文沒有的規則。無 REG、不寫 ref、notes []。

E6 6 檔：
  魔力/法術列表/通用C級法術、通用D級法術、零級法術補充包、
  魔力/魔力概述、魔力/魔法力體質、龍氣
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


# ---------------------------------------------------------------------------
# 基本工具
# ---------------------------------------------------------------------------
def clean(t):
    """原文段內 CRLF 合併單空格（不改字）。"""
    return re.sub(r'[ \t]*[\r\n]+[ \t]*', ' ', t).strip()


def norm(t):
    """子串回查用：把原文所有換行/空白串視為單一空白。"""
    return re.sub(r'\s+', ' ', t).strip()


def split_label(text):
    m = re.match(r'^([^：:]+)[：:]\s*(.*)$', text)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    return None, text


def strip_label(text):
    return split_label(text)[1]


def join(parts):
    parts = [p for p in parts if p]
    return '\n\n'.join(parts) if parts else None


def infer_level(price):
    if not price:
        return None
    p = price.translate(FULLWIDTH).replace(' ', '').replace('\u3000', '')
    m = re.match(r'^(AA|BB|CC|DD|[DCBAS])\+', p.strip())
    return m.group(1) if m else None


class Page:
    def __init__(self, rel):
        self.rel = rel
        raw = R.parse_blocks(SRC + rel)
        self.raw = [t for _, _, t in raw]
        self.blocks = [clean(t) for t in self.raw]
        self.lines = []
        for t in self.raw:
            t = t.replace('\r\n', '\n').replace('\r', '\n')
            self.lines.append([ln.strip() for ln in t.split('\n') if ln.strip()])
        strays = R.parse_strays(SRC + rel)
        self.strays = [s for s in strays]
        self.stray_texts = [clean(s[-1]) for s in strays]
        self.extra_hay = []
        self.cover = {}

    def b(self, n):
        return self.blocks[n - 1]

    def l(self, n):
        return self.lines[n - 1]

    def mark(self, a, b, dest):
        nums = a if isinstance(a, (list, tuple)) else range(
            a, (b if b is not None else a) + 1)
        for n in nums:
            assert 1 <= n <= len(self.blocks), (self.rel, n)
            self.cover.setdefault(n, [])
            if dest not in self.cover[n]:
                self.cover[n].append(dest)

    def mark_stray(self, i, dest):
        key = 'stray%d' % (i + 1)
        self.cover.setdefault(key, [])
        if dest not in self.cover[key]:
            self.cover[key].append(dest)

    def assert_covered(self):
        missing = sorted(set(range(1, len(self.blocks) + 1)) - set(self.cover))
        assert not missing, (self.rel, 'uncovered blocks', missing)
        for i in range(len(self.stray_texts)):
            key = 'stray%d' % (i + 1)
            assert key in self.cover, (self.rel, 'uncovered stray', key)

    def coverage_rows(self):
        rows = [(n, self.cover[n]) for n in range(1, len(self.blocks) + 1)]
        for i in range(len(self.stray_texts)):
            key = 'stray%d' % (i + 1)
            rows.append((key, self.cover[key]))
        return rows


# ---------------------------------------------------------------------------
# 技能欄位
# ---------------------------------------------------------------------------
LABELS = {
    '關鍵字': 'keywords', '關鍵詞': 'keywords', '專業': 'profession',
    '威力值': 'power', '價格': 'price', '等級': 'level',
    '動作': 'action', '能耗': 'cost', '消耗': 'cost',
    '成分': 'components', '成份': 'components', '射程': 'range',
    '目標': 'target', '範圍': 'area', '影響區域': 'area',
    '持續': 'duration', '描述': 'text', '效果': 'effect',
    '增幅': 'effect', '升階': 'effect', '升級': 'effect', '研發': 'effect',
    '特殊': 'note', '注': 'note', '例': 'note', '例子': 'note',
    '本質': 'note',
}
STRUCT_WORDS = {'關鍵字', '關鍵詞', '專業', '威力值', '價格', '等級'}
# 原文中這些標籤是「附加句」，合併時保留原文前綴（含冒號與原空白）
PRESERVE_PREFIX = {'增幅', '升階', '升級', '研發', '特殊', '注', '例', '例子', '本質'}
LABEL_RE = re.compile(r'^([^：:]{1,12})[：:]\s*(.*)$')


def first_label(line):
    m = LABEL_RE.match(line.strip())
    if m and m.group(1).strip() in LABELS:
        return m.group(1).strip(), m.group(2).strip(), m
    return None


def detect_skill_names(pg, start=1):
    """技能名 block：首行非欄位、下一 block 首行是 關鍵字/專業/威力值/價格/等級。"""
    names = []
    for n in range(start, len(pg.blocks) + 1):
        first = pg.l(n)[0]
        if first_label(first):
            continue
        if n + 1 <= len(pg.blocks):
            lab = first_label(pg.l(n + 1)[0])
            if lab and lab[0] in STRUCT_WORDS:
                names.append((n, first))
    return names


def find_name(pg, name, lo, hi):
    for n in range(lo, hi + 1):
        if pg.l(n)[0] == name:
            return n
    raise AssertionError((pg.rel, 'skill not found', name, lo, hi))


def parse_skill(pg, name, start, end):
    """依原文行解析；回傳 groups（依原文順序）。"""
    groups = []
    cur = None
    for n in range(start, end + 1):
        lines = pg.l(n)
        if n == start:
            assert lines[0] == name, (pg.rel, name, lines[0])
            lines = lines[1:]
        buf = []
        for line in lines:
            lab = first_label(line)
            if lab:
                label, val, m = lab
                if buf and cur is not None:
                    cur['paras'].append(' '.join(buf))
                buf = []
                prefix = line[:m.start(2)] if label in PRESERVE_PREFIX else ''
                cur = {'label': label, 'field': LABELS[label],
                       'prefix': prefix, 'had_val': bool(val), 'paras': []}
                groups.append(cur)
                if val:
                    cur['paras'].append(val)
            else:
                buf.append(line)
        if buf:
            assert cur is not None, (pg.rel, name, 'text before first label', buf)
            # 這些未標籤段若是接在「持續」後，原文就是效果本文
            if cur['label'] == '持續':
                prefix = ''
                g = {'label': '效果', 'field': 'effect', 'prefix': prefix,
                     'had_val': True, 'paras': [' '.join(buf)]}
                # 已經有這個無前綴效果 group 就續接，否則新增
                same = [x for x in groups if x['field'] == 'effect'
                        and x['label'] == '效果' and not x['prefix']]
                if same:
                    same[-1]['paras'].append(' '.join(buf))
                else:
                    groups.append(g)
                cur = g
            else:
                cur['paras'].append(' '.join(buf))
    assert groups, (pg.rel, 'no labels', name)
    return groups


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
    return [gval(g) for g in groups if g['field'] == field and gval(g)]


def mk_skill(name, level=None, price=None, action=None, cost=None,
             range_=None, area=None, target=None, duration=None,
             text=None, effect=None, note=None,
             keywords=None, profession=None, power=None, components=None):
    it = {
        'name': name,
        'level': level,
        'price': price,
        'branch': None,
        'action': action,
        'cost': cost,
        'dc': None,
        'range': range_,
        'area': area,
        'target': target,
        'duration': duration,
        'text': text,
        'effect': effect,
        'note': note,
        'prerequisite': None,
        'produces': None,
    }
    for k, v in (('keywords', keywords), ('profession', profession),
                 ('power', power), ('components', components)):
        if v is not None:
            it[k] = v
    return it


def build_skill(pg, name, start, end):
    groups = parse_skill(pg, name, start, end)
    vals = {}
    for f in ('price', 'action', 'cost', 'range', 'area', 'target', 'duration',
              'keywords', 'profession', 'power', 'components', 'level'):
        got = gather(groups, f)
        assert len(got) <= 1, (pg.rel, name, f, got)
        vals[f] = got[0] if got else None
    text = join(gather(groups, 'text'))
    effect = join(gather(groups, 'effect'))
    note = join(gather(groups, 'note'))
    price = vals['price']
    level = vals['level'] if vals['level'] is not None else infer_level(price)
    return mk_skill(
        name=name, level=level, price=price,
        action=vals['action'], cost=vals['cost'], range_=vals['range'],
        area=vals['area'], target=vals['target'], duration=vals['duration'],
        text=text, effect=effect, note=note,
        keywords=vals['keywords'], profession=vals['profession'],
        power=vals['power'], components=vals['components'])


# ---------------------------------------------------------------------------
# sections / doc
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
# 通用魔法 C / D 級法術清單
# ---------------------------------------------------------------------------
def build_spell_list(pid, name, rel, expect):
    pg = Page(rel)
    assert not pg.strays, (rel, pg.strays)
    detected = detect_skill_names(pg)
    assert len(detected) == expect, (rel, len(detected), [x[1] for x in detected])
    starts = [n for n, _ in detected]
    items = []
    for i, (s, nm) in enumerate(detected):
        e = starts[i + 1] - 1 if i + 1 < len(starts) else len(pg.blocks)
        pg.mark(s, e, 'skill:' + nm)
        items.append(build_skill(pg, nm, s, e))
    data = doc(pid, name, rel, None, None, None, '',
               [skills_section(name, items)])
    return pg, data


def build_c():
    return build_spell_list('nengliangchi_通用C級法術', '通用C級法術',
                            '魔力/法術列表/通用C級法術', 55)


def build_d():
    return build_spell_list('nengliangchi_通用D級法術', '通用D級法術',
                            '魔力/法術列表/通用D級法術', 65)


# ---------------------------------------------------------------------------
# 零級法術補充包
# ---------------------------------------------------------------------------
ZERO_NAMES = ['偵測魔法', '偵測信仰', '偵測惡意', '偵測毒素', '偵測美食',
              '火花', '霜花', '法師之手', '法師之口', '法師之弓', '戲法',
              '小刀', '記憶', '健足']


def build_zero():
    pid, name, rel = ('nengliangchi_零級法術補充包', '零級法術補充包',
                      '魔力/法術列表/零級法術補充包')
    pg = Page(rel)
    assert not pg.strays, pg.strays
    assert pg.b(1) == '零級法術補充包', pg.b(1)
    pg.mark(1, 1, 'prose title')
    summary = join([pg.b(2), pg.b(3)])
    pg.mark(2, 3, 'summary')
    lab, price = split_label(pg.b(4))
    assert lab == '價格' and price == '300+3XP', pg.b(4)
    pg.mark(4, 4, 'oncePrice')
    rules = join([pg.b(n) for n in range(5, 13)])
    assert rules
    pg.mark(5, 12, 'prose:零級法術補充包')
    lab, heading = split_label(pg.b(13))
    assert lab == '零級通用法術' and not heading, pg.b(13)
    pg.mark(13, 13, 'skills title')

    starts = [find_name(pg, nm, 14, len(pg.blocks)) for nm in ZERO_NAMES]
    assert starts == sorted(starts), starts
    items = []
    for i, (nm, s) in enumerate(zip(ZERO_NAMES, starts)):
        e = starts[i + 1] - 1 if i + 1 < len(starts) else len(pg.blocks)
        pg.mark(s, e, 'skill:' + nm)
        items.append(build_skill(pg, nm, s, e))
    data = doc(pid, name, rel, None, None, price, summary, [
        prose_section('零級法術補充包', rules),
        skills_section('零級通用法術', items),
    ])
    return pg, data


# ---------------------------------------------------------------------------
# 魔力概述
# ---------------------------------------------------------------------------
def build_magic_overview():
    pid, name, rel = ('nengliangchi_魔力概述', '魔力概述', '魔力/魔力概述')
    pg = Page(rel)
    assert len(pg.blocks) == 9 and len(pg.strays) == 3, (
        len(pg.blocks), len(pg.strays))
    assert pg.b(1) == '魔力', pg.b(1)
    pg.mark(1, 1, 'section title')
    key_attr = pg.stray_texts[0] + ' ' + pg.stray_texts[1]
    pg.extra_hay.append(key_attr)
    summary = join([pg.b(2), key_attr])
    pg.mark(2, 2, 'summary')
    pg.mark_stray(0, 'summary')
    pg.mark_stray(1, 'summary')
    lab, value = split_label(pg.stray_texts[2])
    assert lab == '魔力的基礎用法' and not value, pg.stray_texts[2]
    pg.mark_stray(2, 'prose:魔力的基礎用法')
    base = pg.b(3)
    pg.mark(3, 3, 'prose:魔力的基礎用法')
    lab, fluctuations = split_label(pg.b(4))
    assert lab == '魔法能量波動包括' and fluctuations, pg.b(4)
    pg.mark(4, 4, 'prose:魔法能量波動包括')
    lab, _ = split_label(pg.b(5))
    assert lab == '魔力的恢復', pg.b(5)
    pg.mark(5, 5, 'prose title')
    recovery = join([pg.b(6), pg.b(7), pg.b(8)])
    pg.mark(6, 8, 'prose:魔力的恢復')
    optional = pg.b(9)
    pg.mark(9, 9, 'prose:可選規則')
    data = doc(pid, name, rel, None, None, None, summary, [
        prose_section('魔力的基礎用法', base),
        prose_section('魔法能量波動包括', fluctuations),
        prose_section('魔力的恢復', recovery),
        prose_section('可選規則', optional),
    ])
    return pg, data


# ---------------------------------------------------------------------------
# 魔法力體質
# ---------------------------------------------------------------------------
def build_magic_constitution():
    pid, name, rel = ('nengliangchi_魔法力體質', '魔法力體質', '魔力/魔法力體質')
    pg = Page(rel)
    assert len(pg.blocks) == 9 and not pg.strays
    assert pg.b(1) == '魔法力體質', pg.b(1)
    pg.mark(1, 1, 'prose title')
    lab, price = split_label(pg.b(2))
    assert lab == '價格' and price == 'D+500', pg.b(2)
    pg.mark(2, 2, 'oncePrice')
    intro = join([pg.b(3), pg.b(4)])
    pg.mark(3, 4, 'prose:介紹')
    reqs = join([pg.b(n) for n in range(5, 10)])
    pg.mark(5, 9, 'prose:法術等級要求')
    data = doc(pid, name, rel, None, None, price, '', [
        prose_section('介紹', intro),
        prose_section('法術等級要求', reqs),
    ])
    return pg, data


# ---------------------------------------------------------------------------
# 龍氣
# ---------------------------------------------------------------------------
def build_dragon_qi():
    pid, name, rel = 'nengliangchi_龍氣', '龍氣', '龍氣'
    pg = Page(rel)
    assert len(pg.blocks) == 16 and not pg.strays
    assert pg.b(1).rstrip('：:') == '龍氣', pg.b(1)
    pg.mark(1, 1, 'prose title')
    summary = pg.b(2)
    pg.mark(2, 2, 'summary')
    pool = join([pg.b(3), pg.b(4)])
    pg.mark(3, 4, 'prose:龍氣池')
    lab, value = split_label(pg.b(5))
    assert lab == '龍氣的基礎用法' and value, pg.b(5)
    pg.mark(5, 5, 'prose:龍氣的基礎用法')
    traits = join([pg.b(n) for n in range(6, 14)])
    pg.mark(6, 13, 'prose:龍氣的特性')
    lab, _ = split_label(pg.b(14))
    assert lab == '龍氣的恢復', pg.b(14)
    pg.mark(14, 14, 'prose title')
    recovery = join([pg.b(15), pg.b(16)])
    pg.mark(15, 16, 'prose:龍氣的恢復')
    data = doc(pid, name, rel, None, None, None, summary, [
        prose_section('龍氣池', pool),
        prose_section('龍氣的基礎用法', value),
        prose_section('龍氣的特性', traits),
        prose_section('龍氣的恢復', recovery),
    ])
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
META_FIELDS = ('price', 'action', 'cost', 'dc', 'range', 'area', 'target',
               'duration', 'keywords', 'profession', 'power', 'components')


def audit(data, pg):
    pg.assert_covered()
    hay = [norm(x) for x in pg.blocks] + [norm(x) for x in pg.stray_texts]
    hay += [norm(x) for x in pg.extra_hay]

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
            np = norm(part)
            assert np and any(np in blk for blk in hay), (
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
    assert data['notes'] == []
    blob = json.dumps(data, ensure_ascii=False)
    assert not BAD_RE_FULL.search(blob), ('regex hit in json', data['id'],
                                          BAD_RE_FULL.search(blob).group(0))
    assert '"ref"' not in blob, (data['id'], 'has ref')

    for s in data['sections']:
        if s['kind'] != 'skills':
            continue
        items = s['items']
        for it in items:
            if it.get('price'):
                p = it['price'].translate(FULLWIDTH).replace(' ', '')
                assert re.fullmatch(r'[DCBAS]{1,2}\+\d+', p), it
                assert it['level'] == infer_level(it['price']), it
            for f in META_FIELDS:
                v = it.get(f)
                if v:
                    assert norm(v) in ' '.join(hay), (
                        data['id'], 'meta not in source', it['name'], f, v)
        for a, b in zip(items, items[1:]):
            # 「誤吃下一技能標題」：下一技能的標題行不得成為上一技能任一欄的整段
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
    # 逐 skill 的 text/effect/note 不得含任何其他 skill 名作為單獨段落
    allnames = set()
    for s in data['sections']:
        if s['kind'] == 'skills':
            allnames |= {it['name'] for it in s['items']}
    for s in data['sections']:
        if s['kind'] != 'skills':
            continue
        for it in s['items']:
            for f in ('text', 'effect', 'note'):
                paras = [p.strip() for p in (it.get(f) or '').split('\n\n')]
                for nm in allnames - {it['name']}:
                    if nm in paras:
                        raise AssertionError(
                            (data['id'], 'skill name eaten as paragraph',
                             it['name'], f, nm))


def stats_of(data):
    c = {'skills': 0, 'prose': 0}
    for s in data['sections']:
        if s['kind'] == 'skills':
            c['skills'] += len(s['items'])
        elif s['kind'] == 'prose':
            c['prose'] += 1
    return c


def dump_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


BUILDERS = [
    ('nengliangchi_通用C級法術', build_c),
    ('nengliangchi_通用D級法術', build_d),
    ('nengliangchi_零級法術補充包', build_zero),
    ('nengliangchi_魔力概述', build_magic_overview),
    ('nengliangchi_魔法力體質', build_magic_constitution),
    ('nengliangchi_龍氣', build_dragon_qi),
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
            'skills': st['skills'], 'prose': st['prose'],
            'sections': len(data['sections']),
            'summary': len(data['summary'] or ''),
            'oncePrice': data['oncePrice'],
            'essence': data['essence'],
            'coverage': pg.coverage_rows(),
        }
        results.append(rec)
        print('built', pid, {k: v for k, v in rec.items()
                             if k not in ('coverage', 'summary')})
    print('TOTAL', len(results))
    with io.open(os.path.join(os.environ.get('TEMP', '.'),
                              'nengliangchi_e6_stats.json'),
                 'w', encoding='utf-8', newline='\n') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
