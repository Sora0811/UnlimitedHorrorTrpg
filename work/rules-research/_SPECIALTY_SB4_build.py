# -*- coding: utf-8 -*-
"""專長 SB4（輪迴隊專長 30 條；無 REG，一頁一專長）。

名單見 _SPECIALTY_REMAIN_BATCHES.md 的 SB4（輪迴隊專長剩餘 30 條）。
原檔 `資源/專長/輪迴隊專長` 共 308 blocks：1–5 為類別共同規則，6–14 為 pilot
「能量池強化」，15–308 即本批 30 條；名單之外原檔無剩餘條目。

玩家文字一律取自原文 blocks（build.rule_digest.parse_blocks）；md-v2 僅互證。
等級只建原文實際標註的「N 級」（不是標題括弧的範圍）；價格一律 null。
原文非分級小標（如「特殊：」「選開：」）依原文順序放 prose；級內未加欄位前綴的
接續段落歸入該級；只去欄位前綴（條名／前提／描述／效果／特殊／選開），不改字。
"""
import io
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R  # noqa: E402
import check_resource_json as C  # noqa: E402

SRC = '資源/專長/'
REL = '輪迴隊專長'
OUT_DIR = os.path.join(ROOT, 'data', 'specialty')
SAMPLE_DIR = os.path.join(ROOT, 'reader', 'samples')

BAD_RE = re.compile(
    r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG')
LEVEL_RE = re.compile(r'^(\d+)\s*級\s*[：:]\s*(.*)$')
PREREQ_RE = re.compile(r'^(先決條件|前提)\s*[：:]\s*(.*)$')
FIELD_RE = re.compile(r'^(特殊|選開)\s*[：:]\s*(.*)$')
BODY_PREFIX_RE = re.compile(r'^(效果|描述)\s*[：:]\s*(.*)$')
SEP_RE = re.compile(r'^=+$')

# blocks 以 1 起算；range 為此條目在原文檔中的全部 blocks（含標題、前提、分級、尾段）。
# want_levels 為原文實際標註的級（依序）；want_prose 為原文非分級小標（依序）。
SPECS = [
    dict(name='屠龍騎士', blocks=range(15, 19), want_levels=['3']),
    dict(name='除魔獵人', blocks=range(19, 25), want_levels=['3']),
    dict(name='百戰英雄', blocks=range(25, 29), want_levels=['3']),
    dict(name='守護戰士', blocks=range(29, 41), want_levels=['1', '2', '3', '4', '5']),
    dict(name='變形大師', blocks=range(41, 49), want_levels=['1', '2', '3']),
    dict(name='黑夜', blocks=range(49, 57), want_levels=['2', '3', '4']),
    dict(name='燈塔', blocks=range(57, 65), want_levels=['2', '3', '4']),
    dict(name='盤旋', blocks=range(65, 71), want_levels=['1', '2']),
    dict(name='極限駕駛', blocks=range(71, 88), want_levels=['1', '2', '3', '4', '5']),
    dict(name='施法天才', blocks=range(88, 92), want_levels=['3']),
    dict(name='鐵布衫', blocks=range(92, 100), want_levels=['1', '2', '3']),
    dict(name='咬劍', blocks=range(100, 105), want_levels=['2']),
    dict(name='獵鷹神射手', blocks=range(105, 117), want_levels=['2', '3', '4'],
         want_prose=['說明']),
    dict(name='炮術', blocks=range(117, 130), want_levels=['1', '2', '3', '4', '5'],
         want_prose=['說明']),
    dict(name='巨人戰士', blocks=range(130, 142), want_levels=['1', '2', '3', '4', '5']),
    dict(name='無畏先鋒戰法', blocks=range(142, 157), want_levels=['2', '3', '4', '5'],
         want_prose=['說明']),
    dict(name='竊心者', blocks=range(157, 166), want_levels=['3', '4', '5'],
         want_prose=['說明']),
    dict(name='狂野法術', blocks=range(166, 174), want_levels=['1', '2', '3']),
    dict(name='自然魔法', blocks=range(174, 185), want_levels=['1', '2', '3', '4'],
         want_prose=['說明']),
    dict(name='重劍劍法', blocks=range(185, 204), want_levels=['1', '2', '3', '4', '5'],
         want_prose=['說明']),
    dict(name='多武器戰鬥', blocks=range(204, 215), want_levels=['2', '3', '4'],
         want_prose=['特殊']),
    dict(name='寰宇行者', blocks=range(215, 221), want_levels=['10']),
    dict(name='魔眼使', blocks=range(221, 229), want_levels=['1', '2', '3']),
    dict(name='強者炫招', blocks=range(229, 247), want_levels=['1', '2']),
    dict(name='決鬥大師', blocks=range(247, 259), want_levels=['1', '2', '3', '4', '5']),
    dict(name='無敵鐵拳', blocks=range(259, 269), want_levels=['1', '2', '3'],
         want_prose=['說明', '選開']),
    dict(name='鷹爪力', blocks=range(269, 280), want_levels=['1', '2', '3', '4'],
         want_prose=['說明']),
    dict(name='一指禪', blocks=range(280, 291), want_levels=['1', '2', '3', '4'],
         want_prose=['說明']),
    dict(name='鐵砂掌', blocks=range(291, 302), want_levels=['1', '2', '3', '4'],
         want_prose=['說明']),
    dict(name='肌肉大猩猩', blocks=range(302, 309), want_levels=['2', '3']),
]


def clean_line(raw):
    """去頭尾空白；去原檔頁分隔 `=====`（獨立行或黏在句尾）。"""
    s = raw.strip()
    if SEP_RE.match(s):
        return ''
    if s.endswith('='):
        s = re.sub(r'[\s=]+$', '', s).rstrip()
    return s


def heading_rest_ok(rest):
    """條名後的標題餘部只應是「（範圍）」與冒號。"""
    if not rest:
        return True
    return bool(re.match(r'^[\s：:]*(?:[（(][^）)]*[）)])?\s*[：:]?\s*$', rest))


def build(spec):
    blocks = R.parse_blocks(SRC + REL)
    nos = list(spec['blocks'])
    coverage = {}

    def mark(no, dest):
        coverage.setdefault(no, [])
        if dest not in coverage[no]:
            coverage[no].append(dest)

    lines = []
    for no in nos:
        for raw in blocks[no - 1][2].split('\n'):
            s = clean_line(raw)
            if s:
                lines.append((no, s))
    assert lines, spec['name']

    # 標題段
    no0, head = lines[0]
    assert head.startswith(spec['name']), (spec['name'], head)
    rest = head[len(spec['name']):]
    assert heading_rest_ok(rest), (spec['name'], head)
    mark(no0, 'name')

    prereq = None
    sections = []
    current = None  # 目前接續段落要併入的 row 或 prose section
    current_kind = None
    i = 1
    while i < len(lines):
        no, s = lines[i]
        m = LEVEL_RE.match(s)
        if m:
            num, rest = m.group(1), m.group(2).strip()
            label = s.strip()
            if not rest:
                label = re.sub(r'\s*[：:]\s*$', '', label).strip()
            row = {
                'level': num,
                'label': label,
                'price': None,
                'pool': None,
                'trees': [],
                'traits': [],
                'special': None,
                'parts': [],
            }
            if sections and sections[-1]['kind'] == 'levels':
                sections[-1]['rows'].append(row)
            else:
                sections.append({'kind': 'levels', 'title': '主體等級', 'rows': [row]})
            current, current_kind = row, 'level'
            mark(no, 'level ' + num)
            i += 1
            continue
        m = FIELD_RE.match(s)
        if m:
            sec = {'kind': 'prose', 'title': m.group(1),
                   'parts': [m.group(2).strip()] if m.group(2).strip() else []}
            sections.append(sec)
            current, current_kind = sec, 'prose'
            mark(no, 'prose ' + m.group(1))
            i += 1
            continue
        m = PREREQ_RE.match(s)
        if m and prereq is None and not sections and current is None:
            v = m.group(2).strip()
            prereq = None if v == '無' else v
            mark(no, 'prerequisite')
            i += 1
            continue
        m = BODY_PREFIX_RE.match(s)
        if m:
            s = m.group(2).strip()
        if current is None:
            sec = {'kind': 'prose', 'title': '說明', 'parts': []}
            sections.append(sec)
            current, current_kind = sec, 'prose'
        if current_kind == 'level':
            current['parts'].append(s)
            mark(no, 'level ' + current['level'])
        else:
            current['parts'].append(s)
            mark(no, 'prose ' + current['title'])
        i += 1

    # 收尾：levels row 成形、prose parts 合併
    out_sections = []
    for sec in sections:
        if sec['kind'] == 'levels':
            rows = []
            for row in sec['rows']:
                assert row['parts'], (spec['name'], row['label'])
                rows.append({
                    'level': row['level'],
                    'label': row['label'],
                    'price': None,
                    'pool': None,
                    'trees': [],
                    'traits': [],
                    'special': None,
                    'text': '\n\n'.join(row['parts']),
                })
            assert len(set(r['level'] for r in rows)) == len(rows), spec['name']
            out_sections.append({'kind': 'levels', 'title': sec['title'], 'rows': rows})
        else:
            assert sec['parts'] and all(sec['parts']), (spec['name'], sec['title'])
            out_sections.append({'kind': 'prose', 'title': sec['title'],
                                 'text': '\n\n'.join(sec['parts'])})

    got_levels = [r['level'] for sec in out_sections if sec['kind'] == 'levels'
                  for r in sec['rows']]
    assert got_levels == spec['want_levels'], (spec['name'], got_levels, spec['want_levels'])
    got_prose = [sec['title'] for sec in out_sections if sec['kind'] == 'prose']
    assert got_prose == spec.get('want_prose', []), (spec['name'], got_prose)
    assert set(coverage) == set(nos), (spec['name'], set(nos) - set(coverage))

    data = {
        'schema': 'uhtrpg-resource/1',
        'id': 'specialty_' + spec['name'],
        'type': '專長',
        'name': spec['name'],
        'source': '資源/專長/' + REL,
        'category': '輪迴隊專長',
        'subcategory': None,
        'essence': None,
        'prerequisite': prereq,
        'oncePrice': None,
        'summary': '',
        'sections': out_sections,
        'notes': [],
    }
    return data, coverage


def iter_strings(obj, path=''):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from iter_strings(v, path + '.' + str(k))
    elif isinstance(obj, list):
        for idx, v in enumerate(obj):
            yield from iter_strings(v, '%s[%d]' % (path, idx))


def find_keys(obj, key, path=''):
    hits = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == key:
                hits.append(path + '.' + k)
            hits.extend(find_keys(v, key, path + '.' + str(k)))
    elif isinstance(obj, list):
        for idx, v in enumerate(obj):
            hits.extend(find_keys(v, key, '%s[%d]' % (path, idx)))
    return hits


def player_texts(data):
    for sec in data['sections']:
        if sec['kind'] == 'levels':
            for row in sec['rows']:
                yield row['text']
        elif sec['kind'] == 'prose':
            yield sec['text']


def norm_ws(text):
    return re.sub(r'\s+', ' ', text).strip()


def output_stem(data):
    # 與 render_resource.py 一致：id 中的 / 在檔名替換為 __。
    return data['id'].replace('/', '__')


def validate(spec, data, path):
    errs, info = C.check(path)
    assert not errs, (path, errs)

    assert not find_keys(data, 'ref'), find_keys(data, 'ref')
    assert data['notes'] == []
    assert data['oncePrice'] is None
    assert data['essence'] is None
    assert 'prerequisite' in data
    for sec in data['sections']:
        if sec['kind'] == 'levels':
            for row in sec['rows']:
                assert row['price'] is None, row
    assert data['category'] == '輪迴隊專長'
    assert data['subcategory'] is None
    assert data['summary'] == ''

    bad = [(p, t) for p, t in iter_strings(data) if BAD_RE.search(t)]
    assert not bad, bad

    blocks = R.parse_blocks(SRC + REL)
    originals = [norm_ws(blocks[n - 1][2]) for n in spec['blocks']]
    for text in player_texts(data):
        for para in text.split('\n\n'):
            para = norm_ws(para)
            assert para and any(para in orig for orig in originals), (spec['name'], para[:80])

    env = dict(os.environ)
    env['PYTHONIOENCODING'] = 'utf-8'
    proc = subprocess.run(
        [sys.executable, os.path.join(ROOT, 'build', 'render_resource.py'), path],
        capture_output=True, text=True, encoding='utf-8', env=env)
    assert proc.returncode == 0, proc.stderr
    assert 'rendered' in proc.stdout, proc.stdout
    sample = os.path.join(SAMPLE_DIR, output_stem(data) + '.html')
    assert os.path.isfile(sample), sample

    return info, proc.stdout.strip()


def dump(path, data):
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


def compact_coverage(coverage):
    out = []
    for no in sorted(coverage):
        dests = []
        for d in coverage[no]:
            if not dests or dests[-1] != d:
                dests.append(d)
        out.append('%d=%s' % (no, '+'.join(dests)))
    return '; '.join(out)


def main():
    assert len(SPECS) == 30, len(SPECS)
    os.makedirs(OUT_DIR, exist_ok=True)
    total_levels = total_prose = total_blocks = 0
    for spec in SPECS:
        data, coverage = build(spec)
        path = os.path.join(OUT_DIR, output_stem(data) + '.json')
        dump(path, data)
        info, rendered = validate(spec, data, path)
        rows = [r for sec in data['sections'] if sec['kind'] == 'levels'
                for r in sec['rows']]
        labels = [r['label'] for r in rows]
        nblocks = len(list(spec['blocks']))
        total_levels += info['levels']
        total_prose += info['prose']
        total_blocks += nblocks
        print('OK | %s | check=PASS | %s | levels=%d %s | prose=%d | blocks=%d/%d | regex=0 | ref=0 | notes=[]' % (
            data['id'], rendered, info['levels'], labels, info['prose'], nblocks, nblocks))
        print('   prerequisite=%r | COVERAGE %s' % (data['prerequisite'], compact_coverage(coverage)))
    print('TOTAL files=%d levels=%d prose=%d blocks=%d' % (len(SPECS), total_levels, total_prose, total_blocks))


if __name__ == '__main__':
    main()
