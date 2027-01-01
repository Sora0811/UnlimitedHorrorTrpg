# -*- coding: utf-8 -*-
import io

# M-1: literal \n -> real newline in copy text
p = 'build/render_resource.py'
s = io.open(p, encoding='utf-8').read()
old = "    return '\\\\n'.join(lines)"
assert s.count(old) == 1, s.count(old)
s = s.replace(old, "    return '\\n'.join(lines)")
io.open(p, 'w', encoding='utf-8').write(s)
print('M-1 fixed')

# M-2: duplicate 自訂層 flag
p2 = 'build/build_item_index.py'
t = io.open(p2, encoding='utf-8').read()
old2 = "                    'flags': list(base_flags) + (['自訂層'] if '自訂' in str(lv) else []),"
assert t.count(old2) == 1, t.count(old2)
new2 = "                    'flags': list(base_flags) + (['自訂層'] if ('自訂' in str(lv) and '自訂層' not in base_flags) else []),"
t = t.replace(old2, new2)
io.open(p2, 'w', encoding='utf-8').write(t)
print('M-2 fixed')

# audit: strengthen E2 (no literal \\n, multi-line) & E1 flags unique
p3 = 'work/_site_audit_2027.py'
a = io.open(p3, encoding='utf-8').read()
old3 = "        v = cdd.get(k, '')\n        if not v.startswith(x['name']) or '價格：' not in v:\n            bad_copy.append((rid, k))"
assert a.count(old3) == 1
new3 = "        v = cdd.get(k, '')\n        if not v.startswith(x['name']) or '價格：' not in v or '\\\\n' in v or '\\n' not in v:\n            bad_copy.append((rid, k))"
a = a.replace(old3, new3)
old4 = "print('荒古 level cards', len(lv_cards), '| flags sample', lv_cards[2].get('flags'), '| B prereq in card:', bool(lv_cards[2].get('prerequisite')))"
assert a.count(old4) == 1
a = a.replace(old4, old4 + "\ndupflag = [c['uid'] for c in items if len(c.get('flags') or []) != len(set(c.get('flags') or []))]\nprint('cards with duplicate flags:', len(dupflag), '| 自訂層 cards:', sum(1 for c in items if '自訂層' in (c.get('flags') or [])))")
io.open(p3, 'w', encoding='utf-8').write(a)
print('audit strengthened')
