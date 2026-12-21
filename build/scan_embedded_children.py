# -*- coding: utf-8 -*-
"""掃描 features 內文是否夾帶了召喚物／物品／招式規格（可拆成子資料來源的候選）。

判準（任一）：
 A. 內文出現屬性/戰鬥數值行（力量6、敏捷4、體積：5、攻擊：、防禦：、武器：、專長：…）
 B. 內文超過 450 字且出現「如下」「屬性」「能力」「專屬」等字樣
 C. 內文提到某個 children 名稱（母資源已有子資料清單）

用法：python build/scan_embedded_children.py
輸出：work/rules-research/EMBEDDED-CHILDREN-CANDIDATES.md
"""
import glob
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'work', 'rules-research', 'EMBEDDED-CHILDREN-CANDIDATES.md')

STAT_RE = re.compile(r'(?:力量|敏捷|耐力|智力|感知|決心|風度|操控|沉着)\s*\d+')
BLOCK_RE = re.compile(r'(?:^|\n)\s*(?:屬性|體積|攻擊|防禦|武器|專長|技能|價格|消耗|動作|射程|範圍|目標|持續)[：:]')


def main():
    rows = []
    for p in sorted(glob.glob(os.path.join(ROOT, 'data', 'title', '*.json'))):
        d = json.load(io.open(p, encoding='utf-8'))
        child_names = []
        for s in d.get('sections', []):
            if s.get('kind') == 'children':
                child_names += [it.get('name', '') for it in s.get('items', [])]
        for s in d.get('sections', []):
            if s.get('kind') != 'features':
                continue
            for it in s.get('items', []):
                if it.get('children'):
                    continue
                text = it.get('text', '')
                reasons = []
                if STAT_RE.search(text):
                    reasons.append('屬性數值行')
                if BLOCK_RE.search(text):
                    reasons.append('數值區塊')
                if len(text) > 450 and re.search(r'如下|屬性|能力|專屬', text):
                    reasons.append('長文+如下/屬性')
                if any(cn and cn in text for cn in child_names):
                    reasons.append('提到既有子資料名')
                if reasons:
                    rows.append({
                        'resource': d.get('name'), 'level': it.get('level'), 'name': it.get('name'),
                        'len': len(text), 'reasons': '、'.join(reasons),
                        'preview': re.sub(r'\s+', ' ', text)[:90],
                    })
    lines = ['# 特性內嵌子資料候選（掃描）', '',
             '掃描 data/title/*.json 的 features：內文疑似夾帶召喚物／物品／招式規格（可拆成子資料來源）。',
             '判準：屬性數值行（力量6…）／數值區塊（體積：、攻擊：、防禦：、武器：…）／長文+「如下」／提到既有子資料名。', '',
             '| 資源 | 級 | 特性 | 字數 | 訊號 | 開頭 |', '|---|---|---|---:|---|---|']
    for r in rows:
        lines.append(f"| {r['resource']} | {r['level']} | {r['name']} | {r['len']} | {r['reasons']} | {r['preview']} |")
    lines += ['', f'（共 {len(rows)} 條候選；掃描日 2026-12-21）', '']
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    io.open(OUT, 'w', encoding='utf-8').write('\n'.join(lines))
    print('candidates', len(rows), '->', OUT)
    for r in rows:
        print(' -', r['resource'], r['level'], r['name'], r['len'], r['reasons'])


if __name__ == '__main__':
    main()
