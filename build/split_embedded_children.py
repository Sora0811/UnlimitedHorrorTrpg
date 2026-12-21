# -*- coding: utf-8 -*-
"""拆出「特性內嵌生成物／物品／招式」的先行案例：死靈法師「神之本源」內嵌的風月。

- 母資源 feature「神之本源」text：只留特性本身規則（第 1 段）
- 子資源 風月「說明」：留下第 2 段起（召喚條件、屬性、能力）
- feature 加 `children: [{id, name}]`：渲染器在特性文字後顯示「子資料來源 → 風月」連結
用法：python build/split_embedded_children.py（可重跑；已拆過會偵測）
"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOTHER = os.path.join(ROOT, 'data', 'title', 'title_死靈法師.json')
CHILD = os.path.join(ROOT, 'data', 'child', 'title_死靈法師__風月.json')


def main():
    m = json.load(io.open(MOTHER, encoding='utf-8'))
    c = json.load(io.open(CHILD, encoding='utf-8'))
    feat = None
    for s in m['sections']:
        if s.get('kind') == 'features':
            for it in s.get('items', []):
                if it.get('name') == '神之本源' and it.get('level') == 'D':
                    feat = it
    if feat is None:
        print('feature 神之本源 not found')
        return
    paras = feat['text'].split('\n\n')
    if len(paras) > 1:
        # 母：只留第 1 段；子：第 2 段起
        feat['text'] = paras[0]
        moved = '\n\n'.join(paras[1:])
        done = False
        for s in c['sections']:
            if s.get('kind') == 'prose' and s.get('title') == '說明':
                s['text'] = moved
                done = True
        if not done:
            print('child prose 說明 not found')
            return
        feat['children'] = [{'id': c['id'], 'name': c['name']}]
    elif not feat.get('children'):
        print('already split (feature text has 1 paragraph)')
        feat['children'] = [{'id': c['id'], 'name': c['name']}]
    # 連結召喚物子資料：死屍製作（D→死靈士兵、C→骷髏、B→殭屍、A→幽靈）
    cmap = {'D': '死靈士兵', 'C': '骷髏', 'B': '殭屍', 'A': '幽靈'}
    for s in m['sections']:
        if s.get('kind') != 'features':
            continue
        for it in s.get('items', []):
            if it.get('name') == '死屍製作' and it.get('level') in cmap:
                want = cmap[it['level']]
                for cs in m['sections']:
                    if cs.get('kind') == 'children':
                        for ch in cs.get('items', []):
                            if ch.get('name') == want:
                                it['children'] = [{'id': ch['id'], 'name': ch['name']}]
    io.open(MOTHER, 'w', encoding='utf-8').write(json.dumps(m, ensure_ascii=False, indent=2))
    io.open(CHILD, 'w', encoding='utf-8').write(json.dumps(c, ensure_ascii=False, indent=2))
    print('done: 神之本源 split/linked + 死屍製作 4 links')


if __name__ == '__main__':
    main()
