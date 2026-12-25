import json,io
names=['哈迪倫暗殺術','二天一流','老惡棍','華山劍派','預言之子']
out=io.open('work/rules-research/_skillfix_s3/stats.txt','w',encoding='utf-8')
for n in names:
    new=json.load(io.open('data/title/title_%s.json'%n,encoding='utf-8'))
    old=json.load(io.open('work/rules-research/_skillfix_s3/orig/title_%s.json'%n,encoding='utf-8'))
    ns=[s for s in new['sections'] if s['kind']=='skills'][0]['items']
    os_=[s for s in old['sections'] if s['kind']=='skills'][0]['items']
    def cnt(key): return sum(1 for a in ns if a.get(key))
    def newly(key): return sum(1 for a,b in zip(ns,os_) if a.get(key) and not b.get(key))
    out.write('%s: items=%d | text=%d (new %d) | effect=%d (new %d) | both=%d | action=%d cost=%d range=%d area=%d target=%d duration=%d note=%d\n'%(
        n,len(ns),cnt('text'),newly('text'),cnt('effect'),newly('effect'),sum(1 for a in ns if a.get('text') and a.get('effect')),cnt('action'),cnt('cost'),cnt('range'),cnt('area'),cnt('target'),cnt('duration'),cnt('note')))
    out.write('  text null (%d): %s\n'%(sum(1 for a in ns if not a.get('text')),'、'.join(a['name'] for a in ns if not a.get('text'))))
    out.write('  note items: %s\n'%('、'.join(a['name'] for a in ns if a.get('note')) or '-'))
out.close()
