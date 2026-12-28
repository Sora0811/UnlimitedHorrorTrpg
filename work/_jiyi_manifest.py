import os, glob, io, json, collections

base = 'md-v2/資源/技藝'
fs = glob.glob(base + '/**/*.md', recursive=True)
rel = sorted(f[len(base) + 1:].replace(os.sep, '/')[:-3] for f in fs)
lines = {r: io.open(base + '/' + r + '.md', encoding='utf-8').read().count('\n') + 1 for r in rel}
by = collections.defaultdict(list)
for r in rel:
    by[r.split('/')[0]].append(r)


def info(r):
    nm = r.split('/')[-1]
    return {'rel': r, 'id': 'jiyi_' + nm, 'name': nm}


groups = collections.OrderedDict()
groups['J1'] = [info(r) for r in by['任意武器'] + by['弓箭類'] + by['槍械技藝']]
groups['J2'] = [info(r) for r in by['其他能力'][:18]]
groups['J3'] = [info(r) for r in by['其他能力'][18:] + by['指法'] + by['施法能力']]
groups['J4'] = [info(r) for r in by['劍法_刀法'][:16]]
groups['J5'] = [info(r) for r in by['劍法_刀法'][16:]]
groups['J6'] = [info(r) for r in by['心法'] + by['護身勁']]
groups['J7'] = [info(r) for r in by['槍法'] + by['重武器'] + by['風姿物語']]
groups['J8'] = [info(r) for r in by['特殊招式'][:14]]
groups['J9'] = [info(r) for r in by['特殊招式'][14:] + by['白家武學']]
groups['J10'] = [info(r) for r in by['身法'] + by['特殊武器']]
groups['J11'] = [info(r) for r in by['肉搏技藝'][:15]]
groups['J12'] = [info(r) for r in by['肉搏技藝'][15:]]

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
          '|', '、'.join(x['name'] for x in v)[:130])
io.open('work/_jiyi_manifest.json', 'w', encoding='utf-8').write(json.dumps(groups, ensure_ascii=False, indent=1))
out = ['# 技藝批次名單（2026-12-28）\n', 'id 前綴 jiyi_；輸出 data/jiyi/<id>.json；原文 rel = 資源/技藝/<rel>。\n']
for k, v in groups.items():
    out.append(f'## {k}（{len(v)} 檔）\n')
    out.append('| md-v2 rel | id | name | 原文 rel |')
    out.append('|---|---|---|---|')
    for x in v:
        out.append(f"| {x['rel']}.md | {x['id']} | {x['name']} | {x['rel']} |")
    out.append('')
io.open('work/rules-research/_JIYI_BATCHES.md', 'w', encoding='utf-8').write('\n'.join(out))
