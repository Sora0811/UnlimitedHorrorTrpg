# -*- coding: utf-8 -*-
import io, re
DUMP = r'D:\Codex\UHTRPG rulebook\work\experiment\v6\_title80_agent6\暗器使.txt'
lines = []
for raw in io.open(DUMP, encoding='utf-8').read().splitlines():
    m = re.match(r'\[p(\d+)\] (.*)$', raw)
    if m:
        lines.append((int(m.group(1)), m.group(2)))
paras = dict(lines)

HEAD = {
    47: ('體流', 'D'), 127: ('體流', 'C'), 151: ('體流', 'B'),
    169: ('技流', 'D'), 221: ('技流', 'C'), 266: ('技流', 'B'),
    320: ('器流', 'D'), 367: ('器流', 'C'), 392: ('器流', 'B'),
}
starts = []
for p, (route, lvl) in HEAD.items():
    # find next price at or after p
    n = p + 1
    while n <= 426 and not paras[n].startswith('價格：'):
        n += 1
    # price at n; name is BEFORE possibly '本質：'
    if paras[n-1].startswith('本質：'):
        name_p = n - 2
    else:
        name_p = n - 1
    starts.append((name_p, route, lvl))

for i, (sp, route, lvl) in enumerate(starts):
    ep = starts[i+1][0] - 1 if i + 1 < len(starts) else 426
    # subtract group heading at end? group heading is ep of previous group; if the next start is after group heading,
    # group heading p is immediately before next skill name; so ep currently includes it. Fix by trimming trailing '開啓...'
    while ep > sp and paras[ep].startswith('開啓'):
        ep -= 1
    print(f'=== {route}{lvl} start p{sp} end p{ep}')
    cur_label = None
    vals = []
    for p in range(sp, ep + 1):
        t = paras[p]
        m = re.match(r'^([^：]{1,12})：(.*)$', t)
        if m and len(m.group(1)) <= 10 and not m.group(1).startswith('例') and not m.group(1).startswith('暗器精通'):
            if cur_label is not None:
                print(f'  {cur_label}: {vals}')
            cur_label = m.group(1)
            vals = [(p, m.group(2))]
        else:
            if cur_label is None:
                cur_label = '(NAME)'
            vals.append((p, t))
    if cur_label is not None:
        print(f'  {cur_label}: {vals}')
