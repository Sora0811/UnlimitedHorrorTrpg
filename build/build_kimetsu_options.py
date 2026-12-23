# -*- coding: utf-8 -*-
"""鬼滅之刃：把「呼吸法」八種流派的選擇做成 options 區段。

- 呼吸法 D/C/B/A 特性文字：只留共通規則（移除 8 流派各自條文）
- options：8 個呼吸法（水/炎/音/霞/雷/獸/蟲/戀），benefits 收 D/C/B/A 條文
- 技能加 branch：開頭「水之呼吸…」等 → 該流派；其餘（呼吸·全集中）→ 共通
用法：python build/build_kimetsu_options.py（可重跑）
"""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, 'data', 'title', 'title_鬼滅之刃.json')
STYLES = [('水', '水之呼吸'), ('炎', '炎之呼吸'), ('音', '音之呼吸'), ('霞', '霞之呼吸'),
          ('雷', '雷之呼吸'), ('獸', '獸之呼吸'), ('蟲', '蟲之呼吸'), ('戀', '戀之呼吸')]
STYLE_RE = re.compile(r'^(水|炎|音|霞|雷|獸|蟲|戀)之呼吸：')
SKILL_RE = re.compile(r'^(水|炎|音|霞|雷|獸|蟲|戀)之呼吸')


QUOTE = '本稱號可反覆購買，但反覆購買本稱號只能夠獲得“呼吸法”特性帶來的好處，這意味着你反覆購買本稱號時可以再選擇一項你未獲得的呼吸法獲得，若你買了多個稱號，則其“呼吸法”後續需要如常購買升級，當你有多項呼吸法時，你能夠以一個自由動作同時啓動所有你已掌握的呼吸法並獲得對應的效果，不同呼吸法提供的修行加值可以疊加計算。'
NOTE = 'D 級選定一項並獲得（互斥）。本稱號可反覆購買，每多買一次可再選一項未獲得的呼吸法（見原文）；多項呼吸法可同時啓動、修行加值可疊加。此頁勾選多項＝預覽已掌握的多個呼吸法（不含重複購買計價）。'


def main():
    d = json.load(io.open(PATH, encoding='utf-8'))
    existing = next((s for s in d['sections'] if s.get('kind') == 'options'), None)
    if existing is not None:
        existing['note'] = NOTE
        existing['rule'] = QUOTE
        existing['allowMulti'] = True
        existing['previewMulti'] = True
        io.open(PATH, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2))
        print('already built: note/rule/allowMulti updated')
        return
    options = {sid: {'id': sid, 'name': name, 'benefits': {}} for sid, name in STYLES}
    for s in d['sections']:
        if s.get('kind') != 'features':
            continue
        for it in s.get('items', []):
            if it.get('name') != '呼吸法':
                continue
            paras = it['text'].split('\n\n')
            # 找第一個流派段
            first = next((i for i, p in enumerate(paras) if STYLE_RE.match(p.strip())), len(paras))
            general = paras[:first]
            groups = {}
            cur = None
            for p in paras[first:]:
                m = STYLE_RE.match(p.strip())
                if m:
                    cur = m.group(1)
                    groups.setdefault(cur, []).append(p.strip())
                elif cur:
                    groups[cur].append(p.strip())
            for sid, _ in STYLES:
                if sid in groups:
                    options[sid]['benefits'][it['level']] = '\n\n'.join(groups[sid])
            it['text'] = '\n\n'.join(general).rstrip()
    # options section
    opt = {
        'kind': 'options',
        'title': '呼吸法選擇',
        'choose': 1,
        'previewMulti': True,
        'allowMulti': True,
        'rule': QUOTE,
        'note': NOTE,
        'options': [options[sid] for sid, _ in STYLES],
    }
    # 插在 features 之後
    newsecs = []
    inserted = False
    for s in d['sections']:
        if s.get('kind') == 'options':
            continue
        newsecs.append(s)
        if s.get('kind') == 'features' and not inserted:
            newsecs.append(opt)
            inserted = True
    if not inserted:
        newsecs.append(opt)
    d['sections'] = newsecs
    # 技能 branch
    n = 0
    for s in d['sections']:
        if s.get('kind') != 'skills':
            continue
        for it in s.get('items', []):
            m = SKILL_RE.match(it.get('name', ''))
            it['branch'] = m.group(0) if m else '共通'
            n += 1
    io.open(PATH, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2))
    miss = [(sid, lv) for sid, _ in STYLES for lv in ('D', 'C', 'B', 'A') if lv not in options[sid]['benefits']]
    print('options', len(opt['options']), 'skills branch', n, 'missing', miss)


if __name__ == '__main__':
    main()
