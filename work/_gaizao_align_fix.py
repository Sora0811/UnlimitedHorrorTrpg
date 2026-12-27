import json, io, glob, os

FOLDER = {
    '科技本質改造': '科技本質',
    '特異本質改造': '特異本質',
    '魔幻本質類改造': '魔幻本質',
}
changed = []
for p in sorted(glob.glob('data/gaizao/*.json')):
    x = json.load(io.open(p, encoding='utf-8'))
    src = x.get('source', '')
    parts = src.split('/')
    folder = parts[2] if len(parts) > 2 else ''
    ch = False
    e = x.get('essence')
    if e is None or (isinstance(e, str) and not e.strip()):
        if folder in FOLDER:
            x['essence'] = FOLDER[folder]
            ch = True
    elif isinstance(e, str) and e.replace(' ', '') in ('特異本質', '科技本質', '魔幻本質'):
        ne = e.replace(' ', '')
        if ne != e:
            x['essence'] = ne
            ch = True
    if 'notes' not in x:
        x['notes'] = []
        ch = True
    if ch:
        io.open(p, 'w', encoding='utf-8').write(json.dumps(x, ensure_ascii=False, indent=2) + '\n')
        changed.append((os.path.basename(p), x.get('essence')))
print('changed', len(changed))
for c in changed[:60]:
    print(' ', c)
