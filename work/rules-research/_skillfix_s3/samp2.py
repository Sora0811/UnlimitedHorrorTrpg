import json,io,glob,os
out=io.open('work/rules-research/_skillfix_s3/samples2.txt','w',encoding='utf-8')
k=0
for p in sorted(glob.glob('data/title/title_*.json')):
    d=json.load(io.open(p,encoding='utf-8'))
    for s in d['sections']:
        if s.get('kind')!='skills': continue
        for it in s.get('items',[]):
            if (it.get('text') or it.get('effect')) and it.get('action') is None:
                out.write('%s | %s | lvl=%s | ref=%s\n  text=%r\n  effect=%r\n  note=%r\n'%(os.path.basename(p),it['name'],it.get('level'),it.get('ref'),it.get('text'),it.get('effect'),it.get('note')))
                k+=1
                if k>=25: out.close(); raise SystemExit
