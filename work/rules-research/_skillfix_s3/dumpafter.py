import json,io
names=['哈迪倫暗殺術','二天一流','老惡棍','華山劍派','預言之子']
out=io.open('work/rules-research/_skillfix_s3/after.txt','w',encoding='utf-8')
for n in names:
    d=json.load(io.open('data/title/title_%s.json'%n,encoding='utf-8'))
    out.write('\n######## %s\n'%n)
    for s in d['sections']:
        if s['kind']=='skills':
            for it in s['items']:
                out.write('--- %s | %s | %s\n'%(it['name'],it['level'],it['ref']))
                for k in ['action','cost','range','area','target','duration','text','effect','note']:
                    if it.get(k) is not None:
                        out.write('  %s: %s\n'%(k,str(it[k]).replace('\n','\\n')))
out.close()
