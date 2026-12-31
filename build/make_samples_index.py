# -*- coding: utf-8 -*-
"""產生 reader/samples/index.html：樣張首頁（給人看／分享用）。
由 data/title/*.json 與 data/child/*.json 讀元資料。
"""
import glob
import html
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'reader', 'samples', 'index.html')


def esc(s):
    return html.escape('' if s is None else str(s))


def counts(d):
    secs = d.get('sections', [])
    lv = sum(len(s.get('rows', [])) for s in secs if s.get('kind') == 'levels')
    ft = sum(len(s.get('items', [])) for s in secs if s.get('kind') == 'features')
    sk = sum(len(s.get('items', [])) for s in secs if s.get('kind') == 'skills')
    ch = sum(len(s.get('items', [])) for s in secs if s.get('kind') == 'children')
    itm = sum(len(s.get('items', [])) for s in secs if s.get('kind') == 'items')
    return lv, ft, sk, ch, itm


def _lead_html(titles):
    from collections import Counter
    tc = Counter(d.get('type') for d in titles)
    order = ['血統', '改造', '稱號', '瞳術', '修真', '魔導書', '技藝', '物品', '能量池', '專長']
    parts = '、'.join(f'{k} {tc.get(k, 0)}' for k in order if tc.get(k))
    return f'玩家向樣張（由 uhtrpg-resource/1 JSON 生成；{parts}，共 {len(titles)} 份）。點卡片進單一資源頁；連結可直接分享。'


def main():
    titles = []
    children = {}
    for p in sorted(glob.glob(os.path.join(ROOT, 'data', 'title', '*.json'))):
        d = json.load(io.open(p, encoding='utf-8'))
        titles.append(d)
        for s in d.get('sections', []):
            if s.get('kind') == 'children':
                children[d['id']] = s.get('items', [])
    for sub in ('grimoire', 'xiuzhen', 'doujutsu', 'gaizao', 'bloodline', 'jiyi', 'wupin', 'nengliangchi', 'specialty'):
        for p in sorted(glob.glob(os.path.join(ROOT, 'data', sub, '*.json'))):
            titles.append(json.load(io.open(p, encoding='utf-8')))
    order = ['title_唐門', 'title_機裝體', 'title_太陽階梯', 'title_死靈法師', 'title_薩滿祭司', 'title_鬼滅之刃']
    titles.sort(key=lambda d: order.index(d['id']) if d['id'] in order else 99)
    out = ['<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width,initial-scale=1">',
           '<title>UHTRPG 資源樣張</title><style>',
           'body{margin:0;background:#f7f1e5;color:#1c1916;font-family:"Noto Serif TC","Microsoft JhengHei",serif;line-height:1.8}',
           'main{max-width:880px;margin:0 auto;padding:40px 24px 80px}',
           'h1{font-size:2rem;margin:0 0 6px;letter-spacing:.04em}h1::after{content:"";display:block;width:64px;height:3px;background:#8c2f21;margin-top:12px}',
           '.lead{color:#6b6258;font-size:.92rem;margin:14px 0 26px}',
           '.card{display:block;background:#fffdf7;border:1px solid #d9cfbc;border-left:4px solid #8c2f21;border-radius:6px;padding:14px 18px;margin:12px 0;color:inherit;text-decoration:none}',
           '.card:hover{background:#fff}',
           '.name{font-size:1.25rem;font-weight:700;letter-spacing:.03em}.type{font-size:.78rem;color:#8c2f21;border:1px solid #dcb2a8;border-radius:3px;padding:0 7px;margin-left:10px;vertical-align:2px;font-weight:400}',
           '.meta{font-size:.86rem;color:#6b6258;margin-top:4px}.go{float:right;color:#8c2f21;font-size:.85rem}',
           '.kids{margin:10px 0 0;padding:10px 0 0;border-top:1px dashed #d9cfbc;font-size:.82rem;color:#6b6258}',
           '.kids a{color:#2f5d7c;text-decoration:none;border-bottom:1px dotted #9db6c9;margin:0 8px 4px 0;display:inline-block}',
           'footer{margin-top:50px;font-size:.78rem;color:#9a8f7c}',
           '</style></head><body><main>',
           '<h1>UHTRPG 資源樣張</h1>',
           '<div class="lead">' + _lead_html(titles) + '</div>',
           '<div class="lead"><a href="items_overview.html">→ 物品總覽</a>（三視圖切換：原文目錄／依等級／依類型＋搜尋）</div>']
    for d in titles:
        lv, ft, sk, ch, itm = counts(d)
        h = esc(d['id']) + '.html'
        out.append(f'<a class="card" href="{esc(d["id"].replace("/", "__"))}.html"><span class="go">前往 →</span>')
        out.append(f'<span class="name">{esc(d["name"])}</span><span class="type">{esc(d.get("type",""))}</span>')
        meta = [f'等級 {lv}', f'特性 {ft}', f'技能 {sk}']
        if ch:
            meta.append(f'子資料 {ch}')
        if itm:
            meta.append(f'物品 {itm}')
        if d.get('essence'):
            meta.append(f'本質 {esc(d["essence"])}')
        out.append('<div class="meta">' + ' · '.join(meta) + '</div>')
        if ch:
            kids = ' '.join(f'<a href="{esc(it["id"].replace("/", "__"))}.html">{esc(it["name"])}</a>' for it in children.get(d['id'], []))
            out.append(f'<div class="kids">子資料：{kids}</div>')
        out.append('</a>')
    out.append('<footer>UHTRPG 資源資料 v1 · 本頁由 build/make_samples_index.py 產生</footer>')
    out.append('</main></body></html>')
    io.open(OUT, 'w', encoding='utf-8').write('\n'.join(out))
    print('wrote', OUT, 'titles', len(titles))


if __name__ == '__main__':
    main()
