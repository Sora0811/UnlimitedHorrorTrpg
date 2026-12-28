# -*- coding: utf-8 -*-
"""RX6: skills meta completeness & span check (independent)."""
from __future__ import annotations
import io, json, os, re, sys

ROOT = r'D:\Codex\UHTRPG rulebook'
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R
from _rx6_audit import PAGES, norm

LAB2FIELD = {
    '價格': 'price', '動作': 'action', '能耗': 'cost', '花費': 'cost', '射程': 'range',
    '範圍': 'area', '目標': 'target', '持續': 'duration', '前提': 'prerequisite',
    '使用前提': 'prerequisite', '效果': 'effect', '描述': 'text', '詳述': 'text',
}

FIELD_VALUES = {}


def find_skill_block(texts, name, after):
    nn = norm(name)
    for i in range(after, len(texts)):
        if norm(texts[i]) == nn:
            return i
    return None


def main():
    total = 0
    for pid, name, rel in PAGES:
        data = json.load(io.open(os.path.join(ROOT, 'data', 'bloodline', pid + '.json'), encoding='utf-8'))
        blocks = R.parse_blocks('資源/血統/' + rel)
        texts = [t for _, _, t in blocks]
        secs = [s for s in data.get('sections', []) if s.get('kind') == 'skills']
        for sec in secs:
            items = sec.get('items', [])
            # locate each item's name block in order
            positions = []
            after = 0
            for it in items:
                idx = find_skill_block(texts, it.get('name', ''), after)
                positions.append(idx)
                if idx is not None:
                    after = idx + 1
            for k, it in enumerate(items):
                idx = positions[k]
                nm = it.get('name')
                if idx is None:
                    # find by name substring in block, then price
                    print('%-24s SKILLNAME-NOT-BLOCK %r' % (name, nm))
                    total += 1
                    continue
                # span end: next item's name index - 1, else next section heading/level boundary.
                if k + 1 < len(items) and positions[k + 1] is not None:
                    end = positions[k + 1] - 1
                else:
                    end = len(texts) - 1
                    # stop at next section heading-looking block or level head
                    for j in range(idx + 1, len(texts)):
                        t = texts[j].strip()
                        if re.match(r'^(AA|[DCBAS])\s*(?:級|层|層)?\s*[：:]', t) and '技能樹' not in t:
                            end = j - 1
                            break
                        if (len(t) <= 40 and re.search(r'(?:技能樹|專屬物品|專屬改造)\s*[：:]?\s*$', t)
                                and not re.match(r'^(?:技能樹|屬性|價格|特性|能量池|描述|特殊|本質|前提)\s*[：:]', t)):
                            end = j - 1
                            break
                        if t.startswith(('雷狼龍專屬改造', 'C 級神族專屬物品')):
                            end = j - 1
                            break
                span = texts[idx:end + 1]
                # meta present in span
                found = {}
                for t in span:
                    m = re.match(r'^\s*([^\s：:]{1,8})\s*[：:]', t)
                    if m and m.group(1) in LAB2FIELD:
                        f = LAB2FIELD[m.group(1)]
                        found.setdefault(f, []).append(t)
                # For each known schema meta field that source span provides, JSON must be non-null
                for f in ('price', 'action', 'cost', 'range', 'area', 'target', 'duration', 'prerequisite', 'effect', 'text'):
                    if f in found and it.get(f) in (None, ''):
                        print('%-24s SKILL %r missing meta %s (source: %r)' % (name, nm, f, found[f][0][:80]))
                        total += 1
                    if f not in found and it.get(f) not in (None, ''):
                        print('%-24s SKILL %r has meta %s=%r but source span has no such field' % (name, nm, f, str(it.get(f))[:60]))
                        total += 1
    print('SKILL_META_PROBLEMS', total)


if __name__ == '__main__':
    main()
