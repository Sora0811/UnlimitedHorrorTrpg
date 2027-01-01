# -*- coding: utf-8 -*-
"""R1 逐級前提補齊：把 levels.rows[].text 中獨立成段的『前提：…』移入 row.prerequisite（原文照錄，僅去欄位前綴）。
不處理句中的「…的前提…」等語句（留在 text，頁面與複製仍看得到）。"""
import json, io, glob, re

changed = 0; rows = 0; skipped = []
for p in sorted(glob.glob('data/*/*.json')):
    if p.replace('\\', '/').startswith('data/index/'):
        continue
    x = json.load(io.open(p, encoding='utf-8'))
    did = False
    for s in x.get('sections', []):
        if s.get('kind') != 'levels':
            continue
        for r in s.get('rows', []):
            if r.get('prerequisite'):
                continue
            v = str(r.get('text') or '')
            if '前提' not in v:
                continue
            paras = v.split('\n\n')
            hit = [i for i, q in enumerate(paras) if re.match(r'^\s*前提[：:]', q.strip())]
            if not hit:
                continue
            if len(hit) > 1:
                skipped.append((x['name'], r.get('level'), 'multi'))
                continue
            i = hit[0]
            val = re.sub(r'^\s*前提[：:]\s*', '', paras[i].strip()).strip()
            rest = [q for j, q in enumerate(paras) if j != i]
            nv = '\n\n'.join(rest)
            r['prerequisite'] = val
            r['text'] = nv
            did = True; rows += 1
    if did:
        io.open(p, 'w', encoding='utf-8').write(json.dumps(x, ensure_ascii=False, indent=1))
        changed += 1
print('rows extracted', rows, 'docs', changed, 'skipped', skipped[:5])
