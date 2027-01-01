# -*- coding: utf-8 -*-
"""由 uhtrpg-resource/1 JSON 產出「item 級搜尋卡」索引（瘦身版）。

用法：
  python build/build_item_index.py                # 預設：data/*/*.json → data/index/items.json + data/index/page_map.json
  python build/build_item_index.py <json>...      # 指定輸入（輸出仍為 data/index/items.json）

卡片欄位：
  id, uid, name, kind, resource_id, parent_id, level, price, acquisition,
  prerequisite, summary, ref, anchor, extra, category

  - anchor：樣張頁內錨點（無則 None；reader 連結會接 #anchor）。
  - extra：摘要以外的可搜文字（能力名、stats、全文尾段、類別/關鍵詞…）。
  - 資源頁卡：每份資源一卡（kind = 「資源·<type>」），讓頁名本身可被搜到；
    專長以專長卡（kind 專長）作頁卡、子資源以父頁清單的「子資源」卡作頁卡，不重複加。
"""
import glob
import io
import json
import os
import re
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'index', 'items.json')
OUT_MAP = os.path.join(ROOT, 'data', 'index', 'page_map.json')


def slug(s):
    s = re.sub(r'\s+', '', str(s))
    s = re.sub(r'[^\w\u4e00-\u9fff\-]', '', s)
    return s or 'x'


def clip(s, n=360):
    s = re.sub(r'\s+', ' ', str(s or '')).strip()
    return s if len(s) <= n else s[:n] + '…'


def make_summary(text):
    t = re.sub(r'\s+', ' ', str(text or '')).strip()
    if not t:
        return ''
    # 取前 1–2 句（到 。！？ 為止），最多 ~90 字
    parts = re.split(r'(?<=[。！？!?])', t)
    out = ''
    for p in parts:
        if not p.strip():
            continue
        if out and len(out) + len(p) > 90:
            break
        out += p.strip()
        if len(out) >= 55:
            break
    if len(out) > 110:
        out = out[:110].rstrip() + '…'
    elif len(out) < len(t):
        out += '…'
    return out


def price_of_level(d, level):
    prices = set()
    for s in d.get('sections', []):
        if s.get('kind') == 'levels':
            for r in s.get('rows', []):
                if r.get('level') == level and r.get('price'):
                    prices.add(r['price'])
    return next(iter(prices)) if len(prices) == 1 else None


def doc_flags(d):
    f = []
    if d.get('selectionRules'):
        f.append('選開')
    if d.get('reviewStatus'):
        f.append(str(d['reviewStatus']))
    if any(s.get('kind') == 'levels' and any('自訂' in str(r.get('level')) for r in s.get('rows', []))
           for s in d.get('sections', [])):
        f.append('自訂層')
    return f


def doc_limits_text(d):
    parts = []
    parts += [str(x) for x in (d.get('selectionRules') or [])]
    if d.get('reviewNote'):
        parts.append(str(d['reviewNote']))
    return ' '.join(parts)


SKILL_META = ('action', 'cost', 'dc', 'range', 'area', 'target', 'duration',
              'power', 'profession', 'components', 'keywords', 'opposed', 'level')


def build_cards(d, is_child=False):
    rid = d.get('id')
    secs = d.get('sections', [])
    cards = []
    base_flags = doc_flags(d)
    lim_txt = doc_limits_text(d)

    # 特性錨點：f-{section}-{index}；同名同級同分支重複者只有第一筆有錨點（與 renderer 一致）
    feat_anchor = {}
    for si, s in enumerate(secs):
        if s.get('kind') == 'features':
            for j, it in enumerate(s.get('items', [])):
                key = (it.get('branch') or None, it.get('level'), it.get('name'))
                feat_anchor.setdefault(key, f'f-{si}-{j}')

    for si, s in enumerate(secs):
        if s.get('kind') != 'features':
            continue
        for j, it in enumerate(s.get('items', [])):
            name = it.get('name', '')
            level = it.get('level')
            acq = 'upgrade' if name.startswith('提升') else ('tree' if it.get('tree') else 'direct')
            key = (it.get('branch') or None, it.get('level'), it.get('name'))
            own = f'f-{si}-{j}'
            anchor = own if feat_anchor.get(key) == own else None
            extra = clip(' '.join(x for x in (it.get('branch') or '', it.get('rank') or '', it.get('tree') or '', it.get('text') or '') if x), 420)
            card = {
                'id': f'{rid}/feature/{level or "x"}/{slug(name)}/{j}',
                'uid': it.get('uid'),
                'name': name,
                'kind': '特性',
                'resource_id': rid,
                'parent_id': d.get('parent') if is_child else rid,
                'level': level,
                'price': price_of_level(d, level),
                'acquisition': acq,
                'prerequisite': d.get('prerequisite'),
                'summary': make_summary(it.get('text', '')),
                'ref': it.get('ref'),
                'anchor': anchor,
                'extra': extra,
            }
            cards.append(card)

    for si, s in enumerate(secs):
        if s.get('kind') != 'skills':
            continue
        for j, it in enumerate(s.get('items', [])):
            name = it.get('name', '')
            level = it.get('level')
            text = it.get('effect') or it.get('text') or ''
            meta_txt = ' '.join(str(it.get(k) or '') for k in ('branch',) + SKILL_META)
            extra = clip(' '.join(x for x in (meta_txt, it.get('text') or '', it.get('effect') or '') if x), 480)
            card = {
                'id': f'{rid}/skill/{level or "x"}/{slug(name)}/{j}',
                'uid': it.get('uid'),
                'name': name,
                'kind': '技能',
                'resource_id': rid,
                'parent_id': d.get('parent') if is_child else rid,
                'level': level,
                'price': it.get('price'),
                'acquisition': 'tree',
                'prerequisite': it.get('prerequisite') or d.get('prerequisite'),
                'summary': make_summary(text),
                'ref': it.get('ref'),
                'anchor': f'k-{si}-{j}',
                'extra': extra,
            }
            cards.append(card)

    for si, s in enumerate(secs):
        if s.get('kind') != 'attachments':
            continue
        for j, it in enumerate(s.get('items', [])):
            name = it.get('name', '')
            card = {
                'id': f'{rid}/attachment/{slug(name)}/{j}',
                'uid': it.get('uid'),
                'name': name,
                'kind': '附屬',
                'resource_id': rid,
                'parent_id': d.get('parent') if is_child else rid,
                'level': None,
                'price': None,
                'acquisition': 'attached',
                'prerequisite': d.get('prerequisite'),
                'summary': make_summary(it.get('text', '')),
                'ref': it.get('ref'),
                'anchor': f'a-{si}-{j}',
                'extra': clip(' '.join(x for x in (it.get('relation') or '', it.get('text') or '') if x), 360),
            }
            cards.append(card)

    items = []
    for si, s in enumerate(secs):
        if s.get('kind') != 'items':
            continue
        for j, it in enumerate(s.get('items', [])):
            items.append((si, j, it))
    for i_idx, (si, j, it) in enumerate(items):
        name = it.get('name', '')
        level = it.get('level')
        abilities = it.get('abilities') or []
        ab_txt = ' '.join(
            ' '.join(x for x in ((a.get('name') or ''), (a.get('text') or '')) if x) for a in abilities)
        st_txt = ' '.join(f'{x.get("k", "")} {x.get("v", "")}' for x in (it.get('stats') or []))
        extra = clip(' '.join(x for x in (
            it.get('category') or '', it.get('essence') or '', it.get('size') or '',
            st_txt, ab_txt, it.get('text') or '', it.get('note') or '') if x), 520)
        card = {
            'id': f'{rid}/item/{level or "x"}/{slug(name)}/{i_idx}',
            'uid': it.get('uid'),
            'name': name,
            'kind': '物品',
            'resource_id': rid,
            'parent_id': d.get('parent') if is_child else rid,
            'level': level,
            'price': it.get('price'),
            'acquisition': None,
            'prerequisite': it.get('prerequisite') or d.get('prerequisite'),
            'summary': make_summary(it.get('text') or ''),
            'ref': None,
            'anchor': f'item-{si}-{j}',
            'extra': extra,
            'category': it.get('category'),
        }
        cards.append(card)

    if d.get('type') == '專長':
        texts = []
        lvs = []
        first_sec = None
        for si, s in enumerate(secs):
            if s.get('kind') == 'levels':
                if first_sec is None:
                    first_sec = si
                for r in s.get('rows', []):
                    if r.get('level'):
                        lvs.append(str(r['level']))
                    if r.get('label'):
                        texts.append(str(r['label']))
            elif s.get('kind') == 'prose':
                if first_sec is None:
                    first_sec = si
                texts.append(s.get('text', ''))
        cat = d.get('category') or ''
        sub = d.get('subcategory') or ''
        prefix = f'【{cat}·{sub}】' if sub else f'【{cat}】'
        summ = prefix + ' ' + (d.get('summary') or '') + ' ' + '；'.join(texts)
        card = {
            'id': f'{rid}/zhuangzhang',
            'uid': f'{rid}#specialty',
            'name': d.get('name', ''),
            'kind': '專長',
            'resource_id': rid,
            'parent_id': d.get('parent') if is_child else rid,
            'level': '/'.join(lvs) if lvs else None,
            'price': None,
            'acquisition': None,
            'prerequisite': d.get('prerequisite'),
            'summary': make_summary(summ),
            'ref': None,
            'anchor': f's{first_sec}' if first_sec is not None else None,
            'extra': clip(' '.join(x for x in (cat, sub, ' '.join(texts)) if x), 420),
            'category': (cat + ('·' + sub if sub else '')) if cat else None,
        }
        cards.append(card)

    # 等級列卡（D/C/… 可搜、可錨定）：專長已有專長卡（doc 級）故不重複
    if d.get('type') != '專長':
        typ = d.get('type') or ''
        for si, s in enumerate(secs):
            if s.get('kind') != 'levels':
                continue
            for j, r in enumerate(s.get('rows', [])):
                lv = r.get('level')
                tr = ' '.join(t.get('name') or '' for t in (r.get('traits') or []))
                extra = clip(' '.join(x for x in (
                    r.get('label') or '', r.get('attributes') or '', r.get('special') or '',
                    r.get('prerequisite') or '', r.get('note') or '',
                    r.get('pool') or '', ' '.join(r.get('trees') or []), tr, r.get('text') or '',
                    d.get('summary') or '', lim_txt) if x), 470)
                summ_src = ' '.join(x for x in (r.get('label') or '', r.get('text') or '', r.get('special') or '', r.get('prerequisite') or '') if x)
                eff = r.get('effectivePrice') or r.get('price')
                cards.append({
                    'id': f'{rid}/level/{si}-{j}',
                    'uid': r.get('uid'),
                    'name': d.get('name', ''),
                    'kind': typ,
                    'resource_id': rid,
                    'parent_id': d.get('parent') if is_child else rid,
                    'level': lv,
                    'price': eff,
                    'acquisition': None,
                    'prerequisite': r.get('prerequisite') or d.get('prerequisite'),
                    'summary': make_summary(summ_src),
                    'ref': None,
                    'anchor': f'lv-{si}-{j}',
                    'extra': clip((extra + (' 預設價' if (not r.get('price') and r.get('effectivePrice')) else '')).strip(), 480),
                    'category': typ,
                    'flags': list(base_flags) + (['自訂層'] if ('自訂' in str(lv) and '自訂層' not in base_flags) else []),
                })

    # 資源頁卡（頁名可搜）：專長已有專長卡、子資源由父頁清單的「子資源」卡代表
    if not is_child and d.get('type') != '專長':
        typ = d.get('type') or ''
        summ = d.get('summary') or ''
        prose_txt = ''
        if not summ:
            for s in secs:
                if s.get('kind') == 'prose' and (s.get('text') or '').strip():
                    prose_txt = s.get('text')
                    break
        extra = clip(' '.join(x for x in (typ, prose_txt, d.get('essence') or '', lim_txt) if x), 420)
        cards.append({
            'id': f'{rid}/resource',
            'uid': f'{rid}#resource',
            'name': d.get('name', ''),
            'kind': '資源·' + typ if typ else '資源',
            'resource_id': rid,
            'parent_id': d.get('parent') if is_child else rid,
            'level': None,
            'price': None,
            'acquisition': None,
            'prerequisite': d.get('prerequisite'),
            'summary': make_summary(summ or prose_txt),
            'ref': None,
            'anchor': None,
            'extra': extra,
            'category': typ,
        })
    for c in cards:
        c.setdefault('flags', list(base_flags))
    return cards


def main():
    if len(sys.argv) > 1:
        paths = sys.argv[1:]
    else:
        paths = []
        for sub in ('title', 'child', 'grimoire', 'xiuzhen', 'doujutsu', 'gaizao', 'bloodline', 'jiyi', 'wupin', 'nengliangchi', 'specialty'):
            paths += sorted(glob.glob(os.path.join(ROOT, 'data', sub, '*.json')))
    docs = {}
    for p in paths:
        d = json.load(io.open(p, encoding='utf-8'))
        docs[d.get('id')] = d
    cards = []
    # 主資源（非子資源）
    for rid, d in docs.items():
        if d.get('parent'):
            continue
        cards += build_cards(d, is_child=False)
        # children 清單 → 子資源卡
        for s in d.get('sections', []):
            if s.get('kind') == 'children':
                for it in s.get('items', []):
                    cid = it.get('id')
                    child = docs.get(cid)
                    summary = ''
                    extra = ''
                    if child:
                        for cs in child.get('sections', []):
                            if cs.get('kind') == 'prose':
                                summary = make_summary(cs.get('text', ''))
                                extra = clip(cs.get('text', ''), 360)
                                break
                    card = {
                        'id': cid,
                        'uid': f'{cid}#child',
                        'name': it.get('name', ''),
                        'kind': '子資源',
                        'resource_id': cid,
                        'parent_id': rid,
                        'level': None,
                        'price': None,
                        'acquisition': 'attached',
                        'prerequisite': d.get('prerequisite'),
                        'summary': summary or make_summary(child.get('summary', '') if child else ''),
                        'ref': it.get('ref'),
                        'anchor': None,
                        'extra': extra or (child.get('summary') or '' if child else ''),
                        'category': '子資源',
                    }
                    cards.append(card)
    # 子資源自己的項目
    for cid, d in docs.items():
        if d.get('parent'):
            cards += build_cards(d, is_child=True)
    # dedupe id（理論上不再重複；保留保險）
    seen = {}
    for c in cards:
        seen[c['id']] = c
    cards = list(seen.values())
    # 穩定識別：uid = resource_id#(anchor 或 id)。anchor（f-/k-/item-/a-/lv-/s-）不隨 level 等欄位修正而變；
    # id 為人可讀 slug（特性卡的 id 含 level，level 修正時會改名），外部引用請用 anchor 或 uid。
    for c in cards:
        if not c.get('uid'):
            c['uid'] = f"{c['resource_id']}#{c['anchor'] or c['id']}"
    for c in cards:
        if 'flags' not in c:
            dd = docs.get(c.get('resource_id'))
            c['flags'] = doc_flags(dd) if dd else []
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    io.open(OUT, 'w', encoding='utf-8').write(json.dumps(cards, ensure_ascii=False, indent=1))
    print('docs', len(docs), 'items', len(cards), '->', OUT)
    print('kinds', dict(Counter(c['kind'] for c in cards)))

    # page_map：舊頁路徑（search-index 的 p，去尾斜線）→ 樣張 resource_id（僅來源唯一者）
    src = {}
    for rid, d in docs.items():
        s = (d.get('source') or '').strip().rstrip('/')
        if s:
            src.setdefault(s, []).append(rid)
    page_map = {k: v[0] for k, v in src.items() if len(v) == 1}
    io.open(OUT_MAP, 'w', encoding='utf-8').write(json.dumps(page_map, ensure_ascii=False, indent=1))
    print('page_map', len(page_map), '->', OUT_MAP)


if __name__ == '__main__':
    main()
