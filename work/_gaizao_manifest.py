import json, io, os
from collections import defaultdict

ls = [l.strip()[:-3] for l in io.open('work/_gaizao_list.txt', encoding='utf-8-sig') if l.strip().endswith('.md')]
done = {'科技本質改造/機裝體', '特異本質改造/太陽階梯', '特異本質改造/不死人', '特異本質改造/克圖格亞',
        '特異本質改造/假面騎士/假面騎士Amazon', '特異本質改造/假面騎士/總綱'}
rem = [l for l in ls if l not in done]
print('remaining', len(rem))
base = defaultdict(list)
for l in rem:
    base[os.path.basename(l)].append(l)
dups = {k: v for k, v in base.items() if len(v) > 1}
print('duplicate basenames:', {k: len(v) for k, v in dups.items()})
for k, v in dups.items():
    print(' ', k, '->', v)

def info(l):
    parts = l.split('/')
    nm = parts[-1]
    if nm == '總綱':
        par = parts[-2]
        gid = 'gaizao_' + par + '_總綱'
        name = par + '（總綱）'
    elif len(base[nm]) > 1:
        gid = 'gaizao_' + '_'.join(parts[:-1] + [nm])
        name = nm
    else:
        gid = 'gaizao_' + nm
        name = nm
    return {'rel': l, 'name': name, 'id': gid}

groups = defaultdict(list)
for l in rem:
    parts = l.split('/')
    top = parts[0]
    sub = parts[1] if len(parts) > 2 else ''
    nm = parts[-1]
    if top == '科技本質改造':
        if parts[1] == '人機改造':
            groups['GZ2a'].append(info(l))
        else:
            groups['GZ2b'].append(info(l))
    elif top == '特異本質改造':
        if parts[1] == '假面騎士':
            groups['GZ3'].append(info(l))
        elif parts[1] in ('契約者', '蟲族改造'):
            groups['GZ3b'].append(info(l))
        elif parts[1] == '惡魔果實':
            groups['GZ4'].append(info(l))
        elif parts[1] in ('X戰警系列', '變種人系列'):
            groups['GZ5'].append(info(l))
        else:
            groups['GZ_TE'].append(info(l))
    elif top == '魔幻本質類改造':
        if parts[1] == '縫合怪_生體改造':
            groups['GZ8'].append(info(l))
        elif parts[1] in ('空間震精靈改造', '星靈改造'):
            groups['GZ9'].append(info(l))
        elif parts[1] in ('黑暗生物', '光明生物'):
            groups['GZ10'].append(info(l))
        else:
            groups['GZ_MO'].append(info(l))
    else:
        groups['OTHER'].append(info(l))

# split GZ_TE and GZ_MO roughly in half by order
for key, newkeys in (('GZ_TE', ('GZ6', 'GZ7')), ('GZ_MO', ('GZ10b', 'GZ11'))):
    arr = groups.pop(key, [])
    h = (len(arr) + 1) // 2
    groups[newkeys[0]] = arr[:h]
    groups[newkeys[1]] = arr[h:]

for k in sorted(groups):
    print('==', k, len(groups[k]))
    print('   ', '、'.join(x['name'] for x in groups[k]))
io.open('work/_gaizao_manifest.json', 'w', encoding='utf-8').write(json.dumps(groups, ensure_ascii=False, indent=1))
