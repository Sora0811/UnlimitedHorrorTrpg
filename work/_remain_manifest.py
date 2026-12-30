import os, glob, io, json, collections

def lines(p):
    return io.open(p, encoding='utf-8').read().count('\n') + 1

# ---------- 物品 ----------
base = 'md-v2/資源/物品'
rels = sorted(f[len(base) + 1:].replace(os.sep, '/')[:-3] for f in glob.glob(base + '/**/*.md', recursive=True))
w = []
for r in rels:
    nm = r.split('/')[-1]
    top = r.split('/')[0]
    w.append({'rel': r, 'id': 'wupin_' + r.replace('/', '_'), 'name': nm, 'topdir': top,
              'lines': lines(base + '/' + r + '.md')})
print('wupin', len(w), sum(x['lines'] for x in w))
# greedy pack by dir order, threshold 4200 lines
groups = collections.OrderedDict(); cur = []; nl = 0; gi = 0
for x in w:
    if cur and (nl + x['lines'] > 4200 or len(cur) >= 14):
        gi += 1; groups[f'W{gi}'] = cur; cur = []; nl = 0
    cur.append(x); nl += x['lines']
if cur:
    gi += 1; groups[f'W{gi}'] = cur
print('wupin groups', len(groups), [(k, len(v), sum(y['lines'] for y in v)) for k, v in groups.items()])
io.open('work/_wupin_manifest.json', 'w', encoding='utf-8').write(json.dumps(groups, ensure_ascii=False, indent=1))
out = ['# 物品批次名單（2026-12-29）\n', 'id 前綴 wupin_；輸出 data/wupin/<id>.json；原文 rel = 資源/物品/<rel>。\n']
for k, v in groups.items():
    out.append(f'## {k}（{len(v)} 檔，{sum(y["lines"] for y in v)} 行）\n')
    out.append('| md-v2 rel | id | name | 原文 rel |')
    out.append('|---|---|---|---|')
    for x in v:
        out.append(f"| {x['rel']}.md | {x['id']} | {x['name']} | {x['rel']} |")
    out.append('')
io.open('work/rules-research/_WUPIN_BATCHES.md', 'w', encoding='utf-8').write('\n'.join(out))

# ---------- 能量池 ----------
base = 'md-v2/資源/能量池'
rels = sorted(f[len(base) + 1:].replace(os.sep, '/')[:-3] for f in glob.glob(base + '/**/*.md', recursive=True))
names = collections.Counter(r.split('/')[-1] for r in rels)
print('nengliangchi basename dups', {k: v for k, v in names.items() if v > 1})
en = []
for r in rels:
    nm = r.split('/')[-1]
    en.append({'rel': r, 'id': 'nengliangchi_' + nm, 'name': nm, 'dir': '/'.join(r.split('/')[:-1]),
               'lines': lines(base + '/' + r + '.md')})
print('nengliangchi', len(en), sum(x['lines'] for x in en))
groups = collections.OrderedDict(); cur = []; nl = 0; gi = 0
for x in en:
    if cur and (nl + x['lines'] > 3400 or len(cur) >= 12):
        gi += 1; groups[f'E{gi}'] = cur; cur = []; nl = 0
    cur.append(x); nl += x['lines']
if cur:
    gi += 1; groups[f'E{gi}'] = cur
print('nengliangchi groups', len(groups), [(k, len(v), sum(y['lines'] for y in v)) for k, v in groups.items()])
io.open('work/_nengliangchi_manifest.json', 'w', encoding='utf-8').write(json.dumps(groups, ensure_ascii=False, indent=1))
out = ['# 能量池批次名單（2026-12-29）\n', 'id 前綴 nengliangchi_；輸出 data/nengliangchi/<id>.json；原文 rel = 資源/能量池/<rel>。\n']
for k, v in groups.items():
    out.append(f'## {k}（{len(v)} 檔，{sum(y["lines"] for y in v)} 行）\n')
    out.append('| md-v2 rel | id | name | 原文 rel |')
    out.append('|---|---|---|---|')
    for x in v:
        out.append(f"| {x['rel']}.md | {x['id']} | {x['name']} | {x['rel']} |")
    out.append('')
io.open('work/rules-research/_NENGLIANGCHI_BATCHES.md', 'w', encoding='utf-8').write('\n'.join(out))
