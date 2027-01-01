# -*- coding: utf-8 -*-
"""R1 資料：doc 級 selectionRules（原文選開段落）＋ reviewStatus/reviewNote（原文審核說明）。"""
import json, io, glob, re

def paragraphs(text):
    return [p.strip() for p in re.split(r'\n+', text or '') if p.strip()]

n_sel = 0; n_rev = 0
for p in sorted(glob.glob('data/*/*.json')):
    if p.replace('\\', '/').startswith('data/index/'):
        continue
    x = json.load(io.open(p, encoding='utf-8'))
    if 'sections' not in x:
        continue
    sels = []
    rev = None
    for s in x.get('sections', []):
        if s.get('kind') != 'prose':
            continue
        title = (s.get('title') or '').strip()
        text = s.get('text') or ''
        if '選開' in title:
            if text.strip():
                sels.append(text.strip())
        else:
            for para in paragraphs(text):
                if '選開' in para:
                    sels.append(para)
        # review note detection
        for para in paragraphs(text):
            if rev is None and re.search(r'(未經|沒有經過|未受).{0,10}審[覈核]|建議不開放', para):
                note = re.sub(r'^注[：:]\s*', '', para).strip()
                rev = note
    # de-dup preserving order
    seen = set(); sels2 = []
    for t in sels:
        if t not in seen:
            seen.add(t); sels2.append(t)
    if sels2:
        x['selectionRules'] = sels2
        n_sel += 1
    else:
        x.pop('selectionRules', None)
    if rev:
        x['reviewStatus'] = '待確認'
        x['reviewNote'] = rev
        n_rev += 1
    else:
        x.pop('reviewStatus', None); x.pop('reviewNote', None)
    io.open(p, 'w', encoding='utf-8').write(json.dumps(x, ensure_ascii=False, indent=1))

print('docs with selectionRules', n_sel, '| docs with reviewStatus', n_rev)
# show samples
for fn in ('data/bloodline/bloodline_荒古聖體.json', 'data/bloodline/bloodline_Vendread.json', 'data/title/title_貝薩因都.json'):
    try:
        x = json.load(io.open(fn, encoding='utf-8'))
        print('==', x['name'], '| sel:', [s[:60] for s in x.get('selectionRules', [])][:2], '| rev:', x.get('reviewStatus'), (x.get('reviewNote') or '')[:60])
    except FileNotFoundError:
        pass
