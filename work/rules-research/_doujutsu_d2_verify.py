# -*- coding: utf-8 -*-
"""D2 瞳術 JSON 驗證：結構、trait↔feature、全文回源、玩家文字 regex。"""
import io
import json
import re
import sys

sys.path.insert(0, 'build')
import rule_digest as R  # noqa: E402

NAMES = ['狂氣之瞳', '生命之眼', '白眼', '看破之眼', '瞳人語', '石化魔眼', '緋紅之眼', '螺旋魔眼', '見稽古之瞳']
PAT = re.compile(r'§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄')
RANGE_RE = re.compile(r'p(\d+)(?:\s*[–\-—~至]\s*p?(\d+))?')
problems = []
known_regex = []


def ref_nums(s):
    out = []
    for m in RANGE_RE.finditer(str(s or '')):
        a = int(m.group(1))
        b = int(m.group(2)) if m.group(2) else a
        out.extend(range(a, b + 1))
    return out


def walk(o, path=''):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == 'ref':
                continue
            yield from walk(v, path + '.' + k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, path + '[%d]' % i)
    elif isinstance(o, str):
        yield path, o


for name in NAMES:
    d = json.load(io.open('data/doujutsu/doujutsu_%s.json' % name, encoding='utf-8'))
    blocks = [t.strip() for _, _, t in R.parse_blocks('資源/瞳術/' + name)]
    full = '\n'.join(blocks)
    secs = d['sections']
    kinds = [s['kind'] for s in secs]
    lv = next(s for s in secs if s['kind'] == 'levels')
    ft = next(s for s in secs if s['kind'] == 'features')
    if lv['title'] != '稱號等級':
        problems.append((name, 'title', lv['title']))
    # player regex
    for p, s in walk(d):
        for m in PAT.finditer(s):
            if name == '瞳人語' and p == '.summary' and s[m.start():m.end() + 1] == '自檢束':
                known_regex.append((name, p, m.group(0)))
            else:
                problems.append((name, 'regex', p, m.group(0), s[max(0, m.start() - 12):m.end() + 12]))
    # levels: no 描述 prefix, special no prefix
    for r in lv['rows']:
        if r.get('text'):
            if r['text'].lstrip().startswith('描述：') or r['text'].lstrip().startswith('描述:'):
                problems.append((name, 'level text prefix', r['level']))
            for para in r['text'].split('\n\n'):
                if para not in full:
                    problems.append((name, 'level text not source', r['level'], para[:30]))
        if r.get('special'):
            if r['special'].lstrip().startswith('特殊：') or r['special'].lstrip().startswith('特殊:'):
                problems.append((name, 'special prefix', r['level']))
            if r['special'] not in full:
                problems.append((name, 'special not source', r['level'], r['special'][:30]))
    # trait ↔ feature
    fmap = {}
    for it in ft['items']:
        fmap.setdefault((it['level'], it['name']), []).append(it)
    for r in lv['rows']:
        for tr in r['traits']:
            it = fmap.get((r['level'], tr['name']))
            if not it:
                problems.append((name, 'orphan trait', r['level'], tr['name']))
            elif it[0]['rank'] != tr['rank']:
                problems.append((name, 'rank mismatch', r['level'], tr['name'], tr['rank'], it[0]['rank']))
    seen = set()
    for r in lv['rows']:
        for tr in r['traits']:
            seen.add((r['level'], tr['name']))
    for it in ft['items']:
        if (it['level'], it['name']) not in seen:
            problems.append((name, 'orphan feature', it['level'], it['name']))
        # feature no leading name prefix
        for nm in (it['name'],):
            if it['text'].startswith(nm + '：') or it['text'].startswith(nm + ':'):
                problems.append((name, 'feature prefix', it['level'], nm))
        # every paragraph exact source paragraph (first may have prefix stripped)
        for k, para in enumerate(it['text'].split('\n\n')):
            if k == 0:
                ok = any(b.startswith(it['name'] + '：') and b[len(it['name']) + 1:].lstrip() == para
                         or b.startswith(it['name'] + ':') and b[len(it['name']) + 1:].lstrip() == para
                         or b == para for b in blocks)
            else:
                ok = para in blocks
            if not ok:
                # allow inner paragraph that is itself a source block
                if para not in blocks:
                    problems.append((name, 'feature para not source', it['level'], it['name'], k, para[:30]))
        # refs within source
        nums = ref_nums(it.get('ref'))
        if not nums or max(nums) > len(blocks):
            problems.append((name, 'feature ref out of range', it['level'], it['name'], it.get('ref')))
    # summary: paragraphs within source
    for para in d['summary'].split('\n\n'):
        if para and para not in blocks:
            problems.append((name, 'summary para not source', para[:30]))
    # prose
    for s in secs:
        if s['kind'] == 'prose':
            for para in s['text'].split('\n\n'):
                if para not in blocks:
                    problems.append((name, 'prose para not source', para[:30]))
    # attachments text paragraphs within source
    for s in secs:
        if s['kind'] == 'attachments':
            for it in s['items']:
                for para in it['text'].split('\n\n'):
                    if para not in blocks:
                        problems.append((name, 'attachment para not source', it['name'], para[:30]))
    # skills: expect none
    sk = [s for s in secs if s['kind'] == 'skills']
    if sk:
        problems.append((name, 'unexpected skills', len(sk[0]['items'])))
    print('%s: sections=%s levels=%d features=%d attachments=%d skills=0 prose=%d' % (
        name, kinds, len(lv['rows']), len(ft['items']),
        sum(len(s['items']) for s in secs if s['kind'] == 'attachments'),
        sum(1 for s in secs if s['kind'] == 'prose')))

print('\nKNOWN regex false positive:', known_regex)
print('PROBLEMS:', len(problems))
for p in problems:
    print('  ', p)
