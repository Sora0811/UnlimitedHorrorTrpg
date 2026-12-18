# -*- coding: utf-8 -*-
import sys, io, re
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
names = ['暗器使','魔法職人','藥師','福音傳道者','人狩','魔弓術','魔法殺手','符咒術','紋章劍術','島田忍術','人偶使','肌肉支配者','馴獸師','業務員','你是那樣拉風的男人']
for n in names:
    t = Path(f'work/experiment/v6/reg/title_{n}.md').read_text(encoding='utf-8')
    head = t.split('## 1.')[0].strip().splitlines()
    print('='*30, n)
    print('\n'.join(head[:6]))
    secs = re.findall(r'^## .*$', t, re.M)
    print('SECTIONS:', ' | '.join(secs))
