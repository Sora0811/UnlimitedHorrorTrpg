import json,io
for n in ['犬神使','死神稱號','九劍宗師']:
    d=json.load(io.open('data/title/title_%s.json'%n,encoding='utf-8'))
    for s in d['sections']:
        if s['kind']=='skills' and s.get('items'):
            for it in s['items'][:3]:
                print('==',n)
                print(json.dumps(it,ensure_ascii=False,indent=1))
            break
