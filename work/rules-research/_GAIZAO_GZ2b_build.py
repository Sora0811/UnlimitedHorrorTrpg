# -*- coding: utf-8 -*-
"""GZ2b 建檔：科技本質改造 11 檔 → data/gaizao/<id>.json

玩家文字一律取自原文 blocks（build.rule_digest.parse_blocks），
md-v2 只用於互證；欄位文字除指定前綴外不重整、不改字。
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R  # noqa: E402

SRC = '資源/改造/科技本質改造/'
OUT = os.path.join(ROOT, 'data', 'gaizao')
MD = os.path.join(ROOT, 'md-v2', '資源', '改造', '科技本質改造')

# ---------------------------------------------------------------------------
# 共用工具
# ---------------------------------------------------------------------------
SEG_RE = re.compile(r'^([^：:。，]{1,14})[：:]\s*(.*)$')
END_PUNCT = '。！？：；…」』）】”'


def clean(t):
    # parse_blocks 保留 HTML 原始換行；原文換行只是排版，合併為一個空格。
    return re.sub(r'[ \t]*[\r\n]+[ \t]*', ' ', t).strip()


def load(name):
    raw = [t for _, _, t in R.parse_blocks(SRC + name)]
    return raw, [clean(t) for t in raw]


def segs(raw):
    """把原文段切成 (標籤, 值)：行首「短標籤：」起新段，續行以空格接回。"""
    out = []
    cur = None
    buf = []
    for ln in raw.splitlines():
        s = ln.strip()
        if not s:
            continue
        m = SEG_RE.match(s)
        if m:
            if cur is not None or buf:
                out.append((cur or '', ' '.join(buf)))
            cur = m.group(1).strip()
            buf = [m.group(2).strip()]
        else:
            if cur is None:
                cur = ''
            buf.append(s)
    if cur is not None or buf:
        out.append((cur or '', ' '.join(buf)))
    return out


def J(*parts):
    """把原文小段接成一串：句末標點後分段（\\n\\n），斷句處以空格合併。"""
    out = ''
    for p in parts:
        p = (p or '').strip()
        if not p:
            continue
        if not out:
            out = p
        elif out[-1] in END_PUNCT or out.endswith('...'):
            out += '\n\n' + p
        else:
            out += ' ' + p
    return out


def strip_label(text, label):
    pat = r'^\s*' + re.escape(label) + r'\s*[：:]\s*'
    out, n = re.subn(pat, '', text, count=1)
    assert n == 1, (label, text[:80])
    return out


def infer_level(price):
    if not price:
        return None
    m = re.match(r'^\s*(AA|S|A|B|C|D)\s*\+', price)
    return m.group(1) if m else None


def parse_traits(s):
    """原文「特性：」句 → [{name, rank}]。相容 ， / 、 / 空白 三種分隔。"""
    s = s.strip().rstrip('。')
    out = []
    for chunk in re.split(r'[，]', s):
        chunk = chunk.strip()
        if not chunk:
            continue
        pieces = [chunk]
        if '、' in chunk and re.search(r'）\s*、', chunk):
            pieces = [x.strip() for x in chunk.split('、') if x.strip()]
        for pc in pieces:
            # 「先鋒老兵 靈能兄弟會（三特性）」這種以空白分隔的寫法
            if ' ' in pc and re.search(r'\S+\s+\S+（[^（）]+）$', pc):
                toks = pc.split()
                if len(toks) > 1:
                    pieces2 = toks
                else:
                    pieces2 = [pc]
            else:
                pieces2 = [pc]
            for raw in pieces2:
                m = re.match(r'^(.+?)\s*（([^（）]+)）$', raw)
                if m:
                    out.append({'name': m.group(1).strip(), 'rank': m.group(2).strip()})
                else:
                    out.append({'name': raw.strip(), 'rank': '無'})
    return out


def add_row(levels, branch, level, label, price, attrs, traits, special, text,
            trees=None, pool=None):
    r = {
        'level': level,
        'label': label,
        'price': price,
        'pool': pool,
        'trees': list(trees or []),
        'traits': traits,
        'special': special,
        'text': text,
    }
    if attrs is not None:
        r['attributes'] = attrs
    if branch is not None:
        r['branch'] = branch
    levels.append(r)


def add_block(levels, fd, branch, level, label, price, attrs, traits, special, text,
              feats, trees=None, pool=None):
    """加一個等級列並登記其特性文字（feats: name -> text）；名稱集合必須與特性一致。"""
    add_row(levels, branch, level, label, price, attrs, traits, special, text,
            trees=trees, pool=pool)
    names = [t['name'] for t in traits]
    assert set(feats) == set(names), (level, branch, sorted(set(feats) ^ set(names)))
    for n in names:
        fd[(branch, level, n)] = feats[n]


def ordered_features(levels, fd):
    out = []
    used = set()
    for r in levels:
        for t in r['traits']:
            key = (r.get('branch'), r['level'], t['name'])
            assert key in fd, ('missing feature', key)
            it = {'name': t['name'], 'level': r['level'], 'rank': t['rank'], 'text': fd[key]}
            if r.get('branch'):
                it['branch'] = r['branch']
            out.append(it)
            used.add(key)
    assert len(used) == len(fd) == len(out), (len(used), len(fd), len(out))
    return out


def skill_item(name, price, level, branch, meta, desc, effect, prerequisite=None,
               note=None):
    def nz(v):
        return v if v not in ('', None) else None
    return {
        'name': name,
        'level': level,
        'price': nz(price),
        'branch': branch,
        'prerequisite': nz(prerequisite),
        'action': nz(meta.get('動作')),
        'cost': nz(meta.get('能耗') or meta.get('消耗')),
        'range': nz(meta.get('射程')),
        'area': nz(meta.get('範圍')),
        'target': nz(meta.get('目標')),
        'duration': nz(meta.get('持續')),
        'text': '\n\n'.join(x for x in desc if (x or '').strip()) or None,
        'effect': '\n\n'.join(x for x in effect if (x or '').strip()) or None,
        'note': nz(note),
    }


SKILL_META = ('動作', '能耗', '消耗', '射程', '範圍', '目標', '持續')


def parse_skill(r, name, start, end, branch):
    """掃描一個技能（含專屬道具）的 block 範圍；名字、價格、meta、描述、效果。"""
    price = None
    meta = {}
    desc = []
    effect = []
    prereq = None
    note = None
    mode = None
    for n in range(start, end + 1):
        for lab, val in segs(r[n - 1]):
            if n == start and (lab == '' and val == name):
                continue
            if lab == name and re.match(r'^(AA|S|A|B|C|D)\s*\+', val or ''):
                # 「強化： D+1000」：名稱行本身就是價格欄
                price = val
                mode = None
            elif lab == '價格':
                price = val
                mode = None
            elif lab in SKILL_META:
                meta[lab] = val
                mode = None
            elif lab in ('前提', '前置'):
                prereq = val
                mode = None
            elif lab == '描述':
                desc.append(val)
                mode = 'desc'
            elif lab == '效果':
                effect.append(val)
                mode = 'effect'
            elif lab == '特殊':
                note = val
                mode = None
            elif lab == '特性':
                effect.append('特性：' + val)
                mode = 'effect'
            else:
                if lab:
                    # 其他標籤（本質/分類/盔甲基本屬性/助動/...）記入效果欄
                    effect.append(lab + '：' + val)
                    mode = 'effect'
                elif mode == 'effect' or mode is None:
                    effect.append(val)
                elif mode == 'desc':
                    desc.append(val)
    return skill_item(name, price, infer_level(price), branch, meta, desc, effect,
                      prerequisite=prereq, note=note)


# ---------------------------------------------------------------------------
# 1. 星際陸戰隊（110 blocks）
# ---------------------------------------------------------------------------
def build_star():
    r, b = load('星際陸戰隊')
    assert len(b) == 110, len(b)

    def F(n):
        return dict(segs(r[n - 1]))

    levels, fd = [], {}

    # D 級
    traits = parse_traits(F(8)['特性'])
    add_block(levels, fd, None, 'D', 'D 級：星際陸戰隊新兵', F(4)['價格'],
              F(5)['屬性'], traits, F(9)['特殊'], strip_label(b[9], '描述'),
              {
                  '信仰導向': F(15)['信仰導向'],
                  '偵察兵': F(11)['偵察兵'],
                  '毀滅者': F(12)['毀滅者'],
                  '突擊戰士': F(13)['突擊戰士'],
                  '灰獵手': F(14)['灰獵手'],
                  '戰團風格': J(F(16)['戰團風格'], b[16], b[17], b[18]),
              }, trees=[])

    # C 級：血天使
    add_block(levels, fd, '血天使', 'C', 'C 級', F(21)['價格'],
              F(24)['屬性'], parse_traits(F(25)['特性']), F(25)['特殊'],
              strip_label(b[25], '描述'),
              {
                  '基因種子改造': F(26)['基因種子改造'],
                  '“而他們將無所畏懼”': F(27)['“而他們將無所畏懼”'],
                  '血紅飢渴': F(27)['血紅飢渴'],
                  '靈能兄弟會': F(28)['靈能兄弟會'],
              })
    # C 級：黑暗聖殿武士
    add_block(levels, fd, '黑暗聖殿武士', 'C', 'C 級', F(21)['價格'],
              F(29)['屬性'], parse_traits(F(30)['特性']), F(30)['特殊'],
              strip_label(b[30], '描述'),
              {
                  '基因種子改造': F(32)['基因種子改造'],
                  '“而他們將無所畏懼”': F(33)['“而他們將無所畏懼”'],
                  '正義狂熱': F(33)['正義狂熱'],
                  '憎恨巫術': F(33)['憎恨巫術'],
              })
    # C 級：太空野狼
    add_block(levels, fd, '太空野狼', 'C', 'C 級', F(21)['價格'],
              F(35)['屬性'], parse_traits(F(36)['特性']), F(36)['特殊'],
              strip_label(b[36], '描述'),
              {
                  '基因種子改造': F(37)['基因種子改造'],
                  '“而他們將無所畏懼”': F(37)['“而他們將無所畏懼”'],
                  '芬里斯的掠食者': F(37)['芬里斯的掠食者'],
              })

    # B 級：血天使
    add_block(levels, fd, '血天使', 'B', 'B 級', F(38)['價格'],
              F(42)['屬性'], parse_traits(F(43)['特性']), F(43)['特殊'], None,
              {
                  '毀滅者！': F(43)['毀滅者！'],
                  '天使降臨': F(43)['天使降臨'],
                  '不怕疼': F(44)['不怕疼'],
                  '靈巧移動': F(45)['靈巧移動'],
              })
    # B 級：黑暗聖殿武士
    add_block(levels, fd, '黑暗聖殿武士', 'B', 'B 級', F(38)['價格'],
              F(47)['屬性'], parse_traits(F(48)['特性']), F(48)['特殊'], None,
              {
                  '毀滅者！': F(48)['毀滅者！'],
                  '無憫、無悔、無懼': F(48)['無憫、無悔、無懼'],
                  '滲透': F(49)['滲透'],
                  '絕不留情': F(49)['絕不留情'],
              })
    # B 級：太空野狼
    add_block(levels, fd, '太空野狼', 'B', 'B 級', F(38)['價格'],
              F(51)['屬性'], parse_traits(F(52)['特性']), F(53)['特殊'],
              F(53)['描述'],
              {
                  '毀滅者！': F(54)['毀滅者！'],
                  '反擊': F(54)['反擊'],
                  '職稱': J(F(55)['職稱'], b[55]),
              })
    # B 級：灰騎士（精神力天賦路線）
    add_block(levels, fd, '灰騎士', 'B', 'B 級', F(38)['價格'],
              F(58)['屬性'],
              [{'name': '先鋒老兵', 'rank': '無'},
               {'name': '靈能兄弟會', 'rank': '三特性'}],
              F(60)['特殊'],
              J(b[56], F(60)['描述']),
              {
                  '先鋒老兵': F(61)['先鋒老兵'],
                  '靈能兄弟會': J(F(62)['靈能兄弟會'], b[62],
                                   *[b[k - 1] for k in range(64, 87)]),
              })

    # A 級：血天使
    add_block(levels, fd, '血天使', 'A', 'A 級', F(88)['價格'],
              F(92)['屬性'], parse_traits(F(93)['特性']), F(94)['特殊'], None,
              {
                  '戰團榮耀': F(94)['戰團榮耀'],
                  '死從天降': F(95)['死從天降'],
                  '鮮血儀式': J(F(96)['鮮血儀式'], b[96]),
                  '智庫館長': F(98)['智庫館長'],
              })
    # A 級：黑暗聖殿武士
    add_block(levels, fd, '黑暗聖殿武士', 'A', 'A 級', F(88)['價格'],
              F(99)['屬性'], parse_traits(F(100)['特性']), F(100)['特殊'],
              F(100)['描述'],
              {
                  '領袖擊殺': F(102)['領袖擊殺'],
                  '帝皇的榮耀至上': F(102)['帝皇的榮耀至上'],
                  '黑劍': F(103)['黑劍'],
                  '污穢者不可活': F(104)['污穢者不可活'],
              })
    # A 級：太空野狼
    add_block(levels, fd, '太空野狼', 'A', 'A 級', F(88)['價格'],
              F(105)['屬性'], parse_traits(F(105)['特性']), F(105)['特殊'], None,
              {
                  '傳奇': F(105)['傳奇'],
                  '戰爭誓言': F(106)['戰爭誓言'],
                  '狼王指揮官': F(107)['狼王指揮官'],
                  '智庫館長': F(108)['智庫館長'],
              })
    # A 級：灰騎士
    add_block(levels, fd, '灰騎士', 'A', 'A 級', F(88)['價格'],
              F(109)['屬性'], parse_traits(F(109)['特性']), F(109)['特殊'],
              F(109)['描述'],
              {
                  '庇護': F(109)['庇護'],
                  '泰坦使者': F(109)['泰坦使者'],
                  '迅捷打擊': F(110)['迅捷打擊'],
                  '信仰以爲盾': F(110)['信仰以爲盾'],
              })

    features = ordered_features(levels, fd)
    data = {
        'schema': 'uhtrpg-resource/1',
        'id': 'gaizao_星際陸戰隊',
        'type': '改造',
        'name': '星際陸戰隊',
        'source': SRC + '星際陸戰隊',
        'essence': F(1)['本質'],
        'prerequisite': None,
        'oncePrice': None,
        'summary': strip_label(b[1], '描述'),
        'sections': [
            {'kind': 'levels', 'title': '主體等級', 'rows': levels},
            {'kind': 'features', 'title': '特性詳述', 'items': features},
            {'kind': 'prose', 'title': '無盡遠征', 'text': F(101)['無盡遠征']},
            {'kind': 'prose', 'title': '等級提升', 'text': J(b[21], b[22], b[38], b[39], b[88], b[89])},
        ],
        'notes': [],
    }
    covered = set(range(1, 111))
    return data, covered


# ---------------------------------------------------------------------------
# 2. 星際戰甲（208 blocks）
# ---------------------------------------------------------------------------
def star_armor_skill(r, name, start, end, branch):
    # 與 parse_skill 相同，但星際戰甲技能沒有「前提」「特性」欄。
    return parse_skill(r, name, start, end, branch)


def build_warframe():
    r, b = load('星際戰甲')
    assert len(b) == 208, len(b)

    def F(n):
        return dict(segs(r[n - 1]))

    levels, fd = [], {}
    traits = parse_traits(F(13)['特性'])
    add_block(levels, fd, None, 'D', 'D 級', F(3)['價格'], F(10)['屬性'],
              traits, F(14)['特殊'], None,
              {'天諾戰甲': J(F(15)['天諾戰甲'], b[15], b[16], b[17], b[18])},
              trees=[F(12)['技能樹']])
    features = ordered_features(levels, fd)

    attachments = [
        {'name': '劍刃風暴 - 聖劍', 'relation': '戰甲',
         'text': J(*[b[k - 1] for k in range(19, 29)])},
        {'name': '電閃雷霆-伏特', 'relation': '戰甲', 'text': b[28]},
        {'name': '鋼鐵堡壘 - 狂野犀牛', 'relation': '戰甲',
         'text': J(*[b[k - 1] for k in range(30, 40)])},
        {'name': '煉獄焚塵 - 永恆烈焰', 'relation': '戰甲',
         'text': J(*[b[k - 1] for k in range(40, 49)])},
        {'name': '絕對零度 - 冰雪寒霜', 'relation': '戰甲',
         'text': J(*[b[k - 1] for k in range(49, 57)])},
    ]

    specs = [
        ('戰甲性能提升', 58, 66, '星際戰甲通用技能樹'),
        ('折光致盲', 68, 77, '聖劍戰甲技能樹'),
        ('凌光標槍', 78, 87, '聖劍戰甲技能樹'),
        ('靜電釋放', 89, 93, '伏特戰甲技能樹'),
        ('疾風迅雷', 94, 103, '伏特戰甲技能樹'),
        ('嵐盾護體', 104, 113, '伏特戰甲技能樹'),
        ('電閃雷鳴', 114, 125, '伏特戰甲技能樹'),
        ('超級防護', 127, 132, '狂野犀牛戰甲技能樹'),
        ('征戰號角', 133, 142, '狂野犀牛戰甲技能樹'),
        ('犀牛踐踏', 143, 152, '狂野犀牛戰甲技能樹'),
        ('驚懼熱浪', 154, 164, '永恆烈焰戰甲技能樹'),
        ('無盡火海', 165, 174, '永恆烈焰戰甲技能樹'),
        ('極寒冰浪', 176, 185, '冰雪寒霜戰甲技能樹'),
        ('寒冰護罩', 186, 198, '冰雪寒霜戰甲技能樹'),
        ('極凍雪崩', 199, 208, '冰雪寒霜戰甲技能樹'),
    ]
    skills = [star_armor_skill(r, *s) for s in specs]
    for k in range(16, 209):
        pass

    data = {
        'schema': 'uhtrpg-resource/1',
        'id': 'gaizao_星際戰甲',
        'type': '改造',
        'name': '星際戰甲',
        'source': SRC + '星際戰甲',
        'essence': strip_label(b[1], '本質'),
        'prerequisite': None,
        'oncePrice': None,
        'summary': J(strip_label(b[3], '描述'), b[4], b[5], b[6]),
        'sections': [
            {'kind': 'levels', 'title': '主體等級', 'rows': levels},
            {'kind': 'features', 'title': '特性詳述', 'items': features},
            {'kind': 'skills', 'title': '技能樹', 'items': skills},
            {'kind': 'attachments', 'title': '天諾戰甲', 'items': attachments},
            {'kind': 'prose', 'title': '特殊', 'text': strip_label(b[7], '特殊')},
        ],
        'notes': [],
    }
    return data, set(range(1, 209))


# ---------------------------------------------------------------------------
# 3. 特甲兒童訓練（128 blocks）
# ---------------------------------------------------------------------------
def build_tokkou():
    r, b = load('特甲兒童訓練')
    assert len(b) == 128, len(b)

    def F(n):
        return dict(segs(r[n - 1]))

    levels, fd = [], {}
    traits = parse_traits(F(12)['特性'])
    add_block(levels, fd, None, 'B', '空中機動型特甲兒童', F(9)['價格'],
              F(10)['屬性'], traits, F(14)['特殊'], None,
              {
                  '機裝疊加': F(15)['機裝疊加'],
                  '機器內核': F(16)['機器內核'],
                  '空戰改造': F(17)['空戰改造'],
                  '磷晶翼': J(F(18)['磷晶翼（Feder）'], b[18]),
                  '飾耳': F(20)['飾耳（ohr）'],
              }, trees=[F(13)['技能樹']])
    features = ordered_features(levels, fd)

    specs = [
        ('傳送塔定位端子', 22, 28),
        ('大型部件定位端子', 29, 35),
        ('幻想機關定位端子', 36, 41),
        ('人格改變程序', 42, 49),
        ('空中機動型特甲兒童 戰鬥姿態', 50, 55),
        ('迫擊手（Mortar）特甲', 56, 61),
        ('迫擊手', 69, 75),
        ('爆破手（Bomber）特甲', 76, 82),
        ('爆破手', 98, 105),
        ('截擊手（Supriser）特甲', 106, 111),
        ('截擊手', 122, 128),
    ]
    skills = [parse_skill(r, nm, a, z, '技能樹') for nm, a, z in specs]

    attachments = [
        {'name': '灼刃', 'relation': '專用武器', 'text': J(*[b[k - 1] for k in range(62, 69)])},
        {'name': '機雷束', 'relation': '專用武器', 'text': J(*[b[k - 1] for k in range(83, 90)])},
        {'name': '火焰噴射器', 'relation': '專用武器', 'text': J(*[b[k - 1] for k in range(90, 98)])},
        {'name': '12.7mm超導式重機槍', 'relation': '專用武器',
         'text': J(*[b[k - 1] for k in range(112, 122)])},
    ]

    data = {
        'schema': 'uhtrpg-resource/1',
        'id': 'gaizao_特甲兒童訓練',
        'type': '改造',
        'name': '特甲兒童訓練',
        'source': SRC + '特甲兒童訓練',
        'essence': strip_label(b[1], '本質'),
        'prerequisite': F(11)['前提'],
        'oncePrice': None,
        'summary': J(strip_label(b[2], '描述'), b[3], b[4], b[5], b[6]),
        'sections': [
            {'kind': 'levels', 'title': '主體等級', 'rows': levels},
            {'kind': 'features', 'title': '特性詳述', 'items': features},
            {'kind': 'skills', 'title': '技能樹', 'items': skills},
            {'kind': 'attachments', 'title': '專用武器', 'items': attachments},
            {'kind': 'prose', 'title': '全名', 'text': b[0]},
        ],
        'notes': [],
    }
    return data, set(range(1, 129))


# ---------------------------------------------------------------------------
# 4. 逆生命樹程序體：機殼（122 blocks）
# ---------------------------------------------------------------------------
def build_qli():
    r, b = load('逆生命樹程序體：機殼')
    assert len(b) == 122, len(b)

    def F(n):
        return dict(segs(r[n - 1]))

    levels, fd = [], {}

    LBL = {'D': b[6], 'C': b[30], 'B': b[56], 'A': b[79], 'S': b[100]}

    def branch(name, level, label, price, attr_n, traits_n, special_n, desc_n,
               feats, desc_extra=()):
        add_block(levels, fd, name, level, LBL[level], price, F(attr_n)['屬性'],
                  parse_traits(F(traits_n)['特性']), F(special_n)['特殊'],
                  J(strip_label(b[desc_n - 1], '描述'), *desc_extra), feats)

    # D
    branch('機殼工具－醜惡（ Qliphort Scout ）', 'D', 'D 級', 'D+500', 9, 10, 11, 12,
           {'機械之手': J(F(13)['機械之手'], *[b[k - 1] for k in range(14, 21)])})
    branch('機殼彙編器－不安定（ Qliphort Monolith ）', 'D', 'D 級', 'D+500', 22, 25, 26, 27,
           {'數據解析': F(29)['數據解析'], '數據應用': F(30)['數據應用']})
    # C
    branch('機殼基因組－貪慾（ Qliphort Helix ）', 'C', 'C 級', 'C+1000', 33, 35, 36, 37,
           {'數據顯示': J(F(38)['數據顯示'], *[b[k - 1] for k in range(39, 50)])})
    branch('機殼磁盤－無感動（ Qliphort Disk ）', 'C', 'C 級', 'C+1000', 51, 53, 54, 55,
           {'儲存提升': b[55]}, desc_extra=(b[55],))
    # B
    branch('機殼存取－殘酷（ Qliphort Cephalopod ）', 'B', 'B 級', 'B+2000', 59, 61, 62, 63,
           {'超級偵查': F(64)['超級偵查'],
            '數據登錄': J(F(65)['數據登錄'], b[65], b[66], b[67])})
    branch('機殼檔案－色慾（ Qliphort Carrier ）', 'B', 'B 級', 'B+2000', 70, 72, 73, 74,
           {'數據修改': J(F(75)['數據修改'], b[75]),
            '數據投影': J(F(77)['數據投影'], b[77], b[78])})
    # A
    branch('機殼殼層－拒絕（ Qliphort Shell ）', 'A', 'A 級', 'A+4000', 82, 84, 85, 86,
           {'阻礙力場': F(87)['阻礙力場'], '機械骨肉': b[87], '構裝體': F(89)['構裝體']})
    branch('機殼別名－愚鈍（ Qliphort Stealth ）', 'A', 'A 級', 'A+4000', 91, 93, 94, 95,
           {'複製粘貼': F(96)['複製粘貼'],
            '刪除文件': J(F(97)['刪除文件'], b[97], b[98], b[99])})
    # S：標題列本身含「描述："
    sky = strip_label(b[101], '描述')
    add_block(levels, fd, sky, 'S', LBL['S'], 'S+8000', F(103)['屬性'],
              parse_traits(F(105)['特性']), F(106)['特殊'], J(b[106], b[107]),
              {'人工大腦': F(109)['人工大腦'], '無神論': F(110)['無神論'],
               '弱點喪失': F(111)['弱點喪失'], '堅固意志': F(112)['堅固意志']})
    towers = b[112]
    add_block(levels, fd, towers, 'S', LBL['S'], 'S+8000', F(114)['屬性'],
              parse_traits(F(116)['特性']), F(117)['特殊'],
              J(strip_label(b[117], '描述'), b[118]),
              {'智上無雙': F(120)['智上無雙'], '超級免疫': F(121)['超級免疫'],
               '幻想終結': F(122)['幻想終結']})

    features = ordered_features(levels, fd)
    data = {
        'schema': 'uhtrpg-resource/1',
        'id': 'gaizao_逆生命樹程序體：機殼',
        'type': '改造',
        'name': '逆生命樹程序體：機殼',
        'source': SRC + '逆生命樹程序體：機殼',
        'essence': strip_label(b[1], '本質'),
        'prerequisite': None,
        'oncePrice': None,
        'summary': '',
        'sections': [
            {'kind': 'levels', 'title': '主體等級', 'rows': levels},
            {'kind': 'features', 'title': '特性詳述', 'items': features},
            {'kind': 'prose', 'title': '描述', 'text': J(b[2], b[3])},
            {'kind': 'prose', 'title': '特殊', 'text': J(b[4], b[5])},
        ],
        'notes': [],
    }
    return data, set(range(1, 123))


# ---------------------------------------------------------------------------
# 5. 崩源體 Bugster（51 blocks）
# ---------------------------------------------------------------------------
def unbracket(s):
    return s.strip()[1:-1] if s.strip().startswith('【') and s.strip().endswith('】') else s.strip()


def build_bugster():
    r, b = load('崩源體 Bugster')
    assert len(b) == 51, len(b)

    def F(n):
        return dict(segs(r[n - 1]))

    levels, fd = [], {}
    traits = parse_traits(F(8)['特性'])
    add_block(levels, fd, None, '一次性', '一次性改造', F(2)['價格'], None, traits,
              F(9)['特殊'], None,
              {'超凡體質': F(10)['超凡體質'],
               '怪人態': J(F(11)['怪人態'], *[b[k - 1] for k in range(12, 22)])},
              trees=[F(7)['技能樹']])
    features = ordered_features(levels, fd)

    games = [
        (24, [25], [26, 27]),
        (28, [29], [30, 31]),
        (32, [33], [34, 35]),
        (36, [37], [38, 39]),
        (40, [41, 42, 43, 44, 45], [46, 47]),
        (48, [49], [50, 51]),
    ]
    skills = []
    for nb, db, eb in games:
        name = b[nb - 1]
        skills.append(skill_item(
            name, 'C+1000', 'C', '技能樹', {},
            [strip_label(b[db[0] - 1], '描述')] + [b[k - 1] for k in db[1:]],
            [b[k - 1] for k in eb]))

    data = {
        'schema': 'uhtrpg-resource/1',
        'id': 'gaizao_崩源體 Bugster',
        'type': '改造',
        'name': '崩源體 Bugster',
        'source': SRC + '崩源體 Bugster',
        'essence': strip_label(b[2], '本質'),
        'prerequisite': None,
        'oncePrice': F(2)['價格'],
        'summary': J(strip_label(b[3], '描述'), b[4], b[5]),
        'sections': [
            {'kind': 'levels', 'title': '一次性', 'rows': levels},
            {'kind': 'features', 'title': '特性詳述', 'items': features},
            {'kind': 'skills', 'title': '技能樹', 'items': skills},
            {'kind': 'prose', 'title': '技能樹', 'text': b[22]},
        ],
        'notes': [],
    }
    return data, set(range(1, 52))


# ---------------------------------------------------------------------------
# 6. 強殖裝甲（83 blocks）
# ---------------------------------------------------------------------------
def build_guyver():
    r, b = load('強殖裝甲')
    assert len(b) == 83, len(b)

    def F(n):
        return dict(segs(r[n - 1]))

    levels, fd = [], {}
    traits = parse_traits(F(6)['特性'])
    add_block(levels, fd, None, 'A', b[2], F(4)['價格'], None, traits,
              F(7)['特殊'], None,
              {'凱普': J(*[b[k - 1] for k in range(8, 57)])})
    add_row(levels, None, 'AA', '巨人殖裝', 'AA+12000', None, [], None,
            J(*[b[k - 1] for k in range(58, 84)]))
    features = ordered_features(levels, fd)
    data = {
        'schema': 'uhtrpg-resource/1',
        'id': 'gaizao_強殖裝甲',
        'type': '改造',
        'name': '強殖裝甲',
        'source': SRC + '強殖裝甲',
        'essence': strip_label(b[1], '本質'),
        'prerequisite': None,
        'oncePrice': None,
        'summary': '',
        'sections': [
            {'kind': 'levels', 'title': '主體等級', 'rows': levels},
            {'kind': 'features', 'title': '特性詳述', 'items': features},
            {'kind': 'prose', 'title': '升級', 'text': F(57)['升級']},
        ],
        'notes': [],
    }
    return data, set(range(1, 84))


# ---------------------------------------------------------------------------
# 7. 蒼色騎士（160 blocks）
# ---------------------------------------------------------------------------
def build_blassreiter():
    r, b = load('蒼色騎士')
    assert len(b) == 160, len(b)

    def F(n):
        return dict(segs(r[n - 1]))

    levels, fd = [], {}
    traits = parse_traits(F(27)['特性'])
    add_block(levels, fd, None, '一次性', '納米機器膠囊', F(22)['價格'],
              F(23)['屬性'], traits, F(28)['特殊'],
              J(strip_label(b[24], '描述'), b[25]),
              {
                  '原始力量': F(29)['原始力量'],
                  '環境適應': F(30)['環境適應'],
                  '戰鬥形態': J(F(31)['戰鬥形態'], b[31], b[32], b[33]),
              }, trees=[])
    features = ordered_features(levels, fd)

    specs = [
        ('變身增強', 37, 40, '變身增強'),
        ('超級裝甲', 41, 46, '超級裝甲'),
        ('第一級', 48, 52, '融合能力'),
        ('第二級', 53, 57, '融合能力'),
        ('噴射孔', 59, 64, '武器能力'),
        ('強化', 85, 86, '武器能力'),
        ('特殊武器', 87, 98, '特殊武器'),
        ('義肢', 99, 105, '義肢'),
        ('伸縮義肢', 106, 111, '義肢'),
        ('強健義肢', 112, 116, '義肢'),
        ('第一級', 118, 121, '複數義肢'),
        ('第二級', 122, 125, '複數義肢'),
        ('力場防護罩', 127, 131, '能量盾'),
        ('防護盾牌', 132, 135, '能量盾'),
        ('第一級', 138, 143, '高速'),
        ('第二級', 144, 149, '高速'),
        ('第三級', 150, 155, '高速'),
        ('懸浮', 156, 160, '懸浮'),
    ]
    skills = [parse_skill(r, nm, a, z, br) for nm, a, z, br in specs]

    attachments = [
        {'name': '高能劍', 'relation': '噴射孔', 'text': J(*[b[k - 1] for k in range(65, 71)])},
        {'name': '高能鞭', 'relation': '噴射孔', 'text': J(*[b[k - 1] for k in range(71, 78)])},
        {'name': '能量彈', 'relation': '噴射孔', 'text': J(*[b[k - 1] for k in range(78, 85)])},
    ]

    data = {
        'schema': 'uhtrpg-resource/1',
        'id': 'gaizao_蒼色騎士',
        'type': '改造',
        'name': '蒼色騎士',
        'source': SRC + '蒼色騎士',
        'essence': strip_label(b[1], '本質'),
        'prerequisite': F(21)['前提'],
        'oncePrice': F(22)['價格'],
        'summary': J(strip_label(b[2], '描述'), *b[3:17]),
        'sections': [
            {'kind': 'levels', 'title': '一次性', 'rows': levels},
            {'kind': 'features', 'title': '特性詳述', 'items': features},
            {'kind': 'skills', 'title': '技能樹', 'items': skills},
            {'kind': 'attachments', 'title': '噴射孔武器', 'items': attachments},
            {'kind': 'prose', 'title': '特別', 'text': J(strip_label(b[17], '特別'), b[18])},
            {'kind': 'prose', 'title': '技能樹', 'text': b[34]},
            {'kind': 'prose', 'title': '高速', 'text': b[136]},
            {'kind': 'prose', 'title': '原名', 'text': b[0]},
        ],
        'notes': [],
    }
    return data, set(range(1, 161))


# ---------------------------------------------------------------------------
# 8. 機械戰警（12 blocks）
# ---------------------------------------------------------------------------
def build_robocop():
    r, b = load('機械戰警')
    assert len(b) == 12, len(b)

    def F(n):
        return dict(segs(r[n - 1]))

    levels, fd = [], {}
    traits = parse_traits(F(7)['特性'])
    label = b[0]
    add_block(levels, fd, None, '一次性', label, F(2)['價格'], F(6)['屬性'], traits,
              F(8)['特殊'], None,
              {'負荷裝甲': F(9)['負荷裝甲'], '腦控芯片': F(10)['腦控芯片'],
               '鋼鐵身軀': F(11)['鋼鐵身軀'], '加值改變': F(12)['加值改變']})
    features = ordered_features(levels, fd)
    data = {
        'schema': 'uhtrpg-resource/1',
        'id': 'gaizao_機械戰警',
        'type': '改造',
        'name': '機械戰警',
        'source': SRC + '機械戰警',
        'essence': strip_label(b[2], '本質'),
        'prerequisite': None,
        'oncePrice': F(2)['價格'],
        'summary': J(strip_label(b[3], '描述'), b[4]),
        'sections': [
            {'kind': 'levels', 'title': '一次性', 'rows': levels},
            {'kind': 'features', 'title': '特性詳述', 'items': features},
        ],
        'notes': [],
    }
    return data, set(range(1, 13))


# ---------------------------------------------------------------------------
# 9. 機裝少女改造（22 blocks）
# ---------------------------------------------------------------------------
def build_girl():
    r, b = load('機裝少女改造')
    assert len(b) == 22, len(b)

    def F(n):
        return dict(segs(r[n - 1]))

    levels, fd = [], {}
    add_block(levels, fd, None, 'C', 'C級', 'C+1000', F(7)['屬性'],
              parse_traits(F(8)['特性']), F(9)['特殊'], None,
              {'機甲召來': F(10)['機甲招來'], '機裝蒸着': F(11)['機裝蒸着']})
    add_block(levels, fd, None, 'B', 'B級', 'B+2000', F(13)['屬性'],
              parse_traits(F(14)['特性']), F(15)['特殊'], None,
              {'機甲防禦': F(16)['機甲防禦']})
    add_block(levels, fd, None, 'A', 'A級', 'A+4000', F(18)['屬性'],
              parse_traits(F(19)['特性']), F(20)['特殊'], None,
              {'機動激鬥': F(21)['機動激鬥'], '超載驅動': F(22)['超載驅動']})
    features = ordered_features(levels, fd)
    data = {
        'schema': 'uhtrpg-resource/1',
        'id': 'gaizao_機裝少女改造',
        'type': '改造',
        'name': '機裝少女改造',
        'source': SRC + '機裝少女改造',
        'essence': strip_label(b[1], '本質'),
        'prerequisite': None,
        'oncePrice': None,
        'summary': '',
        'sections': [
            {'kind': 'levels', 'title': '主體等級', 'rows': levels},
            {'kind': 'features', 'title': '特性詳述', 'items': features},
            {'kind': 'prose', 'title': '描述', 'text': J(b[2], b[3], b[4])},
        ],
        'notes': [],
    }
    return data, set(range(1, 23))


# ---------------------------------------------------------------------------
# 10. 獵戶座計劃斯巴達人體強化手術（129 blocks）
# ---------------------------------------------------------------------------
def build_spartan():
    r, b = load('獵戶座計劃斯巴達人體強化手術')
    assert len(b) == 129, len(b)

    def F(n):
        return dict(segs(r[n - 1]))

    levels, fd = [], {}
    traits = parse_traits(F(6)['特性'])
    add_block(levels, fd, None, '一次性', b[0], F(3)['價格'], F(4)['屬性'], traits,
              F(7)['特殊'], None,
              {'加值轉換': F(9)['加值轉換'], '斯巴達不死': F(10)['斯巴達不死！'],
               '結束戰鬥': F(11)['結束戰鬥']},
              trees=[F(5)['技能樹']])
    features = ordered_features(levels, fd)

    specs = [
        ('“雷神之錘”核能動力裝甲', 12, 28),
        ('能量護盾插件', 29, 37),
        ('EMP力場插件', 38, 43),
        ('科塔娜雷神之錘動力鎧甲人工智能插件', 44, 54),
        ('雷神之錘-6 盔甲的韌體程序改造', 55, 75),
        ('科塔娜-智庫長模板強化', 76, 89),
        ('雷神之錘-6 盔甲的韌體程序改造', 90, 111),
        ('廣域多頻譜戰場複合探測器', 112, 121),
        ('隱形力場發生器', 122, 129),
    ]
    skills = [parse_skill(r, nm, a, z, None) for nm, a, z in specs]

    data = {
        'schema': 'uhtrpg-resource/1',
        'id': 'gaizao_獵戶座計劃斯巴達人體強化手術',
        'type': '改造',
        'name': '獵戶座計劃斯巴達人體強化手術',
        'source': SRC + '獵戶座計劃斯巴達人體強化手術',
        'essence': strip_label(b[1], '本質'),
        'prerequisite': None,
        'oncePrice': F(3)['價格'],
        'summary': strip_label(b[7], '描述'),
        'sections': [
            {'kind': 'levels', 'title': '一次性', 'rows': levels},
            {'kind': 'features', 'title': '特性詳述', 'items': features},
            {'kind': 'skills', 'title': '“斯巴達人體強化手術”專屬物品', 'items': skills},
        ],
        'notes': [],
    }
    return data, set(range(1, 130))


# ---------------------------------------------------------------------------
# 11. 艦娘改造（137 blocks）
# ---------------------------------------------------------------------------
def build_kanmusu():
    r, b = load('艦娘改造')
    assert len(b) == 137, len(b)

    def F(n):
        return dict(segs(r[n - 1]))

    def sp(n):
        v = F(n)['特殊']
        return None if v == '無' else v

    levels, fd = [], {}
    # D 驅逐艦改造
    add_block(levels, fd, None, 'D', '驅逐艦改造', 'D+500', F(6)['屬性'],
              parse_traits(F(7)['特性']), sp(9), strip_label(b[4], '描述'),
              {'加值轉換': F(10)['加值轉換'], '水上單位': F(12)['水上單位'],
               '艦娘訓練': F(13)['艦娘訓練Ⅰ']},
              trees=[F(8)['技能樹']])
    # C 巡洋艦改造
    add_block(levels, fd, None, 'C', '巡洋艦改造', 'C+1000', F(16)['屬性'],
              parse_traits(F(17)['特性']), sp(19), strip_label(b[14], '描述'),
              {'加值轉換': F(20)['加值轉換'], '戰艦炮擊': F(21)['戰艦炮擊'],
               '艦娘訓練Ⅱ': F(22)['艦娘訓練Ⅱ']},
              trees=[F(18)['技能']])
    # B 戰列巡洋艦改造
    add_block(levels, fd, '戰列巡洋艦改造', 'B', '戰列巡洋艦改造', 'B+2000',
              F(26)['屬性'], parse_traits(F(27)['特性']), sp(29),
              strip_label(b[29], '描述'),
              {'加值轉換': F(31)['加值轉換'], '炮塔加裝': F(32)['炮塔加裝']},
              trees=[F(28)['技能']])
    # B 輕航改造
    add_block(levels, fd, '輕航改造', 'B', '輕航改造', 'B+2000', F(34)['屬性'],
              parse_traits(F(35)['特性']), sp(37), strip_label(b[37], '描述'),
              {'加值轉換': F(39)['加值轉換'],
               '碧藍航母': J(F(40)['碧藍航母'], b[40], b[41], b[42])},
              trees=[F(36)['技能']])
    # A 戰列艦改造
    add_block(levels, fd, '戰列艦改造', 'A', '戰列艦改造', 'A+4000',
              F(47)['屬性'], parse_traits(F(48)['特性']), sp(50),
              strip_label(b[50], '描述'),
              {'加值轉換': F(52)['加值轉換'],
               '鋼鐵巨獸的吐息': F(53)['鋼鐵巨獸的吐息']}, trees=[])
    levels[-1]['note'] = '前提：' + F(46)['前提']
    # A 正航改造
    add_block(levels, fd, '正航改造', 'A', '正航改造', 'A+4000', F(56)['屬性'],
              parse_traits(F(57)['特性']), sp(59), strip_label(b[59], '描述'),
              {'加值轉換': F(61)['加值轉換'], '空中鐵騎': F(62)['空中鐵騎']}, trees=[])
    levels[-1]['note'] = '前提：' + F(55)['前提']
    features = ordered_features(levels, fd)

    specs = [
        ('發射魚雷', 64, 69, None),
        ('緊急回 避', 70, 74, None),
        ('側翼掩護', 75, 80, None),
        ('防空彈幕', 81, 84, None),
        ('燃燒彈', 86, 89, None),
        ('穿甲彈', 90, 93, None),
        ('魚雷連射', 94, 98, None),
        ('鉚接至上', 101, 104, '通用技能'),
        ('鐵甲無敵', 105, 108, '通用技能'),
        ('蒸汽動力', 109, 115, '通用技能'),
        ('多就是好', 117, 121, '戰巡技能'),
        ('口徑即爲正義', 122, 126, '戰巡技能'),
        ('魚雷機', 128, 132, '輕航技能'),
        ('強化艦載機', 133, 137, '輕航技能'),
    ]
    skills = [parse_skill(r, nm, a, z, br) for nm, a, z, br in specs]

    data = {
        'schema': 'uhtrpg-resource/1',
        'id': 'gaizao_艦娘改造',
        'type': '改造',
        'name': '艦娘改造',
        'source': SRC + '艦娘改造',
        'essence': strip_label(b[1], '本質'),
        'prerequisite': F(46)['前提'] + '\n' + F(55)['前提'],
        'oncePrice': None,
        'summary': '',
        'sections': [
            {'kind': 'levels', 'title': '主體等級', 'rows': levels},
            {'kind': 'features', 'title': '特性詳述', 'items': features},
            {'kind': 'skills', 'title': '艦娘強化技能樹', 'items': skills},
            {'kind': 'prose', 'title': '描述', 'text': b[2]},
            {'kind': 'prose', 'title': '戰列巡洋艦改造 / 輕航改造', 'text': b[23]},
            {'kind': 'prose', 'title': '重型設備', 'text': F(11)['重型設備']},
        ],
        'notes': [],
    }
    return data, set(range(1, 138))


# ---------------------------------------------------------------------------
# registry / dump
# ---------------------------------------------------------------------------
BUILDERS = [
    ('星際陸戰隊', build_star),
    ('星際戰甲', build_warframe),
    ('特甲兒童訓練', build_tokkou),
    ('逆生命樹程序體：機殼', build_qli),
    ('崩源體 Bugster', build_bugster),
    ('強殖裝甲', build_guyver),
    ('蒼色騎士', build_blassreiter),
    ('機械戰警', build_robocop),
    ('機裝少女改造', build_girl),
    ('獵戶座計劃斯巴達人體強化手術', build_spartan),
    ('艦娘改造', build_kanmusu),
]


def dump(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


def main():
    only = set(sys.argv[1:])
    for name, fn in BUILDERS:
        if only and name not in only:
            continue
        data, covered = fn()
        path = os.path.join(OUT, data['id'] + '.json')
        dump(path, data)
        secs = data['sections']
        counts = {k: 0 for k in ('levels', 'features', 'skills', 'attachments', 'prose')}
        for s in secs:
            k = s['kind']
            counts[k] = counts.get(k, 0) + len(s.get('rows', s.get('items', []))) if k != 'prose' else counts.get(k, 0) + 1
        print('wrote', data['id'], counts, 'summary', len(data['summary'] or ''))
        if covered:
            print('   covered blocks:', len(covered))


if __name__ == '__main__':
    main()
