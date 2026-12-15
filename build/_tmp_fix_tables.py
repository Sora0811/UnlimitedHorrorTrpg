# -*- coding: utf-8 -*-
"""把四份 REG 的 §2 階級表改成各類型自己的撰寫規則模板欄位。"""
import io

FILES = [
    ('work/experiment/v6/reg/title_二天一流.md', '稱號'),
    ('work/experiment/v6/reg/title_巫師路線.md', '稱號'),
    ('work/experiment/v6/reg/bloodline_光之戰士.md', '血統'),
    ('work/experiment/v6/reg/bloodline_第七律者_炎之律者.md', '血統'),
]
TITLE_HDR = '| 等級 | 價格 | 能量池 | 技能樹 | 特性（含標記） | 特殊 | 描述段號 |'
BLOOD_HDR = '| 等級 | 價格 | 屬性 | 能量池 | 技能樹 | 特性（含標記） | 特殊 | 描述段號 |'


def main():
    for f, typ in FILES:
        t = io.open(f, encoding='utf-8').read()
        i = t.find('## 2.')
        j = t.find('## 3.')
        lines = t[i:j].split('\n')
        ts = next(k for k, l in enumerate(lines) if l.startswith('|') and ('級名' in l or l.startswith('| 等級')))
        te = ts
        while te < len(lines) and lines[te].startswith('|'):
            te += 1
        newrows = []
        for r in lines[ts + 2:te]:
            c = [x.strip() for x in r.strip().strip('|').split('|')]
            if typ == '稱號':
                nm, lv = c[0], c[1]
                if nm in ('—', '') or lv == '—':
                    cell = '缺級'
                else:
                    cell = f'{nm}（{lv}）' if nm != lv else nm
                row = [cell, c[2], c[4], c[5], c[6], c[7], c[8]]
            else:
                nm = c[0]
                cell = '缺級' if nm in ('—', '') else nm
                row = [cell, c[2], c[4], c[5], c[6], c[7], c[8], c[9]]
            newrows.append('| ' + ' | '.join(row) + ' |')
        hdr = TITLE_HDR if typ == '稱號' else BLOOD_HDR
        n = len(hdr.split('|')) - 2
        lines[ts:te] = [hdr, '|' + '---|' * n] + newrows
        t2 = t[:i] + '\n'.join(lines) + t[j:]
        io.open(f, 'w', encoding='utf-8').write(t2)
        print('rewrote table:', f, len(newrows), 'rows')


if __name__ == '__main__':
    main()
