# -*- coding: utf-8 -*-
"""RX5 independent audit for X5 bloodline JSON (14 files)."""
import io, json, os, re, sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R  # noqa

FILES = [
    ("bloodline_亞斯加德神性武者", "光明生物/亞斯加德神性武者"),
    ("bloodline_人魚", "光明生物/人魚"),
    ("bloodline_光明神", "光明生物/光明神"),
    ("bloodline_圓桌騎士", "光明生物/圓桌騎士"),
    ("bloodline_加百列", "光明生物/天使之塵/加百列"),
    ("bloodline_拉斐爾", "光明生物/天使之塵/拉斐爾"),
    ("bloodline_沙利爾", "光明生物/天使之塵/沙利爾"),
    ("bloodline_米迦勒", "光明生物/天使之塵/米迦勒"),
    ("bloodline_天使之塵_總綱", "光明生物/天使之塵/總綱"),
    ("bloodline_路西法", "光明生物/天使之塵/路西法"),
    ("bloodline_晨光之子", "光明生物/晨光之子"),
    ("bloodline_瓦爾基里", "光明生物/瓦爾基里"),
    ("bloodline_艾爾拉思天使轉生", "光明生物/艾爾拉思天使轉生"),
    ("bloodline_草薙家族之不滅神焰血脈", "光明生物/草薙家族之不滅神焰血脈"),
]

LABELS = ['價格', '屬性', '能量池', '能量', '技能樹', '特性', '特殊', '描述', '前提',
          '使用前提', '本質', '分類', '等級', '總描述']
FIELD_RE = re.compile(r'^\s*(?:' + '|'.join(map(re.escape, LABELS)) + r')\s*[：:]\s*')
REGEX = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG')

SKIP_KEYS = {'schema', 'id', 'type', 'name', 'source', 'essence', 'level', 'kind', 'notes'}


def norm(s):
    return re.sub(r'[ \t]*[\r\n]+[ \t]*', ' ', s).strip()


def strings(obj, path, out):
    if isinstance(obj, str):
        out.append((path, obj))
    elif isinstance(obj, dict):
        for k, v in obj.items():
            strings(v, path + [k], out)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            strings(v, path + [i], out)


def is_meta(path, val):
    if len(path) == 2 and path[0] == '$' and path[1] in ('schema', 'id', 'type', 'name', 'source', 'essence'):
        return True
    k = path[-1]
    if k in ('level', 'kind'):
        return True
    # structural section titles
    if k == 'title' and len(path) == 4 and path[0] == '$' and path[1] == 'sections':
        return True
    if k == 'rank' and val == '無':
        return True
    return False


def loc(path):
    out = []
    for p in path:
        if isinstance(p, int):
            out[-1] = out[-1] + '[%d]' % p
        else:
            out.append(str(p))
    return '.'.join(out)


def load(jid):
    p = os.path.join(ROOT, 'data', 'bloodline', jid + '.json')
    return json.load(io.open(p, encoding='utf-8'))


def audit(jid, rel):
    j = load(jid)
    blocks = [norm(t) for _, _, t in R.parse_blocks('資源/血統/' + rel)]
    raw_blocks = [t for _, _, t in R.parse_blocks('資源/血統/' + rel)]
    strays = R.parse_strays('資源/血統/' + rel)
    issues = []
    allstr = []
    strings(j, ['$'], allstr)
    # add essence/title heads manually for coverage
    cov_tokens = [norm(v) for _, v in allstr if norm(v)]
    for extra in (j.get('essence'), j.get('prerequisite'), j.get('oncePrice')):
        if isinstance(extra, str) and norm(extra):
            cov_tokens.append(norm(extra))
    # section titles (skills tree names, prose titles) are original-derived
    for sec in j.get('sections', []):
        if isinstance(sec.get('title'), str):
            cov_tokens.append(norm(sec['title']))
    cov_tokens = sorted(set(cov_tokens), key=len, reverse=True)

    # 1. fidelity of player strings
    for path, s in allstr:
        if not isinstance(s, str) or not s.strip():
            continue
        if is_meta(path, s):
            continue
        segs = [x for x in s.split('\n\n') if x.strip()]
        for seg in segs:
            n = norm(seg)
            if not n:
                continue
            if not any(n in b for b in blocks):
                issues.append(('FIDELITY', loc(path), n[:120]))
        first = norm(s.split('\n\n')[0])
        if FIELD_RE.match(first):
            issues.append(('PREFIX', loc(path), first[:120]))

    # 2. coverage: mark chars in block covered by any JSON string token
    uncovered = []
    for bi, b in enumerate(blocks, 1):
        mark = [False] * len(b)
        for tok in cov_tokens:
            if not tok:
                continue
            start = 0
            while True:
                k = b.find(tok, start)
                if k < 0:
                    break
                for x in range(k, min(len(b), k + len(tok))):
                    mark[x] = True
                start = k + max(1, len(tok))
        rest = ''.join(c if not mark[i] else '' for i, c in enumerate(b))
        rest = re.sub(r'^(?:價格|屬性|能量池|能量|技能樹|特性|特殊|描述|前提|使用前提|本質|分類|等級|動作|能耗|射程|目標|範圍|持續|效果|增幅|結果|影響|代價)[：:]*', '', rest)
        rest = re.sub(r'[\s，、。：；,.;:!！?？「」『』（）()\[\]【】/\\|+＋\-－—_*#]=*', '', rest)
        if rest:
            uncovered.append((bi, rest[:100], b[:100]))

    # 3. structure
    secs = j.get('sections', [])
    kinds = [s.get('kind') for s in secs]
    levels = [s for s in secs if s.get('kind') == 'levels']
    feats = [s for s in secs if s.get('kind') == 'features']
    skills = [s for s in secs if s.get('kind') == 'skills']
    prose = [s for s in secs if s.get('kind') == 'prose']
    atts = [s for s in secs if s.get('kind') == 'attachments']
    rows = []
    for lv in levels:
        for r in lv.get('rows', []):
            rows.append(r)
    features = []
    for fs in feats:
        for f in fs.get('items', fs.get('features', [])):
            features.append(f)
    skill_items = []
    for ss in skills:
        for sk in ss.get('items', ss.get('skills', [])):
            skill_items.append(sk)
    att_items = []
    for at in atts:
        for a in at.get('items', at.get('attachments', [])):
            att_items.append(a)
    for r in rows:
        for k in ('level', 'label', 'price', 'pool', 'trees', 'traits', 'special', 'text'):
            if k not in r:
                issues.append(('ROW-MISSING-KEY', r.get('label'), k))
        for f in r.get('traits', []):
            if set(f.keys()) - {'name', 'rank'} or 'name' not in f or 'rank' not in f:
                issues.append(('TRAIT-SHAPE', r.get('label'), str(f)))
    for f in features:
        for k in ('name', 'level', 'rank', 'text'):
            if k not in f:
                issues.append(('FEATURE-MISSING-KEY', f.get('name'), k))
        if not (isinstance(f.get('text'), str) and f['text'].strip()):
            issues.append(('FEATURE-EMPTY-TEXT', f.get('level'), f.get('name')))
    # orphan bidirectional
    tset = Counter()
    for r in rows:
        for t in r.get('traits', []):
            tset[(norm(t.get('name', '')), str(r.get('level')), norm(t.get('rank', '')))] += 1
    fset = Counter()
    for f in features:
        fset[(norm(f.get('name', '')), str(f.get('level')), norm(f.get('rank', '')))] += 1
    for k in sorted(set(tset) | set(fset)):
        if tset[k] == 0:
            issues.append(('ORPHAN-TRAIT', k, 'feature only'))
        if fset[k] == 0:
            issues.append(('ORPHAN-FEATURE', k, 'trait only'))
        if tset[k] > 1:
            issues.append(('DUP-TRAIT', k, tset[k]))
        if fset[k] > 1:
            issues.append(('DUP-FEATURE', k, fset[k]))
    # duplicate features by name+level (ignore rank) reported separately
    dups = Counter((norm(f.get('name','')), str(f.get('level'))) for f in features)
    for k, v in dups.items():
        if v > 1:
            issues.append(('FEATURE-NAME-DUP', k, v))
    # 4. hygiene
    for path, s in allstr:
        if REGEX.search(s):
            issues.append(('REGEX', loc(path), REGEX.search(s).group(0)))
    def find_keys(o, key, path):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == key:
                    issues.append(('KEY', loc(path + [k]), str(v)[:60]))
                find_keys(v, key, path + [k])
        elif isinstance(o, list):
            for i, v in enumerate(o):
                find_keys(v, key, path + [i])
    find_keys(j, 'ref', [])
    if j.get('notes') != []:
        issues.append(('NOTES', j.get('notes'), ''))
    alltext = '\n'.join(s for _, s in allstr)
    # stats
    stat = dict(blocks=len(raw_blocks), strays=len(strays), levels=len(rows),
                traits=sum(tset.values()), features=len(features),
                skills=len(skill_items), atts=len(att_items),
                prose=len(prose), summary=len(j.get('summary') or ''),
                kinds='/'.join(kinds))
    return j, issues, uncovered, stat, raw_blocks, strays


def main():
    total_issues = 0
    for jid, rel in FILES:
        try:
            j, issues, unc, stat, raw, strays = audit(jid, rel)
        except Exception as e:
            print('ERROR', jid, repr(e))
            continue
        total_issues += len(issues) + len(unc)
        print('=== %s | %s' % (jid, rel))
        print('   stat', json.dumps(stat, ensure_ascii=False))
        if strays:
            print('   STRAYS', len(strays), [s[3][:50] for s in strays[:5]])
        for it in issues:
            print('   ISSUE', it)
        for u in unc:
            print('   UNCOVERED', u)
    print('TOTAL raw issues', total_issues)

if __name__ == '__main__':
    main()
