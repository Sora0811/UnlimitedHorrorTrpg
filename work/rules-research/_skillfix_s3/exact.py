import sys,io
sys.path.insert(0,'build')
import rule_digest as R
out=io.open('work/rules-research/_skillfix_s3/exact.txt','w',encoding='utf-8')
b=R.parse_blocks('資源/稱號/戰士類/二天一流')
out.write('=== 二天一流 blocks ===\n')
for no,off,t in b:
    if no in (8,9,11,13,14,15,17):
        out.write('--- p%d ---\n%s\n'%(no,t))
b=R.parse_blocks('資源/稱號/技巧類/預言之子')
out.write('\n=== 預言之子 blocks ===\n')
for no,off,t in b:
    out.write('--- p%d ---\n%s\n'%(no,t))
out.close()
