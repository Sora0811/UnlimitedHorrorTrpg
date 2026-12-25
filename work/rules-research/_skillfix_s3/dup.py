import json,io,glob,os
out=io.open('work/rules-research/_skillfix_s3/dup.txt','w',encoding='utf-8')
both=0; pre_only=0; note_only=0
for p in sorted(glob.glob('data/title/title_*.json')):
    d=json.load(io.open(p,encoding='utf-8'))
    for s in d['sections']:
        if s.get('kind')!='skills': continue
        for it in s.get('items',[]):
            pre=it.get('prerequisite'); note=it.get('note') or ''
            if pre:
                pre_only+=1
                if '前提' in note:
                    both+=1
                    if both<=8: out.write('%s | %s | prereq=%r | note=%r\n'%(os.path.basename(p),it['name'],pre,note))
            elif '前提' in note:
                note_only+=1
out.write('items with prereq field: %d; of which note also has 前提: %d; note-only 前提: %d\n'%(pre_only,both,note_only))
out.close()
