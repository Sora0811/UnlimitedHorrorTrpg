import io
p = 'build/convert_xiuzhen_reg.py'
s = io.open(p, encoding='utf-8').read()
old = "    rows = [r for r in rows if meaningful(r)]\n"
new = old + """    # align feature levels to custom row levels (第N層) via trait names
    if feats and any(str(r.get('level', '')).startswith('第') for r in rows):
        byname = {}
        for f in feats:
            byname.setdefault(f['name'], []).append(f)
        for r in rows:
            for t in r.get('traits', []):
                for f in byname.get(t['name'], []):
                    if not str(f.get('level') or '').startswith('第'):
                        f['level'] = r['level']
"""
assert old in s
s = s.replace(old, new, 1)
io.open(p, 'w', encoding='utf-8').write(s)
print('patched')
