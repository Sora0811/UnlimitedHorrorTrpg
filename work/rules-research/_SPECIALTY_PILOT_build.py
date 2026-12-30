# -*- coding: utf-8 -*-
"""專長 pilot（無 REG，一頁一專長）：7 條 → data/specialty/*.json + reader/samples/*.html

玩家文字一律取自原文 blocks（build.rule_digest.parse_blocks），md-v2 僅作互證。
等級只建原文實際標註的級（標題括弧 1~5 只是可購範圍）；不寫價格（price 全 null）。
無級標註（超魔 穿透）不造 levels，用 prose。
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
SPECIAL_PREFIX = '特殊：'
EFFECT_PREFIX = '效果：'

# blocks 以 1 起算；range 為此條目在原文檔中的全部 blocks（含標題、前提、分級、尾段）
SPECS = [
    dict(name='特殊身份', rel='建卡專長', category='建卡專長', subcategory=None,
         blocks=range(5, 21), levels=True, inline_levels=True, named_levels=False,
         want_levels=['1', '2', '3', '5'], prose_title='特殊'),
    dict(name='洞察人心', rel='互動系專長', category='一般專長', subcategory='互動系',
         blocks=range(1, 9), levels=True, inline_levels=False, named_levels=False,
         want_levels=['1', '2', '3'], prose_title=None),
    dict(name='鋼鐵意志', rel='心智系專長', category='一般專長', subcategory='心智系',
         blocks=range(16, 28), levels=True, inline_levels=False, named_levels=False,
         want_levels=['1', '2', '3', '4', '5'], prose_title=None),
    dict(name='方向感', rel='生理系專長', category='一般專長', subcategory='生理系',
         blocks=range(1, 5), levels=True, inline_levels=False, named_levels=False,
         want_levels=['1'], prose_title=None),
    dict(name='暗器大師', rel='戰鬥系專長', category='戰鬥專長', subcategory=None,
         blocks=range(2, 14), levels=True, inline_levels=False, named_levels=True,
         want_levels=['1', '2', '3', '4', '5'], prose_title=None),
    dict(name='能量池強化', rel='輪迴隊專長', category='輪迴隊專長', subcategory=None,
         blocks=range(6, 15), levels=True, inline_levels=False, named_levels=True,
         want_levels=['1', '2', '3'], prose_title='特殊'),
    dict(name='穿透', rel='超魔專長', category='超魔專長', subcategory='一階',
         blocks=range(6, 8), levels=False, inline_levels=False, named_levels=False,
         want_levels=[], prose_title='說明'),
]


def strip_prefix(text, prefix):
    assert text.startswith(prefix), (prefix, text)
    return text[len(prefix):]


def label_from_heading(head):
    # 無級名的標題：只留原標註（去尾冒號/空白），例「1 級」「1級」
    return re.sub(r'\s*[：:]\s*$', '', head).strip()


def build(spec):
    blocks = R.parse_blocks(SRC + spec['rel'])
    nos = list(spec['blocks'])
    seg = [blocks[n - 1][2] for n in nos]
    coverage = {}

    assert seg[0].startswith(spec['name']), (spec['name'], seg[0])
    coverage[nos[0]] = 'name'
    i = 1

    prereq = None
    if i < len(seg) and seg[i].startswith('前提：'):
        v = strip_prefix(seg[i], '前提：').strip()
        prereq = None if v == '無' else v
        coverage[nos[i]] = 'prerequisite'
        i += 1

    levels = []
    if spec['levels']:
        while i < len(seg) and LEVEL_RE.match(seg[i]):
            m = LEVEL_RE.match(seg[i])
            num, rest = m.group(1), m.group(2).strip()
            head = seg[i][:m.start(2)].rstrip()
            if spec['inline_levels']:
                # 原文把「1 級 ：」與該級第一段引言併在同一 <p>
                label = label_from_heading(head)
                parts = [rest]
            elif spec['named_levels']:
                assert rest, seg[i]
                label = (head + rest).strip()
                parts = []
            else:
                assert not rest, seg[i]
                label = label_from_heading(head)
                parts = []
            coverage[nos[i]] = 'level ' + num
            j = i + 1
            while j < len(seg) and not LEVEL_RE.match(seg[j]) and not seg[j].startswith(SPECIAL_PREFIX):
                raw = seg[j]
                if raw.startswith(EFFECT_PREFIX):
                    raw = strip_prefix(raw, EFFECT_PREFIX)
                parts.append(raw)
                coverage[nos[j]] = 'level ' + num
                j += 1
            levels.append({
                'level': num,
                'label': label,
                'price': None,
                'pool': None,
                'trees': [],
                'traits': [],
                'special': None,
                'text': '\n\n'.join(parts),
            })
            i = j
        assert [r['level'] for r in levels] == spec['want_levels'], \
            (spec['name'], [r['level'] for r in levels])

    prose_parts = []
    for j in range(i, len(seg)):
        raw = seg[j]
        if raw.startswith(SPECIAL_PREFIX):
            raw = strip_prefix(raw, SPECIAL_PREFIX)
            dest = 'prose ' + (spec['prose_title'] or '')
        else:
            dest = 'prose ' + (spec['prose_title'] or '')
        prose_parts.append(raw)
        coverage[nos[j]] = dest

    assert set(coverage) == set(nos), (spec['name'], set(nos) - set(coverage))

    sections = []
    if levels:
        sections.append({'kind': 'levels', 'title': '主體等級', 'rows': levels})
    if prose_parts:
        assert spec['prose_title'], spec['name']
        sections.append({'kind': 'prose', 'title': spec['prose_title'],
                         'text': '\n\n'.join(prose_parts)})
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
    return data, coverage, '\n\n'.join(seg)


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
            for r in sec['rows']:
                yield r['text']
        elif sec['kind'] == 'prose':
            yield sec['text']


def validate(spec, data, path):
    errs, info = C.check(path)
    assert not errs, (path, errs)

    # ref 0 / notes []
    assert not find_keys(data, 'ref'), find_keys(data, 'ref')
    assert data['notes'] == []

    # 價格一律 null、essence null、無級標註者不造 levels
    assert data['oncePrice'] is None
    assert data['essence'] is None
    for sec in data['sections']:
        if sec['kind'] == 'levels':
            for r in sec['rows']:
                assert r['price'] is None, r
    assert data['category'] == spec['category']
    assert data['subcategory'] == spec['subcategory']

    # 玩家 regex 0
    bad = [(p, t) for p, t in iter_strings(data) if BAD_RE.search(t)]
    assert not bad, bad

    # 原文子串回查（每段都是原文段落的子串）
    orig = '\n\n'.join(R.parse_blocks(SRC + spec['rel'])[n - 1][2] for n in spec['blocks'])
    for t in player_texts(data):
        for para in t.split('\n\n'):
            assert para and para in orig, (spec['name'], para[:60])

    # render
    env = dict(os.environ)
    env['PYTHONIOENCODING'] = 'utf-8'
    proc = subprocess.run(
        [sys.executable, os.path.join(ROOT, 'build', 'render_resource.py'), path],
        capture_output=True, text=True, encoding='utf-8', env=env)
    assert proc.returncode == 0, proc.stderr
    assert 'rendered' in proc.stdout, proc.stdout
    sample = os.path.join(SAMPLE_DIR, data['id'] + '.html')
    assert os.path.isfile(sample), sample

    return info, proc.stdout.strip()


def dump(path, data):
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for spec in SPECS:
        data, coverage, _ = build(spec)
        path = os.path.join(OUT_DIR, data['id'] + '.json')
        dump(path, data)
        info, rendered = validate(spec, data, path)
        dests = {}
        for no, dest in coverage.items():
            dests.setdefault(dest, []).append(no)
        cov = '; '.join('%s=p%s' % (k, ','.join(str(n) for n in sorted(v)))
                        for k, v in sorted(dests.items()))
        print('%s | check=PASS | %s | regex=0 | ref=0 | notes=[] | percent=%s' % (
            data['id'], rendered, 'OK'))
        print('  levels=%d %s | prose=%d | blocks=%d/%d | %s' % (
            info['levels'], [r['level'] for r in data['sections'][0]['rows']] if info['levels'] else [],
            info['prose'], len(coverage), len(list(spec['blocks'])), cov))


if __name__ == '__main__':
    main()
