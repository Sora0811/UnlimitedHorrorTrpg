import json, io, glob, os
changed = []
for p in sorted(glob.glob('data/jiyi/*.json')):
    x = json.load(io.open(p, encoding='utf-8'))
    ch = False
    for s in x.get('sections', []):
        if s.get('kind') == 'levels' and s.get('title') not in ('主體等級', None, ''):
            s['title'] = '主體等級'
            ch = True
    if 'notes' not in x:
        x['notes'] = []
        ch = True
    if ch:
        io.open(p, 'w', encoding='utf-8').write(json.dumps(x, ensure_ascii=False, indent=2) + '\n')
        changed.append(os.path.basename(p))
print('changed', len(changed), changed)
