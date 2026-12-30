# -*- coding: utf-8 -*-
"""由 uhtrpg-resource/1 JSON 產出「item 級搜尋卡」索引（瘦身版）。

用法：
  python build/build_item_index.py                # 預設：data/title/*.json + data/child/*.json → data/index/items.json
  python build/build_item_index.py <json>...      # 指定輸入（輸出仍為 data/index/items.json）

卡片欄位（維護者 2026-12-21 回饋：別太細）：
  id, name, kind, resource_id, parent_id, level, price, acquisition,
  prerequisite, summary, ref
"""
import glob
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'index', 'items.json')


def slug(s):
    s = re.sub(r'\s+', '', str(s))
    s = re.sub(r'[^\w\u4e00-\u9fff\-]', '', s)
    return s or 'x'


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


def build_cards(d, is_child=False):
    rid = d.get('id')
    cards = []
    features = [it for s in d.get('sections', []) if s.get('kind') == 'features' for it in s.get('items', [])]
    for it in features:
        name = it.get('name', '')
        level = it.get('level')
        acq = 'upgrade' if name.startswith('提升') else ('tree' if it.get('tree') else 'direct')
        card = {
            'id': f'{rid}/feature/{level or "x"}/{slug(name)}',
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
        }
        cards.append(card)
    skills = [it for s in d.get('sections', []) if s.get('kind') == 'skills' for it in s.get('items', [])]
    for it in skills:
        name = it.get('name', '')
        level = it.get('level')
        text = it.get('effect') or it.get('text') or ''
        card = {
            'id': f'{rid}/skill/{level or "x"}/{slug(name)}',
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
        }
        cards.append(card)
    attachments = [it for s in d.get('sections', []) if s.get('kind') == 'attachments' for it in s.get('items', [])]
    for it in attachments:
        name = it.get('name', '')
        card = {
            'id': f'{rid}/attachment/{slug(name)}',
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
        }
        cards.append(card)
    items = [it for s in d.get('sections', []) if s.get('kind') == 'items' for it in s.get('items', [])]
    for i_idx, it in enumerate(items):
        name = it.get('name', '')
        level = it.get('level')
        card = {
            'id': f'{rid}/item/{level or "x"}/{slug(name)}/{i_idx}',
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
        }
        cards.append(card)
    if d.get('type') == '專長':
        texts = []
        lvs = []
        for s in d.get('sections', []):
            if s.get('kind') == 'levels':
                for r in s.get('rows', []):
                    if r.get('level'):
                        lvs.append(str(r['level']))
                    if r.get('label'):
                        texts.append(str(r['label']))
            elif s.get('kind') == 'prose':
                texts.append(s.get('text', ''))
        summ = (d.get('summary') or '') + ' ' + '；'.join(texts)
        card = {
            'id': f'{rid}/zhuangzhang',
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
        }
        cards.append(card)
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
                    if child:
                        for cs in child.get('sections', []):
                            if cs.get('kind') == 'prose':
                                summary = make_summary(cs.get('text', ''))
                                break
                    card = {
                        'id': cid,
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
                    }
                    cards.append(card)
    # 子資源自己的項目
    for cid, d in docs.items():
        if d.get('parent'):
            cards += build_cards(d, is_child=True)
    # dedupe id
    seen = {}
    for c in cards:
        seen[c['id']] = c
    cards = list(seen.values())
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    io.open(OUT, 'w', encoding='utf-8').write(json.dumps(cards, ensure_ascii=False, indent=1))
    print('docs', len(docs), 'items', len(cards), '->', OUT)
    from collections import Counter
    print('kinds', dict(Counter(c['kind'] for c in cards)))
    print('resources', dict(Counter(c['resource_id'] for c in cards)))


if __name__ == '__main__':
    main()
