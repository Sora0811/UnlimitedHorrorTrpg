# -*- coding: utf-8 -*-
"""RX10 獨立覆核腳本：全量抽看 18 檔 X10。"""
import io, json, os, re, sys, difflib

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R

SRC = '資源/血統/'
FILES = [
    ('bloodline_不死者', '黑暗生物/不死者'),
    ('bloodline_四季契約', '黑暗生物/仙靈/仙靈技能樹/四季契約'),
    ('bloodline_種族契約', '黑暗生物/仙靈/仙靈技能樹/種族契約'),
    ('bloodline_仙靈技能樹_總綱', '黑暗生物/仙靈/仙靈技能樹/總綱'),
    ('bloodline_通用契約', '黑暗生物/仙靈/仙靈技能樹/通用契約'),
    ('bloodline_元素精靈', '黑暗生物/仙靈/元素精靈'),
    ('bloodline_妖精仙子', '黑暗生物/仙靈/妖精仙子'),
    ('bloodline_歐葛饕餮', '黑暗生物/仙靈/歐葛饕餮'),
    ('bloodline_仙靈_總綱', '黑暗生物/仙靈/總綱'),
    ('bloodline_化龍祕術', '黑暗生物/化龍祕術'),
    ('bloodline_喪屍', '黑暗生物/喪屍'),
    ('bloodline_噬血狂襲吸血鬼', '黑暗生物/噬血狂襲吸血鬼'),
    ('bloodline_夜之君', '黑暗生物/夜之君'),
    ('bloodline_乾枯大地', '黑暗生物/天國神族/乾枯大地'),
    ('bloodline_命運火焰', '黑暗生物/天國神族/命運火焰'),
    ('bloodline_息吹暴風', '黑暗生物/天國神族/息吹暴風'),
    ('bloodline_天國神族_總綱', '黑暗生物/天國神族/總綱'),
    ('bloodline_荒狂電光', '黑暗生物/天國神族/荒狂電光'),
]
REGEX = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG')
LABELS = '本質|前提|價格|一次性價格|屬性|特性|技能樹|能量池|特殊|描述|總描述|效果|射程|範圍|目標|持續|動作|花費|消耗|成分|威力|先決|材料|增幅|研發|等級|關鍵字|代價|威力值|射程（米）|施展時間|時效|名稱|分類|類型'


def nws(s):
    return re.sub(r'\s+', ' ', s).strip()


def nows(s):
    return re.sub(r'\s+', '', s)


def diff(a, b, limit=2):
    sm = difflib.SequenceMatcher(None, a, b)
    out = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != 'equal':
            out.append('%s src[%s]→%r json:%r' % (tag, b[i1:i2][:60], a[j1:j2][:60] if False else None, None))
            out[-1] = '%s 原文 %r / JSON %r' % (tag, b[i1:i2][:80], a[j1:j2][:80])
            if len(out) >= limit:
                break
    return '; '.join(out)


def walk(obj, path=''):
    """回傳 [(path, value)] 所有字串葉。"""
    res = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = path + '.' + k if path else k
            if k in ('notes',):
                continue
            res += walk(v, p)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            res += walk(v, '%s[%d]' % (path, i))
    elif isinstance(obj, str):
        res.append((path, obj))
    return res


def collect_player_strings(j):
    """玩家可讀文字欄位（含結構欄位供覆蓋）。"""
    out = []
    for k in ('essence', 'prerequisite', 'oncePrice', 'summary'):
        if isinstance(j.get(k), str) and j[k]:
            out.append((k, j[k]))
    for si, sec in enumerate(j.get('sections', [])):
        kind = sec.get('kind')
        base = 'sections[%d](%s).' % (si, kind)
        if isinstance(sec.get('title'), str):
            out.append((base + 'title', sec['title']))
        if kind == 'levels':
            for ri, row in enumerate(sec.get('rows', [])):
                rb = base + 'rows[%d](%s).' % (ri, row.get('level'))
                for k in ('level', 'label', 'price', 'pool', 'special', 'text', 'attributes', 'note', 'branch'):
                    v = row.get(k)
                    if isinstance(v, str) and v:
                        out.append((rb + k, v))
                for t in row.get('trees', []) or []:
                    if isinstance(t, str) and t:
                        out.append((rb + 'trees', t))
                for t in row.get('traits', []) or []:
                    for k in ('name', 'rank'):
                        if isinstance(t.get(k), str) and t[k]:
                            out.append((rb + 'traits.' + k, t[k]))
        elif kind == 'features':
            for ri, it in enumerate(sec.get('items', [])):
                rb = base + 'items[%d](%s/%s).' % (ri, it.get('level'), it.get('name'))
                for k in ('name', 'level', 'rank', 'text', 'tree'):
                    if isinstance(it.get(k), str) and it[k]:
                        out.append((rb + k, it[k]))
        elif kind == 'skills':
            for ri, it in enumerate(sec.get('items', [])):
                rb = base + 'items[%d](%s).' % (ri, it.get('name'))
                for k, v in it.items():
                    if isinstance(v, str) and v:
                        out.append((rb + k, v))
                    elif isinstance(v, list):
                        for x in v:
                            if isinstance(x, str) and x:
                                out.append((rb + k, x))
        elif kind == 'attachments':
            for ri, it in enumerate(sec.get('items', [])):
                rb = base + 'items[%d](%s).' % (ri, it.get('name'))
                for k, v in it.items():
                    if isinstance(v, str) and v:
                        out.append((rb + k, v))
        elif kind == 'prose':
            for k in ('title', 'text'):
                if isinstance(sec.get(k), str) and sec[k]:
                    out.append((base + k, sec[k]))
    return out


def analyze(fid, rel):
    j = json.load(io.open(os.path.join(ROOT, 'data', 'bloodline', fid + '.json'), encoding='utf-8'))
    blocks = R.parse_blocks(SRC + rel)
    strays = R.parse_strays(SRC + rel)
    btexts = [nws(t) for _, _, t in blocks]
    stexts = [nws(s[3]) for s in strays]
    corpus = btexts + stexts
    joined = nws('\n\n'.join(t for _, _, t in blocks) + '\n\n' + '\n'.join(stexts))
    problems = {'fidelity': [], 'cross': [], 'meta': [], 'eats': []}
    # ---------- 1. 保真 ----------
    strings = collect_player_strings(j)
    for path, val in strings:
        # relation 為建檔者說明欄，稍後單列
        if path.endswith('.relation'):
            continue
        paras = [p for p in re.split(r'\n+', val) if p.strip()]
        for p in paras:
            pn = nws(p)
            if not pn:
                continue
            ok = any(pn in b or b in pn and False for b in corpus)
            if not ok:
                # 可能 JSON 合併了多個原文 block（含跨段）；檢查是否為 joined 子串
                okj = pn in joined
                if okj:
                    problems['cross'].append((path, pn[:80]))
                else:
                    # 找最近原文
                    best = None; bestr = -1
                    for b in corpus:
                        r = difflib.SequenceMatcher(None, pn, b).quick_ratio()
                        if r > bestr:
                            bestr = r; best = b
                    problems['fidelity'].append((path, pn[:160], (best or '')[:160], diff(pn, best or '')))
    # ---------- 2. 覆蓋 ----------
    allnows = nows('\n'.join(v for _, v in strings))
    struct_tokens = set()
    for path, val in strings:
        for seg in re.split(r'[\n，,、；;：:（）()\s]+', val):
            if seg:
                struct_tokens.add(seg)
    uncovered = []
    for i, (n, off, t) in enumerate(blocks):
        tn = nws(t)
        if nows(tn) in allnows:
            continue
        # 去前綴
        m = re.match(r'^(%s)\s*[：:]\s*(.*)$' % LABELS, tn)
        rest = m.group(2) if m else tn
        if nows(rest) and nows(rest) in allnows:
            continue
        # split by separators & markers
        parts = [p for p in re.split(r'[，,、；;]\s*', rest) if p.strip()]
        if parts and all(nows(re.sub(r'（[^（）]*）', '', p)) in allnows for p in parts):
            continue
        uncovered.append(('block', n, tn))
    for s in strays:
        tn = nws(s[3])
        if nows(tn) in allnows:
            continue
        m = re.match(r'^(%s)\s*[：:]\s*(.*)$' % LABELS, tn)
        rest = m.group(2) if m else tn
        if nows(rest) and nows(rest) in allnows:
            continue
        parts = [p for p in re.split(r'[，,、；;]\s*', rest) if p.strip()]
        if parts and all(nows(re.sub(r'（[^（）]*）', '', p)) in allnows for p in parts):
            continue
        uncovered.append(('stray p%s+%s' % (s[0], s[1]), s[0], tn))
    # ---------- 3. 結構 ----------
    struct = []
    if not str(j.get('schema')) == 'uhtrpg-resource/1':
        struct.append('schema')
    if j.get('notes') != []:
        struct.append('notes not []')
    for path, val in walk(j):
        if re.search(r'\.ref$|^ref$', path):
            struct.append('ref key: ' + path)
    # orphan / rank / duplicates
    feats = []
    traits = []
    for sec in j.get('sections', []):
        if sec.get('kind') == 'levels':
            for row in sec.get('rows', []):
                for tr in row.get('traits', []) or []:
                    traits.append((tr.get('name'), str(row.get('level')), tr.get('rank')))
                for key in ('level', 'label', 'price', 'pool', 'trees', 'traits', 'special', 'text'):
                    if key not in row:
                        struct.append('row missing %s: %s' % (key, row.get('level')))
        if sec.get('kind') == 'features':
            for it in sec.get('items', []):
                feats.append((it.get('name'), str(it.get('level')), it.get('rank')))
                if not (it.get('text') or '').strip():
                    struct.append('empty feature text: %s/%s' % (it.get('level'), it.get('name')))
    fset = set(feats)
    tset = set(traits)
    ft = [(n, l, r) for (n, l, r) in feats if (n, l, r) not in tset] if False else []
    orphan_tf = [x for x in traits if x not in fset]
    orphan_ft = [x for x in feats if x not in tset]
    # same-name duplicates among features (level,name)
    from collections import Counter
    c = Counter((n, l) for n, l, r in feats)
    dups = [k for k, v in c.items() if v > 1]
    # feature name matching with rank 無 fallback: features not in traits (list)
    # ---------- 4. skills eats / meta ----------
    for sec in j.get('sections', []):
        kind = sec.get('kind')
        if kind == 'skills':
            names = set(it.get('name') for it in sec.get('items', []))
            for it in sec.get('items', []):
                for k in ('text', 'effect', 'note'):
                    v = it.get(k) or ''
                    for p in re.split(r'\n+', v):
                        pn = nws(p)
                        if pn and pn in names and pn != nws(it.get('name') or ''):
                            problems['eats'].append((sec.get('title'), it.get('name'), k, pn))
        if kind == 'features':
            names = set(it.get('name') for it in sec.get('items', []))
            atts = set()
            for s2 in j.get('sections', []):
                if s2.get('kind') == 'attachments':
                    atts |= set(x.get('name') for x in s2.get('items', []))
            for it in sec.get('items', []):
                v = it.get('text') or ''
                for p in re.split(r'\n+', v):
                    pn = nws(p)
                    if pn and (pn in names or pn in atts) and pn != nws(it.get('name') or ''):
                        problems['eats'].append(('features', it.get('name'), 'text', pn))
    # skill meta label pairing
    labels_map = {'action': ['動作', '施展時間', '施法時間'], 'cost': ['花費', '消耗', '代價'],
                  'range': ['射程'], 'area': ['範圍'], 'target': ['目標'], 'duration': ['持續', '持續時間'],
                  'power': ['威力', '威力值'], 'components': ['成分'], 'prerequisite': ['先決', '先決條件'],
                  'price': ['價格'], 'dc': ['難度', 'DC']}
    src_all = corpus
    for sec in j.get('sections', []):
        if sec.get('kind') != 'skills':
            continue
        for it in sec.get('items', []):
            for k, labs in labels_map.items():
                v = it.get(k)
                if not isinstance(v, str) or not v.strip():
                    continue
                vn = nows(v)
                found = False
                for b in src_all:
                    for lab in labs:
                        for pat in (lab + '：', lab + ':'):
                            if nows(pat + v) in nows(b):
                                found = True; break
                        if found: break
                    if found: break
                if not found:
                    problems['meta'].append((sec.get('title'), it.get('name'), k, v[:80]))
    # regex
    hyg = []
    for path, val in walk(j):
        if REGEX.search(val):
            hyg.append((path, REGEX.search(val).group(0), val[:80]))
    # counts
    counts = {'levels': 0, 'features': 0, 'skills': 0, 'attachments': 0, 'prose': 0}
    for sec in j.get('sections', []):
        if sec.get('kind') == 'levels':
            counts['levels'] += len(sec.get('rows', []))
        elif sec.get('kind') in ('features', 'skills', 'attachments'):
            counts[sec['kind']] += len(sec.get('items', []))
        elif sec.get('kind') == 'prose':
            counts['prose'] += 1
    return {
        'id': fid, 'j': j, 'blocks': len(blocks), 'strays': len(strays),
        'counts': counts, 'problems': problems, 'uncovered': uncovered,
        'struct': struct, 'orphan_tf': orphan_tf, 'orphan_ft': orphan_ft, 'dups': dups,
        'hyg': hyg, 'strings': len(strings),
        'extra_fts': orphan_ft,
    }


def main():
    only = sys.argv[1:]
    allres = []
    for fid, rel in FILES:
        if only and not any(o in fid for o in only):
            continue
        res = analyze(fid, rel)
        allres.append(res)
        p = res['problems']
        print('=' * 100)
        print('#', fid, 'blocks', res['blocks'], 'strays', res['strays'], 'counts', res['counts'])
        print('  fidelity fails:', len(p['fidelity']), ' cross-block:', len(p['cross']),
              ' skill-meta fails:', len(p['meta']), ' eats:', len(p['eats']))
        for x in p['fidelity'][:20]:
            print('  [FID]', x[0], '| json:', repr(x[1][:100]), '| 原文最近:', repr(x[2][:100]), '|', x[3][:160])
        for x in p['cross'][:20]:
            print('  [CROSS]', x[0], '|', repr(x[1][:100]))
        for x in p['meta'][:20]:
            print('  [META]', x)
        for x in p['eats'][:20]:
            print('  [EATS]', x)
        print('  uncovered:', len(res['uncovered']))
        for x in res['uncovered'][:40]:
            print('  [UNCOV]', x[0], x[1], '|', repr(x[2][:140]))
        print('  struct:', res['struct'])
        print('  orphan trait→feature:', len(res['orphan_tf']), res['orphan_tf'][:20])
        print('  extra features (feature→trait):', len(res['orphan_ft']), [(a, b) for a, b, c in res['orphan_ft']][:40])
        print('  dup (name,level):', res['dups'])
        print('  hygiene:', res['hyg'][:10])
    print('=' * 100)
    print('SUMMARY files', len(allres),
          'fid_fail', sum(1 for r in allres if r['problems']['fidelity']),
          'meta_fail', sum(1 for r in allres if r['problems']['meta']),
          'eats', sum(1 for r in allres if r['problems']['eats']),
          'uncov', sum(len(r['uncovered']) for r in allres),
          'struct_issues', sum(1 for r in allres if r['struct']),
          'hyg', sum(1 for r in allres if r['hyg']))


if __name__ == '__main__':
    main()
