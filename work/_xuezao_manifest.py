import os, glob, io, json, collections

base = 'md-v2/資源/血統'
fs = glob.glob(base + '/**/*.md', recursive=True)
rel = sorted(f[len(base) + 1:].replace(os.sep, '/')[:-3] for f in fs)
lines = {}
for r in rel:
    lines[r] = io.open(base + '/' + r + '.md', encoding='utf-8').read().count('\n') + 1


def info(r):
    parts = r.split('/')
    nm = parts[-1]
    if nm == '總綱':
        par = parts[-2]
        return {'rel': r, 'id': 'bloodline_' + par + '_總綱', 'name': par + '（總綱）'}
    if nm == '刺客（刺客信條）':
        return {'rel': r, 'id': 'bloodline_刺客_刺客信條', 'name': nm}
    return {'rel': r, 'id': 'bloodline_' + nm.replace('，', '_'), 'name': nm}


groups = collections.OrderedDict()
by = collections.defaultdict(list)
for r in rel:
    by[r.split('/')[0]].append(r)

groups['X1'] = [info(r) for r in by['一次性血統']]
h = by['人類']
groups['X2'] = [info(r) for r in h[:17]]
groups['X3'] = [info(r) for r in h[17:34]]
groups['X4'] = [info(r) for r in h[34:]]
groups['X5'] = [info(r) for r in by['光明生物']]
nn = by['非人類']
groups['X6'] = [info(r) for r in nn[:21]]
groups['X7'] = [info(r) for r in nn[21:38]]
groups['X8'] = [info(r) for r in nn[38:55]]
groups['X9'] = [info(r) for r in nn[55:]]
dk = by['黑暗生物']
groups['X10'] = [info(r) for r in dk[:18]]
groups['X11'] = [info(r) for r in dk[18:36]]
groups['X12'] = [info(r) for r in dk[36:]]

# sanity
seen = set()
tot = 0
for k, v in groups.items():
    tot += len(v)
    for x in v:
        assert x['rel'] not in seen
        seen.add(x['rel'])
print('groups', len(groups), 'total', tot)
for k, v in groups.items():
    print(k, len(v), 'lines', sum(lines[x['rel']] for x in v), 'max', max(lines[x['rel']] for x in v),
          '|', '、'.join(x['name'] for x in v)[:150])
io.open('work/_xuezao_manifest.json', 'w', encoding='utf-8').write(json.dumps(groups, ensure_ascii=False, indent=1))
out = ['# 血統批次名單（2026-12-28）\n', 'id 前綴 bloodline_；輸出 data/bloodline/<id>.json；原文 rel = 資源/血統/<rel>。\n']
for k, v in groups.items():
    out.append(f'## {k}（{len(v)} 檔）\n')
    out.append('| md-v2 rel | id | name | 原文 rel |')
    out.append('|---|---|---|---|')
    for x in v:
        out.append(f"| {x['rel']}.md | {x['id']} | {x['name']} | {x['rel']} |")
    out.append('')
io.open('work/rules-research/_XUEZAO_BATCHES.md', 'w', encoding='utf-8').write('\n'.join(out))
