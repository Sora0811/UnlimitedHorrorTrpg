# -*- coding: utf-8 -*-
import re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
names = ['暗器使','魔法職人','藥師','福音傳道者','人狩','魔弓術','魔法殺手','符咒術','紋章劍術','島田忍術','人偶使','肌肉支配者','馴獸師','業務員','你是那樣拉風的男人']
for n in names:
    t=Path(f'work/experiment/v6/reg/title_{n}.md').read_text(encoding='utf-8')
    lines=t.splitlines()
    hdr=None; section=''
    for idx,line in enumerate(lines,1):
        s=line.strip()
        if s.startswith('## '): section=s
        if not s.startswith('|'): hdr=None; continue
        if re.match(r'^\|[\s\-:|]+\|$', s): continue
        cells=[c.strip() for c in s.strip('|').split('|')]
        if not hdr:
            hdr=cells; hdrline=idx
            continue
        if len(cells)!=len(hdr):
            print(f'{n} {section} line{idx}: cols {len(cells)} != {len(hdr)} :: {cells[:2]}')
    # detect suspicious merged labels
    for idx,line in enumerate(lines,1):
        s=line.strip()
        if s.startswith('|'):
            for lab in ['描述：','效果：','前提：','動作：','射程：','目標：','範圍：','持續：','消耗：','能耗：']:
                # only if appears not at start of cell
                if lab in s:
                    cells=[c.strip() for c in s.strip('|').split('|')]
                    for ci,c in enumerate(cells):
                        if lab in c and not c.startswith(lab):
                            print(f'{n} line{idx} cell{ci} contains inline {lab}: {c[:80]}')
                            break
