# 施作總報告（2027-01-01）：UHTRPG 2.34 資源書 → 可查／可抽／可讀

本報告是「UHTRPG 2.34 資源書資料化」工作的總覽：做了什麼、現在在哪、怎麼用、還差什麼。
詳細過程紀錄見 `work/rules-research/` 各階段報告；即時數據可用 §6 指令重跑。

---

## 0. 一眼看懂目前成果

| 項目 | 數量／狀態 |
|---|---|
| 資源 JSON（`uhtrpg-resource/1`） | **1,158 檔／11 型式**（血統 216、改造 178、稱號 168、瞳術 30、修真 17、魔導書 20、技藝 209、物品 103、能量池 61、專長 130、子資源 26）；`check_resource_json` **0 bad** |
| 單元 | 等級列 2,982、特性 6,041、技能 6,332、物品 1,773、附屬 526、prose 908 段、matrix 14 表 77 列、options 8、children 2 |
| 玩家向樣張 | **1,158 份**（每份內嵌一份 JSON，1,158/1,158 與 data 完全相等） |
| 樣張首頁／物品總覽 | `reader/samples/index.html`（1,132 卡、1,159 連結 0 missing）；`items_overview.html`（103 頁、1,773 物品、錨點 0 bad） |
| 搜尋卡索引 | **18,470 卡**（17,440 有頁內 anchor：特性 6,039／技能 6,332／物品 1,773／附屬 526／血統 860／改造 643／稱號 600／技藝 246／修真 136／瞳術 95／魔導書 60／專長 130） |
| 閱讀器 | 搜尋（繁簡、多詞、等級／價格／內文、種類 chip、更多）；舊頁 1,083（1,000 有樣張對照、83 走舊頁 fallback，舊頁 0 missing）；terms 174、tags 1,019、left.htm 1,233 條 0 missing |
| 線上 | https://sora0811.github.io/UnlimitedHorrorTrpg/（17 個關鍵檔正規化換行後 sha256 全等；latest commit `54d3a7dd`） |
| 整體檢查 | 2027-01-01 `SITE-AUDIT`：結構／索引／錨點／連結／嵌入 JSON／搜尋／UI／線上 **全 PASS** |
| 欄位與原文相符 | 20,104 項檢查中 319 處差異 → **98.4%**（多為 label/attributes 整理型） |
| 完成度（以資源書→可查可抽可讀為目標） | **約 95%**（核心可用；剩內容清理與 P2 技術債） |

---

## 1. 目標與原則

**目標**：把 2.34 資源書轉成
1. 機器可抽取的 JSON（`uhtrpg-resource/1`；`data/`），
2. 玩家向 HTML 樣張（`reader/samples/`），
3. 可搜尋／可篩選／可複製的閱讀器（`reader/index.html`）與搜尋卡索引（`data/index/items.json`）。

**原則（全程遵守）**
- 原文照錄：只去欄位前綴；不改字、異體字、標點、空白；段內 CRLF→單空格、段間 `\n\n`；不加原文沒有的數值／價格／規則。
- 不建 `ref`；`notes` 原則為空（現有 23 檔非空為既有例外，見 §5）。
- Docs/specs first；`data/SCHEMA.md`、各 pilot 報告先寫規格。
- 覆核強度：writer／實作者 → 獨立 R2 覆核 →（大批判）R3 覆核 → 主線對齊＋整體檢查。
- 直接 git commit/push（不詢問）。

---

## 2. 資料層（`data/`）

### 2.1 型式與數量（type 計；目錄見 `data/<dir>`）

| type | 數 | type | 數 |
|---|---:|---|---:|
| 血統 | 216 | 改造 | 178 |
| 稱號 | 168 | 瞳術 | 30 |
| 子資源 | 26 | 魔導書 | 20 |
| 修真 | 17 | 技藝 | 209 |
| 物品 | 103 | 能量池 | 61 |
| 專長 | 130 | 合計 | **1,158** |

### 2.2 規格（`data/SCHEMA.md` 為準）

- 頂層：`schema, id, type, name, source, essence, prerequisite, oncePrice, summary, sections, notes`（子資源另有 `subtype, parent, parent_name, relation`；專長 `category, subcategory`）。
- sections：`levels / features / skills / attachments / prose / matrix / options / children / items`。
- 2026-12-31～2027-01-01 新增（全部 levels rows）：
  - `priceDefault`：規則《主神空間》預設價（血統／瞳術 D+600、C+1200、B+3600、A+7200、AA+10800、S+14400；稱號 D+1000、C+2000、B+4000、A+8000、AA+12000、S+16000）；非標準級與無預設條文類型 → null。
  - `effectivePrice` = `price`（原文價）或 `priceDefault`；填角色卡／搜尋卡用這個。
  - `priceSource`：`原文` 1,438／`規則預設` 1,107／`整理` 14／null 423。
  - 統計：`priceDefault` 1,478、`effectivePrice` 2,559。

### 2.3 特性對位（2026-12-31）

- 稱號 37 個 trait 引用（15 檔）原 `feature.level=null` 配不到 → 補成唯一引用它的等級；稱號 1,196 個 trait 引用解析 0 unresolved（全站 trait 引用 5,937 全解析）。
- 稱號 26 個 `special` 改回原文（手動 10＋自動 16；FLAG A、化妝師 D、奇蹟劍士 D/B、牧師路線 B/A、精血養劍術 C、詠唱師 D、植物師/黑客 D→空、一拳超人 D、兵聖 D…）。
- 6 個 feature text 回原文（奇蹟劍士 百戰之軀、小刀使 看破、華山劍派 因材施教、記憶獵人 記憶超載、遊戲主播 專業眼光、阿薩辛刺客 死亡切割）；全稱號 ttext 1,216 全過。
- 稱號 `price` 236 列非原文 → 215 列改 null（由 `priceDefault` 承接）、21 列 CO指揮官 D–A 改原文逐字「D+500 ， DD+1000 ， C+2000 ， B+3000」。
- 死神稱號：`source` 修成 `資源/稱號/戰士類/死神稱號`；`oncePrice`、C/B/A `pool` 內部註記 → null；移除假特性「額外獲得的1個特性（原文未具名）」（feature 6,042→6,041）。

---

## 3. 索引／搜尋／樣張／閱讀器

### 3.1 索引（`data/index/`）
- `items.json`：18,470 卡。欄位 `id, uid, name, kind, resource_id, parent_id, level, price, acquisition, prerequisite, summary, ref, anchor, extra, category`。
  - `uid = resource_id + '#' + (anchor or id)`（全有、全唯一；外部引用請用 anchor 或 uid）。
  - 2026-12-31 新增**等級列卡** 2,640（kind＝血統 860／改造 643／稱號 600／技藝 246／修真 136／瞳術 95／魔導書 60）；`anchor=lv-{sec}-{j}`，`price=effectivePrice`，`extra` 含 label／attributes／special／pool／trees／traits／text，無原文價加「預設價」。
  - anchor 型別：特性 `f-{sec}-{j}`、技能 `k-{sec}-{j}`、物品 `item-{sec}-{j}`、附屬 `a-{sec}-{j}`、等級列 `lv-{sec}-{j}`、段 `s{sec}`。
- `page_map.json`：1,000 筆（舊頁 `p` → 樣張 `resource_id`）。
- `feature_id_map_2026-12-31.json`：37 張特性卡 `id` 舊→新對照（level 由 null→值；`anchor`/`uid` 不變）。

### 3.2 搜尋（`reader/script.js`；S→M 2026-12-30）
- 繁簡對照 2,644 對字、繁簡查詢；whitespace 為 AND 多詞；`itemHay` 含 name／summary／extra／kind／category／level+'級'／price。
- 結果含：項目命中（種類 chip、每資源上限、更多／收合、錨點直跳樣張）；頁命中有 `page_map` 走新樣張，否則舊頁。
- 排序加 row kind（血統/改造/稱號/瞳術/修真/魔導書/技藝 rank 1）。
- 抽測：`D級 血統` 495（血統 174）、`D級 改造` 364（115）、`D級 稱號` 356（164）、`D級 物品` 523（371）、`冲击武器`（簡體）4、`查克拉` 130、`袖裏乾坤` 1、`元氣` 55、`D+600` 350、`專長` 445。
- UI：等級卡「複製本級」、`price-rule`「D+600（預設價）」badge、`lv-` 深連結、選級預覽、`<del>` 替換刪線（太陽階梯/CO指揮官）、物品總覽三視圖。

### 3.3 樣張
- 1,158 份：每份內嵌 `<script type="application/json" id="uhtrpg-resource">`＝該 JSON 全文（1,158/1,158 逐檔相等）。
- `reader/samples/index.html`：1,132 卡、1,159 連結、0 missing（修好 2 個 specialty 壞連結；lead 動態計數）。
- `reader/samples/items_overview.html`：103 頁、1,773 物品、錨點 0 bad。
- `reader/samples/title_死神稱號.html`：無「原文未具名」假特性、含卍解。

### 3.4 閱讀器
- `reader/index.html` + `script.js` + `style.css`；`search-index.json` 1,083 頁（1,000 有樣張、83 走舊頁 fallback，舊頁全存在）；`terms.json` 174、`tags.json` 1,019、`left.htm` 1,233 條（1,095 目標 0 missing）。

---

## 4. 施工流程（怎麼做出來的）

1. **pilot → writer → R2/R3 → 全量**，分批推進：
   - 瞳術 30、魔導書 20、修真 17（早期 pilot→全量）
   - 改造 178：pilot 4＋GZ2a–GZ11 172 檔；10 位 R2 獨立覆核（24 確認錯誤修）
   - 稱號 168（+2 改造 type）：v6 REG→JSON、AC 回流、三輪 R1/R2/R3、特性/技能全文回填
   - 血統 216：12 批 writers＋12 位 R2 覆核（37 確認錯誤修）
   - 技藝 209：12 批 writers＋12 位 R2＋4 位 R3
   - 物品 103（1,773 items）／能量池 61／專長 130：pilot→writers→R2(12)→R3(3)→整修→整體檢查
2. **搜尋 S→M**（2026-12-30）：資源頁卡＋專長類別＋錨點＋S2T＋extra/價/等級可搜＋結果上限/更多＋page_map→新樣張＋物品總覽擴充；R2 修 4 個 bug（S2T 非 BMP、mark 跳脫、多詞 snippet、搜尋競態）。
3. **三項調查**（2026-12-31）：D級擷取可行性／程式準確率／版本房規可控範圍 → 報告 `EXTRACT-SURVEY-2026-12-31.md`。
4. **修補 ①~③**（2026-12-31）：priceDefault/effectivePrice；稱號 37 特性對位＋26 special；6 個 feature text；稱號 price 236；死神稱號；lv- 錨點＋等級列卡；samples index 壞連結；uid；R2 覆核 PASS。
5. **整體檢查**（2027-01-01）：`_site_audit_2027.py` 全量資料/索引/樣張/連結/搜尋/UI/線上一致性；報告 `SITE-AUDIT-2027-01-01.md`；補 `SCHEMA.md`／`README.md`。

**主要 commit**：`a94f3c1c`（血統 checkpoint）→`c47df052`（血統完成）→`e12504d1`（技藝完成）→`abed4fd9`（物品/能量池/專長完成）→`7939f5d7`（物品總覽入口）→`cf92efaa`＋`5d9cbef0`＋`44798370`（搜尋 S>M）→`ebe981a3`（三項調查）→`e61f66a3`（修補①~③）→`c7e2a8d7`（上線驗證）→`95806388`（剩餘四項）→`54d3a7dd`（整體檢查＋schema/readme）。

---

## 5. 驗證、數據、殘留

### 5.1 驗證（2027-01-01，可重跑）
| 檢查 | 結果 |
|---|---|
| `build/check_resource_json.py` 全 1,158 檔 | 0 bad |
| source 可解析（`rule_digest.parse_blocks`） | 0 fail |
| trait 引用 5,937 | unresolved 0 |
| `effectivePrice == price or priceDefault` 2,982 列 | 全成立 |
| index：18,470 卡、uid/id 唯一 | OK；anchor 17,440 全可在樣張找到（0 missing） |
| 樣張 1,158 存在、嵌入 JSON 一致 | 1,158/1,158 |
| samples/index 連結（1,159）／items_overview 錨點（1,773）／left.htm 目標（1,095） | 0 missing／0 bad |
| search-index 1,083 頁 | 1,000 映射樣張、83 fallback 舊頁皆存在 |
| 線上（17 檔去 CRLF 後 sha256） | 17/17 相同 |
| headless Chrome `?q=D級 血統` | DOM 有 495／血統 174／21世紀的夜霧殺人鬼 |
| R2 獨立覆核（`_FIX123_R2_REVIEW.md`／`_FIX2027_R2_REVIEW.md`） | PASS、must-fix 0 |

### 5.2 欄位與原文相符率（`_fix_scope` 抽欄位、`work/_site_audit_2027.py`）
20,104 項檢查中 319 差異 → **98.41%**：
- label 267（修真 117、稱號 68、改造 46、瞳術 20、血統 12、魔導書 4）
- attributes 25（修真 16、瞳術 9）、魔導書 trait 12、改造 text 1
- price「整理」14（修真 10：`[7]XP`→7XP；技藝 4：`D 級： +1000`→D+1000；皆 `priceSource=整理`）

### 5.3 待清理（下一輪順序）
1. **P1-A 玩家欄位內部註記外洩：19 檔、43 處**（死亡騎士 7、預言之子 7、原力女巫 4、未來人 4、信息員 3…；`_note_leak_scan.py`）
2. **P1-B 原文逐字落差 319 處**（§5.2；多為合成/整理 label，需回原文判定格式或改回原文）
3. **P2-A 23 檔 `notes` 非空**（QA 註記；與 SCHEMA 統一）
4. **P2-B 83 頁舊頁 fallback**（規則 64＋資源 19；舊頁可開）
5. **P2-C 技術債**：`sec-<hash>` 段 id 不穩（Python hash 隨機）；`search-index.json` 12.6MB 舊資料可瘦身；物品卡無複製鈕、無角色卡匯出；規則書本體不在 JSON、版本／房規 patch 層（④）未做。
6. 全量重建可重現性 R2 未獨立重跑（只讀）。

---

## 6. 使用方式（入口與指令）

### 線上（GitHub Pages）
- 首頁入口：https://sora0811.github.io/UnlimitedHorrorTrpg/
- 閱讀器搜尋：https://sora0811.github.io/UnlimitedHorrorTrpg/reader/index.html （`?q=關鍵字`）
- 樣張首頁：https://sora0811.github.io/UnlimitedHorrorTrpg/reader/samples/index.html
- 物品總覽：https://sora0811.github.io/UnlimitedHorrorTrpg/reader/samples/items_overview.html

### 抽取
- 直接読 `data/<類型>/*.json`；schema 見 `data/SCHEMA.md`。
- 任一頁面：`reader/samples/<id 的 / 換成 __>.html` 內 `<script type="application/json" id="uhtrpg-resource">` 取全文 JSON（驗證 1,158/1,158 一致）。
- 搜尋卡：`data/index/items.json`（`level`/`price`/`uid`/`anchor`/`extra`），深連結 `samples/<resource_id>.html#<anchor>`。
- 等級列：`sections[kind=levels].rows[level=="D"]`；價格用 `effectivePrice`（原文價 `price`，預設 `priceDefault`，出處 `priceSource`）。

### 重跑驗證
```powershell
cd 'D:\Codex\UHTRPG rulebook'; $env:PYTHONIOENCODING='utf-8'
python build\check_resource_json.py (開啟 data 各目錄檔案)   # 逐檔 PASS
python work\_anchor_check.py                                # anchor 17,440 missing 0 / dup 0 / overview 1,773 bad 0
python work\_fix_scope.py                                   # 對原文欄位落差（319）
python work\_site_audit_2027.py                             # 整體檢查（結構/索引/樣張/連結/搜尋）
python work\_online_parity_2027.py                          # 線上 17 檔 sha256
```
（重建：`work\_rebuild_123.py` 全 1,158 樣張 → `build\build_item_index.py` → `build\make_items_overview.py` → `build\make_samples_index.py`）

---

## 7. 主要文件

| 文件 | 用途 |
|---|---|
| [`README.md`](../../README.md) | 總入口（線上連結、數據、怎麼抽、文件地圖） |
| [`DOCS-MAP.md`](../../DOCS-MAP.md) | 文件地圖（現行／歷史／工具） |
| [`data/SCHEMA.md`](../../data/SCHEMA.md)、[`data/README.md`](../../data/README.md) | JSON 規格、資料層說明 |
| [`SITE-AUDIT-2027-01-01.md`](SITE-AUDIT-2027-01-01.md) | 整體檢查報告（2027-01-01） |
| [`FIX2027-2027-01-01.md`](FIX2027-2027-01-01.md)、[`FIX123-2026-12-31.md`](FIX123-2026-12-31.md) | 兩輪修補紀錄 |
| [`EXTRACT-SURVEY-2026-12-31.md`](EXTRACT-SURVEY-2026-12-31.md) | 三項調查（D級擷取／準確率／版本可控範圍） |
| [`USER-SEARCH-TEST-2026-12-30.md`](USER-SEARCH-TEST-2026-12-30.md)、[`CATALOG-GAP.md`](CATALOG-GAP.md) | 使用者搜尋測試、整體缺口盤點 |
| [`REMAIN-COMPLETE-2026-12-30.md`](REMAIN-COMPLETE-2026-12-30.md)、[`PILOT-THREE-2026-12-29.md`](PILOT-THREE-2026-12-29.md) | 物品/能量池/專長完成報告與 pilot |
| [`BLOODLINE-COMPLETE-2026-12-28.md`](BLOODLINE-COMPLETE-2026-12-28.md)、[`JIYI-COMPLETE-2026-12-29.md`](JIYI-COMPLETE-2026-12-29.md)、[`GAIZAO-COMPLETE-2026-12-28.md`](GAIZAO-COMPLETE-2026-12-28.md) | 血統／技藝／改造完成報告 |
| [`OPEN-ISSUES-2026-12-27.md`](OPEN-ISSUES-2026-12-27.md) | 既有問題清單（待拍板／顯示政策／資料債／流程債） |
| [`_FIX123_R2_REVIEW.md`](_FIX123_R2_REVIEW.md)、[`_FIX2027_R2_REVIEW.md`](_FIX2027_R2_REVIEW.md) | 兩輪 R2 獨立覆核報告 |
| [`_SEARCH_SM_REVIEW.md`](_SEARCH_SM_REVIEW.md) | 搜尋 S>M R2 覆核 |


## 8. 回執輪（R1–R4、M1–M2，2027-01-01）

見 [`RECEIPT-ROUND-2027-01-01.md`](RECEIPT-ROUND-2027-01-01.md)：逐級前提／選開／審核標記、本級＋選級複製、搜尋篩選／操作分類／排序、雙向核對（audit E1–E4）、完整重建入口 `build/rebuild_all.py`、穩定單元 uid（`data/ID-POLICY.md`）。M3／M4（P2）下一輪。
