# -*- coding: utf-8 -*-
"""補回死神稱號技能內文，並讓九劍宗師技能依等級重排（group_by=level）。

- 死神稱號：原轉換器只產出 名稱/級/價格/段號（REG §5 表無描述欄）→ 53 項技能全文回原文 txt
  （p73–p683）解析：動作／啓動DC／射程／目標／範圍／持續／描述／效果／增幅；額外欄位（詠唱文、
  分類、武器基本屬性…）收入 note；另補「鬼道總述」prose（p74–p77）；技能 branch＝破道／縛道。
- 九劍宗師：9 個學校 skills section 合併為一個「九劍武術（依等級）」，group_by=level：
  先 D→C→B→A→S，再各等級下依流派；levels rows 加 schools（由 pick 解析），頁面分支切換時
  一併把技能樹篩到該分支可選流派（軍道 5／賢者 6／天誅 3）。
可重跑。
"""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TD = os.path.join(ROOT, 'data', 'title')
TXT = os.path.join(ROOT, 'work', 'experiment', 'v6', 'in', '資源_稱號_戰士類_死神稱號.txt')


def load(n):
    return json.load(io.open(os.path.join(TD, f'title_{n}.json'), encoding='utf-8'))


def save(n, d):
    io.open(os.path.join(TD, f'title_{n}.json'), 'w', encoding='utf-8').write(
        json.dumps(d, ensure_ascii=False, indent=2))


def add_note(d, text):
    notes = d.setdefault('notes', [])
    if text not in notes:
        notes.append(text)


# ---------------- 死神稱號：技能內文 ----------------
def fix_shinigami_skills():
    d = load('死神稱號')
    s = io.open(TXT, encoding='utf-8', errors='ignore').read()
    paras = {}
    for m in re.finditer(r'\[p(\d+)\](.*?)(?=\[p\d+\]|$)', s, re.S):
        paras[int(m.group(1))] = m.group(2).strip()
    class_heads = [(78, '破道'), (112, '縛道'), (195, '破道'), (230, '縛道'),
                   (298, '破道'), (358, '縛道'), (456, '破道'), (559, '縛道')]

    def cls_of(start):
        c = None
        for p, nm in class_heads:
            if p < start:
                c = nm
        return c
    known = ['價格', '動作', '啓動DC', '射程', '目標', '範圍', '持續', '描述', '效果', '增幅',
             '消耗', '詠唱文', '分類', '武器基本屬性', '靈力凝結', '靈巧武器', '武器適應性', '特殊', '描述詞', '前提', '等級']
    sk = None
    for sec in d['sections']:
        if sec['kind'] == 'skills':
            sk = sec
    if sk is None:
        raise SystemExit('no skills')
    for it in sk['items']:
        mm = re.match(r'p(\d+)\D+?(\d+)', it.get('ref') or '')
        if not mm:
            raise SystemExit(f'bad ref {it["name"]!r} {it.get("ref")!r}')
        a, b = int(mm.group(1)), int(mm.group(2))
        fields = {}
        cur = None
        for p in range(a, b + 1):
            t = (paras.get(p) or '').strip()
            if not t:
                continue
            if p == a:
                continue  # 名稱段
            mk = re.match(r'^([^：:]{1,12})[：:]\s*(.*)$', t, re.S)
            key = mk.group(1) if mk and mk.group(1) in known else None
            if key:
                cur = key
                fields.setdefault(cur, []).append(mk.group(2).strip())
            elif cur:
                fields[cur].append(t)

        def j(k):
            v = '\n\n'.join(x for x in fields.get(k, []) if x).strip()
            return v or None
        it['action'] = j('動作')
        it['dc'] = j('啓動DC')
        it['cost'] = j('消耗')
        it['range'] = j('射程')
        it['area'] = j('範圍')
        it['target'] = j('目標')
        it['duration'] = j('持續')
        it['text'] = j('描述')
        eff = j('效果') or ''
        if fields.get('增幅'):
            eff = (eff + '\n\n增幅：' + '\n\n'.join(fields['增幅'])).strip()
        it['effect'] = eff or None
        extras = []
        for k in fields:
            if k in ('價格', '動作', '啓動DC', '射程', '目標', '範圍', '持續', '描述', '效果', '增幅', '消耗'):
                continue
            extras.append(f'{k}：' + '\n'.join(fields[k]))
        it['note'] = '；'.join(extras) or None
        it['branch'] = cls_of(a)
    sk['title'] = '死神技能樹（鬼道）'
    # 鬼道總述 prose（p74–77）
    if not any(x.get('title') == '鬼道總述' for x in d['sections']):
        prose = {'kind': 'prose', 'title': '鬼道總述',
                 'text': '\n\n'.join(paras[p] for p in (74, 75, 76, 77) if paras.get(p))}
        out = []
        done = False
        for sec in d['sections']:
            if sec is sk and not done:
                out.append(prose)
                done = True
            out.append(sec)
        d['sections'] = out
    add_note(d, '【補回技能內文 2026-12-26】53 項鬼道技能全文回原文 txt（p79–p683）解析：動作、啓動DC（dc）、射程、範圍、目標、持續、描述、效果（含增幅）、詠唱文等收入 note；技能依 破道／縛道 分組；補「鬼道總述」prose（p74–p77）。')
    save('死神稱號', d)
    print('死神稱號 skills ok', len(sk['items']))


# ---------------- 九劍宗師：技能依等級重排 ----------------
def fix_jiujian_levels():
    d = load('九劍宗師')
    branch_order = []
    for sec in d['sections']:
        if sec['kind'] == 'skills':
            if sec.get('title'):
                t = sec['title'].replace('技能樹', '').strip()
                if t and t not in branch_order:
                    branch_order.append(t)
    # levels rows schools（由 pick 解析）
    for sec in d['sections']:
        if sec['kind'] == 'levels':
            for r in sec['rows']:
                pick = r.get('pick') or ''
                m = re.search(r'必須從(.*?)(?:中)?選擇', pick)
                if m:
                    r['schools'] = [x.strip() for x in re.split(r'[、，,]', m.group(1)) if x.strip()]
    # 合併 skills sections
    allitems = []
    for sec in d['sections']:
        if sec['kind'] == 'skills':
            allitems += sec['items']
    for it in allitems:
        b = it.get('branch') or ''
        if b and b not in branch_order:
            branch_order.append(b)
    order = {'D': 0, 'C': 1, 'B': 2, 'A': 3, 'AA': 4, 'S': 5}
    allitems.sort(key=lambda it: (order.get(it.get('level'), 9),
                                  branch_order.index(it.get('branch')) if it.get('branch') in branch_order else 99))
    newsec = {'kind': 'skills', 'title': '九劍武術（依等級）', 'group_by': 'level', 'branch_order': branch_order, 'items': allitems}
    out = []
    done = False
    for sec in d['sections']:
        if sec['kind'] == 'skills':
            if not done:
                out.append(newsec)
                done = True
            continue
        out.append(sec)
    d['sections'] = out
    add_note(d, '【技能依等級重排 2026-12-26】原 9 個學校技能樹 section 合併為「九劍武術（依等級）」，group_by=level：D→C→B→A→S，各級之下依流派（鐵心／石龍／白鴉／漠風／鋼魂／暮日／虔心／虎爪／影手）；levels[].schools 由 pick 解析，分支切換時技能只顯示該分支可選流派（軍道：鋼魂、鐵心、石龍、虎爪、白鴉；賢者：漠風、鋼魂、暮日、影手、石龍、虎爪；天誅：虔心、石龍、白鴉）。')
    save('九劍宗師', d)
    print('九劍宗師 levels reorder ok', len(allitems), 'branches', branch_order)


if __name__ == '__main__':
    fix_shinigami_skills()
    fix_jiujian_levels()
