# 整體檢查報告（2027-01-01）

範圍：全 repo 的資料層（1,158 JSON）、索引（18,470 卡）、樣張（1,158 HTML）、樣張首頁／物品總覽、閱讀器（search-index／terms／tags／left.htm／script.js）、搜尋、線上（GitHub Pages）一致性。工具：`work/_site_audit_2027.py`（原始數據 `work/rules-research/_audit_2027_raw.json`）、`work/_online_parity_2027.py`、`work/_anchor_check.py`、headless Chrome。
基線：`95806388`（最新已推 commit）。

## 總結

| 層 | 結果 |
|---|---|
| A. 資料 JSON（1,158 檔） | **PASS**：check_resource_json 0 bad；schema 0 bad；source 全可解析（0 fail）；id 唯一 1,158 |
| A. 欄位一致性 | **PASS**：2,982 levels rows `effectivePrice == price or priceDefault` 全對；priceSource 原文 1,438／規則預設 1,107／整理 14／null 423；trait 引用 5,937 全部可解析（0 unresolved） |
| A. 文字 vs 原文 | **PASS（已知殘留）**：structure OK；偶有 label/attributes/text/price 整理落差（見 F1），與前次一致、無新增 |
| B. 索引 | **PASS**：18,470 卡、uid 全有且唯一、id 唯一、anchor 17,440（含 lv- 2,640）全部可在樣張找到（0 missing）；page_map 1,000 目標皆存在；feature_id_map 37 筆全對 |
| C. 樣張 | **PASS**：應有 1,158 份、實有 1,158（0 missing、0 orphan）；**1,158 份內嵌 `uhtrpg-resource` JSON 與 data JSON 逐檔完全相等**；samples/index.html 1,159 連結 0 missing、1,132 卡；items_overview 1,773 個 item 錨點 0 bad；left.htm 1,233 條、1,095 個目標 0 missing |
| D. 閱讀器／搜尋 | **PASS**：search-index 1,083 頁（1,000 有 sample 對照、83 頁走舊頁 fallback，舊 index.html 全存在）；terms 174、tags 1,019；搜尋抽測全部正常（下表） |
| E. 線上一致性 | **PASS**：17 個關鍵檔（items.json、page_map、feature_id_map、script.js、style.css、index.html、search-index、terms、tags、left.htm、samples/index、items_overview、3 份樣張、2 份 JSON）正規化 CRLF 後 sha256 **17/17 相同** |
| F. UI 實測 | **PASS**：本機 headless Chrome 開 `reader/index.html?q=D級 血統` → DOM 有「495」「血統 174」「21世紀的夜霧殺人鬼」 |

## A. 資料層數字

- docs 1,158：血統 216、子資源 26、瞳術 30、改造 178、魔導書 20、技藝 209、能量池 61、專長 130、稱號 168、物品 103、修真 17。
- sections：levels 772、features 601、skills 778、prose 908、attachments 157、items 129、matrix 14、options 8、children 2。
- 單元：levels rows **2,982**、features **6,041**、skills **6,332**、items **1,773**、attachments **526**。
- trait 引用 5,937，unresolved **0**。
- `priceSource`：原文 1,438、規則預設 1,107、整理 14、null 423；`effectivePrice` 非 null 2,559（與前次一致）。

## B. 索引

- cards **18,470**（kind：特性 6,041、技能 6,332、物品 1,773、血統 860、改造 643、稱號 600、附屬 526、技藝 246、資源·血統 216、資源·技藝 209、資源·改造 178、資源·稱號 168、修真 136、專長 130、資源·物品 103、瞳術 95、資源·能量池 61、魔導書 60、資源·瞳術 30、子資源 26、資源·魔導書 20、資源·修真 17）。
- anchored 17,440（特性 6,039、技能 6,332、物品 1,773、附屬 526、血統 860、改造 643、稱號 600、技藝 246、修真 136、瞳術 95、魔導書 60、專長 130）；lv- 2,640（專長 342 列不建卡）。
- 樣張頁 id 唯一、無重複（上次檢查 0 dup；本次 anchor 解析 0 missing）。

## C. 樣張

- 1,158/1,158 樣張嵌入 JSON == 最新 data JSON（重渲染後一致）。
- samples/index.html：1,159 個檔連結（含 items_overview）0 missing、1,132 卡、lead 動態計數（血統 216、改造 178、稱號 168、瞳術 30、修真 17、魔導書 20、技藝 209、物品 103、能量池 61、專長 130，共 1,132）。
- items_overview.html：103 檔、1,773 items、錨點 0 bad。
- left.htm：1,233 條（1,095 有連結）0 missing；舊 reader 路徑全存在。

## D. 閱讀器／搜尋

- search-index.json：1,083 頁；1,000 頁可由 `page_map.json` 對到樣張；**83 頁** fallback 舊頁：規則 64 頁＋19 個資源頁（總綱、永久瞳術固化、薩滿祭司、死靈法師、盧恩 4 個總綱、魔導書總綱、10 個專長總頁、天賦/怪癖/缺陷）→ 這 83 個舊 `reader/<p>index.html` 全部存在（0 missing）。
- 搜尋抽測（S2T 模擬，items.json）：
  | 查詢 | 命中 | 查詢 | 命中 |
  |---|---:|---|---:|
  | D級 血統 | 495（血統 174） | 衝擊武器 | 4 |
  | D級 改造 | 364（改造 115） | 衝擊武器（簡體） | 4 |
  | D級 稱號 | 356（稱號 164） | 查克拉 | 130 |
  | D級 物品 | 523（物品 371） | 袖裏乾坤 | 1 |
  | D+600 | 350 | 元氣 | 55 |
  | 專長 | 445 | | |
- UI 實測：headless Chrome `?q=D級 血統` → 「495」「血統 174」「21世紀的夜霧殺人鬼」出現在渲染 DOM。

## E. 線上一致性

`work/_online_parity_2027.py`：17/17 檔（先去 CRLF 差異）sha256 相同；`_online_check_2027.py` 先前也已全過（18,470 卡、uid 全有、死神欄位、lead、`__` 連結）。

## 發現與待決（P 級）

### P1（內容，既有、非本次結構回歸）
- **F1 原文比對殘留**（`_fix_scope` 同法）：稱號 label 68、修真 label 117、改造 label 46、瞳術 label 20、血統 label 12、魔導書 label 4；瞳術 attributes 9、修真 attributes 16；魔導書 trait 12；改造 text 1；技藝 price 4、修真 price 10（後兩者 priceSource=整理）。
  - 例：改造 label「D級」（原文無級名，合成）、瞳術 attributes「待定｜自由屬性點 4…」、魔導書 trait「書魔使（人型：夜天之書管制人格）」與 feature 名不符、修真 label「養氣壯魄（D）」。
  - 這些是「整理／合成」型落差，不影響結構或錨點；若要把「原文逐字」做到全 0，需要逐一回原文判定（是否只是顯示格式、還是要改回原文）。
- **F2 玩家欄位內部註記外洩**：19 檔、43 處（`_note_leak_scan.py`）：死亡騎士 7、預言之子 7、原力女巫_暗夜姐妹 4、未來人 4、信息員 3、巫師路線 2、死靈牧者 2、流氓路線 2、牧師路線 2、代行者、巫女_神祝、東方不敗、業務員、武僧路線、港漫強者、皇牌機師ACE、黃金精神、人民英雄、假面騎士Geiz 各 1。
  - 例：`pool="符文能量（原文 p8：能量：符文能量）"`；`trees=["原文無此欄（全頁 p39…）"]`；`name="原文無此欄（未具名技能）"`；`trees=["A 級程序開啓（原文 p29）"]`；`price="無（原文無價格列）"`；`ref="原文 p18–p20"`；`produces` 含 `§4`。
  - 違反 `SCHEMA.md` 原則（玩家文字不得有內部字樣），建議專項回原文清理。
- **F3 notes 非空 23 檔**（如死神稱號 2 條）：QA 註記，JSON 有、樣張不渲染；與 `SCHEMA.md` 的 `notes` 說明要一致（要嘛更新規格、要嘛清空）。
- **F4 83 頁未轉樣張**：規則 64＋資源 19（清單見上）；舊頁 fallback 可用，不是壞連結。

### P2（文件漂移，本次已修）
- `data/SCHEMA.md` 未記載 2026-12-31 新增欄位 → **已補**：levels rows 的 `priceDefault`／`effectivePrice`／`priceSource` 語義；新增「索引與錨點」節（items.json 欄位／uid／anchor 型別／page_map／feature_id_map／lv-）。
- `data/README.md` 仍寫「目前樣張（3 個大型稱號）」→ **已改**為全量（1,158 樣張、1,132 主資源、type 計數、83 fallback、嵌入 JSON 一致）。

### P2（可選）
- 舊頁 `search-index` 的 83 頁 fallback 是設計上的；若要全部轉樣張需處理總綱/專長共享 source 與規則頁（規則頁不在資源 JSON）。
- UI 尚無「一鍵匯出角色卡」；已有等級列卡、複製本級、預設價 badge。

## 結論
- **結構、索引、錨點、連結、嵌入 JSON、搜尋、線上一致性、UI 全部通過**；無壞連結、無缺錨、無 JSON 錯誤、無缺樣張。
- 剩下的都是**內容層既有問題**（F1 原文比對殘留、F2 內部註記外洩 43 處、F3 notes、F4 83 頁舊頁 fallback）→ 建議下一輪處理 F2（43 處，風險低、對玩家可見）優先，再處理 F1/F3。
