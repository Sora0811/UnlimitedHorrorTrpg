# -*- coding: utf-8 -*-
"""RX6 血統 X6 獨立覆核腳本（自寫，不沿用 writer self-check）。"""
from __future__ import annotations
import io, json, os, re, sys

ROOT = r'D:\Codex\UHTRPG rulebook'
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R
import check_resource_json as C

PAGES = [
    ('bloodline_BLACKLIGHT原型體', 'BLACKLIGHT原型體', '非人類/特異本質/其他生物/BLACKLIGHT原型體'),
    ('bloodline_Vendread', 'Vendread', '非人類/特異本質/其他生物/Vendread'),
    ('bloodline_不可視狼人', '不可視狼人', '非人類/特異本質/其他生物/不可視狼人'),
    ('bloodline_凶兆先生', '凶兆先生', '非人類/特異本質/其他生物/凶兆先生'),
    ('bloodline_月之民', '月之民', '非人類/特異本質/其他生物/月之民'),
    ('bloodline_現人神', '現人神', '非人類/特異本質/其他生物/現人神'),
    ('bloodline_知識與歷史的半獸變化', '知識與歷史的半獸變化', '非人類/特異本質/其他生物/知識與歷史的半獸變化'),
    ('bloodline_觀察者效應綜合症', '觀察者效應綜合症', '非人類/特異本質/其他生物/觀察者效應綜合症'),
    ('bloodline_觸手怪', '觸手怪', '非人類/特異本質/其他生物/觸手怪'),
    ('bloodline_雙王血統', '雙王血統', '非人類/特異本質/其他生物/雙王血統'),
    ('bloodline_九重', '九重', '非人類/特異本質/動物/九重'),
    ('bloodline_雷娘（lang）龍', '雷娘（lang）龍', '非人類/特異本質/動物/雷娘（lang）龍'),
    ('bloodline_鴿子', '鴿子', '非人類/特異本質/動物/鴿子'),
    ('bloodline_光石網絡守護者', '光石網絡守護者', '非人類/特異本質/外星生物/光石網絡守護者'),
    ('bloodline_原始異蟲', '原始異蟲', '非人類/特異本質/外星生物/原始異蟲'),
    ('bloodline_夜兔', '夜兔', '非人類/特異本質/外星生物/夜兔'),
    ('bloodline_神族PROTOSS', '神族PROTOSS', '非人類/特異本質/外星生物/神族PROTOSS'),
    ('bloodline_賽亞人', '賽亞人', '非人類/特異本質/外星生物/賽亞人'),
    ('bloodline_鐵血戰士', '鐵血戰士', '非人類/特異本質/外星生物/鐵血戰士'),
    ('bloodline_巨噬蠕蟲', '巨噬蠕蟲', '非人類/特異本質/神話/巨噬蠕蟲'),
    ('bloodline_黃衣之王', '黃衣之王', '非人類/特異本質/神話/黃衣之王'),
]
RX = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄')
PREFIX_RE = re.compile(r'^\s*([^\s：:]{1,12})\s*[：:]\s*(.*)$', re.S)
LABELS = set('本質 前提 特殊 描述 總描述 價格 屬性 能量池 技能樹 特性 選開 使用前提 動作 能耗 花費 射程 範圍 目標 持續 效果 詳述 關鍵字 增幅 進階 研發 升階 被動 主動 注 分類 體積 威力值 專業 成分 武器基本屬性 武器特殊屬性 盔甲基本屬性 盔甲特殊屬性 可選'.split())


def norm(s):
    return re.sub(r'\s+', ' ', s).strip()


def walk_vals(d, path=''):
    """yield (path, value) for all strings (incl. dict keys note/ref detection separately)."""
    if isinstance(d, dict):
        for k, v in d.items():
            yield from walk_vals(v, path + '/' + str(k))
    elif isinstance(d, list):
        for i, v in enumerate(d):
            yield from walk_vals(v, path + '[%d]' % i)
    elif isinstance(d, str):
        yield path, d


def find_key(d, key):
    hits = []
    if isinstance(d, dict):
        for k, v in d.items():
            if k == key:
                hits.append((k, v))
            hits.extend(find_key(v, key))
    elif isinstance(d, list):
        for v in d:
            hits.extend(find_key(v, key))
    return hits


def field_items(data):
    """(path, text, kind) for player-facing text fields (excluding structural ids/levels)."""
    items = []
    items.append(('top.summary', data.get('summary') or '', 'text'))
    items.append(('top.prerequisite', data.get('prerequisite') or '', 'text'))
    items.append(('top.essence', data.get('essence') or '', 'text'))
    for si, sec in enumerate(data.get('sections', [])):
        k = sec.get('kind')
        if k == 'levels':
            for ri, row in enumerate(sec.get('rows', [])):
                base = 'sec%d.levels[%d]' % (si, ri)
                for f in ('label', 'price', 'pool', 'attributes', 'special', 'text', 'branch', 'note'):
                    v = row.get(f)
                    if isinstance(v, str) and v:
                        items.append((base + '.' + f, v, 'text'))
                for j, t in enumerate(row.get('trees', []) or []):
                    items.append((base + '.trees[%d]' % j, t, 'text'))
                for j, t in enumerate(row.get('traits', []) or []):
                    if t.get('name'):
                        items.append((base + '.traits[%d].name' % j, t['name'], 'text'))
                    if t.get('rank') and t['rank'] != '無':
                        items.append((base + '.traits[%d].rank' % j, t['rank'], 'text'))
        elif k == 'features':
            for i, it in enumerate(sec.get('items', [])):
                base = 'sec%d.features[%d]' % (si, i)
                for f in ('name', 'text', 'rank', 'level'):
                    v = it.get(f)
                    if f == 'rank' and v == '無':
                        continue
                    if isinstance(v, str) and v:
                        items.append((base + '.' + f, v, 'text'))
        elif k == 'skills':
            for i, it in enumerate(sec.get('items', [])):
                base = 'sec%d.skills[%d]' % (si, i)
                for f in ('name', 'price', 'action', 'cost', 'dc', 'range', 'area', 'target',
                          'duration', 'text', 'effect', 'note', 'prerequisite', 'produces', 'branch'):
                    v = it.get(f)
                    if isinstance(v, str) and v:
                        items.append((base + '.' + f, v, 'text'))
                for j, t in enumerate(it.get('keywords', []) or []):
                    items.append((base + '.keywords[%d]' % j, t, 'text'))
        elif k == 'attachments':
            for i, it in enumerate(sec.get('items', [])):
                base = 'sec%d.attachments[%d]' % (si, i)
                for f in ('name', 'relation', 'text'):
                    v = it.get(f)
                    if isinstance(v, str) and v:
                        items.append((base + '.' + f, v, 'text'))
        elif k == 'prose':
            for f in ('title', 'text'):
                v = sec.get(f)
                if isinstance(v, str) and v:
                    items.append(('sec%d.prose.%s' % (si, f), v, 'text'))
    return items


def split_paras(v):
    return [p.strip() for p in re.split(r'\n\s*\n', v) if p.strip()]


def _in_raw(s, blocks_raw):
    return any(s in t for t in blocks_raw)


def match_para(para, src_raw, src_norm):
    """return ('exact'|'ws'|'prefix'|'bad', label)"""
    if _in_raw(para, src_raw):
        return 'exact', ''
    np_ = norm(para)
    for sn in src_norm:
        if np_ and np_ in sn:
            return 'ws', ''
    m = PREFIX_RE.match(para)
    if m:
        label, rest = m.group(1), m.group(2).strip()
        # rest itself might contain another prefix (keep trying up to 2)
        if rest and label in LABELS:
            if _in_raw(rest, src_raw) or any(norm(rest) in sn for sn in src_norm):
                return 'prefix', label
            m2 = PREFIX_RE.match(rest)
            if m2 and m2.group(1) in LABELS:
                rest2 = m2.group(2).strip()
                if rest2 and (_in_raw(rest2, src_raw) or any(norm(rest2) in sn for sn in src_norm)):
                    return 'prefix', label + '+' + m2.group(1)
    return 'bad', ''


def audit(pid, name, rel):
    path = os.path.join(ROOT, 'data', 'bloodline', pid + '.json')
    data = json.load(io.open(path, encoding='utf-8'))
    srel = '資源/血統/' + rel
    blocks = R.parse_blocks(srel)
    strays = R.parse_strays(srel)
    btexts = [t for _, _, t in blocks]
    src_raw = list(btexts)
    src_norm = [norm(t) for t in btexts]
    res = {'id': pid, 'name': name, 'blocks': len(blocks), 'strays': len(strays), 'problems': []}
    P = res['problems']

    # ---- structural identifiers / meta
    if data.get('source') != srel:
        P.append(('SOURCE', 'source mismatch: %r' % data.get('source')))
    if data.get('id') != pid:
        P.append(('ID', data.get('id')))
    if data.get('type') != '血統':
        P.append(('TYPE', data.get('type')))
    if data.get('name') != name:
        P.append(('NAME', data.get('name')))
    if data.get('notes') != []:
        P.append(('NOTES', repr(data.get('notes'))))
    refs = find_key(data, 'ref')
    if refs:
        P.append(('REF', '%d ref keys' % len(refs)))

    # ---- fidelity
    items = field_items(data)
    npar = 0
    bad = []
    ws = []
    pref = []
    for fpath, val, kind in items:
        for para in split_paras(val):
            npar += 1
            how, lab = match_para(para, src_raw, src_norm)
            if how == 'bad':
                bad.append((fpath, para))
            elif how == 'ws':
                ws.append((fpath, para))
            elif how == 'prefix':
                pref.append((fpath, lab, para))
    res['paras'] = npar
    res['ws'] = len(ws)
    res['prefix'] = len(pref)
    for fpath, para in bad:
        P.append(('FIDELITY', '%s :: %r' % (fpath, para[:160])))

    # ---- coverage: token coverage of each source block
    all_vals = []
    for fpath, val, kind in items:
        all_vals.append(val)
    corpus = norm('\n\n'.join(all_vals))
    corpus_raw = '\n\n'.join(all_vals)
    uncovered = []
    for no, _, t in blocks:
        if t in corpus_raw or norm(t) in corpus:
            continue
        m = PREFIX_RE.match(t)
        if m and m.group(1) in LABELS:
            rest = m.group(2).strip()
            if rest and (rest in corpus_raw or norm(rest) in corpus):
                continue
        toks = [x for x in re.split(r'[\s，,。、；;：:！？!?「」『』（）()【】《》\n\r…—\-–―/]+', t) if x]
        miss = []
        for tok in toks:
            if len(tok) < 2:
                continue
            if tok in LABELS:
                continue
            if tok not in corpus:
                miss.append(tok)
        if miss:
            uncovered.append((no, t, miss))
    res['uncovered'] = uncovered
    for no, t, miss in uncovered:
        P.append(('COVER', 'block %d misses %r :: %r' % (no, miss[:8], t[:140])))

    # ---- levels structure
    levels = [s for s in data.get('sections', []) if s.get('kind') == 'levels']
    feats = [s for s in data.get('sections', []) if s.get('kind') == 'features']
    skills = [s for s in data.get('sections', []) if s.get('kind') == 'skills']
    atts = [s for s in data.get('sections', []) if s.get('kind') == 'attachments']
    prose = [s for s in data.get('sections', []) if s.get('kind') == 'prose']
    lrows = [r for s in levels for r in s.get('rows', [])]
    fitems = [i for s in feats for i in s.get('items', [])]
    sitems = [i for s in skills for i in s.get('items', [])]
    aitems = [i for s in atts for i in s.get('items', [])]
    res['n_levels'] = len(lrows)
    res['n_features'] = len(fitems)
    res['n_skills'] = len(sitems)
    res['n_atts'] = len(aitems)
    res['n_prose'] = len(prose)

    # official checker
    errs, info = C.check(path)
    for e in errs:
        P.append(('CHECK', e))

    # required keys / trait-feature matching
    tr_keys = {}
    for r in lrows:
        for f in ('level', 'label', 'price', 'pool', 'trees', 'traits', 'special', 'text'):
            if f not in r:
                P.append(('LEVELKEY', '%s %s missing %s' % (r.get('level'), r.get('label'), f)))
        for t in r.get('traits', []) or []:
            k = (r.get('level'), norm(t.get('name', '')))
            tr_keys.setdefault(k, []).append((t.get('rank'), r.get('label')))
    fe_keys = {}
    for it in fitems:
        k = (it.get('level'), norm(it.get('name', '')))
        fe_keys.setdefault(k, []).append(it)
    orphan_t = []
    for k, v in tr_keys.items():
        if k not in fe_keys:
            orphan_t.append((k, v))
    orphan_f = []
    for k, v in fe_keys.items():
        if k not in tr_keys:
            orphan_f.append((k, [x.get('rank') for x in v]))
    rank_mis = []
    for k, v in tr_keys.items():
        if k in fe_keys:
            tranks = sorted(set(x[0] for x in v))
            franks = sorted(set(x.get('rank') for x in fe_keys[k]))
            if tranks != franks:
                rank_mis.append((k, tranks, franks))
    dup_fe = [(k, len(v)) for k, v in fe_keys.items() if len(v) > 1]
    dup_tr = [(k, len(v)) for k, v in tr_keys.items() if len(v) > 1]
    dup_lv = []
    seen = {}
    for r in lrows:
        k = (r.get('level'), r.get('branch'), norm(r.get('label', '')))
        seen[k] = seen.get(k, 0) + 1
    dup_lv = [(k, c) for k, c in seen.items() if c > 1]
    dup_sk = []
    seen = {}
    for it in sitems:
        k = (norm(it.get('name', '')), it.get('branch'), it.get('price'))
        seen[k] = seen.get(k, 0) + 1
    dup_sk = [(k, c) for k, c in seen.items() if c > 1]
    res['dup_fe'] = dup_fe
    res['dup_tr'] = dup_tr
    res['orphan_t'] = orphan_t
    res['orphan_f'] = orphan_f
    res['rank_mis'] = rank_mis
    res['dup_sk'] = dup_sk
    res['dup_lv'] = dup_lv
    for k, v in orphan_t:
        P.append(('ORPHAN_TRAIT', '%s -> no feature' % (k,)))
    for k, v in orphan_f:
        P.append(('ORPHAN_FEATURE', '%s rank=%s (no trait)' % (k, v)))
    for k, a, b in rank_mis:
        P.append(('RANK', '%s trait=%s feature=%s' % (k, a, b)))
    for k, c in dup_fe:
        P.append(('DUP_FEATURE', '%s x%d' % (k, c)))
    for k, c in dup_tr:
        P.append(('DUP_TRAIT', '%s x%d' % (k, c)))

    # ---- skills swallowing next title
    for it in sitems:
        nm = norm(it.get('name', ''))
        for f in ('text', 'effect'):
            v = it.get(f) or ''
            if not v:
                continue
            for para in split_paras(v):
                for other in sitems:
                    on = norm(other.get('name', ''))
                    if on and other is not it and norm(para) == on:
                        P.append(('SKILL_SWALLOW', '%s.%s contains skill title %r' % (nm, f, on)))
            if re.search(r'\n\s*\n\s*價格\s*[：:]', v):
                P.append(('SKILL_SWALLOW_PRICE', '%s.%s contains 價格 line' % (nm, f)))

    # skill level consistency
    for it in sitems:
        pr = it.get('price') or ''
        m = re.match(r'^(AA|[DCBAS])\+', pr)
        exp = m.group(1) if m else None
        if it.get('level') != exp:
            P.append(('SKILL_LEVEL', '%s price=%r level=%r expected=%r' % (it.get('name'), pr, it.get('level'), exp)))

    # ---- hygiene regex over all strings except id/source? check all player text + titles
    for fpath, val, kind in items:
        m = RX.search(val)
        if m:
            P.append(('REGEX', '%s :: %r' % (fpath, m.group(0))))
    for s in data.get('sections', []):
        for f in ('title',):
            v = s.get(f)
            if isinstance(v, str) and RX.search(v):
                P.append(('REGEX', 'section.title :: %r' % v[:80]))

    res['bad'] = bad
    res['ws_items'] = ws
    res['prefix_items'] = pref
    res['items'] = items
    return res


def main():
    only = sys.argv[1:] or None
    allres = []
    for pid, name, rel in PAGES:
        if only and pid not in only and name not in only:
            continue
        res = audit(pid, name, rel)
        allres.append(res)
        print('=' * 78)
        print('%s | blocks=%d strays=%d paras=%d exact=%d ws=%d prefix=%d bad=%d' % (
            name, res['blocks'], res['strays'], res['paras'], res['paras'] - res['ws'] - res['prefix'], res['ws'], res['prefix'], len(res['bad'])))
        print('  levels=%d features=%d skills=%d atts=%d prose=%d uncovered=%d orphanT=%d orphanF=%d rankMis=%d dupFeat=%d dupSkill=%d' % (
            res['n_levels'], res['n_features'], res['n_skills'], res['n_atts'], res['n_prose'], len(res['uncovered']),
            len(res['orphan_t']), len(res['orphan_f']), len(res['rank_mis']), len(res['dup_fe']), len(res['dup_sk'])))
        for kind, msg in res['problems']:
            print('  [%s] %s' % (kind, msg))
        if res['ws_items']:
            for fpath, para in res['ws_items'][:6]:
                print('  [WS] %s :: %r' % (fpath, para[:100]))
    print('=' * 78)
    print('TOTAL files=%d problems=%d' % (len(allres), sum(len(r['problems']) for r in allres)))
    # summary counts
    for key in ('ws', 'prefix', 'uncovered', 'orphan_t', 'orphan_f', 'rank_mis', 'dup_fe', 'dup_sk', 'dup_lv'):
        print('  %s=%d' % (key, sum(len(r[key]) if isinstance(r[key], list) else r[key] for r in allres)))


if __name__ == '__main__':
    main()
