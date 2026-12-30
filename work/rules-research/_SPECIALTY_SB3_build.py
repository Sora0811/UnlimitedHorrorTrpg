# -*- coding: utf-8 -*-
"""專長 SB3（戰鬥系專長 33 條＋名單外原檔其餘 4 條＝37 條；無 REG，一頁一專長）。

初版名單 33 條（見 _SPECIALTY_REMAIN_BATCHES.md）；原檔 `資源/專長/戰鬥系專長`
除 pilot「暗器大師」外尚有 4 條不在名單：劍擊 / 中華劍術、精通虛招、狙擊大師、
重甲大師。依「原文 blocks 為準、列表有漏回報或補做」一併補做（報告列明）。

玩家文字一律取自原文 blocks（build.rule_digest.parse_blocks）；md-v2 僅互證。
等級只建原文實際標註的「N 級」（不是標題括弧的範圍）；雙武器戰鬥標題（1~4）
但原文實有 5 級，仍建 5 級。價格一律 null（oncePrice:null、rows.price:null），
不寫任何 XP／點數換算。

結構：部分條目把多個欄位塞在同一 block 的同一行（`<br>`），例如
「刀術（ 1~5 ）：／前提／限制／1 級：…」、「5級：鐵壁與獠牙／引言」。
本 script 以「行」為最小單位拆欄，並記錄每個 block 的所有去處（coverage）。
玩家文字只去欄位前綴：條名／「前提：」「先決條件：」／「描述：」「效果：」／
「特殊：」，以及原檔的頁分隔 `=====` 雜訊；不改字、異體、錯字、標點、全半角。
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
REL = '戰鬥系專長'
OUT_DIR = os.path.join(ROOT, 'data', 'specialty')
SAMPLE_DIR = os.path.join(ROOT, 'reader', 'samples')

BAD_RE = re.compile(
    r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG')
LEVEL_RE = re.compile(r'^(\d+)\s*級\s*[：:]\s*(.*)$')
PREREQ_RE = re.compile(r'^(先決條件|前提)\s*[：:]\s*(.*)$')
LEVEL_PREFIX_RE = re.compile(r'^(描述|效果)\s*[：:]\s*(.*)$')
SPECIAL_RE = re.compile(r'^特殊\s*[：:]\s*(.*)$')
SEP_RE = re.compile(r'^=+$')

# blocks 以 1 起算；range 為此條目在原文檔中的全部 blocks（含標題、前提、分級、尾段）。
# listed=False 為名單 33 條之外、原檔其餘條目（補做）。
SPECS = [
    dict(name='鞭撻', blocks=range(14, 32)),
    dict(name='撥擋飛箭', blocks=range(32, 35)),
    dict(name='長槍騎士', blocks=range(35, 43)),
    dict(name='刀術', blocks=range(43, 53)),
    dict(name='德國雙手劍', blocks=range(53, 71)),
    dict(name='俄羅斯軍刀術', blocks=range(71, 86)),
    dict(name='戰斧士', blocks=range(86, 104)),
    dict(name='弓箭手', blocks=range(104, 122)),
    dict(name='KungFu', blocks=range(122, 140)),
    dict(name='棍術', blocks=range(140, 159)),
    dict(name='火力手', blocks=range(159, 177)),
    dict(name='槍刃作戰', blocks=range(177, 194)),
    dict(name='劍盾戰鬥', blocks=range(194, 207)),
    dict(name='精通盾擊', blocks=range(224, 230)),
    dict(name='巨武戰士', blocks=range(252, 267)),
    dict(name='盲鬥', blocks=range(267, 269)),
    dict(name='炮擊大師', blocks=range(269, 283)),
    dict(name='騎乘', blocks=range(283, 289)),
    dict(name='槍法', blocks=range(289, 296)),
    dict(name='擒拿', blocks=range(296, 313)),
    dict(name='輕靈戰士', blocks=range(313, 324)),
    dict(name='掃堂腿', blocks=range(335, 337)),
    dict(name='閃避與格擋', blocks=range(337, 349)),
    dict(name='雙槍射擊', blocks=range(349, 367)),
    dict(name='雙武器戰鬥', blocks=range(367, 385)),
    dict(name='霰彈槍', blocks=range(385, 398)),
    dict(name='寓守於攻', blocks=range(398, 400)),
    dict(name='精通擊落武器', blocks=range(400, 402)),
    dict(name='精通拌摔', blocks=range(402, 404)),
    dict(name='戰鬥射術', blocks=range(404, 417)),
    dict(name='重武器投擲專家', blocks=range(417, 431)),
    dict(name='西部牛仔（Cowboy）', blocks=range(431, 445)),
    dict(name='黃銅硬幣', blocks=range(445, 461)),
    # ↓ 名單外、原檔其餘 4 條（補做）
    dict(name='劍擊 / 中華劍術', blocks=range(207, 224), listed=False),
    dict(name='精通虛招', blocks=range(230, 234), listed=False),
    dict(name='狙擊大師', blocks=range(234, 252), listed=False),
    dict(name='重甲大師', blocks=range(324, 335), listed=False),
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
    seen_prereq = False
    level = None
    levels = []
    prose_special = []
    pre_prose = []
    i = 1
    while i < len(lines):
        no, s = lines[i]
        m = LEVEL_RE.match(s)
        if m:
            num, rest = m.group(1), m.group(2).strip()
            label = s.strip()
            if not rest:
                label = re.sub(r'\s*[：:]\s*$', '', label)
            level = {
                'level': num,
                'label': label,
                'price': None,
                'pool': None,
                'trees': [],
                'traits': [],
                'special': None,
                'parts': [],
            }
            levels.append(level)
            mark(no, 'level ' + num)
            i += 1
            continue
        m = SPECIAL_RE.match(s)
        if m:
            level = None
            prose_special.append(m.group(1).strip())
            mark(no, 'prose 特殊')
            i += 1
            continue
        m = PREREQ_RE.match(s)
        if m and not seen_prereq:
            seen_prereq = True
            v = m.group(2).strip()
            prereq = None if v == '無' else v
            mark(no, 'prerequisite')
            i += 1
            continue
        m = LEVEL_PREFIX_RE.match(s)
        if m:
            s = m.group(2).strip()
        if level is not None:
            level['parts'].append(s)
            mark(no, 'level ' + level['level'])
        else:
            pre_prose.append(s)
            mark(no, 'prose 說明')
        i += 1

    assert levels, spec['name']
    rows = []
    for lv in levels:
        assert lv['parts'], (spec['name'], lv['label'])
        rows.append({
            'level': lv['level'],
            'label': lv['label'],
            'price': None,
            'pool': None,
            'trees': [],
            'traits': [],
            'special': None,
            'text': '\n\n'.join(lv['parts']),
        })
    assert len(set(r['level'] for r in rows)) == len(rows), spec['name']
    assert set(coverage) == set(nos), (spec['name'], set(nos) - set(coverage), coverage)

    sections = []
    if pre_prose:
        sections.append({'kind': 'prose', 'title': '說明', 'text': '\n\n'.join(pre_prose)})
    sections.append({'kind': 'levels', 'title': '主體等級', 'rows': rows})
    if prose_special:
        sections.append({'kind': 'prose', 'title': '特殊', 'text': '\n\n'.join(prose_special)})

    data = {
        'schema': 'uhtrpg-resource/1',
        'id': 'specialty_' + spec['name'],
        'type': '專長',
        'name': spec['name'],
        'source': '資源/專長/' + REL,
        'category': '戰鬥專長',
        'subcategory': None,
        'essence': None,
        'prerequisite': prereq,
        'oncePrice': None,
        'summary': '',
        'sections': sections,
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
    for sec in data['sections']:
        if sec['kind'] == 'levels':
            for row in sec['rows']:
                assert row['price'] is None, row
    assert data['category'] == '戰鬥專長'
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
    assert len(SPECS) == 37, len(SPECS)
    os.makedirs(OUT_DIR, exist_ok=True)
    total_levels = total_prose = total_blocks = 0
    for spec in SPECS:
        data, coverage = build(spec)
        path = os.path.join(OUT_DIR, output_stem(data) + '.json')
        dump(path, data)
        info, rendered = validate(spec, data, path)
        rows = [r for sec in data['sections'] if sec['kind'] == 'levels'
                for r in sec['rows']]
        labels = [r['level'] + '：' + r['label'] for r in rows]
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
