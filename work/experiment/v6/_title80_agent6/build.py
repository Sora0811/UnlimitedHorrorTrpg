#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build REG files from templates + auto-extracted §5 tables."""
import io, os, re, sys
sys.path.insert(0, r'D:\Codex\UHTRPG rulebook\work\experiment\v6\_title80_agent6')
from extract import parse_region

DIR = r'D:\Codex\UHTRPG rulebook\work\experiment\v6\_title80_agent6'
REG = r'D:\Codex\UHTRPG rulebook\work\experiment\v6\reg'

CONFIG = {}

# ---- helpers ----
def norm_cell(s):
    s = s.replace('\r', ' ').replace('\n', ' ').replace('|', '｜')
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def render_region(name, reg):
    items = parse_region(name, reg['start'], reg.get('end'), reg.get('head_price', False))
    # normalise fields
    norm = []
    present = []
    for it in items:
        if reg.get('exclude') and it['name'] in reg['exclude']:
            continue
        fields = {}
        note = []
        passive = []
        for lab, val in it['fields']:
            lab = lab.strip()
            val = val.strip()
            if lab == '能耗':
                lab = '消耗'
            if lab == '被動':
                passive.append(val)
                continue
            if lab in ('增幅', '研發', '特殊', '加成', '升級', '塗抹', '基礎效用', '制符', '備註'):
                note.append(lab + '：' + val)
                continue
            if lab == '__raw__':
                fields['效果'] = (fields.get('效果', '') + ' ' + val).strip()
                continue
            if lab in fields:
                fields[lab] = fields[lab] + ' ' + val
            else:
                fields[lab] = val
        if passive:
            pv = '被動：' + ' '.join(passive)
            fields['效果'] = (pv + (' ' + fields['效果'] if fields.get('效果') else '')).strip()
        if note:
            fields['備註'] = ' ； '.join(note)
        # level
        m = re.match(r'^(AA|A|B|C|D|S)\+', it['price'].strip())
        lvl = m.group(1) if m else reg.get('level_default', '原文無此欄')
        ent = '無'
        if reg.get('entities'):
            ent = reg['entities'].get(it['name'], '無')
        if reg.get('entity_suffix'):
            ent = it['name'] + reg['entity_suffix']
        row = {'名稱': it['name'].strip(), '級': lvl, '價格': it['price'].strip(),
               '段號': f"p{it['start']}–p{it['end']}", '產生實體': ent}
        row.update(fields)
        norm.append(row)
        for k in fields:
            if k not in present:
                present.append(k)
    order = ['前提', '關鍵詞', '關鍵字', '專業', '威力值', '成分', '動作', '消耗', '射程', '範圍', '目標', '持續',
             '描述', '效果', '分類', '體積', '類別', '最低材料', '製造時間', '製造DC', '備註']
    cols = ['名稱', '級', '價格'] + [c for c in order if c in present] + ['段號', '產生實體']
    if reg.get('cols'):
        cols = reg['cols']
    out = []
    if reg.get('title'):
        out.append(reg['title'])
        out.append('')
    if reg.get('note'):
        out.append(reg['note'])
        out.append('')
    out.append('| ' + ' | '.join(cols) + ' |')
    out.append('|' + '|'.join(['---'] * len(cols)) + '|')
    for row in norm:
        vals = []
        for c in cols:
            v = row.get(c, '原文無此欄' if c not in ('名稱', '級', '價格', '段號', '產生實體') else '—')
            v = norm_cell(v) if v else '原文無此欄'
            vals.append(v)
        out.append('| ' + ' | '.join(vals) + ' |')
    return '\n'.join(out)


def render_grouped(name, reg):
    from extract import load
    blocks = [(no, t) for no, sub, t in load(name) if reg['start'] <= no <= reg.get('end', 10**9)]
    hdr_re = re.compile(r'^(.*?)（\s*(AA|[DCBAS])\s*\+\s*(\d+)\s*）\s*[：:]?\s*$')
    cur = None
    rows = []
    for no, t in blocks:
        t = t.strip()
        m = hdr_re.match(t)
        if m:
            cur = {'price': m.group(2) + '+' + m.group(3), 'level': m.group(2), 'label': m.group(1).strip()}
            continue
        if cur is None:
            continue
        # technique: split name:effect at first full/half colon
        mm = re.match(r'^(.*?)[：:]\s*(.*)$', t, re.S)
        if mm:
            nm, eff = mm.group(1).strip(), mm.group(2).strip()
        else:
            nm, eff = t, ''
        rows.append('| %s | %s | %s | p%d | %s | 無 |' % (
            norm_cell(nm), cur['level'], cur['price'], no, norm_cell(eff)))
    header = '| 名稱 | 級 | 價格 | 段號 | 效果 | 產生實體 |\n|---|---|---|---|---|---|'
    return header + '\n' + '\n'.join(rows)


def render_sec4(name, reg):
    """Render rows of a §4 table from item blocks.
    reg keys: start,end,relation,mother,reason_tpl,with_spec
    """
    items = parse_region(name, reg['start'], reg.get('end'))
    rows = []
    for it in items:
        f = {}
        for lab, val in it['fields']:
            f[lab] = (f.get(lab, '') + ' ' + val).strip()
        reason = reg.get('reason_tpl', '原文購買清單條目')
        try:
            fmt = {k: v for k, v in f.items()}
            fmt.update({'name': it['name'], 'price': it['price']})
            class D(dict):
                def __missing__(self, k):
                    return ''
            reason = reason.format_map(D(fmt))
        except Exception:
            pass
        mother = reg.get('mother', '')
        try:
            class D2(dict):
                def __missing__(self, k):
                    return ''
            mother = mother.format_map(D2({'name': it['name'], 'price': it['price']}))
        except Exception:
            pass
        rng = f"p{it['start']}–p{it['end']}"
        spec = rng if reg.get('with_spec') else '原文無此欄'
        rows.append('| %s | %s | %s | %s | %s | %s |' % (
            norm_cell(it['name'] + reg.get('name_suffix', '')), reg.get('relation', '裝備'), norm_cell(mother), rng, spec,
            norm_cell(reason)))
    return '\n'.join(rows)


def build(name, verbose=True):
    cfg = CONFIG[name]
    tpl_path = os.path.join(DIR, 'tpl', name + '.md')
    s = io.open(tpl_path, encoding='utf-8').read()
    for key, regions in cfg['tables'].items():
        chunks = []
        for reg in regions:
            if reg.get('grouped'):
                chunks.append(render_grouped(name, reg))
            else:
                chunks.append(render_region(name, reg))
        s = s.replace('{{TABLE:%s}}' % key, '\n\n'.join(chunks))
    for key, regions in cfg.get('sec4', {}).items():
        chunks = []
        for reg in regions:
            chunks.append(render_sec4(name, reg))
        s = s.replace('{{SEC4:%s}}' % key, '\n\n'.join(chunks))
    out_path = os.path.join(REG, 'title_' + name + '.md')
    with io.open(out_path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(s)
    if verbose:
        print('built', out_path, len(s))


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] != 'all':
        from build_cfg import CONFIG as C
        CONFIG.update(C)
        build(sys.argv[1])
    else:
        from build_cfg import CONFIG as C
        CONFIG.update(C)
        for n in C:
            build(n)
