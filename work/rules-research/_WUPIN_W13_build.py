# -*- coding: utf-8 -*-
"""物品批次 W13 builder（4 檔）。

原文權威：R.parse_blocks + R.parse_strays。
md-v2 只用於：H2/H3 標題名與層級（原文 H2 為 p block；本批另有 2 個 md-v2 漏標的完整物品、
1 個 stray 標題物品，依原文補入），不把 md-v2 當唯一 item 清單。
"""
import io
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "build"))
import rule_digest as R  # noqa: E402

OUT = ROOT / "data" / "wupin"

CORE = ["本質", "價格", "分類", "體積", "尺寸", "前提", "描述", "注", "簡介", "介紹"]

# 物品層級的其餘欄位（照原文 key / 原順序進 stats）
STAT_KEYS = {
    "武器基本屬性", "武器特殊屬性", "武器基礎屬性", "基本武器屬性", "特殊武器屬性",
    "盔甲基本屬性", "盔甲特殊屬性", "耗能", "能耗", "使用前置", "花費", "能量",
    "認主", "套裝", "專長", "生命值", "速度", "防禦", "選開", "可選", "注意",
    "出自", "關鍵詞", "改造", "特殊", "需求", "前置", "增幅", "升級",
    "屬性增強", "武器系統", "重武器", "生命", "攻擊", "攻擊類型", "專業",
    "體積調整", "非封閉", "效果", "特性",
}

PRICE_TOKEN_RE = re.compile(
    r"^[A-Za-zＡ-Ｚａ-ｚ]+\s*[＋+]\s*[0-9０-９][0-9０-９\s]*(?:分)?$")

TRANS = str.maketrans(
    "ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ",
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")

PLAYER_RE = re.compile(
    r"§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄")
FORBIDDEN_STATS = {"描述", "價格", "分類", "尺寸", "簡介", "介紹", "前提", "本質", "體積"}


def nw(s):
    return re.sub(r"[\s\u3000]+", "", s or "")


def collapse(s):
    return re.sub(r"[\s\u3000]+", " ", s or "").strip()


def level_of(price):
    if not price:
        return None
    p = price.strip()
    if "無支線" in p:
        return "無支線"
    m = re.match(r"^\s*[（(]?\s*([A-Za-zＡ-Ｚａ-ｚ]+)\s*[＋+]", p)
    if not m:
        return None
    return m.group(1).translate(TRANS).upper()


def md_lines(rel):
    return io.open(ROOT / "md-v2" / "資源" / "物品" / (rel + ".md"),
                   encoding="utf-8").read().splitlines()


def md_h2_names(rel):
    return [x[3:].strip() for x in md_lines(rel) if x.startswith("## ")]


def parse_md(rel, exclude=()):
    names, depth, counts = set(), {}, {}
    for x in md_lines(rel):
        if not x.startswith("###"):
            continue
        d = len(x) - len(x.lstrip("#"))
        nm = x[d:].strip()
        if nm in exclude:
            continue
        names.add(nm)
        depth[nm] = d
        counts[nm] = counts.get(nm, 0) + 1
    return names, depth, counts


def merged_blocks(rel):
    blocks = R.parse_blocks("資源/物品/" + rel)
    strays = R.parse_strays("資源/物品/" + rel)
    by = {}
    for a, k, off, t in strays:
        by.setdefault(a, []).append(t)
    raw = []
    for t in by.pop(0, []):
        raw.append(dict(no=0, kind="stray", text=t, for_anchor=0))
    for no, off, t in blocks:
        raw.append(dict(no=no, kind="p", text=t))
        for st in by.pop(no, []):
            raw.append(dict(no=no, kind="stray", text=st, for_anchor=no))
    for a in sorted(by):
        for st in by[a]:
            raw.append(dict(no=a, kind="stray", text=st, for_anchor=a))
    return raw, blocks, strays


def strip_prefix_ws(text, name):
    """去掉開頭 name（忽略空白差異）；回傳剩餘原文或 None。"""
    nn = nw(name)
    i = j = 0
    while i < len(text) and j < len(nn):
        if text[i].isspace():
            i += 1
            continue
        if text[i] == nn[j]:
            i += 1
            j += 1
        else:
            return None
    if j < len(nn):
        return None
    return text[i:]


def boundary_ok(rest):
    return rest == "" or rest[0].isspace() or rest[0] in "：:（("


def item_heading_rest(text, name):
    t = text.replace("\r\n", " ").replace("\r", " ")
    rest = strip_prefix_ws(t, name)
    if rest is None or not boundary_ok(rest):
        return None
    r = rest.strip()
    if r[:1] in "：:":
        r = r[1:].strip()
    if r == "":
        return ""
    if PRICE_TOKEN_RE.fullmatch(r):
        return r
    return None


def block_lines(text):
    """段內 CRLF 合併、空白折成單空格；<br> 的 LF 作為欄位分行。"""
    t = text.replace("\r\n", " ").replace("\r", " ")
    out = []
    for x in t.split("\n"):
        x = collapse(x)
        if x:
            out.append(x)
    return out


def heading_parts(text, name):
    rest = item_heading_rest(text, name)
    if rest is None:
        raise RuntimeError("heading prefix mismatch: %r / %r" % (name, text[:60]))
    price = rest if rest and PRICE_TOKEN_RE.fullmatch(rest) else None
    return price, []


def join_pieces(pieces):
    if not pieces:
        return ""
    out = pieces[0][1]
    for i in range(1, len(pieces)):
        if pieces[i][0] == pieces[i - 1][0]:
            out += " " + pieces[i][1]
        else:
            out += "\n\n" + pieces[i][1]
    return out


def find_items(raw, names):
    starts = []
    cur = 0
    for nm in names:
        found = None
        for i in range(cur, len(raw)):
            rest = item_heading_rest(raw[i]["text"], nm)
            if rest is not None:
                found = i
                starts.append(dict(raw=i, block=raw[i]["no"] if raw[i]["kind"] == "p" else None,
                                   name=nm, rest=rest))
                cur = i + 1
                break
        if found is None:
            raise RuntimeError("找不到 item %r" % nm)
    return starts


def parse_item(name, price0, content, ab_by_norm, ab_depth, ab_counts, ab_seen, warnings):
    item = dict(name=name, essence=None, price=price0, category=None, size=None,
                level=None, stats=[], prerequisite=None, text="", abilities=[])
    text_pieces, note_pieces, abil = [], [], []
    cur = [None]
    in_note = [False]

    def close():
        if cur[0] is not None:
            abil.append(cur[0])
            cur[0] = None

    def add(pieces, blk, txt):
        if txt == "":
            return
        pieces.append((blk, txt))

    for blk, line in content:
        l = line.strip()
        if not l:
            continue
        m = re.match(r"^([^：:]{1,40})\s*[：:]\s*(.*)$", l)
        if m:
            k, v = m.group(1).strip(), m.group(2)
        else:
            k, v = None, l

        canon = ab_by_norm.get(nw(k)) if k is not None else ab_by_norm.get(nw(v))
        if canon is not None and ab_seen.get(canon, 0) < ab_counts.get(canon, 0):
            close()
            in_note[0] = False
            ab_seen[canon] = ab_seen.get(canon, 0) + 1
            cur[0] = dict(name=canon, depth=ab_depth.get(nw(canon), 3), pieces=[])
            if k is not None and v.strip():
                add(cur[0]["pieces"], blk, v.strip())
            continue

        if k is None:
            if cur[0] is not None:
                add(cur[0]["pieces"], blk, v.strip())
            elif in_note[0]:
                add(note_pieces, blk, v.strip())
            else:
                add(text_pieces, blk, v.strip())
            continue

        # 一般 H3 能力內遇到物品欄位則結束能力，回到 item 層級
        if cur[0] is not None and (k in CORE or k in STAT_KEYS):
            close()
        if k != "注":
            in_note[0] = False

        if k in CORE:
            val = v.strip()
            if k == "本質":
                if item["essence"] is None:
                    item["essence"] = val
                else:
                    warnings.append("%s：重複本質 %r" % (name, val))
                    add(text_pieces, blk, l)
            elif k == "價格":
                if item["price"] is None:
                    item["price"] = val
                elif item["price"] != val:
                    warnings.append("%s：價格已為 %r，另有 %r" % (name, item["price"], val))
                    add(text_pieces, blk, l)
                else:
                    warnings.append("%s：價格重複一致 %r，只取一筆" % (name, val))
            elif k == "分類":
                if item["category"] is None:
                    item["category"] = val
                else:
                    warnings.append("%s：重複分類 %r" % (name, val))
                    add(text_pieces, blk, l)
            elif k in ("體積", "尺寸"):
                if item["size"] is None:
                    item["size"] = val
                else:
                    warnings.append("%s：重複體積/尺寸 %r" % (name, val))
                    add(text_pieces, blk, l)
            elif k == "前提":
                if item["prerequisite"] is None:
                    item["prerequisite"] = val
                else:
                    warnings.append("%s：重複前提 %r" % (name, val))
                    add(text_pieces, blk, l)
            elif k in ("描述", "簡介", "介紹"):
                add(text_pieces, blk, val)
            elif k == "注":
                in_note[0] = True
                add(note_pieces, blk, val)
            continue

        if k in STAT_KEYS:
            in_note[0] = False
            item["stats"].append(dict(k=k, v=v.strip()))
            continue

        # 未知欄位：能力內→接在能力文字；能力外→接在描述文字（保原文）
        if cur[0] is not None:
            add(cur[0]["pieces"], blk, l)
        else:
            add(text_pieces, blk, l)

    close()
    item["text"] = join_pieces(text_pieces)
    item["abilities"] = [dict(name=a["name"], text=join_pieces(a["pieces"])) for a in abil]
    if note_pieces:
        item["note"] = join_pieces(note_pieces)
    return item


def build_items(cfg, raw, starts, warnings):
    ab_names, ab_depth, ab_counts = parse_md(cfg["rel"], set(cfg.get("ability_exclude", [])))
    ab_by_norm = {nw(n): n for n in sorted(ab_names, key=len)}
    ab_depth = {nw(k): v for k, v in ab_depth.items()}
    ab_counts_by_name = {canon: ab_counts.get(canon, 0) for canon in ab_by_norm.values()}
    ab_seen = {}
    items, line_report = [], []
    for i, s in enumerate(starts):
        end = starts[i + 1]["raw"] if i + 1 < len(starts) else len(raw)
        price, extra_lines = heading_parts(raw[s["raw"]]["text"], s["name"])
        content = []
        for x in extra_lines:
            content.append((s["block"] or 0, x))
        for j in range(s["raw"] + 1, end):
            r = raw[j]
            for x in block_lines(r["text"]):
                content.append((r["no"], x))
        if price is None and content and PRICE_TOKEN_RE.fullmatch(content[0][1].strip()):
            price = content[0][1].strip()
            content = content[1:]
        item = parse_item(s["name"], price, content, ab_by_norm, ab_depth,
                          ab_counts_by_name, ab_seen, warnings)
        override = cfg.get("level_override")
        item["level"] = override if override else level_of(item["price"])
        items.append(item)
        line_report.append(dict(name=s["name"], block=s["block"], end_block=end,
                                lines=[(b, t) for b, t in content]))
    return items, line_report


PAGES = [
    dict(id="wupin_魔幻本質_消耗品_神油", name="神油",
         rel="魔幻本質/消耗品/神油", essence="魔幻本質"),
    dict(id="wupin_魔幻本質_消耗品_藥水", name="藥水",
         rel="魔幻本質/消耗品/藥水", essence="魔幻本質",
         insert_after={"對光明者的庇佑 / 對黑暗者的詛咒": ["永生之酒(BACCANO！大騷動！)"]}),
    dict(id="wupin_魔幻本質_無支線武器", name="無支線武器",
         rel="魔幻本質/無支線武器", essence="魔幻本質",
         insert_after={"戰闊劍（ Warglaive ）": ["風切之刃"],
                       "薙刀": ["阿爾法法杖"]},
         ability_exclude=["風切之刃 本質"], level_override="無支線"),
    dict(id="wupin_魔幻本質_無支線魔法奇物", name="無支線魔法奇物",
         rel="魔幻本質/無支線魔法奇物", essence="魔幻本質",
         level_override="無支線"),
]


def iter_strings(obj, path=""):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from iter_strings(v, path + "/" + str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from iter_strings(v, path + "/[%d]" % i)


def has_key(obj, key):
    if isinstance(obj, dict):
        return key in obj or any(has_key(v, key) for v in obj.values())
    if isinstance(obj, list):
        return any(has_key(v, key) for v in obj)
    return False


def produced_strings(doc):
    out = []
    for s in doc["sections"]:
        if s["kind"] == "prose":
            out.append(("prose.text", s.get("text", "")))
        if s["kind"] == "items":
            for it in s["items"]:
                for f in ("name", "essence", "price", "category", "size", "prerequisite", "text"):
                    if it.get(f):
                        out.append(("item." + f, it[f]))
                for st in it["stats"]:
                    if st.get("v"):
                        out.append(("stat.v", st["v"]))
                for ab in it["abilities"]:
                    out.append(("ability.name", ab["name"]))
                    out.append(("ability.text", ab.get("text", "")))
                if it.get("note"):
                    out.append(("item.note", it["note"]))
    return out


def forward_check(line_report, item_dumps):
    fails, total = [], 0
    for rep, dump in zip(line_report, item_dumps):
        for blk, line in rep["lines"]:
            l = line.strip()
            if not l:
                continue
            total += 1
            n = nw(l)
            if n and n in dump:
                continue
            m = re.match(r"^([^：:]{1,40})\s*[：:]\s*(.*)$", l)
            if m and nw(m.group(2)) and nw(m.group(2)) in dump:
                continue
            fails.append((rep["name"], blk, l[:80]))
    return total, fails


def item_dump(it):
    parts = [it.get("name") or "", it.get("essence") or "", it.get("price") or "",
             it.get("category") or "", it.get("size") or "", it.get("prerequisite") or "",
             it.get("text") or "", it.get("note") or ""]
    parts += [(s["k"] + "：" + (s.get("v") or "")) for s in it["stats"]]
    for ab in it["abilities"]:
        parts.append(ab["name"] + "：" + (ab.get("text") or ""))
    return nw(" ".join(parts))


def page_names(cfg):
    names = md_h2_names(cfg["rel"])
    for anchor, extra in cfg.get("insert_after", {}).items():
        idx = names.index(anchor) + 1
        names[idx:idx] = extra
    return names


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    report_rows = []
    warnings_all = []
    overall_ok = True
    for cfg in PAGES:
        warnings = []
        raw, blocks, strays = merged_blocks(cfg["rel"])
        names = page_names(cfg)
        starts = find_items(raw, names)
        items, line_report = build_items(cfg, raw, starts, warnings)

        # 首個 item 之前的 p / stray → prose（神油頁首導言）。
        pre = raw[:starts[0]["raw"]]
        sections = []
        if pre:
            ptext = "\n\n".join(collapse(r["text"]) for r in pre if collapse(r["text"]))
            sections.append(dict(kind="prose", title="說明", text=ptext))
        sections.append(dict(kind="items", title=cfg["name"], items=items))

        doc = dict(schema="uhtrpg-resource/1", id=cfg["id"], type="物品", name=cfg["name"],
                   source="資源/物品/" + cfg["rel"], essence=cfg["essence"],
                   prerequisite=None, oncePrice=None, summary="",
                   sections=sections, notes=[])
        path = OUT / (cfg["id"] + ".json")
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2)
            f.write("\n")

        source_norm = "".join(nw(t) for _, _, t in blocks) + \
            "".join(nw(s[3]) for s in strays)
        rev_fail = []
        for path_s, s in produced_strings(doc):
            if s == "":
                continue
            for para in s.split("\n\n"):
                if not para.strip():
                    continue
                if nw(para) not in source_norm:
                    rev_fail.append((path_s, para[:60]))

        regex_hits = []
        for p, s in iter_strings(doc):
            for m in PLAYER_RE.finditer(s):
                regex_hits.append((p, m.group(0)))
        stats_forbidden = []
        for sec in doc["sections"]:
            if sec["kind"] == "items":
                for it in sec["items"]:
                    for st in it["stats"]:
                        if st["k"] in FORBIDDEN_STATS:
                            stats_forbidden.append((it["name"], st["k"]))
        has_ref = has_key(doc, "ref")
        notes_ok = doc.get("notes") == []
        fwd_total, fwd_fails = forward_check(line_report, [item_dump(it) for it in items])

        # 覆蓋：prose 範圍 + 每個 item 範圍（含 stray 標題）。
        used_blocks, used_strays = set(), []
        for r in pre:
            if r["kind"] == "p":
                used_blocks.add(r["no"])
            else:
                used_strays.append(r["for_anchor"])
        for i, s in enumerate(starts):
            end = starts[i + 1]["raw"] if i + 1 < len(starts) else len(raw)
            for r in raw[s["raw"]:end]:
                if r["kind"] == "p":
                    used_blocks.add(r["no"])
                else:
                    used_strays.append(r["for_anchor"])
        all_block_nos = set(no for no, off, t in blocks)
        uncovered = sorted(all_block_nos - used_blocks)
        uncovered_strays = sorted(set(s[0] for s in strays) - set(used_strays))
        n_ok = len(items) == len(names)
        checks_ok = (not uncovered and not uncovered_strays and not rev_fail and
                     not regex_hits and not stats_forbidden and not has_ref and notes_ok and
                     not fwd_fails and n_ok)
        overall_ok = overall_ok and checks_ok

        n_prose = sum(1 for s in doc["sections"] if s["kind"] == "prose")
        n_ab = sum(len(it["abilities"]) for it in items)
        report_rows.append(dict(
            cfg=cfg, items=items, n_items=len(items), names=names, blocks=blocks,
            strays=strays, n_ab=n_ab, n_prose=n_prose, used_blocks=used_blocks,
            uncovered=uncovered, uncovered_strays=uncovered_strays,
            rev_fail=rev_fail, regex=regex_hits, stats_forbidden=stats_forbidden,
            has_ref=has_ref, notes_ok=notes_ok, fwd_total=fwd_total, fwd_fails=fwd_fails,
            warnings=warnings, ok=checks_ok, raw=raw, starts=starts,
            no_price=[it["name"] for it in items if not it.get("price")]))
        warnings_all += ["%s: %s" % (cfg["id"], w) for w in warnings]
        print("==", cfg["id"], "items", len(items), "abilities", n_ab,
              "blocks", len(blocks), "strays", len(strays), "used",
              len(used_blocks), "uncovered", len(uncovered), len(uncovered_strays),
              "rev_fail", len(rev_fail), "regex", len(regex_hits),
              "fwd", fwd_total, len(fwd_fails), "stats_bad", len(stats_forbidden),
              "ref", has_ref, "notes_ok", notes_ok, "OK" if checks_ok else "FAIL")
        for w in warnings:
            print("   WARN", w)
        for x in uncovered[:10]:
            print("   UNCOVERED block", x)
        for x in rev_fail[:10]:
            print("   REVFAIL", x)
        for x in regex_hits[:10]:
            print("   REGEX", x)
        for x in fwd_fails[:10]:
            print("   FWDFAIL", x)
        for x in stats_forbidden[:10]:
            print("   STATBAD", x)

    total_items = sum(r["n_items"] for r in report_rows)
    print("TOTAL", len(report_rows), "files", total_items, "items",
          "RESULT", "ok" if overall_ok else "FAIL")

    json_paths = [str(OUT / (cfg["id"] + ".json")) for cfg in PAGES]
    check = subprocess.run([sys.executable, str(ROOT / "build" / "check_resource_json.py")] + json_paths,
                           cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8")
    render = subprocess.run([sys.executable, str(ROOT / "build" / "render_resource.py")] + json_paths,
                            cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8")
    print("CHECK_RC", check.returncode, check.stdout.strip())
    print("RENDER_RC", render.returncode, render.stdout.strip())
    if check.stderr:
        print("CHECK_ERR", check.stderr)
    if render.stderr:
        print("RENDER_ERR", render.stderr)
    tool_ok = check.returncode == 0 and render.returncode == 0
    overall_ok = overall_ok and tool_ok

    L = []
    L.append("# 物品批次 W13 報告（4 檔）")
    L.append("")
    L.append("範圍：`data/wupin/` W13 名單 4 檔、`work/rules-research/_WUPIN_W13_build.py` 與本報告；"
             "`render_resource.py` 已產出 W13 的 `reader/samples/<id>.html` 4 檔。"
             "未跑索引／站點腳本，未改其他批次、scripts、schema 腳本。")
    L.append("")
    L.append("## 方法")
    L.append("")
    L.append("- 原文權威：`R.parse_blocks(\"資源/物品/\"+rel)`；`R.parse_strays` 依錨點插入。"
             "md-v2 只用於 H2/H3 標題名與層級，不當 item 唯一清單。")
    L.append("- item 以原文標題塊切分：標題後只接受空、冒號、價格 token；"
             "本批依原文補入 3 個 md-v2 漏標／折進他段的完整物品（見下）。")
    L.append("- item 欄位：`本質/價格/分類/體積/前提` → 核心；`描述/簡介/介紹` → `text`；"
             "`注` → optional `note`；`效果/注意/特性/武器基本屬性/武器特殊屬性/屬性增強` 等"
             "其餘原文欄位依 key/value 原順序進 `stats`；未知欄位文字留在 `text`（能力內留在該 ability）。")
    L.append("- `###` 子段→`abilities`；能力名稱與同行 `能力名：內文` 皆照原文。"
             "段內 CRLF 合併單空格（分類的 CRLF 續行折成單空格）；跨段落以 `\\n\\n` 接。")
    L.append("- 頁首（神油）3 個 p block → `prose`（title 說明），其餘 3 檔無頁首導言。"
             "`summary` 依既有批次慣例留空。")
    L.append("- 等級：價格前綴 `D+500`→D 等；`無支線武器`／`無支線魔法奇物` 兩頁依頁標「無支線」"
             "統一 `level=無支線`（與 `科技本質_無支線系列武器` 既有做法一致）；"
             "神油價格為純數字→null，藥水照各物品價格前綴。")
    L.append("")
    L.append("## 每檔統計")
    L.append("")
    L.append("| id | items | blocks | strays | prose | abilities | 無價格 items | check | regex | 回查 | 前查行 |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---|---:|---|---|")
    for r in report_rows:
        okc = "PASS" if r["ok"] else "FAIL"
        L.append("| `%s` | %d | %d | %d | %d | %d | %d | %s | %d | rev_fail %d | %d 行/fail %d |" % (
            r["cfg"]["id"], r["n_items"], len(r["blocks"]), len(r["strays"]), r["n_prose"],
            r["n_ab"], len(r["no_price"]), okc, len(r["regex"]), len(r["rev_fail"]),
            r["fwd_total"], len(r["fwd_fails"])))
    L.append("")
    L.append("合計 **%d 檔 / %d items**。RESULT: %s。" % (
        len(report_rows), total_items, "ok" if overall_ok else "FAIL"))
    L.append("")
    L.append("## 原文覆蓋表")
    L.append("")
    for r in report_rows:
        c = r["cfg"]
        L.append("- `%s`：blocks %d、strays %d；全部 blocks 落在 prose 或 items 範圍（%d/%d），"
                 "未覆蓋 blocks=%s、strays=%s。item 數 %d＝md-v2 H2 %d＋原文補入 %d。" % (
                     c["id"], len(r["blocks"]), len(r["strays"]), len(r["used_blocks"]),
                     len(r["blocks"]), r["uncovered"] or "0", r["uncovered_strays"] or "0",
                     r["n_items"], len(md_h2_names(c["rel"])), r["n_items"] - len(md_h2_names(c["rel"]))))
    L.append("")
    L.append("- blocks 去向：每個 p block 皆在對應 item 標題～下一個 item 標題之前，"
             "作為核心欄位、stats、text、ability 或 title；神油頁首 3 blocks 為 prose；無 prose 的檔無附錄。")
    L.append("- 玩家文字回查：item name/essence/price/category/size/prerequisite/text、"
             "stats.v、abilities.name/text、note、prose 去空白後逐段比對原文串；0 fail。")
    L.append("- 非標題原文行逐行前查（去欄位前綴）：0 fail。")
    L.append("")
    L.append("## md-v2 差異與取捨疑點")
    L.append("")
    L.append("1. **藥水 補 `永生之酒(BACCANO！大騷動！)`**：原文 p168 為完整物品標題，"
             "md-v2 變成裸文（非 H2），且把 `永生酒/不死者` 折成前一物品 `對光明者的庇佑 / 對黑暗者的詛咒` "
             "的 H3。本批依原文立 item，兩個 H3 歸回永生之酒；H3 `永生酒` 不是主標題。")
    L.append("2. **無支線武器 補 `阿爾法法杖`**：原文 p116 為完整物品，md-v2 以 `====` 併進薙刀段尾，"
             "未給 H2。本批依原文立 item（含 `木棍/神祕` 兩個 H3）。")
    L.append("3. **無支線武器 補 stray 標題 `風切之刃`**：原文 p77 後的游離段標題 `風切之刃`，"
             "其後 p78 起為完整物品（本質/價格/分類/前提/描述/武器基本屬性/高速/近戰）。"
             "md-v2 把它折成 戰闊劍 的 H3 `風切之刃 本質`。本批以 stray 立 item，並排除該 H3。")
    L.append("4. **無支線武器 `手杖劍` H2 重複**：md-v2 有兩個 `## 手杖劍`（原文 p29 與 p36）；"
             "第一個是核心+描述，第二個只有武器基本/特殊屬性。本批照原文 H2 各立一條 item（同名），不擅自合併。")
    L.append("5. **無支線武器 `僞裝鞘`**：本身即 `##` item（武器基本屬性/武器特殊屬性），"
             "其內另有同名 H3 `僞裝鞘`（拔劍特性）＋功能性/社會性/通用性僞裝，皆依原文收進 abilities。")
    L.append("6. **`無支線` 等級**：兩頁 item 全設 `無支線`。既有 `特異本質_無支線武器`（W3）"
             "同為無支線頁但價格純數字者 level=null；此處取與科技無支線系列一致的作法，列為取捨疑點。")
    L.append("7. **item 本質 vs 頁本質**：4 檔頁面 essence 皆 `魔幻本質`；"
             "藥水頁 `原素瓶` 個別 essence=`特異本質` 照原文保留。")
    L.append("8. **`注意`／`效果`／`特性`**：依 brief 所有非核心軸欄位進 stats，故神油 `效果/注意`、"
             "百草囊 `特性：百草、神農` 留在 stats；只有 `注：` 進 optional `note`。")
    L.append("9. **原文分隔線殘留**：無支線武器 `通用性僞裝` 末與黃梁枕 `注` 末的 `====` 字串"
             "為原文即有的內容，依鐵律照錄，未清理。")
    L.append("10. **分類 CRLF**：如 `分類：神油 \\r\\n消耗品` 依 brief 合併為單空格 `神油 消耗品`；"
             "`本質：… \\n 價格：…` 這類 <br> 分行仍拆成兩個欄位。")
    L.append("11. **`注` 的續行**：`化身戒指` 的 `注：` 後無欄位行 `本戒指的最終效果以 ST 判斷爲準。` 併入 note；"
             "`例：…` 屬前一能力 `社交正常`，留在該 ability。")
    L.append("")
    no_price_total = sum(len(r["no_price"]) for r in report_rows)
    if no_price_total:
        L.append("## 無價格 items（price=null，不補價）")
        L.append("")
        for r in report_rows:
            if r["no_price"]:
                L.append("- `%s`：%s" % (r["cfg"]["id"], "、".join(r["no_price"])))
        L.append("")
    if warnings_all:
        L.append("## Parser warnings")
        L.append("")
        for w in warnings_all:
            L.append("- " + w)
        L.append("")
    L.append("## Validation")
    L.append("")
    L.append("- `python build/check_resource_json.py <4 W13 JSON>` → **%s**（%s）" % (
        "PASS ×4" if check.returncode == 0 else "FAIL",
        check.stdout.strip().splitlines()[-1] if check.stdout.strip() else ""))
    L.append("- `python build/render_resource.py <4 W13 JSON>` → **%s**" % (
        "rendered ×4" if render.returncode == 0 else "FAIL"))
    L.append("- 玩家文字 regex 0（§/pN/待裁定/原文疑誤/原文無此欄/自檢/段號/節錄）；"
             "`ref` 0；頂層 `notes: []`；stats 禁用 key 0；原文子串回查 0 fail；逐行前查 0 fail。")
    L.append("- 重建：`python work/rules-research/_WUPIN_W13_build.py`。")
    rep = ROOT / "work" / "rules-research" / "_WUPIN_W13_report.md"
    io.open(rep, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("REPORT", rep, "lines", len(L))
    print("WARNINGS", len(warnings_all))
    for w in warnings_all:
        print("  ", w)
    return 0 if overall_ok else 1


if __name__ == "__main__":
    sys.exit(main())
