# -*- coding: utf-8 -*-
"""Independent R2 audit for RE2 scope (E3 11 + E4 12 = 23 energy-pool JSON files)."""
import sys, os, json, re, collections
ROOT = r'D:\Codex\UHTRPG rulebook'
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R

FILES = [
    ('nengliangchi_氣', '氣'),
    ('nengliangchi_法力', '法力'),
    ('nengliangchi_波紋功法', '波紋功法'),
    ('nengliangchi_浩然之氣', '浩然之氣'),
    ('nengliangchi_犯二能量', '犯二能量'),
    ('nengliangchi_真元力', '真元力'),
    ('nengliangchi_真氣', '真氣'),
    ('nengliangchi_範', '範'),
    ('nengliangchi_精神力A級以上技能', '精神力/精神力A級以上技能'),
    ('nengliangchi_精神力B級技能', '精神力/精神力B級技能'),
    ('nengliangchi_精神力D級技能', '精神力/精神力D級技能'),
    ('nengliangchi_精神力概述', '精神力/精神力概述'),
    ('nengliangchi_五靈仙術', '道力/五靈仙術'),
    ('nengliangchi_伏魔真訣', '道力/伏魔真訣'),
    ('nengliangchi_基礎道術', '道力/基礎道術'),
    ('nengliangchi_文策', '道力/文策'),
    ('nengliangchi_清微八陣劍', '道力/清微八陣劍'),
    ('nengliangchi_禾山經', '道力/禾山經'),
    ('nengliangchi_符咒之術', '道力/符咒之術'),
    ('nengliangchi_道力概述', '道力/道力概述'),
    ('nengliangchi_道士', '道力/道士'),
    ('nengliangchi_電磁力', '電磁力'),
    ('nengliangchi_殺意之波動', '靈力/殺意之波動'),
]
REGEX = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG')
WS_RE = re.compile(r'\s+')
INTERNAL = {'schema', 'id', 'type', 'source', 'notes', 'kind'}
STRUCT = INTERNAL | {'title', 'name', 'level', 'price', 'oncePrice', 'branch', 'produces', 'dc'}

def compact(s):
    return WS_RE.sub('', s or '')

def leaf_strings(obj, path=()):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, list):
        for i, x in enumerate(obj):
            yield from leaf_strings(x, path + (i,))
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from leaf_strings(v, path + (k,))
    elif obj is not None:
        yield path, str(obj)

def main():
    total = collections.Counter()
    bad_files = []
    all_skill_keys = collections.Counter()
    for fid, rel in FILES:
        jpath = os.path.join(ROOT, 'data', 'nengliangchi', fid + '.json')
        d = json.load(open(jpath, encoding='utf-8'))
        blocks = R.parse_blocks('資源/能量池/' + rel)
        strays = R.parse_strays('資源/能量池/' + rel)
        issues = []
        soft = []

        # --- structural ---
        if d.get('schema') != 'uhtrpg-resource/1': issues.append('schema')
        if d.get('type') != '能量池': issues.append('type')
        if d.get('source') != '資源/能量池/' + rel: issues.append('source')
        if d.get('id') != fid: issues.append('id')
        if d.get('notes') != []: issues.append('notes!=[]')
        raw = json.dumps(d, ensure_ascii=False)
        if '"ref"' in raw: issues.append('ref key')
        m = REGEX.search(raw)
        if m: issues.append('bad regex: ' + m.group(0))
        if set(d.keys()) != {'schema','id','type','name','source','essence','prerequisite','oncePrice','summary','sections','notes'}:
            issues.append('top keys: ' + ','.join(sorted(d.keys())))

        # --- haystacks ---
        # full source compact (blocks + strays)
        src_all = [(f'p{n}', t) for n, _, t in blocks] + [(f's{a}+{b}', t) for a, b, _, t in strays]
        src_comp = compact(' '.join(t for _, t in src_all))
        # emitted player text haystack
        vals = []
        for path, val in leaf_strings(d):
            keys = [p for p in path if isinstance(p, str)]
            if any(k in INTERNAL for k in keys):
                continue
            vals.append(val)
            vals.append(val.rstrip('：:'))
        # allow name+price concatenations that writers split out of one source line
        for sec in d.get('sections', []):
            for it in sec.get('items', []) or []:
                if it.get('name') and it.get('price'):
                    vals.append(str(it['name']) + str(it['price']))
        hay = compact(' '.join(vals))

        # --- fidelity of leaf strings ---
        bad_leaves = []
        for path, val in leaf_strings(d):
            keys = [p for p in path if isinstance(p, str)]
            if not keys or any(k in INTERNAL for k in keys):
                continue
            if any(k in ('title', 'name') for k in keys):
                # structural labels: check presence separately below (soft)
                continue
            if any(k in ('level', 'branch', 'produces', 'dc') for k in keys):
                continue
            if not str(val).strip():
                continue
            for ch in re.split(r'\n+', val):
                ch = ch.strip()
                if not ch:
                    continue
                # strip a leading label prefix if writer kept/dropped it
                cands = [ch]
                mm = re.match(r'^[^：:]{1,6}[：:]\s*', ch)
                if mm: cands.append(ch[mm.end():])
                if not any(compact(c) in src_comp for c in cands if c):
                    bad_leaves.append(('.'.join(str(x) for x in path), ch))
        if bad_leaves:
            issues.append('leaf-not-substring %d' % len(bad_leaves))
            for p, v in bad_leaves[:15]:
                issues.append('  LEAF %s :: %s' % (p, v[:140]))
        # names/titles: should be source-ish (soft warning only)
        for path, val in leaf_strings(d):
            keys = [p for p in path if isinstance(p, str)]
            if any(k in ('title', 'name') for k in keys) and val:
                matches = False
                for cand in (val, val.rstrip('：:'), val.split('。')[0]):
                    if compact(cand) in src_comp:
                        matches = True
                if not matches:
                    soft.append('  NAME-SOFT %s :: %s' % ('.'.join(str(x) for x in path), val[:120]))

        # --- coverage: every block/stray line appears in emitted JSON ---
        uncov = []
        for label, text in src_all:
            if compact(text) in hay:
                continue
            missing = []
            for ln in [x for x in text.splitlines() if x.strip()]:
                cands = {compact(ln), compact(ln).rstrip('：:')}
                mm = re.match(r'^[^：:]{1,8}[：:]\s*', ln.strip())
                if mm:
                    rest = compact(ln.strip()[mm.end():])
                    cands.add(rest); cands.add(rest.rstrip('：:'))
                if not any(c and c in hay for c in cands):
                    missing.append(ln.strip())
            if missing:
                uncov.append((label, missing))
        # Accepted structural splits (name/price/title/note boundaries), documented in the report.
        ALLOWED_COV = {
            ('nengliangchi_波紋功法', 'p1'),   # batch name 波紋功法 vs source header 波紋功 + oncePrice
            ('nengliangchi_範', 'p1'),         # tagline -> summary, name + oncePrice
            ('nengliangchi_禾山經', 'p96'),    # price + note split on CRLF
            ('nengliangchi_電磁力', 'p1'),     # title annotation ( 補完中）
            ('nengliangchi_殺意之波動', 'p1'), # name + oncePrice
        }
        real_uncov = []
        for label, miss in uncov:
            if (fid, label) in ALLOWED_COV:
                soft.append('  COV-STRUCT %s :: %s' % (label, ' | '.join(miss[:4])[:300]))
            else:
                real_uncov.append((label, miss))
        if real_uncov:
            issues.append('coverage-miss %d blocks' % len(real_uncov))
            for label, miss in real_uncov[:25]:
                issues.append('  COV %s :: %s' % (label, ' | '.join(miss[:6])[:360]))

        # --- prices: must exist in source ---
        prices = []
        for path, val in leaf_strings(d):
            keys = [p for p in path if isinstance(p, str)]
            if any(k in ('price', 'oncePrice') for k in keys) and val not in (None, ''):
                prices.append(('.'.join(str(x) for x in path), val))
        for p, v in prices:
            if compact(v) not in src_comp:
                issues.append('price-not-in-source %s :: %r' % (p, v))
            if v != '同 C 級血統' and not re.fullmatch(r'[A-Za-z0-9+\s，,./或XP]+', v):
                issues.append('price-format %s :: %r' % (p, v))

        # --- section/item stats and checks ---
        secs = d.get('sections', [])
        nprose = nskills = 0
        skillnames = []
        for sec in secs:
            k = sec.get('kind')
            if k == 'prose':
                nprose += 1
                if not sec.get('text'): issues.append('empty prose: ' + str(sec.get('title')))
            elif k == 'skills':
                for it in sec.get('items', []) or []:
                    nskills += 1
                    all_skill_keys[tuple(sorted(it.keys()))] += 1
                    skillnames.append(it.get('name'))
                    for fld in ('text','effect','note'):
                        pass
            else:
                issues.append('unknown section kind: ' + str(k))
        # duplicate skill names within a file
        dup = [n for n, c in collections.Counter(skillnames).items() if c > 1]
        if dup: issues.append('duplicate skill names: ' + ','.join(dup[:5]))

        total['files'] += 1; total['blocks'] += len(blocks); total['strays'] += len(strays)
        total['sections'] += len(secs); total['prose'] += nprose; total['skills'] += nskills
        total['issues'] += len(issues)
        print('=== %s === blocks=%d strays=%d secs=%d prose=%d skills=%d once=%r essence=%r prereq=%r' % (
            fid, len(blocks), len(strays), len(secs), nprose, nskills, d.get('oncePrice'), d.get('essence'), (d.get('prerequisite') or '')[:30]))
        if issues:
            bad_files.append(fid)
            for x in issues: print('  !', x)
        else:
            print('  issues: 0')
        for x in soft: print('  ~', x)

    print('\n=== SUMMARY ===')
    print(dict(total))
    print('FILES_WITH_ISSUES', len(bad_files), bad_files)
    print('SKILL KEY SETS:')
    for kset, n in all_skill_keys.most_common():
        print(' ', n, kset)

if __name__ == '__main__':
    main()
