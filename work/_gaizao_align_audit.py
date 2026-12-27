import json, io, glob, collections, re

files = sorted(glob.glob('data/gaizao/*.json')) + ['data/title/title_機裝體.json', 'data/title/title_太陽階梯.json']
keys = collections.Counter()
lt = collections.Counter()
ft = collections.Counter()
st = collections.Counter()
lvkeys = collections.Counter()
fkeys = collections.Counter()
skeys = collections.Counter()
ranks = collections.Counter()
ess = collections.Counter()
summ = collections.Counter()
once = collections.Counter()
branch = 0
notes_nonempty = 0
ref_present = 0
trait_types = collections.Counter()
label_pat = collections.Counter()
level_keys = collections.Counter()
ids = collections.Counter()
names = collections.Counter()
for p in files:
    d = json.load(io.open(p, encoding='utf-8'))
    ids[d.get('id')] += 1
    names[d.get('name')] += 1
    for k in d:
        keys[k] += 1
    ess[str(d.get('essence'))] += 1
    sv = d.get('summary')
    summ['None' if sv is None else ('""' if sv == '' else 'text')] += 1
    op = d.get('oncePrice')
    once['null' if op is None else ('""' if op == '' else 'set')] += 1
    if d.get('notes'):
        notes_nonempty += 1
    if d.get('particular'):
        pass
    if 'ref' in d:
        ref_present += 1
    for s in d.get('sections', []):
        k = s.get('kind')
        if k == 'levels':
            lt[str(s.get('title'))] += 1
        if k == 'features':
            ft[str(s.get('title'))] += 1
        if k == 'skills':
            st[str(s.get('title'))] += 1
        if k == 'levels':
            for r in s.get('rows', []):
                for kk in r:
                    lvkeys[kk] += 1
                if r.get('branch'):
                    branch += 1
                lvl = str(r.get('level'))
                if lvl == '一次性':
                    level_keys['一次性'] += 1
                elif re.fullmatch(r'(?:AA|S|A|B|C|D|SSS|BB|CC|DD)', lvl):
                    level_keys['std'] += 1
                elif lvl.startswith('第'):
                    level_keys['第N層'] += 1
                else:
                    level_keys['other:' + lvl] += 1
                for t in r.get('traits', []):
                    ranks[str(t.get('rank'))] += 1
        if k == 'features':
            for it in s.get('items', []):
                for kk in it:
                    fkeys[kk] += 1
                if 'ref' in it:
                    ref_present += 1
        if k == 'skills':
            for it in s.get('items', []):
                for kk in it:
                    skeys[kk] += 1
                if 'ref' in it:
                    ref_present += 1
print('files', len(files))
print('dup ids', {k: v for k, v in ids.items() if v > 1})
print('dup names', {k: v for k, v in names.items() if v > 1})
print('top keys', dict(keys))
print('essence', dict(ess))
print('summary', dict(summ))
print('oncePrice', dict(once))
print('notes nonempty', notes_nonempty, '| ref present', ref_present, '| branch rows', branch)
print('levels titles', dict(lt))
print('features titles', dict(ft))
print('skills titles', dict(st))
print('level keys', dict(lvkeys))
print('level value pattern', dict(level_keys))
print('feature keys', dict(fkeys))
print('skill keys', dict(skeys))
print('ranks', dict(ranks))
