import json, io, glob, re

rx = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|R\d{2}|M-\d+')
for sub in ('xiuzhen', 'doujutsu'):
    orphan = 0
    sknull = 0
    hits = 0
    files = 0
    details = []

    def add(t):
        global hits
        if isinstance(t, str) and rx.search(t):
            hits += 1

    for p in sorted(glob.glob(f'data/{sub}/*.json')):
        if any(x in p for x in ('體修', '五行仙靈元法', '寫輪眼', '直死魔眼')):
            continue
        d = json.load(io.open(p, encoding='utf-8'))
        files += 1
        nm = d['name']
        feats = {(i.get('level'), i.get('name')) for s in d['sections'] if s['kind'] == 'features' for i in s['items']}
        tr = []
        for s in d['sections']:
            if s['kind'] == 'levels':
                for r in s['rows']:
                    for t in r.get('traits', []):
                        tr.append((r['level'], t['name']))
            if s['kind'] == 'skills':
                for it in s['items']:
                    if not (it.get('text') or '').strip() and not (it.get('effect') or '').strip():
                        sknull += 1
                        if len(details) < 8:
                            details.append(('emptySkill', nm, it['name'], (it.get('note') or '')[:30]))
        miss = [t for t in tr if t not in feats]
        if miss:
            orphan += len(miss)
            if len(details) < 16:
                details.append(('orphan', nm, len(miss), miss[:3]))
        add(d.get('summary'))
        for s in d['sections']:
            k = s['kind']
            if k == 'levels':
                for r in s['rows']:
                    for f in ('text', 'special', 'attributes'):
                        add(r.get(f))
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
    print('==', sub, 'files', files, 'orphans', orphan, 'empty skill', sknull, 'regex hits', hits)
    for x in details[:14]:
        print('  ', x)
