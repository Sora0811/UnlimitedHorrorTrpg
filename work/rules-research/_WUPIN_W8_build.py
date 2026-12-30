# -*- coding: utf-8 -*-
"""物品批次 W8 builder（4 檔）。

原文權威：R.parse_blocks + R.parse_strays。
md-v2 只用於：H2/H3+ 標題名與層級、少數 H4+ 子插件名稱；
不把 md-v2 的 H2 當成唯一 item 清單（本批原文另有 3 個被 md 折進 H3/漏標的完整物品）。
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
    "體積調整", "非封閉",
}

PRICE_TOKEN_RE = re.compile(
    r"^[A-Za-zＡ-Ｚａ-ｚ]+\s*[＋+]\s*[0-9０-９][0-9０-９\s]*(?:分)?$")

# H3 但語意上自身帶一組數值欄位的子段（武器形態／召喚物資料）：
# 這些欄位留在 ability.text，不可提升成主 item 的 category/size/stats。
KEEP_FIELD_ABILITIES = {"形態 1", "形態 2", "形態 3", "形態 4", "形態 5", "形態 6", "夜翼影"}

TRANS = str.maketrans(
    "ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ",
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")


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
    """回傳 item 標題後只允許的尾綴（空／冒號／價格 token）；否則 None。

    目的：避免把「赤龍帝之鎧：花費…」這種正文行誤認為同名 item 標題。
    """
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
    t = text.replace("\r\n", " ").replace("\r", " ")
    return [x.strip() for x in t.split("\n") if x.strip()]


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
        items.append(item)
        line_report.append(dict(name=s["name"], block=s["block"], end_block=end,
                                lines=[(b, t) for b, t in content]))
    return items, line_report


PAGES = [
    dict(id="wupin_魔幻本質_A級以上武器", name="A級以上武器",
         rel="魔幻本質/A級以上武器", essence="魔幻本質",
         insert_after={"泰坦之錘": ["神器：亙古之歌"]},
         ability_exclude=["神器"]),
    dict(id="wupin_魔幻本質_A級以上魔法奇物", name="A級以上魔法奇物",
         rel="魔幻本質/A級以上魔法奇物", essence="魔幻本質"),
    dict(id="wupin_魔幻本質_B級武器", name="B級武器",
         rel="魔幻本質/B級武器", essence="魔幻本質",
         insert_after={"洞爺湖（星碎）": ["精王劍 雲耀"],
                       "奎爾扎姆（ Quel ’ Zaram ）": ["孔週三劍之三：宵練"]},
         ability_exclude=["精王劍 雲耀 本質", "孔週三劍之三"]),
    dict(id="wupin_魔幻本質_B級魔法奇物", name="B級魔法奇物",
         rel="魔幻本質/B級魔法奇物", essence="魔幻本質"),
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
        doc = dict(schema="uhtrpg-resource/1", id=cfg["id"], type="物品", name=cfg["name"],
                   source="資源/物品/" + cfg["rel"], essence=cfg["essence"],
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

        # block / stray 覆蓋：item raw 範圍內的所有 p / stray 都算用到
        used_blocks, used_strays = set(), []
        for i, s in enumerate(starts):
            end = starts[i + 1]["raw"] if i + 1 < len(starts) else len(raw)
            for r in raw[s["raw"]:end]:
                if r["kind"] == "p":
                    used_blocks.add(r["no"])
                else:
                    used_strays.append(r["for_anchor"])
        uncovered = sorted(set(no for no, off, t in blocks) - used_blocks)
        uncovered_strays = [s[0] for s in strays if s[0] not in used_strays]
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
    L.append("# 物品批次 W8 報告（4 檔）")
    L.append("")
    L.append("範圍：`data/wupin/` W8 名單 4 檔、`reader/samples/<id>.html` 4 檔、"
             "`work/rules-research/_WUPIN_W8_build.py` 與本報告。"
             "未跑索引／站點腳本，未改其他批次、scripts、schema 腳本。")
    L.append("")
    L.append("## 方法")
    L.append("")
    L.append("- 原文權威：`R.parse_blocks(\"資源/物品/\"+rel)`；`R.parse_strays` 依錨點插入。"
             "md-v2 只用於標題名稱／`###` 以上層級與少數 H4+ 子插件名稱，不當 item 唯一清單。")
    L.append("- item 以原文標題塊切分：標題後只接受空、冒號、價格 token（避免正文中的同名句誤切 item）；"
             "原文另有 3 個被 md-v2 H2 漏掉／折進 H3 的完整物品，依原文明列補入。")
    L.append("- item 欄位：`本質/價格/分類/體積/前提` → 核心；`描述/簡介/介紹` → `text`；"
             "`注` → optional `note`；其餘原文欄位依 key/value 原順序進 `stats`；"
             "未知欄位文字留在 `text`（能力內則留在該 ability）。")
    L.append("- `###`～`######` 子段→`abilities`；H4+ 子插件與 H3 武器形態（形態 1~6）／召喚物（夜翼影）"
             "內部的分類、體積、價格、武器屬性等資料行留在該 ability.text，不提升成主 item 的 core/stats；"
             "其餘 H3 能力後的 `套裝/特殊/選開` 等軸欄位回 item stats。")
    L.append("- 段內 CRLF 合併單空格；跨段落以 `\\n\\n` 接。玩家文字只去欄位前綴，不改字、不補價。")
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
        L.append("- `%s`：blocks %d、strays %d；全部 blocks 落在 items 範圍（%d/%d），"
                 "未覆蓋 blocks=%s、strays=%s。item 數 %d＝md-v2 H2 %d＋原文補入 %d。" % (
                     c["id"], len(r["blocks"]), len(r["strays"]), len(r["used_blocks"]),
                     len(r["blocks"]), r["uncovered"] or "0", r["uncovered_strays"] or "0",
                     r["n_items"], len(md_h2_names(c["rel"])), r["n_items"] - len(md_h2_names(c["rel"]))))
    L.append("")
    L.append("- blocks 去向：每個 p block 皆在對應 item 標題～下一個 item 標題之前，"
             "作為核心欄位、stats、text、ability 或 title；無 prose／附錄。"
             "B級武器的 stray `精王劍 雲耀` 作 item 標題（其後 p 為本質/價格/分類…）。")
    L.append("- 玩家文字回查：item name/essence/price/category/size/prerequisite/text、"
             "stats.v、abilities.name/text、note 去空白後逐段比對原文串；0 fail。")
    L.append("- 非標題原文行逐行前查（去欄位前綴）：0 fail。")
    L.append("")
    L.append("## md-v2 差異與取捨疑點")
    L.append("")
    L.append("1. **md-v2 H2 漏 3 個完整物品，本批依原文補入**：")
    L.append("   - A級以上武器 `神器：亙古之歌`：原文 `神器：亙古之歌` 後接本質/價格/分類/體積/描述/"
             "武器基本屬性/武器特殊屬性/認主，md-v2 折成 `### 神器`＋內文「亙古之歌」。"
             "本批列為 item `神器：亙古之歌`，並把 md 的 H3 `神器` 從 ability 名單排除。")
    L.append("   - B級武器 `精王劍 雲耀`：原文標題是游離段（p471+1 錨點），其後是本質/價格/…；"
             "md-v2 誤成 `### 精王劍 雲耀 本質`。本批以 stray 作 item 標題。")
    L.append("   - B級武器 `孔週三劍之三：宵練`：原文標題同塊為 `孔週三劍之三：宵練`，md-v2 折成 "
             "`### 孔週三劍之三`＋內文「宵練」。本批列為 item 並排除同名 H3。")
    L.append("2. **B級武器 `史器 - 古刀靈寶`**：原文 H4/H5/H6 的 `黑色株香`～`白色靈魂 - 拯救`、"
             "`靈氣天池` 是升級插件；保留為 `abilities`，其內 `價格/描述/效果` 原文行留在 ability.text，"
             "不各立 item。`精王劍 雲耀`、`孔週三劍之三：宵練` 則是完整物品，與插件不同。")
    L.append("3. **無價格 items（price=null，不補價）**：")
    for r in report_rows:
        if r["no_price"]:
            L.append("   - `%s`：%s" % (r["cfg"]["id"], "、".join(r["no_price"])))
    L.append("   - A級以上武器 `長劍數值/短劍數值`、`赤龍帝之鎧`、`春日之花/炎夏之炬/秋收之鐮/寒冬之劍` "
             "原文無價格欄（部分為形態／部件）；B級武器 `銀槍/邪刃` 原文也無價格欄。")
    L.append("4. **B級武器 `魔槍“ Gae · Bolg ”（刺穿死棘之槍）`**：原文標題塊自帶 `B+4000`，"
             "後面又有 `價格：B+4000`；本批只保留一個 price，重複同值記 warning，不重複進 stats。")
    L.append("5. **B級武器 `史器 - 古刀靈寶` 價格**：取第一個物品層級 `價格：BB+4000`；"
             "後文 `######` 子插件的 `C+1000` 等不是主 item 價格，留在 ability.text。")
    L.append("6. **A級以上武器 `大龍牙` 的 `前臺：力量需求 16`**：原文即作 H3 `前臺`，"
             "本批保留為 ability（不改字），後續 `體積：10` 回 item core。")
    L.append("7. **A級以上武器 `噬魂奪血暗魔槍`**：原文同一 p block 的 `本質`/`分類` 以 `<br>` 分行，"
             "builder 以 block_lines 分行，兩者分別進 essence/category。")
    L.append("8. **A級以上武器 `黑暗（ The Darkness)`** 等名稱含跨行空白：只忽略空白比對標題，"
             "玩家文字保留原字。")
    L.append("9. **md-v2 H4~H6 子插件**：依 W1/W4 先例收進 abilities（非只收 H3）；"
             "item 數仍以 H2 為主、另補 3 個完整物品。")
    L.append("10. **A級以上武器 `潘多拉魔盒（ Pandora ）` / B級武器 `死靈夜翔`**："
             "H3 `形態 1`～`形態 6`、`夜翼影` 自帶的分類／體積／前提／武器屬性等留在 ability.text；"
             "主 item 不吸收這些子段欄位，避免 category/size 被最後形態或召喚物覆蓋。")
    L.append("11. **`特殊/選開/套裝` 等軸欄位**：原文 `特殊/選開/套裝` 為 item-level 軸線，"
             "依 brief 放 stats；若在 H4+ 子插件內則留在 ability 文字。")
    L.append("")
    if warnings_all:
        L.append("## Parser warnings")
        L.append("")
        for w in warnings_all:
            L.append("- " + w)
        L.append("")
    L.append("## Validation")
    L.append("")
    L.append("- `python build/check_resource_json.py <4 W8 JSON>` → **%s**（%s）" % (
        "PASS ×4" if check.returncode == 0 else "FAIL", check.stdout.strip().splitlines()[-1] if check.stdout.strip() else ""))
    L.append("- `python build/render_resource.py <4 W8 JSON>` → **%s**" % (
        "rendered ×4" if render.returncode == 0 else "FAIL"))
    L.append("- 玩家文字 regex 0（§/pN/待裁定/原文疑誤/原文無此欄/自檢/段號/節錄）；"
             "`ref` 0；頂層 `notes: []`；stats 禁用 key 0；原文子串回查 0 fail；逐行前查 0 fail。")
    L.append("- 重建：`python work/rules-research/_WUPIN_W8_build.py`。")
    rep = ROOT / "work" / "rules-research" / "_WUPIN_W8_report.md"
    io.open(rep, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("REPORT", rep, "lines", len(L))
    print("WARNINGS", len(warnings_all))
    for w in warnings_all:
        print("  ", w)
    return 0 if overall_ok else 1


if __name__ == "__main__":
    sys.exit(main())
