# -*- coding: utf-8 -*-
"""魔導書 v6 REG → uhtrpg-resource/1 JSON 轉換器（pilot 版）。

輸入：work/experiment/v6/reg/grimoire_<名>.md ＋ 原文（REG - source: 指向的 Resource/...）
輸出：data/grimoire/grimoire_<名>.json

- 結構：§1 身分/總描述、§2 階級表、§3 特性清單、§4 附屬、§5 法術、§1 備註（未覆蓋段 → prose）
- 全文：以 REG 段號 pN 對應 rule_digest.parse_blocks(source) 的段號，直接取原文段落
  （魔導書各書 §5 欄位不同：動作/消耗/射程/範圍/目標/持續/描述/效果/威力值/專業/成分/關鍵詞/對抗…）
- 玩家向清理：移除頁碼／§／內部標記（`原文無此欄` 等）；不放入 §7。
用法：python build/convert_grimoire_reg.py [--only 名1,名2] [--force]
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R  # noqa: E402

REG_DIR = os.path.join(ROOT, 'work', 'experiment', 'v6', 'reg')
OUT_DIR = os.path.join(ROOT, 'data', 'xiuzhen')
MISSING = ('', '原文無此欄', '—', '-', '－', '無', '缺級')
LEVELS = ('AA', 'S', 'A', 'B', 'C', 'D')
PRICE_LADDER = {'D': 'D+1000', 'C': 'C+2000', 'B': 'B+4000', 'A': 'A+8000', 'AA': 'AA+12000', 'S': 'S+16000'}


def clean(v):
    v = str(v or '').strip()
    return None if v in MISSING else v


def nkey(s):
    return re.sub(r'[^\w\u4e00-\u9fff]', '', str(s or ''))


def parse_tables(sec):
    tables = []
    lines = sec.split('\n')
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith('|'):
            block = []
            while i < len(lines) and lines[i].lstrip().startswith('|'):
                block.append(lines[i].strip())
                i += 1
            if len(block) >= 2:
                hdr = [c.strip() for c in block[0].strip('|').split('|')]
                rows = []
                for l in block[1:]:
                    if set(l.replace('|', '').replace(' ', '')) <= set('-:'):
                        continue
                    rows.append([c.strip() for c in l.strip('|').split('|')])
                tables.append((hdr, rows))
        else:
            i += 1
    return tables


def ref_nums(text):
    """抽出所有 pN / pN–pM 段號（保留順序、去重）。"""
    out = []
    for m in re.finditer(r'p(\d+)(?:\s*[–\-—~至]\s*p?(\d+))?', str(text or '')):
        a = int(m.group(1))
        b = int(m.group(2)) if m.group(2) else a
        for n in range(a, min(b, a + 400) + 1):
            if n not in out:
                out.append(n)
    return out


def strip_internal(text):
    """玩家向：移除頁碼、§標記、內部字。"""
    t = str(text or '')
    t = re.sub(r'（[^（）]{0,60}?(?:§\s*\d+|p\d+)[^（）]{0,60}?）', '', t)
    t = re.sub(r'（\s*§[^（）]*）', '', t)
    t = re.sub(r'§\s*\d+(?:\s*#\s*\d+)?', '', t)
    t = re.sub(r'(?<![A-Za-z0-9])p\d{1,3}(?:\s*[–\-—~]\s*p?\d{1,3})?', '', t)
    t = re.sub(r'(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])', '', t)
    t = re.sub(r'\bR\d{2}\b', '', t)
    for w in ('原文無此欄', '原文疑誤', '待裁定', '段號自檢', '自檢', '節錄'):
        t = t.replace(w, '')
    t = re.sub(r'[（(]\s*[）)]', '', t)
    t = t.replace('；；', '；').replace('；)', ')').replace('；）', '）')
    t = re.sub(r'[ \t]+', ' ', t)
    return t.strip('；;、，, ')


def parse_level(cell, special=''):
    t = str(cell or '').strip()
    if not t:
        return None, ''
    m = re.search(r'第[一二三四五六七八九十]+層', t)
    if m:
        lv = m.group(0)
        name = t.split('（')[0].strip()
        mg = re.search(r'[/／]\s*(AA|S|A|B|C|D)\s*）', t)
        label = name + (f'（{mg.group(1)}）' if mg else '')
        return lv, label
    if '缺級' in t:
        m = re.search(r'(AA|S|A|B|C|D)\s*級?', t)
        g = m.group(1) if m else ('S' if ('S 級' in (t + str(special or '')) or 'S級' in (t + str(special or ''))) else 'S')
        return g, '缺級'
    m = re.match(r'^(AA|S|A|B|C|D)(?![A-Za-z])', t)
    if m:
        g = m.group(1)
        label = re.sub(r'（\s*' + g + r'\s*）\s*$', '', t).strip()
        if label == g:
            label = g + ' 級'
        return g, label
    m = re.search(r'[（(][^（）()]*?(AA|S|A|B|C|D)[^（）()]*?[）)]', t)
    if m:
        return m.group(1), t
    m = re.search(r'(AA|S|A|B|C|D)', t)
    if m:
        return m.group(1), t
    return t, t


def parse_meta(raw):
    """把 REG §3 特性名去掉「（語意登錄）」等內部標記。"""
    nm = str(raw or '').strip()
    nm = re.sub(r'（\s*語意登錄[^（）]*）', '', nm)
    nm = re.sub(r'（\s*原文無此欄\s*）', '', nm)
    return nm.strip()


def parse_traits(raw, features):
    tv = clean(raw) or ''
    if not tv:
        return []
    out = []
    taken = []
    # 1) match feature full names inside raw (longest/earliest first)
    for f in sorted(features, key=lambda x: -len(x['name'] or '')):
        nm = f.get('name') or ''
        if not nm or not re.search(re.escape(nm), tv):
            continue
        for m in re.finditer(re.escape(nm), tv):
            taken.append((m.start(), -len(nm), f))
    taken.sort(key=lambda x: (x[0], x[1]))
    last_end = -1
    used = []
    for pos, neg, f in taken:
        end = pos + len(f['name'])
        if pos < last_end:
            continue
        if any(x['name'] == f['name'] for x in out):
            last_end = end
            continue
        out.append({'name': f['name'], 'rank': f.get('rank') or '無'})
        used.append(f['name'])
        last_end = end
    # 2) unmatched remainder: split parts, strip rank markers, match feature name
    rem = tv
    for nm in used:
        rem = rem.replace(nm, ' ')
    rem = re.sub(r'（[^（）]*）', ' ', rem)
    for part in re.split(r'[，,、；;]', rem):
        part = part.strip()
        if not part or part in ('無', '—', '原文無此欄', '語意登錄', '語意登錄：'):
            continue
        f2 = next((q for q in features if q['name'] == part), None)
        if f2 is None:
            cands = [q for q in features if nkey(part) and (nkey(part) in nkey(q['name']) or nkey(q['name']) in nkey(part))]
            f2 = max(cands, key=lambda q: len(nkey(q['name']))) if cands else None
        nm = f2['name'] if f2 else part
        if not any(x['name'] == nm for x in out):
            out.append({'name': nm, 'rank': (f2.get('rank') if f2 else '無') or '無'})
    return out


SK_LABELS = {
    '動作': 'action', '施法時間': 'action', '施展時間': 'action', '激活時間': 'action', '施法範圍': 'range',
    '消耗': 'cost', '能耗': 'cost', '花費': 'cost', '射程': 'range', '範圍': 'area', '目標': 'target',
    '持續': 'duration', '持續時間': 'duration', '描述': 'text', '效果': 'effect',
    '威力值': 'power', '威力': 'power', '專業': 'profession', '成分': 'components', '成份': 'components',
    '關鍵詞': 'keywords', '關鍵字': 'keywords', '對抗': 'opposed', '豁免': 'opposed',
    '價格': 'price', '級': 'level', '名稱': 'name',
    '前提': 'note', '增幅': 'effect', '研發': 'effect', '特殊': 'effect',
    '備註': 'note', '限制': 'note', '開閉時間': 'note', '準備時間': 'note', '移植時間': 'note',
    '專有': 'keywords', '其他': 'note', '召喚': 'note', '分類': 'note',
}
NOTE_ONLY = ('前提', '備註', '限制', '開閉時間', '準備時間', '移植時間', '其他')
EFFECT_EXTRA = ('增幅', '研發', '特殊')


def parse_skill_blocks(bl, name):
    """從原文段落抽技能欄位：回 {field: [paras]}。"""
    out = {}
    cur = None
    start = 0
    if bl:
        t0 = nkey(bl[0])
        if nkey(name) and (t0.startswith(nkey(name)[:8]) or nkey(name) in t0 or t0 in nkey(name)):
            start = 1
    for t in bl[start:]:
        m = re.match(r'^\s*([^：:]{1,8})[：:]\s*(.*)$', t)
        key = None
        if m and m.group(1).strip() in SK_LABELS:
            lab = m.group(1).strip()
            key = SK_LABELS[lab]
            val = m.group(2).strip()
            if lab in NOTE_ONLY:
                val = (lab + '：' + val) if val else (lab + '：')
            if lab in EFFECT_EXTRA:
                val = (lab + '：' + val) if val else (lab + '：')
            out.setdefault(key, []).append(val)
            cur = key
            continue
        # unlabeled continuation
        if cur:
            out.setdefault(cur, []).append(t)
        else:
            out.setdefault('effect', []).append(t)
            cur = 'effect'
    return out


def joinparas(a):
    parts = [str(x).strip() for x in (a or []) if str(x).strip()]
    return '\n\n'.join(parts) if parts else None


def conv_one(name, force=False):
    regp = os.path.join(REG_DIR, f'xiuzhen_{name}.md')
    outp = os.path.join(OUT_DIR, f'xiuzhen_{name}.json')
    if not os.path.isfile(regp):
        return 'no reg'
    if os.path.exists(outp) and not force:
        return 'skip exists'
    s = io.open(regp, encoding='utf-8').read()
    msrc = re.search(r'^- source:\s*(.+?)\s*$', s, re.M)
    src = msrc.group(1).strip() if msrc else ''
    blocks = [x[2].strip() for x in R.parse_blocks(src)] if src else []
    def bl(n):
        return blocks[n - 1] if 1 <= n <= len(blocks) else ''
    def bls(nums):
        return [bl(n) for n in nums if bl(n)]

    i1 = s.find('## 1.'); i2 = s.find('## 2.'); i3 = s.find('## 3.'); i4 = s.find('## 4.')
    i5 = s.find('## 5.'); i6 = s.find('## 6.')
    sec1 = s[i1:i2]
    # §1 header
    essence = prerequisite = once = None
    for hdr, rows in parse_tables(sec1):
        for r in rows:
            if len(r) >= 2:
                if r[0] == '本質': essence = clean(r[1])
                elif r[0] == '前提': prerequisite = clean(r[1])
                elif r[0] == '一次性價格': once = clean(r[1])
    # summary from 總描述 line refs
    msum = re.search(r'^總描述[：:](.*)$', sec1, re.M)
    summary = ''
    if msum:
        sn = ref_nums(msum.group(1))
        if sn:
            summary = '\n\n'.join(strip_internal(x) for x in bls(sn) if strip_internal(x))
        if not summary:
            summary = strip_internal(msum.group(1))
    if not summary:
        summary = strip_internal(bl(2)) if len(blocks) > 1 else ''
    # §3 features first (needed for trait alignment)
    feats = []
    for hdr, rows in parse_tables(s[i3:i4]):
        try:
            ic = next(i for i, h in enumerate(hdr) if '特性名' in h or h == '名稱')
            ilv = next(i for i, h in enumerate(hdr) if '級' in h)
            imk = next((i for i, h in enumerate(hdr) if '標記' in h), None)
            irf = next((i for i, h in enumerate(hdr) if '段號' in h), None)
            iq = next((i for i, h in enumerate(hdr) if '節錄' in h), None)
        except StopIteration:
            continue
        for r in rows:
            if len(r) <= max(x for x in (ic, ilv, imk, irf, iq) if x is not None):
                continue
            nmf = parse_meta(clean(r[ic]))
            if not nmf or nmf in ('無', '—'):
                continue
            g, _lab = parse_level(r[ilv])
            refs = ref_nums(r[irf] if irf is not None and irf < len(r) else '')
            fb = bls(refs)
            # drop leading heading blocks
            while fb and len(fb[0]) <= 50 and (fb[0].rstrip().endswith(('：', ':')) or re.match(r'^(AA|S|A|B|C|D)\s*級', fb[0].strip()) or (nkey(nmf) and (nkey(nmf) in nkey(fb[0]) or nkey(fb[0]) in nkey(nmf)))):
                fb.pop(0)
            txt = '\n\n'.join(strip_internal(x) for x in fb if strip_internal(x)) or strip_internal(r[iq]) if (iq is not None and iq < len(r)) else '\n\n'.join(fb)
            feats.append({'name': nmf, 'level': (g or None), 'rank': (clean(r[imk]) if imk is not None and imk < len(r) else None) or '無',
                          'text': txt, 'ref': clean(r[irf]) if irf is not None and irf < len(r) else None})
    # §2 levels
    rows = []
    for hdr, rr in parse_tables(s[i2:i3]):
        il = next((i for i, h in enumerate(hdr) if '等級' in h), None)
        ip = next((i for i, h in enumerate(hdr) if h == '價格'), None)
        ipl = next((i for i, h in enumerate(hdr) if '能量池' in h), None)
        it = next((i for i, h in enumerate(hdr) if '技能樹' in h), None)
        ift = next((i for i, h in enumerate(hdr) if '特性' in h), None)
        isp = next((i for i, h in enumerate(hdr) if '特殊' in h), None)
        ib = next((i for i, h in enumerate(hdr) if '基本加成' in h), None)
        iattr = next((i for i, h in enumerate(hdr) if '屬性' in h), None)
        idesc = next((i for i, h in enumerate(hdr) if '描述段號' in h), None)
        if il is None:
            continue
        for r in rr:
            if len(r) <= il:
                continue
            raw_t = r[il].strip()
            if not raw_t or raw_t in ('等級',):
                continue
            sp_raw = clean(r[isp]) if isp is not None and isp < len(r) else None
            g, label = parse_level(raw_t, sp_raw or '')
            if not g:
                continue
            price = clean(r[ip]) if ip is not None and ip < len(r) else None
            pool = clean(r[ipl]) if ipl is not None and ipl < len(r) else None
            if pool == '無': pool = None
            trees = []
            if it is not None and it < len(r):
                tv = clean(r[it])
                if tv and tv != '無':
                    trees = [x.strip() for x in re.split(r'[，,、]', tv) if x.strip()]
            traits = parse_traits((r[ift] if ift is not None and ift < len(r) else ''), feats)
            bonus = clean(r[ib]) if ib is not None and ib < len(r) else None
            # level text from refs in 特殊 column
            dref = r[idesc] if idesc is not None and idesc < len(r) else ''
            dnums = ref_nums(dref) if dref and '原文無此欄' not in dref else []
            if not dnums:
                dnums = ref_nums(sp_raw or '')
            sn = dnums
            ltxt = None
            if sn:
                ltxt = '\n\n'.join(strip_internal(x) for x in bls(sn) if strip_internal(x)) or None
            if not ltxt:
                ltxt = strip_internal(sp_raw) if sp_raw else None
            rows.append({'level': g, 'label': label, 'price': price, 'pool': pool, 'trees': trees,
                         'traits': traits, 'special': None, 'text': ltxt})
            if bonus:
                rows[-1]['bonus'] = bonus
            attrs = clean(r[iattr]) if iattr is not None and iattr < len(r) else None
            if attrs:
                rows[-1]['attributes'] = attrs
            if raw_t not in (g, g + ' 級', label):
                pass
    # 只用有意義的 row（全是模板空白的丟掉）
    def meaningful(r):
        return bool(r.get('price') or r.get('pool') or r.get('trees') or r.get('traits') or r.get('text') or r.get('bonus') or r.get('attributes'))
    rows = [r for r in rows if meaningful(r)]
    # align feature levels to custom row levels (第N層) via trait names
    if feats and any(str(r.get('level', '')).startswith('第') for r in rows):
        byname = {}
        for f in feats:
            byname.setdefault(f['name'], []).append(f)
        for r in rows:
            for t in r.get('traits', []):
                for f in byname.get(t['name'], []):
                    if not str(f.get('level') or '').startswith('第'):
                        f['level'] = r['level']
    # §4 attachments
    atts = []
    for hdr, rr in parse_tables(s[i4:i5]):
        if '名稱' not in hdr:
            continue
        idx = {h: k for k, h in enumerate(hdr)}
        for r in rr:
            nm = clean(r[idx['名稱']]) if idx.get('名稱', 99) < len(r) else None
            if not nm or nm in ('無', '—'):
                continue
            rel = clean(r[idx['關係']]) if idx.get('關係') is not None and idx['關係'] < len(r) else None
            nums = ref_nums(r[idx.get('規格段號', idx.get('段號範圍', -1))] if idx.get('規格段號', idx.get('段號範圍', -1)) >= 0 else '')
            if not nums:
                nums = ref_nums(r[idx.get('段號範圍', -1)] if idx.get('段號範圍', -1) >= 0 else '')
            atxt = '\n\n'.join(strip_internal(x) for x in bls(nums) if strip_internal(x))
            refv = clean(r[idx['段號範圍']]) if idx.get('段號範圍') is not None and idx['段號範圍'] < len(r) else None
            if not refv:
                refv = clean(r[idx['規格段號']]) if idx.get('規格段號') is not None and idx['規格段號'] < len(r) else None
            atts.append({'name': nm, 'relation': rel, 'text': atxt, 'ref': refv})
    # §5 skills
    sk_items = []
    sec5 = s[i5:i6]
    for hdr, rr in parse_tables(sec5):
        if '名稱' not in hdr:
            continue
        idx = {h: k for k, h in enumerate(hdr)}
        for r in rr:
            nm = clean(r[idx['名稱']]) if idx['名稱'] < len(r) else None
            if not nm:
                continue
            def col(h):
                k = idx.get(h)
                return clean(r[k]) if k is not None and k < len(r) else None
            it = {'name': nm, 'level': col('級'), 'price': col('價格'), 'branch': None}
            refv = col('段號')
            it['ref'] = refv
            nums = ref_nums(refv)
            fields = parse_skill_blocks(bls(nums), nm)
            # meta: REG columns first, else block extraction
            for fld, labs in (('action', ('動作', '施法時間', '施展時間', '激活時間')),
                              ('cost', ('消耗', '能耗', '花費')), ('range', ('射程',)), ('area', ('範圍',)),
                              ('target', ('目標',)), ('duration', ('持續', '持續時間')),
                              ('power', ('威力值', '威力')), ('profession', ('專業',)),
                              ('components', ('成分', '成份')), ('keywords', ('關鍵詞', '關鍵字')),
                              ('opposed', ('對抗',))):
                v = None
                for lab in labs:
                    if col(lab):
                        v = col(lab); break
                if not v:
                    v = joinparas(fields.get(fld))
                if v:
                    it[fld] = strip_internal(v)
            it['text'] = joinparas(fields.get('text')) or col('描述')
            it['effect'] = joinparas(fields.get('effect')) or (col('效果') if not fields.get('text') else None)
            if it.get('text'): it['text'] = strip_internal(it['text'])
            if it.get('effect'): it['effect'] = strip_internal(it['effect'])
            # note: remaining REG columns & block notes
            note_parts = []
            for h, k in idx.items():
                if h in ('名稱', '級', '價格', '動作', '施法時間', '施展時間', '激活時間', '消耗', '能耗', '花費', '射程',
                         '範圍', '目標', '持續', '持續時間', '描述', '效果', '威力值', '威力', '專業', '成分', '成份',
                         '關鍵詞', '關鍵字', '對抗', '段號', '產生實體', '前提', '備註', '說明', '區段'):
                    continue
                if '增幅' in h or '研發' in h or '特殊' in h or h in ('備註', '說明', '前提', '產生實體'):
                    continue
                v = clean(r[k]) if k < len(r) else None
                if v:
                    note_parts.append(f'{h}：{strip_internal(v)}')
            prereq = col('前提')
            if prereq:
                it['prerequisite'] = strip_internal(prereq)
            produces = col('產生實體')
            if produces:
                it['produces'] = strip_internal(produces)
            nb = joinparas(fields.get('note'))
            if nb:
                note_parts.append(strip_internal(nb))
            it['note'] = '；'.join([x for x in note_parts if x]) or None
            sk_items.append(it)
    # §1 備註 → prose for uncovered general rules (heuristic: refs in 備註 not in other used refs)
    used = set()
    for f in feats: used.update(ref_nums(f.get('ref') or ''))
    for r in rows: used.update(ref_nums(r.get('text') or ''))
    for a in atts: used.update(ref_nums(a.get('ref') or ''))
    for it in sk_items: used.update(ref_nums(it.get('ref') or ''))
    # summary refs also used
    if msum: used.update(ref_nums(msum.group(1)))
    m1 = re.search(r'備註[：:](.*)$', sec1, re.S)
    prose = None
    if m1:
        bn = [n for n in ref_nums(m1.group(1)) if n not in used]
        btxt = [strip_internal(x) for x in bls(bn) if strip_internal(x)]
        # drop title/alias-like short blocks and spell-name lists
        btxt = [x for x in btxt if len(x) >= 10 and nkey(x) not in (nkey(name),)
                and not re.match(r'^(AA|S|A|B|C|D)\s*級法術', x)
                and not x.lower().startswith('it is also called')
                and '級法術：' not in x and '級法術 :' not in x]
        if btxt:
            prose = '\n\n'.join(btxt)
    # build sections
    secs = []
    if prose:
        secs.append({'kind': 'prose', 'title': '全書規則／說明', 'text': prose})
    if rows:
        secs.append({'kind': 'levels', 'title': '書本等級', 'rows': rows})
    if feats:
        secs.append({'kind': 'features', 'title': '特性詳述', 'items': feats})
    if atts:
        secs.append({'kind': 'attachments', 'title': '附屬', 'items': atts})
    if sk_items:
        stitle = '法術'
        m5 = re.search(r'## 5\.\s*子資源(?:（(.*?)）)?', sec5[:80])
        if m5 and m5.group(1):
            stitle = strip_internal(m5.group(1)) or '法術'
        secs.append({'kind': 'skills', 'title': stitle, 'branch': None, 'items': sk_items})
    d = {'schema': 'uhtrpg-resource/1', 'id': f'xiuzhen_{name}', 'type': '修真', 'name': name,
         'source': src, 'essence': essence, 'prerequisite': prerequisite, 'oncePrice': once,
         'summary': summary, 'sections': secs, 'notes': []}
    io.open(outp, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2))
    return f'ok rows={len(rows)} feats={len(feats)} atts={len(atts)} skills={len(sk_items)} prose={bool(prose)}'


def main():
    force = '--force' in sys.argv
    only = None
    if '--only' in sys.argv:
        only = sys.argv[sys.argv.index('--only') + 1].split(',')
    os.makedirs(OUT_DIR, exist_ok=True)
    if only:
        names = only
    else:
        names = sorted(os.path.basename(p)[len('grimoire_'):-3] for p in
                       [os.path.join(REG_DIR, f) for f in os.listdir(REG_DIR) if f.startswith('xiuzhen_') and f.endswith('.md')])
    for nm in names:
        print(nm, '->', conv_one(nm, force))


if __name__ == '__main__':
    main()
