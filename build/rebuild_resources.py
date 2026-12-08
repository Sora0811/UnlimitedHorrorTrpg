#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2.34 資源書重建（v5）。

與 v4 抽取器的差別：
  - 以「原始 HTML 區塊順序」為準，不做跨段落重排
  - 保留 <table>，輸出為 Markdown 表格（列欄對應不變）
  - 依 3.26 的閱讀節奏分層：頁 → 條目 → 等級 → 能力／分支 → 子項
  - 不使用「其他標籤」概括可辨識的結構

輸出為 Markdown；來源永遠是 Resource/資源/**/index.html。
"""
from __future__ import annotations

import argparse
import io
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import extract_v4 as v4  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "Resource"
SECTIONS = ["資源"]

# ---------------------------------------------------------------- 區塊切分

TABLE_RE = re.compile(r"(?is)<table\b.*?</table>")
BLOCK_RE = re.compile(r"(?is)<table\b.*?</table>|</p\s*>")
SEP_RE = re.compile(r"^[=\-—_]{6,}$")
LABEL_RE = re.compile(r"^([^：:]{1,14})[：:]\s*(.*)$", re.S)

LEVEL_PATTERNS = [
    re.compile(r"^(?P<head>[DCBAS]{1,3})\s*級\s*[：:]?\s*(?P<rest>.*)$"),
    re.compile(r"^(?P<head>第[一二三四五六七八九十百]+層)\s*[：:]?\s*(?P<rest>.*)$"),
    re.compile(r"^(?P<head>\d+\s*(?:[~～\-]\s*\d+)?\s*級)\s*[：:]?\s*(?P<rest>.*)$"),
]

SENTENCE_END = "。！？；"
SECTION_MARKS = ("*", "※", "◎", "●")
ENTRY_FIELDS = {"本質", "價格", "分類", "前提", "描述", "體積", "特性", "能量池", "技能樹", "屬性", "特殊", "創作者", "內容簡介",
                "專業", "威力值", "動作", "能耗", "成分", "射程", "持續"}


def table_rows(html: str):
    """<table> → [[cell, ...], ...]；合併儲存格以空字串補齊，保持欄位對應。"""
    rows = []
    for tr in re.findall(r"(?is)<tr\b.*?</tr>", html):
        cells = []
        for m in re.finditer(r"(?is)<t([dh])\b([^>]*)>(.*?)</t\1>", tr):
            attrs, inner = m.group(2), m.group(3)
            span = 1
            cs = re.search(r'colspan\s*=\s*"?(\d+)', attrs, re.I)
            if cs:
                span = max(1, int(cs.group(1)))
            cells.append(v4.plain(inner))
            cells.extend([""] * (span - 1))
        if any(c.strip() for c in cells):
            rows.append(cells)
    return rows


def parse_blocks(html: str):
    """原始 HTML → [('p', text) | ('table', rows)]，順序與原文一致。"""
    body = re.split(r"(?i)</head>", html, 1)[-1]
    out = []
    pos = 0
    FIELD_LIKE = re.compile(r"^(本質|價格|屬性|特性|特殊|前提|部位|描述|能量池|技能樹|先決條件|無限|分類|創作者|內容簡介)[：:]")
    SEP_ONLY = re.compile(r"^[=＝\-—_]{6,}$")

    for m in BLOCK_RE.finditer(body):
        chunk = body[pos:m.start()]
        if m.group(0).lower().startswith("<table"):
            out.append(("table", table_rows(m.group(0))))
        else:
            lines = [v4.plain(x) for x in re.split(r"(?i)<br[^>]*>", chunk)]
            lines = [x for x in lines if x]
            # 只有「含欄位行」或「含分隔線」的 <br> 區塊才拆行，避免把一般段落切碎
            if len(lines) >= 2 and (any(FIELD_LIKE.match(x) for x in lines)
                                    or any(SEP_ONLY.match(x) for x in lines)):
                for x in lines:
                    out.append(("p", x))
            else:
                t = v4.plain(chunk)
                if t:
                    for piece in v4._split_para(t):
                        if piece:
                            out.append(("p", str(piece)))
        pos = m.end()
    tail_html = body[pos:]
    tl = [v4.plain(x) for x in re.split(r"(?i)<br[^>]*>", tail_html)]
    tl = [x for x in tl if x]
    if len(tl) >= 2 and (any(FIELD_LIKE.match(x) for x in tl) or any(SEP_ONLY.match(x) for x in tl)):
        for x in tl:
            out.append(("p", x))
    else:
        tail = v4.plain(tail_html)
        if tail:
            for piece in v4._split_para(tail):
                if piece:
                    out.append(("p", str(piece)))
    return out


# ---------------------------------------------------------------- 語意判讀

def looks_like_sentence(t: str) -> bool:
    if t.endswith(SENTENCE_END):
        return True
    if len(t) > 24 and len(re.findall(r"[，。；：！？]", t)) >= 2:
        return True
    return False


def level_of(t: str):
    s = t.strip()
    for idx, pat in enumerate(LEVEL_PATTERNS):
        m = pat.match(s)
        if m:
            head = m.group("head").strip()
            rest = (m.group("rest") or "").strip()
            # 「D 級（每個 D+500）」的括號是價格註記，不算長句
            note = re.fullmatch(r"[（(][^（）()]{0,20}[）)]", rest)
            if not note and (len(rest) > 10 or re.search(r"[，。；！？]", rest)):
                return None
            # 純數字開頭但其實是散文（如 "1. 天仙"）不算等級
            if re.match(r"^\d", head) and rest.startswith("."):
                return None
            if idx == 0:
                head = head + " 級"
            return head, rest
    return None


NUM_ITEM_RE = re.compile(r"^(\d{1,2})\s*[：:.．、]\s*(\S.*)$", re.S)


def classify(text: str):
    t = text.strip()
    if not t:
        return None
    if SEP_RE.match(t):
        return ("sep",)
    # 骰表／編號列表（1：血統、8. 技能…）→ 列表項
    m = NUM_ITEM_RE.match(t)
    if m and len(m.group(2)) <= 80:
        return ("numitem", t)
    # 「D 級技能樹／法術／武功」這類是群組標題，不是等級
    if re.fullmatch(r"[DCBAS]{0,3}\s*級?[^：:]{0,8}(技能樹|法術|武功|招式|技能列表)\s*[：:]?", t):
        return ("name_or_section", t.rstrip("：:").strip())
    lv = level_of(t)
    if lv:
        return ("level", t.rstrip("：:").strip(), lv[1])
    m = LABEL_RE.match(t)
    if m:
        lab, val = m.group(1).strip(), m.group(2).strip()
        lab_clean = lab.lstrip("".join(SECTION_MARKS)).strip()
        if (v4.is_field_label(lab_clean) or lab_clean in ENTRY_FIELDS
                or lab_clean in ("顯性植入", "隱性植入", "部位", "先決條件", "無限")):
            return ("field", lab_clean, val)  # 保留原標籤，不改成別名
        if not val:
            return ("name_or_section", lab_clean)
        if len(lab_clean) <= 16 and not looks_like_sentence(lab_clean):
            return ("branch", lab_clean, val)
        return ("para", t)
    return ("para", t)


def is_name_like(t: str) -> bool:
    t = t.strip()
    # 名稱常帶英文別名括號（機殼工具－醜惡（Qliphort Scout）），長度只看中文部分
    core = re.sub(r"[（(][^）)]{1,40}[）)]\s*$", "", t).strip()
    if not t or len(core) > 18:
        return False
    if re.search(r"[。！？；]", t):
        return False
    if t.endswith("："):
        return False
    # 價格或純數字不是名稱（避免把 "D+300"、"1000" 當條目名吃掉）
    if re.fullmatch(r"[\d\s.,]+", t):
        return False
    if v4.parse_price(t)[0]:
        return False
    return True


# ---------------------------------------------------------------- 結構化

class Node:
    """輸出節點：('h', depth, text) / ('field', label, value) / ('para', t) / ('table', rows) / ('sep',)"""

    def __init__(self, kind, depth=0, a="", b=""):
        self.kind, self.depth, self.a, self.b = kind, depth, a, b

    def __repr__(self):
        return f"{self.kind}:{self.depth}:{self.a[:20]}"


def build_nodes(blocks, page_title: str):
    toks = []
    for kind, payload in blocks:
        if kind == "table":
            toks.append(("table", payload))
        else:
            c = classify(payload)
            if c:
                toks.append(c)

    # 「名稱 價格」寫在同一行（如 墨麒麟 S+10000）→ 拆成名稱＋價格欄位
    split_toks = []
    for tk in toks:
        if tk[0] == "para":
            m = re.match(r"^(.{2,24}?)\s+([DCBAS]{1,2}\s*\+\s*\d+)\s*$", tk[1])
            if m and is_name_like(m.group(1)):
                split_toks.append(("para", m.group(1).strip()))
                split_toks.append(("field", "價格", m.group(2).strip()))
                continue
        split_toks.append(tk)
    toks = split_toks

    # 連續的編號/骰表項目合併為列表
    merged = []
    run = []
    for tk in toks:
        if tk[0] == "numitem":
            run.append(tk[1])
            continue
        if len(run) >= 3 and not all(SEP_RE.match(x) for x in run):
            merged.append(("list", run))
        elif run:
            merged.extend(("numitem", x) for x in run)
        run = []
        merged.append(tk)
    if len(run) >= 3:
        merged.append(("list", run))
    elif run:
        merged.extend(("numitem", x) for x in run)
    toks = merged

    # --- 先判斷條目起點 ---
    def sig(i):
        for j in range(i, len(toks)):
            if toks[j][0] != "sep":
                return j
        return None

    # 第一段若與頁標題相同，視為頁標題本身（h1 已呈現），避免重複
    def _flat(t):
        t = re.sub(r"[—―–－\-]", "", t)
        return re.sub(r"\s+", "", t).strip().rstrip("：:")

    _j0 = sig(0)
    if _j0 is not None:
        _tk = toks[_j0]
        if _tk[0] in ("para", "name_or_section", "branch", "level"):
            _t = _tk[1]
            if _tk[0] == "branch":
                _t = _tk[1] + "：" + _tk[2]
            if _flat(_t) == _flat(page_title):
                del toks[_j0]

    # 群組標題：第一段為「X系列／X技能樹／X」且後面緊接分隔線 → 提升為 h2 群組，
    # 之後的條目整體降一層，保留原文的從屬關係。
    group_nodes = []
    group_flag = False
    _g = sig(0)
    if _g is not None and toks[_g][0] == "name_or_section":
        if _g + 1 < len(toks) and toks[_g + 1][0] == "sep":
            group_nodes.append(Node("h", 2, toks[_g][1]))
            del toks[_g]
            group_flag = True

    STRONG_FIELDS = {"屬性", "本質", "價格", "分類", "前提", "體積"}

    def _next_field(idx):
        j = sig(idx)
        return toks[j] if j is not None else None

    # 等級下若直接接「名稱＋強欄位」，視為等級群組（如改造每級兩個強化）
    level_group = False
    for i, tk in enumerate(toks):
        if tk[0] != "level":
            continue
        nxt = sig(i + 1)
        if nxt is None:
            continue
        p_tk = toks[nxt]
        if p_tk[0] == "para" and is_name_like(p_tk[1]):
            f = _next_field(nxt + 1)
            if f and f[0] == "field" and f[1] in STRONG_FIELDS:
                level_group = True
                break

    entry_starts = []          # (index, name)
    in_level = False
    in_section = False
    tree_ctx = False
    for i, tk in enumerate(toks):
        if tk[0] == "sep":
            in_level = False
            in_section = False
            continue
        if tk[0] == "name_or_section":
            in_section = True
            # 技能樹／法術型小節：其下的「名稱＋欄位」可成為條目
            if re.search(r"(技能樹|法術|武功|招式|技能列表)$", tk[1].strip()):
                tree_ctx = True
        if tk[0] == "level":
            in_section = False
            tree_ctx = False
            in_level = True
            continue
        if tk[0] == "name_or_section":
            j = sig(i + 1)
            nxt = toks[j] if j is not None else None
            if (nxt is not None and nxt[0] == "field" and nxt[1] in ENTRY_FIELDS
                    and not in_level):
                entry_starts.append((i, tk[1]))
            elif nxt is not None and nxt[0] in ("table", "level") and not in_level:
                entry_starts.append((i, tk[1]))
            continue
        if tk[0] == "para" and is_name_like(tk[1]):
            j = sig(i + 1)
            nxt_tk = toks[j] if j is not None else None
            if nxt_tk is not None and nxt_tk[0] == "field":
                if not in_level:
                    entry_starts.append((i, tk[1]))
                elif level_group and nxt_tk[1] in STRONG_FIELDS:
                    entry_starts.append((i, tk[1]))

    # 原文有「描述：隱藏的機殼內核－無神論」這種把名稱寫在描述欄位後的情況
    for i, tk in enumerate(toks):
        if tk[0] != "field" or tk[1] != "描述":
            continue
        val = tk[2].strip()
        if val[:1] in ("\u201c", "\u2018", "\u300c", "\u300e", "\"", "'"):
            continue          # 引號開頭是描述內容，不是資源名
        core = re.sub(r"[（(][^）)]{1,40}[）)]\s*$", "", val).strip()
        if not (2 <= len(core) <= 24) or re.search(r"[。，；！？：]", val):
            continue
        nxt = sig(i + 1)
        if nxt is None:
            continue
        n = toks[nxt]
        if n[0] == "field" and n[1] in ("屬性", "特性", "技能樹"):
            toks[i] = ("para", val)
            entry_starts.append((i, val))

    multi = len(entry_starts) > 1
    entry_depth = 3 if (group_flag or level_group) else (2 if multi else 1)
    level_depth = 2 if level_group else entry_depth + 1

    nodes = [Node("h", 1, page_title)] + group_nodes
    last_h = 1
    cur_base_depth = entry_depth
    cur_section_depth = 0
    cur_level_depth = 0

    def price_like(v):
        """只有「支線字母＋分數」「XP」「含分」才算價格；純數字多是屬性／效果值。"""
        v = v.strip()
        if not v:
            return False
        if not re.search(r"[DCBAS]{1,3}\s*\+|\d+\s*[xX]\s*[pP]|分|ＸＰ|XP", v):
            return False
        p, _, _ = v4.parse_price(v)
        return bool(p)

    # 頁首共通說明提到的名稱（如「能量池『炁』」）→ 後面的同名區塊掛回條目層
    pre_text = []
    for tk in toks:
        if tk[0] == "level":
            break
        if tk[0] == "field" and tk[1] == "能量池":
            pre_text.append(tk[2])
        elif tk[0] in ("para", "branch"):
            pre_text.append(tk[1])
    common_names = set()
    for nm in re.findall(r"[「『“]([^」』”]{1,10})[」』”]", "".join(pre_text)):
        common_names.add(nm.strip())
    for tk in toks:
        if tk[0] == "field" and tk[1] == "能量池":
            for nm in re.split(r"[，,、/]", tk[2]):
                nm = nm.strip()
                if 2 <= len(nm) <= 10:
                    common_names.add(nm)
        elif tk[0] == "field" and tk[1] == "技能樹":
            for nm in re.split(r"[，,、/]", tk[2].replace("開啓", "").replace("開啟", "")):
                nm = nm.strip()
                if 2 <= len(nm) <= 12:
                    common_names.add(nm)
    seen_level = False

    SUFFIXES = ("技能樹", "能量池", "系列", "列表")

    def _is_common(nm):
        nm = nm.strip()
        if nm in common_names:
            return True
        for c in common_names:
            if len(c) >= 2 and nm.endswith(c):
                return True
            if len(nm) >= 3 and nm and nm in c:
                return True
        # 同一後綴時比對前段（地仙技能樹 vs 地仙道技能樹）
        for suf in SUFFIXES:
            if not nm.endswith(suf):
                continue
            a = nm[: -len(suf)]
            for c in common_names:
                if not c.endswith(suf):
                    continue
                b = c[: -len(suf)]
                if a and b and (a.startswith(b) or b.startswith(a)):
                    return True
        return False

    for i, tk in enumerate(toks):
        kind = tk[0]
        if kind == "sep":
            cur_section_depth = 0
            if nodes and nodes[-1].kind != "sep":
                nodes.append(Node("sep"))
            continue
        if kind == "table":
            nodes.append(Node("table", 0, tk[1]))
            continue
        if kind == "list":
            nodes.append(Node("list", 0, list(tk[1])))
            continue
        if kind == "numitem":
            nodes.append(Node("para", 0, tk[1]))
            continue
        if kind == "field":
            nodes.append(Node("field", 0, tk[1], tk[2]))
            continue
        if kind == "para":
            start = [s for s in entry_starts if s[0] == i]
            if start:
                # 若目前在小節（如「D級XX技能樹」）之下，條目掛在小節內
                anchor = cur_section_depth
                inside = anchor > entry_depth
                depth = min(anchor + 1, 7) if inside else entry_depth
                cur_base_depth = depth
                if not inside:
                    cur_section_depth = 0
                last_h = depth
                if multi and tk[1].strip() != page_title:
                    nodes.append(Node("h", depth, tk[1]))
                elif tk[1].strip() != page_title:
                    if tk[1].strip() == page_title and all(n.kind != "h" or n.depth == 1 for n in nodes):
                        continue
                    nodes.append(Node("para", 0, tk[1]))
                continue
            j = sig(i + 1)
            nxt = toks[j] if j is not None else None
            if (is_name_like(tk[1]) and not re.search(r"\d", tk[1]) and nxt
                    and nxt[0] == "field" and nxt[1] in ENTRY_FIELDS
                    and last_h >= cur_base_depth + 1):
                depth = min(max(last_h, cur_base_depth) + 1, 6)
                nodes.append(Node("h", depth, tk[1]))
                last_h = depth
                continue
            if tk[1].strip() == page_title and all(n.kind != "h" or n.depth == 1 for n in nodes):
                continue
            nodes.append(Node("para", 0, tk[1]))
            continue
        if kind == "name_or_section":
            start = [s for s in entry_starts if s[0] == i]
            if start:
                anchor = cur_section_depth
                inside = anchor > entry_depth
                depth = min(anchor + 1, 7) if inside else entry_depth
                cur_base_depth = depth
                if not inside:
                    cur_section_depth = 0
                last_h = depth
                if multi and tk[1].strip() != page_title:
                    nodes.append(Node("h", depth, tk[1]))
                elif tk[1].strip() != page_title:
                    nodes.append(Node("para", 0, tk[1]))
                continue
            _nm = tk[1].strip()
            if (seen_level and _is_common(_nm)
                    and not any(t[0] == "level" for t in toks[i + 1:])):
                depth = min(entry_depth + 1, 7)
            else:
                base = cur_base_depth if cur_base_depth > entry_depth else entry_depth
                depth = min(base + 1, 6)
            nodes.append(Node("h", depth, tk[1]))
            cur_section_depth = depth
            last_h = depth
            continue
        if kind == "level":
            seen_level = True
            cur_level_depth = last_h + 1
            title = tk[1]
            depth = level_depth
            nodes.append(Node("h", depth, title))
            last_h = depth
            cur_base_depth = depth
            cur_section_depth = 0
            continue
        if kind == "branch":
            name, val = tk[1], tk[2]
            _nm0 = name.strip()
            if (seen_level and _is_common(_nm0)
                    and not any(t[0] == "level" for t in toks[i + 1:])):
                depth = min(entry_depth + 1, 7)
                nodes.append(Node("h", depth, name))
                if val:
                    nodes.append(Node("para", 0, val))
                continue
            if price_like(val):
                nodes.append(Node("h", min((cur_section_depth or cur_base_depth) + 1, 7), name))
                nodes.append(Node("field", 0, "價格", val))
                continue
            depth = min((cur_section_depth or cur_base_depth) + 1, 7)
            nodes.append(Node("h", depth, name))
            last_h = depth
            if val:
                nodes.append(Node("para", 0, val))
            continue

    # 標題階層平滑：不允許一次跳超過一層（h2 直跳 h4）
    prev = 1
    for n in nodes:
        if n.kind == "h":
            if n.depth > prev + 1 and prev >= 1:
                n.depth = prev + 1
            prev = n.depth

    return nodes, {"entries": len(entry_starts), "multi": multi}


# ---------------------------------------------------------------- 輸出

def render_md(nodes, source_rel: str) -> str:
    out = []
    prev_kind = None
    for n in nodes:
        if n.kind == "h":
            if out:
                out.append("")
            if n.depth > 6:
                out.append("**" + n.a + "**")
            else:
                out.append("#" * max(n.depth, 1) + " " + n.a)
            prev_kind = "h"
        elif n.kind == "sep":
            out.append("")
            out.append("---")
            out.append("")
            prev_kind = "sep"
        elif n.kind == "field":
            if prev_kind == "para":
                out.append("")
            line = f"{n.a}：{n.b}" if n.b else f"{n.a}："
            out.append(line)
            prev_kind = "field"
        elif n.kind == "list":
            if prev_kind in ("h", "sep", "table"):
                out.append("")
            for line in n.a:
                out.append("- " + line)
            out.append("")
            prev_kind = "list"
        elif n.kind == "para":
            if prev_kind in ("h", "sep", "table"):
                out.append("")
            out.append(n.a)
            prev_kind = "para"
        elif n.kind == "table":
            rows = n.a
            if not rows:
                continue
            width = max(len(r) for r in rows)
            rows = [r + [""] * (width - len(r)) for r in rows]
            if out and prev_kind not in ("h", "sep"):
                out.append("")
            out.append("| " + " | ".join(rows[0]) + " |")
            out.append("|" + "|".join(["---"] * width) + "|")
            for r in rows[1:]:
                out.append("| " + " | ".join(r) + " |")
            prev_kind = "table"

    text = "\n".join(out)
    text = re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"
    head = f"# {nodes[0].a}\n\n> 來源：`{source_rel}`\n\n"
    return head + text.split("\n", 1)[1].lstrip("\n") if text.startswith("# ") else head + text


def rebuild(rel: str, show_nodes=False):
    p = RES / rel / "index.html"
    if not p.is_file():
        raise SystemExit(f"找不到 {p}")
    html = io.open(p, encoding="utf-8").read()
    blocks = parse_blocks(html)
    title = rel.split("/")[-1]
    nodes, info = build_nodes(blocks, title)
    if show_nodes:
        for n in nodes:
            if n.kind == "table":
                print("TABLE", len(n.a), "列")
            elif n.kind == "field":
                print(f'  {" " * n.depth}欄位 {n.a}：{n.b[:40]}')
            elif n.kind == "h":
                print(f'{"#" * n.depth} {n.a[:50]}')
            elif n.kind == "para":
                print(f'    · {n.a[:50]}')
            else:
                print("---")
    return render_md(nodes, rel), info


def all_pages():
    pages = []
    for dp, _, fs in __import__("os").walk(RES / "資源"):
        if "index.html" in fs:
            pages.append(str(Path(dp).relative_to(RES)).replace("\\", "/"))
    return sorted(pages)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--path", help="單頁相對路徑，例如 資源/瞳術/六道輪迴眼")
    ap.add_argument("--all", action="store_true", help="整理 資源/ 全部頁面")
    ap.add_argument("--out", help="輸出資料夾（預設 build/v5-out）")
    ap.add_argument("--dump", action="store_true", help="印出節點結構")
    args = ap.parse_args()

    outdir = Path(args.out) if args.out else ROOT / "build" / "v5-out"
    if args.all:
        pages = all_pages()
        stats = []
        for n, rel in enumerate(pages, 1):
            md, info = rebuild(rel)
            target = outdir / (rel + ".md")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(md, encoding="utf-8")
            stats.append((rel, len(md), info["entries"], info["multi"]))
            if n % 100 == 0:
                print(f"  {n}/{len(pages)}")
        print(f"完成 {len(pages)} 頁 → {outdir}")
        multi = sum(1 for s in stats if s[3])
        print(f"  多條目頁 {multi}，單條目頁 {len(pages)-multi}，平均 {sum(s[1] for s in stats)//len(stats)} 字")
        return

    rel = args.path
    md, info = rebuild(rel, show_nodes=args.dump)
    if not args.dump:
        target = outdir / (rel + ".md")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(md, encoding="utf-8")
        print(f"{rel} → {target}  ({len(md)} 字, 條目 {info['entries']})")
    else:
        print(f"\n=== 條目 {info['entries']}，多條目={info['multi']} ===")


if __name__ == "__main__":
    main()
