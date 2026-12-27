# -*- coding: utf-8 -*-
"""GZ11：魔幻本質類改造 10 檔 → data/gaizao/*.json

玩家文字一律取自原文 blocks（build.rule_digest.parse_blocks），md-v2 僅互證。
原文段內 CRLF 併為單一空白、LF(<br>) 拆為邏輯行；重組用 \\n\\n；
若上一段未以句末標點結尾，則以單一空白接續（不改字）。
用法： python _GAIZAO_GZ11_build.py            → 建檔
       python _GAIZAO_GZ11_build.py --audit    → 自查（orphan/regex/回原文/md-v2）
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R  # noqa: E402

SRC = '資源/改造/魔幻本質類改造/'
OUT_DIR = os.path.join(ROOT, 'data', 'gaizao')
MD_DIR = os.path.join(ROOT, 'md-v2', '資源', '改造', '魔幻本質類改造')

FILES = [
    ('gaizao_菲特身體改造', '菲特身體改造'),
    ('gaizao_虛化改造', '虛化改造'),
    ('gaizao_黃金妖精', '黃金妖精'),
    ('gaizao_黑皇帝序列', '黑皇帝序列'),
    ('gaizao_傳承記憶_夙慧覺醒', '傳承記憶_夙慧覺醒'),
    ('gaizao_奪心魔', '奪心魔'),
    ('gaizao_龍脈改造', '龍脈改造'),
    ('gaizao_魔法少女', '魔法少女'),
    ('gaizao_魔裝改造', '魔裝改造'),
    ('gaizao_魔靄領主', '魔靄領主'),
]

BAD_RE = re.compile(
    r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄'
)
META_DROP = 'meta'

# ---------------------------------------------------------------- helpers

def raw_blocks(rel):
    return [b[2] for b in R.parse_blocks(SRC + rel)]


def strip_prefix(text, prefix):
    assert text.startswith(prefix), (prefix, text[:80])
    return text[len(prefix):].lstrip()


def norm_ws(s):
    return re.sub(r'\s+', ' ', s).strip()


def tier_from_price(price):
    if not price:
        return None
    p = re.sub(r'\s+', '', price)
    m = re.match(r'^(AA|S|A|B|C|D)\+', p)
    return m.group(1) if m else None


def parse_traits(text):
    text = text.strip().rstrip('。')
    out = []
    for item in re.split(r'[，,、]', text):
        item = item.strip()
        if not item:
            continue
        m = re.match(r'^(.+?)\s*[（(]([^（）()]+)[）)]\s*$', item)
        if m:
            out.append({'name': m.group(1).strip(), 'rank': m.group(2).strip()})
        else:
            out.append({'name': item, 'rank': '無'})
    return out


def make_lines(raw):
    lines = []
    for bi, text in enumerate(raw, 1):
        # 段內 CRLF 是排版換行（連同前後空白併為單一空白）；LF 拆開相連的小標/特性/數值行。
        t = re.sub(r'[ \t]*\r\n[ \t]*', ' ', text).replace('\r', ' ')
        for part in t.split('\n'):
            part = part.strip()
            if part:
                lines.append({'text': part, 'block': bi})
    return lines


SENT_END = '。！？；：”』」）】.!?;:'
SENT_END_RE = re.compile(r'[' + re.escape(SENT_END) + r']$')


class Paras:
    """一段文字的多個段落；只把「同一原文 block 內」的軟換行接回（以單一空白）。"""

    def __init__(self):
        self.parts = []  # [text, block]

    def add(self, text, block=None):
        if text is None:
            return
        text = text.strip('\n')
        if not text.strip():
            return
        if (self.parts and block is not None and self.parts[-1][1] == block
                and not SENT_END_RE.search(self.parts[-1][0])):
            self.parts[-1][0] = self.parts[-1][0].rstrip() + ' ' + text.lstrip()
        else:
            self.parts.append([text, block])

    def join(self):
        return '\n\n'.join(p[0] for p in self.parts if p[0].strip())

    def __bool__(self):
        return bool(self.parts)


class Track:
    def __init__(self, n):
        self.n = n
        self.dests = {b: set() for b in range(1, n + 1)}

    def add(self, blocks, dest):
        if isinstance(blocks, int):
            blocks = [blocks]
        for b in blocks:
            assert 1 <= b <= self.n, (b, self.n)
            self.dests[b].add(dest)

    def add_lines(self, lines, dest):
        for l in lines:
            self.add(l['block'], dest)

    def check_all(self, rel):
        missing = [b for b in range(1, self.n + 1) if not self.dests[b]]
        assert not missing, (rel, 'unmarked blocks', missing)

    def coverage(self):
        items = []
        for b in range(1, self.n + 1):
            items.append((b, '+'.join(sorted(self.dests[b]))))
        out = []
        i = 0
        while i < len(items):
            start, label = items[i]
            end = start
            i += 1
            while i < len(items) and items[i][1] == label and items[i][0] == end + 1:
                end = items[i][0]
                i += 1
            rng = str(start) if start == end else '%d–%d' % (start, end)
            out.append('%s→%s' % (rng, label))
        return '；'.join(out)


# ---------------------------------------------------------------- top-level

TOP = {
    '黃金妖精': {
        'essence': 3,
        'summary': [5], 'summary_prefix': '描述：',
        'prerequisite': (6, '前提：'),
        'skip': [1, 2, 4],
    },
    '黑皇帝序列': {
        'essence': 2,
        'summary': [3, 4, 5, 6, 7], 'summary_prefix': '總描述：',
        'skip': [1],
        'prose': [
            ('物品形態', [8], '物品形態：'),
            ('失控', [9, 10], '失控：'),
            ('選開', [11, 12, 13], '選開：'),
        ],
    },
    '傳承記憶_夙慧覺醒': {
        'essence': 2,
        'summary': [3], 'summary_prefix': None,
        'skip': [1],
    },
    '奪心魔': {
        'essence': 2,
        'summary': [3, 4], 'summary_prefix': None,
        'skip': [1],
    },
    '龍脈改造': {
        'essence': 2,
        'summary': [3], 'summary_prefix': '描述：',
        'skip': [1],
    },
    '魔法少女': {
        'essence': 2,
        'summary': [3], 'summary_prefix': None,
        'prerequisite': (4, '兌換前提：'),
        'skip': [1],
    },
    '魔裝改造': {
        'essence': 2,
        'summary': [3], 'summary_prefix': None,
        'skip': [1],
    },
    '菲特身體改造': {
        'essence': 2,
        'summary': [4], 'summary_prefix': '描述：',
        'skip': [1, 3],
        'prose': [('特殊', [5], '特殊：')],
    },
}


def build_top(rel, name, top, raw, tr):
    essence = strip_prefix(raw[top['essence'] - 1], '本質：').strip()
    tr.add(top['essence'], 'essence')
    parts = []
    for i, b in enumerate(top['summary']):
        t = raw[b - 1]
        if i == 0 and top.get('summary_prefix'):
            t = strip_prefix(t, top['summary_prefix']).strip()
        parts.append(t)
        tr.add(b, 'summary')
    summary = '\n\n'.join(parts)
    prereq = None
    if top.get('prerequisite'):
        b, pfx = top['prerequisite']
        prereq = strip_prefix(raw[b - 1], pfx).strip()
        tr.add(b, 'prerequisite')
    prose = []
    for title, blocks, pfx in top.get('prose', []):
        pp = []
        for i, b in enumerate(blocks):
            t = raw[b - 1]
            if i == 0 and pfx:
                t = strip_prefix(t, pfx).strip()
            pp.append(t)
            tr.add(b, 'prose:' + title)
        prose.append({'kind': 'prose', 'title': title, 'text': '\n\n'.join(pp)})
    for b in top.get('skip', []):
        tr.add(b, META_DROP)
    return essence, prereq, summary, prose


# ---------------------------------------------------------------- graded parser

def parse_graded(rel, cfg, raw, tr):
    lines = make_lines(raw)
    rx = cfg['rx']
    if cfg.get('first_level_block'):
        level_lines = [l for l in lines
                       if cfg['first_level_block'] <= l['block'] <= cfg['levels_end_block']]
    else:
        first = next(i for i, l in enumerate(lines) if rx.match(l['text']))
        level_lines = lines[first:]
    idxs = [i for i, l in enumerate(level_lines) if rx.match(l['text'])]

    rows = []
    features = []
    prose_sections = []

    for k, hi in enumerate(idxs):
        end = idxs[k + 1] if k + 1 < len(idxs) else len(level_lines)
        ch = level_lines[hi]
        m = rx.match(ch['text'])
        level = m.group(cfg['level_group'])
        label = cfg['label_fn'](m)
        epithet = m.group(cfg['epithet_group']) if cfg.get('epithet_group') else None
        head_price = m.group(cfg['price_group']) if cfg.get('price_group') else None
        tr.add(ch['block'], 'levels')

        row = {'level': level, 'label': label, 'price': head_price, 'pool': None,
               'trees': [], 'traits': [], 'special': None, 'text': None}
        attrs = None
        attrs_block = None
        desc_parts = Paras()
        desc_mode = False
        epi_parts = Paras()
        if epithet and level not in cfg.get('drop_epithet', set()):
            epi_parts.add(epithet, ch['block'])
        cur = None
        collected = []
        prose_mode = False
        prose_title = None
        prose_parts = Paras()
        extra_prose_cfg = cfg.get('extra_prose', {}).get(level, {})

        def detail_list():
            out = []
            for t in row['traits']:
                cands = [t['name']]
                al = cfg.get('aliases', {}).get(t['name'])
                if al and al not in cands:
                    cands.append(al)
                out.append((t['name'], cands, t['rank']))
            for en, er in cfg.get('extra_features', {}).get(level, []):
                out.append((en, [en], er))
            return out

        def close_prose():
            nonlocal prose_mode, prose_title, prose_parts
            if prose_mode:
                pt = prose_parts.join()
                assert pt.strip(), (rel, level, prose_title)
                prose_sections.append({'kind': 'prose', 'title': prose_title, 'text': pt})
            prose_mode = False
            prose_title = None
            prose_parts = Paras()

        for l in level_lines[hi + 1:end]:
            t = l['text']
            b = l['block']
            if t.startswith('價格：'):
                row['price'] = strip_prefix(t, '價格：').strip()
                tr.add(b, 'levels.price'); desc_mode = False; continue
            if t.startswith('屬性：'):
                attrs = strip_prefix(t, '屬性：').strip()
                attrs_block = b
                tr.add(b, 'levels.attributes'); desc_mode = False; continue
            if t.startswith('能量池：'):
                v = strip_prefix(t, '能量池：').strip()
                row['pool'] = None if v == '無' else v
                tr.add(b, 'levels.pool'); desc_mode = False; continue
            if t.startswith('技能樹：'):
                v = strip_prefix(t, '技能樹：').strip()
                row['trees'] = [] if v == '無' else [v]
                tr.add(b, 'levels.trees'); desc_mode = False; continue
            if t.startswith('特性：'):
                row['traits'] = parse_traits(strip_prefix(t, '特性：'))
                tr.add(b, 'levels.traits'); desc_mode = False; continue
            if t.startswith('特殊：'):
                row['special'] = strip_prefix(t, '特殊：').strip()
                tr.add(b, 'levels.special'); desc_mode = False; continue
            if t.startswith('描述：'):
                desc_mode = True
                desc_parts.add(strip_prefix(t, '描述：').strip(), b)
                tr.add(b, 'levels.text'); continue
            if b == cfg.get('desc_blocks', {}).get(level):
                desc_mode = True
                desc_parts.add(t, b)
                tr.add(b, 'levels.text'); continue

            hit = None
            for nm, cands, rk in detail_list():
                for dn in cands:
                    mm = re.match(re.escape(dn) + r'\s*[：:]', t)
                    if t == dn or mm:
                        body = t[mm.end():] if mm else ''
                        hit = ('feature', nm, dn, rk, body)
                        break
                if hit:
                    break
            if hit is None:
                for ph in extra_prose_cfg:
                    mm = re.match(re.escape(ph) + r'\s*[：:]', t)
                    if t == ph or mm:
                        body = t[mm.end():] if mm else ''
                        hit = ('prose', ph, ph, None, body)
                        break

            if hit:
                if prose_mode:
                    close_prose()
                if cur is not None:
                    collected.append(cur)
                    cur = None
                if hit[0] == 'feature':
                    cur = {'name': hit[1], 'detail': hit[2], 'rank': hit[3],
                           'parts': Paras()}
                    cur['parts'].add(hit[4], b)
                    tr.add(b, 'features')
                else:
                    prose_mode = True
                    prose_title = extra_prose_cfg[hit[1]]
                    prose_parts = Paras()
                    prose_parts.add(hit[4], b)
                    tr.add(b, 'prose:' + prose_title)
                continue

            if prose_mode:
                prose_parts.add(t, b)
                tr.add(b, 'prose:' + prose_title)
            elif cur is not None:
                cur['parts'].add(t, b)
                tr.add(b, 'features')
            elif desc_mode:
                desc_parts.add(t, b)
                tr.add(b, 'levels.text')
            else:
                if level not in cfg.get('drop_epithet', set()):
                    epi_parts.add(t, b)
                tr.add(b, 'levels.label')

        if cur is not None:
            collected.append(cur)
            cur = None
        if prose_mode:
            close_prose()

        for en, er in cfg.get('extra_features', {}).get(level, []):
            row['traits'].append({'name': en, 'rank': er})

        by_name = {f['name']: f for f in collected}
        trait_names = set()
        for t in row['traits']:
            trait_names.add(t['name'])
            f = by_name.get(t['name'])
            if f is None:
                if t['name'] in cfg.get('fallback_attr', set()) and attrs is not None:
                    f = {'parts': Paras()}
                    f['parts'].add(attrs, attrs_block)
                    if attrs_block:
                        tr.add(attrs_block, 'features')
                else:
                    fb = cfg.get('fallback', {}).get((level, t['name']), t['name'])
                    f = {'parts': Paras()}
                    f['parts'].add(fb, None)
            text = f['parts'].join()
            assert text.strip(), (rel, level, t['name'])
            features.append({'name': t['name'], 'level': level, 'rank': t['rank'], 'text': text})
        for f in collected:
            assert f['name'] in trait_names, (rel, 'feature not in traits', level, f['name'])

        row_text = '\n\n'.join(x for x in (epi_parts.join(), desc_parts.join()) if x.strip())
        row['text'] = row_text if row_text.strip() else None
        if attrs is not None:
            row['attributes'] = attrs
        rows.append(row)

    return rows, features, prose_sections


# ---------------------------------------------------------------- 菲特 skills

META_FIELDS = [
    ('前提：', 'prerequisite'),
    ('專業：', 'profession'),
    ('威力值：', 'power'),
    ('價格：', 'price'),
    ('動作：', 'action'),
    ('能耗：', 'cost'),
    ('成分：', 'components'),
    ('射程：', 'range'),
    ('目標：', 'target'),
    ('範圍：', 'area'),
    ('持續：', 'duration'),
]


def new_skill(name, branch):
    return {
        'name': name, 'level': None, 'price': None, 'branch': branch,
        'prerequisite': None, 'action': None, 'cost': None, 'dc': None,
        'range': None, 'area': None, 'target': None, 'duration': None,
        'text': None, 'effect': None, 'note': None,
    }


def parse_skill_chunk(chunk, branch):
    nm = chunk[0]['text']
    rec = new_skill(nm, branch)
    text_parts = Paras()
    effect_parts = Paras()
    mode = None
    for l in chunk[1:]:
        t = l['text']
        b = l['block']
        matched = False
        for pfx, key in META_FIELDS:
            if t.startswith(pfx):
                rec[key] = strip_prefix(t, pfx).strip()
                matched = True
                break
        if matched:
            continue
        if t.startswith('描述：'):
            mode = 'text'
            text_parts.add(strip_prefix(t, '描述：').strip(), b)
            continue
        if t.startswith('效果：'):
            mode = 'effect'
            effect_parts.add(strip_prefix(t, '效果：').strip(), b)
            continue
        if mode is None:
            mode = 'effect'
        if mode == 'text':
            text_parts.add(t, b)
        else:
            effect_parts.add(t, b)
    rec['level'] = tier_from_price(rec['price'])
    rec['text'] = text_parts.join() or None
    rec['effect'] = effect_parts.join() or None
    if rec.get('power') is None:
        rec.pop('power', None)
    if rec.get('profession') is None:
        rec.pop('profession', None)
    if rec.get('components') is None:
        rec.pop('components', None)
    return rec


def chunk_starts(seg, prefixes, exclude=()):
    return [i for i in range(1, len(seg) - 1)
            if seg[i + 1]['text'].startswith(prefixes)
            and not seg[i]['text'].startswith(exclude)]


def parse_fei_equipment(lines, tr):
    sections = []
    rule_lines = []
    for lv, start, end in [('D', 69, 113), ('C', 114, 155), ('B', 156, 200), ('A', 201, 245)]:
        seg = [l for l in lines if start <= l['block'] <= end]
        assert seg and seg[0]['block'] == start, (lv, seg[0] if seg else None)
        title_line = seg[0]['text']
        title = title_line.rstrip('：:')
        tr.add(seg[0]['block'], 'skills.title')
        starts = chunk_starts(seg, ('本質：',))
        assert starts, (lv, title)
        for l in seg[1:starts[0]]:
            rule_lines.append(l)
            tr.add(l['block'], 'prose:專屬物品升級規則')
        items = []
        for k, s in enumerate(starts):
            e = starts[k + 1] if k + 1 < len(starts) else len(seg)
            chunk = seg[s:e]
            nm = chunk[0]['text']
            rec = new_skill(nm, title)
            rec['level'] = lv
            body = Paras()
            for l in chunk[1:]:
                t = l['text']
                if t.startswith('價格：'):
                    rec['price'] = strip_prefix(t, '價格：').strip()
                else:
                    body.add(t, l['block'])
            rec['text'] = body.join() or None
            tr.add_lines(chunk, 'skills:' + title)
            items.append(rec)
        sections.append({'kind': 'skills', 'title': title, 'items': items})
    return sections, rule_lines


def parse_fei_trees(lines, tr):
    sections = []
    for title, start, end in [
        ('D級命運改造計劃技能樹', 246, 351),
        ('C級命運改造計劃技能樹', 352, 471),
        ('B級命運改造計劃技能樹', 472, 548),
        ('A級命運改造計劃技能樹', 549, 666),
    ]:
        seg = [l for l in lines if start <= l['block'] <= end]
        assert seg and seg[0]['text'] == title, (title, seg[0] if seg else None)
        tr.add(seg[0]['block'], 'skills.title')
        starts = chunk_starts(
            seg, ('前提：', '專業：', '威力值：', '價格：'),
            exclude=('前提：', '專業：', '威力值：', '價格：', '動作：', '能耗：', '成分：',
                     '射程：', '目標：', '範圍：', '持續：', '描述：', '效果：',
                     '增幅：', '研發：', '升階：', '特殊：'))
        assert starts, title
        items = []
        for k, s in enumerate(starts):
            e = starts[k + 1] if k + 1 < len(starts) else len(seg)
            chunk = seg[s:e]
            rec = parse_skill_chunk(chunk, title)
            tr.add_lines(chunk, 'skills:' + title)
            items.append(rec)
        sections.append({'kind': 'skills', 'title': title, 'items': items})
    return sections


# ---------------------------------------------------------------- one-offs

def build_xuhua(raw, tr):
    n = len(raw)
    assert n == 15, n
    essence = strip_prefix(raw[1], '本質：').strip()
    prereq = strip_prefix(raw[2], '強化前提：').strip()
    price = strip_prefix(raw[3], '價格：').strip()
    attrs = strip_prefix(raw[4], '屬性：').strip()
    pool_raw = strip_prefix(raw[5], '能量池：').strip()
    pool = None if pool_raw == '無' else pool_raw
    traits = parse_traits(strip_prefix(raw[6], '特性：'))
    special = strip_prefix(raw[7], '特殊：').strip()
    summary = strip_prefix(raw[8], '描述：').strip()
    tr.add(1, META_DROP)
    tr.add(2, 'essence'); tr.add(3, 'prerequisite'); tr.add(4, 'oncePrice')
    tr.add(5, 'levels.attributes'); tr.add(6, 'levels.pool'); tr.add(7, 'levels.traits')
    tr.add(8, 'levels.special'); tr.add(9, 'summary')

    parts = Paras()
    parts.add(strip_prefix(raw[9], '虛化：').strip(), 10)
    tr.add(10, 'features')
    for b in range(11, 16):
        parts.add(raw[b - 1], b)
        tr.add(b, 'features')
    assert len(traits) == 1 and traits[0]['name'] == '虛化'
    feature = {'name': '虛化', 'level': '一次性', 'rank': traits[0]['rank'],
               'text': parts.join()}
    row = {'level': '一次性', 'label': '一次性改造', 'price': price, 'pool': pool,
           'trees': [], 'traits': traits, 'special': special, 'text': None,
           'attributes': attrs}
    data = {
        'schema': 'uhtrpg-resource/1', 'id': 'gaizao_虛化改造', 'type': '改造',
        'name': '虛化改造', 'source': '資源/改造/' + SRC + '虛化改造',
        'essence': essence, 'prerequisite': prereq, 'oncePrice': price,
        'summary': summary,
        'sections': [
            {'kind': 'levels', 'title': '一次性', 'rows': [row]},
            {'kind': 'features', 'title': '特性詳述', 'items': [feature]},
        ],
        'notes': [],
    }
    return data


def build_moai(raw, tr):
    n = len(raw)
    assert n == 53, n
    essence = strip_prefix(raw[1], '本質：').strip()
    price = strip_prefix(raw[2], '價格：').strip()
    pool_raw = strip_prefix(raw[3], '能量池：').strip()
    pool = None if pool_raw == '無' else pool_raw
    tree_raw = strip_prefix(raw[4], '技能樹：').strip()
    trees = [] if tree_raw == '無' else [tree_raw]
    tree_title = tree_raw.replace('開啓', '', 1).strip()
    traits = parse_traits(strip_prefix(raw[5], '特性：'))
    special = strip_prefix(raw[6], '特殊：').strip()
    summary = strip_prefix(raw[7], '描述：').strip()
    tr.add(1, META_DROP)
    tr.add(2, 'essence'); tr.add(3, 'oncePrice'); tr.add(4, 'levels.pool')
    tr.add(5, 'levels.trees'); tr.add(6, 'levels.traits'); tr.add(7, 'levels.special')
    tr.add(8, 'summary')

    # 特性 blocks 9–13
    feat_lines = [{'text': raw[b - 1], 'block': b} for b in range(9, 14)]
    features = []
    cur = None
    collected = []
    for l in feat_lines:
        hit = None
        for t in traits:
            if l['text'].startswith(t['name'] + '：'):
                hit = t
                break
        if hit is not None:
            if cur is not None:
                collected.append(cur)
            cur = {'name': hit['name'], 'rank': hit['rank'], 'parts': Paras()}
            cur['parts'].add(strip_prefix(l['text'], hit['name'] + '：').strip(), l['block'])
            tr.add(l['block'], 'features')
        else:
            assert cur is not None, (l['text'][:60],)
            cur['parts'].add(l['text'], l['block'])
            tr.add(l['block'], 'features')
    if cur is not None:
        collected.append(cur)
    by = {f['name']: f for f in collected}
    for t in traits:
        assert t['name'] in by, t
        features.append({'name': t['name'], 'level': '一次性', 'rank': t['rank'],
                         'text': by[t['name']]['parts'].join()})

    # 技能 blocks 14–53
    def sk(name, blocks, **kw):
        rec = new_skill(name, tree_title)
        rec['level'] = 'A'
        rec.update(kw)
        tr.add(blocks, 'skills:' + tree_title)
        return rec

    def joinb(blocks, strip=None):
        parts = Paras()
        for i, b in enumerate(blocks):
            t = raw[b - 1]
            if i == 0 and strip:
                t = strip_prefix(t, strip).strip()
            parts.add(t, b)
        return parts.join()

    tr.add(14, 'skills.title')
    items = []
    items.append(sk('技能強化', list(range(15, 23)),
                    price=strip_prefix(raw[15], '價格：').strip(),
                    action=strip_prefix(raw[16], '動作：').strip(),
                    effect=joinb(list(range(18, 23)), '效果：')))
    items.append(sk('魔靄軀體', list(range(23, 27)),
                    price=strip_prefix(raw[23], '價格：').strip(),
                    action=strip_prefix(raw[24], '動作：').strip(),
                    effect=joinb([26], '效果：')))
    items.append(sk('魔靄領主的兵刃', list(range(27, 35)),
                    price=strip_prefix(raw[27], '價格：').strip(),
                    note=raw[28].strip(),
                    text=joinb([30], '描述：'),
                    effect=joinb(list(range(31, 35)))))
    items.append(sk('來！我的夥伴！', list(range(35, 54)),
                    price=strip_prefix(raw[35], '價格：').strip(),
                    range=strip_prefix(raw[36], '射程：').strip(),
                    target=strip_prefix(raw[37], '目標：').strip(),
                    area=strip_prefix(raw[38], '範圍：').strip(),
                    duration=strip_prefix(raw[39], '持續：').strip(),
                    text=joinb([41], '描述：'),
                    effect=joinb(list(range(42, 54)))))

    row = {'level': '一次性', 'label': '一次性改造', 'price': price, 'pool': pool,
           'trees': trees, 'traits': traits, 'special': special, 'text': None}
    data = {
        'schema': 'uhtrpg-resource/1', 'id': 'gaizao_魔靄領主', 'type': '改造',
        'name': '魔靄領主', 'source': '資源/改造/' + SRC + '魔靄領主',
        'essence': essence, 'prerequisite': None, 'oncePrice': price,
        'summary': summary,
        'sections': [
            {'kind': 'levels', 'title': '一次性', 'rows': [row]},
            {'kind': 'features', 'title': '特性詳述', 'items': features},
            {'kind': 'skills', 'title': tree_title, 'items': items},
        ],
        'notes': [],
    }
    return data


# ---------------------------------------------------------------- graded configs

def mk_rx(pat, level_group, label_fn, epithet_group=None, price_group=None):
    rx = re.compile(pat)
    def parse(text):
        m = rx.match(text)
        assert m, text
        d = {'level': m.group(level_group), 'label': label_fn(m)}
        if epithet_group:
            d['epithet'] = m.group(epithet_group)
        if price_group:
            d['price'] = m.group(price_group)
        return d
    return rx, parse


def build_cfg():
    cfg = {}

    rx, hd = mk_rx(r'^([DCBAS])級：(.+)$', 1, lambda m: m.group(1) + '級', epithet_group=2)
    cfg['黃金妖精'] = dict(rx=rx, level_group=1, label_fn=lambda m: m.group(1) + '級',
                         epithet_group=2, heading=hd, top=TOP['黃金妖精'])
    cfg['黑皇帝序列'] = dict(rx=rx, level_group=1, label_fn=lambda m: m.group(1) + '級',
                         epithet_group=2, heading=hd, top=TOP['黑皇帝序列'])
    cfg['魔裝改造'] = dict(rx=rx, level_group=1, label_fn=lambda m: m.group(1) + '級',
                        epithet_group=2, heading=hd, top=TOP['魔裝改造'],
                        desc_blocks={'A': 34}, drop_epithet={'A'})
    cfg['菲特身體改造'] = dict(rx=rx, level_group=1, label_fn=lambda m: m.group(1) + '級',
                          epithet_group=2, heading=hd, top=TOP['菲特身體改造'],
                          first_level_block=6, levels_end_block=68,
                          aliases={'提升-高速回避': '高速回避'})

    rx2 = re.compile(r'^(([DCBAS])\s*級)\s*[:：]\s*(.+)$')
    cfg['傳承記憶_夙慧覺醒'] = dict(
        rx=rx2, level_group=2, label_fn=lambda m: m.group(1), price_group=3,
        top=TOP['傳承記憶_夙慧覺醒'], fallback_attr={'屬性自由分配'}, heading=None)

    rx3 = re.compile(r'^(([DCBAS])\s*級)：(.+)$')
    cfg['奪心魔'] = dict(rx=rx3, level_group=2, label_fn=lambda m: m.group(1),
                      epithet_group=3, top=TOP['奪心魔'],
                      aliases={'提升―腦髓之味': '腦髓之味'})

    rx4 = re.compile(r'^(幼龍改造|少年龍改造|成年龍改造|太古龍改造|龍神改造)$')
    cfg['龍脈改造'] = dict(rx=rx4, level_group=1, label_fn=lambda m: m.group(1),
                        top=TOP['龍脈改造'],
                        extra_features={'少年龍改造': [('龍之貪婪', '無')]})

    rx5 = re.compile(r'^(([DCBAS])\s*級)(.+)$')
    cfg['魔法少女'] = dict(rx=rx5, level_group=2, label_fn=lambda m: m.group(1),
                       epithet_group=3, top=TOP['魔法少女'],
                       extra_prose={'B': {'魔法少女的信念': '魔法少女的信念'}},
                       fallback={('B', '魔力充能'): '魔力充能'})

    return cfg


def build_graded(name, cfg, tr):
    raw = raw_blocks(name)
    essence, prereq, summary, top_prose = build_top(name, TOP[name], cfg['top'], raw, tr)
    rows, features, extra_prose = parse_graded(name, cfg, raw, tr)
    sections = [
        {'kind': 'levels', 'title': '主體等級', 'rows': rows},
        {'kind': 'features', 'title': '特性詳述', 'items': features},
    ]
    prose = top_prose + extra_prose
    if name == '菲特身體改造':
        lines = make_lines(raw)
        eq_sections, rule_lines = parse_fei_equipment(lines, tr)
        sections.extend(eq_sections)
        sections.extend(parse_fei_trees(lines, tr))
        rules_text = '\n\n'.join(l['text'] for l in rule_lines)
        prose = prose + [{'kind': 'prose', 'title': '專屬物品升級規則', 'text': rules_text}]
    sections.extend(prose)
    data = {
        'schema': 'uhtrpg-resource/1', 'id': 'gaizao_' + name, 'type': '改造',
        'name': name, 'source': '資源/改造/' + SRC + name,
        'essence': essence, 'prerequisite': prereq, 'oncePrice': None,
        'summary': summary, 'sections': sections, 'notes': [],
    }
    return data


def dump(path, data):
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


# ---------------------------------------------------------------- audit

def walk_strings(obj, path=''):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from walk_strings(v, path + '.' + k if path else k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from walk_strings(v, path + '[%d]' % i)


def audit_file(fid, name):
    path = os.path.join(OUT_DIR, fid + '.json')
    d = json.load(open(path, encoding='utf-8'))
    raw = raw_blocks(name)
    raw_norm = [norm_ws(x) for x in raw]

    # orphan: traits <-> features (same name / level / rank)
    traits = []
    for s in d['sections']:
        if s['kind'] == 'levels':
            for r in s['rows']:
                for t in r['traits']:
                    traits.append((r['level'], t['name'], t['rank']))
    feats = []
    for s in d['sections']:
        if s['kind'] == 'features':
            for f in s['items']:
                feats.append((f['level'], f['name'], f['rank'], f.get('tree')))
    ok = True
    msgs = []
    tset = {(lv, nm): rk for lv, nm, rk in traits}
    fset = {}
    for lv, nm, rk, tree in feats:
        if tree:
            continue
        fset.setdefault((lv, nm), []).append(rk)
    for k, rk in tset.items():
        if k not in fset:
            ok = False; msgs.append('trait without feature %s' % (k,))
        elif any(x != rk for x in fset[k]):
            ok = False; msgs.append('rank mismatch %s %s' % (k, fset[k]))
    for k in fset:
        if k not in tset:
            ok = False; msgs.append('feature without trait %s' % (k,))

    # regex (all strings of JSON)
    bad = [(p, v[:80]) for p, v in walk_strings(d) if BAD_RE.search(v)]

    # player text back to source (whitespace-normalized substring)
    skip_keys = ('schema', 'id', 'type', 'name', 'source', 'notes')
    nonorig = []
    for p, v in walk_strings(d):
        if p in skip_keys or p.endswith('.kind'):
            continue
        if p.endswith('.title'):
            # structural titles: 主體等級/特性詳述/一次性/專屬物品升級規則 are app-side
            if v in ('主體等級', '特性詳述', '一次性', '專屬物品升級規則'):
                continue
        for para in re.split(r'\n\n|\n', v):
            pn = norm_ws(para)
            if not pn:
                continue
            if any(pn in rn for rn in raw_norm):
                continue
            nonorig.append((p, para[:70]))
    # md-v2 presence（md 為重新排版的 markdown：忽略 # 與全/半冒號；僅用來找截短/漏段）
    md_path = os.path.join(MD_DIR, name + '.md')
    md_norm = ''
    if os.path.exists(md_path):
        md = io.open(md_path, encoding='utf-8').read()
        md_norm = norm_ws(md.replace('#', ' ').replace('：', ' ').replace(':', ' '))
    md_missing = []
    for p, v in walk_strings(d):
        if p in skip_keys or p.endswith('.kind'):
            continue
        if p.endswith('.title'):
            if v in ('主體等級', '特性詳述', '一次性', '專屬物品升級規則'):
                continue
        for para in re.split(r'\n\n|\n', v):
            pn = norm_ws(para.replace('：', ' ').replace(':', ' '))
            if len(pn) < 6:
                continue
            if md_norm and pn not in md_norm:
                md_missing.append((p, para[:60]))
    return {
        'id': fid, 'blocks': len(raw), 'orphan_ok': ok, 'orphan_msgs': msgs[:6],
        'regex_hits': bad[:6], 'nonorig': nonorig[:6], 'nonorig_n': len(nonorig),
        'md_missing': md_missing[:6], 'md_missing_n': len(md_missing),
    }


def audit():
    allok = True
    for fid, name in FILES:
        r = audit_file(fid, name)
        ok = r['orphan_ok'] and not r['regex_hits'] and r['nonorig_n'] == 0
        allok = allok and ok
        print('%-28s blocks=%3d orphan=%s regex=%d nonorig=%d md_missing=%d' % (
            name, r['blocks'], 'OK' if r['orphan_ok'] else 'FAIL',
            len(r['regex_hits']), r['nonorig_n'], r['md_missing_n']))
        if r['orphan_msgs']:
            print('   orphan:', r['orphan_msgs'])
        if r['regex_hits']:
            print('   regex:', r['regex_hits'])
        if r['nonorig']:
            print('   nonorig:', r['nonorig'])
        if r['md_missing']:
            print('   md-missing:', r['md_missing'])
    print('AUDIT', 'PASS' if allok else 'FAIL')


def build_all():
    os.makedirs(OUT_DIR, exist_ok=True)
    cfg = build_cfg()
    for fid, name in FILES:
        raw = raw_blocks(name)
        tr = Track(len(raw))
        if name == '虛化改造':
            data = build_xuhua(raw, tr)
        elif name == '魔靄領主':
            data = build_moai(raw, tr)
        else:
            data = build_graded(name, cfg[name], tr)
        tr.check_all(name)
        path = os.path.join(OUT_DIR, fid + '.json')
        dump(path, data)
        counts = {'levels': 0, 'features': 0, 'skills': 0, 'prose': 0}
        for s in data['sections']:
            if s['kind'] == 'levels':
                counts['levels'] += len(s['rows'])
            elif s['kind'] == 'features':
                counts['features'] += len(s['items'])
            elif s['kind'] == 'skills':
                counts['skills'] += len(s['items'])
            elif s['kind'] == 'prose':
                counts['prose'] += 1
        print('WROTE', fid, counts, 'summary_len', len(data['summary'] or ''))
        print('COVERAGE', name, tr.coverage())


if __name__ == '__main__':
    if len(sys.argv) >= 2 and sys.argv[1] == '--audit':
        audit()
    else:
        build_all()
