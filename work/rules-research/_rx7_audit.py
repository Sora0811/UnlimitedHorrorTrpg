# -*- coding: utf-8 -*-
"""RX7 血統 X7 獨立覆核（自寫，不沿用 writer self-check）。"""
from __future__ import annotations
import io, json, os, re, sys

ROOT = r'D:\Codex\UHTRPG rulebook'
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R
import check_resource_json as C

PAGES = [
    ('bloodline_人造人', '人造人', '非人類/科技本質/人造人'),
    ('bloodline_資訊統合思念體', '資訊統合思念體', '非人類/科技本質/資訊統合思念體'),
    ('bloodline_上古之血', '上古之血', '非人類/魔幻本質/其他生物/上古之血'),
    ('bloodline_人偶', '人偶', '非人類/魔幻本質/其他生物/人偶'),
    ('bloodline_冥靈', '冥靈', '非人類/魔幻本質/其他生物/冥靈'),
    ('bloodline_告死鴉', '告死鴉', '非人類/魔幻本質/其他生物/告死鴉'),
    ('bloodline_夜行神龍', '夜行神龍', '非人類/魔幻本質/其他生物/夜行神龍'),
    ('bloodline_巨龍', '巨龍', '非人類/魔幻本質/其他生物/巨龍'),
    ('bloodline_幽靈_精怪', '幽靈_精怪', '非人類/魔幻本質/其他生物/幽靈_精怪'),
    ('bloodline_擬似第四律者_毒之律者', '擬似第四律者，毒之律者', '非人類/魔幻本質/其他生物/律者血統/擬似第四律者，毒之律者'),
    ('bloodline_第一律者_理之律者', '第一律者，理之律者', '非人類/魔幻本質/其他生物/律者血統/第一律者，理之律者'),
    ('bloodline_第七律者_炎之律者', '第七律者，炎之律者', '非人類/魔幻本質/其他生物/律者血統/第七律者，炎之律者'),
    ('bloodline_第三律者_雷之律者', '第三律者，雷之律者', '非人類/魔幻本質/其他生物/律者血統/第三律者，雷之律者'),
    ('bloodline_第二律者_空之律者', '第二律者，空之律者', '非人類/魔幻本質/其他生物/律者血統/第二律者，空之律者'),
    ('bloodline_第六律者_死之律者', '第六律者，死之律者', '非人類/魔幻本質/其他生物/律者血統/第六律者，死之律者'),
    ('bloodline_第四律者_風之律者', '第四律者，風之律者', '非人類/魔幻本質/其他生物/律者血統/第四律者，風之律者'),
    ('bloodline_律者血統_總綱', '律者血統（總綱）', '非人類/魔幻本質/其他生物/律者血統/總綱'),
]
RX = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄')
PREFIX_RE = re.compile(r'^\s*([^\s：:]{1,14})\s*[：:]\s*(.*)$', re.S)
LABELS = set('本質 前提 特殊 描述 總描述 價格 屬性 能量池 技能樹 特性 選開 使用前提 動作 能耗 花費 射程 範圍 目標 持續 效果 詳述 關鍵字 增幅 進階 研發 升階 被動 主動 注 分類 體積 威力值 專業 成分 武器基本屬性 武器特殊屬性 盔甲基本屬性 盔甲特殊屬性 可選 名稱 作者 兌換 價格 級別'.split())


def norm(s):
    return re.sub(r'\s+', ' ', s).strip()


def walk_strings(d, path=''):
    if isinstance(d, dict):
        for k, v in d.items():
            yield from walk_strings(v, path + '/' + str(k))
    elif isinstance(d, list):
        for i, v in enumerate(d):
            yield from walk_strings(v, path + '[%d]' % i)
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
    """(path, text, kind) for player-facing text fields."""
    items = []
    items.append(('top.summary', data.get('summary') or '', 'text'))
    items.append(('top.prerequisite', data.get('prerequisite') or '', 'text'))
    items.append(('top.essence', data.get('essence') or '', 'meta'))
    for si, sec in enumerate(data.get('sections', [])):
        k = sec.get('kind')
        t = sec.get('title')
        if isinstance(t, str) and t:
            items.append(('sec%d.title' % si, t, 'title'))
        if k == 'levels':
            for ri, row in enumerate(sec.get('rows', [])):
                base = 'sec%d.levels[%d]' % (si, ri)
                for f in ('level', 'label', 'price', 'pool', 'attributes', 'special', 'text', 'branch', 'note'):
                    v = row.get(f)
                    if isinstance(v, str) and v:
                        items.append((base + '.' + f, v, 'struct' if f in ('level', 'branch') else 'text'))
                for j, x in enumerate(row.get('trees', []) or []):
                    items.append((base + '.trees[%d]' % j, x, 'text'))
                for j, tr in enumerate(row.get('traits', []) or []):
                    if tr.get('name'):
                        items.append((base + '.traits[%d].name' % j, tr['name'], 'text'))
                    if tr.get('rank') and tr['rank'] != '無':
                        items.append((base + '.traits[%d].rank' % j, tr['rank'], 'text'))
        elif k == 'features':
            for i, it in enumerate(sec.get('items', [])):
                base = 'sec%d.features[%d]' % (si, i)
                for f in ('name', 'text', 'rank', 'level', 'tree'):
                    v = it.get(f)
                    if f == 'rank' and v == '無':
                        continue
                    if f in ('level', 'tree') and not (f == 'tree' and v):
                        continue
                    if isinstance(v, str) and v:
                        items.append((base + '.' + f, v, 'struct' if f in ('level',) else 'text'))
        elif k == 'skills':
            for i, it in enumerate(sec.get('items', [])):
                base = 'sec%d.skills[%d]' % (si, i)
                for f in ('name', 'price', 'action', 'cost', 'dc', 'range', 'area', 'target',
                          'duration', 'text', 'effect', 'note', 'prerequisite', 'produces', 'branch',
                          'level', 'power', 'profession', 'components', 'keywords'):
                    v = it.get(f)
                    if isinstance(v, list):
                        for j, x in enumerate(v):
                            if isinstance(x, str) and x:
                                items.append((base + '.%s[%d]' % (f, j), x, 'text'))
                    elif isinstance(v, str) and v:
                        items.append((base + '.' + f, v, 'struct' if f in ('level', 'branch') else 'text'))
        elif k == 'attachments':
            for i, it in enumerate(sec.get('items', [])):
                base = 'sec%d.attachments[%d]' % (si, i)
                for f in ('name', 'relation', 'text'):
                    v = it.get(f)
                    if isinstance(v, str) and v:
                        items.append((base + '.' + f, v, 'relation' if f == 'relation' else 'text'))
        elif k == 'prose':
            for f in ('title', 'text'):
                v = sec.get(f)
                if isinstance(v, str) and v:
                    items.append(('sec%d.prose.%s' % (si, f), v, 'title' if f == 'title' else 'text'))
    return items


def split_paras(v):
    return [p.strip() for p in re.split(r'\n\s*\n', v) if p.strip()]


def match_para(para, src_raw, src_norm):
    if any(para in t for t in src_raw):
        return 'exact', ''
    np_ = norm(para)
    for sn in src_norm:
        if np_ and np_ in sn:
            return 'ws', ''
    m = PREFIX_RE.match(para)
    if m:
        label, rest = m.group(1), m.group(2).strip()
        if rest and label in LABELS:
            if any(rest in t for t in src_raw) or any(norm(rest) in sn for sn in src_norm):
                return 'prefix', label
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
    res = {'id': pid, 'name': name, 'blocks': len(blocks), 'strays': len(strays), 'problems': [], 'warn': []}
    P = res['problems']
    W = res['warn']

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

    items = field_items(data)
    npar = 0
    bad, ws, pref = [], [], []
    for fpath, val, kind in items:
        for para in split_paras(val):
            npar += 1
            how, lab = match_para(para, src_raw, src_norm)
            if how == 'bad':
                bad.append((fpath, kind, para))
            elif how == 'ws':
                ws.append((fpath, para))
            elif how == 'prefix':
                pref.append((fpath, lab, para))
    res['paras'] = npar
    res['ws'] = len(ws)
    res['prefix'] = len(pref)
    res['bad'] = bad
    res['ws_items'] = ws
    res['prefix_items'] = pref
    for fpath, kind, para in bad:
        P.append(('FIDELITY[%s]' % kind, '%s :: %r' % (fpath, para[:200])))
    for fpath, lab, para in pref:
        P.append(('RESIDUAL_PREFIX', '%s (%s) :: %r' % (fpath, lab, para[:160])))

    # ---- coverage
    corpus_raw = '\n\n'.join(v for _, v, _ in items)
    corpus_norm = norm(corpus_raw)
    uncovered = []
    for no, _, t in blocks:
        if t in corpus_raw or norm(t) in corpus_norm:
            continue
        m = PREFIX_RE.match(t)
        if m and m.group(1) in LABELS and m.group(2).strip() and (m.group(2).strip() in corpus_raw or norm(m.group(2).strip()) in corpus_norm):
            continue
        uncovered.append((no, t))
    for an, k, off, t in strays:
        if t in corpus_raw or norm(t) in corpus_norm:
            continue
        uncovered.append(('p%d+%d' % (an, k), t))
    res['uncovered'] = uncovered
    for no, t in uncovered:
        W.append(('COVER?', 'block %s not directly contained :: %r' % (no, t[:220])))

    levels = [s for s in data.get('sections', []) if s.get('kind') == 'levels']
    feats = [s for s in data.get('sections', []) if s.get('kind') == 'features']
    skills = [s for s in data.get('sections', []) if s.get('kind') == 'skills']
    atts = [s for s in data.get('sections', []) if s.get('kind') == 'attachments']
    prose = [s for s in data.get('sections', []) if s.get('kind') == 'prose']
    lrows = [r for s in levels for r in s.get('rows', [])]
    fitems = [i for s in feats for i in s.get('items', [])]
    sitems = [i for s in skills for i in s.get('items', [])]
    aitems = [i for s in atts for i in s.get('items', [])]
    res.update(n_levels=len(lrows), n_features=len(fitems), n_skills=len(sitems),
               n_atts=len(aitems), n_prose=len(prose))

    errs, info = C.check(path)
    for e in errs:
        P.append(('CHECK', e))

    tr_keys, fe_keys = {}, {}
    for r in lrows:
        for f in ('level', 'label', 'price', 'pool', 'trees', 'traits', 'special', 'text'):
            if f not in r:
                P.append(('LEVELKEY', '%s %s missing %s' % (r.get('level'), r.get('label'), f)))
        for t in r.get('traits', []) or []:
            k = (str(r.get('level')), norm(t.get('name', '')))
            tr_keys.setdefault(k, []).append((t.get('rank'), r.get('label')))
    for it in fitems:
        if not str(it.get('text', '')).strip():
            P.append(('EMPTY_FEATURE', '%s %s' % (it.get('name'), it.get('level'))))
        k = (str(it.get('level')), norm(it.get('name', '')))
        fe_keys.setdefault(k, []).append(it)
    orphan_t = [k for k in tr_keys if k not in fe_keys]
    orphan_f = [(k, [x.get('rank') for x in v]) for k, v in fe_keys.items() if k not in tr_keys]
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
    res.update(orphan_t=orphan_t, orphan_f=orphan_f, rank_mis=rank_mis, dup_fe=dup_fe,
               dup_tr=dup_tr, dup_sk=dup_sk, dup_lv=dup_lv)
    for k, v in orphan_t:
        P.append(('ORPHAN_TRAIT', '%s -> no feature %s' % (k, v)))
    for k, v in orphan_f:
        W.append(('ORPHAN_FEATURE(extra)', '%s rank=%s (no trait)' % (k, v)))
    for k, a, b in rank_mis:
        P.append(('RANK', '%s trait=%s feature=%s' % (k, a, b)))
    for k, c in dup_fe:
        P.append(('DUP_FEATURE', '%s x%d' % (k, c)))
    for k, c in dup_tr:
        P.append(('DUP_TRAIT', '%s x%d' % (k, c)))
    for k, c in dup_lv:
        P.append(('DUP_LEVEL', '%s x%d' % (k, c)))
    for k, c in dup_sk:
        W.append(('DUP_SKILL?', '%s x%d' % (k, c)))

    # ---- skills swallowing next title / meta lines
    for it in sitems:
        nm = norm(it.get('name', ''))
        for f in ('text', 'effect', 'note', 'prerequisite', 'produces'):
            v = it.get(f) or ''
            if not v:
                continue
            for para in split_paras(v):
                for other in sitems:
                    on = norm(other.get('name', ''))
                    if on and other is not it and norm(para) == on:
                        P.append(('SKILL_SWALLOW', '%s.%s contains skill title %r' % (nm, f, on)))
            if re.search(r'\n\s*\n\s*(價格|動作|能耗|消耗|射程|目標|持續|範圍)\s*[：:]', v):
                P.append(('SKILL_META_LINE', '%s.%s contains meta line' % (nm, f)))

    # ---- hygiene regex over all strings
    for path, val in walk_strings(data):
        m = RX.search(val)
        if m:
            P.append(('REGEX', '%s :: %r' % (path, m.group(0))))

    res['items'] = items
    res['blocks'] = [(no, t) for no, _, t in blocks]
    res['strays'] = strays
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
            name, res['blocks'] if False else len(res['blocks']), res['strays'] if False else len(res['strays']),
            res['paras'], res['paras'] - res['ws'] - res['prefix'] - len(res['bad']), res['ws'], res['prefix'], len(res['bad'])))
        print('  levels=%d features=%d skills=%d atts=%d prose=%d uncovered=%d orphanT=%d orphanF=%d rankMis=%d dupFeat=%d dupSkill=%d' % (
            res['n_levels'], res['n_features'], res['n_skills'], res['n_atts'], res['n_prose'], len(res['uncovered']),
            len(res['orphan_t']), len(res['orphan_f']), len(res['rank_mis']), len(res['dup_fe']), len(res['dup_sk'])))
        for kind, msg in res['problems']:
            print('  [%s] %s' % (kind, msg))
        for kind, msg in res['warn']:
            print('  <WARN %s> %s' % (kind, msg))
        for fpath, para in res['ws_items'][:8]:
            print('  [WS] %s :: %r' % (fpath, para[:100]))
    print('=' * 78)
    print('TOTAL files=%d problems=%d' % (len(allres), sum(len(r['problems']) for r in allres)))
    for key in ('ws', 'prefix', 'uncovered', 'orphan_t', 'orphan_f', 'rank_mis', 'dup_fe', 'dup_sk', 'dup_lv'):
        print('  %s=%d' % (key, sum(len(r[key]) if isinstance(r[key], list) else r[key] for r in allres)))


if __name__ == '__main__':
    main()
