# -*- coding: utf-8 -*-
"""D2 瞳術 JSON 精修（只改 9 份 JSON）。"""
import io
import json
import re
import sys

ROOT = '.'
sys.path.insert(0, 'build')
import rule_digest as R  # noqa: E402

NAMES = ['狂氣之瞳', '生命之眼', '白眼', '看破之眼', '瞳人語', '石化魔眼', '緋紅之眼', '螺旋魔眼', '見稽古之瞳']
LEVEL_RE = re.compile(r'^(AA|S|A|B|C|D)級')
LABEL_RE = re.compile(r'^(描述|特殊|屬性|能量池|技能樹|特性|價格|前提|本質)\s*[：:]')
RANGE_RE = re.compile(r'p(\d+)(?:\s*[–\-—~至]\s*p?(\d+))?')

DRY = '--write' not in sys.argv


def ref_nums(s):
    out = []
    for m in RANGE_RE.finditer(str(s or '')):
        a = int(m.group(1))
        b = int(m.group(2)) if m.group(2) else a
        for n in range(a, b + 1):
            if n not in out:
                out.append(n)
    return out


def strip_prefix(text, name):
    return re.sub(r'^\s*' + re.escape(name) + r'\s*[：:]\s*', '', text, count=1)


def main():
    log = []
    for name in NAMES:
        path = 'data/doujutsu/doujutsu_%s.json' % name
        d = json.load(io.open(path, encoding='utf-8'))
        blocks = [t.strip() for _, _, t in R.parse_blocks('資源/瞳術/' + name)]
        feat_sec = next(s for s in d['sections'] if s['kind'] == 'features')
        feat_names = [it['name'] for it in feat_sec['items']]

        def is_feature_head(t):
            return any(t.startswith(fn + '：') or t.startswith(fn + ':') for fn in feat_names)

        def is_boundary(t):
            return bool(LABEL_RE.match(t) or LEVEL_RE.match(t) or is_feature_head(t))

        # level ranges
        heads = [(i, LEVEL_RE.match(t).group(1)) for i, t in enumerate(blocks) if LEVEL_RE.match(t)]
        ranges = {}
        for k, (i, lv) in enumerate(heads):
            end = heads[k + 1][0] if k + 1 < len(heads) else len(blocks)
            ranges[lv] = (i, end)

        # summary: first 描述 block + unlabeled continuation（只找第一個等級標題前的頁首）
        summary = ''
        head_limit = heads[0][0] if heads else len(blocks)
        for i, t in enumerate(blocks[:head_limit]):
            if t.startswith('描述：') or t.startswith('描述:'):
                parts = [t]
                j = i + 1
                while j < head_limit and not is_boundary(blocks[j]):
                    parts.append(blocks[j])
                    j += 1
                summary = '\n\n'.join(parts)
                break

        # features
        for it in feat_sec['items']:
            nums = sorted(ref_nums(it.get('ref')))
            start = None
            for n in nums:
                if n - 1 < len(blocks) and (blocks[n - 1].startswith(it['name'] + '：') or blocks[n - 1].startswith(it['name'] + ':')):
                    start = n
                    break
            if start is not None:
                parts = [blocks[start - 1]] + [blocks[n - 1] for n in nums if n > start and n - 1 < len(blocks)]
                first = strip_prefix(parts[0], it['name'])
                it['text'] = '\n\n'.join([first] + parts[1:])
            # else keep existing (trait without standalone detail)

        # traits ↔ features 對齊（同名同級同 rank）
        fmap = {(it.get('level'), it['name']): it for it in feat_sec['items']}
        orphan_traits = []
        orphan_feats = []

        # levels
        levels_sec = next(s for s in d['sections'] if s['kind'] == 'levels')
        levels_sec['title'] = '稱號等級'
        for row in levels_sec['rows']:
            lv = row['level']
            if not heads:
                # 單一兌換單位：等級由頁首價格首字母推得（C+1200 / D+600）
                p = str(row.get('price') or '')
                m = re.match(r'^(AA|S|A|B|C|D)', p)
                if m:
                    row['level'] = m.group(1)
                    row['label'] = '%s級（一次性）' % m.group(1)
            lv = row['level']
            if heads and lv in ranges:
                a, b = ranges[lv]
                blk = blocks[a:b]
            else:
                blk = blocks
            # text = 該級「描述：」全文；原文無此欄 -> None
            text = None
            if not heads:
                text = summary or None
            else:
                for i, t in enumerate(blk):
                    if t.startswith('描述：') or t.startswith('描述:'):
                        parts = [t]
                        j = i + 1
                        while j < len(blk) and not is_boundary(blk[j]):
                            parts.append(blk[j])
                            j += 1
                        text = '\n\n'.join(parts)
                        break
            if text:
                text = re.sub(r'^\s*描述\s*[：:]\s*', '', text, count=1)
            row['text'] = text
            # special = 原文特殊句去前綴；無 -> None
            special = None
            for t in blk:
                if t.startswith('特殊：') or t.startswith('特殊:'):
                    special = re.sub(r'^\s*特殊\s*[：:]\s*', '', t, count=1)
                    break
            row['special'] = special
            # pool / trees from original level block
            pool = None
            note = row.get('note')
            for t in blk:
                if t.startswith('能量池：') or t.startswith('能量池:'):
                    v = re.sub(r'^\s*能量池\s*[：:]\s*', '', t, count=1).strip()
                    if v == '無':
                        pool = None
                        note = '能量池：無'
                    else:
                        pool = v
                    break
            row['pool'] = pool
            if note:
                row['note'] = note
            trees = []
            for t in blk:
                if t.startswith('技能樹：') or t.startswith('技能樹:'):
                    v = re.sub(r'^\s*技能樹\s*[：:]\s*', '', t, count=1).strip()
                    if v and v != '無':
                        trees = [x.strip() for x in re.split(r'[，,、]', v) if x.strip()]
                    break
            row['trees'] = trees
            # trait ranks: 以同級同名 feature 為準
            for tr in row['traits']:
                f = fmap.get((row['level'], tr['name']))
                if f:
                    tr['rank'] = f.get('rank') or '無'
                else:
                    orphan_traits.append((row['level'], tr['name']))
        # feature level fixes for no-level rows
        if not heads:
            row = levels_sec['rows'][0]
            for it in feat_sec['items']:
                if it.get('level') != row['level']:
                    it['level'] = row['level']
            fmap = {(it.get('level'), it['name']): it for it in feat_sec['items']}
            for row2 in levels_sec['rows']:
                for tr in row2['traits']:
                    f = fmap.get((row2['level'], tr['name']))
                    if f:
                        tr['rank'] = f.get('rank') or '無'
                    else:
                        orphan_traits.append((row2['level'], tr['name']))
        # orphan 重算（以最終 level/rank 為準）
        orphan_traits = []
        orphan_feats = []
        trait_keys = set()
        fmap = {(it.get('level'), it['name']): it for it in feat_sec['items']}
        for row in levels_sec['rows']:
            for tr in row['traits']:
                trait_keys.add((row['level'], tr['name']))
                f = fmap.get((row['level'], tr['name']))
                if f:
                    tr['rank'] = f.get('rank') or '無'
                else:
                    orphan_traits.append((row['level'], tr['name']))
        for it in feat_sec['items']:
            if (it.get('level'), it['name']) not in trait_keys:
                orphan_feats.append((it.get('level'), it['name']))

        # prose: 全頁一般規則（僅等級型書且位於第一個等級標題前的「特殊：」）
        prose_parts = []
        if heads:
            first = heads[0][0]
            for t in blocks[:first]:
                if t.startswith('特殊：') or t.startswith('特殊:'):
                    prose_parts.append(t)
        # rebuild sections
        new_secs = []
        if prose_parts:
            new_secs.append({'kind': 'prose', 'title': '全書規則／說明', 'text': '\n\n'.join(prose_parts)})
        for s in d['sections']:
            if s['kind'] == 'prose':
                continue
            new_secs.append(s)
        d['sections'] = new_secs
        d['summary'] = summary

        if DRY:
            print('=' * 20, name)
            print(' summary:', repr(summary[:70]), 'len', len(summary))
            print(' prose:', bool(prose_parts), 'orphan traits', orphan_traits, 'orphan feats', orphan_feats)
            for row in levels_sec['rows']:
                print('  ', row['level'], repr(row['label']), 'pool', repr(row['pool']), 'note', repr(row.get('note')),
                      'special', repr(row['special']), 'textlen', len(row['text'] or ''), 'traits', row['traits'])
            for it in feat_sec['items']:
                print('   F', it['level'], it['name'], it['rank'], 'len', len(it['text']), 'head', repr(it['text'][:30]))
        else:
            io.open(path, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2))
            print('WROTE', path)


if __name__ == '__main__':
    main()
