# -*- coding: utf-8 -*-
"""把選定的 D/C 資源單位抽成「角色卡欄位」的示範（唯讀 data/*.json，輸出 _fill_demo.json）。"""
import json, io, glob, os

def load_all():
    out = []
    for p in glob.glob('data/*/*.json'):
        if p.replace('\\', '/').startswith('data/index/'):
            continue
        out.append(json.load(io.open(p, encoding='utf-8')))
    return out

DOCS = load_all()
BYNAME = {}
for d in DOCS:
    BYNAME.setdefault(d.get('name'), d)

def feats(x):
    fm = {}
    for s in x['sections']:
        if s['kind'] == 'features':
            for it in s['items']:
                fm[(it.get('branch') or None, it.get('level'), it.get('name'))] = it
    return fm

def level_unit(x, lv):
    fm = feats(x)
    rows = [r for s in x['sections'] if s['kind'] == 'levels' for r in s['rows'] if r.get('level') == lv]
    out = []
    for r in rows:
        traits = []
        for t in r.get('traits') or []:
            k1 = (r.get('branch') or None, r.get('level'), t.get('name'))
            k2 = (None, r.get('level'), t.get('name'))
            it = fm.get(k1) or fm.get(k2)
            traits.append({'name': t.get('name'), 'rank': t.get('rank'), 'text': (it or {}).get('text')})
        skills = [{'name': it.get('name'), 'level': it.get('level'), 'price': it.get('price')}
                  for s in x['sections'] if s['kind'] == 'skills' for it in s['items'] if it.get('level') == lv]
        out.append({
            'resource': x['name'], 'type': x.get('type'), 'level': r.get('level'), 'label': r.get('label'),
            'price': r.get('price'), 'priceDefault': r.get('priceDefault'),
            'effectivePrice': r.get('effectivePrice'), 'attributes': r.get('attributes'), 'pool': r.get('pool'),
            'trees': r.get('trees'), 'traits': traits, 'special': r.get('special'), 'text': r.get('text'),
            'prerequisite': x.get('prerequisite'), 'skills_at_level': skills,
        })
    return out

def item_unit(it, doc):
    return {
        'resource': doc['name'], 'name': it.get('name'), 'level': it.get('level'), 'price': it.get('price'),
        'essence': it.get('essence'), 'category': it.get('category'), 'size': it.get('size'),
        'text': it.get('text'), 'stats': it.get('stats'), 'abilities': it.get('abilities'),
        'prerequisite': it.get('prerequisite'),
    }

def find_item(name):
    for d in DOCS:
        for s in d.get('sections', []):
            if s.get('kind') == 'items':
                for it in s.get('items', []):
                    if it.get('name') == name:
                        return item_unit(it, d)
    return None

demo = {'血統': [], '改造': [], '物品': [], '稱號': []}
demo['血統'].append(level_unit(BYNAME['Orphnoch血統'], 'D')[0])
demo['血統'].append(level_unit(BYNAME['21世紀的夜霧殺人鬼'], 'D')[0])
x = BYNAME['保護者星靈']
demo['改造'] += level_unit(x, 'D') + level_unit(x, 'C')
for nm in ('空氣槍', '大橙丸', '空氣炮'):
    demo['物品'].append(find_item(nm))
for nm in ('古典盜賊訓練', '藥師', '魔彈射手', '超鏈者'):
    demo['稱號'] += level_unit(BYNAME[nm], 'D')
io.open('work/rules-research/_fill_demo.json', 'w', encoding='utf-8').write(json.dumps(demo, ensure_ascii=False, indent=1))

# summary
def s(unit):
    return (f"{unit.get('resource')} D {unit.get('price')!r} traits={[ (t['name'], bool(t['text'])) for t in unit['traits']]}"
            f" attrs={bool(unit.get('attributes'))} skills={len(unit.get('skills_at_level') or [])}")
for cat in ('血統', '改造', '稱號'):
    for u in demo[cat]:
        print(cat, '|', s(u))
for u in demo['物品']:
    print('物品 |', u['resource'], u['name'], u['level'], u['price'], u['category'], 'abil', len(u['abilities'] or []), 'text', bool(u['text']))
