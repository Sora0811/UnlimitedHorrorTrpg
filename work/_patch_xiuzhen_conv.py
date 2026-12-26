import io
p = 'build/convert_xiuzhen_reg.py'
s = io.open(p, encoding='utf-8').read()
s = s.replace("OUT_DIR = os.path.join(ROOT, 'data', 'grimoire')", "OUT_DIR = os.path.join(ROOT, 'data', 'xiuzhen')")
s = s.replace("regp = os.path.join(REG_DIR, f'grimoire_{name}.md')", "regp = os.path.join(REG_DIR, f'xiuzhen_{name}.md')")
s = s.replace("outp = os.path.join(OUT_DIR, f'grimoire_{name}.json')", "outp = os.path.join(OUT_DIR, f'xiuzhen_{name}.json')")
s = s.replace("d = {'schema': 'uhtrpg-resource/1', 'id': f'grimoire_{name}', 'type': '魔導書',", "d = {'schema': 'uhtrpg-resource/1', 'id': f'xiuzhen_{name}', 'type': '修真',")
s = s.replace("f.startswith('grimoire_')", "f.startswith('xiuzhen_')")
old = "    t = str(cell or '').strip()\n    if not t:\n        return None, ''\n"
new = old + "    m = re.search(r'第[一二三四五六七八九十]+層', t)\n    if m:\n        lv = m.group(0)\n        name = t.split('（')[0].strip()\n        mg = re.search(r'[/／]\\s*(AA|S|A|B|C|D)\\s*）', t)\n        label = name + (f'（{mg.group(1)}）' if mg else '')\n        return lv, label\n"
assert old in s
s = s.replace(old, new, 1)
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
io.open(p, 'w', encoding='utf-8').write(s)
print('patched')
