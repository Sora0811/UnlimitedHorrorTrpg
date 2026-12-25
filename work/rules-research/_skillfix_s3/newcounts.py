import json,io
names=['哈迪倫暗殺術','二天一流','老惡棍','華山劍派','預言之子']
keys=['action','cost','range','area','target','duration','text','effect','note']
out=io.open('work/rules-research/_skillfix_s3/newcounts.txt','w',encoding='utf-8')
for n in names:
    new=json.load(io.open('data/title/title_%s.json'%n,encoding='utf-8'))
    old=json.load(io.open('work/rules-research/_skillfix_s3/orig/title_%s.json'%n,encoding='utf-8'))
    ns=[s for s in new['sections'] if s['kind']=='skills'][0]['items']
    os_=[s for s in old['sections'] if s['kind']=='skills'][0]['items']
    parts=[]
    for k in keys:
        c=sum(1 for a,b in zip(ns,os_) if a.get(k) and not b.get(k))
        if c: parts.append('%s %d'%(k,c))
    out.write('%s: %s\n'%(n,'、'.join(parts)))
out.close()
