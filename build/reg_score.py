#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""REG 一致性評分 v2：以「結構鍵」比對（級＋名稱／價格／差異），忽略自由文字。

用法：python build/reg_score.py A.md B.md
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

SEC = re.compile(r"^##\s*(\d)\.")
MARK = re.compile(r"[（(]\s*(雙|三|四|八|負|雙負|正負|三正一負)?\s*特[性新]\s*[）)]")
CITE = re.compile(r"(撰寫規則|總綱)\s*[pP]\d+")
PARA = re.compile(r"[pP§]\d+(\s*[–\-~～]\s*[pP§]?\d+)?")


def sections(path: Path) -> dict[str, list[str]]:
    out, cur = {}, None
    for line in path.read_text(encoding="utf-8").split("\n"):
        m = SEC.match(line.strip())
        if m:
            cur = m.group(1)
            out[cur] = []
        elif cur is not None:
            out[cur].append(line)
    return out


def table(lines: list[str]) -> list[list[str]]:
    res = []
    for line in lines:
        s = line.strip()
        if not s.startswith("|") or re.match(r"^\|[\s\-:|]+\|$", s):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if cells:
            res.append(cells)
    return res


def clean(s: str) -> str:
    s = CITE.sub("", s)
    s = PARA.sub("", s)
    s = MARK.sub("", s)
    s = re.sub(r"[（(][^）)]{0,6}[）)]", "", s)
    return re.sub(r"\s+", "", s)


def keys(sec: str, lines: list[str]) -> set[str]:
    rows = table(lines)
    if not rows:
        return set()
    hdr = [clean(c) for c in rows[0]]
    out = set()
    for r in rows[1:]:
        c = [clean(x) for x in r]
        if sec in ("2", "6"):
            # 級 + 差異（§6 第 7 欄）或 級 + 價格（§2）
            lv = c[0]
            val = c[-2] if sec == "6" else (c[1] if len(c) > 1 else "")
            out.add(f"{lv}|{val}")
        elif sec in ("3", "5"):
            out.add(f"{c[0]}|{c[1]}" if len(c) > 1 else c[0])
        else:
            out.add("|".join(c[:2]))
    return out


def main():
    a, b = Path(sys.argv[1]), Path(sys.argv[2])
    sa, sb = sections(a), sections(b)
    print(f"== {a.name} ↔ {b.name}")
    scores = []
    for sec in sorted(set(sa) | set(sb), key=int):
        ka, kb = keys(sec, sa.get(sec, [])), keys(sec, sb.get(sec, []))
        if not ka and not kb:
            continue
        inter = len(ka & kb)
        union = len(ka | kb) or 1
        j = inter / union
        scores.append((sec, j))
        flag = "✅" if j >= 0.75 else "⚠️" if j >= 0.4 else "❌"
        print(f"§{sec}  結構鍵一致 {j:5.1%}  {flag}   A={len(ka)} B={len(kb)}")
        only = list(ka ^ kb)[:3]
        for o in only:
            print(f"     差異鍵：{o[:60]}")

    if scores:
        avg = sum(s for _, s in scores) / len(scores)
        print(f"\n平均 {avg:.1%}；判定：{'高' if avg>=0.75 else '中' if avg>=0.5 else '低'}")


if __name__ == "__main__":
    main()
