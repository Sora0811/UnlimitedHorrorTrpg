# -*- coding: utf-8 -*-
"""薩滿祭司：把 4 個附屬（圖騰、幽魂狼、土元素、火元素）拆成子資料來源；
並把「製作圖騰」特性內嵌的圖騰規格移出（只留製造規則），加 children 連結。
用法：python build/split_shaman_children.py（可重跑）
"""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOTHER = os.path.join(ROOT, 'data', 'title', 'title_薩滿祭司.json')
CHILD_DIR = os.path.join(ROOT, 'data', 'child')
os.makedirs(CHILD_DIR, exist_ok=True)


def short(name):
    return re.split(r'[（(]', name)[0].strip() or name


def main():
    m = json.load(io.open(MOTHER, encoding='utf-8'))
    att = next((s for s in m['sections'] if s.get('kind') == 'attachments'), None)
    already = att is None
    if att is not None:
        children = []
        for it in att.get('items', []):
            sn = short(it['name'])
            cid = f"title_薩滿祭司/{sn}"
            c = {
                'schema': 'uhtrpg-resource/1',
                'id': cid,
                'type': '子資源',
                'subtype': '召喚物・附屬',
                'name': it['name'],
                'parent': 'title_薩滿祭司',
                'parent_name': '薩滿祭司',
                'relation': it.get('relation', '生成'),
                'source': m.get('source', ''),
                'essence': None, 'prerequisite': None, 'oncePrice': None,
                'summary': '',
                'sections': [{'kind': 'prose', 'title': '說明', 'text': it.get('text', ''), 'ref': it.get('ref')}],
                'notes': [],
            }
            io.open(os.path.join(CHILD_DIR, cid.replace('/', '__') + '.json'), 'w', encoding='utf-8').write(
                json.dumps(c, ensure_ascii=False, indent=2))
            children.append({'name': it['name'], 'id': cid, 'relation': it.get('relation', '生成'), 'ref': it.get('ref')})
        newsecs = []
        for s in m['sections']:
            if s is att:
                newsecs.append({'kind': 'children', 'title': '附屬與生成物（子資料來源）', 'items': children})
            else:
                newsecs.append(s)
        m['sections'] = newsecs
        print('children', len(children), 'created')
    # 製作圖騰：移出內嵌圖騰規格
    for s in m['sections']:
        if s.get('kind') != 'features':
            continue
        for it in s.get('items', []):
            if it.get('name') == '製作圖騰' and not it.get('children'):
                text = it.get('text', '')
                idx = text.find('圖騰：它是一根')
                if idx > 0:
                    it['text'] = text[:idx].rstrip()
                    it['children'] = [{'id': 'title_薩滿祭司/圖騰', 'name': '圖騰'}]
                    print('製作圖騰 trimmed to', len(it['text']), 'chars + child link')
    io.open(MOTHER, 'w', encoding='utf-8').write(json.dumps(m, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
