# -*- coding: utf-8 -*-
import json, io, glob, re, unicodedata, sys, difflib
sys.path.insert(0, 'build')
import rule_digest as R

def N(s):
    return re.sub(r'\s+', '', unicodedata.normalize('NFKC', s or '')).lower()

def text_ok(val, m):
    if not val: return True
    if N(val) in m: return True
    paras = [p for p in re.split(r'\n+', val) if p.strip()]
    return bool(paras) and all(N(p) in m for p in paras)

def heading_like(ts):
    # level heading candidates
    if re.match(r'^(AA|S|A|B|C|D|一次性)(\s*[級：:]|\s*$)', ts):
        if '技能' in ts[:12]:
            return False
        return len(ts) < 40
    return False

for p in sorted(glob.glob('data/title/*.json')):
    x = json.load(io.open(p, encoding='utf-8'))
    try:
        blocks = R.parse_blocks(x['source'])
    except Exception:
        continue
    st = R.parse_strays(x['source']) or []
    m = N(''.join(t for _, _, t in blocks) + ''.join(t[3] for t in st if len(t) > 3 and isinstance(t[3], str)))
    rows = [r for s in x['sections'] if s['kind'] == 'levels' for r in s['rows']]
    bad = [r for r in rows if r.get('special') and not text_ok(r['special'], m)]
    if not bad:
        continue
    labels = set((r.get('label') or '').strip() for r in rows if (r.get('label') or '').strip())
    print('=' * 12, x['name'], 'rows', len(rows), 'bad', len(bad))
    for r in bad:
        level = r.get('level'); lab = (r.get('label') or '').strip()
        cands = []
        for i, (bn, pos, t) in enumerate(blocks):
            ts = t.strip()
            if lab and ts.startswith(lab) and len(ts) < len(lab) + 30:
                cands.append(i)
            elif not lab and heading_like(ts):
                mm = re.match(r'^(AA|S|A|B|C|D)', ts)
                if mm and mm.group(1) == level:
                    cands.append(i)
        # prefer heading with 特性/技能/價格 nearby
        good = None
        for ci in cands:
            nxt = ' '.join(t for _, _, t in blocks[ci+1:ci+8])
            if ('價格' in nxt or '特性' in nxt or '技能' in nxt or '特殊' in nxt) and ('技能樹' not in blocks[ci][2][:12]):
                good = ci; break
        print(f' ROW {level} {lab!r} | json={r.get("special")!r}')
        if good is None:
            print('   NO HEADING; cands', [(c, blocks[c][2][:30]) for c in cands[:5]])
            continue
        # segment
        seg = []
        for k in range(good + 1, len(blocks)):
            ts = blocks[k][2].strip()
            if any(l2 and ts.startswith(l2) and l2 != lab for l2 in labels):
                break
            if heading_like(ts) and not (lab and lab in ts):
                break
            if ts.startswith('D級') or ts.startswith('C級') and '技能' not in ts[:12]:
                # might be next heading; only break if short
                if len(ts) < 30:
                    break
            seg.append(ts)
            if len(seg) > 30:
                break
        sp = None
        for ts in seg:
            if ts.startswith('特殊：') or ts.startswith('特殊:'):
                sp = ts.split('：', 1)[-1] if '：' in ts else ts.split(':', 1)[-1]
                sp = sp.strip()
                break
        if sp is None:
            # no 特殊 line: use seg blocks (like FLAG)
            body = []
            for ts in seg:
                if ts.startswith('價格') or ts.startswith('動作') or ts.startswith('特性：') or ts.startswith('技能樹'):
                    break
                if ts in ('無',):
                    break
                body.append(ts)
                if len(body) >= 3:
                    break
            sp = '\n\n'.join(body).strip() or None
            print('   [no 特殊 line] seg first:', [s[:30] for s in seg[:6]])
        print(f'   heading[{good}]={blocks[good][2][:50]!r}')
        print(f'   ORIG special -> {sp!r}')
        if sp:
            print('   OK verbatim?', text_ok(sp, m))
