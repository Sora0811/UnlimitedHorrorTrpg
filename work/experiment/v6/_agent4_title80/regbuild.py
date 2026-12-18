# -*- coding: utf-8 -*-
from pathlib import Path
ROOT = Path(r"D:\Codex\UHTRPG rulebook")
OUT = ROOT / "work/experiment/v6/reg"

def esc(x):
    return str(x).replace("|", "\\|").replace("\r", " ").replace("\n", " ")

def table(header, rows):
    lines = ["| " + " | ".join(header) + " |", "|" + "|".join(["---"] * len(header)) + "|"]
    for r in rows:
        assert len(r) == len(header), (len(r), len(header), r[:2])
        lines.append("| " + " | ".join(esc(c) for c in r) + " |")
    return "\n".join(lines)

def build(name, typ, sections, source, date="2026-12-18", parent=None, role=None,
          s1_rows=None, desc=None, s1_notes="", s2=None, s2_notes="", s3=None, s3_notes="",
          s4=None, s4_notes="", s5_parts=None, s5_notes="", s6=None, s6_notes="",
          s7_rows=None, s7_notes="", s8=None, s8_bullets=None, extra_meta=None):
    L = [f"# REG｜{name}", "", f"- type: {typ}", f"- sections: {sections}"]
    if parent: L.append(f"- parent: {parent}")
    if role: L.append(f"- role: {role}")
    L += [f"- source: {source}", f"- date: {date}", ""]
    if s1_rows is not None:
        L += ["## 1. 身分", "", table(["欄位", "內容", "段號"], s1_rows), ""]
        if desc is not None:
            L += [f"總描述：{desc}", ""]
        if s1_notes:
            L += [s1_notes.strip(), ""]
    if s2 is not None:
        hdr, rows, title = s2
        L += [f"## 2. {title}", "", table(hdr, rows), ""]
        if s2_notes:
            L += [s2_notes.strip(), ""]
    if s3 is not None:
        hdr, rows = s3
        L += ["## 3. 特性清單", "", table(hdr, rows), ""]
        if s3_notes:
            L += [s3_notes.strip(), ""]
    if s4 is not None:
        hdr, rows = s4
        L += ["## 4. 附屬區塊", "", table(hdr, rows), ""]
        if s4_notes:
            L += [s4_notes.strip(), ""]
    if s5_parts is not None:
        L += ["## 5. 子資源（技能）", ""]
        for p in s5_parts:
            if isinstance(p, tuple) and len(p) == 3 and isinstance(p[1], list):
                L += [f"### {p[0]}", "", table(p[1], p[2]), ""]
            elif isinstance(p, tuple) and len(p) == 2 and isinstance(p[0], list):
                L += [table(p[0], p[1]), ""]
            elif isinstance(p, str):
                L += [p.strip(), ""]
        if s5_notes:
            L += [s5_notes.strip(), ""]
    if s6 is not None:
        hdr, rows = s6[0], s6[1]
        L += ["## 6. 額度核算", "", table(hdr, rows), ""]
        if s6_notes:
            L += [s6_notes.strip(), ""]
    if s7_rows is not None:
        L += ["## 7. 未解／待裁定", "", table(["#", "類別", "段號", "現象", "為何無法判定", "需要裁定"], s7_rows), ""]
        for r in s7_rows:
            a,c,phen,why,need = r[0],r[1],r[3],r[4],r[5]
            if len(phen)>30: print("TOO LONG 現象", name, a, len(phen), phen)
            if len(why)>40: print("TOO LONG 為何", name, a, len(why), why)
            if len(need)>20: print("TOO LONG 需要", name, a, len(need), need)
        if s7_notes:
            L += [s7_notes.strip(), ""]
    if s8 is not None:
        hdr, rows = s8
        L += ["## 8. 自檢", "", table(hdr, rows), ""]
        if s8_bullets:
            L += [s8_bullets.strip(), ""]
    text = "\n".join(L).rstrip() + "\n"
    path = OUT / f"title_{name}.md"
    path.write_text(text, encoding="utf-8")
    print("wrote", path.name, len(text), "chars")
    return path

