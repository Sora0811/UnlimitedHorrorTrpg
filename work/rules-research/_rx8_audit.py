# -*- coding: utf-8 -*-
"""RX8 independent audit for X8 bloodline batch (17 files)."""
import io, os, re, sys, json, subprocess

ROOT = r'D:\Codex\UHTRPG rulebook'
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R

FILES = [
    ('bloodline_悲風血統', '非人類/魔幻本質/其他生物/悲風血統'),
    ('bloodline_戈隆血統', '非人類/魔幻本質/其他生物/戈隆血統'),
    ('bloodline_毒茸之侵略者', '非人類/魔幻本質/其他生物/毒茸之侵略者'),
    ('bloodline_流魂街居民血統', '非人類/魔幻本質/其他生物/流魂街居民血統'),
    ('bloodline_清純的黑龍姬', '非人類/魔幻本質/其他生物/清純的黑龍姬'),
    ('bloodline_白子之龍', '非人類/魔幻本質/其他生物/白子之龍'),
    ('bloodline_神血英雄', '非人類/魔幻本質/其他生物/神血英雄'),
    ('bloodline_聖寶石體質', '非人類/魔幻本質/其他生物/聖寶石體質'),
    ('bloodline_聖戰天使', '非人類/魔幻本質/其他生物/聖戰天使'),
    ('bloodline_魔物娘史萊姆', '非人類/魔幻本質/其他生物/魔物娘史萊姆'),
    ('bloodline_猴子人', '非人類/魔幻本質/動物/猴子人'),
    ('bloodline_貓怪之靈', '非人類/魔幻本質/動物/貓怪之靈'),
    ('bloodline_賢狼', '非人類/魔幻本質/動物/賢狼'),
    ('bloodline_仙民血統', '非人類/魔幻本質/神話/仙民血統'),
    ('bloodline_泰坦', '非人類/魔幻本質/神話/泰坦'),
    ('bloodline_淮陰柳氏', '非人類/魔幻本質/神話/淮陰柳氏'),
    ('bloodline_牛頭人', '非人類/魔幻本質/神話/牛頭人'),
]

REGEX = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄')

def norm(t):
    t = t.replace('\r\n', '\n').replace('\r', '\n')
    t = re.sub(r'[ \t\u3000]*\n[ \t\u3000]*', ' ', t)
    return t.strip()

def split_paras(t):
    if not t:
        return []
    return [p.strip() for p in re.split(r'\n\s*\n', t) if p.strip()]

PREFIX = re.compile(r'^\s*([^：:\n]{1,30})\s*[：:]\s*')
LABELS = ['本質','前提','作者','限定','特殊','描述','總描述','可選規則','屬性','能量池','技能樹','特性','價格','動作','能耗','射程','目標','範圍','持續','效果','研發','增幅','被動','注',
          '雙特性','三特性','負特性','正負特性','提升','等級','級','级','及','雙','三','負','正','無','可','選','開','自','定','免','費','每','個','個體','一','二','三','四','五','六','七','八','九','十']
PUNCT = re.compile(r'[\s：:，,。．.、；;／/（）()「」『』“”"\'\-—–―+＋\d%※\[\]【】|｜\r\n]')

def residual_substantive(res):
    t = res
    for tok in sorted(LABELS, key=len, reverse=True):
        t = t.replace(tok, '')
    t = PUNCT.sub('', t)
    return t

def is_structural_piece(s):
    return len(re.sub(r'\s+', '', s)) <= 1

def collect_pieces(d):
    """All player-facing strings (list of dicts: path,text,group)."""
    out = []
    def add(path, text, group):
        if isinstance(text, str) and text.strip():
            out.append({'path': path, 'text': text, 'group': group})
    add('name', d.get('name'), 'meta')
    add('essence', d.get('essence'), 'meta')
    add('prerequisite', d.get('prerequisite'), 'meta')
    add('oncePrice', d.get('oncePrice'), 'meta')
    add('summary', d.get('summary'), 'summary')
    for s in d.get('sections', []):
        kind = s.get('kind')
        if kind == 'levels':
            for i, row in enumerate(s.get('rows', [])):
                base = f'sections.levels.rows[{i}]'
                for k in ('level', 'label', 'price', 'pool', 'special', 'text', 'attributes', 'note'):
                    add(f'{base}.{k}', row.get(k), 'levels')
                for ti, tr in enumerate(row.get('traits') or []):
                    if isinstance(tr, dict):
                        add(f'{base}.traits[{ti}].name', tr.get('name'), 'levels')
                        add(f'{base}.traits[{ti}].rank', tr.get('rank'), 'levels')
                    else:
                        add(f'{base}.traits[{ti}]', tr, 'levels')
                for tri, tname in enumerate(row.get('trees') or []):
                    add(f'{base}.trees[{tri}]', tname, 'levels')
                for k, v in row.items():
                    if k not in ('level','label','price','pool','special','text','attributes','note','traits','trees','branch'):
                        add(f'{base}.{k}', v if isinstance(v, str) else None, 'levels')
        elif kind == 'features':
            for i, it in enumerate(s.get('items') or s.get('features') or []):
                base = f'sections.features.items[{i}]'
                for k in ('name', 'level', 'rank', 'text', 'tree'):
                    add(f'{base}.{k}', it.get(k), 'features')
        elif kind == 'skills':
            keys = s.keys()
            lst = s.get('skills') or s.get('items') or []
            for i, it in enumerate(lst):
                base = f'sections.skills[{i}]'
                if isinstance(it, dict):
                    for k, v in it.items():
                        if isinstance(v, str):
                            add(f'{base}.{k}', v, 'skills')
        elif kind == 'attachments':
            lst = s.get('attachments') or s.get('items') or []
            for i, it in enumerate(lst):
                base = f'sections.attachments[{i}]'
                if isinstance(it, dict):
                    for k, v in it.items():
                        if isinstance(v, str):
                            add(f'{base}.{k}', v, 'attachments')
        elif kind == 'prose':
            add('sections.prose.title', s.get('title'), 'prose')
            add('sections.prose.text', s.get('text'), 'prose')
        else:
            # unknown kind: still collect string leaves
            for k, v in s.items():
                if isinstance(v, str):
                    add(f'sections.{kind}.{k}', v, kind)
    return out

def main():
    lines = []
    P = lines.append
    summary = []
    grand = {'blocks':0,'strays':0,'levels':0,'traits':0,'features':0,'skills':0,'att':0,'prose':0,'summary_chars':0,
             'pieces':0,'para_bad':0,'prefix_bad':0,'check_pass':0,'check_fail':0,'ref':0,'notes_bad':0,'regex':0}
    for fid, rel in FILES:
        path = os.path.join(ROOT, 'data', 'bloodline', fid + '.json')
        d = json.load(io.open(path, encoding='utf-8'))
        raw_blocks = R.parse_blocks('資源/血統/' + rel)
        blocks = [(num, norm(t)) for num, _off, t in raw_blocks]
        strays = [(f'{a[0]}+{a[1]}', norm(a[3])) for a in R.parse_strays('資源/血統/' + rel)]
        allsrc = blocks + strays
        srcblob = [t for _n, t in allsrc]
        pieces = collect_pieces(d)

        # ---- fidelity ----
        para_bad = []
        prefix_bad = []
        npara = 0
        for pc in pieces:
            text = pc['text']
            for para in split_paras(text):
                if pc['group'] == 'meta' and pc['path'] == 'name':
                    continue
                npara += 1
                if any(para in b for b in srcblob):
                    continue
                m = PREFIX.match(para)
                if m:
                    stripped = para[m.end():].strip()
                    if stripped and any(stripped in b for b in srcblob):
                        prefix_bad.append((pc['path'], m.group(1), para[:80]))
                        continue
                # allow whitespace-insensitive compare for CRLF merge anomalies
                sq = re.sub(r'\s+', '', para)
                if any(sq in re.sub(r'\s+', '', b) for b in srcblob):
                    prefix_bad.append((pc['path'], '<ws>', para[:100]))
                    continue
                para_bad.append((pc['path'], para[:160]))

        # ---- coverage residuals ----
        # remove player pieces (len>=2 non-ws) from each block, then strip allowed tokens/punct
        cov_pieces = []
        for pc in pieces:
            for para in split_paras(pc['text']):
                for cand in (para,):
                    if len(re.sub(r'\s+', '', cand)) >= 2:
                        cov_pieces.append(norm(cand))
        # also strip field prefixes variants to consume label chars
        cov_pieces = sorted(set(cov_pieces), key=len, reverse=True)
        residuals = []
        for num, t in allsrc:
            r = t
            for c in cov_pieces:
                if len(r) < len(c):
                    continue
                if c in r:
                    r = r.replace(c, ' ')
            r = re.sub(r'\s+', ' ', r).strip()
            r2 = residual_substantive(r)
            if r2 and re.search(r'[\u4e00-\u9fffA-Za-z]', r2):
                residuals.append((num, r[:160], r2[:120]))

        # ---- structure ----
        secs = d.get('sections', [])
        lvl_secs = [s for s in secs if s.get('kind') == 'levels']
        feat_secs = [s for s in secs if s.get('kind') == 'features']
        skill_secs = [s for s in secs if s.get('kind') == 'skills']
        att_secs = [s for s in secs if s.get('kind') == 'attachments']
        prose_secs = [s for s in secs if s.get('kind') == 'prose']
        rows = [r for s in lvl_secs for r in s.get('rows', [])]
        feats = [f for s in feat_secs for f in (s.get('items') or s.get('features') or [])]
        skills = [x for s in skill_secs for x in (s.get('skills') or s.get('items') or [])]
        atts = [x for s in att_secs for x in (s.get('attachments') or s.get('items') or [])]
        struct = []
        REQ = ['level','label','price','pool','trees','traits','special','text']
        for i, r in enumerate(rows):
            miss = [k for k in REQ if k not in r]
            if miss:
                struct.append(f'level row {i} missing {miss}')
            for k in ('price','pool','special'):
                v = r.get(k)
                if v is not None and not isinstance(v, str):
                    struct.append(f'level row {i} {k} non-str {v!r}')
            if isinstance(r.get('special'), str) and re.match(r'^\s*特殊\s*[：:]', r['special']):
                struct.append(f'level row {i} special keeps prefix: {r["special"][:40]}')
        # trait->feature exact and base
        def strip_marker_feat(n):
            s = n.strip()
            while True:
                m = re.search(r'\s*（[^（）]*）\s*$', s)
                if not m: break
                if '特性' in m.group(0) or '提升' in m.group(0):
                    s = s[:m.start()].strip()
                else: break
            return s
        def base(n):
            s = strip_marker_feat(n)
            s = re.sub(r'^提升[^－—\-–―]*?[－—\-–―]+\s*', '', s)
            return re.sub(r'\s+', '', s)
        fmap_exact = {(f.get('name'), f.get('level')): f for f in feats}
        fmap_base = {}
        for f in feats:
            fmap_base.setdefault((base(f.get('name','')), f.get('level')), []).append(f)
        orphanT_exact = []
        orphanT_base = []
        rankmis = []
        for r in rows:
            lv = r.get('level')
            for tr in r.get('traits') or []:
                nm = tr.get('name') if isinstance(tr, dict) else tr
                rk = tr.get('rank') if isinstance(tr, dict) else None
                f = fmap_exact.get((nm, lv))
                if f is None:
                    fb = fmap_base.get((base(nm), lv))
                    if not fb:
                        orphanT_exact.append((lv, nm, rk))
                        orphanT_base.append((lv, nm, rk))
                    else:
                        orphanT_exact.append((lv, nm, rk))
                        for ff in fb:
                            if (ff.get('rank') or None) != (rk or None):
                                rankmis.append((lv, nm, rk, ff.get('name'), ff.get('rank')))
                else:
                    if (f.get('rank') or None) != (rk or None):
                        rankmis.append((lv, nm, rk, f.get('name'), f.get('rank')))
        trait_keys = set()
        for r in rows:
            for tr in r.get('traits') or []:
                nm = tr.get('name') if isinstance(tr, dict) else tr
                if (r.get('level'), nm) in trait_keys:
                    struct.append(f'duplicate trait {r.get("level")}/{nm}')
                trait_keys.add((r.get('level'), nm))
        seenf = set()
        orphanF = []
        for f in feats:
            key = (f.get('level'), f.get('name'))
            if key in seenf:
                struct.append(f'duplicate feature {key}')
            seenf.add(key)
            if key not in trait_keys:
                orphanF.append(key)
            if not (f.get('text') or '').strip():
                struct.append(f'empty feature text {key}')
        # skills structure
        sk_names = []
        for i, sk in enumerate(skills):
            nm = sk.get('name')
            if not nm:
                struct.append(f'skill {i} no name')
            sk_names.append((sk.get('level'), nm))
            for k in ('action','cost','range','area','target','duration'):
                v = sk.get(k)
                if isinstance(v, str) and len(v) > 80:
                    struct.append(f'skill {nm} {k} suspiciously long: {v[:50]}')
        if len(sk_names) != len(set(map(str, sk_names))):
            struct.append('duplicate skill (level,name)')
        # ref / notes / regex
        refs = []
        def walk_keys(obj, pth):
            if isinstance(obj, dict):
                for k, v in obj.items():
                    if k == 'ref':
                        refs.append((pth + '.' + k, v))
                    walk_keys(v, pth + '.' + k)
            elif isinstance(obj, list):
                for i, v in enumerate(obj):
                    walk_keys(v, f'{pth}[{i}]')
        walk_keys(d, '$')
        notes_ok = d.get('notes') == []
        rx_hits = []
        def walk_str(obj, pth):
            if isinstance(obj, str):
                for m in REGEX.finditer(obj):
                    rx_hits.append((pth, m.group(0), obj[max(0,m.start()-20):m.end()+20]))
            elif isinstance(obj, dict):
                for k, v in obj.items():
                    walk_str(v, pth + '.' + k)
            elif isinstance(obj, list):
                for i, v in enumerate(obj):
                    walk_str(v, f'{pth}[{i}]')
        walk_str(d, '$')
        # check / render status
        try:
            cp = subprocess.run([sys.executable, os.path.join(ROOT,'build','check_resource_json.py'), path], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=120)
            check_out = (cp.stdout + cp.stderr).strip().replace('\n', ' | ')
            check_ok = cp.returncode == 0
        except Exception as e:
            check_out = f'ERR {e}'
            check_ok = False

        # counts
        n_traits = sum(len(r.get('traits') or []) for r in rows)
        summ_len = len(d.get('summary') or '')
        stat = dict(file=fid, blocks=len(blocks), strays=len(strays), levels=len(rows), traits=n_traits,
                    features=len(feats), skills=len(skills), attachments=len(atts), prose=len(prose_secs),
                    summary_chars=summ_len, pieces=len(pieces), paras=npara)
        summary.append(stat)
        grand['blocks'] += len(blocks); grand['strays'] += len(strays); grand['levels'] += len(rows)
        grand['traits'] += n_traits; grand['features'] += len(feats); grand['skills'] += len(skills)
        grand['att'] += len(atts); grand['prose'] += len(prose_secs); grand['summary_chars'] += summ_len
        grand['pieces'] += len(pieces)
        grand['para_bad'] += len(para_bad); grand['prefix_bad'] += len(prefix_bad)
        grand['check_pass'] += 1 if check_ok else 0; grand['check_fail'] += 0 if check_ok else 1
        grand['ref'] += len(refs); grand['notes_bad'] += 0 if notes_ok else 1; grand['regex'] += len(rx_hits)

        P('=' * 30 + f' {fid} ' + '=' * 30)
        P(f'source={d.get("source")!r} name={d.get("name")!r} essence={d.get("essence")!r} prerequisite={d.get("prerequisite")!r} oncePrice={d.get("oncePrice")!r}')
        P(f'blocks={len(blocks)} strays={len(strays)} strays_text={[t[:30] for _n,t in strays]}')
        P(f'levels={len(rows)} traits={n_traits} features={len(feats)} skills={len(skills)} att={len(atts)} prose={len(prose_secs)} summary_chars={summ_len}')
        P(f'level labels/prices: {[(r.get("level"), r.get("label"), r.get("price"), r.get("pool")) for r in rows]}')
        P(f'check_ok={check_ok}: {check_out[:200]}')
        P(f'notes_ok={notes_ok} notes={d.get("notes")!r} refs={refs} regex_hits={len(rx_hits)}')
        for h in rx_hits[:20]:
            P(f'   REGEX {h}')
        P(f'para_bad={len(para_bad)} prefix_or_ws_bad={len(prefix_bad)}')
        for x in para_bad:
            P(f'   PARA_BAD {x[0]} :: {x[1]!r}')
        for x in prefix_bad:
            P(f'   PREFIX_BAD {x[0]} [{x[1]}] :: {x[2]!r}')
        P(f'coverage_residuals={len(residuals)}')
        for x in residuals:
            P(f'   RESID {x[0]} :: raw={x[1]!r} || subst={x[2]!r}')
        P(f'struct_issues={len(struct)} orphanT_exact={len(orphanT_exact)} orphanT_base={len(orphanT_base)} rankmis={len(rankmis)} orphanF={len(orphanF)}')
        for x in struct: P(f'   STRUCT {x}')
        for x in orphanT_exact: P(f'   ORPHAN_T_EXACT {x}')
        for x in orphanT_base: P(f'   ORPHAN_T_BASE {x}')
        for x in rankmis: P(f'   RANKMIS {x}')
        P(f'   orphanF(list)={orphanF}')
        P('')
    P('#' * 20 + ' GRAND ' + '#' * 20)
    P(json.dumps(grand, ensure_ascii=False))
    P('TABLE')
    for s in summary:
        P(json.dumps(s, ensure_ascii=False))
    out = '\n'.join(lines)
    io.open(os.path.join(ROOT, 'work', 'rules-research', '_rx8_audit_out.txt'), 'w', encoding='utf-8').write(out)
    print('written', len(lines), 'lines')

if __name__ == '__main__':
    main()
