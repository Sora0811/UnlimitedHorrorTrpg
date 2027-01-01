# -*- coding: utf-8 -*-
"""穩定單元 ID（M2）：幫 levels.rows / features / skills / items / attachments 的每個單元補 `uid`。

uid 存在資料本身（例：`title_太陽階梯#f0007`、`...#k0012`、`#i0003`、`#a0001`、`#l0005`）。
一旦指派就隨單元走：插入／搬移／改名都不變；新單元另給新號；不要重用已刪除的號。
可重跑（已有 uid 的單元不動）。
"""
import json, io, glob, re, sys

LETTERS = (('features', 'f', 'items'), ('skills', 'k', 'items'), ('items', 'i', 'items'),
           ('attachments', 'a', 'items'))

def main():
    changed = 0
    for p in sorted(glob.glob('data/*/*.json')):
        if p.replace('\\', '/').startswith('data/index/'):
            continue
        x = json.load(io.open(p, encoding='utf-8'))
        if 'sections' not in x:
            continue
        rid = x.get('id')
        did = False
        counters = {}
        def bump(letter):
            counters[letter] = counters.get(letter, 0) + 1
            return counters[letter]
        # scan existing max numbers first
        maxn = {}
        for s in x.get('sections', []):
            for key in ('rows', 'items'):
                for it in s.get(key, []) or []:
                    if isinstance(it, dict):
                        u = it.get('uid')
                        if isinstance(u, str):
                            m = re.search(r'#([a-z])(\d+)$', u)
                            if m:
                                L = m.group(1); N = int(m.group(2))
                                maxn[L] = max(maxn.get(L, 0), N)
        for L in ('f', 'k', 'i', 'a', 'l'):
            counters[L] = maxn.get(L, 0)
        for s in x.get('sections', []):
            k = s.get('kind')
            if k == 'levels':
                for r in s.get('rows', []):
                    if r.get('uid') is None:
                        r['uid'] = f'{rid}#l{bump("l"):04d}'; did = True
            elif k == 'features':
                for it in s.get('items', []):
                    if it.get('uid') is None:
                        it['uid'] = f'{rid}#f{bump("f"):04d}'; did = True
            elif k == 'skills':
                for it in s.get('items', []):
                    if it.get('uid') is None:
                        it['uid'] = f'{rid}#k{bump("k"):04d}'; did = True
            elif k == 'items':
                for it in s.get('items', []):
                    if it.get('uid') is None:
                        it['uid'] = f'{rid}#i{bump("i"):04d}'; did = True
            elif k == 'attachments':
                for it in s.get('items', []):
                    if it.get('uid') is None:
                        it['uid'] = f'{rid}#a{bump("a"):04d}'; did = True
        # validate uniqueness within doc
        uids = [it['uid'] for s in x.get('sections', []) for key in ('rows', 'items') for it in (s.get(key) or []) if isinstance(it, dict) and it.get('uid')]
        if len(uids) != len(set(uids)):
            print('DUP uid in', rid, len(uids), len(set(uids)))
        if did:
            io.open(p, 'w', encoding='utf-8').write(json.dumps(x, ensure_ascii=False, indent=1))
            changed += 1
    print('docs changed', changed)

if __name__ == '__main__':
    main()
