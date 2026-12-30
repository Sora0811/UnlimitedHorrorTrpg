import io, re, json, collections

base = 'md-v2/資源/專長/'
files = [('建卡專長', '建卡專長', None), ('互動系專長', '一般專長', '互動系'), ('心智系專長', '一般專長', '心智系'),
         ('生理系專長', '一般專長', '生理系'), ('戰鬥系專長', '戰鬥專長', None), ('輪迴隊專長', '輪迴隊專長', None)]

def clean(nm):
    nm = re.sub(r'\s*[（(]\s*[\d~～\-–—\s]+\s*[）)]\s*$', '', nm).strip()
    return nm

groups = collections.OrderedDict()
for fn, cat, sub in files:
    s = io.open(base + fn + '.md', encoding='utf-8').read()
    names = [clean(x) for x in re.findall(r'^## (.+)$', s, re.M)]
    groups[fn] = [{'id': 'specialty_' + nm, 'name': nm, 'category': cat, 'subcategory': sub, 'file': fn} for nm in names]

# 超魔
s = io.open(base + '超魔專長.md', encoding='utf-8').read()
lines = s.split('\n')
cur = None
entries = []
for ln in lines:
    m = re.match(r'^(#{2,3}) (.+)$', ln)
    if m:
        nm = m.group(2).strip()
        if '超魔專長' in nm:
            cur = nm.replace('超魔專長', '')
            continue
        nm2 = nm.split(' ')[0]
        entries.append({'id': 'specialty_' + nm2, 'name': nm2, 'category': '超魔專長', 'subcategory': cur, 'file': '超魔專長'})
    elif '血之代償' in ln and cur:
        pass
# add 血之代償 manually if not present
for extra in ('血之代償', '血液超魔'):
    if not any(e['name'] == extra for e in entries):
        entries.insert(6, {'id': 'specialty_' + extra, 'name': extra, 'category': '超魔專長', 'subcategory': '一階', 'file': '超魔專長'})
groups['超魔專長'] = entries

total = sum(len(v) for v in groups.values())
print('specialty total', total)
for k, v in groups.items():
    print(k, len(v), '、'.join(x['name'] for x in v)[:140])
io.open('work/_specialty_manifest.json', 'w', encoding='utf-8').write(json.dumps(groups, ensure_ascii=False, indent=1))

# batches S1, S2
pilots = {'特殊身份', '洞察人心', '鋼鐵意志', '方向感', '暗器大師', '能量池強化', '穿透'}
all_entries = [x for v in groups.values() for x in v]
b1 = [x for x in all_entries if x['file'] in ('建卡專長', '互動系專長', '心智系專長', '生理系專長', '超魔專長')]
b2 = [x for x in all_entries if x['file'] in ('戰鬥系專長', '輪迴隊專長')]
print('S1', len(b1), 'S2', len(b2))
out = ['# 專長批次名單（2026-12-29）\n', 'id 前綴 specialty_；輸出 data/specialty/<id>.json；source = 資源/專長/<file>。\n']
for bn, lst in (('S1', b1), ('S2', b2)):
    out.append(f'## {bn}（{len(lst)} 條）\n')
    out.append('| id | name | category | subcategory | file |')
    out.append('|---|---|---|---|---|')
    for x in lst:
        out.append(f"| {x['id']} | {x['name']} | {x['category']} | {x['subcategory'] or ''} | {x['file']} |")
    out.append('')
io.open('work/rules-research/_SPECIALTY_BATCHES.md', 'w', encoding='utf-8').write('\n'.join(out))
