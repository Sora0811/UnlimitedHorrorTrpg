# -*- coding: utf-8 -*-
import importlib.util
spec = importlib.util.spec_from_file_location(
    'v', r'D:\Codex\UHTRPG rulebook\build\exp_v6_verify.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
for n in ['資源_技藝_其他能力_六法聚合法', '資源_瞳術_火眼金睛', '資源_稱號_刺客類_唐門',
          '資源_血統_一次性血統_使徒系列', '資源_瞳術_六道輪迴眼']:
    r = m.check(n)
    print(n, {k: r.get(k) for k in ('src_chars', 'out_chars', 'missing', 'extra',
                                    'missing_top', 'extra_top')})
