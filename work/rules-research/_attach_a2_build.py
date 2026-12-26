# -*- coding: utf-8 -*-
"""A2：為 18 個稱號 JSON 補上 REG §4「附屬」attachments。

用法：
  python work/rules-research/_attach_a2_build.py --dry     # 只列草稿，不寫檔
  python work/rules-research/_attach_a2_build.py           # 寫入 JSON
  python work/rules-research/_attach_a2_build.py --verify  # 只驗證現有 JSON

文字一律取自 Resource 原文（rule_digest.parse_blocks），多段以 "\n\n" 連接；
需要切段時只做連續子字串切片（不改字）。
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "build"))
import rule_digest  # noqa: E402

REG_DIR = ROOT / "work" / "experiment" / "v6" / "reg"
DATA_DIR = ROOT / "data" / "title"

# 名稱 -> (source rel, [(name, relation, [(block, start_marker, mode), ...]), ...])
# parts 元素：int = 整段；tuple = (段號, 開始字串[, "last"])，從該字串起取到段尾。
D = {
    "島田忍術": ("資源/稱號/戰士類/島田忍術", [
        ("合金武士刀", "生成", [10]),
        ("合金肋差", "生成", [10]),
        ("多功能特種弓", "生成", [10]),
        ("合金羽箭", "生成", [10]),
    ]),
    "幻獸騎士": ("資源/稱號/戰士類/幻獸騎士", [
        ("幻獸武器", "生成", [(5, "幻獸武器", "last"), 6, 7]),
        ("幻獸盔甲", "生成", [8, 9, 10, 11, 12]),
    ]),
    "幻術師": ("資源/稱號/技巧類/幻術師", [
        ("迷宮模型", "裝備", [288, 289, 290, 291, 292, 293]),
    ]),
    "忍者": ("資源/稱號/刺客類/忍者", [
        ("求道玉", "生成", list(range(52, 61))),
    ]),
    "拔刀師": ("資源/稱號/戰士類/拔刀師", [
        ("刀鞘", "裝備", list(range(43, 52))),
    ]),
    "新格拳_颶風拳斗士": ("資源/稱號/肉搏類/新格拳_颶風拳斗士", [
        ("幻影分身", "生成", [155, 156, 157, 158]),
    ]),
    "時之驅魔師": ("資源/稱號/施法類/時之驅魔師", [
        ("月時計", "裝備", list(range(12, 23))),
    ]),
    "未來人": ("資源/稱號/技巧類/未來人", [
        ("初級粒子塔（錨點）", "生成", [29, 30]),
    ]),
    "桃花舞": ("資源/稱號/流派/其他流派/桃花舞", [
        ("桃花琴", "裝備", list(range(20, 32))),
        ("桃花人影", "生成", [113, 114]),
        ("分身（桃花逐影）", "生成", [140, 141, 142]),
    ]),
    "植物師": ("資源/稱號/技巧類/植物師", [
        ("能量豆", "構成", [36, 37, 38, 39]),
    ]),
    "死亡騎士": ("資源/稱號/黑暗類/死亡騎士", [
        ("符文武器", "生成", [170]),
    ]),
    "死神稱號": ("資源/稱號/戰士類/死神稱號", [
        ("斬魄刀（武器實體）", "生成", [37, 38, 39, 40, 41]),
        ("死霸裝（輕甲實體）", "生成", [43, 44, 45, 46, 47, 48]),
        ("這繩（繩索，分類：鞭）", "生成", list(range(132, 139))),
        ("始解解放能力（自創技能 A+4000）", "生成", [56]),
        ("卍解解放能力（自創技能 S+8000）", "生成", [69]),
        ("轉神體", "生成", [(67, "特殊地，你也可以在主神處花費500點獎勵點數購買轉神體")]),
    ]),
    "死靈牧者": ("資源/稱號/施法類/死靈牧者", [
        ("被喚醒的屍體", "生成", list(range(68, 82))),
        ("僕幽靈", "生成", list(range(218, 236))),
        ("幽靈騎槍", "裝備", [231]),
    ]),
    "炸彈支配者": ("資源/稱號/流派/黑暗流派/炸彈支配者", [
        ("炸彈魔眼", "生成", [11] + list(range(17, 29))),
        ("鬼怪魚", "生成", [12] + list(range(17, 29))),
        ("迅狼炸彈怪", "生成", [13] + list(range(17, 29))),
        ("鑽地炸彈魔", "生成", [14] + list(range(17, 29))),
    ]),
    "片翼我流": ("資源/稱號/流派/白刃流派/片翼我流", [
        ("光牆（閃光）", "生成", [132, 133]),
    ]),
    "犬神使": ("資源/稱號/黑暗類/犬神使", [
        ("犬神", "生成", list(range(5, 13))),
    ]),
    "獵人稱號": ("資源/稱號/戰士類/獵人稱號", [
        ("獵人執照", "裝備", list(range(71, 86))),
        ("百式觀音", "生成", list(range(531, 547))),
    ]),
    "琴絃師": ("資源/稱號/戰士類/琴絃師", [
        ("琴絃師專用手套", "裝備", [31]),
    ]),
}


def reg_sec4(title):
    """回傳 REG §4 表：list of dict（依表頭對照）。"""
    t = (REG_DIR / f"title_{title}.md").read_text(encoding="utf-8")
    m = re.search(r"(?ms)^## 4\.[^\n]*\n(.*?)(?=^## 5\.)", t)
    if not m:
        raise SystemExit(f"REG §4 not found: {title}")
    rows = [l.strip() for l in m.group(1).splitlines() if l.strip().startswith("|")]
    header = [c.strip() for c in rows[0].strip("|").split("|")]
    out = []
    for r in rows[2:]:
        cells = [c.strip() for c in r.strip("|").split("|")]
        d = dict(zip(header, cells))
        if not d.get("名稱") or d.get("名稱") == "無":
            continue
        out.append(d)
    return out


def make_text(blocks, parts, where):
    out = []
    for p in parts:
        if isinstance(p, int):
            no, start, mode = p, None, None
        else:
            no = p[0]
            start = p[1] if len(p) > 1 else None
            mode = p[2] if len(p) > 2 else None
        if no not in blocks:
            raise SystemExit(f"{where}: block p{no} not found")
        t = blocks[no]
        if start is not None:
            if mode == "last":
                i = t.rfind(start)
            else:
                i = t.find(start)
            if i < 0:
                raise SystemExit(f"{where}: marker not found in p{no}: {start!r}")
            t = t[i:]
        out.append(t.strip())
    return "\n\n".join(out)


def build_items(title):
    src, defs = D[title]
    blocks = {no: text for no, _off, text in rule_digest.parse_blocks(src)}
    items = []
    for name, relation, parts in defs:
        items.append({
            "name": name,
            "relation": relation,
            "text": make_text(blocks, parts, f"{title}/{name}"),
            "ref": None,  # 稍後由 REG 補
        })
    # 對照 REG §4：名稱、關係、段號範圍
    reg = reg_sec4(title)
    if len(reg) != len(items):
        raise SystemExit(f"{title}: REG §4 has {len(reg)} rows, definitions have {len(items)}")
    for it, row in zip(items, reg):
        if it["name"] != row["名稱"]:
            raise SystemExit(f"{title}: name mismatch def={it['name']!r} REG={row['名稱']!r}")
        if it["relation"] != row["關係"]:
            raise SystemExit(f"{title}: relation mismatch {it['name']}: {it['relation']!r} vs {row['關係']!r}")
        it["ref"] = row.get("段號範圍") or row.get("段號") or ""
        if not it["text"].strip():
            raise SystemExit(f"{title}: empty text for {it['name']}")
    return items


def section_of(title):
    return {"kind": "attachments", "title": "附屬", "items": build_items(title)}


def apply_title(title, dry=False):
    p = DATA_DIR / f"title_{title}.json"
    raw = p.read_bytes()
    d = json.loads(raw.decode("utf-8"))
    new_items = section_of(title)
    secs = d["sections"]
    existing = [s for s in secs if s.get("kind") == "attachments"]
    if existing:
        sec = existing[-1]
        have = {it.get("name") for it in sec.get("items", [])}
        added = [it for it in new_items["items"] if it["name"] not in have]
        sec.setdefault("items", []).extend(added)
        where = f"append to existing attachments section ({len(added)} new)"
    else:
        add = [it for it in new_items["items"] if it["name"] not in {x.get("name") for x in []}]
        # 放在最後一個 features 之後（保持其他 section 順序不動）
        idx = max(i for i, s in enumerate(secs) if s.get("kind") == "features") + 1
        secs.insert(idx, {"kind": "attachments", "title": "附屬", "items": add})
        where = f"new attachments section after features at index {idx}"
    if dry:
        print(f"DRY {title}: {where}")
        for it in new_items["items"]:
            print(f"  - {it['name']} | {it['relation']} | {it['ref']} | {len(it['text'])} chars")
            print(f"      start: {it['text'][:70].replace(chr(10), ' / ')}")
            print(f"      end  : {it['text'][-70:].replace(chr(10), ' / ')}")
        return
    out = json.dumps(d, ensure_ascii=False, indent=2).replace("\n", "\r\n").encode("utf-8")
    p.write_bytes(out)
    print(f"WROTE {title}: {where}; attachments={sum(len(s.get('items', [])) for s in secs if s.get('kind')=='attachments')}")


def verify(verbose=False):
    bad = 0
    for title in D:
        p = DATA_DIR / f"title_{title}.json"
        d = json.loads(p.read_text(encoding="utf-8"))
        reg = reg_sec4(title)
        secs = [s for s in d["sections"] if s.get("kind") == "attachments"]
        if len(secs) != 1:
            print(f"FAIL {title}: attachments sections = {len(secs)}")
            bad += 1
            continue
        items = secs[0].get("items", [])
        reg_names = [r["名稱"] for r in reg]
        names = [it.get("name") for it in items]
        ok = True
        if len(items) != len(reg):
            print(f"FAIL {title}: items {len(items)} != REG {len(reg)}; REG={reg_names} JSON={names}")
            ok = False
        if names != reg_names:
            print(f"FAIL {title}: names differ\n  REG ={reg_names}\n  JSON={names}")
            ok = False
        for it, r in zip(items, reg):
            if it.get("relation") != r["關係"]:
                print(f"FAIL {title}/{it.get('name')}: relation {it.get('relation')} != {r['關係']}")
                ok = False
            want_ref = r.get("段號範圍") or ""
            if it.get("ref") != want_ref:
                print(f"FAIL {title}/{it.get('name')}: ref {it.get('ref')} != {want_ref}")
                ok = False
            if not str(it.get("text", "")).strip():
                print(f"FAIL {title}/{it.get('name')}: empty text")
                ok = False
            for banned in ("§7", "待裁定", "原文無此欄"):
                if banned in str(it.get("text", "")):
                    print(f"FAIL {title}/{it.get('name')}: banned token {banned}")
                    ok = False
        if not ok:
            bad += 1
        elif verbose:
            print(f"OK {title}: {len(items)} items; refs={[it.get('ref') for it in items]}")
    print(f"verify: {len(D)} titles, bad={bad}")
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--only", default=None)
    args = ap.parse_args()
    if args.verify:
        raise SystemExit(1 if verify(verbose=True) else 0)
    titles = [args.only] if args.only else list(D)
    if args.only and args.only not in D:
        raise SystemExit(f"unknown title: {args.only}")
    for t in titles:
        apply_title(t, dry=args.dry)


if __name__ == "__main__":
    main()
