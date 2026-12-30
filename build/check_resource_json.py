# -*- coding: utf-8 -*-
"""驗證 uhtrpg-resource/1 JSON。
用法：python build/check_resource_json.py <json>...
"""
import json
import sys

TOP = ['schema', 'id', 'type', 'name', 'source', 'essence', 'prerequisite', 'oncePrice', 'summary', 'sections']
KINDS = {'levels', 'features', 'skills', 'attachments', 'matrix', 'prose', 'children', 'options', 'items'}


def check(path):
    errs = []
    try:
        d = json.load(open(path, encoding='utf-8'))
    except Exception as e:  # noqa
        return [f'JSON parse error: {e}'], None
    for k in TOP:
        if k not in d:
            errs.append(f'missing top key: {k}')
    if d.get('schema') != 'uhtrpg-resource/1':
        errs.append('schema != uhtrpg-resource/1')
    secs = d.get('sections')
    if not isinstance(secs, list) or not secs:
        errs.append('sections empty')
        return errs, None
    n = dict(levels=0, features=0, skills=0, attachments=0, matrix=0, prose=0, children=0, options=0, items=0)
    for i, s in enumerate(secs):
        k = s.get('kind')
        if k not in KINDS:
            errs.append(f'sections[{i}] bad kind {k}')
            continue
        if 'title' not in s:
            errs.append(f'sections[{i}] missing title')
        if k == 'levels':
            rows = s.get('rows')
            if not isinstance(rows, list) or not rows:
                errs.append(f'sections[{i}] levels.rows empty')
                continue
            for j, r in enumerate(rows):
                need = ['level', 'label', 'price', 'pool', 'trees', 'traits', 'text']
                if not (r.get('pick') or r.get('gift')):
                    need.append('special')  # pick/gift（擇招/贈送分列）可取代 special
                for f in need:
                    if f not in r:
                        errs.append(f'sections[{i}].rows[{j}] missing {f}')
                if not isinstance(r.get('trees'), list):
                    errs.append(f'sections[{i}].rows[{j}].trees not list')
                if not isinstance(r.get('traits'), list):
                    errs.append(f'sections[{i}].rows[{j}].traits not list')
                else:
                    for t in r['traits']:
                        if 'name' not in t or 'rank' not in t:
                            errs.append(f'sections[{i}].rows[{j}].traits item needs name/rank')
                n['levels'] += 1
        elif k == 'features':
            items = s.get('items')
            if not isinstance(items, list) or not items:
                errs.append(f'sections[{i}] features.items empty')
                continue
            for j, it in enumerate(items):
                for f in ('name', 'level', 'rank', 'text'):
                    if f not in it:
                        errs.append(f'sections[{i}].items[{j}] missing {f}')
                if not str(it.get('text', '')).strip():
                    errs.append(f'sections[{i}].items[{j}] ({it.get("name")}) empty text')
            n['features'] += len(items)
        elif k == 'skills':
            items = s.get('items')
            if not isinstance(items, list) or not items:
                errs.append(f'sections[{i}] skills.items empty')
                continue
            for j, it in enumerate(items):
                if 'name' not in it:
                    errs.append(f'sections[{i}].items[{j}] missing name')
                if it.get('name') == '':
                    errs.append(f'sections[{i}].items[{j}] empty name')
            n['skills'] += len(items)
        elif k == 'attachments':
            items = s.get('items')
            if not isinstance(items, list) or not items:
                errs.append(f'sections[{i}] attachments.items empty')
                continue
            for j, it in enumerate(items):
                for f in ('name', 'relation', 'text'):
                    if f not in it:
                        errs.append(f'sections[{i}].items[{j}] missing {f}')
            n['attachments'] += len(items)
        elif k == 'matrix':
            if not isinstance(s.get('headers'), list) or not isinstance(s.get('rows'), list):
                errs.append(f'sections[{i}] matrix needs headers/rows lists')
            else:
                for r in s['rows']:
                    if not isinstance(r, list) or len(r) != len(s['headers']):
                        errs.append(f'sections[{i}] matrix row width mismatch')
            n['matrix'] += 1
        elif k == 'options':
            opts = s.get('options')
            if not isinstance(opts, list) or not opts:
                errs.append(f'sections[{i}] options empty')
                continue
            for j, o in enumerate(opts):
                if not o.get('id') or not o.get('name'):
                    errs.append(f'sections[{i}].options[{j}] needs id/name')
                if not isinstance(o.get('benefits'), dict) or not o.get('benefits'):
                    errs.append(f'sections[{i}].options[{j}] needs benefits dict')
            n['options'] += len(opts)
        elif k == 'children':
            items = s.get('items')
            if not isinstance(items, list) or not items:
                errs.append(f'sections[{i}] children.items empty')
                continue
            for j, it in enumerate(items):
                if not it.get('name') or not it.get('id'):
                    errs.append(f'sections[{i}].items[{j}] children item needs name/id')
            n['children'] += len(items)
        elif k == 'items':
            items = s.get('items')
            if not isinstance(items, list) or not items:
                errs.append(f'sections[{i}] items.items empty')
                continue
            for j, it in enumerate(items):
                if not str(it.get('name', '')).strip():
                    errs.append(f'sections[{i}].items[{j}] missing/empty name')
                if 'stats' in it and not isinstance(it['stats'], list):
                    errs.append(f'sections[{i}].items[{j}] stats not list')
                for st in (it.get('stats') or []):
                    if not isinstance(st, dict) or 'k' not in st or 'v' not in st:
                        errs.append(f'sections[{i}].items[{j}] stats entry needs k/v')
                for ab in (it.get('abilities') or []):
                    if not str(ab.get('name', '')).strip() or 'text' not in ab:
                        errs.append(f'sections[{i}].items[{j}] ability needs name/text')
            n['items'] += len(items)
        elif k == 'prose':
            if not str(s.get('text', '')).strip():
                errs.append(f'sections[{i}] prose empty text')
            n['prose'] += 1
    return errs, {'name': d.get('name'), **n}


def main():
    bad = 0
    for p in sys.argv[1:]:
        errs, info = check(p)
        if errs:
            bad += 1
            print('FAIL', p)
            for e in errs[:10]:
                print('   -', e)
        else:
            print('PASS', p, info)
    print('files', len(sys.argv) - 1, 'bad', bad)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
