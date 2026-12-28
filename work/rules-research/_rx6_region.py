# -*- coding: utf-8 -*-
"""RX6: level region association check (independent from writer)."""
from __future__ import annotations
import io, json, os, re, sys

ROOT = r'D:\Codex\UHTRPG rulebook'
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R
from _rx6_audit import PAGES, norm

HEAD_RE = re.compile(r'^(AA|[DCBAS])\s*(?:級|层|層)?\s*[：:]')
HEAD_ONLY_RE = re.compile(r'^(AA|[DCBAS])\s*(?:級|层|層)$')


def sec_heading(t):
    if re.match(r'^\s*(?:技能樹|屬性|價格|特性|特殊|能量池|描述|前提|本質)\s*[：:]', t):
        return False
    return len(t) <= 40 and bool(re.search(r'(?:技能樹|專屬物品|專屬改造)\s*[：:]?\s*$', t))


def head_level(t):
    t = t.strip()
    if any(x in t for x in ('技能樹', '專屬物品', '專屬改造')):
        return None
    m = HEAD_RE.match(t)
    if m:
        return m.group(1)
    m = HEAD_ONLY_RE.match(t)
    if m:
        return m.group(1)
    return None


def main():
    total = 0
    for pid, name, rel in PAGES:
        if name in ('觀察者效應綜合症', 'BLACKLIGHT原型體'):
            # 這兩檔的等級/欄位在原 HTML 同一 <p> 內以行拆分（writer 已披露），block 級區域不適用，人工抽看。
            continue
        data = json.load(io.open(os.path.join(ROOT, 'data', 'bloodline', pid + '.json'), encoding='utf-8'))
        blocks = R.parse_blocks('資源/血統/' + rel)
        texts = [t for _, _, t in blocks]
        ntexts = [norm(t) for t in texts]
        rows = [r for s in data.get('sections', []) if s.get('kind') == 'levels' for r in s.get('rows', [])]
        feats = [i for s in data.get('sections', []) if s.get('kind') == 'features' for i in s.get('items', [])]
        # find head indices: prefer block whose text equals label; fallback head_level
        heads = []
        for r in rows:
            lab = norm(r.get('label', ''))
            idx = None
            for i, t in enumerate(texts):
                if norm(t) == lab:
                    idx = i
                    break
            if idx is None:
                # try head_level matches with same label level & maybe first unused with same level
                cands = [i for i, t in enumerate(texts) if head_level(t) == r.get('level')]
                # pick first cand not used yet
                used = {h[1] for h in heads}
                for c in cands:
                    if c not in used:
                        idx = c
                        break
            heads.append((r, idx))
        # region: from head idx+1 until next head (by any head_level), next section heading (技能樹 etc), or end.
        # also stop at '可選：' (神族 special) and at tail anchors
        def region_end(start):
            for j in range(start + 1, len(texts)):
                t = texts[j].strip()
                if head_level(t):
                    return j - 1
                if sec_heading(t):
                    return j - 1
                if t.startswith('可選：') or t.startswith('雷狼龍專屬改造') or t.startswith('C 級神族專屬物品'):
                    return j - 1
            return len(texts) - 1
        regions = []
        for r, hi in heads:
            if hi is None:
                print('%-28s ROW %s label not found in blocks: %r' % (name, r.get('level'), r.get('label')))
                total += 1
                regions.append('')
                continue
            a = hi
            b = region_end(hi)
            regions.append('\n'.join(texts[a:b + 1]))
        # check row fields
        for (r, hi), reg in zip(heads, regions):
            nreg = norm(reg)
            for f in ('attributes', 'special', 'price', 'pool', 'text'):
                v = r.get(f)
                if isinstance(v, str) and v:
                    for para in [p.strip() for p in re.split(r'\n\s*\n', v) if p.strip()]:
                        if norm(para) not in nreg:
                            print('%-28s %s row[%s] field %s para not in own region: %r' % (
                                name, r.get('level'), r.get('label')[:18], f, para[:100]))
                            total += 1
            for t in r.get('trees', []) or []:
                if norm(t) not in nreg:
                    print('%-28s %s row trees not in region: %r' % (name, r.get('level'), t[:60]))
                    total += 1
            for tr in r.get('traits', []) or []:
                if norm(tr.get('name', '')) not in nreg:
                    print('%-28s %s row trait name not in region: %r' % (name, r.get('level'), tr.get('name')))
                    total += 1
                if tr.get('rank') and tr['rank'] != '無' and norm(tr['rank']) not in nreg:
                    print('%-28s %s row trait rank not in region: %r' % (name, r.get('level'), tr.get('rank')))
                    total += 1
        # feature level regions
        by_level = {}
        for (r, hi), reg in zip(heads, regions):
            by_level.setdefault(r.get('level'), []).append(norm(reg))
        for it in feats:
            lv = it.get('level')
            regs = by_level.get(lv, [])
            txt = it.get('text') or ''
            ok = any(norm(txt) in reg for reg in regs) if txt else False
            if not ok:
                # check per-paragraph
                missing = [p for p in re.split(r'\n\s*\n', txt) if p.strip() and not any(norm(p) in rg for rg in regs)]
                if missing:
                    print('%-28s feature[%s] %r text not in own level region (%d paras; first: %r)' % (
                        name, lv, it.get('name'), len(missing), missing[0][:100]))
                    total += 1
    print('REGION_PROBLEMS', total)


if __name__ == '__main__':
    main()
