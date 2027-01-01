# -*- coding: utf-8 -*-
import io
p = 'README.md'
lines = io.open(p, encoding='utf-8').read().split('\n')
out = []; done = False
for ln in lines:
    out.append(ln)
    if (not done) and 'SITE-AUDIT-2027-01-01.md' in ln:
        out.append('| [`work/rules-research/RECEIPT-ROUND-2027-01-01.md`](work/rules-research/RECEIPT-ROUND-2027-01-01.md) | **回執 R1–R4／M1–M2 施作報告**（2027-01-01；逐一驗收與複驗） |')
        out.append('| [`data/ID-POLICY.md`](data/ID-POLICY.md) | 資源／能力 ID 政策（M2 穩定 uid、遷移） |')
        done = True
assert done
s = '\n'.join(out)
if 'python build\\rebuild_all.py' not in s:
    old = 'python work\\_fix_scope.py'
    idx = s.find(old)
    assert idx > 0
    s = s[:idx] + 'python build\\rebuild_all.py            # 完整重建（樣張→索引→總覽→舊站；不刪 samples）\n' + s[idx:]
io.open(p, 'w', encoding='utf-8').write(s)

p2 = 'work/rules-research/IMPLEMENTATION-REPORT-2027-01-01.md'
t = io.open(p2, encoding='utf-8').read()
if 'RECEIPT-ROUND-2027-01-01.md' not in t:
    t += '\n\n## 8. 回執輪（R1–R4、M1–M2，2027-01-01）\n\n見 [`RECEIPT-ROUND-2027-01-01.md`](RECEIPT-ROUND-2027-01-01.md)：逐級前提／選開／審核標記、本級＋選級複製、搜尋篩選／操作分類／排序、雙向核對（audit E1–E4）、完整重建入口 `build/rebuild_all.py`、穩定單元 uid（`data/ID-POLICY.md`）。M3／M4（P2）下一輪。\n'
    io.open(p2, 'w', encoding='utf-8').write(t)
print('ok')
