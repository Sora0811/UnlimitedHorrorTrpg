# -*- coding: utf-8 -*-
"""RX6 最小修正（只改確認錯誤）。"""
import io, json, os

ROOT = r'D:\Codex\UHTRPG rulebook'
BD = os.path.join(ROOT, 'data', 'bloodline')


def load(pid):
    p = os.path.join(BD, pid + '.json')
    return p, json.load(io.open(p, encoding='utf-8'))


def save(p, d):
    with io.open(p, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
        f.write('\n')


# 1) 原始異蟲：S 級特性「原始暴怒」誤吞 D/A 技能樹與全部技能（block 109 之後），截回原文特性句。
p, d = load('bloodline_原始異蟲')
done = False
for s in d['sections']:
    if s.get('kind') == 'features':
        for it in s['items']:
            if it.get('level') == 'S' and it.get('name') == '原始暴怒':
                old = it['text']
                assert old.startswith('你獲得S級免疫負面心靈效果和眩暈點數。'), old[:60]
                assert '變異D級技能樹' in old and '價格：A+4000' in old
                it['text'] = '你獲得S級免疫負面心靈效果和眩暈點數。'
                done = True
assert done
save(p, d)

# 2) 雷娘（lang）龍：技能「無雙獵人」price 誤併入「本能力共有3個效果：」，移回 effect 開頭。
p, d = load('bloodline_雷娘（lang）龍')
done = False
for s in d['sections']:
    if s.get('kind') == 'skills':
        for it in s['items']:
            if it.get('name') == '無雙獵人':
                assert it['price'] == 'C+2000\n\n本能力共有3個效果：', repr(it['price'])
                it['price'] = 'C+2000'
                old = it.get('effect') or ''
                assert old.startswith('被動：'), old[:30]
                it['effect'] = '本能力共有3個效果：\n\n' + old
                done = True
assert done
save(p, d)

# 3) 觸手怪：技能「狂暴鞭撻」duration 誤併入「鞭撻：…」「例：…」，移回 effect。
p, d = load('bloodline_觸手怪')
done = False
for s in d['sections']:
    if s.get('kind') == 'skills':
        for it in s['items']:
            if it.get('name') == '狂暴鞭撻':
                assert it['duration'].startswith('特殊\n\n鞭撻：'), repr(it['duration'][:40])
                assert not it.get('effect')
                it['duration'], it['effect'] = '特殊', it['duration'][len('特殊\n\n'):]
                done = True
assert done
save(p, d)
print('fixed 3 files')
