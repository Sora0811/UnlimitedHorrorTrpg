import json,io,glob,os
out=io.open('work/rules-research/_skillfix_s3/conventions.txt','w',encoding='utf-8')
cnt=0
for p in sorted(glob.glob('data/title/title_*.json')):
    try:
        d=json.load(io.open(p,encoding='utf-8'))
    except Exception: continue
    for s in d['sections']:
        if s.get('kind')!='skills': continue
        for it in s.get('items',[]):
            if it.get('text') or it.get('effect'):
                if it.get('note') or it.get('prerequisite'):
                    out.write('%s | %s | note=%r | prereq=%r | action=%r cost=%r\n'%(os.path.basename(p),it['name'],it.get('note'),it.get('prerequisite'),it.get('action'),it.get('cost')))
                    cnt+=1
                    if cnt>60: break
    if cnt>60: break
out.write('\n--- 犬神使 skills ---\n')
d=json.load(io.open('data/title/title_犬神使.json',encoding='utf-8'))
for s in d['sections']:
    if s.get('kind')=='skills':
        for it in s['items'][:8]:
            out.write(json.dumps(it,ensure_ascii=False)+'\n')
out.write('\n--- 搜尋含 前提 的 note ---\n')
k=0
for p in sorted(glob.glob('data/title/title_*.json')):
    d=json.load(io.open(p,encoding='utf-8'))
    for s in d['sections']:
        if s.get('kind')!='skills': continue
        for it in s.get('items',[]):
            if it.get('note') and ('前提' in it['note'] or '增幅' in it['note'] or '特殊' in it['note']):
                out.write('%s | %s | %r\n'%(os.path.basename(p),it['name'],it['note'])); k+=1
                if k>40: break
        if k>40: break
    if k>40: break
out.close()
