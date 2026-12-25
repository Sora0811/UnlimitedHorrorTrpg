import json,io,sys,os
sys.path.insert(0,'build')
import rule_digest as R
names=['哈迪倫暗殺術','二天一流','老惡棍','華山劍派','預言之子']
out=io.open('work/rules-research/_skillfix_s3/blocks.txt','w',encoding='utf-8')
for n in names:
    p='data/title/title_%s.json'%n
    d=json.load(io.open(p,encoding='utf-8'))
    src=d['source']
    out.write('\n\n######## %s | %s\n'%(n,src))
    try:
        blocks=R.parse_blocks(src)
    except Exception as e:
        out.write('ERROR %r\n'%e); continue
    for no,off,text in blocks:
        out.write('[p%d] %s\n'%(no,text))
out.close()
print('done')
