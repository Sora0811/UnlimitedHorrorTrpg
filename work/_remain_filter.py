import json, io

def write(manifest, pil, outp, title):
    g = json.load(io.open(manifest, encoding='utf-8'))
    out = ['# ' + title + '（2026-12-29，已扣 pilot）\n']
    n = 0
    for k, v in g.items():
        rem = [x for x in v if x['id'] not in pil]
        if not rem:
            continue
        n += len(rem)
        lines = sum(x.get('lines', 0) for x in rem)
        out.append(f'## {k}（{len(rem)} 檔，{lines} 行）\n| md-v2 rel | id | name | 原文 rel |\n|---|---|---|---|')
        for x in rem:
            out.append(f"| {x['rel']}.md | {x['id']} | {x['name']} | {x['rel']} |")
        out.append('')
    io.open(outp, 'w', encoding='utf-8').write('\n'.join(out))
    print(title, n)

write('work/_wupin_manifest.json',
      {'wupin_特異本質_D級武器', 'wupin_魔幻本質_D級武器', 'wupin_科技本質_D級系列武器_D級步槍系列', 'wupin_防具_科技輕甲', 'wupin_載具_D級機械類載具', 'wupin_物品附魔與改造_物品改造'},
      'work/rules-research/_WUPIN_REMAIN_BATCHES.md', '物品 remaining 批次')
write('work/_nengliangchi_manifest.json',
      {'nengliangchi_元氣', 'nengliangchi_殺氣', 'nengliangchi_查克拉概述', 'nengliangchi_精神力C級技能'},
      'work/rules-research/_NENGLIANGCHI_REMAIN_BATCHES.md', '能量池 remaining 批次')
