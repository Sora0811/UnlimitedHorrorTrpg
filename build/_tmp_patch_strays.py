# -*- coding: utf-8 -*-
"""把三份 REG 的『無段號（HTML 游離 span）』改成子段號 pN+k。"""
import io

R = [
    ('work/experiment/v6/reg/title_死亡騎士.md', 'p162+1'),
    ('work/experiment/v6/reg/title_信息員.md', 'p45+1'),
    ('work/experiment/v6/reg/bloodline_刺客_刺客信條.md', 'p5+1～p5+7'),
]
for f, sub in R:
    t = io.open(f, encoding='utf-8').read()
    for a, b in [
        ('無段號（HTML 游離 span）', sub),
        ('無段號（HTML 游離 span）', sub),
        ('（游離 SPAN）', f'（{sub}）'),
        ('p5 後游離 SPAN', sub),
        ('p5 後、p6 前之游離 SPAN', f'{sub}（在 p5 後、p6 前）'),
        ('無段號游離 SPAN', sub),
        ('游離 SPAN', sub),
        ('p5 後（無段號）', sub),
        ('游離 span', sub),
        ('無段號', sub),
    ]:
        t = t.replace(a, b)
    io.open(f, 'w', encoding='utf-8').write(t)
    print('patched', f, '->', sub)
