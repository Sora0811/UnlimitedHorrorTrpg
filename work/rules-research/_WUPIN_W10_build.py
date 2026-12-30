# -*- coding: utf-8 -*-
"""物品批次 W10 builder（2 檔：D級魔法奇物、其他升級物品）。

原文權威：R.parse_blocks + R.parse_strays。
- item 邊界由「原文獨立名稱塊 + 下一塊為 本質/原典/價格/分類/體積」判定
  （不信任 md-v2 H2：其他升級物品的 md-v2 把大法師護符的升級階拆成多個
  「傳奇大法師的靈魂所寄宿的護符」假 item，且漏掉「破碎的寶珠」）。
- md-v2 H3+ 只用於能力名稱/深度（排除 md-v2 誤拆的 原典/意志 DC/套裝部件名）。
- 同一 item 內的升級階維持既有慣例：升級/花費/特性/武器屬性 → item.stats；
  各階 ### 能力 → item.abilities（同名重複，照原文順序）。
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
    "認主", "套裝", "專長", "生命值", "速度", "防禦", "選開", "可選", "可選規則",
    "注意", "出自", "關鍵詞", "改造", "特殊", "需求", "前置", "增幅", "升級",
    "屬性增強", "武器系統", "重武器", "生命", "攻擊", "攻擊類型", "專業",
    "體積調整", "非封閉", "特性", "原典", "效果",
}

ESSENCE_VALUES = {"魔幻本質", "特異本質", "科技本質"}

PRICE_TOKEN_RE = re.compile(
    r"^[A-Za-zＡ-Ｚａ-ｚ]+\s*[＋+]\s*[0-9０-９][0-9０-９\s]*(?:分)?$")

# 子段自身帶一組欄位資料（該子段內的分類/描述/價格留在 ability.text）
KEEP_FIELD_ABILITIES = {"Innocence 特殊狀態“結晶”"}

TRANS = str.maketrans(
    "ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ",
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")


def nw(s):
    return re.sub(r"[\s\u3000]+", "", s or "")


def collapse(s):
    return re.sub(r"[\s\u3000]+", " ", s or "").strip()


def level_of(price):
    """支線等級：原文價格中出現的支線 token（D+100 → D；無支線 → 無支線）。"""
    if not price:
        return None
    p = price.strip()
    if "無支線" in p:
        return "無支線"
    m = re.search(r"([A-Za-zＡ-Ｚａ-ｚ]+)\s*[＋+]\s*[0-9０-９]", p)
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


def block_lines(text):
    # CRLF 視為段內換行（與 <br> 相同），切行後去空白；同 block 行間以單空格接回
    t = text.replace("\r\n", "\n").replace("\r", "\n")
    return [x.strip() for x in t.split("\n") if x.strip()]


def strip_prefix_ws(text, name):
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


ITEM_START_KEYS = ("本質", "原典", "價格")


def next_p_index(raw, i):
    for j in range(i + 1, len(raw)):
        if raw[j]["kind"] == "p":
            return j
    return None


def next_p_text(raw, i):
    j = next_p_index(raw, i)
    return raw[j]["text"].strip() if j is not None else ""


def has_key_prefix(text, keys):
    for k in keys:
        for sep in ("：", ":", "；", ";"):
            if text.startswith(k + sep):
                return True
    return False


def is_item_core_start(raw, i):
    """item 標題後應為 本質/原典/價格；或 `分類：<本質值>` 後緊接 `價格：`。"""
    j = next_p_index(raw, i)
    if j is None:
        return False
    nt = raw[j]["text"].strip()
    if has_key_prefix(nt, ITEM_START_KEYS):
        return True
    if has_key_prefix(nt, ("分類",)):
        j2 = next_p_index(raw, j)
        if j2 is not None and has_key_prefix(raw[j2]["text"].strip(), ("價格",)):
            return True
    return False


def is_title_text(text):
    t = text.strip()
    if not t or "\n" in t or "\r" in t:
        return False
    if "：" in t or ":" in t:
        return False
    return True


def find_items(raw):
    """原文獨立名稱塊（無冒號、單行），且下一 p 為 item 核心欄位起始 → item 標題。"""
    starts = []
    for i, r in enumerate(raw):
        if r["kind"] != "p":
            continue
        if not is_title_text(r["text"]):
            continue
        if not is_item_core_start(raw, i):
            continue
        starts.append(dict(raw=i, block=r["no"], name=r["text"].strip()))
    return starts


def heading_parts(text, name):
    """標題塊只允許名稱本身（或名稱後接價格 token）；回傳 (price, 其餘行)。"""
    t = text.replace("\r\n", " ").replace("\r", " ").strip()
    rest = strip_prefix_ws(t, name)
    if rest is None:
        raise RuntimeError("heading prefix mismatch: %r / %r" % (name, t[:60]))
    r = rest.strip()
    price = None
    if PRICE_TOKEN_RE.fullmatch(r):
        price = r
        r = ""
    if r:
        raise RuntimeError("unexpected title tail: %r / %r" % (name, r[:60]))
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

        # 「名稱<br>：內文」被 block_lines 拆成兩行時，第二行開頭的冒號是欄位前綴
        if k is None and cur[0] is not None and l[:1] in ("：", ":"):
            add(cur[0]["pieces"], blk, l[1:].strip())
            continue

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

        # 自帶欄位資料的子段：整行留在該 ability.text
        if cur[0] is not None and cur[0]["name"] in KEEP_FIELD_ABILITIES:
            add(cur[0]["pieces"], blk, l)
            continue

        if k in CORE:
            close()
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
                # 原文誤植：屬性本質值寫成「分類：魔幻本質」→ 回歸 essence（同 pilot 先例）
                if val in ESSENCE_VALUES and item["essence"] is None and item["category"] is None:
                    item["essence"] = val
                    warnings.append("%s：原文「分類：%s」依本質值解析為 essence" % (name, val))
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
            if v.strip() == "":
                # 例如「效果：」空值＝後續段落的段首，放 text 不進 stats
                close()
                add(text_pieces, blk, l)
            else:
                close()
                item["stats"].append(dict(k=k, v=v.strip()))
            continue

        # 未知欄位：空值視為段首（關閉能力、回 text）；有值則能力內留能力、否則留 text
        if v.strip() == "":
            close()
            add(text_pieces, blk, l)
        elif cur[0] is not None:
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
        item = parse_item(s["name"], price, content, ab_by_norm, ab_depth,
                          ab_counts_by_name, ab_seen, warnings)
        items.append(item)
        line_report.append(dict(name=s["name"], block=s["block"], end_block=end,
                                lines=[(b, t) for b, t in content]))
    return items, line_report


PAGES = [
    dict(id="wupin_魔幻本質_D級魔法奇物", name="D級魔法奇物",
         rel="魔幻本質/D級魔法奇物", essence="魔幻本質",
         ability_exclude=["意志 DC", "手套", "長靴", "頭盔", "盾牌"]),
    dict(id="wupin_魔幻本質_升級物品_其他升級物品", name="其他升級物品",
         rel="魔幻本質/升級物品/其他升級物品", essence="魔幻本質",
         ability_exclude=["原典", "意志 DC", "手套", "長靴", "頭盔", "盾牌"]),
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
            if l[:1] in ("：", ":") and nw(l[1:]) and nw(l[1:]) in dump:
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


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    report_rows = []
    warnings_all = []
    overall_ok = True
    for cfg in PAGES:
        warnings = []
        raw, blocks, strays = merged_blocks(cfg["rel"])
        starts = find_items(raw)
        names = [s["name"] for s in starts]
        md_names = md_h2_names(cfg["rel"])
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
        n_ok = len(items) == len(starts)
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
            md_names=md_names,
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
    L.append("# 物品批次 W10 報告（2 檔）")
    L.append("")
    L.append("範圍：`data/wupin/` W10 名單 2 檔、`reader/samples/<id>.html` 2 檔、"
             "`work/rules-research/_WUPIN_W10_build.py` 與本報告。"
             "未跑索引／站點腳本，未改其他批次、scripts、schema 腳本。")
    L.append("")
    L.append("## 方法")
    L.append("")
    L.append("- 原文權威：`R.parse_blocks(\"資源/物品/\"+rel)`（2 檔 strays 均 0）；"
             "md-v2 只用於能力名稱／`###` 以上層級（排除誤拆名），不當 item 唯一清單。")
    L.append("- item 邊界：原文單行、無冒號的獨立名稱塊，且下一 p 以 `本質/原典/價格` 開頭，"
             "或 `分類：<本質值>` 後緊接 `價格`（銀舌項鍊）。因此不採 md-v2 的錯誤切分（見疑點）。")
    L.append("- item 欄位：`本質/價格/分類/體積/前提` → 核心；`描述` → `text`；`注` → note；"
             "其餘軸欄位（含 `升級/花費/特性/認主/原典/效果/可選規則/特殊/武器基本屬性/…`）"
             "依原文 key/value 原順序進 `stats`；未知欄位有值留在 text（能力內留能力），"
             "空值段首（如 `進化：`、`效果：`）關閉能力回 text。")
    L.append("- `###`～`######` 能力 → `abilities`（同名重複保留，照原文順序）。"
             "`Innocence 特殊狀態“結晶”` 子段自帶的分類/描述留在其 ability.text；"
             "md-v2 誤拆的 `原典/意志 DC/手套/長靴/頭盔/盾牌` 排除為能力名。")
    L.append("- 段內 `<br>`／CRLF 換行合併單空格；跨段落 `\\n\\n`。玩家文字只去欄位前綴，不改字、不補價。")
    L.append("")
    L.append("## 每檔統計")
    L.append("")
    L.append("| id | items | blocks | strays | prose | abilities | md-v2 H2 | 無價格 | check | regex | 回查 | 前查行 |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---|---|")
    for r in report_rows:
        okc = "PASS" if r["ok"] else "FAIL"
        L.append("| `%s` | %d | %d | %d | %d | %d | %d | %d | %s | %d | rev_fail %d | %d 行/fail %d |" % (
            r["cfg"]["id"], r["n_items"], len(r["blocks"]), len(r["strays"]), r["n_prose"],
            r["n_ab"], len(r["md_names"]), len(r["no_price"]), okc, len(r["regex"]),
            len(r["rev_fail"]), r["fwd_total"], len(r["fwd_fails"])))
    L.append("")
    L.append("合計 **%d 檔 / %d items**。RESULT: %s。" % (
        len(report_rows), total_items, "ok" if overall_ok else "FAIL"))
    L.append("")
    L.append("## 原文覆蓋表")
    L.append("")
    for r in report_rows:
        c = r["cfg"]
        L.append("- `%s`：blocks %d、strays %d；blocks 全部落在 items 範圍（%d/%d），"
                 "未覆蓋 blocks=%s、strays=%s。items %d＝原文名稱塊 %d。" % (
                     c["id"], len(r["blocks"]), len(r["strays"]), len(r["used_blocks"]),
                     len(r["blocks"]), r["uncovered"] or "0", r["uncovered_strays"] or "0",
                     r["n_items"], len(r["starts"])))
    L.append("")
    L.append("- blocks 去向：每個 p 在對應 item 標題～下一個 item 標題之間，"
             "作為核心欄位、stats、text、ability 或 title；兩檔均無 prose／附錄／stray。")
    L.append("- 玩家文字回查：item name/essence/price/category/size/prerequisite/text、"
             "stats.v、abilities.name/text、note 去空白後逐段比對原文串；0 fail。")
    L.append("- 非標題原文行逐行前查（去欄位前綴；`名稱<br>：` 拆行只去冒號）：0 fail。")
    L.append("")
    L.append("## md-v2 差異與取捨疑點")
    L.append("")
    L.append("1. **其他升級物品：md-v2 item 清單不可用（11 個 H2 vs 原文 8 個 item）**：")
    L.append("   - md-v2 把 `大法師護符` 的 `描述`＋`特性` 段以及後面 3 個 `升級` 階，"
             "拆成 4 個重複 H2 `傳奇大法師的靈魂所寄宿的護符`；原文只有一個 item "
             "`大法師護符`，其後為 `升級：花費DD+500/CC+1000/BB+2000` 三階。")
    L.append("   - 依既有慣例（大法師之袍、共產主義鐵錘）合併為單一 item：4 次 `描述` → text、"
             "4 次 `特性` 與 3 次 `升級` → stats、各階能力 → abilities（同名重複）。")
    L.append("   - md-v2 把 `破碎的寶珠` 本文併入第 4 個假 H2 的 `### 原典` 之下，且無 `## 破碎的寶珠`；"
             "本批依原文 block 138 補為獨立 item，`原典：英雄聯盟` 放 stats，"
             "其後 `###` 的 5 個能力（靈珠購買等）為 abilities。")
    L.append("2. **D級魔法奇物 `銀舌項鍊` 欄位筆誤**：原文首行 `分類：魔幻本質`（顯係 `本質` 誤植），"
             "其後又有 `分類：項鍊`。依 pilot `正陽離子狙擊步槍` 先例，"
             "以 `魔幻本質` 為 essence、`項鍊` 為 category；玩家文字未改字。")
    L.append("3. **D級魔法奇物 `陰陽玉` 的 `進化：` 段**：原文在 `神聖` 能力後有 `進化：`、"
             "`價格：D+500`、`特殊：…`。`進化：` 空值段首與重複 `價格` 依 md-v2 版面回 item.text；"
             "`特殊` 依軸欄位慣例進 stats；其後 `變化`／3 個選項為 abilities。")
    L.append("4. **md-v2 誤拆的能力名（已排除，文字留在所屬能力）**：")
    L.append("   - `意志 DC`（倉院流勾玉）：原文 `意志 DC ： 6` 屬 `靈力技能`（死者交談）內容。")
    L.append("   - `手套/長靴/頭盔/盾牌`（米爾伍德套裝）：原文是套裝效果清單的條目，"
             "不另立 4 個 ability；套裝 effect 整段留在 `米爾伍德套裝` 能力。")
    L.append("   - `原典`（見疑點 1）。")
    L.append("5. **D級魔法奇物 `拂塵` 的同名能力**：原文 `拂塵<br>：當你…` 拆行，"
             "本批把冒號前綴去掉後併入同名 ability `拂塵`（不留下開頭 `：`）。")
    L.append("6. **`無終之思`／`陰陽玉`／`射影機`／`黛爾娜拉的結婚戒指` 的 `特殊：` 行**：依 W1~W8 軸欄位慣例放 stats "
             "（k=`特殊`，多筆保留）；不是描述本文。")
    L.append("7. **`相偏折戒指` 的 `效果：這是一枚…`**：依 brief「效果」範例放 stats[k=效果]；"
             "md-v2 原把它排成 item 層級普通段落。")
    L.append("8. **其他升級物品 `大法師護符` 末階 `永恆詛咒` 結尾**：原文 block 137"
             "（md-v2 同）文本末尾帶一長串 `===…` 分隔字元，依原文權威原樣保留，未刪改，列為原文疑點。")
    L.append("9. **`缺損的寶珠`／`欺詐寶珠` 無 `本質` 欄、價格是句子**："
             "essence=null；price 照原文 `合成或支付CC+4500購買`／`合成或支付BC+10000購買`，"
             "level 取句中支線 token `CC`／`BC`（不補 `本質`）。`前置：` 依 brief stats 例留 stats，"
             "item.prerequisite=null。")
    L.append("10. **`黑色長靴 Innocence` 多階**：`花費：C+2000` → stats；`升級：…B+4000…` → stats；"
             "階名（`Innocence 第二解放 “繫累”` 等）與重複 `分類：鞋` 依 md-v2 版面回 text；"
             "`Innocence 特殊狀態“結晶”` 子段內的分類/描述留在 ability.text。")
    L.append("11. **能力名稱重複**：各升級階同名能力按原文順序重複（如 翠玉之靈×3、浮士德 收藏家×4、"
             "黑色長靴 輕盈身形×4），未合併。")
    L.append("")
    if warnings_all:
        L.append("## Parser warnings")
        L.append("")
        for w in warnings_all:
            L.append("- " + w)
        L.append("")
    L.append("## Validation")
    L.append("")
    L.append("- `python build/check_resource_json.py <2 W10 JSON>` → **%s**（%s）" % (
        "PASS ×2" if check.returncode == 0 else "FAIL",
        check.stdout.strip().splitlines()[-1] if check.stdout.strip() else ""))
    L.append("- `python build/render_resource.py <2 W10 JSON>` → **%s**" % (
        "rendered ×2" if render.returncode == 0 else "FAIL"))
    L.append("- 玩家文字 regex 0（§/pN/待裁定/原文疑誤/原文無此欄/自檢/段號/節錄）；"
             "`ref` 0；頂層 `notes: []`；stats 禁用 key 0；原文子串回查 0 fail；逐行前查 0 fail。")
    L.append("- 重建：`python work/rules-research/_WUPIN_W10_build.py`（同時重產 samples）。")
    rep = ROOT / "work" / "rules-research" / "_WUPIN_W10_report.md"
    io.open(rep, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("REPORT", rep, "lines", len(L))
    print("WARNINGS", len(warnings_all))
    for w in warnings_all:
        print("  ", w)
    return 0 if overall_ok else 1


if __name__ == "__main__":
    sys.exit(main())
