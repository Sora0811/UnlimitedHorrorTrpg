# -*- coding: utf-8 -*-
"""標註技能樹特性：把沒對上主體等級表 traits 的 features，加上 `tree`（該級技能樹名）。

- 判定：features 中 (level, name) 不在任何 levels[].traits 者 → 技能樹特性。
- tree = 該 level 的 levels[].trees[0]（找不到則 None，不標）。
- 可重跑（已有 tree 不會重複）。
用法：python build/annotate_tree_traits.py
"""
import glob
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    total = 0
    changed_files = 0
    for p in sorted(glob.glob(os.path.join(ROOT, 'data', 'title', '*.json'))):
        d = json.load(io.open(p, encoding='utf-8'))
        level_traits = set()
        trees_by_level = {}
        for s in d.get('sections', []):
            if s.get('kind') == 'levels':
                for r in s.get('rows', []):
                    for t in r.get('traits') or []:
                        level_traits.add((r.get('level'), t.get('name')))
                    if r.get('trees') and r.get('level') not in trees_by_level:
                        trees_by_level[r.get('level')] = r.get('trees')[0]
        n = 0
        for s in d.get('sections', []):
            if s.get('kind') != 'features':
                continue
            for it in s.get('items', []):
                if (it.get('level'), it.get('name')) in level_traits:
                    continue
                tree = trees_by_level.get(it.get('level'))
                if tree and it.get('tree') != tree:
                    it['tree'] = tree
                    n += 1
        if n:
            io.open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2))
            changed_files += 1
            total += n
            print(' -', os.path.basename(p), n, 'features tagged tree')
    print('files', changed_files, 'features tagged', total)


if __name__ == '__main__':
    main()
