import sys
sys.path.insert(0,'build')
import rule_digest as R
for rel, ps in [
 ('資源/稱號/戰士類/靈魂觸發者',[5,15,25,35]),
 ('資源/稱號/盧恩米德加茲冒險者/劍士路線/騎士路線',[2,8]),
]:
 b={x[0]:x[2] for x in R.parse_blocks(rel)}
 print('##',rel)
 for p in ps:
  print(p, repr(b.get(p,'NA')))
