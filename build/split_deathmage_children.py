# -*- coding: utf-8 -*-
"""死靈法師：把「附屬與生成物」拆成獨立子資料來源（data/child/），
母檔改為 children 連結；風月專屬技能樹與學習說明移到「風月」子資源。

用法：python build/split_deathmage_children.py
（可重複執行：先還原母檔的 attachments 再拆）
"""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOTHER = os.path.join(ROOT, 'data', 'title', 'title_死靈法師.json')
CHILD_DIR = os.path.join(ROOT, 'data', 'child')
os.makedirs(CHILD_DIR, exist_ok=True)


def short_name(name):
    s = re.split(r'[（(]', name)[0].strip()
    return s or name


def main():
    d = json.load(io.open(MOTHER, encoding='utf-8'))
    secs = d['sections']
    att = next((s for s in secs if s.get('kind') == 'attachments'), None)
    if att is None:
        # already split (children 模式)：不重複拆
        print('already split: no attachments section')
        return
    items = att.get('items', [])
    # 風月 skills & prose
    feng_skills = [s for s in secs if s.get('kind') == 'skills' and ('風月' in (s.get('title') or '') or s.get('branch') == '風月')]
    feng_prose = [s for s in secs if s.get('kind') == 'prose' and '風月' in (s.get('title') or '')]

    children = []
    for it in items:
        name = it['name']
        sn = short_name(name)
        cid = f'title_死靈法師/{sn}'
        c = {
            'schema': 'uhtrpg-resource/1',
            'id': cid,
            'type': '子資源',
            'subtype': '召喚物・生成物',
            'name': name,
            'parent': 'title_死靈法師',
            'parent_name': '死靈法師',
            'relation': it.get('relation', '生成'),
            'source': d.get('source', ''),
            'essence': None,
            'prerequisite': None,
            'oncePrice': None,
            'summary': '',
            'sections': [
                {'kind': 'prose', 'title': '說明', 'text': it.get('text', ''), 'ref': it.get('ref')},
            ],
            'notes': [],
        }
        if sn == '風月':
            for s in feng_skills:
                c['sections'].append(json.loads(json.dumps(s, ensure_ascii=False)))
            for s in feng_prose:
                c['sections'].append(json.loads(json.dumps(s, ensure_ascii=False)))
        out = os.path.join(CHILD_DIR, cid.replace('/', '__') + '.json')
        io.open(out, 'w', encoding='utf-8').write(json.dumps(c, ensure_ascii=False, indent=2))
        children.append({'name': name, 'id': cid, 'relation': it.get('relation', '生成'), 'ref': it.get('ref')})

    # 母檔：移除風月樹/說明，把 attachments 換成 children
    newsecs = []
    for s in secs:
        if s is att:
            newsecs.append({'kind': 'children', 'title': '附屬與生成物（子資料來源）', 'items': children})
        elif s in feng_skills or s in feng_prose:
            continue
        else:
            newsecs.append(s)
    d['sections'] = newsecs
    notes = d.get('notes') or []
    note = '附屬與生成物（風月等 22 項）已獨立為子資料來源：data/child/title_死靈法師__*.json；母頁只保留清單連結，召喚物全文在各自子資源頁。'
    if note not in notes:
        notes.append(note)
    d['notes'] = notes
    io.open(MOTHER, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2))
    print('children', len(children), '-> data/child/ ; mother updated')


if __name__ == '__main__':
    main()
