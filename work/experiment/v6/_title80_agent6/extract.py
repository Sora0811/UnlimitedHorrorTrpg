#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extract item blocks (name + 價格) from dumped source pages."""
import sys, re, io, json

DIR = r'D:\Codex\UHTRPG rulebook\work\experiment\v6\_title80_agent6'

LABELS = ['價格','動作','能耗','消耗','射程','範圍','目標','持續','描述','效果','前提',
          '增幅','研發','特殊','加成','被動','升級','塗抹','基礎效用','制符','備註','等級',
          '需求','專業','成分','成份','威力值','關鍵詞','啟動DC','分類','體積','原文','使用',
          '施展','射程','消耗','價格','最低材料','製造時間','製造DC','類別','施法','威力','關鍵字','本質']
LABEL_RE = re.compile(r'^\s*(%s)\s*[：:]\s*(.*)$' % '|'.join(LABELS), re.S)
PRICE_RE = re.compile(r'^\s*價格\s*[：:]\s*(.+)$')
# "D+1000+10XP 不會倒下" / "增員操（ 1 ） D+1000"
TAIL_PRICE_RE = re.compile(r'^(.*?)\s+((?:[DCBAS]{1,2})\+[0-9]+(?:\+[0-9]+XP)?)\s*$')
HEAD_PRICE_RE = re.compile(r'^\s*((?:[DCBAS]{1,2})\+[0-9]+(?:\+[0-9]+XP)?)\s+(.+)$')


def load(name):
    lines = io.open(DIR + '\\' + name + '.txt', encoding='utf-8').read().split('\n')
    blocks = []
    for l in lines[1:]:
        m = re.match(r'\[p(\d+)(?:\+(\d+))?\]\s*(.*)$', l)
        if m:
            blocks.append([int(m.group(1)), m.group(2), m.group(3)])
        elif blocks:
            blocks[-1][2] = blocks[-1][2] + ' ' + l.strip()
    return [(a, b, c) for a, b, c in blocks]


def is_price_line(t):
    return bool(PRICE_RE.match(t)) or bool(TAIL_PRICE_RE.match(t)) or bool(HEAD_PRICE_RE.match(t))


def parse_region(name, start, end=None, head_price=False):
    """Detect items in paragraph range [start,end] (1-based inclusive).

    Returns list of dicts: name, price, start, end, fields (ordered list), raw
    Detection: a paragraph whose following paragraph is a bare price line, or
    whose following paragraph is a field label (e.g. 前提) and the one after is a price line,
    or (head_price=True) a paragraph starting with a price token.
    """
    blocks = load(name)
    sel = [(no, t) for no, sub, t in blocks if start <= no <= (end or 10**9)]
    items = []
    n = len(sel)

    def start_at(k):
        """Return (name, price, field_start) if sel[k] starts an item, else None."""
        if k >= n:
            return None
        no, t = sel[k]
        if LABEL_RE.match(t) or PRICE_RE.match(t):
            return None
        if t.endswith('：') or t.endswith(':') or t.endswith('技能樹'):
            return None
        if k + 1 < n:
            pm = PRICE_RE.match(sel[k + 1][1])
            if pm:
                return (t, pm.group(1).strip(), k + 2)
        if k + 2 < n and LABEL_RE.match(sel[k + 1][1]) and not PRICE_RE.match(sel[k + 1][1]):
            # the name may be followed by several field labels before 價格 (e.g. 威力值/專業/價格)
            for d in range(1, 6):
                if k + d >= n:
                    break
                if not LABEL_RE.match(sel[k + d][1]):
                    break
                pm2 = PRICE_RE.match(sel[k + d][1])
                if pm2 and not LABEL_RE.match(t):
                    return (t, pm2.group(1).strip(), k + 1)
        if head_price:
            tm = TAIL_PRICE_RE.match(t)
            if tm:
                return (tm.group(1).strip(), tm.group(2).strip(), k + 1)
            hm = HEAD_PRICE_RE.match(t)
            if hm:
                return (hm.group(2).strip(), hm.group(1).strip(), k + 1)
        return None

    i = 0
    while i < n:
        st = start_at(i)
        if st is None:
            i += 1
            continue
        no, _t = sel[i]
        nm, price, j = st
        fields = []
        raw = [(no, _t)]
        k = j
        while k < n:
            kno, kt = sel[k]
            if k > i and start_at(k) is not None:
                break
            if re.match(r'^.*技能樹\s*[：:]?\s*$', kt) or re.match(r'^.*技能樹[：:]\s*$', kt):
                break
            lm = LABEL_RE.match(kt)
            if lm:
                lab, val = lm.group(1), lm.group(2).strip()
                fields.append([lab, val])
            else:
                found = None
                for f in fields:
                    if f[0] == '效果':
                        found = f
                        break
                if found is not None:
                    found[1] = (found[1] + ' ' + kt).strip()
                else:
                    fields.append(['效果', kt])
            raw.append((kno, kt))
            k += 1
        d = {'name': nm, 'price': price, 'start': no, 'end': raw[-1][0],
             'fields': fields, 'raw': raw}
        items.append(d)
        i = k
    return items


def dump_items(name, start, end=None, head_price=False):
    items = parse_region(name, start, end, head_price)
    out = []
    for it in items:
        out.append(f"### {it['name']} | {it['price']} | p{it['start']}–p{it['end']}")
        for lab, val in it['fields']:
            out.append(f"  [{lab}] {val[:120]}")
    return '\n'.join(out)


if __name__ == '__main__':
    name = sys.argv[1]
    start = int(sys.argv[2])
    end = int(sys.argv[3]) if len(sys.argv) > 3 else None
    hp = len(sys.argv) > 4 and sys.argv[4] == '1'
    sys.stdout.reconfigure(encoding='utf-8')
    print(dump_items(name, start, end, hp))
