# -*- coding: utf-8 -*-
import sys, re, io
from pathlib import Path
ROOT = Path(r'D:\Codex\UHTRPG rulebook')
sys.path.insert(0, str(ROOT / 'build'))
import rule_digest as R
REG = ROOT / 'work/experiment/v6/reg'
names = ['皇牌機師ACE','鬥破蒼穹','怪物獵人','忍者','炸彈支配者','塵埃劍典','醉拳大師','調律師','騎士路線','懶人生存手冊','神奇導演']
CATS = {'裁定','原文疑誤','變體待補','備註'}
def cells(line):
    return [c.strip() for c in line.strip().strip('|').split('|')]
def pnums(s):
    out = set()
    for m in re.finditer(r'p(\d+)(?:\s*[–\-~～]\s*p?(\d+))?', s):
        a = int(m.group(1)); b = int(m.group(2)) if m.group(2) else a
        if a <= b and b - a < 300:
            out.update(range(a, b+1))
        else:
            out.add(a)
    return out
bad_total = 0
for n in names:
    f = REG / ('title_' + n + '.md')
    s = f.read_text(encoding='utf-8')
    issues = []
    for k in range(1, 9):
        if f'## {k}.' not in s:
            issues.append(f'缺 §{k}')
    m = re.search(r'- source: (.+)', s)
    rel = m.group(1).strip()
    blocks = {no: t for no, off, t in R.parse_blocks(rel)}
    # §2
    sec2 = s[s.find('## 2.'):s.find('## 3.')]
    rows2 = [l for l in sec2.split('\n') if l.startswith('|')]
    hdr2 = cells(rows2[0]) if rows2 else []
    for c in ['等級','價格','能量池','技能樹','特性','特殊','描述']:
        if not any(c in h for h in hdr2):
            issues.append(f'§2缺欄{c}')
    # §3
    sec3 = s[s.find('## 3.'):s.find('## 4.')]
    rows3 = [l for l in sec3.split('\n') if l.startswith('|')]
    n3 = 0
    for r in rows3[2:]:
        c = cells(r)
        if len(c) < 5:
            issues.append('§3列不足:' + r[:30]); continue
        n3 += 1
        ex = c[4]
        refs = pnums(c[3])
        if len(ex) > 40:
            issues.append(f'§3節錄>40({len(ex)}): {ex}')
        if not any(ex in blocks.get(p, '') for p in refs):
            issues.append(f'§3節錄不在引用段({c[3]}): {ex}')
    # §7
    sec7 = s[s.find('## 7.'):s.find('## 8.')]
    rows7 = [l for l in sec7.split('\n') if l.startswith('|')]
    n7 = 0
    if not rows7 or len(cells(rows7[0])) != 6:
        issues.append('§7表頭非6欄')
    else:
        for r in rows7[2:]:
            c = cells(r)
            if len(c) < 6:
                issues.append('§7列不足:' + r[:30]); continue
            n7 += 1
            if c[1] not in CATS:
                issues.append(f'§7類別非法:{c[1]}')
            if len(c[3]) > 30: issues.append(f'§7現象>30({len(c[3])}): {c[3]}')
            if len(c[4]) > 40: issues.append(f'§7為何>40({len(c[4])}): {c[4]}')
            if len(c[5]) > 20: issues.append(f'§7需要>20({len(c[5])}): {c[5]}')
            if c[1] == '備註' and ('？' in c[5] or '?' in c[5]):
                issues.append(f'§7備註問句: {c[5]}')
    # §8 coverage
    mc = re.search(r'覆蓋：原文段數\s*(\d+)', s)
    if not mc:
        issues.append('§8無覆蓋行')
    elif int(mc.group(1)) != len(blocks):
        issues.append(f'覆蓋{int(mc.group(1))}!=實際{len(blocks)}')
    # Section tables count for report
    sec6 = s[s.find('## 6.'):s.find('## 7.')]
    rows6 = [l for l in sec6.split('\n') if l.startswith('|')]
    n6 = len(rows6) - 2 if rows6 else 0
    print(f'{n}: blocks={len(blocks)} strays={len(R.parse_strays(rel))} §3rows={n3} §6rows={n6} §7rows={n7} issues={len(issues)}')
    for i in issues:
        print('   -', i)
    bad_total += len(issues)
print('TOTAL ISSUES', bad_total)
