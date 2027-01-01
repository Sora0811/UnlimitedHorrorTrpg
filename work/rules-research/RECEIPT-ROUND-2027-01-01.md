# 回執施作報告：R1–R4、M1–M2（2027-01-01）

依據：`UHTRPG-資源書後續施作與維護回執.md`（承辦：魚魚／審查：小璃，2027-01-01）。
本輪依「P0 → P1」：**R1、R2（P0）、R3、R4、M1、M2（P1）已施作**；M3、M4（P2）依回執 §四留待下一輪閱讀體驗調整。
基線 commit：`c4fe00ce`；本輪 commit：見文末（完成後填）。

---

## 0. 一眼看本輪

| 項 | 狀態 | 摘要 |
|---|---|---|
| R1（P0）逐級前提／共通限制／選開／審核 | **完成** | 新增 doc 欄位 `selectionRules`(20 檔)、`reviewStatus`/`reviewNote`(1 檔：荒古聖體 待確認)；等級卡顯示 `購買前提`、`選開規則`、`審核狀態`、`自訂層` flags；逐級前提 82 列（23 檔；56 列由等級描述的獨立「前提：」段移入）；搜尋卡 `prerequisite`（5,547 卡）／`flags`（617 卡：選開 598／待確認 23／自訂層 42）；本級複製含全部限制 |
| R2（P0）本級＋選級複製 | **完成** | 全部 2,982 張等級卡內嵌 `copy-data`（名稱/級別/實際價格/共通前提/購買前提/屬性/能量池/技能樹/特殊/特性文/描述/選開/審核；真換行）；2 份選級文件內嵌 `preview-data`（Python 預先算 HTML＋可獨立閱讀 copy；太陽階梯 C：D 舊版去取代句段＋C 現行，保留有效舊級能力） |
| R3（P1）搜尋篩選與排序 | **完成** | 類型／級別／價格／操作 4 種 chip；操作分類：取得／條件提升／限制・抵消／內文提及（句級語境）；排序：無前置 → 物品／能力 → 低級 → 低價；分類狀態持續（同一查詢切 chip 不重置） |
| R4（P1）雙向核對與分類 | **完成** | `work/_site_audit_2027.py` 擴充 E1–E4（原文→JSON→頁面→複製、uid、搜尋模擬）；結構/內容/互動分區；已知差異按原因分類（見 §5） |
| M1（P1）重建入口 | **完成** | `build/rebuild_all.py`（驗證→樣張→索引→總覽→首頁→舊站）；`make_reader_site.py` 非破壞式（保 samples/v6-preview）、script/style 來源 `web/`；移除 `sec-<hash>` 不穩 id → 重建確定性（連續兩次重建 key 檔 sha256 相同） |
| M2（P1）ID 穩定與相容 | **完成** | 單元穩定 `uid` 17,654 個存於 JSON（l 2,982／f 6,041／k 6,332／i 1,773／a 526）；索引卡 18,470 全有且唯一；舊 anchor-based uid → 新 uid 遷移表 18,470 筆；`data/ID-POLICY.md` |
| M3（P2） | 下一輪 | 閱讀體驗（首頁/導覽/閱讀說明） |
| M4（P2） | 下一輪 | 後續新增/修訂/裁定流程與驗證案例（SCHEMA 已同步本輪欄位） |

---

## 1. R1：逐級前提、共通限制、選開、審核狀態

### 1.1 資料（`data/SCHEMA.md` §R1）
- `selectionRules`: string[] — 原文「選開」段落。**20 檔**（Vendread、告死鴉、噬血狂襲吸血鬼、沉默術士、荒古聖體、萬中無一的武學奇才、雅娜斯特、技能製造軟件、最屌之人、貝薩因都、黑皇帝序列、丹特麗安的書架、殺威棒、道士、無敵鐵拳、桃花舞、靈魂同行者、鬥破蒼穹、魔彈射手…）。由 prose 標題含「選開」或含「選開」的段落抽出（原文照錄）。
- `reviewStatus` / `reviewNote`: **1 檔** — 荒古聖體：`reviewStatus='待確認'`、`reviewNote='本級別爲完全的展覽品，本書作者沒有經過任何審覈，所以建議不開放，若開放請ST自行善後。'`（原文「注」段）。
- 等級列 `prerequisite`（逐級購買前提）共 **82 列（23 檔）**：26 列既有（荒古聖體 B 等）＋56 列由 `text` 的獨立「前提：…」段移入（17 檔；人機改造等的「位置／前提」條目，原文照錄、只去欄位前綴）；另有 12 列是句中語句（如「…的前提…」），保留在 `text`，頁面與複製仍看得到。`note`（40 列）也顯示。
- 自訂層：`level` 含「自訂」的列（3 檔：荒古聖體 自訂層、焚城槍法 自訂、無限制功夫 自訂）→ 頁面／卡片標「自訂層」。

### 1.2 呈現
- 資源頁頁首：選開／待確認／自訂層 badges ＋「選開規則」「審核狀態」blocks（`build/render_resource.py`）。
- 等級卡：`購買前提：…`、`選開規則：…`、`審核狀態：…`、`自訂層` flag；`共通前提` 也放進卡內（讓複製帶走）。
- 搜尋卡（`data/index/items.json`）：`flags`（選開 598 卡、待確認 23 卡、自訂層 42 卡；共 617 卡有 flags；重複 flag 0）；等級列卡 `prerequisite` 取該列 prerequisite 否則文件 prerequisite；`extra` 含選開/審核文字（可搜尋）；`prerequisite`/`flags` 納入搜尋 hay。（R2 覆核 M-2：原先自訂層 flag 重複，已去重。）

### 1.3 必測案例 荒古聖體（D/B/自訂層）
- 頁面：`flag-sel`、`flag-review`（待確認）、`flag-custom`（自訂層）皆出現；B 級卡有 `購買前提`（「人物必須至少服用過一種C級以上的藥物…」）。
- 複製（`copy-data['lv-0-2']` 等）：含 `購買前提`；所有級含 `選開規則` 與 `審核狀態`。
- 索引：血統 D 列卡 flags = `['選開','待確認','自訂層']`；B 列卡 `prerequisite` = 該列前提（可搜）。

---

## 2. R2：本級／選級複製

### 2.1 本級複製（`copyCard`）
- `build/render_resource.py` 產生 `level_copy_text()`：名稱＋級別標籤＋`價格`（`effectivePrice`；原文無價時 `D+600（預設價）`）＋共通前提＋購買前提＋屬性/能量池/技能樹/基本加成＋贈送/擇招或特殊＋特性（名稱、rank、特性文）＋等級描述＋選開規則＋審核狀態。
- 全部 2,982 張等級卡都有 `copy-data`（audit：2,982 texts／0 bad）；`copyCard` 讀 `copy-data[card.id]`（無則 fallback 原 DOM）。複製文字為真換行（R2 覆核 M-1：`level_copy_text` 原誤用 `'\\n'.join` 字面反斜線 n → 已修為 `'\n'.join`；audit E2 已加「不得含字面 `\n`、必須含換行」斷言）。

### 2.2 選級複製（`copyPreview`）
- 2 份文件（`level_preview`）：**太陽階梯**（traits 模式）、**CO指揮官**（matrix 模式）；`build_preview_data()` 在 Python 端算好每個等級 `{html, copy}` 並內嵌 `preview-data`；JS `showLevel` 只換 innerHTML、`copyPreview` 直接複製 `copy`。
- `copy` 內容：`<名稱>（選級：C）`＋本質＋共通前提＋選開規則＋審核狀態＋「等級資訊（截至 C 級）」（各級價格/購買前提/屬性/能量池/技能樹/特殊/描述）＋「有效特性（截至 C 級）」（舊版＝原始文字扣除被後續 `replaces` 取代的句段；現行版＝最新 `提升-`）＋歧義註記。
- 必測 太陽階梯 C：`copy` 有 `支付3點能量`（C 現行）、**不含** `支付1點`（D 被取代句段）、**不含** `光合作用變爲呼吸作用`（D 被取代句段）；`html` 有 `<del>`（視覺刪線）。

### 2.3 歧義（待裁定）
- 太陽階梯「提升-二類生命」C：`replaces` 6 個句段 vs 新文 4 句，句段↔新句對應不唯一（語意合併無法逐句對應）。處理：保留原文，複製文字在舊版段以「已扣除被取代句段」呈現並附註記「（註：…的取代為多句段改寫，對應關係待裁定；已在文字中保留現行與舊版殘留。）」；待維護者裁定是否要給逐句對應表。

---

## 3. R3：搜尋篩選與排序

### 3.1 篩選（`reader/script.js` `renderItemHits`）
- 4 排 chip：**類型**（原有，改為資料驅動）、**級別**（D/C/B/A/AA/S/其他/無級別）、**價格**（D/C/B/A/AA/S/其他/—）、**操作**（取得／條件提升／限制・抵消／內文提及）。
- 狀態變數 `SEARCH_KIND/OP/LEVEL/PRICE`；同查詢下切 chip 不重置（`runSearch(SEARCH_LAST_Q)`）；換查詢才重置。
- 狀態列：「顯示 X / Y 個項目（操作：…）」。

### 3.2 操作分類（`hitRole`，句級語境）
- 取查詢 token（去掉級別詞／價格詞／類型詞等 metadata，如 `D級`、`血統`）；對每個 token 在 name/summary/extra/prerequisite 的出現，取**所在句子**判定：限制・抵消（失效/無效/不能/無法/不可/失去/取消/移除/免疫/壓制/阻止/禁止/抑制/抵消/抵抗/豁免/無視/不再）＞條件提升（提升/增加/再獲得…＋若/如果/已有/擁有/當你…）＞取得（獲得/得到/賦予/提供/給予/使你…）；名稱本身＝詞 → 取得；否则 內文提及。
- 驗證（快速醫療，344 命中）：`取得 191／條件提升 42／限制・抵消 85／內文提及 26`。必測：納米維修機器人＝取得；高強度仿生陶瓷＝條件提升；提升-劇毒君王＝限制・抵消；特工之路「快速醫療」＝取得；自動維修＝取得。
- 前端實測（headless Chrome `?q=快速醫療`）：4 種操作 chip 都出現、46 個 role 標籤、無 `undefined`。

### 3.3 排序（以 Catalog 偏好）
1. 無前提先（`prerequisite` 空）→ 2. 物品／附屬／子資源 → 技能／特性 → 其他 → 3. 等級低→高（D＜C＜B＜A＜AA＜S）→ 4. 價格低→高（D+600 基準…）→ 5. 名稱。
- 快速醫療排序前 5：細胞分裂藥劑(D+100)、培元丹(D+500)、治療指環(DOTA2,D+1000)、盾之徽章(D+1000)、太陽公主戒指(D+2000)（皆物品、無前提、D、價升）。
- 跨類衝突（有前提物品 vs 無前提能力）依 Catalog：先列實例、不指定權重；本輪以「無前提」優先，報告中記錄實例。

### 3.4 索引配合
- `itemHay` 納入 `prerequisite`、`flags`；搜尋「選開／待確認」可找到對應資源卡。
- D級 血統 命中由 495→588（多為前提/flag 文字命中，屬預期）；meta-only 查詢不顯示操作 chip（`D級 血統` 無操作列、無 role 標籤）。

---

## 4. R4：雙向核對（`work/_site_audit_2027.py`）

新增/擴充（E1–E4）：
- **E1 R1**：選開 20 檔／審核 1 檔／自訂 3 檔；荒古聖體頁含 選開/待確認/自訂層/購買前提；copy-data 含購買前提、選開、審核；索引卡 flags 正確（重複 flag 0、自訂層 42 卡）；等級列前提 82 列／23 檔。
- **E2 R2**：2,982 張等級卡 copy-data 全在（0 bad）；太陽階梯 C preview 斷言（3點、無 1點、無「光合作用變爲呼吸作用」、有 `<del>`）；CO matrix table 在。
- **E3 R3**：Python 重現 JS `hitRole`（句級）驗證 5 個必測卡；快速醫療 role counts；排序前 5。
- **E4 M2**：單元 uid 17,654；卡 uid 18,470 全有唯一；17,312 卡 uid 為單元 uid；遷移表存在。
- 全量既有檢查仍過：1,158 檔 check 0 bad；anchor 17,440／missing 0／dup 0；embed 1,158/1,158；samples/index 1,159 連結 0 missing；items_overview 1,773 錨點 0 bad；left.htm 1,095 目標 0 missing。
- **分區**：結構（schema/索引/錨點/連結/嵌入）0 失敗；內容（原文 <-> JSON）已知差異 319 欄位＋43 內部註記（20 檔含 荒古?→見 §5）；互動（UI 搜尋/複製/選級）headless Chrome 實測通過。

---

## 5. 差異分類與待裁定

### 結構：0 回歸
- 1,158 JSON PASS；2,982 levels rows 的 `effectivePrice` 全對；trait 引用 5,937 unresolved 0；index uid 全有唯一；anchor 17,440 全解析。

### 內容（既有，未新增）
1. **原文逐字落差 319**（label 267：修真 117/稱號 68/改造 46/瞳術 20/血統 12/魔導書 4；attributes 25；魔導書 trait 12；改造 text 1；price「整理」14）。多為合成/整理標籤或格式，不影響結構。
2. **玩家欄位內部註記外洩 19 檔 43 處**（死亡騎士 7、預言之子 7、原力女巫 4、未來人 4、信息員 3…；`_note_leak_scan.py`）。**仍待清理**（回執未列於 R1–R4，屬下一輪 / 專項）。
3. **23 檔 notes 非空**（QA 註記）。
4. 83 頁舊頁 fallback（規則 64 + 資源 19；舊頁存在）。
5. `sec-<hash>` id 不穩 → **本輪已移除**（只用 `s{i}`）。

### 待裁定（交維護者）
1. 太陽階梯「提升-二類生命」C 的 `replaces` 6 句段↔新文 4 句對應不唯一（§2.3）。
2. 荒古聖體「自訂層」與「待確認」：是否公開展示／禁搜或警示（本輪以 badge 標示，不隱藏）。
3. 「選開」規則：20 檔含原文「選開」；部分文件（如 噬血狂襲吸血鬼、沉默術士等）為混在長 prose 中的段落，`selectionRules` 以整段收錄；是否需再細分成獨立條目，待定。
4. 角色卡匯出（Markdown/純文字檔）尚未做（目前為複製到剪貼簿文字）；納入下一輪閱讀體驗。
5. 搜尋排序跨類衝突（有前提物品 vs 無前提能力）：本輪採「無前提優先」；是否需要更多權重待實例評估。

---

## 6. M1：重建入口

- 新增 `build/rebuild_all.py`：順序＝1) 全量 JSON 驗證（0 bad 才續）→ 2) 1,158 樣張（`render_resource.render`）→ 3) `build_item_index.py` → 4) `make_items_overview.py` → 5) `make_samples_index.py` → 6) `make_reader_site.py`（舊站；**不刪 `reader/samples`、`reader/v6-preview`**；script/style 來自 `web/reader_script.js`／`web/reader_style.css`）。`--no-old` 只做資料層。
- `build/make_reader_site.py`：改非破壞式（只重建 `資源/ 規則/ guide/ tips/` 與 7 個共用檔；img `dirs_exist_ok`）；不再注入舊 SEARCH_JS；`web/` 為 script/style 正式來源。
- 確定性：移除 `sec-<hash>`（Python hash 隨機）→ 連續兩次 `rebuild_all.py --no-old` 的 `title_太陽階梯.html`／`bloodline_荒古聖體.html` sha256 相同（`3bc8d986…`／`1e77d6b8…`）；`items.json`／`search-index.json`／`left.htm`／`script.js`／`style.css` 重建前後同 sha。
- 重建後：samples 1,158、items 18,470、anchor 17,440／0 missing、embed 1,158/1,158（audit 通過）。

## 7. M2：ID 政策

- `data/ID-POLICY.md`；`build/assign_unit_uids.py`（可重跑；已有 uid 不動）。
- 單元 `uid`：17,654（levels rows 2,982、features 6,041、skills 6,332、items 1,773、attachments 526）；格式 `{rid}#{l|f|k|i|a}{4位}`，存在 JSON 內，插入/搬移/改名/改 level 不變。
- 索引：卡 uid 18,470 全有且唯一（單元卡 17,312＋資源卡 1,002＋專長 130＋子資源 26）；`anchor` 為位置深連結（可能變）；文檔化規則。
- 遷移：`data/index/uid_migration_2027-01-01.json`（舊 `rid#anchor`/`rid#id` → 新 uid；18,470 筆）；`feature_id_map_2026-12-31.json` 的 uid 已更新新制。

## 8. 測試案例與可複驗入口

| 案例 | 驗收 | 複驗 |
|---|---|---|
| 荒古聖體 | B 級購買前提、共通選開、自訂層、待確認 標記＋複製 | 開 `reader/samples/bloodline_荒古聖體.html`；`work/_site_audit_2027.py` E1 |
| 太陽階梯 | 選 C：舊級保留、C 取代、複製有效文字、歧義註記 | 開 `reader/samples/title_太陽階梯.html`（選級預覽→C）；E2 |
| 搜尋 D級 血統 | 類型/級別/價格 chip、結果持續 | `reader/index.html?q=D級 血統`；E3 |
| 搜尋 快速醫療 | 來源/條件提升/限制/提及可辨識；排序 | `reader/index.html?q=快速醫療`；E3（role counts） |
| 全量掃描 | 結構 0 失敗；差異清單 | `python work/_site_audit_2027.py`、`python work/_fix_scope.py` |
| 重建 | 兩次重建同 sha、samples 未失 | `python build/rebuild_all.py`（連兩次） |
| 舊頁 fallback | 83 頁舊頁存在 | audit D1 |

可複驗指令（cwd 專案根）：
```powershell
$env:PYTHONIOENCODING='utf-8'
python work\_site_audit_2027.py      # 結構/內容/互動/複製/搜尋/uid（E1–E4）
python work\_anchor_check.py          # anchor 0 missing / 0 dup
python work\_fix_scope.py             # 原文逐字落差（319）
python build\rebuild_all.py           # 完整重建（可重跑；不刪 samples）
```

## 9. 檔案與改動

- 資料：`data/*/*.json`（+selectionRules 20 檔、reviewStatus/reviewNote 1 檔、單元 uid 17,654）
- 工具：`build/render_resource.py`（R1/R2：copy-data、preview-data、限制區塊、flags、移除 sec-hash、修 d shadowing）；`build/build_item_index.py`（flags、prerequisite、unit uid）；`build/assign_unit_uids.py`（新）；`build/rebuild_all.py`（新）；`build/make_reader_site.py`（非破壞式、web 來源）
- 閱讀器：`reader/script.js`（R3 篩選/分類/排序；flags/role 標籤）、`reader/style.css`（irol/iflag 樣式）、`reader/index.html`（經 make_reader_site 重生）、`web/reader_script.js`、`web/reader_style.css`（新，正式來源）
- 索引：`data/index/items.json`、`uid_migration_2027-01-01.json`（新）、`feature_id_map_2026-12-31.json`（uid 更新）
- 文件：`data/SCHEMA.md`、`data/ID-POLICY.md`（新）、`DOCS-MAP.md`
- 稽核：`work/_site_audit_2027.py`（E1–E4）
- 報告：本檔

## 10. commit 與線上

- 本輪 commit：2e1dd30e（回執輪 R1–R4／M1–M2：逐級前提與限制標記、本級/選級複製、搜尋分類篩選排序、稽核 E1–E4、重建入口、單元穩定 uid）；基線 c4fe00ce；已 push origin main。
- 線上（GitHub Pages，CRLF 正規化後逐檔比對）：
eader/script.js、
eader/style.css、
eader/samples/bloodline_荒古聖體.html、
eader/samples/title_太陽階梯.html、data/index/items.json 皆 **SAME**（含新 marker：isMetaToken、preview-data、
eviewStatus）。

## 11. R2 獨立覆核紀錄（2027-01-01）

覆核：`work/rules-research/_RECEIPT_R2_REVIEW.md`（獨立子代理，只讀驗證；全 repo 只新增該檔）。
- 實測通過：audit exit 0（1,158 docs／0 bad、2,982 rows、18,470 cards／uid 0 missing unique、17,440 anchor／0 missing、embed 1,158/1,158）；Node 實跑真 JS：5 必測卡 get/upgrade/restrict/get/get、快速醫療 344（191/42/85/26）、排序前 5 與真 JS 一致；太陽階梯 C copy 條件全過、有 `<del>`；script/style web=reader SHA 相同；乾淨 temp 複本 `rebuild_all.py` exit 0／48.7s、13 個關鍵檔重建前後 SHA256 全同；`assign_unit_uids.py` 連跑兩次 changed 0；遷移表 18,470/18,470 相符。
- **must-fix（2）→ 已修並回歸：**
  1. **M-1（R2 P0）**：`level_copy_text` 用字面 `\n` → 2,982 筆 copy-data 黏成一行且印出 `\n`（audit E2 原本太鬆）。已修 `build/render_resource.py:461`；E2 加斷言；全量重渲染、bad 0。
  2. **M-2（R1 P1）**：自訂層 flag 重複（荒古 自訂層卡 flags 兩個「自訂層」）。已修 `build/build_item_index.py` flags 去重；重跑索引 → 重複 flag 0、自訂層卡 42。
- **should（未阻塞，已記）**：audit 以 print 為主而非 hard assert（exit code 不看 FAIL）；E3 是 Python 重現 JS 規則而非直接跑 JS（真 JS 已由 Node 實跑驗過）；`termCard` 未轉義（既有）；§0 的 prerequisite／flags 數字易誤讀（已修正為 5,547／617 卡）。
- 另在本輪收尾時補做「逐級前提」：把 text 內獨立成段的「前提：…」56 列移入 `prerequisite`（17 檔），級列前提 26 → 82 列（23 檔）；重建、audit E1 已驗。
