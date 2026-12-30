# -*- coding: utf-8 -*-
"""SB1（無 REG，一頁一專長）：29 條 → data/specialty/*.json + reader/samples/*.html

玩家文字一律取自原文 blocks（build.rule_digest.parse_blocks），md-v2 僅互證。
等級只建原文實際標註的級（標題括弧只是可購範圍）；不寫價格（price 全 null）。

原文偶把標題／前提／多級標題塞在同一 <p> 內（以 <br> 分行），因此以「行」為
單位解析：同一 block 內的一般正文行合併為單空格，跨 block 的正文以空行分段。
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
OUT_DIR = os.path.join(ROOT, 'data', 'specialty')
SAMPLE_DIR = os.path.join(ROOT, 'reader', 'samples')

BAD_RE = re.compile(
    r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG')
LEVEL_RE = re.compile(r'^(\d+)\s*級\s*[：:]\s*(.*)$')
PREREQ_RE = re.compile(r'^(前提|先決條件)\s*[：:]\s*(.*)$')
PROSE_RE = re.compile(r'^(特殊|注)\s*[：:]\s*(.*)$')

# blocks 以 1 起算；range 為此條目在原文檔中的全部 blocks（含標題、前提、分級、尾段）
# named_levels=True：分級標題帶級名（如「1 級：求生專家」），標題全文作 label。
SPECS = [
    # 建卡專長 4
    dict(name='巨大身材', rel='建卡專長', category='建卡專長', subcategory=None,
         blocks=range(21, 25), want_levels=['2']),
    dict(name='靈異第六感', rel='建卡專長', category='建卡專長', subcategory=None,
         blocks=range(25, 28), want_levels=['2']),
    dict(name='傾城之貌', rel='建卡專長', category='建卡專長', subcategory=None,
         blocks=range(28, 40), want_levels=['1', '2', '3', '4']),
    dict(name='狼孩 / 人猿泰山', rel='建卡專長', category='建卡專長', subcategory=None,
         blocks=range(40, 42), want_levels=['3']),

    # 互動系 7
    dict(name='鼓舞士氣', rel='互動系專長', category='一般專長', subcategory='互動系',
         blocks=range(9, 17), want_levels=['1', '2', '3']),
    dict(name='酒吧蒼蠅', rel='互動系專長', category='一般專長', subcategory='互動系',
         blocks=range(17, 25), want_levels=['1', '2', '3']),
    dict(name='魔鬼律師', rel='互動系專長', category='一般專長', subcategory='互動系',
         blocks=range(29, 38), want_levels=['1', '2', '3']),
    dict(name='千面人', rel='互動系專長', category='一般專長', subcategory='互動系',
         blocks=range(38, 46), want_levels=['1', '2', '3']),
    dict(name='聽我怒吼', rel='互動系專長', category='一般專長', subcategory='互動系',
         blocks=range(46, 54), want_levels=['1', '2', '3']),
    dict(name='馴獸師', rel='互動系專長', category='一般專長', subcategory='互動系',
         blocks=range(54, 62), want_levels=['1', '2', '3']),
    dict(name='幽默（誤）大師', rel='互動系專長', category='一般專長', subcategory='互動系',
         blocks=range(62, 71), want_levels=['1', '2', '3']),

    # 心智系 6
    dict(name='爆破專家', rel='心智系專長', category='一般專長', subcategory='心智系',
         blocks=range(1, 12), want_levels=['1', '2', '3'], named_levels=True),
    dict(name='程序猿', rel='心智系專長', category='一般專長', subcategory='心智系',
         blocks=range(12, 16), want_levels=['1', '2']),
    dict(name='廣博知識', rel='心智系專長', category='一般專長', subcategory='心智系',
         blocks=range(28, 32), want_levels=['2']),
    dict(name='回春妙手', rel='心智系專長', category='一般專長', subcategory='心智系',
         blocks=range(32, 41), want_levels=['1', '2', '3']),
    dict(name='冥想', rel='心智系專長', category='一般專長', subcategory='心智系',
         blocks=range(41, 47), want_levels=['1', '2', '3']),
    dict(name='語言', rel='心智系專長', category='一般專長', subcategory='心智系',
         blocks=range(47, 50), want_levels=['1', '2', '3', '4', '5']),

    # 生理系 12
    dict(name='鋼鐵胃袋', rel='生理系專長', category='一般專長', subcategory='生理系',
         blocks=range(5, 10), want_levels=['3']),
    dict(name='荒野求生', rel='生理系專長', category='一般專長', subcategory='生理系',
         blocks=range(10, 21), want_levels=['1', '2', '3'], named_levels=True),
    dict(name='即時備戰', rel='生理系專長', category='一般專長', subcategory='生理系',
         blocks=range(21, 30), want_levels=['1', '2', '3']),
    dict(name='健步如飛', rel='生理系專長', category='一般專長', subcategory='生理系',
         blocks=range(30, 38), want_levels=['1', '2', '3']),
    dict(name='精通先攻', rel='生理系專長', category='一般專長', subcategory='生理系',
         blocks=range(38, 46), want_levels=['1', '2', '3']),
    dict(name='警覺', rel='生理系專長', category='一般專長', subcategory='生理系',
         blocks=range(46, 54), want_levels=['1', '2', '3']),
    dict(name='空空妙手', rel='生理系專長', category='一般專長', subcategory='生理系',
         blocks=range(54, 60), want_levels=['2', '3']),
    dict(name='強健背肌', rel='生理系專長', category='一般專長', subcategory='生理系',
         blocks=range(60, 66), want_levels=['1', '2']),
    dict(name='忍耐力', rel='生理系專長', category='一般專長', subcategory='生理系',
         blocks=range(74, 82), want_levels=['1', '2', '3']),
    dict(name='特技駕駛', rel='生理系專長', category='一般專長', subcategory='生理系',
         blocks=range(94, 98), want_levels=['3']),
    dict(name='死硬', rel='生理系專長', category='一般專長', subcategory='生理系',
         blocks=range(98, 110), want_levels=['1', '2', '3', '4', '5']),
    dict(name='武器嫺熟', rel='生理系專長', category='一般專長', subcategory='生理系',
         blocks=range(110, 114), want_levels=['2']),
]


def strip_prefix(text, pattern):
    m = pattern.match(text)
    assert m, (pattern.pattern, text)
    return m.group(2).strip(), text[m.end():].strip()


def join_level_parts(parts):
    """同 block 的正文行以單空格接續；不同 block 之間以空行分段。"""
    groups = []
    for no, text in parts:
        if groups and groups[-1][0] == no:
            groups[-1][1].append(text)
        else:
            groups.append([no, [text]])
    return '\n\n'.join(' '.join(texts) for _, texts in groups)


def build(spec):
    blocks = R.parse_blocks(SRC + spec['rel'])
    nos = list(spec['blocks'])
    coverage = {}
    lines = []
    for no in nos:
        raw = blocks[no - 1][2]
        block_lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]
        assert block_lines, (spec['name'], no)
        for ln in block_lines:
            lines.append((no, ln))

    assert lines, spec['name']
    no0, title = lines[0]
    assert title.startswith(spec['name']), (spec['name'], title)
    coverage.setdefault(no0, []).append('name')
    i = 1

    prereq = None
    if i < len(lines) and PREREQ_RE.match(lines[i][1]):
        no, raw = lines[i]
        rest, _tail = strip_prefix(raw, PREREQ_RE)
        assert not _tail, (spec['name'], raw)
        prereq = None if rest == '無' else rest
        coverage.setdefault(no, []).append('prerequisite')
        i += 1

    levels = []
    level_text_parts = {}
    prose = {}
    prose_order = []
    current = None

    while i < len(lines):
        no, raw = lines[i]
        lm = LEVEL_RE.match(raw)
        pm = PROSE_RE.match(raw)

        if lm:
            num, rest = lm.group(1), lm.group(2).strip()
            head = raw[:lm.start(2)].rstrip()
            if spec.get('named_levels'):
                assert rest, (spec['name'], raw)
                label = raw.strip()
                text_parts = []
            else:
                label = re.sub(r'\s*[：:]\s*$', '', head).strip()
                text_parts = [(no, rest)] if rest else []
            levels.append({
                'level': num,
                'label': label,
                'price': None,
                'pool': None,
                'trees': [],
                'traits': [],
                'special': None,
                'text': '',
            })
            level_text_parts[num] = text_parts
            coverage.setdefault(no, []).append('level ' + num)
            current = ('level', num)

        elif pm:
            title_pm, text = pm.group(1), pm.group(2).strip()
            if title_pm not in prose:
                prose[title_pm] = []
                prose_order.append(title_pm)
            prose[title_pm].append(text)
            coverage.setdefault(no, []).append('prose ' + title_pm)
            current = ('prose', title_pm)

        else:
            assert current is not None, (spec['name'], raw)
            if current[0] == 'level':
                level_text_parts[current[1]].append((no, raw))
                coverage.setdefault(no, []).append('level ' + current[1])
            else:
                # 極少見：前綴後的續行；併入該 prose 的最後一段。
                prose[current[1]][-1] = (prose[current[1]][-1] + ' ' + raw).strip()
                coverage.setdefault(no, []).append('prose ' + current[1])
        i += 1

    got_levels = [r['level'] for r in levels]
    assert got_levels == spec['want_levels'], (spec['name'], got_levels, spec['want_levels'])
    assert len(got_levels) == len(set(got_levels)), got_levels
    for row in levels:
        row['text'] = join_level_parts(level_text_parts[row['level']])
        assert row['label'] and row['text'], (spec['name'], row)

    assert set(coverage) == set(nos), (spec['name'], set(nos) - set(coverage))

    sections = []
    if levels:
        sections.append({'kind': 'levels', 'title': '主體等級', 'rows': levels})
    for title_pm in prose_order:
        text = '\n\n'.join(prose[title_pm])
        assert text.strip(), (spec['name'], title_pm)
        sections.append({'kind': 'prose', 'title': title_pm, 'text': text})
    assert sections, spec['name']

    data = {
        'schema': 'uhtrpg-resource/1',
        'id': 'specialty_' + spec['name'],
        'type': '專長',
        'name': spec['name'],
        'source': '資源/專長/' + spec['rel'],
        'category': spec['category'],
        'subcategory': spec['subcategory'],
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
    assert data['category'] == spec['category']
    assert data['subcategory'] == spec['subcategory']

    bad = [(p, t) for p, t in iter_strings(data) if BAD_RE.search(t)]
    assert not bad, bad

    blocks = R.parse_blocks(SRC + spec['rel'])
    originals = [norm_ws(blocks[n - 1][2]) for n in spec['blocks']]
    for text in player_texts(data):
        for para in text.split('\n\n'):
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
    assert len(SPECS) == 29, len(SPECS)
    os.makedirs(OUT_DIR, exist_ok=True)
    total_levels = total_prose = total_blocks = 0
    for spec in SPECS:
        data, coverage = build(spec)
        path = os.path.join(OUT_DIR, output_stem(data) + '.json')
        dump(path, data)
        info, rendered = validate(spec, data, path)
        labels = [r['level'] + '：' + r['label'] for r in data['sections'][0]['rows']]
        nblocks = len(list(spec['blocks']))
        total_levels += info['levels']
        total_prose += info['prose']
        total_blocks += nblocks
        print('OK | %s | check=PASS | %s | levels=%d %s | prose=%d | blocks=%d/%d | regex=0 | ref=0 | notes=[]' % (
            data['id'], rendered, info['levels'], labels, info['prose'], nblocks, nblocks))
        print('   COVERAGE %s' % compact_coverage(coverage))
    print('TOTAL files=%d levels=%d prose=%d blocks=%d' % (len(SPECS), total_levels, total_prose, total_blocks))


if __name__ == '__main__':
    main()
