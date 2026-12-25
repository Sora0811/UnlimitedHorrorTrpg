# -*- coding: utf-8 -*-
"""Agent A：CO指揮官 / 戰士 / 九劍宗師 特例轉換（v6 REG + 原文逐段）。"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R  # noqa: E402

OUT = os.path.join(ROOT, 'data', 'title')
SOURCES = {
    'CO指揮官': '資源/稱號/技巧類/CO指揮官',
    '戰士': '資源/稱號/戰士類/戰士',
    '九劍宗師': '資源/稱號/戰士類/九劍宗師',
}
PRICES = {'D': 'D+1000', 'C': 'C+2000', 'B': 'B+4000', 'A': 'A+8000', 'AA': 'AA+12000', 'S': 'S+16000'}


def norm(s):
    return re.sub(r'\s+', ' ', str(s or '')).strip()


def build_maps(name):
    blocks = R.parse_blocks(SOURCES[name])
    pm = {str(i): norm(t) for i, off, t in blocks}
    strays = R.parse_strays(SOURCES[name])
    sm = {f'{a}+{b}': norm(t) for a, b, pos, t in strays}
    return blocks, pm, sm


def join(pm, keys, sm=None):
    out = []
    for k in keys:
        if k in pm:
            out.append(pm[k])
        elif sm and k in sm:
            out.append(sm[k])
        else:
            raise KeyError(k)
    return '\n\n'.join(out)


def strip_prefix(t, label):
    t = norm(t)
    for sep in ('：', ':'):
        if t.startswith(label + sep):
            return t[len(label) + 1:].strip()
    return t


def trait_list(spec):
    """'移動格擋，強力格擋，盾牌嫺熟（雙特性）' -> [{'name','rank'}]"""
    out = []
    for part in re.split(r'[，,]', spec or ''):
        part = part.strip()
        if not part or part in ('無', '—'):
            continue
        m = re.match(r'^(.*?)(?:（([^（）]*)）)?$', part)
        nm, rk = m.group(1).strip(), (m.group(2) or '').strip()
        if nm:
            out.append({'name': nm, 'rank': rk or '無'})
    return out


def dump(name, d):
    p = os.path.join(OUT, f'title_{name}.json')
    with io.open(p, 'w', encoding='utf-8') as f:
        f.write(json.dumps(d, ensure_ascii=False, indent=2))
        f.write('\n')
    n = {}
    for s in d['sections']:
        n[s['kind']] = n.get(s['kind'], 0) + len(s.get('rows', s.get('items', [])))
    print('WROTE', p, n)


# --------------------------------------------------------------------------- CO
def build_co():
    name = 'CO指揮官'
    blocks, pm, sm = build_maps(name)

    def P(*keys):
        return join(pm, keys, sm)

    main_rows = []
    for lv, keys in (('D', ['4', '5']), ('C', ['7', '8', '9']), ('B', ['11', '12']),
                     ('A', ['14', '15', '15+1']), ('AA', ['17', '18', '19'])):
        main_rows.append({
            'level': lv, 'label': f'{lv} 級', 'price': PRICES[lv],
            'pool': None, 'trees': ['CO 風格'] if lv == 'D' else [],
            'traits': [], 'special': None, 'text': P(*keys), 'branch': None,
        })

    # 風格 = (名稱, 陣營, [段落鍵])；第一段以「名稱：」開頭
    styles = [
        ('平原羣豹', '紅色恆星', ['23', '24', '25']),
        ('治癒之光', '紅色恆星', ['26', '27', '28']),
        ('閃耀新星', '紅色恆星', ['29', '30', '30+1']),
        ('衝鋒戰車', '紅色恆星', ['31', '32', '33']),
        ('步兵進行曲', '紅色恆星', ['34', '35']),
        ('戰場商人', '紅色恆星', ['36']),
        ('幸運之星', '紅色恆星', ['37']),
        ('獨眼孤狼', '藍色月亮', ['39', '40', '41']),
        ('金融風暴', '藍色月亮', ['42', '42+1', '42+2']),
        ('冬日之花', '藍色月亮', ['43', '44', '45']),
        ('剛毅武士', '黃色彗星', ['47', '47+1', '48']),
        ('偵察之眼', '黃色彗星', ['49', '50', '51']),
        ('閃電突擊', '黃色彗星', ['52', '53', '53+1']),
        ('神風特攻', '黃色彗星', ['54', '54+1', '54+2']),
        ('翱翔雄鷹', '綠色大地', ['56', '56+1', '57']),
        ('深海巨鯊', '綠色大地', ['58', '58+1', '58+2']),
        ('大地猛獸', '綠色大地', ['59', '59+1', '59+2']),
        ('鋼鐵堡壘', '綠色大地', ['60', '61', '62']),
        ('荊棘花叢', '黑洞軍團', ['64', '65', '66']),
        ('叢林蟒蛇', '黑洞軍團', ['67', '68', '69']),
        ('暗黑風暴', '黑洞軍團', ['70', '70+1', '70+2']),
        ('死亡隕石', '黑洞軍團', ['71', '72']),
        ('末日閃電', '黑洞軍團', ['73', '74']),
    ]
    style_rows = []
    for sname, faction, keys in styles:
        parts = [strip_prefix(pm[keys[0]], sname)]
        parts += [sm.get(k) or pm[k] for k in keys[1:]]
        txt = '\n\n'.join(parts)
        if sname in ('死亡隕石', '末日閃電'):
            lv, price = 'A', 'B+3000'
        else:
            lv, price = 'D–A', 'D+500／DD+1000／C+2000／B+3000'
        style_rows.append({
            'level': lv, 'label': sname, 'price': price,
            'pool': None, 'trees': [], 'traits': [], 'special': None,
            'text': txt, 'branch': faction,
        })

    matrix = {
        'kind': 'matrix', 'title': 'CO 等級→風格上限矩陣',
        'headers': ['稱號等級', '可擁有風格數', '陣營上限', '起效規則', '星槽與能力'],
        'rows': [
            ['D', '2', '1（同一陣營）', '每個場景開始前選定 1 個生效；一旦選擇，場景結束後都不能切換', '僅 CO 能力'],
            ['C', '3', '2', '同上', '所選風格升至 C；小星槽、CO POWER'],
            ['B', '4', '3', '同上', '所選風格升至 B；大星槽、SUPER POWER'],
            ['A', '5', '4', '場景開始前選 2 個（仍只 1 個起效），可花 1 迅捷動作切換成另一個風格', '所選風格升至 A'],
            ['AA', '無限制', '無限制', '同上', 'TAG POWER（須 2 個 A 級風格的大星槽皆達上限）'],
        ],
    }

    d = {
        'schema': 'uhtrpg-resource/1', 'id': 'title_CO指揮官', 'type': '稱號', 'name': 'CO指揮官',
        'source': SOURCES[name], 'essence': None, 'prerequisite': None, 'oncePrice': None,
        'summary': P('2'),
        'sections': [
            {'kind': 'levels', 'title': '主體等級', 'rows': main_rows},
            {'kind': 'prose', 'title': 'CO 風格', 'text': P('21')},
            matrix,
            {'kind': 'levels', 'title': 'CO 風格（陣營分支）', 'rows': style_rows},
        ],
    }
    dump(name, d)


# --------------------------------------------------------------------------- 戰士
def parse_skills_generic(blocks, start_page, sm=None):
    """通用：名稱段後接「價格：」；回傳 skills 與 tree/level 狀態。"""
    skills = []
    cur = None
    tree = None
    level = None
    for k, (i, off, raw) in enumerate(blocks):
        if i < start_page:
            continue
        t = norm(raw)
        nxt = norm(blocks[k + 1][2]) if k + 1 < len(blocks) else ''
        m_tree = re.match(r'^(.*技能樹)：$', t)
        if m_tree:
            if cur:
                cur['_end'] = blocks[k - 1][0]
                cur = None
            tree = m_tree.group(1)
            continue
        m_lv = re.match(r'^(AA|S|A|B|C|D)\s*級：?$', t)
        if m_lv:
            if cur:
                cur['_end'] = blocks[k - 1][0]
                cur = None
            level = m_lv.group(1)
            continue
        if nxt.startswith('價格：'):
            if cur:
                cur['_end'] = blocks[k - 1][0]
            cur = {'name': t, 'level': level, 'tree': tree, '_start': i, '_end': i,
                   '_last': None, '_fields': {}, '_extra': {}, '_quote': None}
            skills.append(cur)
            continue
        m_f = re.match(r'^(價格|動作|能耗|射程|目標|範圍|持續|描述|效果|特殊)：\s*(.*)$', t)
        if cur is None and m_f and m_f.group(1) == '價格' and sm:
            # 破甲打擊：名稱在游離文字 p103+1，價格段 p104
            nm = sm.get(f'{i - 1}+1')
            if nm:
                cur = {'name': nm, 'level': level, 'tree': tree, '_start': i - 1, '_end': i,
                       '_last': None, '_fields': {}, '_extra': {}, '_quote': None}
                skills.append(cur)
        if cur is None:
            continue
        if m_f:
            lab, val = m_f.group(1), m_f.group(2).strip()
            cur['_last'] = lab
            if lab == '特殊':
                cur['_extra'][lab] = val
            else:
                cur['_fields'][lab] = val
        else:
            # 續段：接在最後一個欄位後
            lab = cur['_last']
            if lab == '特殊':
                cur['_extra']['特殊'] = (cur['_extra'].get('特殊', '') + '\n\n' + t).strip()
            else:
                cur['_fields'][lab] = (cur['_fields'].get(lab, '') + '\n\n' + t).strip()
    if cur:
        cur['_end'] = blocks[-1][0]
    return skills


def build_warrior():
    name = '戰士'
    blocks, pm, sm = build_maps(name)

    def P(*keys):
        return join(pm, keys, sm)

    # 路線等級
    route_rows = [
        ('D', '防護戰', ' D 級和 C 級防護戰技能樹， D 級戰士通用技能樹', '移動格擋，強力格擋，盾牌嫺熟（雙特性）', '23', ['24', '25', '26']),
        ('D', '武器戰', ' D 級和 C 級武器戰技能樹， D 級戰士通用技能樹', '武器大師（雙特性），精通衝鋒', '31', ['32', '33']),
        ('D', '狂暴戰', ' D 級和 C 級狂暴戰技能樹， D 級戰士通用技能樹', '雙持武器（雙特性），狂野姿態（雙特性）', '38', ['39', '40']),
        ('C', '防護戰', ' B 級防護戰技能樹， C 級戰士通用技能樹， D 級武器戰技能樹', '盾牌衝鋒，加強防護，超級格擋，身經百戰', None, ['45', '46', '47', '48']),
        ('C', '武器戰', ' B 級武器戰技能樹， C 級戰士通用技能樹， D 級狂暴戰技能樹', '超量武器（雙特性），全壘打，武器大師', None, ['52', '53', '54']),
        ('C', '狂暴戰', ' B 級狂暴戰技能樹， C 級戰士通用技能樹， D 級防護戰技能樹', '渴血狂怒，狂暴姿態（雙特性），撕裂傷口', None, ['58', '59', '60']),
    ]
    rows, feats = [], []
    rankmap = {}
    for lv, branch, trees_s, traits_s, desc_p, feat_ps in route_rows:
        traits = trait_list(traits_s)
        trees = [x.strip() for x in re.split(r'[，,]', trees_s.strip()) if x.strip()]
        rows.append({
            'level': lv, 'label': f'{lv} 級', 'price': None,
            'pool': '怒火' if lv == 'D' else None, 'trees': trees,
            'traits': traits, 'special': None,
            'text': strip_prefix(P(desc_p), '描述') if desc_p else None,
            'branch': branch,
        })
        for t in traits:
            rankmap[(lv, t['name'])] = t['rank']
        for fp in feat_ps:
            raw = norm(pm[fp])
            nm = raw.split('：', 1)[0].strip()
            txt = strip_prefix(raw, nm)
            feats.append({
                'name': nm, 'level': lv, 'rank': rankmap.get((lv, nm), '無'),
                'text': txt, 'ref': f'p{fp}',
            })

    # skills
    sk = parse_skills_generic(blocks, 64, sm)
    assert len(sk) == 27, len(sk)
    groups = {}
    for it in sk:
        f = it['_fields']
        ex = it['_extra']
        rec = {
            'name': it['name'], 'level': it['level'], 'price': f.get('價格'),
            'branch': it['tree'], 'action': f.get('動作'), 'cost': f.get('能耗'),
            'range': f.get('射程'), 'area': f.get('範圍'), 'target': f.get('目標'),
            'duration': f.get('持續'),
            'text': strip_prefix(f.get('描述'), '描述') if f.get('描述') else None,
            'effect': f.get('效果'),
            'note': ('特殊：' + ex['特殊']) if ex.get('特殊') else None,
            'ref': f"p{it['_start']}" if it['_start'] == it['_end'] else f"p{it['_start']}–p{it['_end']}",
        }
        if rec['name'] == '風暴之錘':
            rec['produces'] = '風暴之錘'
        if rec['name'] == '破甲打擊':
            rec['ref'] = 'p103+1、p104–p112'
        groups.setdefault(it['tree'], []).append(rec)

    order = ['戰士通用技能樹', '防護戰技能樹', '武器戰技能樹', '狂暴戰技能樹']
    sk_secs = [{'kind': 'skills', 'title': t, 'branch': t, 'items': groups[t]} for t in order]

    attachment = {
        'kind': 'attachments', 'title': '附屬與生成物', 'items': [{
            'name': '風暴之錘', 'relation': '生成',
            'text': '風暴之錘視爲武器傷害 5L ，破甲 2 ，基本射程 20 米，擁有【魔法】【眩暈】【重投擲武器】特性。',
            'ref': 'p102',
        }],
    }

    d = {
        'schema': 'uhtrpg-resource/1', 'id': 'title_戰士', 'type': '稱號', 'name': '戰士',
        'source': SOURCES[name], 'essence': None, 'prerequisite': None, 'oncePrice': None,
        'summary': P('2'),
        'sections': [
            {'kind': 'prose', 'title': '引言', 'text': P('3', '4')},
            {'kind': 'prose', 'title': '怒火', 'text': P(*[str(i) for i in range(6, 17)])},
            {'kind': 'prose', 'title': '路線與技能樹', 'text': P('18', '41', '61', '62', '63')},
            {'kind': 'levels', 'title': '路線等級', 'rows': rows},
            {'kind': 'features', 'title': '特性詳述', 'items': feats},
            *sk_secs,
            attachment,
        ],
    }
    dump(name, d)


# --------------------------------------------------------------------------- 九劍宗師
JIAN_SCHOOLS = ['鐵心', '石龍', '白鴉', '漠風', '鋼魂', '暮日', '虔心', '虎爪', '影手']

JIAN_BRANCH_LEVELS = {
    '軍道之劍': {
        'D': ('15', '16'), 'C': ('21', '22'), 'B': ('25', '26'), 'A': ('29', '30'), 'S': ('33', '34'),
    },
}
# 其餘由明確表驅動
JIAN_FEATURES = [
    ('軍道之劍', 'D', '準備招式', ['16', '17'], 'p16–p17'),
    ('軍道之劍', 'D', '所知架勢', ['18'], 'p18'),
    ('軍道之劍', 'D', '適應性武器', ['19'], 'p19'),
    ('軍道之劍', 'C', '直覺閃避', ['22'], 'p22'),
    ('軍道之劍', 'C', '透析戰鬥', ['23'], 'p23'),
    ('軍道之劍', 'B', '狡猾戰鬥', ['26'], 'p26'),
    ('軍道之劍', 'B', '戰鬥技巧', ['27'], 'p27'),
    ('軍道之劍', 'A', '戰鬥掌控', ['30'], 'p30'),
    ('軍道之劍', 'A', '架勢掌握', ['31'], 'p31'),
    ('軍道之劍', 'S', '洞察戰術', ['34'], 'p34'),
    ('軍道之劍', 'S', '時間之島', ['35'], 'p35'),
    ('賢者之劍', 'D', '準備招式', ['41', '42'], 'p41–p42'),
    ('賢者之劍', 'D', '所知架勢', ['43'], 'p43'),
    ('賢者之劍', 'D', '靈活戰士', ['44'], 'p44'),
    ('賢者之劍', 'C', '流派專攻', ['47', '48', '49'], 'p47–p49'),
    ('賢者之劍', 'C', '快速行動', ['50'], 'p50'),
    ('賢者之劍', 'B', '反射閃避', ['53'], 'p53'),
    ('賢者之劍', 'B', '精通直覺閃避', ['54'], 'p54'),
    ('賢者之劍', 'A', '雙重強化', ['57'], 'p57'),
    ('賢者之劍', 'A', '應對勢', ['58'], 'p58'),
    ('賢者之劍', 'S', '完美表現', ['61'], 'p61'),
    ('賢者之劍', 'S', '九劍宗師', ['62'], 'p62'),
    ('天誅之劍', 'D', '準備招式', ['68', '69', '70', '71', '72'], 'p68–p72'),
    ('天誅之劍', 'D', '所知架勢', ['73'], 'p73'),
    ('天誅之劍', 'D', '心似鋼鐵', ['74', '75', '76'], 'p74–p76'),
    ('天誅之劍', 'D', '狂怒反擊', ['77'], 'p77'),
    ('天誅之劍', 'D', '不屈靈魂', ['78'], 'p78'),
    ('天誅之劍', 'C', '誠心之激流', ['81'], 'p81'),
    ('天誅之劍', 'C', '勇猛', ['82'], 'p82'),
    ('天誅之劍', 'B', '信仰斬擊', ['85', '86', '87'], 'p85–p87'),
    ('天誅之劍', 'B', '秩序之力', ['88'], 'p88'),
    ('天誅之劍', 'A', '頑強', ['91'], 'p91'),
    ('天誅之劍', 'A', '神聖充能', ['92'], 'p92'),
    ('天誅之劍', 'S', '勇氣', ['95'], 'p95'),
    ('天誅之劍', 'S', '神力湧動', ['96'], 'p96'),
]
JIAN_FREE = {
    ('軍道之劍', 'D'): ('15', ['鋼魂', '鐵心', '石龍', '虎爪', '白鴉']),
    ('軍道之劍', 'C'): ('21', ['鋼魂', '鐵心', '石龍', '虎爪', '白鴉']),
    ('軍道之劍', 'B'): ('25', ['鋼魂', '鐵心', '石龍', '虎爪', '白鴉']),
    ('軍道之劍', 'A'): ('29', ['鋼魂', '鐵心', '石龍', '虎爪', '白鴉']),
    ('軍道之劍', 'S'): ('33', ['鋼魂', '鐵心', '石龍', '虎爪', '白鴉']),
    ('賢者之劍', 'D'): ('40', ['漠風', '鋼魂', '暮日', '影手', '石龍', '虎爪']),
    ('賢者之劍', 'C'): ('46', ['漠風', '鋼魂', '暮日', '影手', '石龍', '虎爪']),
    ('賢者之劍', 'B'): ('52', ['漠風', '鋼魂', '暮日', '影手', '石龍', '虎爪']),
    ('賢者之劍', 'A'): ('56', ['漠風', '鋼魂', '暮日', '影手', '石龍', '虎爪']),
    ('賢者之劍', 'S'): ('60', ['漠風', '鋼魂', '暮日', '影手', '石龍', '虎爪']),
    ('天誅之劍', 'D'): ('67', ['虔心', '石龍', '白鴉']),
    ('天誅之劍', 'C'): ('80', ['虔心', '石龍', '白鴉']),
    ('天誅之劍', 'B'): ('84', ['虔心', '石龍', '白鴉']),
    ('天誅之劍', 'A'): ('90', ['虔心', '石龍', '白鴉']),
    ('天誅之劍', 'S'): ('94', ['虔心', '石龍', '白鴉']),
}


def parse_jian_skills(blocks):
    skills = []
    school = None
    level = None
    cur = None

    def is_type_line(t):
        return bool(re.match(r'^(鐵心|石龍|白鴉|漠風|鋼魂|暮日|虔心|虎爪|影手)派', t)) and len(t) < 40

    for k, (i, off, raw) in enumerate(blocks):
        if i < 97:
            continue
        t = norm(raw)
        nxt = norm(blocks[k + 1][2]) if k + 1 < len(blocks) else ''
        is_type = is_type_line(t)
        # 名稱段：下一段是類型行；關閉上一招、略過名稱段（由類型行時用前一段取名）
        if is_type_line(nxt):
            if cur:
                cur['_end'] = blocks[k - 1][0]
                cur = None
            continue
        if t == '技能樹：':
            continue
        m = re.match(r'^(鐵心|石龍|白鴉|漠風|鋼魂|暮日|虔心|虎爪|影手)：$', t)
        if m:
            if cur:
                cur['_end'] = blocks[k - 1][0]
                cur = None
            school = m.group(1)
            continue
        m = re.match(r'^(AA|S|A|B|C|D)\s*級$', t)
        if m:
            if cur:
                cur['_end'] = blocks[k - 1][0]
                cur = None
            level = m.group(1)
            continue
        if is_type:
            if cur:
                cur['_end'] = blocks[k - 1][0]
            nm_raw = norm(blocks[k - 1][2])
            nm = re.split(r'（', nm_raw)[0].strip()
            cur = {'name': nm, 'level': level, 'branch': school, 'type': t,
                   '_start': blocks[k - 1][0], '_end': i, 'fields': {}, 'effect': [],
                   'text': None}
            skills.append(cur)
            continue
        if cur is None:
            continue
        mf = re.match(r'^(發動時間|距離|目標|持續時間|範圍|區域)：\s*(.*)$', t)
        if mf:
            cur['fields'][mf.group(1)] = mf.group(2).strip()
            continue
        if t.startswith('“'):
            cur['text'] = (cur['text'] + '\n\n' + t) if cur['text'] else t
            continue
        cur['effect'].append(t)
    if cur:
        cur['_end'] = blocks[-1][0]
    return skills


def build_jian():
    name = '九劍宗師'
    blocks, pm, sm = build_maps(name)

    def P(*keys):
        return join(pm, keys, sm)

    branches = ['軍道之劍', '賢者之劍', '天誅之劍']
    rows = []
    by_branch = {}
    # renderer 的 featmap 只以 (level,name) 為鍵：三分支 D 級的「準備招式」「所知架勢」
    # 同名同級會互相覆蓋。僅這 6 項把 level 記為「分支 級」讓它們落到其他特性區，
    # 其餘 29 項仍用標準等級字母，內文直接顯示於各分支等級卡。
    from collections import Counter
    dupkeys = Counter((lv, nm) for _, lv, nm, _, _ in JIAN_FEATURES)
    dupkeys = {k for k, v in dupkeys.items() if v > 1}
    for branch, lv, nm, keys, ref in JIAN_FEATURES:
        raw = norm(pm[keys[0]])
        txt = strip_prefix(raw, nm)
        if len(keys) > 1:
            txt += '\n\n' + '\n\n'.join(norm(pm[x]) for x in keys[1:])
        lvlabel = f'{branch} {lv}' if (lv, nm) in dupkeys else lv
        by_branch.setdefault(branch, {}).setdefault(lv, []).append(
            {'name': nm, 'level': lvlabel, 'rank': '無', 'text': txt, 'ref': ref, 'branch': branch})

    for branch in branches:
        for lv in ['D', 'C', 'B', 'A', 'S']:
            feats = by_branch[branch][lv]
            free_p, free_schools = JIAN_FREE[(branch, lv)]
            rows.append({
                'level': lv, 'label': f'{lv} 級', 'price': None, 'pool': None,
                'trees': ['九劍技能樹'] if lv == 'D' else [],
                'traits': [{'name': f['name'], 'rank': '無'} for f in feats],
                'special': pm[free_p],
                'text': None, 'branch': branch,
            })

    feats_flat = []
    for branch in branches:
        for lv in ['D', 'C', 'B', 'A', 'S']:
            feats_flat.extend(by_branch[branch][lv])

    sk = parse_jian_skills(blocks)
    assert len(sk) == 120, len(sk)
    groups = {}
    for it in sk:
        f = it['fields']
        rec = {
            'name': it['name'], 'level': it['level'], 'price': PRICES[it['level']],
            'branch': it['branch'], 'action': f.get('發動時間'), 'cost': None,
            'range': f.get('距離'), 'area': f.get('範圍') or f.get('區域'),
            'target': f.get('目標'), 'duration': f.get('持續時間'),
            'text': it['text'], 'effect': '\n\n'.join(it['effect']) or None,
            'note': f"類型：{it['type']}",
            'ref': f"p{it['_start']}" if it['_start'] == it['_end'] else f"p{it['_start']}–p{it['_end']}",
        }
        groups.setdefault(it['branch'], []).append(rec)

    sk_secs = [{'kind': 'skills', 'title': f'{s}技能樹', 'branch': s, 'items': groups[s]}
               for s in JIAN_SCHOOLS]

    branch_prose = []
    for b, ps in (('軍道之劍', ['11', '12', '13']), ('賢者之劍', ['36', '37', '38']),
                  ('天誅之劍', ['63', '64', '65'])):
        branch_prose.append('\n\n'.join([pm['11'] if b == '軍道之劍' else pm['36'] if b == '賢者之劍' else pm['63']] + [pm[x] for x in ps[1:]]))

    d = {
        'schema': 'uhtrpg-resource/1', 'id': 'title_九劍宗師', 'type': '稱號', 'name': '九劍宗師',
        'source': SOURCES[name], 'essence': None, 'prerequisite': None, 'oncePrice': None,
        'summary': P('2'),
        'sections': [
            {'kind': 'prose', 'title': '全頁規則', 'text': P(*[str(i) for i in range(3, 10)])},
            {'kind': 'prose', 'title': '路線分支', 'text': '\n\n'.join(branch_prose)},
            {'kind': 'levels', 'title': '路線分支等級', 'rows': rows},
            {'kind': 'features', 'title': '特性詳述', 'items': feats_flat},
            *sk_secs,
        ],
    }
    dump(name, d)


if __name__ == '__main__':
    build_co()
    build_warrior()
    build_jian()
