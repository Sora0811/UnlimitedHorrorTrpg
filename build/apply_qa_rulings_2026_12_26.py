# -*- coding: utf-8 -*-
"""套用 QA 人工審核回執（2026-12-26，Sora）Q01–Q05 到玩家 JSON。

- Q01/Q04 犬神使：主體拆為第 1～5 級，對應 D～S；犬神惡咒等特性全文補自原文（rule_digest.parse_blocks）。
- Q02/Q03 死神稱號：斬拳走鬼訓練拆四分支（options，互斥、D/C 對應提升）；移除 S 佔位列；AA 作第 5 級保留，
  卍解與「額外獲得的 1 個特性」分列；特性全文補自原文 txt（p10–p71）。
- Q05 九劍宗師：D 級「準備招式／所知架勢」六項改回 level=D（branch 保留，renderer 以 branch+level 對應）；
  各級擇招(pick)與贈送(gift)分列（取代原 special 混句）。
- Q06 欺詐師：維持原狀，不動。
用法：python build/apply_qa_rulings_2026_12_26.py
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R

TD = os.path.join(ROOT, 'data', 'title')


def load(name):
    return json.load(io.open(os.path.join(TD, f'title_{name}.json'), encoding='utf-8'))


def save(name, d):
    io.open(os.path.join(TD, f'title_{name}.json'), 'w', encoding='utf-8').write(
        json.dumps(d, ensure_ascii=False, indent=2))


def add_note(d, text):
    notes = d.setdefault('notes', [])
    if text not in notes:
        notes.append(text)


# ---------------- 犬神使 (Q01/Q04) ----------------
def fix_inugamis():
    d = load('犬神使')
    blocks = R.parse_blocks('資源/稱號/黑暗類/犬神使')
    txts = [b[2] for b in blocks]
    # 索引見 parse_blocks 輸出（0-based）
    full_text = {
        '犬神惡咒': '\n\n'.join(txts[15:18]),
        '犬神操作': txts[19],
        '追襲之犬': '\n\n'.join(txts[21:29]),
        '警戒之犬': '\n\n'.join(txts[31:38]),
        '詛咒之犬': '\n\n'.join(txts[40:52]),
        '撕咬之犬': '\n\n'.join(txts[54:57]),
        '僕役惡犬': '\n\n'.join(txts[59:62]),
    }
    lmap = {'1 級': 'D', '2 級': 'C', '3 級': 'B', '4 級': 'A', '5 級': 'S', 'S': 'S'}
    labelmap = {'D': '第 1 級', 'C': '第 2 級', 'B': '第 3 級', 'A': '第 4 級', 'S': '第 5 級'}
    pricemap = {'D': 'D+1000', 'C': 'C+2000', 'B': 'B+4000', 'A': 'A+8000', 'S': 'S+16000'}
    for s in d['sections']:
        if s['kind'] == 'levels':
            for r in s['rows']:
                g = lmap.get(r['level'], r['level'])
                if g in ('D', 'C', 'B', 'A', 'S'):
                    r['level'] = g
                    r['label'] = labelmap[g]
                    r['price'] = pricemap[g]
                    if r.get('pool') == '無':
                        r['pool'] = None
        elif s['kind'] == 'features':
            for it in s['items']:
                lv = lmap.get(it.get('level'), it.get('level'))
                it['level'] = lv
                if it['name'] in full_text and full_text[it['name']].strip():
                    it['text'] = full_text[it['name']].strip()
    add_note(d, '【QA 2026-12-26 裁定 Q01/Q04】依原文第 1～5 級拆分主體並對應 D～S（D＝第 1 級、C＝第 2 級、B＝第 3 級、A＝第 4 級、S＝第 5 級）；第 5 級與 S 為同一項、僅計一次；原文未列價格，本體價依撰寫規則價表補。犬神惡咒等特性全文已回原文（p15–p62）核對補齊。')
    save('犬神使', d)
    print('犬神使 ok')


# ---------------- 死神稱號 (Q02/Q03) ----------------
def fix_shinigami():
    d = load('死神稱號')
    s = io.open(os.path.join(ROOT, 'work/experiment/v6/in/資源_稱號_戰士類_死神稱號.txt'), encoding='utf-8', errors='ignore').read()
    paras = {}
    for m in re.finditer(r'\[p(\d+)\](.*?)(?=\[p\d+\]|$)', s, re.S):
        paras[int(m.group(1))] = m.group(2).strip()

    def pp(ps):
        return '\n\n'.join(paras[p].strip() for p in ps if paras.get(p, '').strip())

    texts = {
        ('D', '斬拳走鬼訓練'): pp([12, 13]),
        ('D', '靈絡'): paras[18],
        ('D', '靈力技能'): paras[19],
        ('C', '提升雙特性——斬拳走鬼訓練'): paras[24],
        ('C', '刃禪修行'): paras[29],
        ('C', '靈絡'): paras[30],
        ('B', '斬魄刀'): pp(range(36, 42)),
        ('B', '死霸裝'): pp(range(42, 49)),
        ('A', '始解'): pp(range(54, 59)),
        ('AA', '卍解'): pp(range(65, 72)),
        ('AA', '額外獲得的1個特性（原文未具名）'): '由於沒有技能樹，額外獲得1個特性',
    }
    # 特性
    feats = None
    for sec in d['sections']:
        if sec['kind'] == 'features':
            feats = sec
    if feats is None:
        raise SystemExit('no features section')
    newfeats = []
    for it in feats['items']:
        lv, nm = it.get('level'), it['name']
        if nm.startswith('（特殊欄'):
            nm2 = '額外獲得的1個特性（原文未具名）'
        else:
            nm2 = nm
        key = (lv, nm2)
        if key in texts:
            newit = dict(it)
            newit['name'] = nm2
            newit['text'] = texts[key]
            if nm2.startswith('額外獲得'):
                newit['rank'] = '無'
                newit['ref'] = 'p63'
            newfeats.append(newit)
        else:
            raise SystemExit(f'unexpected feature {key}')
    feats['items'] = newfeats

    # 等級：去 S、修 label、AA traits 分列、AA trees 清空
    for sec in d['sections']:
        if sec['kind'] != 'levels':
            continue
        rows = []
        for r in sec['rows']:
            if r.get('level') == 'S':
                continue  # 無原文依據的 S 佔位列
            lv = r['level']
            labels = {'D': '真央靈術院學員', 'C': '見習死神', 'B': '助勤席官', 'A': '番隊副次', 'AA': '死神隊長'}
            if lv in labels:
                r['label'] = labels[lv]
            if lv == 'AA':
                r['traits'] = [{'name': '卍解', 'rank': '八特性'},
                               {'name': '額外獲得的1個特性（原文未具名）', 'rank': '無'}]
                r['trees'] = []
                r['special'] = '由於沒有技能樹，額外獲得1個特性（p63）'
                r['pool'] = None
            rows.append(r)
        sec['rows'] = rows

    # 選項：斬拳走鬼四分支
    opt = {
        'kind': 'options', 'title': '斬拳走鬼訓練選擇', 'choose': 1, 'allowMulti': False,
        'rule': paras[13],
        'note': 'D 級時於斬、拳、走、鬼四項訓練中選定一項並獲得；C 級「提升雙特性——斬拳走鬼訓練」依 D 級所選分支提升。',
        'traits': ['斬拳走鬼訓練', '提升雙特性——斬拳走鬼訓練'],
        'options': [
            {'id': '斬', 'name': '斬', 'benefits': {'D': paras[14], 'C': paras[25]}},
            {'id': '拳', 'name': '拳', 'benefits': {'D': paras[15], 'C': paras[26]}},
            {'id': '走', 'name': '走', 'benefits': {'D': paras[16], 'C': paras[27]}},
            {'id': '鬼', 'name': '鬼', 'benefits': {'D': paras[17], 'C': paras[28]}},
        ],
    }
    secs = [s for s in d['sections'] if s.get('kind') != 'options']
    out = []
    inserted = False
    for sec in secs:
        if sec.get('kind') == 'skills' and not inserted:
            out.append(opt)
            inserted = True
        out.append(sec)
    if not inserted:
        out.append(opt)
    d['sections'] = out
    add_note(d, '【QA 2026-12-26 裁定 Q02/Q03】斬拳走鬼訓練依原文 D 級 p13 拆為斬、拳、走、鬼四互斥分支（options），C 級提升依 D 級所選分支對應；AA 級「死神隊長」作第 5 級（T5）保留，卍解（八特性）與「無技能樹，額外獲得 1 個特性」分列並列，是否計入八特性依原文不另裁決；原有無原文依據的 S 級（S+16000）佔位列已移除。特性全文補自原文 p10–p71。')
    save('死神稱號', d)
    print('死神稱號 ok')


# ---------------- 九劍宗師 (Q05) ----------------
def fix_jiujian():
    d = load('九劍宗師')
    for sec in d['sections']:
        if sec['kind'] == 'features':
            for it in sec['items']:
                lv = it.get('level') or ''
                for br in ('軍道之劍', '賢者之劍', '天誅之劍'):
                    if lv == br + ' D':
                        it['level'] = 'D'
                # branch 名稱已存在，保持
        if sec['kind'] == 'levels':
            for r in sec['rows']:
                if r.get('gift') and r['gift'][-1] not in '。！？':
                    r['gift'] += '。'
                sp = r.get('special')
                if sp:
                    m = re.match(r'^(.*?)，(必須從.*)$', sp.strip())
                    if m:
                        gift = m.group(1).strip()
                        if gift and gift[-1] not in '。！？':
                            gift += '。'
                        r['gift'] = gift
                        r['pick'] = m.group(2).strip()
                        r.pop('special', None)
    add_note(d, '【QA 2026-12-26 裁定 Q05】軍道之劍／賢者之劍／天誅之劍三分支分開（levels[].branch、features[].branch、skills[].branch）；D 級「準備招式」「所知架勢」共六項改以 (branch, level, name) 對應，不再同名覆蓋；各級 special 拆為 gift（贈送）與 pick（擇招）兩欄。')
    save('九劍宗師', d)
    print('九劍宗師 ok')


if __name__ == '__main__':
    fix_inugamis()
    fix_shinigami()
    fix_jiujian()
    print('Q06 欺詐師：維持原狀（未改）')
