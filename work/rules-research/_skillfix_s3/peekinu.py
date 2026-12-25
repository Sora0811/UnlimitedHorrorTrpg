import json,io
d=json.load(io.open('data/title/title_犬神使.json',encoding='utf-8'))
out=io.open('work/rules-research/_skillfix_s3/inu.txt','w',encoding='utf-8')
for s in d['sections']:
    out.write('SECTION %s %s keys=%s\n'%(s.get('kind'),s.get('title'),list(s.keys())))
    if s.get('kind')=='skills':
        for it in s['items'][:6]: out.write(json.dumps(it,ensure_ascii=False)+'\n')
out.close()
