# -*- coding: utf-8 -*-
"""改造 pilot 自查：schema、trait↔feature orphan、rank、原文覆蓋、玩家 regex。"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R  # noqa: E402

PLAYER_REGEX = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄')


def strings(obj, path=''):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from strings(v, path + '/' + str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from strings(v, path + '/' + str(i))


def norm(s):
    return re.sub(r'\s+', '', s)


def parse_traits(traits_line):
    out = []
    for raw in traits_line.split('，'):
        raw = raw.strip()
        m = re.match(r'^(.+?)\s*（([^（）]+)）$', raw)
        if m:
            out.append((m.group(1).strip(), m.group(2)))
        else:
            out.append((raw, '無'))
    return out


# 已於報告說明的原文行：不死人第二行「屬性：無」（屬性欄僅容一值，取 11 點屬性行）
DOCUMENTED_EXCEPTIONS = {('不死人', 4): '屬性：無'}


def check(name):
    path = os.path.join(ROOT, 'data', 'gaizao', 'gaizao_' + name + '.json')
    d = json.load(io.open(path, encoding='utf-8'))
    out = []
    out.append('== ' + name + ' ==')
    secs = d['sections']
    levels = [s for s in secs if s['kind'] == 'levels']
    features = [s for s in secs if s['kind'] == 'features']
    out.append('sections: ' + ', '.join(s['kind'] for s in secs))
    nrows = sum(len(s['rows']) for s in levels)
    ntrait = sum(len(r['traits']) for s in levels for r in s['rows'])
    nitems = sum(len(s['items']) for s in features)
    out.append(f'levels rows={nrows}, traits={ntrait}, features={nitems}')

    # trait <-> feature 雙向 orphan、rank 一致
    feats = {}
    for s in features:
        for it in s['items']:
            feats[(it['level'], it['name'])] = it
    tr = set()
    for s in levels:
        for r in s['rows']:
            for t in r['traits']:
                key = (r['level'], t['name'])
                tr.add(key)
                if key not in feats:
                    out.append('ORPHAN trait: ' + repr(key))
                elif feats[key]['rank'] != t['rank']:
                    out.append('RANK MISMATCH: %r trait=%s feature=%s' % (key, t['rank'], feats[key]['rank']))
    orphan_feat = [k for k in feats if k not in tr]
    out.append('trait->feature orphan: %d; feature->trait orphan: %d' % (
        sum(1 for k in tr if k not in feats), len(orphan_feat)))
    if orphan_feat:
        out.append('  orphan features: ' + repr(orphan_feat))

    # 玩家 regex（全部字串；ref 若出現則排除）
    hits = []
    for p, s in strings(d):
        if p.endswith('/ref'):
            continue
        m = PLAYER_REGEX.search(s)
        if m:
            hits.append((p, m.group(0), s[:50]))
    out.append('player regex hits: %d' % len(hits))
    for h in hits[:10]:
        out.append('  ' + repr(h))

    # 原文覆蓋：每個 block 去掉欄位／特性名前綴後，全文須出現在玩家字串（正規化空白）
    blocks = [b[2] for b in R.parse_blocks('資源/改造/特異本質改造/' + name)]
    hay = norm('\n'.join(s for p, s in strings(d) if not p.endswith('/ref')))
    missing = []
    trait_lines_ok = 0
    exceptions = 0
    for i, b in enumerate(blocks):
        if (name, i) in DOCUMENTED_EXCEPTIONS:
            exceptions += 1
            continue
        if b.startswith('特性：'):
            parsed = parse_traits(b.split('：', 1)[1])
            rows_ok = False
            for s in levels:
                for r in s['rows']:
                    if [(t['name'], t['rank']) for t in r['traits']] == parsed:
                        rows_ok = True
            if rows_ok:
                trait_lines_ok += 1
            else:
                missing.append((i + 1, b))
            continue
        body = b
        if re.match(r'^(本質|屬性|價格|能量池|技能樹|特殊|描述)：', b):
            body = b.split('：', 1)[1]
        elif re.match(r'^([^：]{1,20})：', b):
            body = b.split('：', 1)[1]
        if norm(body) not in hay:
            missing.append((i + 1, b))
    out.append('blocks=%d; unaccounted=%d; trait lines parsed=%d; documented exceptions=%d'
               % (len(blocks), len(missing), trait_lines_ok, exceptions))
    for m in missing:
        out.append('  MISSING block %d: %s' % (m[0], m[1][:120]))
    return out


def main():
    lines = []
    for name in ('不死人', '克圖格亞'):
        lines += check(name)
    txt = '\n'.join(lines) + '\n'
    with io.open(os.path.join(ROOT, 'work', 'rules-research', '_GAIZAO_PILOT_A_verify.txt'), 'w', encoding='utf-8') as f:
        f.write(txt)
    print('verify written')


if __name__ == '__main__':
    main()
