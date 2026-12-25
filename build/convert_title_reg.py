# -*- coding: utf-8 -*-
"""稱號 v6 REG → uhtrpg-resource/1 JSON 批次轉換器（第一版）。

輸入：work/experiment/v6/reg/title_<名>.md ＋ 原始 md-v2/資源/稱號/.../<名>.md
輸出：data/title/title_<名>.json（已存在者預設略過，--force 可覆寫）

- 結構化欄位（等級表、特性名/標記/段號、技能表、本質/前提）取自 REG v7
- 特性全文、頁首描述、全頁特殊、等級描述取自 md-v2 原文
- 分支/選項等特例（16 檔）不在本轉換器範圍，留待人工/代理
用法：python build/convert_title_reg.py [--force] [--only 名稱1,名稱2]
"""
import glob
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG_DIR = os.path.join(ROOT, 'work', 'experiment', 'v6', 'reg')
OUT_DIR = os.path.join(ROOT, 'data', 'title')
MDV2 = os.path.join(ROOT, 'md-v2')

MISSING = ('', '原文無此欄', '—', '-', '－', '缺級')
SKIP = set(['CO指揮官', '九劍宗師', '戰士', '暗器使', '舞者', '術士', '超頻連線者（Burst Linker）', '靈魂觸發者',
            '決鬥者', '狩魔獵人', '聖騎士', '聖鬥士', '孤命篆刻者', '怪物獵人', '絕地武士_西斯武士', '黑印騎士',
            '唐門', '死靈法師', '薩滿祭司', '鬼滅之刃'])


def norm(s):
    return re.sub(r'[－—–―−]', '-', str(s or '')).strip()


def clean(v):
    v = str(v or '').strip()
    return None if v in MISSING else v


def nkey(s):
    return re.sub(r'[^\w\u4e00-\u9fff]', '', str(s or ''))


def parse_tables(sec):
    """回傳 [(header, rows)]，以連續 | 區塊為一表。"""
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


def parse_md(name):
    """從 md-v2 抓：頁首、全頁特殊、各等級描述、特性/技能標題全文。"""
    res = {'head': {}, 'prose': None, 'levels': {}, 'headings': []}
    # find md-v2 path via REG source
    s = io.open(os.path.join(REG_DIR, f'title_{name}.md'), encoding='utf-8').read()
    m = re.search(r'^- source:\s*(.+?)\s*$', s, re.M)
    if not m:
        return res
    src = m.group(1).strip()
    md = os.path.join(MDV2, src + '.md')
    if not os.path.isfile(md):
        # try replacing 資源/ with 資源/
        return res
    text = io.open(md, encoding='utf-8').read()
    lines = text.split('\n')
    # headings with positions
    heads = []
    for idx, l in enumerate(lines):
        mh = re.match(r'^(#{2,4})\s+(.*)$', l)
        if mh:
            heads.append((idx, len(mh.group(1)), mh.group(2).strip()))
    # head block before first level/skill-tree heading (ignore bogus ## headings like "## 300玩家（來源")
    first2 = len(lines)
    for idx, lvl, title in heads:
        if lvl == 2 and (re.match(r'^(AA|S|A|B|C|D)\s*級', title) or '技能樹' in title):
            first2 = idx
            break
    head_lines = lines[:first2]
    # strip # title & > source
    hl = [l for l in head_lines if not l.startswith('# ') and not l.startswith('> ')]
    # split head fields
    def grab(label):
        out = []
        started = False
        for l in hl:
            ls = l.strip()
            if ls.startswith(label + '：') or ls.startswith(label + ':'):
                started = True
                out.append(ls.split('：', 1)[-1] if '：' in ls else ls.split(':', 1)[-1])
            elif started and ls and not re.match(r'^(本質|前提|描述|特殊)[：:]', ls):
                out.append(ls)
            elif started and re.match(r'^(本質|前提|描述|特殊)[：:]', ls):
                started = False
            elif started and not ls:
                out.append('')
        return '\n'.join(x for x in out if x is not None).strip()
    res['head'] = {'描述': grab('描述'), '特殊': grab('特殊')}
    if res['head']['特殊'] and clean(res['head']['特殊']) and res['head']['特殊'] not in ('無',):
        res['prose'] = res['head']['特殊']
    # headings text capture
    for hi, (idx, lvl, title) in enumerate(heads):
        end = heads[hi + 1][0] if hi + 1 < len(heads) else len(lines)
        content = '\n'.join(lines[idx + 1:end]).strip()
        res['headings'].append((lvl, title, content))
    # level sections (## X級：Name)
    for hi, (idx, lvl, title) in enumerate(heads):
        if lvl == 2:
            m2 = re.match(r'^(AA|S|A|B|C|D)\s*級\s*[：:]?\s*(.*)$', title)
            if m2:
                end = heads[hi + 1][0] if hi + 1 < len(heads) else len(lines)
                sec = '\n'.join(lines[idx + 1:end])
                # description in level section
                md2 = re.search(r'^描述[：:]\s*(.*)$', sec, re.M)
                desc = md2.group(1).strip() if md2 else None
                res['levels'][m2.group(1)] = desc
    return res


def extract_skill(level_title):
    return level_title


def conv_one(name, force=False):
    regp = os.path.join(REG_DIR, f'title_{name}.md')
    outp = os.path.join(OUT_DIR, f'title_{name}.json')
    if not os.path.isfile(regp):
        return 'no reg'
    if os.path.exists(outp) and not force:
        return 'skip exists'
    s = io.open(regp, encoding='utf-8').read()
    msrc = re.search(r'^- source:\s*(.+?)\s*$', s, re.M)
    src = msrc.group(1) if msrc else ''
    md = parse_md(name)
    # §1
    i1 = s.find('## 1.'); i2 = s.find('## 2.'); i3 = s.find('## 3.'); i4 = s.find('## 4.'); i5 = s.find('## 5.'); i6 = s.find('## 6.')
    sec1 = s[i1:i2]
    t1 = parse_tables(sec1)
    essence = prerequisite = once = None
    if t1:
        for r in t1[0][1]:
            if len(r) >= 2:
                k, v = r[0], r[1]
                if k == '本質': essence = clean(v)
                elif k == '前提': prerequisite = clean(v)
                elif k == '一次性價格': once = clean(v)
    summary = md['head'].get('描述', '') or ''
    # §2 levels
    rows = []
    for hdr, rr in parse_tables(s[i2:i3]):
        il = next((i for i, h in enumerate(hdr) if '等級' in h), None)
        il2 = next((i for i, h in enumerate(hdr) if h == '級'), None)
        ip = next((i for i, h in enumerate(hdr) if h == '價格'), None)
        ipl = next((i for i, h in enumerate(hdr) if '能量池' in h), None)
        it = next((i for i, h in enumerate(hdr) if '技能樹' in h), None)
        ift = next((i for i, h in enumerate(hdr) if '特性' in h), None)
        isp = next((i for i, h in enumerate(hdr) if '特殊' in h), None)
        if il is None and il2 is None:
            continue
        for r in rr:
            if len(r) <= max([x for x in (il, il2, ip, ipl, it, ift, isp) if x is not None] or [0]):
                continue
            raw = (r[il] if il is not None else '') or ''
            g = None; label = ''
            t = raw.strip()
            if '缺級' in t:
                continue
            if il2 is not None and il2 < len(r) and re.match(r'^(AA|S|A|B|C|D)$', r[il2].strip()):
                g = r[il2].strip(); label = t
            if g is None:
                m = re.match(r'^(.*?)（(AA|S|A|B|C|D)(?:級)?）$', t)
                if m: label, g = m.group(1).strip(), m.group(2)
            if g is None:
                m = re.match(r'^(AA|S|A|B|C|D)\s*級?（(.*)）$', t)
                if m: g, label = m.group(1), m.group(2).strip()
            if g is None:
                m = re.match(r'^(AA|S|A|B|C|D)\s*級?(.*)$', t)
                if m: g, label = m.group(1), m.group(2).strip()
            pr_raw = r[ip].strip() if ip is not None and ip < len(r) else ''
            if pr_raw == '缺級': continue
            price = clean(r[ip]) if ip is not None and ip < len(r) else None
            if g is None and price and re.match(r'^(AA|S|A|B|C|D)\+', price):
                g = price.split('+')[0]
            if g is None:
                if t and t not in MISSING and '原文無此欄' not in t:
                    g = t  # 自訂等級軸（例：第一級～第四級）
                else:
                    continue
            if price is None:
                price = {'D': 'D+1000', 'C': 'C+2000', 'B': 'B+4000', 'A': 'A+8000', 'AA': 'AA+12000', 'S': 'S+16000'}.get(g)
            pool = clean(r[ipl]) if ipl is not None and ipl < len(r) else None
            if pool == '無': pool = None
            trees = []
            if it is not None and it < len(r):
                tv = clean(r[it])
                if tv and tv != '無':
                    trees = [x.strip() for x in re.split(r'[，,、]', tv) if x.strip()]
            traits = []
            raw_traits = ''
            if ift is not None and ift < len(r):
                tv = clean(r[ift]) or ''
                raw_traits = tv
                for part in re.split(r'[，,]', tv):
                    part = part.strip()
                    if not part or part in ('無', '—', '原文無此欄'):
                        continue
                    mm = re.match(r'^(.*?)(?:（([^（）]*)）)?$', part)
                    nm2, mark = mm.group(1).strip(), (mm.group(2) or '').strip()
                    if nm2:
                        traits.append({'name': nm2, 'rank': mark or '無'})
            special = clean(r[isp]) if isp is not None and isp < len(r) else None
            if special in ('無', '—'): special = None
            rows.append({'level': g, 'label': label, 'price': price, 'pool': pool, 'trees': trees,
                         'traits': traits, 'special': special, 'text': md['levels'].get(g),
                         '_raw_traits': raw_traits})
    # §3 features
    feats = []
    for hdr, rr in parse_tables(s[i3:i4]):
        try:
            ic = next(i for i, h in enumerate(hdr) if '特性名' in h or h == '名稱')
            ilv = next(i for i, h in enumerate(hdr) if '級' in h)
            imk = next((i for i, h in enumerate(hdr) if '標記' in h), None)
            irf = next((i for i, h in enumerate(hdr) if '段號' in h), None)
            iq = next((i for i, h in enumerate(hdr) if '節錄' in h), None)
        except StopIteration:
            continue
        for r in rr:
            if len(r) <= max(x for x in (ic, ilv, imk, irf, iq) if x is not None):
                continue
            nmf = clean(r[ic])
            lvf = clean(r[ilv])
            if not nmf or nmf in ('無', '—') or nmf.startswith('原文無') or nmf.startswith('無（'):
                continue
            # find md heading text
            txt = None
            kn = nkey(nmf)
            for lvl, title, content in md['headings']:
                if lvl < 3:
                    continue
                kt = nkey(title)
                if norm(title) == norm(nmf) or kt == kn:
                    txt = content; break
                if kn.startswith('提升') and kn[2:] and (kt == kn[2:] or kt.endswith(kn[2:]) or kn[2:] in kt):
                    txt = content; break
                if norm(title) in ('提升' + norm(nmf), '提升——' + norm(nmf), '提升-' + norm(nmf)):
                    txt = content; break
                if len(kn) >= 4 and (kn in kt or kt in kn):
                    txt = content; break
            if not txt:
                txt = clean(r[iq]) if iq is not None and iq < len(r) else ''
            lvf_c = lvf
            mg = re.match(r'^(AA|S|A|B|C|D)\s*級?$', (lvf or '').strip())
            if mg:
                lvf_c = mg.group(1)
            else:
                mg2 = re.search(r'（(AA|S|A|B|C|D)(?:級)?）', lvf or '')
                if mg2:
                    lvf_c = mg2.group(1)
            feats.append({'name': nmf, 'level': lvf_c or None,
                          'rank': (clean(r[imk]) if imk is not None else None) or '無',
                          'text': txt or '', 'ref': clean(r[irf]) if irf is not None else None})
    # 用 §3 特性名重切 levels traits（避免特性名稱含「，」「、」被切壞）
    for row in rows:
        raw = row.pop('_raw_traits', '') or ''
        cands = [(f['name'], f['rank']) for f in feats if f['level'] == row['level']]
        if not cands:
            cands = [(f['name'], f['rank']) for f in feats]
        found = sorted(((raw.find(n), n, rk) for n, rk in cands if n and n in raw), key=lambda x: x[0])
        if found:
            row['traits'] = [{'name': n, 'rank': rk or '無'} for _, n, rk in found]
    # §5 skills
    sk_groups = []
    sec5 = s[i5:i6]
    # split by ### headings
    parts = re.split(r'\n(?=### )', sec5)
    for part in parts:
        mh = re.match(r'###\s+(.*)', part)
        gtitle = re.sub(r'^\d+(?:\.\d+)?\s*', '', mh.group(1)).strip() if mh else '技能'
        gtitle = re.sub(r'（[^（）]*）$', '', gtitle).strip() or '技能'
        for hdr, rr in parse_tables(part):
            if '名稱' not in hdr:
                continue
            idx = {h: k for k, h in enumerate(hdr)}
            def g(r, key):
                k = idx.get(key)
                return clean(r[k]) if k is not None and k < len(r) else None
            items = []
            for r in rr:
                nmk = g(r, '名稱')
                if not nmk or nmk in ('無', '—'):
                    continue
                it = {'name': nmk, 'level': g(r, '級'), 'price': g(r, '價格'), 'branch': None,
                      'action': g(r, '動作'), 'cost': g(r, '消耗'), 'range': g(r, '射程') or g(r, '範圍'),
                      'area': g(r, '範圍'), 'target': g(r, '目標'), 'duration': g(r, '持續'),
                      'text': g(r, '描述') or g(r, '說明'), 'effect': g(r, '效果'),
                      'note': None, 'ref': g(r, '段號')}
                for k, key in (('前提', 'prerequisite'), ('產生實體', 'produces')):
                    v = g(r, k)
                    if v and v not in ('無', '—'): it[key] = v
                extra = []
                for h, k2 in idx.items():
                    if h in ('名稱', '級', '價格', '動作', '消耗', '射程', '範圍', '目標', '持續', '描述', '效果', '段號', '產生實體', '前提', '備註', '說明', '區段'):
                        continue
                    v = clean(r[k2]) if k2 < len(r) else None
                    if v: extra.append(f'{h}：{v}')
                note = g(r, '備註')
                it['note'] = '；'.join([x for x in [note] + extra if x]) or None
                items.append(it)
            if items:
                sk_groups.append({'kind': 'skills', 'title': gtitle, 'branch': None, 'items': items})
    # build JSON
    secs = []
    if md.get('prose'):
        secs.append({'kind': 'prose', 'title': '全頁特殊規則', 'text': md['prose']})
    if rows:
        secs.append({'kind': 'levels', 'title': '主體等級', 'rows': rows})
    if feats:
        secs.append({'kind': 'features', 'title': '特性詳述', 'items': feats})
    secs += sk_groups
    if not secs and summary:
        secs.append({'kind': 'prose', 'title': '說明', 'text': summary})
    d = {'schema': 'uhtrpg-resource/1', 'id': f'title_{name}', 'type': '稱號', 'name': name,
         'source': src, 'essence': essence, 'prerequisite': prerequisite, 'oncePrice': once,
         'summary': summary, 'sections': secs, 'notes': []}
    io.open(outp, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2))
    miss = [f for f in feats if not f['text']]
    return f'ok levels={len(rows)} feats={len(feats)} (notext={len(miss)}) skills={sum(len(g["items"]) for g in sk_groups)} groups={len(sk_groups)}'


def main():
    force = '--force' in sys.argv
    only = None
    if '--only' in sys.argv:
        only = set(sys.argv[sys.argv.index('--only') + 1].split(','))
    names = sorted(os.path.basename(p)[6:-3] for p in glob.glob(os.path.join(REG_DIR, 'title_*.md')))
    done = 0; fails = []
    for nm in names:
        if only is not None and nm not in only:
            continue
        if nm in SKIP:
            continue
        try:
            r = conv_one(nm, force)
            if r.startswith('ok'):
                done += 1
            if r not in ('skip exists',):
                print(nm, '->', r)
        except Exception as e:
            fails.append((nm, str(e)))
            print('FAIL', nm, e)
    print('done', done, 'fails', len(fails))
    for f in fails[:20]:
        print('  ', f)


if __name__ == '__main__':
    main()
