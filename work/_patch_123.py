# -*- coding: utf-8 -*-
import io

# 1) render_resource.css: add .price-rule
p = 'build/render_resource.py'
s = io.open(p, encoding='utf-8').read()
old = 'white-space:nowrap}\n.lv-branch{'
new = 'white-space:nowrap}\n.price-rule{background:#f4f4f2;border-color:#d8d8d3;color:#6b6b66;font-weight:600}\n.price-rule small{font-size:.72rem;font-weight:400;margin-left:2px}\n.lv-branch{'
assert s.count(old) == 1, ('css count', s.count(old))
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)

# 2) script.js: kindRank include level-row kinds
p = 'reader/script.js'
s = io.open(p, encoding='utf-8').read()
old = "      const kindRank = { '附屬': 0, '子資源': 0, '資源': 1, '技能': 2, '特性': 3, '物品': 4, '專長': 4 };"
new = "      const kindRank = { '附屬': 0, '子資源': 0, '資源': 1, '血統': 1, '改造': 1, '稱號': 1, '瞳術': 1, '修真': 1, '魔導書': 1, '技藝': 1, '技能': 2, '特性': 3, '物品': 4, '專長': 4 };"
assert s.count(old) == 1, ('kindRank count', s.count(old))
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
print('patched 123')
