# -*- coding: utf-8 -*-
"""Validate agent3 R1 title registrations against SPEC-RESOURCE-v7 + brief."""
import io, re, sys, glob, os
sys.path.insert(0, r'D:\Codex\UHTRPG rulebook\build')
import rule_digest as R

CATS = {'裁定', '原文疑誤', '變體待補', '備註'}

def cells(line):
    return [c.strip() for c in line.strip().strip('|').split('|')]

def sections_of(text):
    # split on ## headings
    parts = re.split(r'(?m)^## ([0-9]+[a-z]?)\.[^\n]*\n', text)
    d = {}
    for i in range(1, len(parts), 2):
        d[parts[i]] = parts[i+1]
    return d

def check(path, verbose=True):
    s = io.open(path, encoding='utf-8').read()
    issues = []
    secs = sections_of(s)
    for k in ['1','2','3','4','5','6','7','8']:
        if k not in secs:
            issues.append(f'缺 §{k}')
    m = re.search(r'(?m)^- source: (.+)$', s)
    rel = m.group(1).strip() if m else ''
    blocks = R.parse_blocks(rel) if rel else []
    nseg = len(blocks)
    strays = R.parse_strays(rel) if rel else []
    # date
    if not re.search(r'(?m)^- date: 2026-12-18$', s):
        issues.append('date 不是 2026-12-18')
    # §2 header
    if '2' in secs:
        lines = [l for l in secs['2'].split('\n') if l.startswith('|')]
        hdr = cells(lines[0]) if lines else []
        for c in ['等級','價格','能量池','技能樹','特性','特殊','描述']:
            if not any(c in h for h in hdr):
                issues.append(f'§2 缺欄 {c}')
        if any('屬性' in h for h in hdr):
            issues.append('§2 誤含屬性欄')
    # §7
    if '7' in secs:
        lines = [l for l in secs['7'].split('\n') if l.startswith('|')]
        if len(lines) < 2 or len(cells(lines[0])) != 6:
            issues.append('§7 表頭不是六欄')
        else:
            for r in lines[2:]:
                c = cells(r)
                if len(c) != 6:
                    issues.append(f'§7 列欄數 {len(c)}: {r[:30]}')
                    continue
                if c[1] not in CATS:
                    issues.append(f'§7 類別不合法 {c[1]!r}')
                if len(c[3]) > 30 or len(c[4]) > 40 or len(c[5]) > 20:
                    issues.append(f'§7 字數超限 #{c[0]} 現象{len(c[3])}/為何{len(c[4])}/需要{len(c[5])}')
                if c[1] == '備註' and ('？' in c[5] or '?' in c[5]):
                    issues.append(f'§7 備註列需要裁定是問句 #{c[0]}')
    # §3 excerpts substring
    if '3' in secs:
        lines = [l for l in secs['3'].split('\n') if l.startswith('|')]
        for r in lines[2:]:
            c = cells(r)
            if len(c) != 5:
                issues.append(f'§3 欄數 {len(c)}: {r[:30]}')
                continue
            ex = c[4].strip()
            if ex in ('—', '-', '', '原文無此欄'):
                continue
            exn = re.sub(r'\s+', ' ', ex)
            if not any(exn in re.sub(r'\s+', ' ', t) for _, _, t in blocks):
                issues.append(f'§3 節錄非原文連續子字串: {exn[:30]}')
    # coverage
    if nseg:
        mm = re.search(r'覆蓋：原文段數\s*(\d+)', s)
        if not mm:
            issues.append('§8 缺覆蓋行')
        elif int(mm.group(1)) != nseg:
            issues.append(f'§8 段數 {mm.group(1)} != 實際 {nseg}')
        if strays and '游離文字' not in s:
            issues.append(f'原文有游離文字 {len(strays)} 段但 §8 未記')
    if verbose:
        print(('PASS ' if not issues else 'WARN ') + os.path.basename(path) + f'  nseg={nseg} stray={len(strays)}')
        for i in issues:
            print('   -', i)
    return issues

if __name__ == '__main__':
    pat = sys.argv[1] if len(sys.argv) > 1 else r'D:\Codex\UHTRPG rulebook\work\experiment\v6\reg\title_*.md'
    bad = 0
    for f in sorted(glob.glob(pat)):
        # only files from agent3 list
        if check(f):
            bad += 1
    print('issue files:', bad)
