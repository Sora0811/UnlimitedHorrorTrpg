# -*- coding: utf-8 -*-
import json, io, glob, re, unicodedata, sys
sys.path.insert(0, 'build')
import rule_digest as R

def N(s):
    return re.sub(r'\s+', '', unicodedata.normalize('NFKC', s or '')).lower()

def text_ok(val, m):
    if not val: return True
    if N(val) in m: return True
    paras = [p for p in re.split(r'\n+', val) if p.strip()]
    return bool(paras) and all(N(p) in m for p in paras)

def heading_pat(lv):
    e = re.escape(lv)
    return re.compile(rf'^{e}\s*(?:級)?\s*[：:]?\s*\S{{0,12}}$')

def find_heading(blocks, r, rows):
    lv = r['level']; lab = (r.get('label') or '').strip()
    pat = heading_pat(lv)
    cands = []
    for i, (_, _, t) in enumerate(blocks):
        ts = t.strip(); nt = N(ts)
        if lab and N(lab) and nt.startswith(N(lab)) and len(nt) <= len(N(lab)) + 22:
            cands.append(i)
        elif not lab and pat.match(ts) and '技能' not in ts[:20]:
            cands.append(i)
    best = None
    for ci in cands:
        nxt = ' '.join(t for _, _, t in blocks[ci + 1:ci + 12])
        score = sum(k in nxt for k in ('特性：', '特殊：', '技能樹', '價格', '能量池'))
        if best is None or score > best[1]:
            best = (ci, score)
    return best[0] if best and best[1] > 0 else (cands[0] if cands else None)

def is_other_heading(ts, r, rows):
    nt = N(ts)
    for r2 in rows:
        if r2 is r: continue
        l2 = (r2.get('label') or '').strip()
        if l2 and N(l2) and nt.startswith(N(l2)) and len(nt) <= len(N(l2)) + 22:
            return True
        if heading_pat(str(r2.get('level'))).match(ts) and '技能' not in ts[:20]:
            return True
    return False

def extract(blocks, r, rows):
    h = find_heading(blocks, r, rows)
    if h is None:
        return None, 'no-heading'
    seg = []
    for k in range(h + 1, len(blocks)):
        ts = blocks[k][2].strip()
        if is_other_heading(ts, r, rows):
            break
        seg.append(ts)
        if len(seg) > 40:
            break
    for ts in seg:
        if ts.startswith('特殊：') or ts.startswith('特殊:'):
            v = ts.split('：', 1)[-1] if '：' in ts else ts.split(':', 1)[-1]
            v = v.strip()
            if v in ('', '無', '無。'):
                return '', 'ok-empty'
            return v, 'ok-special'
    # no 特殊 line: leading blocks before 特性/價格/技能樹/能量池 = special (FLAG)
    pre = []
    for ts in seg:
        if ts.startswith('特性：') or ts.startswith('價格：') or ts.startswith('價格:') or ts.startswith('技能樹') or ts.startswith('能量池') or ts.startswith('技能：'):
            break
        pre.append(ts)
    if pre and len(pre) <= 4 and all(len(x) < 60 for x in pre):
        return '\n\n'.join(pre), 'ok-pre'
    return None, 'none'

result = {}
for p in sorted(glob.glob('data/title/*.json')):
    x = json.load(io.open(p, encoding='utf-8'))
    try:
        blocks = R.parse_blocks(x['source'])
    except Exception:
        continue
    st = R.parse_strays(x['source']) or []
    m = N(''.join(t for _, _, t in blocks) + ''.join(t[3] for t in st if len(t) > 3 and isinstance(t[3], str)))
    rows = [r for s in x['sections'] if s['kind'] == 'levels' for r in s['rows']]
    for ri, r in enumerate(rows):
        sp = r.get('special')
        if not sp or text_ok(sp, m):
            continue
        v, how = extract(blocks, r, rows)
        ok = v is not None and text_ok(v, m)
        print(f'{x["name"]} | {r["level"]} | {r.get("label")!r} | how={how} | ok={ok}')
        print('   JSON:', repr(sp[:80]))
        print('   ORIG:', repr((v or '')[:160]))
        if ok:
            result.setdefault(p, {})[ri] = v
print('\nresolved', sum(len(v) for v in result.values()))
io.open('work/_special_fix_map.json', 'w', encoding='utf-8').write(json.dumps(result, ensure_ascii=False, indent=1))
