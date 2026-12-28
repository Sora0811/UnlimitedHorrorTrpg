import json, io, glob, re

rx = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄')
files = sorted(glob.glob('data/bloodline/*.json'))
orphan = orphanF = 0
hits = 0
refs = 0
notes_bad = 0
bad = 0
orphan_list = []
for p in files:
    try:
        d = json.load(io.open(p, encoding='utf-8'))
    except Exception as e:
        print('BADJSON', p, e); bad += 1; continue
    feats = [(i.get('level'), i.get('name')) for s in d['sections'] if s['kind'] == 'features' for i in s['items']]
    fset = set(feats)
    traits = []
    for s in d['sections']:
        if s['kind'] == 'levels':
            for r in s['rows']:
                for t in r.get('traits', []):
                    traits.append((r['level'], t['name']))
                if 'ref' in r:
                    refs += 1
        for it in s.get('items', []):
            if 'ref' in it:
                refs += 1

    def add(t):
        global hits
        if isinstance(t, str) and rx.search(t):
            hits += 1
    add(d.get('summary'))
    for s in d['sections']:
        k = s['kind']
        if k == 'levels':
            for r in s['rows']:
                for f in ('text', 'special', 'attributes', 'price', 'pool'):
                    add(r.get(f))
                if isinstance(r.get('trees'), list):
                    for t in r['trees']:
                        add(t)
        elif k == 'features':
            for it in s['items']:
                add(it.get('text'))
        elif k == 'skills':
            for it in s['items']:
                for f in ('action', 'cost', 'range', 'area', 'target', 'duration', 'text', 'effect', 'note', 'power', 'profession', 'components', 'keywords', 'opposed', 'prerequisite'):
                    add(it.get(f))
        elif k == 'attachments':
            for it in s['items']:
                add(it.get('text'))
        elif k == 'prose':
            add(s.get('text'))
    for t in traits:
        if t not in fset:
            orphan += 1
            if len(orphan_list) < 20:
                orphan_list.append((d.get('name'), t))
    tset = set(traits)
    for f in feats:
        if f not in tset:
            orphanF += 1
    if d.get('notes') not in ([], None):
        notes_bad += 1
print('files', len(files), 'badjson', bad, 'trait orphans', orphan, 'extra features', orphanF, 'regex hits', hits, 'refs', refs, 'notes nonempty', notes_bad)
for x in orphan_list:
    print('  orphan', x)
