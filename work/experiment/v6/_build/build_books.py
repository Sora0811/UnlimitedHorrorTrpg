#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v6 結構化轉寫：資源_魔導書_死靈之書／夜天之書

原則：不手抄原文。所有標題與內文都由 in/<頁名>.txt 的 [pN] 段落取出，
      結構只決定「哪一段升為第幾層標題」與「哪一段在段落內切出標題」。
      產出前斷言：每 pN 恰用一次、覆蓋全部段號、順序不遞減。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
IN = BASE / "in"
OUT = BASE / "out"

FIELD = re.compile(r"^([^\s#|>][^：:\n]{0,12})[：:]")
PSEP = "／"


def load(name: str) -> dict[int, str]:
    txt = (IN / f"{name}.txt").read_text(encoding="utf-8")
    d: dict[int, str] = {}
    for ln in txt.splitlines():
        m = re.match(r"\[p(\d+)\]\s?(.*)$", ln)
        if m:
            d[int(m.group(1))] = m.group(2)
    return d


def field_label(t: str) -> str:
    m = FIELD.match(t)
    return m.group(1).strip() if m else "內文"


class Page:
    """ops: (kind, level, pN)；kind = p(內文) / h(升標題) / s(段落內切標題)"""

    def __init__(self, name: str):
        self.name = name
        self.d = load(name)
        self.ops: list[tuple[str, int, int]] = []

    # --- 宣告 -------------------------------------------------------------
    def h(self, lvl: int, pn: int) -> None:
        self.ops.append(("h", lvl, pn))

    def p(self, *pns: int) -> None:
        for pn in pns:
            self.ops.append(("p", 0, pn))

    def pr(self, a: int, b: int) -> None:
        for pn in range(a, b + 1):
            self.ops.append(("p", 0, pn))

    def split(self, lvl: int, pn: int) -> None:
        self.ops.append(("s", lvl, pn))

    # --- 組裝 -------------------------------------------------------------
    def build(self) -> dict:
        used: list[int] = []
        lines: list[str] = []
        rows: list[tuple[str, int]] = []
        stack: dict[int, str] = {}
        colon_removed = 0
        hcount = {1: 0, 2: 0, 3: 0, 4: 0}

        def path_str(maxlvl: int) -> str:
            return PSEP.join(stack[k] for k in sorted(stack) if k <= maxlvl)

        for kind, lvl, pn in self.ops:
            txt = self.d[pn]
            used.append(pn)

            if kind == "p":
                lines.append(txt)
                lab = field_label(txt)
                rows.append((f"{path_str(4)}{PSEP}{lab}", pn))
                continue

            if kind == "h":
                head = txt
                if head.endswith("："):
                    head = head[:-1]
                    colon_removed += 1
                body = None
            else:  # s：段落內「名稱：說明」→ 名稱升標題、說明留內文
                i = txt.index("：")
                head = txt[:i].rstrip()
                body = txt[i + 1:].lstrip()
                colon_removed += 1

            for k in [k for k in stack if k >= lvl]:
                del stack[k]
            stack[lvl] = head
            hcount[lvl] += 1
            lines.append(f"{'#' * lvl} {head}")
            rows.append((path_str(lvl), pn))

            if body is not None:
                lines.append(body)
                rows.append((f"{path_str(lvl)}{PSEP}內文", pn))

        # --- 斷言 ---------------------------------------------------------
        assert len(used) == len(set(used)), "同一段用了兩次"
        assert set(used) == set(self.d.keys()), (
            f"段號未覆蓋：缺 {sorted(set(self.d) - set(used))}；多 {sorted(set(used) - set(self.d))}")
        assert used == sorted(used), "段號順序遞減"
        assert hcount[1] == 1, "`#` 必須恰一個"

        body = "\n\n".join(lines)
        return {"body": body, "rows": rows, "used": used,
                "colon_removed": colon_removed, "hcount": hcount}


def write(pg: Page, res: dict, tail: str) -> None:
    h = res["hcount"]
    table = ["## 段號對照", "", "| 輸出位置 | 原文段號 |", "|---|---|"]
    table += [f"| {lab} | p{pn} |" for lab, pn in res["rows"]]
    acct = [
        "## 轉換記帳",
        "",
        f"- 升標題時移除的分隔冒號：{res['colon_removed']} 個",
        f"- 新增標題：`#` ×{h[1]}、`##` ×{h[2]}、`###` ×{h[3]}、`####` ×{h[4]}",
        f"- 使用原文段落：{len(res['used'])}／{len(pg.d)}（每段恰用一次，順序不遞減）",
        "- 其餘字元（含異體字、缺字、原文錯字、全形空白）皆原樣保留；未摘要、未改寫、未合併句子",
        "- 標題文字一律取自原文該段；僅「X：Y」形式升標題時移除冒號，說明留在內文",
        "",
    ]
    md = res["body"] + "\n\n---\n\n" + "\n".join(table) + "\n\n" + "\n".join(acct) + "\n" + tail
    (OUT / f"{pg.name}.md").write_text(md, encoding="utf-8")
    print(f"WROTE {pg.name}.md  paras={len(res['used'])}  "
          f"h1={h[1]} h2={h[2]} h3={h[3]} h4={h[4]}  colons={res['colon_removed']}")


# =====================================================================
# 死靈之書（249 段）
# =====================================================================
def build_siling() -> Page:
    pg = Page("資源_魔導書_死靈之書")
    pg.h(1, 1)          # 《死靈之書》
    pg.p(2)
    pg.h(2, 3)          # 魔術甲冑：
    pg.h(3, 4)          # B 級：魔術甲冑
    pg.pr(5, 12)
    pg.h(3, 13)         # A 級：魔術甲冑
    pg.pr(14, 21)
    pg.h(2, 22)         # AL.AZIF 的本體：
    pg.pr(23, 27)
    pg.h(2, 28)         # 鬼械神：艾恩（ Aion)
    pg.pr(29, 31)
    pg.split(3, 32)     # 對靈狙擊炮 (Anti Spiritual Rifle)：
    pg.split(3, 33)     # 飛行裝置：
    pg.h(2, 34)         # 特有法術：
    pg.pr(35, 39)
    for lvl_pn in [(40, 51), (52, 70), (71, 85), (86, 116), (117, 129), (130, 142),
                   (143, 155), (156, 166), (167, 183), (184, 196), (197, 209),
                   (210, 225), (226, 249)]:
        head, last = lvl_pn
        pg.h(3, head)
        if head == 52:
            # p63 是本法術產出武器的規格區塊標題（同名重複），已達四層上限，留內文
            pg.pr(53, 62)
            pg.p(63)
            pg.pr(64, last)
        else:
            pg.pr(head + 1, last)
    return pg


TAIL_SILING = """## 待確認

- p1「《死靈之書》」為原文首行，`#` 取頁名照原樣保留書名號；檔名頁名作「資源_魔導書_死靈之書」。
- p32「對靈狙擊炮 (Anti Spiritual Rifle) ：…」、p33「飛行裝置：…」原為段落內「名稱：說明」形式，因 p31 明言「特殊裝備如下：」，將名稱升為 `###`、冒號右側說明留內文；若原意純為敘述，可降回段落。
- p28「鬼械神：艾恩」（p29–p33）置為 `##`、與 p22「AL.AZIF 的本體」並列：p28 緊接本體屬性之後，但 p29 起稱其為「機械構築的神祗」，與本體（少女形態）描述有別；夜天之書同位置段落（鬼械神：夜天之書自動防禦程式）亦為獨立項。若原意為本體附屬，可降 `###`、裝備再降一層。
- p34「特有法術：」置為 `##`：p32 效果明言「類同於死靈之書的法術『召喚克圖格亞』」，法術屬書而非本體；若原意屬本體，可降 `###`（法術隨之成 `####`）。
- p35–p39「D 級法術 : …」「C 級法術：…」等五行為法術清單，原文未另立分級標題行，故保留為清單段落；法術本體統一 `###`，未依分級再切一層（夜天之書原文有分級標題行，該頁才切）。
- p63「巴爾塞偃月刀」與 p52 同名，為該法術產出武器的規格區塊（p64–p70 含本質／分類／武器基本屬性／武器特殊屬性／極限投擲／智力投擲／接觸法器）。因已達四層上限（書／特有法術／法術），依 spec B-4 最深層留內文，未升 `####`。
- p156／p36「阿特拉克?納克亞」原文含 `?`（疑為缺字／轉碼遺失），照抄未補。
"""


# =====================================================================
# 夜天之書（290 段）
# =====================================================================
def build_yeten() -> Page:
    pg = Page("資源_魔導書_夜天之書")
    pg.h(1, 1)          # 夜天之書
    pg.pr(2, 7)
    pg.h(2, 8)          # B級魔術甲冑：
    pg.pr(9, 15)
    pg.h(2, 16)         # A級：魔術甲冑
    pg.pr(17, 22)
    pg.h(2, 23)         # 人型：夜天之書管制人格
    pg.pr(24, 25)
    pg.h(3, 26)         # 管制人格
    pg.pr(27, 30)
    pg.h(2, 31)         # 鬼械神：夜天之書自動防禦程式
    pg.p(32)
    pg.h(2, 33)         # 專有法術：
    pg.pr(34, 38)
    # 分級標題（###）＋該級法術（####）：每個法術名稱段升 ####，其後內文至下一段邊界
    grades = [
        (39, [40, 58, 73]),                  # D
        (86, [87, 105, 125, 143, 157]),      # C
        (171, [172, 186, 200]),              # B
        (213, [214, 229, 243, 257]),         # A
        (274, [275]),                        # S
    ]
    for gi, (grade_head, heads) in enumerate(grades):
        stop = grades[gi + 1][0] if gi + 1 < len(grades) else max(pg.d) + 1
        pg.h(3, grade_head)
        for hi, hp in enumerate(heads):
            pg.h(4, hp)
            end = heads[hi + 1] - 1 if hi + 1 < len(heads) else stop - 1
            pg.pr(hp + 1, end)
    return pg


TAIL_YETEN = """## 待確認

- p8「B級魔術甲冑：」與 p16「A級：魔術甲冑」命名不一致（一為「級別＋品名」連寫、一為「級別：品名」），原文無「魔術甲冑」母節點，故各自獨立為 `##`，不統一命名（依 spec-c 案例 10）。
- p26「管制人格」與 p23「人型：夜天之書管制人格」同名重複：p27–p30（屬性／技能）為其數值區塊，置 `###` 於「人型」之下，未另立資源。
- p36、p37 法術清單順序（封鎖領域，迅風天馬，鐵壁之魂；吸收，天魔滅跡，深紅之殤，晶雪之歌）與本體排列順序（鐵壁之魂→封鎖領域→迅風天馬；晶雪之歌→吸收→天魔滅跡→深紅之殤）不一致，兩處皆照原文保留，未代為調序。
- 分級標題（p39／p86／p171／p213／p274「夜天之書D級專有法術：」等）為原文既有標題行，置 `###`、法術 `####`；死靈之書原文無此類標題行，該頁法術故為 `###`——兩頁結構不同是資料差異（spec B-6），未強制統一。
- p33「專有法術：」置 `##`，未歸入 p23「人型」或 p31「鬼械神」項下；若原意屬某形態，可降一層。
- 原文異體／缺字照抄未修：p4「やがみ はやて」、「Hr?swelgr」「Leichenschwelger」、p275「Ragnar?k」、p214「Atem dEs Els」、p40「Blutiger dolch」等處的 `?` 與大小寫不一，皆未更動。
- 「成分」（p46、p93…）與「成份」（p132…）兩詞混用，照抄未統一。
"""


def main() -> None:
    for pg, tail in ((build_siling(), TAIL_SILING), (build_yeten(), TAIL_YETEN)):
        write(pg, pg.build(), tail)


if __name__ == "__main__":
    main()
