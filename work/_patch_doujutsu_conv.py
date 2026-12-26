import io
src = 'build/convert_grimoire_reg.py'
dst = 'build/convert_doujutsu_reg.py'
s = io.open(src, encoding='utf-8').read()
s = s.replace('魔導書 v6 REG', '瞳術 v6 REG').replace('grimoire_', 'doujutsu_').replace("'data', 'grimoire'", "'data', 'doujutsu'")
s = s.replace("'type': '魔導書'", "'type': '瞳術'")
# levels: attributes + 描述段號 columns
old = "        ib = next((i for i, h in enumerate(hdr) if '基本加成' in h), None)\n"
new = old + "        iattr = next((i for i, h in enumerate(hdr) if '屬性' in h), None)\n        idesc = next((i for i, h in enumerate(hdr) if '描述段號' in h), None)\n"
assert old in s
s = s.replace(old, new, 1)
old = "            sn = ref_nums(sp_raw or '')\n            ltxt = None\n"
new = "            dref = r[idesc] if idesc is not None and idesc < len(r) else ''\n            dnums = ref_nums(dref) if dref and '原文無此欄' not in dref else []\n            if not dnums:\n                dnums = ref_nums(sp_raw or '')\n            sn = dnums\n            ltxt = None\n"
assert old in s
s = s.replace(old, new, 1)
old = "            if bonus:\n                rows[-1]['bonus'] = bonus\n"
new = old + "            attrs = clean(r[iattr]) if iattr is not None and iattr < len(r) else None\n            if attrs:\n                rows[-1]['attributes'] = attrs\n"
assert old in s
s = s.replace(old, new, 1)
old = "        return bool(r.get('price') or r.get('pool') or r.get('trees') or r.get('traits') or r.get('text') or r.get('bonus'))"
new = "        return bool(r.get('price') or r.get('pool') or r.get('trees') or r.get('traits') or r.get('text') or r.get('bonus') or r.get('attributes'))"
assert old in s
s = s.replace(old, new, 1)
io.open(dst, 'w', encoding='utf-8').write(s)
print('wrote', dst)
