#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""重建所有 v6 預覽頁（reader 重建會清空 reader/，預覽必須重跑）。

用法：python build/rebuild_previews.py
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable

STEPS = [
    ("瞳術預覽", ["build/exp_v6_preview.py", "瞳術"]),
    ("魔導書預覽", ["build/exp_v6_preview.py", "魔導書"]),
    ("魔導書回流（20 本）", ["build/exp_v6_merge_common.py"]),
    ("劍魔回流", ["build/exp_v6_merge_jianmo.py"]),
    ("荷布回流", ["build/exp_v6_merge_hobo.py"]),
]


def main() -> int:
    for name, args in STEPS:
        r = subprocess.run([PY, *args], cwd=ROOT, capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        status = "OK" if r.returncode == 0 else "FAIL"
        tail = (r.stdout or r.stderr).strip().splitlines()[-1:] or [""]
        print(f"[{status}] {name}：{tail[0][:80]}")
        if r.returncode != 0:
            return r.returncode

    previews = sorted(p for p in (ROOT / "reader" / "v6-preview").iterdir() if p.is_dir())
    print("\n預覽目錄：")
    for p in previews:
        n = len(list(p.rglob("*.html")))
        print(f"  {p.name}（{n} 頁）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
