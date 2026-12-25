import json,io,glob,os
out=io.open('work/rules-research/_skillfix_s3/upg.txt','w',encoding='utf-8')
k=0
for p in sorted(glob.glob('data/title/title_*.json')):
    d=json.load(io.open(p,encoding='utf-8'))
    for s in d['sections']:
        if s.get('kind')!='skills': continue
        for it in s.get('items',[]):
            blob=(it.get('note') or '')+'\n'+(it.get('effect') or '')
            if '升級' in blob or '增幅' in blob:
                out.write('%s | %s\n  note=%r\n  effect=%r\n'%(os.path.basename(p),it['name'],it.get('note'),(it.get('effect') or '')[:300]))
                k+=1
                if k>=18: out.close(); raise SystemExit
