import json,io
names=['哈迪倫暗殺術','二天一流','老惡棍','華山劍派','預言之子']
out=io.open('work/rules-research/_skillfix_s3/items.txt','w',encoding='utf-8')
for n in names:
    d=json.load(io.open('data/title/title_%s.json'%n,encoding='utf-8'))
    out.write('\n######## %s\n'%n)
    for s in d['sections']:
        if s['kind']=='skills':
            out.write('KEYS: %s\n'%list(s.keys()))
            for it in s['items']:
                out.write(json.dumps(it,ensure_ascii=False)+'\n')
    out.write('top keys: %s\n'%list(d.keys()))
out.close()
