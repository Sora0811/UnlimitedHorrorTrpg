import json, io
g = json.load(io.open('work/_gaizao_manifest.json', encoding='utf-8'))
out = ['# 改造批次名單（全開，2026-12-27）\n', '已做（勿重做）：機裝體（data/title/title_機裝體.json）、太陽階梯（data/title/title_太陽階梯.json）、不死人、克圖格亞、假面騎士Amazon、假面騎士（總綱）（data/gaizao/）。\n']
for k in sorted(g):
    out.append(f'## {k}（{len(g[k])} 檔）\n')
    out.append('| md-v2 rel | id | name | 原文 rel |')
    out.append('|---|---|---|---|')
    for x in g[k]:
        rel = x['rel']
        out.append(f"| {rel}.md | {x['id']} | {x['name']} | {rel} |")
    out.append('')
io.open('work/rules-research/_GAIZAO_BATCHES.md', 'w', encoding='utf-8').write('\n'.join(out))
print('wrote', len(g), 'groups', sum(len(v) for v in g.values()))
