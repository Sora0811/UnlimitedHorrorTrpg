# -*- coding: utf-8 -*-
"""S1：補回 南鬥聖拳／植物師／反擊咒術士／死亡騎士 技能內文。

用法：
  python work/rules-research/_skillfix_s1/build_s1.py            # dry run
  python work/rules-research/_skillfix_s1/build_s1.py --write    # 備份後寫回 JSON

只處理原 text/effect 皆為空的技能項（南鬥 39、植物師 23、反擊 21、死亡騎士 15）。
name/level/price/ref/branch 及非本九欄欄位一律保留原值，不覆寫。
"""
import copy
import io
import json
import os
import re
import shutil
import sys

sys.stdout.reconfigure(encoding='utf-8')

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import rule_digest as R  # noqa: E402

DATA = os.path.join(ROOT, 'data', 'title')
BACKUP = os.path.join(HERE, 'backup')
FIELDS = ('action', 'cost', 'range', 'area', 'target', 'duration',
          'text', 'effect', 'note')
WRITE = '--write' in sys.argv

LABEL_RE = re.compile(r'^\s*([^：:]{1,12}?)\s*[：:]\s*(.*)$', re.S)

# 只認這些行首標籤為欄位，其餘行視為上一欄位的續文。
KNOWN = {
    '價格', '動作', '能耗', '消耗', '射程', '範圍', '目標', '持續', '描述',
    '效果', '增幅', '特殊', '備註', '前提', '研發', '進化', '升級',
    '升級1', '升級2', '升級3', '升級4', '升級5', '限制', '咒語',
    # 植物師／戰鬥植物
    '召喚所消耗的陽光', '攻擊', '防禦', '體積', '生命值', '特性', '分類',
    '暴走', '引爆', '隱藏', '爆炸', '瞬間爆炸', '陽光植物', '無法召喚',
    '種植上限', '光照', '冰霜', '雙發', '三發', '全掩蔽', '盾牌化',
    '保護', '追蹤', '曲線投擲', '黃油', '濺射', '機槍', '玉米種植',
    '大炮', '武器基本屬性', '武器特殊屬性', '戰鬥植物', '燃燒',
}
SIMPLE = {
    '動作': 'action', '能耗': 'cost', '消耗': 'cost', '射程': 'range',
    '範圍': 'area', '目標': 'target', '持續': 'duration', '描述': 'text',
    '效果': 'effect',
}
EFFECT_LABELS = {'增幅', '進化'}
LEVEL_RE = re.compile(r'^[DCBAS]{1,2}\s*級')
PRICE_RE = re.compile(r'^[DCBAS]{1,2}\s*[＋+]\s*\d[\d\s]*$')
HEADINGS = {'核心法術', '技能樹'}


def norm_name(s):
    return re.sub(r'\s+', '', s)


def parse_ref(ref):
    m = re.match(r'p(\d+)(?:\s*[–-]\s*p?(\d+))?', ref)
    if not m:
        raise ValueError('bad ref %r' % ref)
    a = int(m.group(1))
    b = int(m.group(2) or a)
    return a, b


def strip_label(text):
    m = re.match(r'^\s*[^：:]{1,12}?\s*[：:]\s*(.*)$', text, re.S)
    return m.group(1).strip() if m else text.strip()


def item_lines(P, a, b):
    out = []
    for n in range(a, b + 1):
        for i, raw in enumerate((P.get(n) or '').split('\n')):
            t = raw.strip()
            if t:
                out.append({'p': n, 'i': i, 'text': t})
    return out


def generic_extract(P, a, b, name, plant=False):
    """段落式 *欄位：值* 的通用抽取；回傳 9 欄 dict。

    plant=True 時（戰鬥植物）只把「描述」放進 text，其餘（含能耗/攻擊/
    防禦/特性/大炮…）全部照原文收進 note，不當成技能本身欄位。
    """
    name_n = norm_name(name)
    fields = []          # [[label, [values]], ...]
    cur = None
    for seg in item_lines(P, a, b):
        t = seg['text']
        if norm_name(t) == name_n:
            continue
        if LEVEL_RE.match(t) or PRICE_RE.match(t):
            continue
        if t.rstrip('：:').strip() in HEADINGS:
            continue
        m = LABEL_RE.match(t)
        lab = m.group(1).strip() if m else None
        if lab in KNOWN:
            if lab == '價格':
                cur = None
                continue
            cur = [lab, [m.group(2).strip()]]
            fields.append(cur)
            continue
        if lab == '進化' or (lab and re.match(r'^進化\s+\d+XP$', lab)):
            # 「進化 12XP：…」視為效果增幅類，併入 effect 末尾
            cur = [lab, [m.group(2).strip()]]
            fields.append(cur)
            continue
        if cur is not None:
            cur[1].append(t)
        else:
            raise SystemExit('orphan line in %s p%d: %r' % (name, seg['p'], t[:60]))

    out = {k: None for k in FIELDS}
    note_parts = []
    for lab, vals in fields:
        val = '\n\n'.join(v for v in vals if v is not None and v.strip()).strip()
        if lab in SIMPLE and not (plant and lab != '描述'):
            dst = SIMPLE[lab]
            if out[dst]:
                out[dst] = out[dst] + '\n\n' + val
            else:
                out[dst] = val or None
        elif (not plant) and (lab in EFFECT_LABELS or re.match(r'^進化\s+\d+XP$', lab)):
            chunk = lab + '：' + val if val else lab + '：'
            # 增幅/進化 統一在 effect 末尾，以 \n\n 相接
            out['effect'] = ((out['effect'] + '\n\n' + chunk) if out['effect']
                             else chunk).strip()
        elif lab == '價格':
            continue
        else:
            note_parts.append(lab + '：' + (val or ''))
    out['note'] = '；'.join(note_parts) if note_parts else None
    return out


# ---------------------------------------------------------------- 反擊咒術士（無欄位標籤；手動分段）
# ref 規則：(段號,) = 整段；(段號, i, j) = 該段以 <br> 切行後的 [i:j)。
ANCHOR_RE = re.compile(r'^\s*(增幅|進化)\s*[：:]\s*(.*)$', re.S)

REBOUND = {
    '反擊咒': {
        'core': True,
    },
    '原質吸取': {
        'text': [(75,), (76,)], 'effect': [(74,)],
    },
    '能量斷流': {
        'text': [(81,)], 'effect': [(79,), (80,)],
    },
    '隱伏意志': {
        'text': [(82, 2, 4)], 'effect': [(82, 4, 5)],
    },
    '逃難': {
        'text': [(83, 2, 4)], 'effect': [(83, 4, 5)],
        'append': [((83, 5, 6), '增幅')],
    },
    '擊退': {
        'text': [(84, 2, 4)], 'effect': [(84, 4, 5)],
        'append': [((84, 5, 6), '增幅')],
    },
    '連鎖反應': {
        'text': [(85, 2, 3)], 'effect': [(85, 3, 5)],
        'append': [((85, 5, 6), '增幅')],
    },
    '倒退': {
        'text': [(90,)], 'effect': [(89,)],
    },
    '墜落': {
        'text': [(95,)], 'effect': [(93,), (94,)],
    },
    '奉還': {
        'text': [(99,), (100,)], 'effect': [(98,)],
    },
    '精粹': {
        'text': [(104,)], 'effect': [(103,)],
    },
    '驟死': {
        'text': [(105, 2, 3)], 'effect': [(105, 3, 4)],
        'append': [((105, 4, 5), '增幅')],
    },
    '反擊死亡': {
        'text': [(106, 2, 3)], 'effect': [(106, 3, 5)],
        'append': [((106, 5, 6), '進化')],
    },
    '歸於沉靜': {
        'text': [(111,)], 'effect': [(110,)],
    },
    '即決駁斥': {
        'text': [(115,)], 'effect': [(114,)],
    },
    '破碎能量': {
        'text': [(116, 2, 3)], 'effect': [(116, 3, 4)],
    },
    '貪婪陷阱': {
        'text': [(117, 2, 3)], 'effect': [(117, 3, 7)],
        'append': [((117, 7, 8), '增幅')],
    },
    '敲詐時間': {
        'text': [(124,), (125,)], 'effect': [(121,), (122,)],
        'append': [((123, 0, 1), '增幅')],
    },
    '真實之理': {
        'text': [(126, 3, 4)], 'effect': [(126, 2, 3), (126, 4, 6)],
    },
    '封絕': {
        'text': [], 'effect': [(130,)], 'limit': [(132,), (133,), (134,), (135,), (136,)],
    },
    '反擊命運': {
        'text': [(138, 2, 5)],
        'effect': [(137, 2, 3), (137, 3, 4), (138, 0, 2)],
    },
}


def ref_text(P, ref):
    n = ref[0]
    lines = (P.get(n) or '').split('\n')
    if len(ref) == 1:
        return (P.get(n) or '').strip()
    i, j = ref[1], ref[2]
    return '\n'.join(x.strip() for x in lines[i:j]).strip()


def refs_text(P, refs):
    parts = [ref_text(P, r) for r in refs]
    parts = [p for p in parts if p]
    return '\n\n'.join(parts) if parts else None


def rebound_extract(P, name, spec):
    if spec.get('core'):
        text = refs_text(P, [(17,), (18,)])
        body = [ref_text(P, (n,)) for n in range(7, 14)]
        # p14 原文為獨立一段的「。」，直接接回 p13 末端，不另加標點
        effect = ('\n\n'.join(body) + ref_text(P, (14,))
                  + '\n\n' + ref_text(P, (15,))
                  + '\n\n' + ref_text(P, (16,))
                  + '\n\n' + ref_text(P, (19,))
                  + '\n\n' + ref_text(P, (20,)))
        return {'action': None, 'cost': None, 'range': None, 'area': None,
                'target': None, 'duration': None, 'text': text,
                'effect': effect, 'note': None}
    out = {k: None for k in FIELDS}
    out['text'] = refs_text(P, spec.get('text') or [])
    eff_parts = []
    base = refs_text(P, spec.get('effect') or [])
    if base:
        eff_parts.append(base)
    for ref, lab in spec.get('append') or []:
        raw = ref_text(P, ref)
        m = ANCHOR_RE.match(raw)
        if not m:
            raise SystemExit('%s: append ref has no label: %r' % (name, raw[:40]))
        val = m.group(2).strip()
        eff_parts.append(lab + '：' + val)
    out['effect'] = '\n\n'.join(eff_parts) if eff_parts else None
    if spec.get('limit'):
        out['note'] = '限制：' + refs_text(P, spec['limit'])
    return out


def build_new(title, it, P, mode):
    """由原文抽取一個 skill 項目的九欄新值。"""
    name = it['name']
    if mode in ('generic', 'plant'):
        a, b = parse_ref(it['ref'])
        new = generic_extract(P, a, b, name, plant=(mode == 'plant'))
        # 南鬥「撃壁背水掌」的「每個奧義…」緊接在「特殊：」之後，
        # 原文上是奧義共通的每場景使用限制，移回 effect 末尾。
        tail = '每個奧義每場景只能使用一次。'
        if (title == '南鬥聖拳' and new.get('note')
                and new['note'].endswith('\n\n' + tail)):
            new['note'] = new['note'][:-(len(tail) + 2)]
            new['effect'] = ((new.get('effect') + '\n\n' + tail)
                             if new.get('effect') else tail)
        if name.endswith('（研發）'):
            # 研發變體項：整個「研發：…」內容作為本項效果（去掉研發前綴）
            val = new.get('note') or ''
            m = re.match(r'^研發\s*[：:]\s*(.*)$', val, re.S)
            if not m:
                raise SystemExit('%s: 研發 variant without 研發 note' % name)
            new = {k: None for k in FIELDS}
            new['effect'] = m.group(1).strip()
        return new
    spec = REBOUND.get(name)
    if spec is None:
        raise SystemExit('no rebound spec for %s' % name)
    return rebound_extract(P, name, spec)


# ---------------------------------------------------------------- 主流程
TITLES = [
    ('南鬥聖拳', 39, 'generic'),
    ('植物師', 23, 'plant'),
    ('反擊咒術士', 21, 'rebound'),
    ('死亡騎士', 15, 'generic'),
]


def main():
    if WRITE:
        os.makedirs(BACKUP, exist_ok=True)
    totals = {}
    for title, expect, mode in TITLES:
        path = os.path.join(DATA, 'title_%s.json' % title)
        raw = io.open(path, encoding='utf-8', newline='').read()
        crlf = '\r\n' in raw
        trailing = raw.endswith('\n')
        d = json.loads(raw)
        P = {n: t for n, off, t in R.parse_blocks(d['source'])}
        skills = [it for s in d['sections'] if s.get('kind') == 'skills'
                  for it in s.get('items', [])]
        targets = [it for it in skills if not (it.get('text') or it.get('effect'))]
        print('=' * 30, title, 'items=%d targets=%d (expect %d)' % (len(skills), len(targets), expect))
        if len(targets) != expect:
            raise SystemExit('target count mismatch for %s: %d != %d' % (title, len(targets), expect))
        stat = {'items': 0, 'text': 0, 'effect': 0, 'note': 0,
                'action': 0, 'cost': 0, 'range': 0, 'area': 0,
                'target': 0, 'duration': 0}
        for it in targets:
            name = it['name']
            new = build_new(title, it, P, mode)
            # 覆寫九欄；保留其他鍵（produces 等）
            for k in FIELDS:
                it[k] = new.get(k)
            # 自檢
            if not (it.get('text') or it.get('effect')):
                raise SystemExit('%s / %s: still empty text/effect' % (title, name))
            stat['items'] += 1
            for k in stat:
                if k != 'items' and it.get(k):
                    stat[k] += 1
            print('  - %-34s text=%-4s effect=%-4s note=%-4s' % (
                name, 'Y' if it.get('text') else '-', 'Y' if it.get('effect') else '-',
                'Y' if it.get('note') else '-'))
        totals[title] = stat
        if WRITE:
            bpath = os.path.join(BACKUP, 'title_%s.json' % title)
            if not os.path.exists(bpath):
                shutil.copyfile(path, bpath)
            txt = json.dumps(d, ensure_ascii=False, indent=2)
            if crlf:
                txt = txt.replace('\n', '\r\n')
            if trailing:
                txt += '\r\n' if crlf else '\n'
            with io.open(path, 'w', encoding='utf-8', newline='') as fh:
                fh.write(txt)
            print('WROTE', path)
    print('\nSUMMARY')
    allstat = {'items': 0, 'text': 0, 'effect': 0, 'note': 0}
    for t, s in totals.items():
        print(' ', t, s)
        allstat['items'] += s['items']
        for k in ('text', 'effect', 'note'):
            allstat[k] += s[k]
    print(' TOTAL', allstat)
    print('DRY RUN' if not WRITE else 'WRITE DONE')


if __name__ == '__main__':
    main()
