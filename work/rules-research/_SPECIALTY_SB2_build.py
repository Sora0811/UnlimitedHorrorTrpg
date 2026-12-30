# -*- coding: utf-8 -*-
"""專長 SB2（超魔專長 24 條，無 REG，一頁一專長）。

初版名單 17 條；經主線確認後補入原檔其餘 7 條（法術刺穿／移動施法／臨時升階／可控／
自導／強行施法／法術引導），合計 24 條；與 pilot「穿透」1 條合為超魔專長全部 25 條。

玩家文字一律取自原文 blocks（build.rule_digest.parse_blocks）；md-v2 僅互證。
超魔各條原文無級標註（一階／二階／三階是小組，不是等級）→ 不造 levels，整條 prose「說明」。
價格一律不寫：oncePrice:null，無任何 XP／點數換算。
標題寫法各異（「增壓：」／「血之代償」／「血液超 魔」／「龍語吟唱：前提必須有強效」／
「法術瞬發：前提…<br>內文」…）：標題只去條名，其後的「前提…」進 prerequisite，
同段 <br> 之後的內文原樣保留為 prose。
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
REL = '超魔專長'
OUT_DIR = os.path.join(ROOT, 'data', 'specialty')
SAMPLE_DIR = os.path.join(ROOT, 'reader', 'samples')

BAD_RE = re.compile(
    r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG')

# blocks 以 1 起算；no 為該條目在原文檔中的全部 blocks（標題＋內文）。
# prereq 為預期前提欄值（None＝原文無前提）；want_blocks 數＝原文 blocks 數。
SPECS = [
    dict(name='增壓', subcategory='一階', block=8, nblocks=2, prereq=None),
    dict(name='增程', subcategory='一階', block=10, nblocks=2, prereq=None),
    dict(name='強效', subcategory='一階', block=12, nblocks=1, prereq=None),
    dict(name='延時', subcategory='一階', block=13, nblocks=2, prereq=None),
    dict(name='定發', subcategory='一階', block=15, nblocks=2, prereq=None),
    dict(name='血液超魔', subcategory='一階', block=21, nblocks=2, prereq=None),
    dict(name='血之代償', subcategory='一階', block=19, nblocks=2, prereq=None),
    dict(name='默發', subcategory='一階', block=17, nblocks=2, prereq=None),
    dict(name='噩夢法術', subcategory='二階', block=34, nblocks=2, prereq=None),
    dict(name='惡毒法術', subcategory='二階', block=36, nblocks=2, prereq=None),
    dict(name='龍語吟唱', subcategory='二階', block=38, nblocks=2, prereq='必須有強效'),
    dict(name='法術瞬發', subcategory='二階', block=40, nblocks=1, prereq='必須有定發和默發'),
    dict(name='無表徵施法', subcategory='二階', block=41, nblocks=1, prereq='必須有定發和默發'),
    dict(name='擴展', subcategory='二階', block=44, nblocks=2, prereq=None),
    dict(name='完美', subcategory='三階', block=56, nblocks=2, prereq='必須有龍語施法'),
    dict(name='強力穿透', subcategory='三階', block=58, nblocks=2, prereq='穿透'),
    dict(name='塑形', subcategory='三階', block=60, nblocks=2, prereq=None),
    # 以下 7 條為原檔其餘超魔條目（主線確認後補入）
    dict(name='法術刺穿', subcategory='一階', block=23, nblocks=2, prereq=None),
    dict(name='移動施法', subcategory='一階', block=25, nblocks=2, prereq=None),
    dict(name='臨時升階', subcategory='一階', block=27, nblocks=2, prereq=None),
    dict(name='可控', subcategory='二階', block=30, nblocks=2, prereq=None),
    dict(name='自導', subcategory='二階', block=32, nblocks=2, prereq=None),
    dict(name='強行施法', subcategory='二階', block=42, nblocks=2, prereq=None),
    dict(name='法術引導', subcategory='二階', block=46, nblocks=9, prereq=None),
]


def parse_heading(spec, seg):
    """回傳 (prereq, inline_body_parts, coverage)。"""
    head = seg[0]
    lines = head.split('\n')
    head_line = lines[0].strip()
    inline = ' '.join(x.strip() for x in lines[1:]).strip()
    coverage = {}

    # 標題開頭必須是條名（「血液超 魔」原文中間有空格，去空白比對；顯示名用名單）
    compact = re.sub(r'\s+', '', head_line)
    name_compact = re.sub(r'\s+', '', spec['name'])
    assert compact.startswith(name_compact), (spec['name'], head_line)

    # 按原文順序找條名在 head_line 的位置後取餘下（空白保留不了就重建：條名無空白）
    rest = head_line
    for ch in spec['name']:
        idx = rest.index(ch)
        rest = rest[idx + len(ch):]
    rest = rest.strip()
    if rest[:1] in ('：', ':'):
        rest = rest[1:].strip()

    prereq = None
    if rest:
        # 前提欄值：去「前提」二字（其後可有冒號），如「前提穿透」「前提必須有強效」
        if rest.startswith('前提：') or rest.startswith('前提:'):
            rest = rest[len('前提：'):].strip()
        elif rest.startswith('前提'):
            rest = rest[len('前提'):].strip()
        assert rest, (spec['name'], head_line)
        prereq = rest
    assert prereq == spec['prereq'], (spec['name'], prereq, spec['prereq'])
    parts = []
    if inline:
        parts.append(inline)
    dest = ['name']
    if prereq:
        dest.append('prerequisite')
    if inline:
        dest.append('prose 說明')
    coverage[spec['block']] = '+'.join(dest)
    nos = list(range(spec['block'] + 1, spec['block'] + spec['nblocks']))
    for no in nos:
        parts.append(seg[no - spec['block']])
        coverage[no] = 'prose 說明'
    return prereq, parts, coverage


def build(spec):
    blocks = R.parse_blocks(SRC + REL)
    nos = list(range(spec['block'], spec['block'] + spec['nblocks']))
    seg = [blocks[n - 1][2] for n in nos]
    assert len(seg) == spec['nblocks'], (spec['name'], len(seg))

    prereq, parts, coverage = parse_heading(spec, seg)
    assert set(coverage) == set(nos), (spec['name'], set(nos) - set(coverage))
    assert parts, spec['name']

    data = {
        'schema': 'uhtrpg-resource/1',
        'id': 'specialty_' + spec['name'],
        'type': '專長',
        'name': spec['name'],
        'source': '資源/專長/' + REL,
        'category': '超魔專長',
        'subcategory': spec['subcategory'],
        'essence': None,
        'prerequisite': prereq,
        'oncePrice': None,
        'summary': '',
        'sections': [
            {'kind': 'prose', 'title': '說明', 'text': '\n\n'.join(parts)},
        ],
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


def validate(spec, data, path):
    errs, info = C.check(path)
    assert not errs, (path, errs)

    # ref 0 / notes [] / 價格 null / essence null
    assert not find_keys(data, 'ref'), find_keys(data, 'ref')
    assert data['notes'] == []
    assert data['oncePrice'] is None
    assert data['essence'] is None
    assert data['summary'] == ''
    assert data['category'] == '超魔專長'
    assert data['subcategory'] == spec['subcategory']
    assert data['prerequisite'] == spec['prereq']

    # 無級標註：不造 levels，一節 prose「說明」
    assert len(data['sections']) == 1, data['sections']
    sec = data['sections'][0]
    assert sec['kind'] == 'prose' and sec['title'] == '說明'
    assert info['levels'] == 0 and info['prose'] == 1, info

    # 玩家 regex 0
    bad = [(p, t) for p, t in iter_strings(data) if BAD_RE.search(t)]
    assert not bad, bad

    # 原文子串回查：prose 每段、prereq 都必須是原文條目 blocks 的子串
    orig = '\n\n'.join(R.parse_blocks(SRC + REL)[n - 1][2]
                        for n in range(spec['block'], spec['block'] + spec['nblocks']))
    for para in sec['text'].split('\n\n'):
        assert para and para in orig, (spec['name'], para[:60])
    if data['prerequisite']:
        assert data['prerequisite'] in orig, (spec['name'], data['prerequisite'])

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
    blocks = R.parse_blocks(SRC + REL)
    covered_all = set()
    for spec in SPECS:
        data, coverage, _ = build(spec)
        nos = list(range(spec['block'], spec['block'] + spec['nblocks']))
        covered_all.update(nos)
        path = os.path.join(OUT_DIR, data['id'] + '.json')
        dump(path, data)
        info, rendered = validate(spec, data, path)
        print('%s | check=PASS | %s | regex=0 | ref=0 | notes=[] | prereq=%r | blocks=p%s' % (
            data['id'], rendered, data['prerequisite'], ','.join(str(n) for n in nos)))
    # 24 條＝24 檔；blocks 合計 52（法術引導 p46–p54 共 9 段，含結尾「魔力消耗增加6點…」）
    assert len(SPECS) == len({s['name'] for s in SPECS}) == 24
    assert len(covered_all) == 52, len(covered_all)
    print('SB2 blocks covered: %d/52' % len(covered_all))


if __name__ == '__main__':
    main()
