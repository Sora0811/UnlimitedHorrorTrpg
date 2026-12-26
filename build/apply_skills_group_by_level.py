# -*- coding: utf-8 -*-
"""把多個 skills section 的稱號合併為一個「技能（依等級）」section（group_by=level）。

18 檔：反擊咒術士、太陽階梯、怪物獵人、戰士、植物師、武僧路線、決鬥者、狩魔獵人、獵人、
皇家護衛、絕地武士_西斯武士、聖騎士、聖鬥士、舞者、薩滿祭司、術士、青蓮劍歌、鬼滅之刃。
保留所有技能 items（只排序、不合併/不刪除）；branch 值原樣保留（group_by=level 時作為等級內子分組）。
可重跑（已是單一 group_by=level section 則略過）。
"""
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TD = os.path.join(ROOT, 'data', 'title')
NAMES = ['反擊咒術士', '太陽階梯', '怪物獵人', '戰士', '植物師', '武僧路線', '決鬥者', '狩魔獵人', '獵人',
         '皇家護衛', '絕地武士_西斯武士', '聖騎士', '聖鬥士', '舞者', '薩滿祭司', '術士', '青蓮劍歌', '鬼滅之刃']
CUSTOM_ORDER = {
    '反擊咒術士': ['跟隨稱號 D–S', 'D', 'C', 'B', 'A', 'S'],
    '怪物獵人': ['D', 'C', 'B', '1', '2', '3', '1-5'],
    '狩魔獵人': ['D', 'C', 'B', 'A', 'AA', '一級', '二級', '三級'],
    '獵人': ['D', 'C', '1 級', '2 級', '3 級', '4 級', '5 級'],
    '絕地武士_西斯武士': ['D', 'C', 'B', '1', '2', '3'],
}


def main():
    for nm in NAMES:
        p = os.path.join(TD, f'title_{nm}.json')
        d = json.load(io.open(p, encoding='utf-8'))
        sk = [(i, s) for i, s in enumerate(d['sections']) if s['kind'] == 'skills']
        if len(sk) < 2:
            print('skip', nm, 'skills sections', len(sk))
            continue
        items = []
        branch_order = []
        for _, sec in sk:
            for it in sec['items']:
                items.append(it)
                b = it.get('branch') or ''
                if b and b not in branch_order:
                    branch_order.append(b)
        lv_seen = []
        for it in items:
            lv = it.get('level') or ''
            if lv and lv not in lv_seen:
                lv_seen.append(lv)
        std = ['D', 'C', 'B', 'A', 'AA', 'S']
        lo = CUSTOM_ORDER.get(nm) or ([x for x in std if x in lv_seen] + [x for x in lv_seen if x not in std])
        li = {lv: i for i, lv in enumerate(lo)}
        bi = {b: i for i, b in enumerate(branch_order)}
        items.sort(key=lambda it: (li.get(it.get('level') or '', 99),
                                   bi.get(it.get('branch') or '', -1) if (it.get('branch') or '') else -1))
        newsec = {'kind': 'skills', 'title': '技能（依等級）', 'group_by': 'level',
                  'level_order': lo, 'branch_order': branch_order, 'items': items}
        first = sk[0][0]
        drop = {i for i, _ in sk[1:]}
        newsecs = []
        for i, s in enumerate(d['sections']):
            if i == first:
                newsecs.append(newsec)
            elif i in drop:
                continue
            else:
                newsecs.append(s)
        d['sections'] = newsecs
        notes = d.setdefault('notes', [])
        n = '【技能依等級重排 2026-12-26】原 %d 個 skills section 合併為「技能（依等級）」，group_by=level：level_order=%s、branch_order=%s；所有技能保留未刪。' % (len(sk), lo, branch_order)
        if n not in notes:
            notes.append(n)
        io.open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2))
        print('merged', nm, 'sections', len(sk), 'items', len(items), 'levels', lo)


if __name__ == '__main__':
    main()
