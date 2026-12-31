# -*- coding: utf-8 -*-
"""① priceDefault/effectivePrice；② 稱號特性 level 補位 + special 改回原文。"""
import json, io, glob, os

BLOOD = {'D': 'D+600', 'C': 'C+1200', 'B': 'B+3600', 'A': 'A+7200', 'AA': 'AA+10800', 'S': 'S+14400'}
TITLE = {'D': 'D+1000', 'C': 'C+2000', 'B': 'B+4000', 'A': 'A+8000', 'AA': 'AA+12000', 'S': 'S+16000'}
TABLES = {'血統': BLOOD, '瞳術': BLOOD, '稱號': TITLE}

# ② special manual overrides: (file_basename, level, label) -> text
MANUAL = {
    ('title_FLAG.json', 'A', '終極 FLAG 使用者'): '每次劇情世界可攜帶 8 個模因。\n\nFLAG 產生的影響在數值部分的加值上限爲 16.\n\n再贈送 2 個模因。',
    ('title_化妝師.json', 'D', '畫面'): '由於沒有能量池，額外獲得 1 個特性。',
    ('title_奇蹟劍士.json', 'D', '菜 鳥劍士'): '由於沒有能量池，額外獲得一個特性',
    ('title_奇蹟劍士.json', 'B', '榮譽帝王劍士'): '開啓技能樹，額外減少一個特性',
    ('title_牧師路線.json', 'B', '牧師訓練'): '由於沒有技能樹，額外獲得 1 個特性。',
    ('title_牧師路線.json', 'A', '神官訓練'): '由於沒有技能樹，額外獲得 1 個特性。',
    ('title_精血養劍術.json', 'C', ''): '分數翻倍再翻倍，額外獲得 2 個特性',
    ('title_詠唱師.json', 'D', '預詠唱使'): '無能量池，增加一個特性',
    ('title_植物師.json', 'D', ''): '',
    ('title_黑客.json', 'D', ''): '',
}

auto = json.load(io.open('work/_special_fix_map.json', encoding='utf-8'))

stats = {'docs': 0, 'rows': 0, 'default_set': 0, 'effective_set': 0, 'feat_level_fixed': 0,
         'special_fixed': 0, 'special_manual': 0}

for p in sorted(glob.glob('data/*/*.json')):
    if p.replace('\\', '/').startswith('data/index/'):
        continue
    x = json.load(io.open(p, encoding='utf-8'))
    if not isinstance(x, dict):
        continue
    stats['docs'] += 1
    table = TABLES.get(x.get('type'), {})
    fname = os.path.basename(p).replace('\\', '/')
    # ① priceDefault / effectivePrice for every levels row
    for s in x.get('sections', []):
        if s.get('kind') != 'levels':
            continue
        for r in s.get('rows', []):
            stats['rows'] += 1
            lv = str(r.get('level'))
            d = table.get(lv)
            r['priceDefault'] = d
            eff = r.get('price') if r.get('price') else d
            r['effectivePrice'] = eff
            if d:
                stats['default_set'] += 1
            if eff:
                stats['effective_set'] += 1

    if x.get('type') == '稱號' or fname.startswith('title_'):
        # ② trait level assignment
        rows = [r for s in x.get('sections', []) if s.get('kind') == 'levels' for r in s['rows']]
        ref_levels = {}
        for r in rows:
            for t in r.get('traits') or []:
                ref_levels.setdefault(t.get('name'), set()).add(str(r.get('level')))
        for s in x.get('sections', []):
            if s.get('kind') != 'features':
                continue
            for it in s.get('items', []):
                if it.get('level') in (None, ''):
                    lvs = ref_levels.get(it.get('name'))
                    if lvs and len(lvs) == 1:
                        it['level'] = list(lvs)[0]
                        stats['feat_level_fixed'] += 1
        # ② special fixes
        rows2 = [r for s in x['sections'] if s['kind'] == 'levels' for r in s['rows']]
        amap = auto.get(p, {})
        for ri, r in enumerate(rows2):
            key = (fname, str(r.get('level')), (r.get('label') or '').strip())
            if key in MANUAL:
                r['special'] = MANUAL[key]
                stats['special_manual'] += 1
                stats['special_fixed'] += 1
            elif str(ri) in amap:
                # only apply auto if it was flagged mismatch in JSON at extraction time; already is
                r['special'] = amap[str(ri)]
                stats['special_fixed'] += 1

    io.open(p, 'w', encoding='utf-8').write(json.dumps(x, ensure_ascii=False, indent=1))

print(stats)
