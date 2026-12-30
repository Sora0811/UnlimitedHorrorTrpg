# -*- coding: utf-8 -*-
"""能量池 pilot 批次建檔：Resource parse_blocks → data/nengliangchi/<id>.json

玩家文字一律取自原文 blocks（build.rule_digest.parse_blocks）或同一 block 內以
<br> 分行之原文行；只去欄位前綴，原文段內換行合併單空格，段落之間 \n\n。
不摘要、不改字、不補原文沒有的規則。無 REG、不寫 ref。

pilot 4 檔：
  元氣、殺氣、查克拉/查克拉概述、精神力/精神力C級技能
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
    """'標題：內文' → ('標題', '內文')；原文標題行（如『仙術查克拉』）→ (title, None)。"""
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
    m = re.match(r'^(AA|BB|CC|DD|[DCBAS])\s*\+', p.strip())
    return m.group(1) if m else None


class Page:
    def __init__(self, rel):
        self.rel = rel
        raw = R.parse_blocks(SRC + rel)
        self.blocks = [clean(t) for _, _, t in raw]
        self.raw = [t for _, _, t in raw]
        self.spans = [self._line_spans(t, b) for t, b in zip(self.raw, self.blocks)]
        self.strays = R.parse_strays(SRC + rel)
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
        """同一 block 內原文行 a..b（0 起算，空行略過），回傳 clean 後 block
        的連續切片（保留原文行間換行合併後的空格，必為原文子串）。"""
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
            nums = range(a, b + 1)
        for n in nums:
            assert 1 <= n <= len(self.blocks), (self.rel, n)
            self.cover.setdefault(n, [])
            if dest not in self.cover[n]:
                self.cover[n].append(dest)

    def assert_covered(self):
        missing = sorted(set(range(1, len(self.blocks) + 1)) - set(self.cover))
        assert not missing, (self.rel, 'uncovered blocks', missing)

    def coverage_rows(self):
        return [(n, self.cover[n]) for n in range(1, len(self.blocks) + 1)]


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


def name_price(line):
    m = re.match(r'^(.+?)[：:]\s*([DCBAS]{1,2}\+\d+)\s*$', line)
    assert m, line
    return m.group(1).strip(), m.group(2).strip()


# ---------------------------------------------------------------------------
# 元氣（4 段）
# ---------------------------------------------------------------------------
def build_yuanqi():
    pg = Page('元氣')
    assert pg.b(1) == '元氣 D+1000', pg.b(1)
    once = 'D+1000'
    pg.mark(1, 1, 'name/oncePrice')

    summary = pg.ln(2, 0)
    pg.mark(2, 2, 'summary')

    intro = pg.lines(2, [1, 2, 3, 4])
    pool = pg.ln(2, 6)
    enh = pg.ln(2, 7)
    basic = join([pg.ln(2, 8)] + [pg.ln(2, i) for i in range(9, 15)])
    for k in (intro, pool, enh, basic):
        assert k, 'prose empty'
    pg.mark(2, 2, 'prose:介紹/元氣池/能量池強化/基礎用法')

    items = []

    def add(name_line_no, block, name, price, text_ids, effect_ids=None,
            effect_blocks=(), note_ids=None):
        pg.mark(block, block, 'skill:' + name)
        nm, pr = name_price(pg.ln(block, name_line_no))
        assert nm == name and pr == price, (nm, pr, name, price)
        text = pg.lines(block, text_ids)
        eff_parts = []
        if effect_ids:
            eff_parts.append(pg.lines(block, effect_ids))
        for eb in effect_blocks:
            # effect_blocks: (block_no, [line ids])
            eff_parts.append(pg.lines(eb[0], eb[1]))
        eff = join(eff_parts)
        note = pg.lines(block, note_ids) if note_ids else None
        items.append(mk_skill(
            name=name, level=infer_level(price), price=price,
            text=text, effect=eff, note=note))

    add(16, 2, '自愈', 'D+1000', [17, 18, 19])
    add(21, 2, '附加', 'D+1000', [22, 23, 24, 25, 26],
        effect_ids=[27], note_ids=[28])
    add(30, 2, '傳遞', 'D+500', [31, 32, 33, 34])
    add(36, 2, '賦予', 'D+1000', [37, 38, 39, 40])
    add(42, 2, '放出', 'D+1000', [43, 44, 45], effect_ids=[46, 47])
    add(0, 3, '打消', 'C+2000', [1, 2], effect_ids=[3])
    add(5, 3, '爆發', 'C+2000', [6, 7, 8], effect_ids=[9])
    add(11, 3, '補強', 'C+2000', [12, 13],
        effect_blocks=[(4, [0, 1])])
    add(3, 4, '同調', 'B+4000', [4, 5, 6, 7])
    pg.mark(4, 4, 'skill:補強/同調')

    secs = [
        prose_section('介紹', intro),
        prose_section('元氣池', pool),
        prose_section('能量池強化', enh),
        prose_section('基礎用法', basic),
        skills_section('元氣用法', items),
    ]
    data = doc('nengliangchi_元氣', '元氣', '元氣', None, None, once,
               summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 殺氣（25 段）
# ---------------------------------------------------------------------------
def build_shaqi():
    pg = Page('殺氣')
    assert pg.b(1) == '殺氣 D+600', pg.b(1)
    once = 'D+600'
    pg.mark(1, 1, 'name/oncePrice')

    summary = pg.b(2)
    pg.mark(2, 2, 'summary')
    rules = join([pg.b(n) for n in range(3, 9)])
    pg.mark(3, 8, 'prose:殺氣規則')

    def sk(name, price_block, name_block, text_blocks):
        nm = pg.b(name_block)
        assert nm == name, (nm, name)
        price = pg.b(price_block)
        assert re.fullmatch(r'[DCBAS]{1,2}\+\d+', price), price
        pg.mark(price_block, price_block, 'skill:' + name + ':price')
        pg.mark(name_block, name_block, 'skill:' + name + ':name')
        pg.mark(text_blocks, text_blocks, 'skill:' + name + ':text')
        return mk_skill(name=name, level=infer_level(price), price=price,
                        text=join([pg.b(n) for n in text_blocks]))

    items = [
        sk('收斂殺氣', 9, 10, list(range(11, 17))),
        sk('不倒', 9, 17, list(range(18, 21))),
        sk('殺意', 21, 22, [23]),
        sk('化戾爲氣', 21, 24, [25]),
    ]
    secs = [
        prose_section('殺氣規則', rules),
        skills_section('殺氣技能', items),
    ]
    data = doc('nengliangchi_殺氣', '殺氣', '殺氣', None, None, once,
               summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 查克拉概述（10 段 → 5 個 h2 prose）
# ---------------------------------------------------------------------------
def build_chakra():
    pg = Page('查克拉/查克拉概述')
    summary = join([pg.b(1), pg.b(2), pg.b(3)])
    pg.mark([1, 2, 3], None, 'summary')

    secs = []

    def titled(block, dest):
        title, body = split_title(pg.b(block))
        pg.mark(block, block, dest)
        return title, body

    t1, b1 = titled(4, 'prose:查克拉的基本用法')
    t2, b2 = titled(5, 'prose:查克拉的恢復')
    assert b1 and b2

    pg.mark(6, 6, 'prose:仙術查克拉 title')
    pg.mark(7, 7, 'prose:仙術查克拉')

    t4, b4 = titled(8, 'prose:仙術查克拉的基礎用法')
    assert b4

    pg.mark(9, 9, 'prose:仙術查克拉的恢復 title')
    pg.mark(10, 10, 'prose:仙術查克拉的恢復')

    secs = [
        prose_section(t1, b1),
        prose_section(t2, b2),
        prose_section(pg.b(6), pg.b(7)),
        prose_section(t4, b4),
        prose_section(pg.b(9).rstrip('：:'), pg.b(10)),
    ]
    data = doc('nengliangchi_查克拉概述', '查克拉概述',
               '查克拉/查克拉概述', None, None, None, summary, secs)
    return pg, data


# ---------------------------------------------------------------------------
# 精神力C級技能（170 段，清單式 skills）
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
            assert cur, ('orphan line before any label', start, n, t[:40])
            labels[cur][-1]['parts'].append(t)
            labels[cur][-1]['block_nos'].append(n)
    return name, labels


def build_mental_c():
    pg = Page('精神力/精神力C級技能')
    heads = [1, 17, 31, 51, 67, 82, 99, 120, 131, 141, 156]
    names = ['超能感應', '惰性護甲', '精神瓦解', '精神掃描', '獵人印記',
             '念控之力', '遮蔽心靈', '思想壁壘', '隨時準備', '隱匿', '並列']
    assert len(heads) == len(names)
    for h, nm in zip(heads, names):
        assert pg.b(h) == nm, (h, pg.b(h), nm)

    items = []
    for i, (h, nm) in enumerate(zip(heads, names)):
        end = (heads[i + 1] - 1) if i + 1 < len(heads) else len(pg.blocks)
        name, labels = parse_skill_blocks(pg, h, end)
        assert name == nm
        for n in range(h, end + 1):
            pg.mark(n, n, 'skill:' + nm)
        price = labels['price'][0]['parts'][0]
        assert re.fullmatch(r'[DCBAS]{1,2}\+\d+', price), price

        def val(key):
            if key not in labels:
                return None
            return join(labels[key][0]['parts'])

        text = val('text')
        eff_parts = []
        for g in labels.get('effect', []):
            if g['raw_label'] == '增幅':
                # 「增幅：」保留原文前綴與原空白（取原文 block 整段）
                eff_parts.append(pg.b(g['label_block']))
                eff_parts.extend(g['parts'][1:])
            else:
                eff_parts.extend(g['parts'])
        effect = join(eff_parts) if eff_parts else None

        note_parts = []
        for key in ('rule', 'note'):
            for g in labels.get(key, []):
                # 「規則：」「特殊：」保留原文前綴與原空白（取原文 block 整段）
                note_parts.append(pg.b(g['label_block']))
                note_parts.extend(g['parts'][1:])
        note = join(note_parts)

        items.append(mk_skill(
            name=nm, level=infer_level(price), price=price,
            action=val('action'), cost=val('cost'), range_=val('range'),
            area=val('area'), target=val('target'), duration=val('duration'),
            text=text, effect=effect, note=note))

    data = doc('nengliangchi_精神力C級技能', '精神力C級技能',
               '精神力/精神力C級技能', None, None, None, '', [
                   skills_section('精神力C級技能', items)])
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
    assert not pg.strays, (data['id'], 'strays', pg.strays[:3])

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

    # skills：price/level 必須對得上原文；不得誤吃下一個技能名
    for s in data['sections']:
        if s['kind'] != 'skills':
            continue
        items = s['items']
        for it in items:
            if it.get('price'):
                assert re.fullmatch(r'[DCBAS]{1,2}\+\d+', it['price']), it
                assert it['level'] == infer_level(it['price']), it
                assert it['price'] in ' '.join(hay), (
                    data['id'], 'price not in source', it['price'])
            for f in ('action', 'cost', 'dc', 'range', 'area', 'target',
                      'duration'):
                v = it.get(f)
                if v:
                    assert v in ' '.join(hay), (
                        data['id'], 'meta not in source', it['name'], f, v)
        for a, b in zip(items, items[1:]):
            for f in ('text', 'effect', 'note'):
                assert (b['name'] not in (a.get(f) or '')), (
                    data['id'], 'next skill title eaten', a['name'], f,
                    b['name'])

    # 元氣：9 個用法、各用法 price 已標者 level 對應（結構檢查在 builder）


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
    ('nengliangchi_元氣', build_yuanqi),
    ('nengliangchi_殺氣', build_shaqi),
    ('nengliangchi_查克拉概述', build_chakra),
    ('nengliangchi_精神力C級技能', build_mental_c),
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
    with io.open(os.path.join(os.environ.get('TEMP', '.'), 'nengliangchi_pilot_stats.json'),
                 'w', encoding='utf-8', newline='\n') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
