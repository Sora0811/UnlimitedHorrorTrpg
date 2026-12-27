import json, io, glob, re

rx = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄')
files = sorted(glob.glob('data/gaizao/*.json')) + ['data/title/title_機裝體.json', 'data/title/title_太陽階梯.json']
orphan = 0
hits = 0
refs = 0
bad = 0
for p in files:
    d = json.load(io.open(p, encoding='utf-8'))
    feats = {(i.get('level'), i.get('name')) for s in d['sections'] if s['kind'] == 'features' for i in s['items']}
    for s in d['sections']:
        if s['kind'] == 'levels':
            for r in s['rows']:
                for t in r.get('traits', []):
                    if (r['level'], t['name']) not in feats:
                        orphan += 1
                        if bad < 12:
                            print('orphan', d['name'], r['level'], t['name']); bad += 1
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
print('files', len(files), 'trait orphans', orphan, 'regex hits', hits, 'refs', refs)
