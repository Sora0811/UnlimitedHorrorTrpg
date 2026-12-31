# 搜尋改善 S→M 獨立 R2 覆核（2026-12-31）

## 結論
- **RESULT: PASS（S→M 可驗收）**。S/M 承諾的資源頁卡、專長類別、錨點、切詞、簡繁、extra/價/等級比對、結果上限、page_map 新樣張連結皆已到位。
- **問題數：4 已修、1 未修（不阻斷）**；另列 2 項遺留疑點。
- 覆核基準：`USER-SEARCH-TEST-2026-12-30.md`；主線在覆核中途 commit `cf92efaa`，本報告以該 commit 的程式為基準，再驗證本次 4 個修正。
- 修正只動 `reader/script.js`；`build/*`、`data/*` 未改。

## 已跑驗證
1. `python work/_anchor_check.py`：**cards with anchor 14,801、missing 0、dup ids 0**；overview item anchors 1,773、bad 0。
2. `python work/_searchtest2.py`：
   - 查克拉概述 → 1 資源卡（`資源·能量池`）；仙風雲體術 → 1 資源卡。
   - 衝擊武器 → 4 items（含空氣槍、空氣炮、重擊棍棒、步擲明王變化）；力場武器 → 14 items（含空氣槍）。
   - 專長 → 431 items，其中 **130 專長卡**；超魔專長 → 25 專長卡；輪迴隊 → 31 專長卡。
   - 元氣 池 → 1（資源卡元氣）；元气 → 30 items / 29 pages；能量 → 2,834 items；傷害 → 5,788 items，前端有上限。
3. 抽 10 個 anchor（對應頁實際 HTML）：
   - 物品：空氣槍 `#item-0-0`、空氣炮 `#item-0-9` → `article.item-card`，名稱與價格正確。
   - 專長：暗器大師 `#s0` → levels section，`1 級：袖裏乾坤` 在內。
   - 技能：火球術 `#k-2-2`、火遁 `#k-4-75`、閃現 `#k-4-0` → `article.skill`，名稱與價格正確。
   - 特性：暗器精通 `#f-4-2`、畸人自愈 `#f-1-3`、能量壓縮 `#f-2-7`、鋼鐵意志 `#f-1-0` → `div.tb`，`data-trait` 對應。
4. `python build/build_item_index.py` 重跑：docs 1158、items **15,831**、page_map **1000**；跑前後 `items.json`／`page_map.json` SHA-256 完全相同（deterministic）。
5. 樣張 diff（`cf92efaa`）：**不是只有加 id**。`specialty_KungFu.html` 該行只有 `sec-<hash>` 改變；全體抽樣可見 `anchor-id` 12,898 行、`.items` CSS 2,589 行、`sec-hash` 1,544 行，另有多項附隨改行。CSS 是先前 renderer 變更的補渲染；`sec-hash` 抖動見下方遺留。
6. `build/check_resource_json.py`（依檔案清單）：`title` 170/170 PASS、`bloodline` 216/216 PASS、`nengliangchi` 61/61 PASS（共 447 檔、0 FAIL）。
7. `node --check reader/script.js`：exit 0。
8. 抽出 S2T／snippet／mark 做 Node 單元驗證：2,644 對全部逐對轉換正確；`来机术杀权条树枪桥欢` → `來機術殺權條樹槍橋歡`；`元氣 池` snippet 只標記「元氣」；`<封解主（Michael）>` 正確跳脫。

## 確認並修正（4）
1. **S2T 非 BMP 錯位（嚴重）**：表含 2 個非 BMP 字，原程式以 `i += 2` 按 UTF-16 code unit 切，從第一個非 BMP 起整段錯位。`来/机/杀/权/条/树/枪/桥/欢` 等 100 多字無法轉換，且部分繁體字被反向轉成別的簡體字。改為 `Array.from`、`for...of`、regex 加 `u`；逐對驗證 2,644 對全對。
2. **`mark()` HTML 注入／漏字（高）**：實際索引已有 `天使：<封解主（Michael）>`；原 `mark()` 未跳脫就進 `innerHTML`，標籤內容被瀏覽器吃掉，且有 XSS 面。改為先 `escHtml` 再包 `<mark>`；測 `<封解主（Michael）>` 顯示正確。
3. **多詞 extra snippet 標記過長（中）**：原以 `q.length` 標記第一個 token，查「元氣 池」會把「元氣用法」整段包進 mark。改記錄實際命中 token 長度 `n`；測得只標「元氣」。
4. **搜尋併發競態（中）**：載入中第二次 `runSearch` 會因 `ITEM_LOADING` 拿到 `null`，舊查詢完成後又覆寫新查詢。改為共用 in-flight Promise（search index／terms／page_map／items）＋`SEARCH_RUN` 版本號丟棄過期結果；submit 前清掉 debounce timer。此項以程式審閱與邏輯驗證修正，未做慢網瀏覽器重現。

## 未修／遺留
1. **樣張 `sec-<hash>` 不穩定（未修）**：`render_resource.py` 的 `abs(hash(title))` 受 Python hash randomization 影響，每次 re-render 都變；且 section 同時有 `id="s{i}" id="sec-..."` 兩個 id。重 render 1158 檔不在本次「不重跑整包」範圍，故只記錄。建議日後改用穩定 hash 或移除第二個 id，再重 render。
2. **page_map 只覆蓋來源唯一者（設計限制）**：page_map 1,000 筆，reader/search-index 1,083 頁中 **999 頁**可轉新樣張；84 頁仍 fallback 舊頁（如部分總綱、重複來源稱號）。「查克拉概述」已正確轉新樣張，不阻斷 S/M，但「全部頁面命中皆開新樣張」尚未完全成立。
3. **extra 有截斷（設計限制）**：feature/skill/item extra 分別約 360/480/520 字，深尾全文仍可能搜不到；本輪設定如此，未改。

## 備註
- `_searchtest2.py` 以 Python code point 索引 `_s2t_pairs.txt`，本身不受 JS 的 UTF-16 錯位影響，因此原測試全綠仍漏掉 S2T bug；本次已另外用 Node 驗證。
- 資源卡 anchor 為 `null`（開頁頂），重複 feature key 只有首筆有 anchor（符合設計）；`_anchor_check` 的 0 missing 僅涵蓋有 anchor 的 14,801 張。
- 臨時檔 `work/_review_sm.diff` 曾被主線 commit 進 `cf92efaa`，已自工作樹移除（工作樹留下 deletion，待主線提交）；本次未再新增其他臨時檔。
