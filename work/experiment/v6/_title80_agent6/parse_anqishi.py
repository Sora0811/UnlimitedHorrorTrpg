# -*- coding: utf-8 -*-
import io, re, json
DUMP = r'D:\Codex\UHTRPG rulebook\work\experiment\v6\_title80_agent6\暗器使.txt'
raw_lines = io.open(DUMP, encoding='utf-8').read().splitlines()
# join continuation lines into paragraphs
paras = {}
cur = None
for raw in raw_lines:
    m = re.match(r'\[p(\d+)\] (.*)$', raw)
    if m:
        cur = int(m.group(1))
        paras[cur] = m.group(2)
    else:
        if cur is not None:
            paras[cur] += '\n' + raw

HEAD = {
    47: ('體流', 'D'), 127: ('體流', 'C'), 151: ('體流', 'B'),
    169: ('技流', 'D'), 221: ('技流', 'C'), 266: ('技流', 'B'),
    320: ('器流', 'D'), 367: ('器流', 'C'), 392: ('器流', 'B'),
}
head_ps = sorted(HEAD)

# group range
groups = []
for i, hp in enumerate(head_ps):
    end = head_ps[i+1] - 1 if i + 1 < len(head_ps) else 426
    groups.append({'route': HEAD[hp][0], 'level': HEAD[hp][1], 'head': hp, 'start': hp + 1, 'end': end})

KNOWN = ['價格','動作','消耗','能耗','射程','目標','範圍','持續','描述','效果','被動','分類','本質','體積','前提',
         '武器基本屬性','武器特殊屬性','能量','儲存道具','暗器引爆','起爆爆炸','特殊','武器附着','暗器使專用',
         '整輪迴旋','爆炸投擲','超重鐵球','增幅','研發','備註']
known_re = re.compile(r'^(' + '|'.join(sorted(KNOWN, key=len, reverse=True)) + r')：(.*)$', re.S)

skills = []
for g in groups:
    # find skill starts
    starts = []
    p = g['start']
    while p <= g['end']:
        t = paras[p]
        next1 = paras.get(p + 1, '')
        next2 = paras.get(p + 2, '')
        if next1.startswith('價格：') or (next1.startswith('本質：') and next2.startswith('價格：')):
            starts.append(p)
            # skip to after price
            q = p + 1
            while q <= g['end'] and not paras[q].startswith('價格：'):
                q += 1
            p = q + 1
        else:
            p += 1
    for i, sp in enumerate(starts):
        ep = starts[i+1] - 1 if i + 1 < len(starts) else g['end']
        # trim group heading accidentally at end
        while ep > sp and paras[ep].startswith('開啓'):
            ep -= 1
        fields = []
        name = paras[sp]
        idx = sp + 1
        while idx <= ep:
            t = paras[idx]
            m = known_re.match(t)
            if m:
                lab, val = m.group(1), m.group(2)
                fields.append([lab, [(idx, val)]])
            else:
                if fields:
                    fields[-1][1].append((idx, t))
                else:
                    # should not happen
                    fields.append(['(TEXT)', [(idx, t)]])
            idx += 1
        skills.append({'route': g['route'], 'level': g['level'], 'name': name, 'start': sp, 'end': ep, 'fields': fields})
print(json.dumps(skills, ensure_ascii=False, indent=1))
