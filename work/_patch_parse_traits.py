import io
import re

NEW = '''def parse_traits(raw, features):
    tv = clean(raw) or ''
    if not tv:
        return []
    out = []
    taken = []
    # 1) match feature full names inside raw (longest/earliest first)
    for f in sorted(features, key=lambda x: -len(x['name'] or '')):
        nm = f.get('name') or ''
        if not nm or not re.search(re.escape(nm), tv):
            continue
        for m in re.finditer(re.escape(nm), tv):
            taken.append((m.start(), -len(nm), f))
    taken.sort(key=lambda x: (x[0], x[1]))
    last_end = -1
    used = []
    for pos, neg, f in taken:
        end = pos + len(f['name'])
        if pos < last_end:
            continue
        if any(x['name'] == f['name'] for x in out):
            last_end = end
            continue
        out.append({'name': f['name'], 'rank': f.get('rank') or '無'})
        used.append(f['name'])
        last_end = end
    # 2) unmatched remainder: split parts, strip rank markers, match feature name
    rem = tv
    for nm in used:
        rem = rem.replace(nm, ' ')
    rem = re.sub(r'（[^（）]*）', ' ', rem)
    for part in re.split(r'[，,、；;]', rem):
        part = part.strip()
        if not part or part in ('無', '—', '原文無此欄', '語意登錄', '語意登錄：'):
            continue
        f2 = next((q for q in features if q['name'] == part), None)
        if f2 is None:
            cands = [q for q in features if nkey(part) and (nkey(part) in nkey(q['name']) or nkey(q['name']) in nkey(part))]
            f2 = max(cands, key=lambda q: len(nkey(q['name']))) if cands else None
        nm = f2['name'] if f2 else part
        if not any(x['name'] == nm for x in out):
            out.append({'name': nm, 'rank': (f2.get('rank') if f2 else '無') or '無'})
    return out
'''

for p in ('build/convert_grimoire_reg.py', 'build/convert_xiuzhen_reg.py', 'build/convert_doujutsu_reg.py'):
    s = io.open(p, encoding='utf-8').read()
    i = s.find('def parse_traits(raw, features):')
    j = s.find('\n\nSK_LABELS', i)
    assert i > 0 and j > i, p
    s = s[:i] + NEW + s[j:]
    io.open(p, 'w', encoding='utf-8').write(s)
    print('patched', p)
