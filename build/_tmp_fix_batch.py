# -*- coding: utf-8 -*-
import io
import random
import re
import sys
from pathlib import Path

ROOT = Path(r'D:\Codex\UHTRPG rulebook')
sys.path.insert(0, str(ROOT / 'build'))
import rule_digest as R

root = ROOT / 'Resource' / '資源' / '稱號'
done = {'預言之子', '死神稱號', '二天一流', '巫師路線', '黃金精神', '流氓路線', '原力女巫_暗夜姐妹',
        '靈魂觸發者', 'CO指揮官', '超頻連線者（Burst Linker）', '戰士', '鬼滅之刃', '薩滿祭司',
        '牧師路線', '刺客（刺客信條）'}
allp = []
for p in sorted(root.rglob('index.html')):
    if p.parent == root:
        continue
    nm = p.parent.name
    if nm in done or '總綱' in nm:
        continue
    rel = str(p.parent.relative_to(ROOT / 'Resource')).replace('\\', '/')
    try:
        b = R.parse_blocks(rel)
    except Exception:
        continue
    paras = [t for _, _, t in b if t and t.strip()]
    allp.append((nm, rel, len(paras)))

mf = ROOT / 'work' / 'experiment' / 'v6' / 'BATCH-TITLE-40.md'
t = mf.read_text(encoding='utf-8')
sel = set()
for line in t.splitlines():
    m = re.match(r'- (.+?)｜', line)
    if m:
        sel.add(m.group(1))
pool = [x for x in allp if x[0] not in sel]
random.seed(99)
new = random.choice(pool)
lines = t.splitlines()
for i, line in enumerate(lines):
    if line.startswith('- 牧師路線｜'):
        lines[i] = f'- {new[0]}｜{new[2]} 段｜{new[1]}'
        break
mf.write_text('\n'.join(lines) + '\n', encoding='utf-8')
print('replaced with', new)
