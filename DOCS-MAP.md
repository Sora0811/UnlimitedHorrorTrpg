# 文件地圖（DOCS-MAP） — 2027-01-01

> 這頁的功能：告訴你「現在該讀哪一份、哪一份已經過期」。
> 舊文件不刪（保留沿革），但**現行入口以這頁為準**。更新：2027-01-01。下方 §1 起為 2026-12-21 的脈絡（現已進展到全量，現行入口看 §0）。

## 0. 現行入口（2027-01-01）

| 文件／路徑 | 用途 |
|---|---|
| [`work/rules-research/IMPLEMENTATION-REPORT-2027-01-01.md`](work/rules-research/IMPLEMENTATION-REPORT-2027-01-01.md) | **施作總報告**（成果、流程、驗證、殘留、使用方式） |
| [`work/rules-research/SITE-AUDIT-2027-01-01.md`](work/rules-research/SITE-AUDIT-2027-01-01.md) | 整體檢查（2027-01-01；結構／索引／樣張／連結／搜尋／線上） |
| [`data/SCHEMA.md`](data/SCHEMA.md)、[`data/README.md`](data/README.md) | JSON 規格（含 priceDefault／effectivePrice／priceSource、索引 uid／anchor） |
| [`README.md`](README.md) | 總入口（線上連結、數據、怎麼抽、文件地圖） |
| [`work/rules-research/FIX2027-2027-01-01.md`](work/rules-research/FIX2027-2027-01-01.md)、[`FIX123-2026-12-31.md`](work/rules-research/FIX123-2026-12-31.md) | 兩輪修補紀錄 |
| [`work/rules-research/EXTRACT-SURVEY-2026-12-31.md`](work/rules-research/EXTRACT-SURVEY-2026-12-31.md) | 三項調查（D級擷取／準確率／版本可控範圍） |
| [`work/rules-research/OPEN-ISSUES-2026-12-27.md`](work/rules-research/OPEN-ISSUES-2026-12-27.md) | 既有問題清單（殘留待辦） |
| `data/*/*.json`（1,158 檔）、`data/index/items.json`（18,470 卡）、`reader/samples/`（1,158 份） | 現行資料／索引／樣張（全量） |
| 線上入口 | https://sora0811.github.io/UnlimitedHorrorTrpg/ （root `index.html`） |
| [work/rules-research/RECEIPT-ROUND-2027-01-01.md](work/rules-research/RECEIPT-ROUND-2027-01-01.md) | 本輪回執施作報告（R1–R4、M1–M2：狀態／驗收／可複驗） |
| [data/ID-POLICY.md](data/ID-POLICY.md) | 資源與能力 ID 政策（M2：uid 穩定規則、遷移表） |
| python build/rebuild_all.py | **完整重建入口**（樣張／索引／總覽／舊站；不刪 samples；--no-old 只重建資料層） |



## 1. 現在做什麼（最新方向）

| 文件 | 用途 |
|---|---|
| [work/rules-research/UHTRPG-2.34-Catalog.md](work/rules-research/UHTRPG-2.34-Catalog.md) | **玩家向資源書型錄／搜尋／預覽／複製** 的設計與功能規劃（50 題訪談整理版，2026-12-21；原檔在 Downloads，已存副本） |
| [work/rules-research/CATALOG-GAP.md](work/rules-research/CATALOG-GAP.md) | 對現有站台的**唯讀盤點報告**（Q49/Q50 B 方案）：可沿用模組、最早缺口、抽驗清單、依賴順序、工作量（2026-12-21，修訂：索引瘦身＋死靈法師＋子資料來源） |
| [data/SCHEMA.md](data/SCHEMA.md)、[data/README.md](data/README.md) | **新資料層 `uhtrpg-resource/1` JSON**：sections（levels/features/skills/attachments/matrix/prose/children）、子資料來源（parent/relation）、樣張用法 |
| [data/title/](data/title/) 、[data/child/](data/child/) | 全量 1,158 檔 JSON（11 型式；早期 pilot 為死靈法師／薩滿祭司／鬼滅之刃）（風月等） |
| [reader/samples/index.html](reader/samples/index.html) | **樣張首頁**（1,132 卡＋子資料連結；全量）；線上：<https://sora0811.github.io/UnlimitedHorrorTrpg/reader/samples/> 。單一頁面可直接分享，如 `…/reader/samples/title_機裝體.html` |
| [data/index/items.json](data/index/items.json)、[data/index/README.md](data/index/README.md) | **item 級搜尋卡索引**（瘦身；2026-12-21 首批 340 張：6 主資源＋22 子資源；由 `build/build_item_index.py` 產生） |
| 正式站 [reader/](reader/) | 舊版閱讀站（md-v2 → HTML；每頁 400 字搜尋索引，見 CATALOG-GAP 缺口） |
| [reader/v6-preview/](reader/v6-preview/) | v6 預覽 25 目錄（未被正式站連結；重建注意事項見 rebuild_previews.py） |

## 2. 資源登錄（v6 REG）現行文件

| 文件 | 用途 |
|---|---|
| [work/experiment/v6/SPEC-RESOURCE-v7.md](work/experiment/v6/SPEC-RESOURCE-v7.md) | REG v7 規範＋**§28 附則 AD**（特性僅記錄不核銷、本體價依價表、衝突後談） |
| [work/experiment/v6/RULINGS-M-2026-12-20.md](work/experiment/v6/RULINGS-M-2026-12-20.md) | 維護者裁定 M-01～M-09＋非池刻度補充 |
| [work/experiment/v6/TITLE-AC-REWORK-2026-12-20.md](work/experiment/v6/TITLE-AC-REWORK-2026-12-20.md) | 稱號 168 檔 AC 回流＋收斂結果（§6 只記錄、本體價、§7 622→39） |
| [work/experiment/v6/REMAINING-RULINGS-TITLE-2026-12-20.md](work/experiment/v6/REMAINING-RULINGS-TITLE-2026-12-20.md) | 稱號殘留 39 條待討論衝突（先整理、後談） |
| [work/experiment/v6/reg/](work/experiment/v6/reg/) | 254 份 v6 REG 底稿（稱號 168、魔導書 21、瞳術 30、修真 17、血統 7、technique 7、item 2、spell 1、specialty 1） |
| [work/experiment/v6/HANDOFF-RESOURCE-REG.md](work/experiment/v6/HANDOFF-RESOURCE-REG.md) | v6 資源登錄研究交接（2026-12-14；**部分已被後續規範與 AC 取代**） |
| [work/rules-issues/RULES-ISSUES.md](work/rules-issues/RULES-ISSUES.md) | 2.34 規則問題清單（第一輪掃描，2026-12-07；規則面） |
| [work/rules-research/](work/rules-research/) | 規則研究（大綱、詞彙、原文問題、改造結構等）；最早一批見 2026-12 初 |

## 3. 歷史／已過期（僅沿革參考，不代表現況）

| 文件 | 狀態 |
|---|---|
| [README.md](README.md) §1–§11、§0.5 數字 | 2026-10～12-08 舊況（§0.5 仍可作 md-v2/驗收歷史說明） |
| [HANDOFF.md](HANDOFF.md) | 2026-12-07 交接（早於 v6 登錄、新格式） |
| [PLAN-2026-12-07.md](PLAN-2026-12-07.md)、[DELIVERY-2026-12-07.md](DELIVERY-2026-12-07.md) | 2026-12-07 計畫／交付（已由 v6 與 Catalog 規劃取代） |
| `archive/`、`work/export/`、`deliverables/` 舊包 | 歷史輸出（非現行資料層） |
| `work/experiment/v6/` 早期 BATCH、R1/R2 報告、各批 changelog | 過程紀錄；最終口徑看 SPEC、TITLE-AC-REWORK、RULINGS |

## 4. 工具（依用途）

| 工具 | 用途 |
|---|---|
| `build/render_resource.py` | JSON → 玩家版 HTML（含 children 連結、子資源回連、複製本級；技能樹特性分組） |
| `build/annotate_tree_traits.py` | 標 `features[].tree`：沒對上等級表的特性＝技能樹特性（2026-12-21；機裝體 26 條） |
| `build/make_samples_index.py` | 產生 `reader/samples/index.html` 樣張首頁 |
| `build/split_embedded_children.py` | 死靈法師：神之本源內嵌風月拆出（特性→276 字＋children 連結）；死屍製作 4 連結 |
| `build/split_shaman_children.py` | 薩滿祭司：4 附屬→子資料；製作圖騰內嵌規格拆出＋連結 |
| `build/scan_embedded_children.py` | 掃描 features 內嵌召喚物／物品／招式候選（→ `work/rules-research/EMBEDDED-CHILDREN-CANDIDATES.md`） |
| `build/build_kimetsu_options.py` | 鬼滅之刃：呼吸法 8 流派拆成 `options`（D/C/B/A 條文）＋技能 `branch`（共通／8 流派） |
| `build/convert_title_reg.py` | 稱號 v6 REG → uhtrpg-resource/1 JSON 批次轉換（md-v2 抓特性全文；`--force` 覆寫）；2026-12-23 首批 149 檔 |
| `build/apply_qa_rulings_2026_12_26.py` | 套用 2026-12-26 QA 回執 Q01–Q05（犬神使／死神稱號／九劍宗師）；Q06 欺詐師不變 |
| `build/fix_shinigami_skills_jiujian_levels.py` | 死神稱號：53 技能全文回原文 txt；九劍宗師：9 校技能樹合併為依等級（group_by=level）＋levels.schools |
| `build/apply_skills_group_by_level.py` | 18 個多 skills-section 稱號合併為單一「技能（依等級）」section（group_by=level、level_order、branch_order；技能全保留）；配 `render_skills` 的 level_order 支援 |
| `build/convert_grimoire_reg.py` | 魔導書 REG → `data/grimoire/grimoire_*.json`（2026-12-27 完成 20 本；REG pN = parse_blocks 第 N 段取全文；--only/--force） |
| `build/convert_xiuzhen_reg.py` | 修真 REG → `data/xiuzhen/xiuzhen_*.json`（2026-12-27 pilot 2：體修／五行仙靈元法；支援第N層軸、attributes、描述段號 refs） |
| `build/convert_doujutsu_reg.py` | 瞳術 REG → `data/doujutsu/doujutsu_*.json`（2026-12-27 pilot 2：寫輪眼／直死魔眼；D–S 軸、描述段號 refs） |
| `build/check_resource_json.py` | 驗 `uhtrpg-resource/1` JSON（含 children 子資源） |
| `build/split_deathmage_children.py` | 死靈法師 22 召喚物拆分為子資料來源（已執行） |
| `build/make_reader_site.py` | md-v2 → 正式 reader 站（2026-12-21 已修：搜尋索引全文不截；重建會清空 reader/） |
| `build/rebuild_search_index.py` | **只重建** `reader/search-index.json`（全頁全文，不動其他 reader 檔；2026-12-21 新增） |
| `build/rebuild_previews.py` | 重建部分 v6 預覽（注意：非全部預覽目錄） |
| `build/extract_tags.py`、`build/extract_terms.py` | tags.json／terms.json 產生 |
| `build/rule_digest.py`、`build/reg_qa.py` | 原文段落解析、REG 結構檢查 |

## 5. 待辦（下一步施工）

1. ~~修 `build/make_reader_site.py` 搜尋索引截斷（`clean[:400]`／規則 `[:300]`），重建 search-index 並驗證深處關鍵詞。~~ **已完成（2026-12-21）**：`make_reader_site.py` 已改全文；`reader/search-index.json` 已重建（1,083 條、12.6 MB），深處查詢命中（滋養死靈→死靈法師；納米維修機器人→機裝體；提升-二類生命→太陽階梯；封鎖領域→3；冷鋼太刀→死侍）。
2. ~~item 級索引（瘦身：id/name/kind/resource/level/price/acquisition/prereq/summary/ref）——首批 唐門、機裝體、太陽階梯、死靈法師。~~ **已完成（2026-12-21）**：6 主資源＋22 子資源 → 340 張卡（`data/index/items.json`；`build/build_item_index.py`）。JSON 新增：唐門、機裝體、太陽階梯。
3. ~~搜尋結果卡片（來源／價格／前提）、分組排序、類型篩選（reader/script.js 接 `data/index/items.json`）~~ **已完成第一版（2026-12-23）**：reader 搜尋先顯「項目命中」卡（名稱／類型／級／價／取得方式／前提／摘要）→ 依資源分組＋種類 chip 篩選；點擊開 `reader/samples/` 樣張頁（新視窗）；下方仍列頁面全文命中。`make_reader_site.py` 的 SEARCH_JS 已同步；以無頭 Edge 實測 `?q=滋養死靈` 顯示「項目 1 個、頁面 1 個」。
4. ~~選級預覽＋替換劃線＋複製（太陽階梯、CO 指揮官）~~ **第一版完成（2026-12-26）**：頂層 `level_preview` config＋renderer `render_level_preview`（面板在第一個 levels 前、TOC 有連結、按鈕選級、`複製此級`）＋JS `showLevel`/`copyPreview`；太陽階梯（traits 模式：累積特性、`features[].replaces` 句段標 `<del>` 紅線刪除線、最新標「現行」、複製剔除 `<del>`）；CO指揮官（matrix 模式：選級顯示矩陣列＋截至該級等級說明）。SCHEMA §8。無頭 Edge 實測：太陽階梯選 C → D 舊版有 `<del>`＋現行；CO 選 D → 矩陣列＋D 級說明。仍待：其他資源擴充、複製文字句讀精修（太陽階梯的替換句段註記目前為人工初稿）。
5. ~~之後：改造 178 登錄 → 其他類型 → 165 稱號轉 JSON → 狀態／改善表單／批次替換。~~ **更新（2026-12-26）**：稱號 168 已全部轉 JSON＋QA 收尾；下一批為 **魔導書 21 → 修真 17 → 瞳術 30**（REG 已走完 R1–R3，尚無 JSON）；計劃書 `work/rules-research/NEXT-BATCH-PLAN-2026-12-26.md`（schema 擴充 attributes/bonus/skills meta power/profession/components/keywords/opposed、converter type-aware、QA 閘門、pilot 先 3＋2＋2 檔）。改造 176 再之後。覆核紀錄：`work/rules-research/AUDIT-2026-12-26.md`。
