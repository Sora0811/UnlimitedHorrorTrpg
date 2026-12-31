# -*- coding: utf-8 -*-
import json, io, glob, os, sys
sys.path.insert(0, 'build')
import render_resource as RR

n = 0
for p in sorted(glob.glob('data/*/*.json')):
    if p.replace('\\', '/').startswith('data/index/'):
        continue
    d = json.load(io.open(p, encoding='utf-8'))
    out = os.path.join('reader/samples', str(d['id']).replace('/', '__') + '.html')
    io.open(out, 'w', encoding='utf-8').write(RR.render(d))
    n += 1
print('re-rendered', n)
