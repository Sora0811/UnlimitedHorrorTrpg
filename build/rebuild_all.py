# -*- coding: utf-8 -*-
"""UHTRPG 資源書 —— 完整重建入口（M1）。

用法（repo 根目錄）：
  python build/rebuild_all.py              # 全部：驗證 → 樣張 → 索引 → 總覽 → 樣張首頁 → 舊 reader 站（不刪 samples）
  python build/rebuild_all.py --no-old     # 只重建資源資料層的產物（樣張/索引/總覽），不重建 md-v2 舊頁

重建順序（皆由已版本化的資料與輸入產生；可重跑）：
  1. data/*/*.json（正規 JSON）→ check_resource_json 全量驗證
  2. build/render_resource.py（render()）→ reader/samples/*.html（1,158 份；每份內嵌 JSON）
  3. build/build_item_index.py → data/index/items.json + page_map.json
  4. build/make_items_overview.py → reader/samples/items_overview.html
  5. build/make_samples_index.py → reader/samples/index.html
  6. build/make_reader_site.py → 舊 reader 頁（md-v2→reader：資源/規則頁、guide、tips、left.htm、search-index.json、terms.json、tags.json、index.html）
     * 非破壞式：保留 reader/samples、reader/v6-preview；script.js/style.css 來源為 web/reader_script.js、web/reader_style.css
"""
import glob
import io
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'build'))

def run(script, *args):
    cmd = [sys.executable, os.path.join(ROOT, 'build', script)] + list(args)
    r = subprocess.run(cmd, cwd=ROOT)
    if r.returncode != 0:
        raise SystemExit('FAILED: ' + script + ' (exit %d)' % r.returncode)

def main():
    no_old = '--no-old' in sys.argv
    # 1) validate
    import check_resource_json as C
    files = sorted(p for p in glob.glob(os.path.join(ROOT, 'data', '*', '*.json'))
                   if 'index' not in p.replace('\\', '/').split('/')[-2:])
    bad = []
    for p in files:
        errs, _ = C.check(p)
        if errs:
            bad.append((p, errs[:2]))
    print('validate:', len(files), 'files, bad', len(bad))
    if bad:
        for b in bad[:10]:
            print('  ', b)
        raise SystemExit(1)

    # 2) samples
    import render_resource as RR
    n = 0
    for p in files:
        d = json.load(io.open(p, encoding='utf-8'))
        out = os.path.join(ROOT, 'reader', 'samples', str(d['id']).replace('/', '__') + '.html')
        io.open(out, 'w', encoding='utf-8').write(RR.render(d))
        n += 1
    print('samples rendered:', n)

    # 3) index, 4) overview, 5) samples index
    run('build_item_index.py')
    run('make_items_overview.py')
    run('make_samples_index.py')

    # 6) legacy reader site (md-v2 → reader/; keeps samples)
    if not no_old:
        run('make_reader_site.py')
    print('rebuild_all done' + (' (no-old)' if no_old else ''))

if __name__ == '__main__':
    main()
