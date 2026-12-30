# -*- coding: utf-8 -*-
"""能量池 E2 批次建檔：Resource parse_blocks → data/nengliangchi/<id>.json

玩家文字一律取自原文 blocks（build.rule_digest.parse_blocks）或同一 block 內
之原文行；只去欄位前綴，原文段內換行合併單空格，段落之間 \\n\\n。
不摘要、不改字、不補原文沒有的規則。無 REG、不寫 ref、notes []。

E2 10 檔：
  查克拉/忍術/土遁、忍術、忍術概述、水遁、火遁、通靈術、雷遁、風遁、
  查克拉/忍術/體術/八門遁甲、死氣之火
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


def split_label(text):
    """'欄位：值' → ('欄位', '值')；無冒號 → (None, text)。"""
    m = re.match(r'^([^：:]+)[：:]\s*(.*)$', text)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    return None, text


def strip_label(text):
    label, value = split_label(text)
    return value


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
        self.cover = {}

    def b(self, n):
        return self.blocks[n - 1]

    def l(self, n):
        return self.lines[n - 1]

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
LABEL_RE = re.compile(r'^([^：:]{1,12})[：:]\s*(.*)$')
LABELS = {
    '關鍵字': 'keywords', '專業': 'profession', '威力值': 'power',
    '價格': 'price', '動作': 'action', '能耗': 'cost', '消耗': 'cost',
    '成分': 'components', '射程': 'range', '距離': 'range',
    '目標': 'target', '範圍': 'area', '持續': 'duration',
    '描述': 'text', '效果': 'effect', '增幅': 'effect',
    '升階': 'effect', '研發': 'effect',
    '特殊': 'note', '被動': 'effect', '例': 'note', '例子': 'note',
    '本質': 'note',
}
# 原文中這些標籤是「附加句」，合併時保留原文前綴（含冒號與原空白）
PRESERVE_PREFIX = {'增幅', '升階', '研發', '特殊', '被動', '例', '例子', '本質'}


def find_name(pg, name, lo, hi):
    for n in range(lo, hi + 1):
        ln = pg.l(n)
        if not ln:
            continue
        first = ln[0]
        if first == name or first.startswith(name + '：') or first.startswith(name + ':'):
            return n
    raise AssertionError((pg.rel, 'skill not found', name, lo, hi))


def parse_skill(pg, name, start, end, tails=()):
    """回傳 (groups, heading_rest)。groups 依原文順序。"""
    first = pg.l(start)[0]
    heading_rest = None
    if first == name:
        body_start = 1
    elif first.startswith(name + '：') or first.startswith(name + ':'):
        heading_rest = first[len(name) + 1:].strip()
        body_start = 1
    else:
        raise AssertionError((pg.rel, 'bad heading', name, first))

    groups = []
    cur = None
    tail = False
    for n in range(start, end + 1):
        lines = pg.l(n)
        if n == start:
            lines = lines[body_start:]
        if tail:
            if lines:
                cur['paras'].append(' '.join(lines))
            continue
        buf = []
        i = 0
        entered = False
        while i < len(lines):
            line = lines[i]
            m = LABEL_RE.match(line)
            if m and m.group(1).strip() in LABELS:
                if buf and cur is not None:
                    cur['paras'].append(' '.join(buf))
                    buf = []
                lab = m.group(1).strip()
                val = m.group(2).strip()
                prefix = line[:m.start(2)] if lab in PRESERVE_PREFIX else ''
                cur = {'label': lab, 'field': LABELS[lab],
                       'prefix': prefix, 'had_val': bool(val), 'paras': []}
                groups.append(cur)
                if val:
                    cur['paras'].append(val)
                if lab in tails:
                    tail = True
                    rest = lines[i + 1:]
                    if rest:
                        cur['paras'].append(' '.join(rest))
                    entered = True
                    break
            else:
                buf.append(line)
            i += 1
        if not entered and buf and cur is not None:
            cur['paras'].append(' '.join(buf))
    assert groups, (pg.rel, 'no labels', name)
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
    return [gval(g) for g in groups if g['field'] == field and gval(g)]


def mk_skill(name, level=None, price=None, branch=None, action=None, cost=None,
             dc=None, range_=None, area=None, target=None, duration=None,
             text=None, effect=None, note=None, prerequisite=None, produces=None,
             keywords=None, profession=None, power=None, components=None):
    it = {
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
    for k, v in (('keywords', keywords), ('profession', profession),
                 ('power', power), ('components', components)):
        if v is not None:
            it[k] = v
    return it


def build_skill(pg, name, start, end, level=None, tails=()):
    groups, heading_rest = parse_skill(pg, name, start, end, tails)
    vals = {}
    for f in ('price', 'action', 'cost', 'range', 'area', 'target', 'duration',
              'keywords', 'profession', 'power', 'components'):
        got = gather(groups, f)
        assert len(got) <= 1, (pg.rel, name, f, got)
        vals[f] = got[0] if got else None
    text_parts = []
    if heading_rest:
        text_parts.append(heading_rest)
    text_parts += gather(groups, 'text')
    text = join(text_parts)
    effect = join(gather(groups, 'effect'))
    note = join(gather(groups, 'note'))
    price = vals['price']
    lv = level if level is not None else infer_level(price)
    return mk_skill(
        name=name, level=lv, price=price,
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


def build_skill_list(pid, name, rel, names, page_title=False, tails=None):
    tails = tails or {}
    pg = Page(rel)
    title = name
    start_block = 1
    if page_title:
        assert len(pg.l(1)) >= 1
        title = pg.b(1)
        pg.mark(1, 1, 'section title')
        start_block = 2
    starts = []
    cur = start_block
    for nm in names:
        s = find_name(pg, nm, cur, len(pg.blocks))
        starts.append(s)
        cur = s + 1
    items = []
    for i, (nm, s) in enumerate(zip(names, starts)):
        e = starts[i + 1] - 1 if i + 1 < len(starts) else len(pg.blocks)
        pg.mark(s, e, 'skill:' + nm)
        items.append(build_skill(pg, nm, s, e, tails=tails.get(nm, ())))
    data = doc(pid, name, rel, None, None, None, '',
               [skills_section(title, items)])
    return pg, data


# ---------------------------------------------------------------------------
# 忍術概述（prose）
# ---------------------------------------------------------------------------
def build_ninjutsu_overview():
    pid, name, rel = 'nengliangchi_忍術概述', '忍術概述', '查克拉/忍術/忍術概述'
    pg = Page(rel)
    assert len(pg.blocks) == 4, len(pg.blocks)
    assert pg.b(1) == '忍術', pg.b(1)
    essence = strip_label(pg.b(2))
    assert pg.b(2).startswith('本質'), pg.b(2)
    text = join([pg.b(3), pg.b(4)])
    pg.mark(1, 1, 'prose title')
    pg.mark(2, 2, 'essence')
    pg.mark(3, 4, 'prose')
    data = doc(pid, name, rel, essence, None, None, '',
               [prose_section('忍術', text)])
    return pg, data


# ---------------------------------------------------------------------------
# 八門遁甲（summary + prose + 8 門）
# ---------------------------------------------------------------------------
def build_hachimon():
    pid, name, rel = 'nengliangchi_八門遁甲', '八門遁甲', '查克拉/忍術/體術/八門遁甲'
    pg = Page(rel)
    assert pg.b(1) == '八門遁甲', pg.b(1)
    pg.mark(1, 1, 'section title')
    label, summary = split_label(pg.b(2))
    assert label == '描述', pg.b(2)[:20]
    pg.mark(2, 2, 'summary')
    label, special = split_label(pg.b(3))
    assert label == '特殊', pg.b(3)[:20]
    pg.mark(3, 3, 'prose:特殊')
    names = ['第一門', '第二門', '第三門', '第四門', '第五門', '第六門',
             '第七門', '第八門']
    starts = []
    cur = 4
    for nm in names:
        s = find_name(pg, nm, cur, len(pg.blocks))
        starts.append(s)
        cur = s + 1
    items = []
    for i, (nm, s) in enumerate(zip(names, starts)):
        e = starts[i + 1] - 1 if i + 1 < len(starts) else len(pg.blocks)
        pg.mark(s, e, 'skill:' + nm)
        items.append(build_skill(pg, nm, s, e))
    data = doc(pid, name, rel, None, None, None, summary, [
        prose_section('特殊', special),
        skills_section('八門遁甲', items),
    ])
    return pg, data


# ---------------------------------------------------------------------------
# 死氣之火（本體頁：prose + 可買用法 skills；原文无單項標價 → price null）
# ---------------------------------------------------------------------------
DEAD_FIRE_LEVELS = [
    ('D', 15, 84, ['大空之火', '嵐之火', '雨之火', '晴之火', '雷之火',
                   '霧之火', '雲之火']),
    ('C', 85, 149, ['大空之火', '嵐之火', '雨之火', '晴之火', '雷之火',
                    '霧之火', '雲之火']),
    ('B', 150, 202, ['大空之火', '嵐之火', '雨之火', '晴之火', '雷之火',
                     '霧之火', '雲之火']),
    ('A', 203, 277, ['大空之火', '嵐之火', '雨之火', '晴之火', '雷之火',
                     '電磁屏障', '雷之角', '霧之火', '雲之火']),
]


def build_dead_fire():
    pid, name, rel = 'nengliangchi_死氣之火', '死氣之火', '死氣之火'
    pg = Page(rel)
    assert pg.strays and len(pg.strays) == 1, pg.strays
    # summary：頁首導言（block 1 含標題行）＋「描述：」本文
    pg.mark(1, 1, 'summary')
    pg.mark(3, 3, 'summary')
    assert pg.b(3).startswith('描述'), pg.b(3)[:20]
    summary = join([pg.b(1), strip_label(pg.b(3))])
    # oncePrice：原文頁首購買價格（多級並列，原樣照錄）
    assert pg.b(2).startswith('購買死氣之火的 價格爲'), pg.b(2)
    once_price = strip_label(pg.b(2))
    pg.mark(2, 2, 'oncePrice')
    # 本體規則：block 4-12；parse_strays 錨段為 block 11，stray 緊接其後
    stray = pg.stray_texts[0]
    assert pg.strays[0][0] == 11, pg.strays[0]
    rules = join([pg.b(n) for n in range(4, 12)] + [stray] + [pg.b(12)])
    pg.mark(4, 12, 'prose:死氣之火規則')
    pg.mark_stray(0, 'prose:死氣之火規則')
    t_basic, b_basic = split_label(pg.b(13))
    assert t_basic == '死氣之火的基礎用法', t_basic
    pg.mark(13, 13, 'prose:死氣之火的基礎用法')
    t_rec, b_rec = split_label(pg.b(14))
    assert t_rec == '死氣之火的恢復', t_rec
    pg.mark(14, 14, 'prose:死氣之火的恢復')
    sections = [
        prose_section('死氣之火規則', rules),
        prose_section(t_basic, b_basic),
        prose_section(t_rec, b_rec),
    ]
    for lv, head, hi, names in DEAD_FIRE_LEVELS:
        assert pg.l(head)[0] == '%s 級死氣之火' % lv, pg.l(head)
        pg.mark(head, head, 'level heading')
        starts = []
        cur = head + 1
        for nm in names:
            s = find_name(pg, nm, cur, hi)
            starts.append(s)
            cur = s + 1
        items = []
        for i, (nm, s) in enumerate(zip(names, starts)):
            e = starts[i + 1] - 1 if i + 1 < len(starts) else hi
            pg.mark(s, e, 'skill:%s:%s' % (lv, nm))
            items.append(build_skill(pg, nm, s, e, level=lv))
        sections.append(skills_section('%s 級死氣之火' % lv, items))
    data = doc(pid, name, rel, None, None, once_price, summary, sections)
    return pg, data


# ---------------------------------------------------------------------------
# 頁面配置
# ---------------------------------------------------------------------------
NINJUTSU_NAMES = [
    '封火法印', '變化術', '分身術', '倍化之術', '忍法・爪合',
    '忍法 - 創造再生', '醫療忍術', '定身術', '五行封印/解印', '舌齒黏酸',
    '封邪法印', '四象封印', '幻龍九封盡', '大蛇丸流替身術', '螺旋丸',
    '飛雷神之術',
]
DOTON_NAMES = ['土遁・土流大河', '土遁・心中斬首之術', '土遁・土流壁',
               '土遁・土龍彈', '土遁・黃泉沼']
SUITON_NAMES = [
    '水遁・水鮫彈之術', '水遁 - 水飴拿原', '水遁・鐵炮彈', '水遁・水分身',
    '水遁・霧隱術', '水遁 - 豪水腕之術', '水遁・水陣壁', '水遁 - 水牢之術',
    '水遁・爆水衝波', '水遁・水龍彈', '水遁・大鮫彈之術',
    '水遁・大瀑布之術',
]
KATON_NAMES = [
    '火遁·豪火球之術', '火遁·鳳仙火之術', '火遁·蛤蟆油焰彈',
    '火遁·龍火之術', '火遁·頭刻苦', '火遁·火龍炎彈', '火遁．豪火滅卻',
]
TSUINJUTSU_NAMES = [
    '鐵臂蛤蟆', '蛤蟆嘴束縛術', '通靈術・蛤蟆文太', '通靈術・蛤蟆健',
    '通靈術・蛤蟆廣', '通靈術・蛞蝓', '通靈術・猿魔',
]
RAITON_NAMES = [
    '千鳥千本', '雷遁·黑斑差', '雷遁·僞暗', '忍體術 - 雷遁護體',
    '雷遁 - 千鳥', '雷遁·千鳥流', '雷遁-麒麟',
]
FUTON_NAMES = ['風遁・真空玉', '風遁・鐮鼬', '風遁・壓害']


def build_doton():
    return build_skill_list('nengliangchi_土遁', '土遁', '查克拉/忍術/土遁',
                            DOTON_NAMES, page_title=True)


def build_ninjutsu():
    return build_skill_list('nengliangchi_忍術', '忍術', '查克拉/忍術/忍術',
                            NINJUTSU_NAMES,
                            tails={'飛雷神之術': ('研發',)})


def build_suiton():
    return build_skill_list('nengliangchi_水遁', '水遁', '查克拉/忍術/水遁',
                            SUITON_NAMES)


def build_katon():
    return build_skill_list('nengliangchi_火遁', '火遁', '查克拉/忍術/火遁',
                            KATON_NAMES)


def build_tsuinjutsu():
    return build_skill_list('nengliangchi_通靈術', '通靈術',
                            '查克拉/忍術/通靈術', TSUINJUTSU_NAMES,
                            page_title=True)


def build_raiton():
    return build_skill_list('nengliangchi_雷遁', '雷遁', '查克拉/忍術/雷遁',
                            RAITON_NAMES)


def build_futon():
    return build_skill_list('nengliangchi_風遁', '風遁', '查克拉/忍術/風遁',
                            FUTON_NAMES, page_title=True)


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
                assert re.fullmatch(r'[DCBAS]{1,2}\+\d+',
                                    it['price'].translate(FULLWIDTH).replace(' ', '')), it
                assert it['level'] == infer_level(it['price']), it
            for f in META_FIELDS:
                v = it.get(f)
                if v:
                    assert v in ' '.join(hay), (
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
    ('nengliangchi_土遁', build_doton),
    ('nengliangchi_忍術', build_ninjutsu),
    ('nengliangchi_忍術概述', build_ninjutsu_overview),
    ('nengliangchi_水遁', build_suiton),
    ('nengliangchi_火遁', build_katon),
    ('nengliangchi_通靈術', build_tsuinjutsu),
    ('nengliangchi_雷遁', build_raiton),
    ('nengliangchi_風遁', build_futon),
    ('nengliangchi_八門遁甲', build_hachimon),
    ('nengliangchi_死氣之火', build_dead_fire),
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
            'coverage': pg.coverage_rows(),
        }
        results.append(rec)
        print('built', pid, {k: v for k, v in rec.items()
                             if k not in ('coverage', 'summary')})
    print('TOTAL', len(results))
    with io.open(os.path.join(os.environ.get('TEMP', '.'),
                              'nengliangchi_e2_stats.json'),
                 'w', encoding='utf-8', newline='\n') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
