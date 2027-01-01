# -*- coding: utf-8 -*-
import io
p = 'reader/script.js'
s = io.open(p, encoding='utf-8').read()
old = "    items.forEach(function (it) { it._role = hitRole(it, q); });"
new = "    items.forEach(function (it) { it._role = hitRole(it, q); });"
# op counts: only non-empty roles
old1 = "    items.forEach(function (it) { opCount[it._role] = (opCount[it._role] || 0) + 1; });"
new1 = "    items.forEach(function (it) { if (it._role) opCount[it._role] = (opCount[it._role] || 0) + 1; });"
assert s.count(old1) == 1
s = s.replace(old1, new1)
old2 = "        const roles = '<em class=\"irol irol-' + it._role + '\">' + ROLE_LABEL[it._role] + '</em>';"
new2 = "        const roles = it._role ? ('<em class=\"irol irol-' + it._role + '\">' + ROLE_LABEL[it._role] + '</em>') : '';"
assert s.count(old2) == 1, s.count(old2)
s = s.replace(old2, new2)
io.open(p, 'w', encoding='utf-8').write(s)
print('role ui patched')
