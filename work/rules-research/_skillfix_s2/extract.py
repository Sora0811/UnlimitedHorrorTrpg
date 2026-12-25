# -*- coding: utf-8 -*-
"""S2：把 5 個稱號 JSON 的技能內文由原文本體補回（uhtrpg-resource/1）。

用法：
  python work/rules-research/_skillfix_s2/extract.py            # dry run
  python work/rules-research/_skillfix_s2/extract.py --write    # 寫回 JSON
"""
import io
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R  # noqa: E402

NAMES = ['武僧路線', '戰場廚師', '京都神鳴流', '心靈塑師', '次元支配者']

# 欄位標籤（僅這些行首標籤視爲欄位，其餘段落視爲上一欄位的續文）
FIELD_LABELS = [
    '價格', '動作', '能耗', '消耗', '射程', '目標', '範圍', '持續',
    '描述', '效果', '增幅', '前提', '先決', '進化', '專業', '威力值',
    '成分', '成份', '關鍵字', '原材料', '體積', '烹飪時間', '食用動作',
    '食用效果', '特殊', '備註', '啟動DC', '詠唱文', '類型', '升級',
    '射程', '要求', '代價', '動作類型', '動作', '施展時間', '失效',
]
LABELS = sorted(set(FIELD_LABELS), key=len, reverse=True)
LABEL_RE = re.compile(r'^\s*(%s)\s*[:：]\s*(.*)$' % '|'.join(map(re.escape, LABELS)), re.S)

# 直接對應 JSON 欄位的標籤
SIMPLE_MAP = {
    '動作': 'action',
    '能耗': 'cost',
    '消耗': 'cost',
    '射程': 'range',
    '範圍': 'area',
    '目標': 'target',
    '持續': 'duration',
    '描述': 'text',
    '效果': 'effect',
    '食用動作': 'action',
    '食用效果': 'effect',
}
# 收入 effect（增幅／進化；「――二之太刀」另以「――」開頭判斷）
EFFECT_LABELS = {'增幅', '進化'}
# 收入 note，保留「欄位：值」格式
NOTE_LABELS = {
    '前提', '先決', '專業', '威力值', '成分', '成份', '關鍵字',
    '原材料', '體積', '烹飪時間', '特殊', '備註', '啟動DC', '詠唱文',
    '類型', '升級', '要求', '代價', '動作類型', '施展時間', '失效',
}
SECTIONS = {'action', 'cost', 'range', 'area', 'target', 'duration', 'text', 'effect'}

LEVEL_HEAD_RE = re.compile(
    r'^\s*(?:[DCSBA]{1,2}\s*級'
    r'|.*技能樹\s*[:：]?\s*$'
    r'|.*技能樹\s*[:：].*'
    r'|《[^》]+》\s*$)'
)


def name_regex(name):
    """名字 → 忽略空白（可容許全/半角空白）的 regex。"""
    chars = []
    for ch in name:
        if ch.isspace():
            continue
        if ch == '/':
            chars.append(r'[/／]')
        elif ch == '／':
            chars.append(r'[/／]')
        elif ch == '・':
            chars.append(r'[・·.]')
        else:
            chars.append(re.escape(ch))
    return r'\s*'.join(chars)


def heading_match(text, name):
    """回傳 inline 內容（無 inline 時爲 None）或 None（不是標題）。"""
    m = re.match(r'^\s*' + name_regex(name) + r'\s*(?:[:：]\s*(.*))?$',
                 text, flags=re.S)
    if not m:
        return None
    return m.group(1) if m.group(1) is not None else ''


def parse_segments(blocks, items):
    """依 JSON 的 skill 順序，在 blocks 中定位每個 skill 的範圍。

    回傳 [(item, [(idx, text), ...], inline_text)]；找不到的 item 為 None。
    """
    found = []
    pos = 0
    for it in items:
        hit = None
        for k in range(pos, len(blocks)):
            inline = heading_match(blocks[k][2], it['name'])
            if inline is not None:
                hit = (k, inline)
                break
        if hit is None:
            found.append(None)
            continue
        k, inline = hit
        rest = []
        if inline.strip():
            rest.append(('__inline__', inline.strip()))
        j = k + 1
        while j < len(blocks):
            t = blocks[j][2]
            if heading_match(t, it['name']) is not None:
                break
            if LEVEL_HEAD_RE.match(t):
                break
            # 下一個 skill 的標題（即使順序有跳，也要停）
            if any(heading_match(t, other['name']) is not None
                   for other in items if other is not it):
                break
            rest.append((blocks[j][0], t))
            j += 1
        found.append((it, rest))
        pos = k + 1
    return found


def split_label(text):
    m = LABEL_RE.match(text)
    if not m:
        return None, None
    return m.group(1), m.group(2).strip()


def blank_record():
    return {'action': [], 'cost': [], 'range': [], 'area': [], 'target': [],
            'duration': [], 'text': [], 'effect': [], 'note': []}


def extract_one(item, rest):
    """解析一個 skill 的段落，回傳 (fields dict, debug list)。"""
    rec = blank_record()
    current = None          # 目前欄位（for unlabelled continuation）
    debug = []
    for idx, raw in rest:
        text = raw.strip()
        if not text:
            continue
        # 京都神鳴流的「――二之太刀：…」沒有一般標籤，視爲效果
        if text.startswith('――'):
            rec['effect'].append(text)
            current = 'effect'
            debug.append((idx, 'effect(――)', text[:30]))
            continue
        label, val = split_label(text)
        if label is not None:
            if label == '價格':
                debug.append((idx, 'skip-price', text[:30]))
                continue
            if label in SIMPLE_MAP:
                fld = SIMPLE_MAP[label]
                if fld in ('text', 'effect'):
                    rec[fld].append(val)
                    current = fld
                    debug.append((idx, fld, text[:30]))
                else:
                    rec[fld].append(val)   # 單值欄位：保留所有，最後以／串接
                    # 單值欄位（動作/能耗/射程…）不吃無標籤續文，
                    # 續文只接到最近一個 text/effect。
                    debug.append((idx, fld, text[:30]))
                continue
            if label in EFFECT_LABELS:
                rec['effect'].append(text)   # 保留「增幅：」「進化：」標籤
                current = 'effect'
                debug.append((idx, 'effect(%s)' % label, text[:30]))
                continue
            if label in NOTE_LABELS:
                rec['note'].append('%s：%s' % (label, val))
                debug.append((idx, 'note(%s)' % label, text[:30]))
                continue
            # 未知標籤：慎重起見收 note
            rec['note'].append(text)
            debug.append((idx, 'note(?)', text[:30]))
            continue
        # 無標籤段落：接到上一個欄位；還沒出現欄位就接到 text
        fld = current or 'text'
        rec[fld].append(text)
        current = fld
        debug.append((idx, 'cont->%s' % fld, text[:30]))
    return rec, debug


def join_paras(parts):
    parts = [p for p in parts if p is not None and str(p).strip()]
    return '\n\n'.join(parts) if parts else None


def join_single(parts):
    parts = [p for p in parts if p is not None and str(p).strip()]
    if not parts:
        return None
    # 同一欄位重覆出現時以「／」串接，避免靜默丟失
    return '／'.join(parts)


def build_note(parts):
    parts = [p for p in parts if p and str(p).strip()]
    return '；'.join(parts) if parts else None


def main():
    write = '--write' in sys.argv
    report = []
    for title in NAMES:
        path = os.path.join(ROOT, 'data', 'title', 'title_%s.json' % title)
        d = json.load(io.open(path, encoding='utf-8'))
        blocks = R.parse_blocks(d['source'])
        skills_secs = [s for s in d['sections'] if s.get('kind') == 'skills']
        items = [it for s in skills_secs for it in s['items']]
        segs = parse_segments(blocks, items)
        print('=' * 30, title, 'items=', len(items))
        missing = []
        changed = 0
        for seg in segs:
            if seg is None:
                continue
            it, rest = seg
            rec, debug = extract_one(it, rest)
            before = {k: it.get(k) for k in ('action', 'cost', 'range', 'area',
                                             'target', 'duration', 'text',
                                             'effect', 'note')}
            new = {
                'action': join_single(rec['action']),
                'cost': join_single(rec['cost']),
                'range': join_single(rec['range']),
                'area': join_single(rec['area']),
                'target': join_single(rec['target']),
                'duration': join_single(rec['duration']),
                'text': join_paras(rec['text']),
                'effect': join_paras(rec['effect']),
                'note': build_note(rec['note']),
            }
            # 沒有抽到任何東西 → 保持原值
            if not any(new[k] for k in SECTIONS) and new['note'] is None:
                missing.append(it['name'])
                continue
            # note 若新值 None 而舊值有（罕見）→ 保留舊值
            if new['note'] is None and before['note']:
                new['note'] = before['note']
            if new == before:
                print('  [same]', it['name'], 'blocks=', len(rest))
                continue
            changed += 1
            print('  [fix ]', it['name'], 'blocks=', len(rest),
                  '| action=%r cost=%r range=%r area=%r target=%r dur=%r' % (
                      new['action'], new['cost'], new['range'], new['area'],
                      new['target'], new['duration']))
            print('          text=', repr(new['text'])[:160])
            print('          effect=', repr(new['effect'])[:160])
            print('          note=', repr(new['note'])[:160])
            if write:
                for k, v in new.items():
                    it[k] = v
        if write:
            out = json.dumps(d, ensure_ascii=False, indent=2)
            io.open(path, 'w', encoding='utf-8', newline='\n').write(out)
            print('  WRITTEN', path)
        report.append((title, len(items), changed, missing))

    print('\n==== SUMMARY ====')
    for title, n, changed, missing in report:
        print('%-8s items=%2d changed=%2d missing=%d %s' % (
            title, n, changed, len(missing), missing))


if __name__ == '__main__':
    main()
