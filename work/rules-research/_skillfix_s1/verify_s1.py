# -*- coding: utf-8 -*-
"""S1 自檢：原本 text/effect 全空的技能項已補齊、原文各段皆可追溯、
其他欄位/其他技能未動、text/effect/note 無 QA 註記。"""
import io
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'build'))
sys.path.insert(0, HERE)
import rule_digest as R  # noqa: E402
import build_s1 as B  # noqa: E402

FIELDS = B.FIELDS
QA_MARKS = ('§', '待裁定', '原文疑誤', '原文誤', '疑誤')
LEVEL = re.compile(r'^[DCBAS]{1,2}\s*級')
PRICE = re.compile(r'^[DCBAS]{1,2}\s*[＋+]\s*\d[\d\s]*$')


def norm(s):
    return re.sub(r'\s+', '', s).replace(':', '：')


def line_covered(title, it, new, P, a, b):
    blob = norm(''.join((new.get(k) or '') + '\n' for k in FIELDS))
    nm = re.sub(r'（研發）$', '', it['name'])
    misses = []
    for n in range(a, b + 1):
        for ln in (P.get(n) or '').split('\n'):
            t = ln.strip()
            if not t:
                continue
            nt = norm(t)
            if nt == norm(it['name']) or nt == norm(nm):
                continue
            if nt.startswith('價格') or LEVEL.match(t) or PRICE.match(t):
                continue
            if t in ('核心法術', '技能樹', '反擊咒技能樹'):
                continue
            if nt in blob:
                continue
            m = re.match(r'^([^：:]{1,12}?)\s*[：:]\s*(.*)$', t, re.S)
            if m and m.group(1).strip() != '價格':
                val = norm(m.group(2))
                if val and val in blob:
                    continue
            if it['name'].endswith('（研發）') and nt.startswith('研發：') and nt[3:] in blob:
                continue
            misses.append((n, t[:60]))
    return misses


def main():
    bad = 0
    grand = {'items': 0, 'text': 0, 'effect': 0}
    for title, expect, mode in B.TITLES:
        path = os.path.join(B.DATA, 'title_%s.json' % title)
        bpath = os.path.join(B.BACKUP, 'title_%s.json' % title)
        old = json.load(io.open(bpath, encoding='utf-8'))
        cur = json.load(io.open(path, encoding='utf-8'))
        P = {n: t for n, off, t in R.parse_blocks(cur['source'])}
        old_items = [it for s in old['sections'] if s.get('kind') == 'skills' for it in s.get('items', [])]
        cur_items = [it for s in cur['sections'] if s.get('kind') == 'skills' for it in s.get('items', [])]
        assert len(old_items) == len(cur_items)
        # 非 skills 區塊完全不變
        assert [s for s in old['sections'] if s.get('kind') != 'skills'] == \
               [s for s in cur['sections'] if s.get('kind') != 'skills'], title + ': non-skills changed'
        targets = 0
        for oi, ci in zip(old_items, cur_items):
            changed_other_keys = [k for k in set(oi) | set(ci)
                                  if k not in FIELDS and oi.get(k) != ci.get(k)]
            if changed_other_keys:
                bad += 1
                print('CHANGED-KEY', title, oi.get('name'), changed_other_keys)
            is_target = not (oi.get('text') or oi.get('effect'))
            if not is_target:
                if oi != ci:
                    bad += 1
                    print('NON-TARGET-CHANGED', title, oi.get('name'))
                continue
            targets += 1
            if not (ci.get('text') or ci.get('effect')):
                bad += 1
                print('STILL-EMPTY', title, ci.get('name'))
            # 原本非空的文字欄未被破壞
            for k in ('action', 'cost', 'range', 'area', 'target', 'duration',
                      'text', 'effect'):
                if oi.get(k) not in (None, '') and oi.get(k) != ci.get(k):
                    bad += 1
                    print('OVERWROTE-NONNULL', title, ci.get('name'), k)
            for k in ('text', 'effect', 'note'):
                v = ci.get(k) or ''
                for mark in QA_MARKS:
                    if mark in v:
                        bad += 1
                        print('QA-MARK', title, ci.get('name'), k, mark)
            a, b = B.parse_ref(ci['ref'])
            misses = line_covered(title, ci, ci, P, a, b)
            if misses:
                bad += 1
                print('MISSES', title, ci.get('name'), misses[:3])
        if targets != expect:
            bad += 1
            print('TARGET-COUNT', title, targets, expect)
        text_n = sum(1 for it in cur_items if it.get('text'))
        eff_n = sum(1 for it in cur_items if it.get('effect'))
        print('%-12s target_items=%d  text_now=%d  effect_now=%d  PASS=%s'
              % (title, targets, text_n, eff_n, bad == 0))
        grand['items'] += targets
        grand['text'] += text_n
        grand['effect'] += eff_n
    print('TOTAL target_items=%d text_now=%d effect_now=%d bad=%d -> %s'
          % (grand['items'], grand['text'], grand['effect'], bad,
             'PASS' if bad == 0 else 'FAIL'))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
