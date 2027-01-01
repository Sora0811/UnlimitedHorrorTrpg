# -*- coding: utf-8 -*-
import io

old = io.open('README.md', encoding='utf-8').read()

new_head = '''# Unlimited Horror TRPG 2.34 — 資源書資料層與閱讀站

> **入口＋現況（2027-01-01）**：2.34 資源書已轉成可抽取 JSON、玩家向樣張、可搜尋閱讀器。
> 施作總報告：[`work/rules-research/IMPLEMENTATION-REPORT-2027-01-01.md`](work/rules-research/IMPLEMENTATION-REPORT-2027-01-01.md)｜整體檢查：[`SITE-AUDIT-2027-01-01.md`](work/rules-research/SITE-AUDIT-2027-01-01.md)｜文件地圖：[`DOCS-MAP.md`](DOCS-MAP.md)
> 以下「舊 README」段落為 2026-12-21 以前的歷史紀錄，僅沿革參考。

## 一、下面這個就是入口

### 線上（GitHub Pages）
| 想去哪 | 連結 |
|---|---|
| **站台首頁（圖形入口）** | https://sora0811.github.io/UnlimitedHorrorTrpg/ |
| **閱讀器＋搜尋**（`?q=關鍵字` 可直接帶查詢） | https://sora0811.github.io/UnlimitedHorrorTrpg/reader/index.html |
| 樣張首頁（1,132 張卡） | https://sora0811.github.io/UnlimitedHorrorTrpg/reader/samples/index.html |
| 物品總覽（1,773 件、三視圖） | https://sora0811.github.io/UnlimitedHorrorTrpg/reader/samples/items_overview.html |
| 原文規則書（未整理，對照用） | https://sora0811.github.io/UnlimitedHorrorTrpg/Resource/index.html |
| 規則閱讀指南 | https://sora0811.github.io/UnlimitedHorrorTrpg/reader/guide/index.html |

### 文件（repo 內）
| 文件 | 用途 |
|---|---|
| [`work/rules-research/IMPLEMENTATION-REPORT-2027-01-01.md`](work/rules-research/IMPLEMENTATION-REPORT-2027-01-01.md) | **施作總報告**（成果、流程、驗證、殘留、使用方式） |
| [`work/rules-research/SITE-AUDIT-2027-01-01.md`](work/rules-research/SITE-AUDIT-2027-01-01.md) | 整體檢查（結構／索引／樣張／連結／搜尋／線上） |
| [`data/SCHEMA.md`](data/SCHEMA.md)、[`data/README.md`](data/README.md) | JSON 規格（uhtrpg-resource/1）／資料層說明 |
| [`DOCS-MAP.md`](DOCS-MAP.md) | 文件地圖（現行／歷史／工具） |
| [`work/rules-research/OPEN-ISSUES-2026-12-27.md`](work/rules-research/OPEN-ISSUES-2026-12-27.md) | 既有問題／待拍板清單 |
| [`RULES-READING-GUIDE.md`](RULES-READING-GUIDE.md) | 規則閱讀指南（12 個典型誤區） |

## 二、現況（2027-01-01）

- **資源 JSON：1,158 檔、11 型式**（血統 216、改造 178、稱號 168、瞳術 30、修真 17、魔導書 20、技藝 209、物品 103、能量池 61、專長 130、子資源 26）；`build/check_resource_json.py` **0 bad**。
- 單元：等級列 2,982、特性 6,041、技能 6,332、物品 1,773、附屬 526、prose 908 段、matrix 14 表、options 8。
- **樣張 1,158 份**（每份內嵌同內容 JSON，1,158/1,158 一致）；樣張首頁 1,132 卡、物品總覽 1,773 件。
- **搜尋卡索引 18,470 卡**（`data/index/items.json`；17,440 有 anchor；等級列卡 2,640，`lv-{sec}-{row}`）。
- 搜尋：繁簡轉換＋多詞 AND＋等級／價格／內文可搜＋種類 chip＋「複製本級」；`D級 血統` → 495 筆（血統 174）、`D級 改造` → 364（改造 115）、`D級 稱號` → 356（稱號 164）、`D級 物品` → 523（物品 371）。
- 欄位與原文相符 **98.4%**（20,104 項、319 差異，多為 label 合成/整理型）。
- 線上與本地關鍵檔（17 個）換行正規化後 sha256 全等。

## 三、怎麼抽資料

- 直接讀 `data/<類型>/*.json`（規格見 `data/SCHEMA.md`）；任一 HTML 樣張內嵌整份 JSON：`<script type="application/json" id="uhtrpg-resource">`。
- 等級列：`sections[kind=levels].rows`；價格用 **`effectivePrice`**（原文價 `price`，規則預設 `priceDefault`，出處 `priceSource`：原文／規則預設／整理）。
- 搜尋卡：`data/index/items.json`（`id, uid, name, kind, resource_id, level, price, summary, anchor, extra`）；深連結 `reader/samples/<resource_id>.html#<anchor>`；穩定識別用 `uid = resource_id#anchor`。
- 舊頁對照：`data/index/page_map.json`（1,000 筆）。

## 四、還差什麼（下一輪）
1. P1-A：玩家欄位內部註記外洩 **19 檔 43 處**（`work/_note_leak_scan.py`）
2. P1-B：原文逐字落差 **319 處**（稱號 label 68、修真 117…）
3. P2：23 檔 `notes` 非空；83 頁舊頁 fallback；`sec-<hash>` 不穩、`search-index.json` 12.6MB 可瘦身；物品卡無複製鈕／角色卡匯出；規則書本體不在 JSON、版本/房規 patch 層未做。

## 五、驗證（重跑）
```powershell
cd 'D:\\Codex\\UHTRPG rulebook'; $env:PYTHONIOENCODING='utf-8'
python work\\_site_audit_2027.py       # 整體檢查（唯讀）
python work\\_anchor_check.py           # anchor 17,440 missing 0 / dup 0
python work\\_fix_scope.py              # 對原文欄位落差
python work\\_online_parity_2027.py     # 線上 17 檔 sha256
```

---

# 附錄：舊 README（2026-12-21 以前的工作紀錄；僅沿革參考）

'''

io.open('README.md', 'w', encoding='utf-8').write(new_head + old)
print('README updated', len(new_head))
