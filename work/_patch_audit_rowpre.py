# -*- coding: utf-8 -*-
import io
p = 'work/_site_audit_2027.py'
s = io.open(p, encoding='utf-8').read()
old = "print('荒古 level cards', len(lv_cards), '| flags sample', lv_cards[2].get('flags'), '| B prereq in card:', bool(lv_cards[2].get('prerequisite')))"
new = old + "\nrowpre = sum(1 for x in docs.values() for s in x.get('sections', []) if s.get('kind') == 'levels' for r in s.get('rows', []) if r.get('prerequisite'))\nprint('levels rows with prerequisite:', rowpre, '| custom rows:', sum(1 for x in docs.values() for s in x.get('sections', []) if s.get('kind') == 'levels' for r in s.get('rows', []) if '自訂' in str(r.get('level'))))"
assert s.count(old) == 1
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
print('audit rowpre check added')
