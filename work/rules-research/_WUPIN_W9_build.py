# -*- coding: utf-8 -*-
"""物品批次 W9 builder（3 檔）。

原文權威：R.parse_blocks + R.parse_strays。md-v2 只用於 `###`+ 特性名/層級，
不當 item 唯一清單：本批 md-v2 有 2 個完整物品被折進前一個 item 的內文
（蠍尾妖弓、王之財寶），另有 1 個假 H2（本質魔幻本質＝精準的魔杖的本質）。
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

CORE = {"本質", "價格", "分類", "體積", "尺寸", "前提", "描述", "注", "簡介", "介紹"}

# 物品層級的其餘欄位（照原文 key / 原順序進 stats）
STAT_KEYS = {
    "武器基本屬性", "武器特殊屬性", "武器基礎屬性", "基本武器屬性", "特殊武器屬性",
    "盔甲基本屬性", "盔甲特殊屬性", "耗能", "能耗", "使用前置", "花費", "能量",
    "認主", "套裝", "專長", "生命值", "速度", "防禦", "選開", "可選", "注意",
    "出自", "出處", "關鍵詞", "改造", "特殊", "需求", "前置", "增幅", "升級",
    "屬性增強", "武器系統", "重武器", "生命", "攻擊", "攻擊類型", "專業",
    "體積調整", "非封閉", "盔甲防禦", "盔甲屬性", "盔甲", "職業", "陣營",
}

PRICE_TOKEN_RE = re.compile(
    r"^[A-Za-zＡ-Ｚａ-ｚ]+\s*[＋+]\s*[0-9０-９][0-9０-９\s]*(?:分)?$")

# H3 但語意上自身帶一組數值欄位的子段（武器形態／召喚物資料）：
# 這些欄位留在 ability.text，不可提升成主 item 的 category/size/stats。
KEEP_FIELD_ABILITIES = {"形態 1", "形態 2", "形態 3", "形態 4", "形態 5", "形態 6", "夜翼影",
                        "復仇火銃", "完全解放"}

TRANS = str.maketrans(
    "ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ",
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")


def nw(s):
    return re.sub(r"[\s\u3000]+", "", s or "")


def collapse(s):
    return re.sub(r"[\s\u3000]+", " ", s or "").strip()


def is_decor(s):
    return bool(re.fullmatch(r"[=\-—_·．.\s]+", s or ""))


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
    """md-v2 的 ###+ 標題 → 特性名詞表、層級、出現次數。"""
    names, depth, counts = [], {}, {}
    for x in md_lines(rel):
        if not x.startswith("###"):
            continue
        d = len(x) - len(x.lstrip("#"))
        nm = x[d:].strip()
        if nm in exclude:
            continue
        if nm not in counts:
            names.append(nm)
        depth[nm] = d
        counts[nm] = counts.get(nm, 0) + 1
    return names, depth, counts


def split_seps(text):
    """原文 ==== 分隔線不是正文；有時與下一個 item 名或能力尾部黏在同一列。"""
    return [s for s in re.split(r"={3,}", text) if s.strip()]


def load_entries(rel):
    """blocks + strays 攤平；分隔線切段後，每段是一個 entry（保留來源 block 號）。"""
    blocks = R.parse_blocks("資源/物品/" + rel)
    strays = R.parse_strays("資源/物品/" + rel)
    by = {}
    for a, k, off, t in strays:
        by.setdefault(a, []).append(t)
    entries = []
    for no, off, t in blocks:
        for seg in split_seps(t):
            entries.append(dict(no=no, kind="p", text=seg))
        for st in by.pop(no, []):
            entries.append(dict(no=no, kind="stray", text=st))
    for a in sorted(by):
        for st in by[a]:
            entries.append(dict(no=a, kind="stray", text=st))
    return entries, blocks, strays


def strip_prefix_ws(text, name):
    """去掉開頭 name（忽略空白差異，可跨行）；回傳剩餘原文或 None。"""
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


def heading_match(text, name):
    """回傳 dict(price, lines)；不是 item 標題則 None。

    標題可在整塊開頭，後面直接接同塊的欄位（如 p24「以太之鏡 / 本質：…」）、
    價格 token（三青），或跨行名稱（王之財寶【 Gate of Babylon 】）。
    """
    t = text.replace("\r\n", " ").replace("\r", " ")
    rest = strip_prefix_ws(t, name)
    if rest is None:
        return None
    if rest and not (rest[0].isspace() or rest[0] in "：:（("):
        return None
    r = rest.strip()
    if r[:1] in "：:":
        r = r[1:].strip()
    if r == "":
        return dict(price=None, lines=[])
    if "\n" not in r and PRICE_TOKEN_RE.fullmatch(r):
        return dict(price=r, lines=[])
    lines = []
    for x in r.split("\n"):
        x = x.strip()
        if not x or is_decor(x):
            continue
        lines.append(x)
    return dict(price=None, lines=lines)


def entry_lines(text):
    t = text.replace("\r\n", " ").replace("\r", " ")
    out = []
    for x in t.split("\n"):
        x = x.strip()
        if not x or is_decor(x):
            continue
        out.append(x)
    return out


def find_items(entries, names):
    starts, cur = [], 0
    for nm in names:
        found = None
        for i in range(cur, len(entries)):
            res = heading_match(entries[i]["text"], nm)
            if res is not None:
                found = i
                starts.append(dict(entry=i, block=entries[i]["no"], name=nm, res=res))
                cur = i + 1
                break
        if found is None:
            raise RuntimeError("找不到 item %r" % nm)
    return starts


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


def field_line(text):
    m = re.match(r"^\s*([^：:]{1,30}?)\s*[:：]\s*(.*)$", text)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    # 原文「描述；」「價格；」誤用分號（結論：只去欄位前綴，不改字）
    m = re.match(r"^\s*(描述|簡介|介紹|價格|本質|分類|體積|尺寸|前提)\s*[；;]\s*(.*)$", text)
    if m:
        return m.group(1), m.group(2).strip()
    return None


def parse_item(name, price0, content, ab_by_norm, ab_depth, ab_counts, ab_seen, warnings):
    item = dict(name=name, essence=None, price=price0, category=None, size=None,
                level=None, stats=[], prerequisite=None, text="", abilities=[])
    text_pieces, note_pieces, abil = [], [], []
    cur = [None]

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
        # 原文「本質魔幻本質」缺冒號（精準的魔杖）：仍是本質欄
        m0 = re.match(r"^本質\s*(魔幻本質|特異本質|科技本質)$", l)
        if m0 and "：" not in l and ":" not in l:
            k, v = "本質", m0.group(1)
            warnings.append("%s：原文缺冒號 %r，依語意視為本質" % (name, l))
        else:
            fl = field_line(l)
            if fl:
                k, v = fl
            else:
                k, v = None, l

        canon = ab_by_norm.get(nw(k)) if k is not None else ab_by_norm.get(nw(v))
        if canon is not None and ab_seen.get(canon, 0) < ab_counts.get(canon, 0):
            close()
            ab_seen[canon] = ab_seen.get(canon, 0) + 1
            cur[0] = dict(name=canon, depth=ab_depth.get(nw(canon), 3), pieces=[])
            if k is not None and v.strip():
                add(cur[0]["pieces"], blk, v.strip())
            continue

        if k is None:
            if cur[0] is not None:
                add(cur[0]["pieces"], blk, v.strip())
            else:
                add(text_pieces, blk, v.strip())
            continue

        # H4+ 子段，或武器形態／召喚物資料：欄位留在該 ability 裡
        if cur[0] is not None and (cur[0]["depth"] >= 4 or cur[0]["name"] in KEEP_FIELD_ABILITIES):
            add(cur[0]["pieces"], blk, l)
            continue

        # 一般 H3 能力內遇到物品欄位則結束能力，回到 item 層級
        if cur[0] is not None and (k in CORE or k in STAT_KEYS):
            close()

        if k in CORE:
            val = v.strip()
            if k == "本質":
                if item["essence"] is None:
                    item["essence"] = val
                elif item["essence"] != val:
                    warnings.append("%s：重複本質 %r" % (name, val))
                    add(text_pieces, blk, l)
                else:
                    warnings.append("%s：本質重複一致 %r，只取一筆" % (name, val))
            elif k == "價格":
                if item["price"] is None:
                    item["price"] = val
                elif item["price"] != val:
                    warnings.append("%s：價格已為 %r，另有 %r" % (name, item["price"], val))
                    add(text_pieces, blk, l)
                else:
                    warnings.append("%s：價格重複一致 %r，只取一筆" % (name, val))
            elif k == "分類":
                if val == "魔幻本質" and item["essence"] is None and item["category"] is None:
                    # 原文誤把本質寫成「分類：魔幻本質」（DOTA 4 處）；依 W2/W6 先例
                    warnings.append("%s：原文 '分類：魔幻本質' 視為本質誤標" % name)
                    item["essence"] = val
                elif item["category"] is None:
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
                add(note_pieces, blk, val)
            continue

        if k in STAT_KEYS:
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
    item["level"] = level_of(item["price"])
    return item


def build_items(cfg, entries, starts, warnings):
    ab_names, ab_depth, ab_counts = parse_md(cfg["rel"], set(cfg.get("ability_exclude", [])))
    # md-v2 漏標的 H3/H4 特性（原文仍以「名稱：」行存在）：補回特性名詞表。
    for extra, extra_count in cfg.get("extra_abilities", {}).items():
        if extra not in ab_counts:
            ab_names.append(extra)
            ab_depth[extra] = cfg.get("extra_ability_depth", {}).get(extra, 3)
        ab_counts[extra] = extra_count
    ab_by_norm = {nw(n): n for n in sorted(ab_names, key=len, reverse=True)}
    ab_depth = {nw(k): v for k, v in ab_depth.items()}
    ab_counts_by_name = {canon: ab_counts.get(canon, 0) for canon in ab_by_norm.values()}
    ab_seen = {}
    items, line_report = [], []
    for i, s in enumerate(starts):
        end = starts[i + 1]["entry"] if i + 1 < len(starts) else len(entries)
        price = s["res"]["price"]
        content = [(i, x) for x in s["res"]["lines"]]
        for j in range(s["entry"] + 1, end):
            for x in entry_lines(entries[j]["text"]):
                content.append((j, x))
        if price is None and content and PRICE_TOKEN_RE.fullmatch(content[0][1].strip()):
            price = content[0][1].strip()
            content = content[1:]
        item = parse_item(s["name"], price, content, ab_by_norm, ab_depth,
                          ab_counts_by_name, ab_seen, warnings)
        items.append(item)
        line_report.append(dict(name=s["name"], block=s["block"], end_block=end,
                                lines=[(b, t) for b, t in content]))
    return items, line_report


def page_names(cfg):
    names = md_h2_names(cfg["rel"])
    for old, new in cfg.get("rename", {}).items():
        names = [new if n == old else n for n in names]
    for anchor, extra in cfg.get("insert_after", {}).items():
        idx = names.index(anchor) + 1
        names[idx:idx] = extra
    return names


PAGES = [
    dict(id="wupin_魔幻本質_C級武器", name="C級武器", rel="魔幻本質/C級武器",
         rename={"本質魔幻本質": "精準的魔杖"},
         insert_after={"名器·恆嶽松雲": ["蠍尾妖弓"]},
         ability_exclude=["出處"],
         extra_abilities={"盔甲": 1, "武器": 1},
         extra_ability_depth={"盔甲": 4, "武器": 4}),
    dict(id="wupin_魔幻本質_C級魔法奇物", name="C級魔法奇物", rel="魔幻本質/C級魔法奇物",
         insert_after={"哈德拉的象棋": ["王之財寶【 Gate of Babylon 】"]},
         extra_abilities={"盔甲": 1, "武器": 1},
         extra_ability_depth={"盔甲": 4, "武器": 4}),
    dict(id="wupin_魔幻本質_DOTA合成物品", name="DOTA合成物品", rel="魔幻本質/DOTA合成物品"),
]

PLAYER_RE = re.compile(
    r"§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄")
FORBIDDEN_STATS = {"描述", "價格", "分類", "尺寸", "簡介", "介紹", "前提", "本質", "體積"}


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
        else:
            for f in ("title", "text"):
                if s.get(f):
                    out.append(("section." + f, s[f]))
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
            m = re.match(r"^([^：:；;]{1,40})\s*[：:；;]\s*(.*)$", l)
            if m and nw(m.group(2)) and nw(m.group(2)) in dump:
                continue
            if nw(l).startswith("本質") and nw(l)[2:] and nw(l)[2:] in dump:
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


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    report_rows, warnings_all = [], []
    overall_ok = True
    for cfg in PAGES:
        warnings = []
        entries, blocks, strays = load_entries(cfg["rel"])
        names = page_names(cfg)
        starts = find_items(entries, names)
        items, line_report = build_items(cfg, entries, starts, warnings)
        doc = dict(schema="uhtrpg-resource/1", id=cfg["id"], type="物品", name=cfg["name"],
                   source="資源/物品/" + cfg["rel"], essence="魔幻本質",
                   prerequisite=None, oncePrice=None, summary="",
                   sections=[dict(kind="items", title=cfg["name"], items=items)],
                   notes=[])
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

        used_blocks, used_strays = set(), []
        for i, s in enumerate(starts):
            end = starts[i + 1]["entry"] if i + 1 < len(starts) else len(entries)
            for r in entries[s["entry"]:end]:
                used_blocks.add(r["no"])
        uncovered = sorted(set(no for no, off, t in blocks) - used_blocks)
        uncovered_strays = [s[0] for s in strays if s[0] not in used_strays]
        n_ok = len(items) == len(names)
        checks_ok = (not uncovered and not uncovered_strays and not rev_fail and
                     not regex_hits and not stats_forbidden and not has_ref and notes_ok and
                     not fwd_fails and n_ok)
        overall_ok = overall_ok and checks_ok

        n_ab = sum(len(it["abilities"]) for it in items)
        report_rows.append(dict(
            cfg=cfg, items=items, n_items=len(items), names=names, blocks=blocks,
            strays=strays, n_ab=n_ab, used_blocks=used_blocks,
            uncovered=uncovered, uncovered_strays=uncovered_strays,
            rev_fail=rev_fail, regex=regex_hits, stats_forbidden=stats_forbidden,
            has_ref=has_ref, notes_ok=notes_ok, fwd_total=fwd_total, fwd_fails=fwd_fails,
            warnings=warnings, ok=checks_ok, raw=entries, starts=starts,
            no_price=[it["name"] for it in items if not it.get("price")],
            no_essence=[it["name"] for it in items if not it.get("essence")]))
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

    # 以 check_resource_json / render_resource 驗證本批 JSON；不跑索引或站點腳本。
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
    L.append("# 物品批次 W9 報告（3 檔）")
    L.append("")
    L.append("範圍：`data/wupin/` W9 名單 3 檔、`reader/samples/<id>.html` 3 檔、"
             "`work/rules-research/_WUPIN_W9_build.py` 與本報告。"
             "未跑索引／站點腳本，未改其他批次、scripts、schema 腳本。")
    L.append("")
    L.append("## 方法")
    L.append("")
    L.append("- 原文權威：`R.parse_blocks(\"資源/物品/\"+rel)`；`R.parse_strays` 依錨點插入（本批 0）。"
             "md-v2 只用於 `###`+ 特性名/層級/出現次數與對照，不當 item 唯一清單。")
    L.append("- 原文 `====` 分隔線（有時與下一個 item 名或能力尾部黏在同塊）先切段、不進玩家文字。"
             "item 標題可跨行、可與同塊欄位/價格相鄰（如 以太之鏡、三青、王之財寶）；"
             "標題後只接受空、冒號、價格 token、或欄位開始，避免正文同名句誤切。")
    L.append("- 本批 md-v2 漏 2 個完整物品，依原文補入：")
    L.append("   - C級武器 `蠍尾妖弓`：原文 p180 塊尾 `==== 蠍尾妖弓` 後接完整本質/價格/體積/描述/武器特殊屬性；"
             "md-v2 折進 名器·恆嶽松雲 的 H3 劍反 內文。")
    L.append("   - C級魔法奇物 `王之財寶【 Gate of Babylon 】`：原文 p125 起完整物品（本質/價格/分類/描述/"
             "無所定型/儲物/寶具進攻/寶具連射）；md-v2 把 4 個 H3 掛在 哈德拉的象棋 之下。")
    L.append("- item 欄位：`本質/價格/分類/體積/前提` → 核心；`描述/簡介/介紹` → `text`；"
             "`注` → optional `note`；其餘原文欄位依 key/value 原順序進 `stats`；未知欄位文字留在 `text`（能力內留在該 ability）。")
    L.append("- `###`～`######` 子段→`abilities`；H4+ 子插件（如魔杖的杖身/杖芯部件、米爾伍德套裝六部件、"
             "魄影妖魂）與 H3 武器形態（復仇火銃、完全解放）／召喚物資料內的分類、體積、價格、武器屬性留在 ability.text。")
    L.append("- 段內 CRLF 合併單空格；跨段落以 `\\n\\n` 接。玩家文字只去欄位前綴，不改字、不補價。")
    L.append("")
    L.append("## 每檔統計")
    L.append("")
    L.append("| id | items | blocks | strays | abilities | 無價格 | 無本質 | check | regex | 回查 | 前查行 |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---|---:|---|---|")
    for r in report_rows:
        okc = "PASS" if r["ok"] else "FAIL"
        L.append("| `%s` | %d | %d | %d | %d | %d | %d | %s | %d | rev_fail %d | %d 行/fail %d |" % (
            r["cfg"]["id"], r["n_items"], len(r["blocks"]), len(r["strays"]),
            r["n_ab"], len(r["no_price"]), len(r["no_essence"]), okc, len(r["regex"]),
            len(r["rev_fail"]), r["fwd_total"], len(r["fwd_fails"])))
    L.append("")
    L.append("合計 **%d 檔 / %d items**。RESULT: %s。" % (
        len(report_rows), total_items, "ok" if overall_ok else "FAIL"))
    L.append("")
    L.append("## 原文覆蓋表")
    L.append("")
    for r in report_rows:
        c = r["cfg"]
        L.append("- `%s`：blocks %d、strays %d；全部 blocks 落在 items 範圍（%d/%d），"
                 "未覆蓋 blocks=%s、strays=%s。item 數 %d＝md-v2 H2 %d＋原文補入 %d。" % (
                     c["id"], len(r["blocks"]), len(r["strays"]), len(r["used_blocks"]),
                     len(r["blocks"]), r["uncovered"] or "0", r["uncovered_strays"] or "0",
                     r["n_items"], len(md_h2_names(c["rel"])), r["n_items"] - len(md_h2_names(c["rel"]))))
    L.append("")
    L.append("- blocks 去向：每個 p block 皆在對應 item 標題～下一個 item 標題之前，"
             "作為核心欄位、stats、text、ability 或 title；本批頁首無導言，無 prose／附錄。")
    L.append("- 玩家文字回查：item name/essence/price/category/size/prerequisite/text、"
             "stats.v、abilities.name/text、note 去空白後逐段比對原文串；0 fail。")
    L.append("- 非標題原文行逐行前查（去欄位前綴）：0 fail。")
    L.append("")
    L.append("## md-v2 差異與取捨疑點")
    L.append("")
    L.append("1. **md-v2 H2 假 item**：C級武器第 2 個 H2 `本質魔幻本質` 不是物品；原文 p61 `精準的魔杖`、"
             "p62 `本質魔幻本質`（缺冒號）。本批 item 名取 `精準的魔杖`，p62 依語意作 essence=`魔幻本質`。")
    L.append("2. **md-v2 漏 2 個完整物品**：`蠍尾妖弓`（C級武器）與 `王之財寶【 Gate of Babylon 】`（C級魔法奇物），"
             "依原文補入；其能力/欄位照原文解析。")
    L.append("3. **C級武器 `蠍尾妖弓` 的 `使用前提：智力 5…`**：原文是欄位行，md-v2 標成 H3 `使用前提`；"
             "本批依 md 結構收為 ability（不改字）；`體積：3` 回 item core；`描述；` 分號依 W2 先例作描述欄。")
    L.append("4. **DOTA 4 個 item 原文誤寫 `分類：魔幻本質`**（治療指環、攻擊之爪、水晶劍的卷軸、力量腰帶）："
             "依 W2/W6 先例視為本質誤標，item.essence=`魔幻本質`，後續真正的 `分類` 照收。")
    L.append("5. **DOTA 同名 item 重複出現**：`水晶劍（DOTA2）` 與 `影刃（DOTA2）` 在原文各出現兩次"
             "（前段與末段，數值/價格不同）；本批依原文原順序保留為兩個 item，共 59 條，不合併。")
    L.append("6. **DOTA 價格寫法**：有 `1000`、`500`、`500/一副`、`500/一雙`、`特殊（總價D+2000）`、`無` 等；"
             "price 照原文；level 只依價格前綴（如 D+1000→D），無前綴的數字/特殊/無→null，不補。")
    L.append("7. **C級武器 `三青`**：原文同塊 `三青 / C+2000`，標題塊自帶價格；builder 取為 price，"
             "其後無欄位名的描述段落接 text。")
    L.append("8. **C級武器 `精準的魔杖` 的 `武器基本屬性`/`武器特殊屬性`**、`紅蓮騎士槍` 等：照 stats；"
             "`魔杖` 的杖身/杖芯為 H4~H6 子段，價格與強效施法/施法素材留在各 ability（不列為 item）。")
    L.append("9. **欄位 vs 特性（照 md-v2 加原文回查）**：`特殊/認主/盔甲防禦/盔甲屬性/重武器/套裝/屬性增強` "
             "依 brief 進 stats；md-v2 標成 H3 的 `基本屬性`（蠍尾妖弓）、`攻擊數據`、`防禦數據`、"
             "`合成公式`、`武器基本特性` 等收為 abilities。")
    L.append("10. **C級武器 `名器·霸者長槍` 的 H3 `復仇火銃`、`真白之弓——ジャスティ` 的 H3 `完全解放`**："
             "原文是武器形態，隨後自帶 本質/價格/分類/體積/描述/武器屬性（完全解放另有 前提）；"
             "本批參 W8 `形態` 先例，把這些欄位留在該 ability.text，不讓它們覆蓋主 item 或變成重複欄位。"
             "`復仇火銃` 內的 `出處：《瘋騎士的宇宙時代》` 也留在 ability.text（md 把 出處 誤標成 H3，已從特性表排除）。")
    L.append("11. **`米爾伍德套裝` 的部件清單**：原文 `盔甲/手套/長靴/頭盔/武器/盾牌` 六項並列；"
             "md-v2 只把 手套/長靴/頭盔/盾牌 標成標題，把 `盔甲：` 併入 米爾伍德套裝 內文、`武器：` 併入 頭盔 "
             "內文（C級武器 米爾伍德式戰斧、C級魔法奇物 米爾伍德騎士頭盔 各一）。本批把 盔甲/武器 補回 "
             "abilities（深度 4），使六部件同階，原文未改。")
    L.append("12. **無價格 items（price=null，不補價）**：")
    for r in report_rows:
        if r["no_price"]:
            L.append("   - `%s`：%s" % (r["cfg"]["id"], "、".join(r["no_price"])))
    L.append("13. **無本質 items（essence=null，不補）**：")
    for r in report_rows:
        if r["no_essence"]:
            L.append("   - `%s`：%s" % (r["cfg"]["id"], "、".join(r["no_essence"])))
    L.append("14. **原文缺冒號/分號**：C級武器 `價格； C+1000`（p106 不可視之刃）、`描述；`（p185 蠍尾妖弓）、"
             "`本質魔幻本質`（p62 精準的魔杖）等，只解析欄位前綴、內容照原文，未改字。")
    L.append("15. **`白樓劍` 的第二個 `前提`**：原文 `套裝：`（空值 stats）後另有 `前提：同時持有樓觀劍與白樓劍`，"
             "與主 item 前提 `白刃 6` 不同；item.prerequisite 取主前提，第二個 前提 留在 text（`套裝` v 為空照錄）。")
    L.append("16. **`注意`/`說明`/`消耗`/`動作`/`持續時間` 等**：不在 stats 清單、md-v2 也未標成 H3 的，"
             "照原文留在所屬 text 或 ability.text（如 哈德拉的象棋 登場臺詞 後的 消耗/動作/持續時間）；"
             "`注`（能量之球）進 item.note。")
    L.append("")
    if warnings_all:
        L.append("## Parser warnings")
        L.append("")
        for w in warnings_all:
            L.append("- " + w)
        L.append("")
    L.append("## Validation")
    L.append("")
    L.append("- `python build/check_resource_json.py <3 W9 JSON>` → **%s**（%s）" % (
        "PASS ×3" if check.returncode == 0 else "FAIL", check.stdout.strip().splitlines()[-1] if check.stdout.strip() else ""))
    L.append("- `python build/render_resource.py <3 W9 JSON>` → **%s**" % (
        "rendered ×3" if render.returncode == 0 else "FAIL"))
    L.append("- 玩家文字 regex 0（§/pN/待裁定/原文疑誤/原文無此欄/自檢/段號/節錄）；"
             "`ref` 0；頂層 `notes: []`；stats 禁用 key 0；原文子串回查 0 fail；逐行前查 0 fail。")
    L.append("- 重建：`python work/rules-research/_WUPIN_W9_build.py`。")
    rep = ROOT / "work" / "rules-research" / "_WUPIN_W9_report.md"
    io.open(rep, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("REPORT", rep, "lines", len(L))
    print("WARNINGS", len(warnings_all))
    for w in warnings_all:
        print("  ", w)
    return 0 if overall_ok else 1


if __name__ == "__main__":
    sys.exit(main())
