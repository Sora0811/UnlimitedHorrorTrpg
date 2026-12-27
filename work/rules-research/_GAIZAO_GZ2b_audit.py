# -*- coding: utf-8 -*-
"""GZ2b self-audit：原文覆蓋、trait↔feature orphan、玩家 regex、md-v2 差異。"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
sys.path.insert(0, os.path.join(ROOT, 'work', 'rules-research'))
import rule_digest as R  # noqa: E402
import _GAIZAO_GZ2b_build as G  # noqa: E402

SRC = '資源/改造/科技本質改造/'
MD = os.path.join(ROOT, 'md-v2', '資源', '改造', '科技本質改造')

FILES = [
    '星際陸戰隊', '星際戰甲', '特甲兒童訓練', '逆生命樹程序體：機殼',
    '崩源體 Bugster', '強殖裝甲', '蒼色騎士', '機械戰警',
    '機裝少女改造', '獵戶座計劃斯巴達人體強化手術', '艦娘改造',
]

REGEX = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄')


def norm(s):
    return re.sub(r'\s+', ' ', s or '').strip()


def strings(d):
    out = []

    def add(x):
        if isinstance(x, str) and x.strip():
            out.append(x)

    for f in ('name', 'summary', 'prerequisite', 'essence'):
        add(d.get(f))
    for s in d.get('sections', []):
        add(s.get('title'))
        k = s.get('kind')
        if k == 'levels':
            for r in s.get('rows', []):
                for f in ('label', 'price', 'pool', 'special', 'text', 'attributes', 'note', 'branch'):
                    add(r.get(f))
                for t in r.get('trees', []):
                    add(t)
                for t in r.get('traits', []):
                    add(t.get('name'))
                    add(t.get('rank'))
        elif k == 'features':
            for it in s.get('items', []):
                for f in ('name', 'text', 'rank', 'level', 'tree', 'branch'):
                    add(it.get(f))
        elif k == 'skills':
            for it in s.get('items', []):
                for f in ('name', 'price', 'action', 'cost', 'range', 'area', 'target',
                          'duration', 'text', 'effect', 'note', 'prerequisite', 'branch', 'level'):
                    add(it.get(f))
        elif k == 'attachments':
            for it in s.get('items', []):
                for f in ('name', 'relation', 'text'):
                    add(it.get(f))
        elif k == 'prose':
            add(s.get('text'))
    return out


def md_text(name):
    path = os.path.join(MD, name + '.md')
    if not os.path.exists(path):
        return ''
    lines = []
    for ln in io.open(path, encoding='utf-8').read().splitlines():
        if ln.startswith('> 來源'):
            continue
        ln = re.sub(r'^#{1,6}\s*', '', ln)
        lines.append(ln)
    return norm('\n'.join(lines))


def audit(name):
    d = json.load(io.open(os.path.join(ROOT, 'data', 'gaizao', 'gaizao_' + name + '.json'),
                          encoding='utf-8'))
    raw = [t for _, _, t in R.parse_blocks(SRC + name)]
    blocks = [G.clean(t) for t in raw]
    T = norm('\n'.join(strings(d)))
    texts = strings(d)

    # --- trait ↔ feature ---
    traits = {}
    for s in d['sections']:
        if s['kind'] == 'levels':
            for r in s['rows']:
                for t in r['traits']:
                    traits[(r.get('branch') or '', r['level'], t['name'])] = t['rank']
    feats = []
    for s in d['sections']:
        if s['kind'] == 'features':
            feats.extend(s['items'])
    fmap = {(f.get('branch') or '', f['level'], f['name']): f for f in feats}
    orphan_traits = []
    rank_mismatch = []
    for key, rk in traits.items():
        if key not in fmap:
            orphan_traits.append(key)
        elif (fmap[key].get('rank') or '') != rk:
            rank_mismatch.append((key, rk, fmap[key].get('rank')))
    orphan_feats = [k for k in fmap if k not in traits and not fmap[k].get('tree')]

    # --- regex ---
    rx_hits = REGEX.findall(T)

    # --- coverage ---
    uncovered = []
    structural = []
    for i, rawb in enumerate(raw, 1):
        full = norm(G.clean(rawb))
        if full and full in T:
            continue
        segs = G.segs(rawb)
        vals = [norm(v) for _, v in segs if norm(v)]
        missing = [v for v in vals if len(v.rstrip('。')) > 1 and v not in T and v.rstrip('。') not in T]
        if not missing:
            # 只是欄位標籤行（或值為「無」等單字）→ 結構欄承載
            structural.append(i)
        elif all(v.rstrip('。') in ('無', '有') for v in missing) and segs:
            structural.append(i)
        else:
            uncovered.append((i, missing[:2]))

    # --- md-v2 差異 ---
    M = re.sub(r'\s+', '', md_text(name))

    def mhas(s):
        return re.sub(r'\s+', '', s) in M

    md_miss = []
    for i, rawb in enumerate(raw, 1):
        full = G.clean(rawb)
        if full and mhas(full):
            continue
        m = re.match(r'^([^：]{1,20})[：:]\s*(.+)$', full)
        if m and mhas(m.group(2)):
            continue  # md-v2 把「特性名：」改成小標
        alt = re.sub(r'^(描述|特性|特殊|價格|本質|前提|屬性|能量池|技能樹|動作|能耗|射程|目標|範圍|持續|效果|前置)：\s*', '', full)
        if alt and mhas(alt):
            continue
        vals = [v for l, v in G.segs(rawb) if v.strip() and len(v.strip()) > 1]
        if vals and all(mhas(v) for v in vals):
            continue
        md_miss.append(i)

    return {
        'name': name,
        'blocks': len(raw),
        'T': T,
        'orphan_traits': orphan_traits,
        'rank_mismatch': rank_mismatch,
        'orphan_feats': orphan_feats,
        'rx': rx_hits,
        'uncovered': uncovered,
        'structural': structural,
        'md_miss': md_miss,
        'stats': {k: sum(1 for s in d['sections'] if s['kind'] == k) for k in
                  ('levels', 'features', 'skills', 'attachments', 'prose')},
        'nlevels': sum(len(s.get('rows', [])) for s in d['sections'] if s['kind'] == 'levels'),
        'nfeat': sum(len(s.get('items', [])) for s in d['sections'] if s['kind'] == 'features'),
        'nskill': sum(len(s.get('items', [])) for s in d['sections'] if s['kind'] == 'skills'),
        'natt': sum(len(s.get('items', [])) for s in d['sections'] if s['kind'] == 'attachments'),
        'nprose': sum(1 for s in d['sections'] if s['kind'] == 'prose'),
        'summary_len': len(d.get('summary') or ''),
        'nstrings': len(texts),
    }


def reverse_check(name):
    """玩家文字 → 原文子串（去空白比較）；回傳不在原文內的段落清單。"""
    d = json.load(io.open(os.path.join(ROOT, 'data', 'gaizao', 'gaizao_' + name + '.json'),
                          encoding='utf-8'))
    raw = [t for _, _, t in R.parse_blocks(SRC + name)]
    sn = re.sub(r'\s+', '', '\n'.join(G.clean(t) for t in raw))
    bad = []
    for s in strings(d):
        for para in s.split('\n'):
            para = para.strip()
            if not para or para == '無':
                continue  # 「無」是 rank/空的 schema 標記，非原文詞句
            if re.sub(r'\s+', '', para) not in sn:
                bad.append(para)
    return bad


def main():
    out = io.open(os.path.join(ROOT, 'work', 'rules-research', '_GAIZAO_GZ2b_audit.txt'),
                  'w', encoding='utf-8', newline='\n')
    for name in FILES:
        a = audit(name)
        bad = reverse_check(name)
        a['reverse_bad'] = bad
        line = ('%s | blocks=%d levels=%d features=%d skills=%d attachments=%d prose=%d summary=%d | '
                'orphanT=%d rankMismatch=%d orphanF=%d regex=%d uncovered=%d structural=%d mdMiss=%d' % (
                    a['name'], a['blocks'], a['nlevels'], a['nfeat'], a['nskill'], a['natt'],
                    a['nprose'], a['summary_len'], len(a['orphan_traits']), len(a['rank_mismatch']),
                    len(a['orphan_feats']), len(a['rx']), len(a['uncovered']), len(a['structural']),
                    len(a['md_miss'])))
        print(line)
        out.write(line + '\n')
        if a['orphan_traits']:
            print('  orphan traits:', a['orphan_traits'])
        if a['rank_mismatch']:
            print('  rank mismatch:', a['rank_mismatch'])
        if a['orphan_feats']:
            print('  orphan features:', a['orphan_feats'])
        if a['rx']:
            print('  regex hits:', a['rx'][:10])
        if a['uncovered']:
            print('  uncovered:', a['uncovered'][:20])
            out.write('  uncovered: %r\n' % (a['uncovered'],))
        if a['structural']:
            out.write('  structural(block numbers): %r\n' % (a['structural'],))
        if a['md_miss']:
            out.write('  md_miss(block numbers): %r\n' % (a['md_miss'],))
        if bad:
            print('  reverse-bad(%d):' % len(bad), bad[:8])
            out.write('  reverse_bad(%d): %r\n' % (len(bad), bad))
    out.close()


if __name__ == '__main__':
    main()
