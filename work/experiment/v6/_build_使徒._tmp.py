# -*- coding: utf-8 -*-
"""從原文段落切片組裝 v6 結構化 Markdown（保證一字不改）。"""
import re, pathlib, sys

BASE = pathlib.Path(r"D:\Codex\UHTRPG rulebook\work\experiment\v6")
NAME = "資源_血統_一次性血統_使徒系列"
raw = (BASE / "in" / f"{NAME}.txt").read_text(encoding="utf-8")

P = {}
for line in raw.splitlines():
    m = re.match(r"^\[p(\d+)\]\s?(.*)$", line)
    if m:
        P[int(m.group(1))] = m.group(2)
assert len(P) == 267, len(P)
assert sorted(P) == list(range(1, 268))

# ---- 區塊定義 -------------------------------------------------------------
H = lambda lv, pid: ("h", lv, pid)          # 標題（標籤切成 ### / 名稱整段）
L = lambda lv, txt: ("lit", lv, txt)        # 字面標題（原文無此字串，屬新增標記）
b = lambda pid: ("p", pid)                  # 段落原樣
q = lambda pid: ("q", pid)                  # 引用區塊
TBL = ("tbl", [153, 154, 155], list(range(156, 180)))

BLOCKS = [
    H(1, 1),
    L(2, "共通"),
    b(2), b(3), b(4), b(5), b(6),
    H(3, 7), b(8), b(9), b(10), b(11), b(12), b(13), b(14),
    H(3, 15), H(3, 16), H(3, 17), b(18),

    H(2, 19),
    b(20), b(21), b(22), b(23), b(24), b(25),
    H(3, 26), H(3, 27), H(3, 28),

    ("qg", [29, 30]),
    ("qg", [31, 32]),

    H(2, 33),
    b(34), b(35), b(36), b(37), b(38), b(39),
    H(3, 40),
    H(4, 41), b(42), b(43), b(44), b(45),
    H(4, 46), b(47), b(48), b(49), b(50), b(51), b(52),

    H(2, 53),
    b(54), b(55), b(56), b(57), b(58), b(59),
    H(3, 60), b(61),
    H(4, 62), b(63), b(64), b(65), b(66), b(67),

    H(2, 68),
    b(69), b(70), b(71), b(72), b(73), b(74),
    H(3, 75),
    H(3, 76), H(4, 78), b(79), b(80), b(81), b(82), b(83),
    H(3, 77), H(4, 84), b(85), b(86), b(87), b(88), b(89), b(90),

    H(2, 91),
    b(92), b(93), b(94), b(95), b(96), b(97),
    H(3, 98),

    H(2, 99),
    b(100), b(101), b(102), b(103), b(104), b(105),
    H(3, 106), H(3, 107),
    H(4, 108), b(109), b(110), b(111), b(112), b(113), b(114),
    H(3, 115), b(116), b(117),

    ("qg", [118, 119]),

    H(2, 120),
    b(121), b(122), b(123), b(124), b(125), b(126),
    H(3, 127), H(3, 128),

    H(2, 129),
    b(130), b(131), b(132), b(133), b(134), b(135),
    H(3, 136), b(137), b(138), b(139), b(140),

    H(2, 141),
    b(142), b(143), b(144), b(145), b(146), b(147),
    H(3, 148), H(3, 149), H(3, 150), b(151), b(152),
    TBL, b(180),

    H(2, 181),
    b(182), b(183), b(184), b(185), b(186), b(187),
    H(3, 188), b(189), b(190),

    H(2, 191),
    b(192), b(193), b(194), b(195), b(196), b(197),
    H(3, 198), b(199),
    H(3, 200), b(201), b(202), b(203), b(204), b(205),

    H(2, 206),
    b(207), b(208), b(209), b(210), b(211), b(212),
    H(3, 213), b(214), b(215), b(216),
    H(3, 217), H(3, 218), H(3, 219),

    H(2, 220),
    b(221), b(222), b(223), b(224), b(225), b(226),
    H(3, 227), b(228),
    H(3, 229),
    H(3, 230),
    H(4, 231), b(232), b(233), b(234), b(235), b(236), b(237),
    H(3, 238),
    H(4, 239), b(240), b(241), b(242), b(243),
    H(4, 244), b(245), b(246), b(247), b(248),

    H(2, 249),
    b(250), b(251), b(252), b(253), b(254), b(255),
    H(3, 256), H(3, 257),

    ("qg", [258, 259]),

    H(2, 260),
    b(261), b(262), b(263), b(264), b(265), b(266),
    H(3, 267),
]

# ---- 生成 -----------------------------------------------------------------
def split_label(t):
    i = t.find("：")
    if i < 0:
        return t, ""
    return t[:i], t[i + 1:].lstrip(" ") if False else t[i + 1:]

out = []          # 文字行
segments = []     # (路徑, [pids])
stack = []        # (level, title)
used = []
cur = None

def close():
    global cur
    cur = None

i = 0
while i < len(BLOCKS):
    blk = BLOCKS[i]
    kind = blk[0]
    if kind == "qg":
        pids = blk[1]
        out.append("\n".join("> " + P[p] for p in pids))
        used.extend(pids)
        cur = {"path": P[pids[0]], "pids": list(pids), "quote": True}
        segments.append(cur)
        i += 1
        continue
    if kind == "tbl":
        hdr, cells = blk[1], blk[2]
        rows = ["| " + " | ".join(P[j] for j in hdr) + " |", "|" + "---|" * len(hdr)]
        for r in range(0, len(cells), 3):
            rows.append("| " + " | ".join(P[j] for j in cells[r:r + 3]) + " |")
        out.append("\n".join(rows))
        pids = hdr + cells
        used.extend(pids)
        cur["pids"].extend(pids)
        i += 1
        continue
    i += 1
    if kind in ("h", "lit"):
        lv = blk[1]
        if kind == "h":
            title, body = split_label(P[blk[2]])
            pids = [blk[2]]
        else:
            title, body = blk[2], ""
            pids = []
        while stack and stack[-1][0] >= lv:
            stack.pop()
        stack.append((lv, title))
        out.append("#" * lv + " " + title)
        if body:
            out.append(body)
        path = " / ".join(t for _, t in stack)
        cur = {"path": path, "pids": pids}
        segments.append(cur)
        used.extend(pids)
    elif kind == "p":
        pid = blk[1]
        out.append(P[pid])
        used.append(pid)
        cur["pids"].append(pid)

assert sorted(used) == list(range(1, 268)), (
    "覆蓋錯誤 缺:" + str(sorted(set(range(1, 268)) - set(used))) +
    " 多:" + str(sorted({p for p in used if used.count(p) > 1})))
assert len(used) == 267

body_md = "\n\n".join(out)

# 段號對照
def fmt(ps):
    """連續段號壓成 p12–p18，不連續以、分隔。"""
    ps = sorted(ps)
    runs, s = [], ps[0]
    for a, bb in zip(ps, ps[1:] + [None]):
        if bb != a + 1:
            runs.append(f"p{s}–p{a}" if a != s else f"p{s}")
            s = bb
    return "、".join(runs)


rows = []
for s in segments:
    rows.append(f"| {s['path']} | {fmt(s['pids'])} |")

md = body_md + "\n\n---\n\n## 段號對照\n\n| 輸出位置 | 原文段號 |\n|---|---|\n" + "\n".join(rows) + "\n"

dst = BASE / "out" / f"{NAME}.md"
dst.write_text(md, encoding="utf-8")

# ---- 自檢 ----------------------------------------------------------------
STRIP = re.compile(r"[#>*`|\-—–―－=：:\s]")
from collections import Counter
src = Counter(STRIP.sub("", re.sub(r"(?m)^\[p\d+\]\s*", "", re.sub(r"(?m)^#.*$", "", raw))))
o = Counter(STRIP.sub("", body_md))
print("段數", len(P))
print("原文字元(已去標記)", sum(src.values()))
print("產出字元(已去標記)", sum(o.values()))
print("缺", sum((src - o).values()), "多", sum((o - src).values()), "多字:", "".join(k for k, _ in (o - src).most_common(30)))
print("缺字:", "".join(k for k, _ in (src - o).most_common(30)))
print("h1", len(re.findall(r"(?m)^#\s", body_md)), "h2", len(re.findall(r"(?m)^##\s", body_md)),
      "h3", len(re.findall(r"(?m)^###\s", body_md)), "h4", len(re.findall(r"(?m)^####\s", body_md)))
print("全文總字元", len(md), "對照表列數", len(rows))
