# -*- coding: utf-8 -*-
"""X1 血統收尾驗證：欄位、orphan/rank、玩家 regex、原文覆蓋/子串。

用法：
  python work/rules-research/_XUEZAO_X1_verify.py            # 摘要到 stdout(utf-8 檔)
  python work/rules-research/_XUEZAO_X1_verify.py --blocks   # 另存原文 blocks 供人工核對
輸出：work/rules-research/_xuezao_x1_verify.json、_x1_blocks.txt
"""
from __future__ import annotations

import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R  # noqa: E402

SRC = '資源/血統/'
OUT = os.path.join(ROOT, 'work', 'rules-research', '_xuezao_x1_verify.json')
BLOCKS_OUT = os.path.join(ROOT, 'work', 'rules-research', '_x1_blocks.txt')

NAMES = [
    '二觭人變化', '亞維', '使徒系列', '光影血脈——帝皇俠', '厄蘭', '原力敏感者',
    '古代安其爾人血統', '夜魔俠', '大熊貓', '天賦英豪', '岩石巨人', '巨魔血統',
    '惡作劇的三妖精', '惡靈騎士', '斯克萊亞變化', '死神', '火霧戰士', '綠巨人',
    '蜘蛛俠', '超人', '門之守護者血脈', '隱形人', '鳶女變化',
]
REL = {n: '一次性血統/' + n for n in NAMES}

PLAYER_RE = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄')

LABELS = ['本質', '前提', '價格', '屬性', '特性', '特殊', '技能樹', '能量池', '描述',
          '總描述', '來源', '說明', '分類', '效果', '增幅', '動作', '能耗', '射程',
          '目標', '範圍', '持續', '意志DC', '使用時間', '價格', '血統']

# 原始「特性：」行解析（與 writer 的 parse_traits 同一規則，獨立重驗）
def parse_traits(raw):
    raw = re.sub(r'^\s*(?:特性|能量池)\s*[：:]\s*', '', raw.strip()).strip()
    if not raw:
        return []
    if re.search(r'[，,、；;]', raw):
        parts = re.split(r'[，,、；;]\s*', raw)
    else:
        parts = re.split(r'\s+', raw)
    out = []
    for part in parts:
        part = re.sub(r'[。；;，,、.]+$', '', part.strip()).strip()
        if not part:
            continue
        m = re.match(r'^(.+?)\s*[（(]([^（）()]+)[）)]$', part)
        if m:
            out.append((m.group(1).strip(), m.group(2).strip()))
        else:
            out.append((part, '無'))
    return out



def norm(t):
    return re.sub(r'\s+', '', t or '')


def strip_label(s):
    for lab in LABELS:
        m = re.match(r'^\s*' + re.escape(lab) + r'\s*[：:]\s*', s)
        if m:
            return s[m.end():]
    return s


def player_strings(d):
    """回傳 [(path, string)]，不含結構性標題/代碼/來源。"""
    out = []

    def add(path, v):
        if isinstance(v, str) and v:
            out.append((path, v))

    add('name', d.get('name'))
    add('essence', d.get('essence'))
    add('prerequisite', d.get('prerequisite'))
    add('oncePrice', d.get('oncePrice'))
    add('summary', d.get('summary'))
    for si, sec in enumerate(d.get('sections', [])):
        kind = sec.get('kind')
        add(f'sections[{si}].title', sec.get('title'))
        if kind == 'levels':
            for ri, r in enumerate(sec.get('rows', [])):
                p = f'sections[{si}].rows[{ri}]'
                for k in ('label', 'price', 'pool', 'attributes', 'special', 'text', 'branch'):
                    add(f'{p}.{k}', r.get(k))
                for k in ('trees',):
                    for i, v in enumerate(r.get(k) or []):
                        add(f'{p}.{k}[{i}]', v)
                for i, t in enumerate(r.get('traits') or []):
                    add(f'{p}.traits[{i}].name', t.get('name'))
        elif kind == 'features':
            for ii, it in enumerate(sec.get('items', [])):
                p = f'sections[{si}].items[{ii}]'
                for k in ('name', 'text', 'branch', 'tree'):
                    add(f'{p}.{k}', it.get(k))
        elif kind == 'skills':
            for ii, it in enumerate(sec.get('items', [])):
                p = f'sections[{si}].items[{ii}]'
                for k in ('name', 'price', 'branch', 'prerequisite', 'action', 'cost', 'dc',
                          'range', 'area', 'target', 'duration', 'text', 'effect', 'note'):
                    add(f'{p}.{k}', it.get(k))
        elif kind == 'attachments':
            for ii, it in enumerate(sec.get('items', [])):
                p = f'sections[{si}].items[{ii}]'
                for k in ('name', 'relation', 'text'):
                    add(f'{p}.{k}', it.get(k))
        elif kind == 'prose':
            add(f'sections[{si}].text', sec.get('text'))
        else:
            for k, v in sec.items():
                if isinstance(v, str):
                    add(f'sections[{si}].{k}', v)
    return out


SCHEMA_TITLES = {'主體等級', '特性詳述', '一次性', '一次性血統', '技能詳述', '技能樹', '總綱'}


def audit(name):
    rel = REL[name]
    path = os.path.join(ROOT, 'data', 'bloodline', 'bloodline_' + name + '.json')
    d = json.load(open(path, encoding='utf-8'))
    raw_blocks = R.parse_blocks(SRC + rel)
    blocks = [re.sub(r'[ \t\u3000]*[\r\n]+[ \t\u3000]*', ' ', t).strip()
              for _, _, t in raw_blocks]
    all_norm = norm('\n'.join(blocks))
    strings = player_strings(d)
    issues = {'fields': [], 'regex': [], 'orphan': [], 'extra_features': [],
              'outside': [], 'uncovered': [], 'top': [], 'traits_diff': []}

    # 頂層欄位
    for k in ('schema', 'id', 'type', 'name', 'source', 'essence', 'prerequisite',
              'oncePrice', 'summary', 'sections', 'notes'):
        if k not in d:
            issues['top'].append('missing top-level ' + k)
    if d.get('schema') != 'uhtrpg-resource/1':
        issues['top'].append('schema ' + str(d.get('schema')))
    if d.get('type') != '血統':
        issues['top'].append('type ' + str(d.get('type')))
    if d.get('id') != 'bloodline_' + name:
        issues['top'].append('id ' + str(d.get('id')))
    if d.get('source') != SRC + rel:
        issues['top'].append('source ' + str(d.get('source')))
    if d.get('notes') != []:
        issues['top'].append('notes non-empty')
    if not isinstance(d.get('summary'), str):
        issues['top'].append('summary not str')

    # 玩家 regex（排除 notes/schema/source/id/type/kind/level/rank）
    for p, s in strings:
        if p.endswith('.title') and s in SCHEMA_TITLES:
            continue
        for m in PLAYER_RE.finditer(s):
            issues['regex'].append((p, m.group(0), s[max(0, m.start() - 15):m.end() + 15]))
    for k in ('essence', 'prerequisite', 'oncePrice', 'summary', 'name'):
        v = d.get(k)
        if isinstance(v, str):
            for m in PLAYER_RE.finditer(v):
                issues['regex'].append((k, m.group(0), v))

    # levels 欄位
    levels = [s for s in d.get('sections', []) if s.get('kind') == 'levels']
    if len(levels) != 1:
        issues['top'].append('levels sections = %d' % len(levels))
    for sec in levels:
        for ri, r in enumerate(sec.get('rows', [])):
            p = f'levels.rows[{ri}]'
            if not r.get('level'):
                issues['fields'].append(p + ' missing level')
            if not isinstance(r.get('label'), str) or not r.get('label'):
                issues['fields'].append(p + ' missing label')
            if 'price' not in r:
                issues['fields'].append(p + ' missing price key')
            if 'pool' not in r:
                issues['fields'].append(p + ' missing pool key')
            if not isinstance(r.get('trees'), list):
                issues['fields'].append(p + ' trees not list')
            if not isinstance(r.get('traits'), list):
                issues['fields'].append(p + ' traits not list')
            if 'special' not in r:
                issues['fields'].append(p + ' missing special key')
            if r.get('text') is not None and not isinstance(r.get('text'), str):
                issues['fields'].append(p + ' text not str/null')
            for t in r.get('traits') or []:
                if not t.get('name') or not t.get('rank'):
                    issues['fields'].append(p + ' trait missing name/rank ' + repr(t))
            if r.get('level') == '一次性' and r.get('price') is None:
                issues['fields'].append(p + ' one-time row price null')

    # features 欄位與 orphan
    feats = [(si, ii, it) for si, s in enumerate(d.get('sections', []))
             if s.get('kind') == 'features' for ii, it in enumerate(s.get('items', []))]
    for si, ii, it in feats:
        p = f'features[{ii}] {it.get("name")}'
        for k in ('name', 'level', 'rank', 'text'):
            if not isinstance(it.get(k), str) or not it.get(k).strip():
                issues['fields'].append(p + ' missing/empty ' + k)
        if 'text' in it and it['text'] is not None and not it['text'].strip():
            issues['fields'].append(p + ' empty text')
    fmap = {}
    for si, ii, f in feats:
        fmap[(f.get('branch'), f.get('level'), f.get('name'))] = f
    used = set()
    for sec in levels:
        for r in sec.get('rows', []):
            for t in r.get('traits') or []:
                f = fmap.get((r.get('branch'), r.get('level'), t['name']))
                if f is None:
                    f = fmap.get((None, r.get('level'), t['name']))
                if f is None:
                    issues['orphan'].append(('trait->feature', r.get('branch'), r.get('level'),
                                             t['name'], t.get('rank')))
                else:
                    used.add(id(f))
                    if f.get('rank') != t.get('rank'):
                        issues['orphan'].append(('rank', r.get('branch'), r.get('level'),
                                                 t['name'], t.get('rank'), f.get('rank')))
    for si, ii, f in feats:
        if id(f) not in used:
            issues['extra_features'].append((f.get('branch'), f.get('level'), f.get('name'),
                                             f.get('rank')))
    # 同 branch/level/name 的重複 feature
    seen = {}
    for si, ii, f in feats:
        key = (f.get('branch'), f.get('level'), f.get('name'))
        if key in seen:
            issues['fields'].append('duplicate feature ' + repr(key))
        seen[key] = 1

    # skills / attachments 欄位
    for si, s in enumerate(d.get('sections', [])):
        if s.get('kind') == 'skills':
            for ii, it in enumerate(s.get('items', [])):
                p = f'skills[{ii}] {it.get("name")}'
                if not isinstance(it.get('name'), str) or not it.get('name').strip():
                    issues['fields'].append(p + ' missing name')
                for k in ('text', 'effect'):
                    v = it.get(k)
                    if v is not None and not isinstance(v, str):
                        issues['fields'].append(p + ' ' + k + ' not str')
                if not (it.get('text') or '').strip() and not (it.get('effect') or '').strip():
                    issues['fields'].append(p + ' no text/effect')
        elif s.get('kind') == 'attachments':
            for ii, it in enumerate(s.get('items', [])):
                p = f'attachments[{ii}] {it.get("name")}'
                for k in ('name', 'relation', 'text'):
                    if not isinstance(it.get(k), str) or not it.get(k).strip():
                        issues['fields'].append(p + ' missing/empty ' + k)
        elif s.get('kind') == 'prose':
            if not isinstance(s.get('title'), str) or not s.get('title'):
                issues['fields'].append(f'sections[{si}] prose missing title')
            if not isinstance(s.get('text'), str) or not s.get('text').strip():
                issues['fields'].append(f'sections[{si}] prose empty text')

    # 玩家文字子串：每個換行拆分片段(去掉結構性 title)必須在原文
    for p, s in strings:
        if p.endswith('.title') and s in SCHEMA_TITLES:
            continue
        for piece in s.split('\n\n'):
            piece = piece.strip()
            if not piece:
                continue
            n = norm(piece)
            if n and n not in all_norm:
                issues['outside'].append((p, piece[:120]))

    # 原文特性行 vs JSON traits（防 writer 改名）
    orig_traits = set()
    trait_blocks = []
    for i, b in enumerate(blocks, 1):
        # 門之守護者原文把特性清單誤標成「能量池：」；此處依「含（…特性）」辨識特性行
        is_trait_line = bool(re.match(r'^\s*特性\s*[：:]', b)) or bool(
            re.match(r'^\s*能量池\s*[：:]', b) and re.search(r'[（(][^（）()]*特性[^（）()]*[）)]', b))
        if is_trait_line:
            ts = parse_traits(b)
            trait_blocks.append((i, ts))
            orig_traits.update(ts)
    json_traits = set()
    for sec in levels:
        for r in sec.get('rows', []):
            for t in r.get('traits') or []:
                json_traits.add((t.get('name'), t.get('rank')))
    for t in sorted(json_traits - orig_traits):
        issues['traits_diff'].append(('json_not_in_original_trait_line', t))
    for t in sorted(orig_traits - json_traits):
        issues['traits_diff'].append(('original_not_in_json', t))

    # 原文每段是否有玩家文字對應（先原文，再嘗試去欄位前綴/特性行拆解）
    joined = norm('\n'.join(s for _, s in strings))
    ranks = [t.get('rank', '') for sec in levels for r in sec.get('rows', [])
             for t in r.get('traits') or []]
    joined_cov = joined + norm('\n'.join(ranks))
    for i, b in enumerate(blocks, 1):
        nb = norm(b)
        if nb and nb in joined:
            continue
        sb = norm(strip_label(b))
        if sb and sb in joined_cov:
            continue
        # 通用欄位前綴（特性名/技能名）：最多 30 字，不含句讀
        m = re.match(r'^\s*([^：:，。；、\s][^：:，。；、]{0,29})\s*[：:]\s*', b)
        if m:
            rest = norm(b[m.end():])
            if rest and rest in joined_cov:
                continue
        # 特性行（含門之守護者誤標的能量池行）：拆成 name/rank 後分別在玩家文字中
        if re.match(r'^\s*特性\s*[：:]', b) or (
                re.match(r'^\s*能量池\s*[：:]', b)
                and re.search(r'[（(][^（）()]*特性[^（）()]*[）)]', b)):
            ts = parse_traits(b)
            if ts and all(norm(nm) in joined and norm(rk) in joined_cov for nm, rk in ts):
                continue
        issues['uncovered'].append((i, b[:160]))

    counts = {}
    for sec in d.get('sections', []):
        k = sec.get('kind')
        if k == 'levels':
            counts['levels'] = counts.get('levels', 0) + len(sec.get('rows', []))
        elif k in ('features', 'skills', 'attachments'):
            counts[k] = counts.get(k, 0) + len(sec.get('items', []))
        elif k == 'prose':
            counts['prose'] = counts.get('prose', 0) + 1
    return {
        'name': name, 'counts': counts, 'summary_len': len(d.get('summary') or ''),
        'blocks': len(blocks), 'essence': d.get('essence'), 'prerequisite': d.get('prerequisite'),
        'oncePrice': d.get('oncePrice'), 'issues': issues,
    }


def main():
    result = {}
    for n in NAMES:
        result[n] = audit(n)
    with io.open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    if '--blocks' in sys.argv:
        with io.open(BLOCKS_OUT, 'w', encoding='utf-8', newline='\n') as f:
            for n in NAMES:
                f.write('\n########## %s ##########\n' % n)
                bs = R.parse_blocks(SRC + REL[n])
                for (no, off, t) in bs:
                    tt = re.sub(r'[ \t\u3000]*[\r\n]+[ \t\u3000]*', ' ', t).strip()
                    f.write('[%d] %s\n' % (no, tt))
    lines = []
    total_bad = 0
    for n in NAMES:
        r = result[n]
        iss = r['issues']
        bad = sum(len(iss[k]) for k in ('fields', 'regex', 'orphan', 'top', 'traits_diff'))
        total_bad += bad
        lines.append('%-14s L%-2d F%-2d S%-2d A%d P%d blocks=%-3d summary=%-4d '
                     'fields=%d regex=%d orphan=%d outside=%d uncovered=%d extra=%d top=%d '
                     'traitsdiff=%d' % (
                         n, r['counts'].get('levels', 0), r['counts'].get('features', 0),
                         r['counts'].get('skills', 0), r['counts'].get('attachments', 0),
                         r['counts'].get('prose', 0), r['blocks'], r['summary_len'],
                         len(iss['fields']), len(iss['regex']), len(iss['orphan']),
                         len(iss['outside']), len(iss['uncovered']),
                         len(iss['extra_features']), len(iss['top']),
                         len(iss['traits_diff'])))
    lines.append('TOTAL bad=%d' % total_bad)
    txt = '\n'.join(lines) + '\n'
    with io.open(OUT + '.txt', 'w', encoding='utf-8', newline='\n') as f:
        f.write(txt)
    print(txt)


if __name__ == '__main__':
    main()
