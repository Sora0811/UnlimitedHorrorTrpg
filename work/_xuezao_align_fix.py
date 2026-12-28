import json, io, glob, os

CAT = ('光明生物', '黑暗生物', '人類', '非人類', '一次性血統')
changed = []
for p in sorted(glob.glob('data/bloodline/*.json')):
    x = json.load(io.open(p, encoding='utf-8'))
    ch = False
    e = x.get('essence')
    if e in CAT:
        x['essence'] = None
        ch = True
    if 'notes' not in x:
        x['notes'] = []
        ch = True
    if ch:
        io.open(p, 'w', encoding='utf-8').write(json.dumps(x, ensure_ascii=False, indent=2) + '\n')
        changed.append(os.path.basename(p))
print('changed', len(changed))
for c in changed:
    print(' ', c)
