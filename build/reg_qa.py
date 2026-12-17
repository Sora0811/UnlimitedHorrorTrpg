# -*- coding: utf-8 -*-
"""R3 檢查工具：修真 REG 的格式／類別／字數／覆蓋／待定。

用法：python build/reg_qa.py [glob]
"""
from __future__ import annotations

import glob
import io
import re
import sys
from pathlib import Path

ROOT = Path(r'D:\Codex\UHTRPG rulebook')
sys.path.insert(0, str(ROOT / 'build'))
import rule_digest as R  # noqa: E402

CATS = {'裁定', '原文疑誤', '變體待補', '備註'}
# 各類型 §2 應有欄（前綴 -> 欄位）
REQ_BY_PREFIX = {
    'title': ['等級', '價格', '能量池', '技能樹', '特性', '特殊', '描述'],
    'bloodline': ['等級', '價格', '屬性', '能量池', '技能樹', '特性', '特殊', '描述'],
    'doujutsu': ['等級', '價格', '屬性', '能量池', '技能樹', '特性', '特殊', '描述'],
    'xiuzhen': ['等級', '價格', '屬性', '能量池', '技能樹', '特性', '特殊', '描述'],
    'grimoire': ['等級', '價格', '能量池', '技能樹', '特性', '特殊', '描述', '基本加成'],
}
REQ = ['等級', '價格', '屬性', '能量池', '技能樹', '特性', '特殊', '描述']


def req_for(stem: str):
    prefix = stem.split('_')[0]
    return REQ_BY_PREFIX.get(prefix)


def cells(line):
    return [c.strip() for c in line.strip().strip('|').split('|')]


def check(path: Path):
    s = path.read_text(encoding='utf-8')
    name = path.stem
    issues = []
    for k in range(1, 9):
        if f'## {k}.' not in s:
            issues.append(f'缺 §{k}')
    # §2 header
    sec2 = s[s.find('## 2.'):s.find('## 3.')]
    lines = [l for l in sec2.split('\n') if l.startswith('|')]
    hdr = cells(lines[0]) if lines else []
    req = req_for(name)
    if req is not None or name.split('_')[0] in REQ_BY_PREFIX:
        for c in (req or []):
            if not any(c in h for h in hdr):
                issues.append(f'§2 缺欄 {c}')
    # §7
    sec7 = s[s.find('## 7.'):s.find('## 8.')]
    rows = [l for l in sec7.split('\n') if l.startswith('|')]
    cat = {'裁定': 0, '原文疑誤': 0, '變體待補': 0, '備註': 0}
    n7 = 0
    limit_bad = 0
    if not rows or len(cells(rows[0])) != 6:
        issues.append('§7 表頭不是 6 欄')
    else:
        for r in rows[2:]:
            c = cells(r)
            n7 += 1
            if len(c) < 6:
                issues.append('§7 列欄數不足')
                continue
            v = c[1]
            if v not in CATS:
                issues.append(f'§7 類別不合法：{v}')
            else:
                cat[v] += 1
            # 現象 ≤30、為何 ≤40、需要 ≤20（不嚴格中括號說明）
            if len(c[3]) > 30 or len(c[4]) > 40 or len(c[5]) > 20:
                limit_bad += 1
    if limit_bad:
        issues.append(f'§7 字數超限 {limit_bad} 列')
    # coverage
    m = re.search(r'- source: (.+)', s)
    rel = m.group(1).strip() if m else ''
    nseg = None
    nstray = 0
    try:
        nseg = len(R.parse_blocks(rel))
        nstray = len(R.parse_strays(rel))
    except Exception as e:  # noqa: BLE001
        issues.append(f'無法讀原文：{e}')
    cov_ok = None
    if nseg is not None:
        mm = re.search(r'覆蓋：原文段數\s*(\d+)', s)
        if mm:
            cov_ok = int(mm.group(1)) == nseg
            if not cov_ok:
                issues.append(f'§8 覆蓋記載 {mm.group(1)} ≠ 實際 {nseg}')
    # 待定 prefix
    bad_td = 0
    for line in s.split('\n'):
        if '待定' in line and '待定｜' not in line and '待定' in line:
            # 只檢查表格列中的「待定」未以｜開頭的
            if line.startswith('|') and re.search(r'(?<!待定)待定(?!｜)', line):
                bad_td += 1
    if bad_td:
        issues.append(f'待定記號格式 {bad_td} 處')
    return dict(name=name, n7=n7, cat=cat, issues=issues, nseg=nseg, nstray=nstray,
                semantic='語意登錄' in s, cov_ok=cov_ok)


def main():
    pat = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / 'work/experiment/v6/reg/xiuzhen_*.md')
    files = sorted(Path(p) for p in glob.glob(pat))
    print(f'files={len(files)}')
    tot = {'裁定': 0, '原文疑誤': 0, '變體待補': 0, '備註': 0}
    bad = 0
    sem = 0
    stray = 0
    for f in files:
        r = check(f)
        for k in tot:
            tot[k] += r['cat'][k]
        if r['issues']:
            bad += 1
        if r['semantic']:
            sem += 1
        stray += r['nstray']
        flag = 'PASS' if not r['issues'] else 'WARN'
        print(f"{flag} {r['name']}  §7={r['n7']}  裁定{r['cat']['裁定']}/疑誤{r['cat']['原文疑誤']}/待補{r['cat']['變體待補']}/備註{r['cat']['備註']}  游離{r['nstray']}")
        for i in r['issues'][:5]:
            print('   -', i)
    print('CATS', tot, '| issues files', bad, '| 語意登錄標記檔', sem, '| 游離總數', stray)


if __name__ == '__main__':
    main()
