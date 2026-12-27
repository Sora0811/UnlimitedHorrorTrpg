# -*- coding: utf-8 -*-
"""GZ8：縫合怪_生體改造 14 檔 → data/gaizao/*.json

玩家文字一律取自原文 blocks（build.rule_digest.parse_blocks），
md-v2 僅作互證；除欄位前綴外不改字。
另附：trait↔feature orphan、玩家文字 regex、原文 blocks 覆蓋 audit。
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R  # noqa: E402

SRC = '資源/改造/魔幻本質類改造/縫合怪_生體改造/'
OUT_DIR = os.path.join(ROOT, 'data', 'gaizao')

# (id, name, rel)
ZONGGANG = ('gaizao_縫合怪_生體改造_總綱', '縫合怪_生體改造（總綱）', '總綱')
ZONGGANG_NAME = ZONGGANG[1]

PIAN = [
    ('gaizao_大腦篇', '大腦篇'),
    ('gaizao_皮膚篇', '皮膚篇'),
    ('gaizao_肌肉篇', '肌肉篇'),
    ('gaizao_其他篇', '其他篇'),
    ('gaizao_香料篇', '香料篇'),
    ('gaizao_容姿篇', '容姿篇'),
    ('gaizao_核心篇', '核心篇'),
    ('gaizao_骨骼篇', '骨骼篇'),
    ('gaizao_眼眸篇', '眼眸篇'),
    ('gaizao_筋脈篇', '筋脈篇'),
    ('gaizao_輔助器篇', '輔助器篇'),
    ('gaizao_雜物篇', '雜物篇'),
    ('gaizao_觸鬚篇', '觸鬚篇'),
]

PLAYER_REGEX = re.compile(
    r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄')

# 特性行名與詳述段名不一致（原文如此）：詳述段落歸到特性行名
DETAIL_ALIAS = {'加值變化': '加值轉換'}
# 個別項目：詳述段名 → 特性行名
ITEM_ALIAS = {('皮膚篇', '鱗甲層肌膚'): {'角質': '鱗甲'}}
# 詳述段有標題但特性行未列（原文如此）：併入前一個特性，保留原標題文字
ABSORB_DETAIL = {'完美容資'}


def norm_ws(text):
    """段內 CRLF 合併為單空格（brief 許可）；不改字。"""
    if '\r' in text or '\n' in text:
        text = re.sub(r'[ \t]*\r?\n[ \t]*', ' ', text)
        text = re.sub(r' {2,}', ' ', text)
    return text


def get_blocks(name):
    return [norm_ws(b[2]) for b in R.parse_blocks(SRC + name)]


def strip_prefix(text, prefix):
    assert text.startswith(prefix), (prefix, text[:40])
    return text[len(prefix):].lstrip()


def parse_traits(line):
    """特性：A（三特性）、B、C …… → [{name, rank}]"""
    body = strip_prefix(line, '特性：')
    out = []
    for seg in re.split(r'[、，,]', body):
        seg = seg.strip()
        while seg:
            m = re.match(r'^([^（]+?)\s*（([^（）]+)）\s*(.*)$', seg, re.S)
            if m:
                out.append({'name': m.group(1).strip(), 'rank': m.group(2).strip()})
                seg = m.group(3).strip()
            else:
                out.append({'name': seg.strip(), 'rank': '無'})
                seg = ''
    return out


def split_items(blocks):
    starts = [i for i in range(len(blocks) - 1) if blocks[i + 1].startswith('編號：')]
    items = []
    for k, st in enumerate(starts):
        en = starts[k + 1] if k + 1 < len(starts) else len(blocks)
        items.append(blocks[st:en])
    return items


def delabel(text):
    """去掉開頭的『標籤：』，回傳 (label, body)。"""
    i = text.find('：')
    if i < 0:
        return None, text
    return text[:i].strip(), text[i + 1:].lstrip()


def build_pian(page, page_blocks):
    # 其他篇原文沒有頁標題段（p1 即第一個改造名）
    if page != '其他篇':
        assert page_blocks[0] == page, (page, page_blocks[0])
    assert not any(b.startswith('本質：') for b in page_blocks), page
    items = split_items(page_blocks)
    assert items, page

    rows, features, attachments = [], [], []
    for chunk in items:
        name = chunk[0]
        fields = {}
        desc = None
        traits = None
        ti = None
        for i, b in enumerate(chunk[1:], 1):
            if b.startswith('特性：'):
                ti = i
                traits = parse_traits(b)
                break
            if b.startswith('描述：'):
                desc = strip_prefix(b, '描述：')
                fields['描述'] = b
            elif '：' in b:
                lab = b.split('：', 1)[0]
                fields[lab] = b
            else:
                raise AssertionError(('unexpected block before 特性', page, name, b[:40]))
        assert ti is not None and traits is not None and desc is not None, (page, name)

        # ---- details (after 特性 line) ----
        rest = chunk[ti + 1:]
        # attachments: a header block (no colon label) followed by 描述：
        attach_at = len(rest)
        for j in range(len(rest) - 1):
            if '：' not in rest[j] and rest[j + 1].startswith('描述：'):
                attach_at = j
                break
        det = rest[:attach_at]
        # all 特殊： blocks of this item
        special_bodies = []
        det2 = []
        for b in det:
            if b.startswith('特殊：'):
                v = strip_prefix(b, '特殊：')
                if v != '無':
                    special_bodies.append(v)
            else:
                det2.append(b)
        det = det2

        aliases = dict(DETAIL_ALIAS)
        aliases.update(ITEM_ALIAS.get((page, name), {}))
        trait_names = [t['name'] for t in traits]
        parts = {t['name']: [] for t in traits}
        seen_current = [None]
        for b in det:
            lab, body = delabel(b)
            target = None
            if lab is not None and lab in trait_names:
                target = lab
            elif lab is not None and lab in aliases and aliases[lab] in trait_names:
                target = aliases[lab]
            if target is not None:
                parts[target].append(body)
                seen_current[0] = target
            elif lab is not None and lab in ABSORB_DETAIL and seen_current[0] is not None:
                # 併入前一特性，保留原文整段（含標題）
                parts[seen_current[0]].append(b)
            else:
                assert seen_current[0] is not None, (page, name, b[:40])
                parts[seen_current[0]].append(b)

        item_features = []
        for t in traits:
            body = parts[t['name']]
            if body:
                text = '\n\n'.join(body)
            else:
                # 特性行有列出但原文沒有詳述段：以特性名本身為 text（與其他批次同例）
                text = t['name']
            item_features.append({
                'name': t['name'],
                'level': name,
                'rank': t['rank'],
                'text': text,
            })
        features.extend(item_features)

        # ---- row ----
        meta = [fields['編號'], fields['分類'], fields['位置']]
        if '前提' in fields:
            meta.append(fields['前提'])
        txt = '\n\n'.join(meta + [desc])
        attr = None
        if '屬性' in fields:
            v = strip_prefix(fields['屬性'], '屬性：')
            if v != '無':
                attr = v
        row = {
            'level': name,
            'label': name,
            'price': strip_prefix(fields['價格'], '價格：'),
            'pool': None,
            'trees': [],
            'traits': traits,
            'special': '\n\n'.join(special_bodies) if special_bodies else None,
            'text': txt,
        }
        if attr is not None:
            row['attributes'] = attr
        rows.append(row)

        # ---- attachments ----
        if attach_at < len(rest):
            astart = attach_at
            while astart < len(rest):
                aname = rest[astart]
                assert rest[astart + 1].startswith('描述：'), (page, name, aname)
                aend = len(rest)
                for j in range(astart + 2, len(rest)):
                    if j + 1 < len(rest) and '：' not in rest[j] and rest[j + 1].startswith('描述：'):
                        aend = j
                        break
                atexts = rest[astart + 1:aend]
                attachments.append({
                    'name': aname,
                    'relation': name,
                    'text': '\n\n'.join(atexts),
                })
                astart = aend
            assert len(attachments) <= 2

    sections = [
        {'kind': 'levels', 'title': '生體改造', 'rows': rows},
        {'kind': 'features', 'title': '特性詳述', 'items': features},
    ]
    if attachments:
        sections.append({'kind': 'attachments', 'title': '生成物', 'items': attachments})

    data = {
        'schema': 'uhtrpg-resource/1',
        'id': 'gaizao_' + page,
        'type': '改造',
        'name': page,
        'source': '資源/改造/' + SRC[len('資源/改造/'):] + page,
        'essence': None,
        'prerequisite': None,
        'oncePrice': None,
        'summary': '',
        'sections': sections,
        'notes': [],
    }
    return data


def build_zonggang():
    b = get_blocks('總綱')
    assert len(b) == 13, len(b)
    assert b[0] == '縫合怪/生體改造'
    assert strip_prefix(b[1], '本質：') == '魔幻本質'
    summary = strip_prefix(b[2], '描述：')
    assert b[4] == '總綱：'
    # p4 (特殊) + p6 (分類) 放入「總綱」；其餘依原文小標分節
    prose = [
        ('總綱', [b[3], b[5]]),
        ('移植', [strip_prefix(b[6], '移植：')]),
        ('異化', [strip_prefix(b[7], '異化：')]),
        ('特殊植入', [strip_prefix(b[8], '特殊植入：')]),
        ('內耗', [strip_prefix(b[9], '內耗：'), b[10]]),
        ('損耗', [strip_prefix(b[11], '損耗：'), b[12]]),
    ]
    data = {
        'schema': 'uhtrpg-resource/1',
        'id': ZONGGANG[0],
        'type': '改造',
        'name': ZONGGANG[1],
        'source': '資源/改造/' + SRC[len('資源/改造/'):] + '總綱',
        'essence': '魔幻本質',
        'prerequisite': None,
        'oncePrice': None,
        'summary': summary,
        'sections': [{'kind': 'prose', 'title': t, 'text': '\n\n'.join(ps)} for t, ps in prose],
        'notes': [],
    }
    return data


# ---------------------------------------------------------------- audit

def collect_strings(obj, out):
    if isinstance(obj, str):
        out.append(obj)
    elif isinstance(obj, list):
        for x in obj:
            collect_strings(x, out)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k in ('schema', 'id', 'type', 'source'):
                continue
            collect_strings(v, out)


def audit(data, blocks):
    strings = []
    collect_strings(data, strings)
    joined = '\n'.join(strings)
    levels = [r for s in data['sections'] if s['kind'] == 'levels' for r in s['rows']]
    feats = [r for s in data['sections'] if s['kind'] == 'features' for r in s['items']]
    # orphan
    tmap = {(r['level'], t['name']): t['rank'] for r in levels for t in r['traits']}
    fmap = {(f['level'], f['name']): f['rank'] for f in feats}
    orphan_trait = sorted(set(tmap) - set(fmap))
    orphan_feat = sorted(set(fmap) - set(tmap))
    rank_mismatch = sorted(k for k in set(tmap) & set(fmap) if tmap[k] != fmap[k])
    # regex
    hits = sorted(set(PLAYER_REGEX.findall(joined)))
    # coverage
    uncovered, structured = [], []
    for idx, b in enumerate(blocks):
        if b in joined:
            continue
        if b.startswith('特性：'):
            ts = parse_traits(b)
            if all(any(t['name'] == x['name'] and t['rank'] == x['rank']
                       for r in levels for t in r['traits']) for x in ts):
                structured.append((idx + 1, '特性行→traits', b))
                continue
        if b == '屬性：無':
            structured.append((idx + 1, '屬性：無→不列 attributes', b))
            continue
        if b == '特殊：無':
            structured.append((idx + 1, '特殊：無→null', b))
            continue
        if b == '總綱：' or (idx == 0 and b == '縫合怪/生體改造' and data['id'] == ZONGGANG[0]):
            structured.append((idx + 1, '結構標題', b))
            continue
        lab, body = delabel(b)
        if body and body in joined:
            structured.append((idx + 1, '去前綴「%s：」→內文' % lab, b))
            continue
        uncovered.append((idx + 1, b[:60]))
    return {
        'blocks': len(blocks),
        'levels': len(levels),
        'features': len(feats),
        'attachments': sum(len(s['items']) for s in data['sections'] if s['kind'] == 'attachments'),
        'prose': sum(1 for s in data['sections'] if s['kind'] == 'prose'),
        'summary_len': len(data.get('summary') or ''),
        'orphan_trait': len(orphan_trait),
        'orphan_feat': len(orphan_feat),
        'rank_mismatch': len(rank_mismatch),
        'regex': len(hits),
        'structured': len(structured),
        'uncovered': uncovered,
        'orphans': len(orphan_trait) + len(orphan_feat),
    }


def dump(path, data):
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    all_data = []
    for pid, page in PIAN:
        blocks = get_blocks(page)
        data = build_pian(page, blocks)
        assert data['id'] == pid
        all_data.append((data, blocks, page))
    blocks = get_blocks('總綱')
    data = build_zonggang()
    all_data.append((data, blocks, '總綱'))

    bad = 0
    for data, blocks, page in all_data:
        path = os.path.join(OUT_DIR, data['id'] + '.json')
        dump(path, data)
        a = audit(data, blocks)
        ok = (a['orphan_trait'] == 0 and a['orphan_feat'] == 0 and a['rank_mismatch'] == 0
              and a['regex'] == 0 and not a['uncovered'])
        if not ok:
            bad += 1
        print('%-24s blocks=%-3d levels=%-2d features=%-3d attach=%d prose=%d summary=%-3d structured=%-3d uncovered=%d orphan=%d regex=%d %s' % (
            data['id'], a['blocks'], a['levels'], a['features'], a['attachments'], a['prose'],
            a['summary_len'], a['structured'], len(a['uncovered']), a['orphans'], a['regex'],
            'OK' if ok else 'FAIL'))
        for x in a['uncovered']:
            print('    UNCOVERED p%d: %s' % x)
        for k in ('orphan_trait', 'orphan_feat', 'rank_mismatch'):
            if a[k]:
                print('   ', k, a[k])
    print('files', len(all_data), 'bad', bad)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
