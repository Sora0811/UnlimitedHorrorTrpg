# R2 獨立覆核報告：回執輪（R1–R4、M1–M2，2027-01-01）

覆核範圍：`work/rules-research/_RECEIPT_R2_BRIEF.md` 逐項。只讀驗證；除本檔外未改動 repo 任何檔案。
所有需要寫檔的動作（`_site_audit_2027.py` 會寫 `_audit_2027_raw.json`、重建、uid 重跑）都在
`D:\Temp\uht_check_1`（排除 `.git`、`__pycache__` 的整份複本）執行。

## 結論：**須修**（must-fix 2 條）

R1／R3／R4／M1／M2 的主體資料與機制經實測成立；但 **R2 本級複製有系統性文字錯誤（2,982 張全部受影響）**，
且 **R1 搜尋卡有一筆重複 flag**。兩條修好後可通過。

---

## Must-fix

### M-1（R2，P0）本級複製 2,982 份全部用「字面 `\n`」串接，複製出的文字不是分行，而是印出反斜線 n

- 檔案／位置：`build/render_resource.py:461`（`level_copy_text()` 結尾）
  `return '\\n'.join(lines)` —— 原始碼寫的是兩個字元的 `'\\n'`，不是換行字元 `'\n'`。
- 實證（在 temp 複本，HTML 與重建結果相同）：
  - `reader/samples/bloodline_荒古聖體.html` 的 `copy-data['lv-0-0']`：字串中 **9 個字面 `\n`、只有 4 個真換行**（真換行只來自內嵌的特性全文）。
    開頭實際為 `'荒古聖體 — D D級：天賦異稟\\n價格：D+600（預設價）\\n屬性：力量+2、耐力+2\\n特殊：…'`。
  - `reader/samples/title_死神稱號.html` 第一個等級卡：11 個字面 `\n`、2 個真換行；同樣 `'死神稱號 — D 真央靈術院學員\\n價格：D+1000\\n共通前提：…'`。
  - 影響全部 **2,982** 張等級卡（不是抽樣）。`copyCard()` 直接把該字串交給 clipboard，使用者貼上會看到整排 `\n`，名稱／價格／前提／特性全部黏在同一行。
- 為何 audit 沒抓到：E2 只檢查 `v.startswith(name)` 和 `'價格：' in v`，字面 `\n` 不影響這兩個條件 → 回執 §2.1 的「2,982 texts／0 bad」是形式通過，不能代表複製文字可讀。
- 另外：`build_preview_data()`（同檔 :567）用的是真 `'\n'`，所以「太陽階梯／CO 指揮官」的選級複製正常——問題只在 `level_copy_text()`，也就是「本級複製」整條路徑。
- 建議修法：
  1. `build/render_resource.py:461` 改為 `return '\n'.join(lines)`。
  2. 重跑 `python build/rebuild_all.py`（樣張全部重生）。
  3. 在 `work/_site_audit_2027.py` E2 加硬斷言：`'\\n' not in v`（字面反斜線 n），且標頭行之間是真換行；E2 失敗時讓程序以非 0 結束。
  4. 回執 §2.1／§0 的「已完成」在修好前應標為「須修」；目前的數字（2,982）本身正確，錯的是「可用」的含意。

### M-2（R1，P1）荒古聖體「自訂層」等級列的搜尋卡有重複 flag；回執把 42 張卡寫成 45 張

- 檔案／位置：`data/index/items.json`，卡 `resource_id='bloodline_荒古聖體'`、`kind='血統'`、`level='自訂層'`（uid 形式 `bloodline_荒古聖體#l…`）：`flags = ['選開','待確認','自訂層','自訂層']`。由 `build/build_item_index.py` 的 flag 組裝邏輯產生（文件級自訂層＋該列 `level` 含「自訂」各推一次）。
- 症狀：搜尋結果該卡渲染兩個「自訂層」badge；`flags` 統計「自訂層」45 次，但實際只有 **42 張**卡有自訂層旗標（其餘 41 張各一次）。回執 §0／§1.2「自訂層 45 卡」不實，應為 42 卡（45 次）。
- 建議修法：在 `build/build_item_index.py` 產生 flags 時去重（保留順序，如 `list(dict.fromkeys(...))`），重跑索引；若頁面等級卡也有同源重複，一併去重。回執數字改 42（或寫「42 卡／45 次」）。

---

## Should（非阻塞，但建議本輪或下一輪處理）

1. **R4 稽核沒有硬斷言**：`work/_site_audit_2027.py` E1–E4 皆是「從檔案實算後 print」，任何不符仍以 exit 0 結束；E3 是用 Python 重寫 JS 的 `hitRole`，不是跑真的 `reader/script.js`，兩邊日後可能漂移。這次 M-1 就是 E2 斷言過弱而漏掉。建議：關鍵計數改為 `assert`／非 0 exit，並把 E2 加上「字面 `\n` 為 0」；E3 至少與 JS 實跑結果對照。
2. **回執 §0 的「搜尋卡 `prerequisite`/`flags`（617 卡）」易被讀成 prerequisite 有 617 卡**：實測 `prerequisite` 非空 5,499 卡、有 flags 617 卡。建議分開寫。
3. **XSS 抽查**：`mark()`、`flags`、role 標籤（`ROLE_LABEL` 常數）、`meta`、`summary`、`prerequisite` 全部經 `escHtml`／`mark` 轉義；`extraSnippet` 也先用 `escHtml` 再包 `<mark>`，OK。但 `termCard()` 直接把 `t.term／t.card／t.notes／t.aka` 插入 template string（`reader/script.js:735-748`），未轉義——這是既有程式碼、不在 R3 新增範圍，若 terms.json 被外部注入會是 XSS 點，建議轉義。
4. **操作 chip 的計數**：`renderItemHits()` 的 opCount、類型 chip 計數都是對「整批命中」算，不是對當前類型／級別／價格篩選後的子集；切換 chip 後數字不會跟著變（狀態列 `顯示 X / Y` 倒是即時）。屬 UX 小問題。
5. **噬血狂襲吸血鬼 `selectionRules[0]`**：原文該段包含「歲月」通則＋選開句，整段收錄（回執 §5.3 已自述）。原文照錄無誤，但作為「選開規則」顯示會把一般規則一起放進限制區，建議未來拆獨立條目。
6. **`DOCS-MAP.md`／`README.md`／`SCHEMA.md` §R1 細目未逐行核對**（時間限制）；已確認 `data/SCHEMA.md` 有 `uid`、`selectionRules`（20 檔）、`reviewStatus`、等級列 `prerequisite`、索引 flags 敘述，`data/ID-POLICY.md` 存在。

---

## 實測數據（皆在 `D:\Temp\uht_check_1` 跑）

### A. `python work\_site_audit_2027.py`（exit 0）

- A1：docs **1,158**／unique ids 1,158；check bad **0**；schema bad 0；source parse fail 0。
- A2：level rows **2,982**；effectivePrice 正確 2,982/2,982；trait refs 5,937、unresolved **0**；單元：features 6,041／skills 6,332／items 1,773／attachments 526。
- A3：原文逐字落差合計 **319**（血統.label 12、瞳術.label 20、瞳術.attributes 9、改造.label 46、改造.text 1、魔導書.label 4、魔導書.trait 12、技藝.price 4、稱號.label 68、修真.label 117、修真.price 10、修真.attributes 16）＝回執 §5 所述。
- A4：內部註記外洩 **19 檔 43 處**；notes 非空 23 檔＝回執所述（既有、待清理）。
- B1：cards **18,470**；uid missing 0／unique true；id unique true；anchored **17,440**；缺樣張 anchor **0**。
- B2：page_map 1,000（targets not a doc 0）；feature_id_map 37（bad 0）。
- C1：samples 預期 1,158／實有 1,158；embed parity **1,158/1,158**；C2：samples/index 連結 1,159、missing 0；cards 1,132。
- C3：overview 103 docs／1,773 items／bad anchors 0；left.htm 1,095 targets／missing 0。
- D1：search-index 1,083 頁（page_map 對到 samples 1,000、unmapped 83＝舊頁）；terms 174、tags 1,019。
- D2：`D級 血統` 588、`D級 改造` 402、`D級 稱號` 365、`D級 物品` 524、`衝擊武器` 4、`冲击武器` 4（簡繁一致）。
- E1：selectionRules **20 檔**／review **1 檔**／custom-level **3 檔**；荒古頁含 選開＋待確認＋自訂層＋購買前提；荒古 copy-data 1 個等級含購買前提、全數含選開／審核；荒古等級卡 6，B 卡 prerequisite 有值。
- E2：level cards 2,982／copy texts 2,982／no copy-data 0／bad 0（但見 M-1，斷言過弱）；太陽階梯 preview `['D','C','B','A','S']`：C copy 有「支付3點能量」、無「支付1點」、無「光合作用變爲呼吸作用」、C html 有 `<del>`（7 處）；CO preview `['D','C','B','A','AA']`、html 有 `<table>`。
- E3（Python 重現）：納米維修機器人 get、高強度仿生陶瓷 upgrade、提升-劇毒君王 restrict、快速醫療 get、自動維修 get；快速醫療 hits **344**，role counts get 191／upgrade 42／restrict 85／mention 26；排序前 5：細胞分裂藥劑(D+100)、培元丹(D+500)、治療指環（DOTA2）(D+1000)、盾之徽章(D+1000)、太陽公主戒指(D+2000)。
- E4：unit uids **17,654**；cards 18,470 missing 0 unique；卡 uid 屬單元 uid 17,312；前綴 f6041/k6332/a526/l2640/r1002/c26/i1773/s130；migration 存在。

### B. 用 Node 實跑真的 `reader/script.js` 函式（非 Python 重現）

從 `reader/script.js` 抽 `S2T_PAIRS…hitRole` 原碼在 Node 20.10 執行，載入 `data/index/items.json`：
- 5 個必測卡結果與 E3 相同：`納米維修機器人 → get`、`高強度仿生陶瓷 → upgrade`、`提升-劇毒君王 → restrict`、`快速醫療 → get`、`自動維修 → get`（各 1 筆同名卡）。
- 快速醫療 hits 344；role counts 完全同 Python 重現（191/42/85/26）；`renderItemHits` 的排序前 5 同 E3。
- `D級 血統` 的 content token 為空（`isMetaToken` 過濾）→ 不顯示操作列／role 標籤，符合回執。
- `reader/script.js` = `web/reader_script.js`（SHA256 `20FE418A…`）；`reader/style.css` = `web/reader_style.css`（`5CE31D00…`）；`reader/index.html` 仍以 `<script src="script.js" defer>` 載入。

### C. M1 乾淨重建（`python build\rebuild_all.py`，完整＝含 make_reader_site）

- 複本 `/E` 排除 `.git`、`__pycache__`；exit **0**，耗時 **48.7s**。
- 輸出：`validate: 1158 files, bad 0`；`samples rendered: 1158`；`items 18470`；`page_map 1000`；overview `docs 103 items 1773`；samples index `titles 1132`；`pages=1019 search=1083`；`rebuild_all done`。
- 重建後 `reader/samples` 為 **1,160 個 html**＝1,158 份資源＋`index.html`＋`items_overview.html`（無 orphan／missing）。
- 重建前後 SHA256 **全部相同（13/13）**：

| 檔案 | SHA256（前 12） | 結果 |
|---|---|---|
| reader/samples/title_太陽階梯.html | 3BC8D98612FF | SAME |
| reader/samples/bloodline_荒古聖體.html | 1E77D6B8277A | SAME |
| reader/samples/title_死神稱號.html | B9152AB78C38 | SAME |
| data/index/items.json | 60D091E3C9A3 | SAME |
| reader/search-index.json | 899327B42A5F | SAME |
| reader/script.js | 20FE418AF4A7 | SAME |
| reader/style.css | 5CE31D008531 | SAME |
| reader/index.html | 3FB44CE705F1 | SAME |
| reader/left.htm | 5DABA60BAAFE | SAME |
| reader/samples/index.html | 56044C469A27 | SAME |
| reader/samples/items_overview.html | 8031CD8AC245 | SAME |
| reader/tags.json | 54CA4DF31B2C | SAME |
| reader/terms.json | 075E7496B329 | SAME |

→ 重建入口可用、可重跑、確定性與回執 §6 一致；`_site_audit` 寫的 `_audit_2027_raw.json` 只在 temp 產生。

### D. M2 uid

- `build/assign_unit_uids.py` 在 temp 連跑兩次：`docs changed 0`、`docs changed 0`（exit 0）→ **idempotent**。
- 遷移表抽全量核對（非抽樣）：`work/_items_before_m2.json` 的 18,470 個舊 uid（`rid#anchor`）→ `data/index/uid_migration_2027-01-01.json.map` → 依 `id` 對回現行 `items.json` 的 uid：**18,470/18,470 相符、0 bad、0 missing、0 extra key**。
- `feature_id_map_2026-12-31.json`：37 筆，全部 id 存在且 anchor 相符（audit B2）。
- `uid` 全量唯一：單元 17,654、卡片 18,470（audit E4/B1）。

### E. R1 原文性抽查

把 `Resource/<source>/index.html` 去標籤、去空白後比對：
- Vendread `selectionRules`（44 字）**逐字命中**原文。
- 貝薩因都（294 字）**逐字命中**。
- 噬血狂襲吸血鬼 兩條（211／42 字）皆**逐字命中**（第一條含「歲月」通則，見 should 5）。
- 沉默術士（52 字）**逐字命中**。
- `reviewStatus='待確認'`、`reviewNote`（「本級別爲完全的展覽品…」）、荒古聖體 B 級 `prerequisite`（「人物必須至少服用過一種C級以上的藥物…」）皆存在於資料；`source` 欄位本身只是路徑字串（不是原文），原文在 `Resource/…/index.html`。

### F. R2 太陽階梯／普通文件

- 太陽階梯 C `copy` 含「支付3點能量」；不含「支付1點」；不含「光合作用變爲呼吸作用」；含歧義註記「（註：二類生命 的取代為多句段改寫，對應關係待裁定…）」；`html` 有 7 個 `<del>`。
- 死神稱號 copy-data 有 5 個等級鍵（D/C/B/A/S），每筆都有名稱與價格（但受 M-1 字面 `\n` 影響）。
- 標題行有小冗餘（`荒古聖體 — D D級：天賦異稟` 的 `D D級`），屬外觀備註。

### G. 分區判定（R4）

- 結構：0 失敗（check、schema、embed、anchor、links、uid）。
- 內容：既有落差 319＋內部註記 19 檔 43 處，與回執 §5 一致，未見本輪新增。
- 互動：分類／排序／必測卡與真 JS 一致；但「複製」分區的 E2 未覆蓋字面 `\n`，需要補強（M-1、should 1）。

## 未跑／限制

- 未單獨重跑 `work/_anchor_check.py`（brief 要求）：audit B1／C3 已重算 anchor 17,440、missing 0、overview 1,773 bad 0；**頁內重複 id（dup）未獨立重驗**。
- `DOCS-MAP.md`／`README.md` 本輪改動未逐行 diff；`SCHEMA.md` 只核對新欄位存在與敘述大要。
- 未跑 headless Chrome UI；UI 行為以真 JS 函式在 Node 重現，加上靜態 HTML 檢查。
