# R2 獨立覆核委託：回執輪（R1–R4、M1–M2，2027-01-01）

對象 repo：`D:\Codex\UHTRPG rulebook`（工作樹，尚未 commit）。
依據：`D:\Users\a2463\Downloads\UHTRPG-資源書後續施作與維護回執.md`（原件）。
本輪報告：`work/rules-research/RECEIPT-ROUND-2027-01-01.md`。
圖例：必須修（must-fix）／建議（should）／備註（notes）。只改這一個檔：`work/rules-research/_RECEIPT_R2_REVIEW.md`；不要改其他檔案。

## 覆核重點（逐項驗證，不是只讀報告）
1. **R1**：`data/bloodline/bloodline_荒古聖體.json`（`selectionRules`、`reviewStatus/reviewNote`、B 列 `prerequisite`、自訂層列）。開 `reader/samples/bloodline_荒古聖體.html`：badge（選開/待確認/自訂層）、B 級「購買前提」、copy-data 內含對應文字。搜尋卡（`data/index/items.json`）flags/prerequisite 正確。是否有「來源錯誤」「把內部 QA 字樣外洩」「誤標」？`selectionRules` 20 檔是否為原文段落（檢查 1–2 個：Vendread、貝薩因都、噬血狂襲吸血鬼）。
2. **R2**：`reader/samples/title_太陽階梯.html` 的 `copy-data` 與 `preview-data`。選 C：copy 是否有「支付3點能量」、沒有舊的「支付1點」、「光合作用變爲呼吸作用」；html 有 `<del>`；歧義註記在不在。檢查一份普通文件（如 `title_死神稱號.html`）某等級 copy-data 完整性（名稱/價格）。`level_copy_text()` 是否確實照原文（對 1–2 個等級與 JSON 比對）。
3. **R3**：`reader/script.js` 的 `hitRole/isMetaToken/priceTier/priceOrder/levelRank/renderItemHits`：邏輯是否有明顯 bug（XSS：`mark`、`flags`、role 是否都 escape？）。用 node 或重現函式檢查：快速醫療的 5 個必測卡分類（納米維修機器人 get、高強度仿生陶瓷 upgrade、提升-劇毒君王 restrict、特工之路-快速醫療 get、自動維修 get）；D級 血統 不顯示操作列；排序（無前提→物品/附屬/子資源→技能/特性→其他→低級→低價）。`reader/index.html` 是否仍正常載入 script（`web/reader_script.js` 與 `reader/script.js` 是否同步一致？）。
4. **R4**：`work/_site_audit_2027.py` E1–E4 是否真的檢查（不是只寫 print 常數）？跑 `python work/_site_audit_2027.py`、`python work/_anchor_check.py`。是否把「結構/內容/互動」分區；有無假通過（例如比對自己剛寫的文字）。
5. **M1**：`build/rebuild_all.py`、`build/make_reader_site.py`、`web/reader_script.js`、`web/reader_style.css`、`DOCS-MAP.md`。在**乾淨 temp 複本**（不要動原目錄；複製 repo 到 `%TEMP%\uht_check_<n>`，排除 `.git`）跑 `python build/rebuild_all.py`：是否成功？`reader/samples` 有 1158 檔？抽樣比對：`title_太陽階梯.html`、`bloodline_荒古聖體.html`、`data/index/items.json`、`reader/search-index.json`、`reader/script.js` 與原目錄**位元組相同**？（注意路徑寫死在 OUT=ROOT；要整份複製）。回報結果。
6. **M2**：`data/ID-POLICY.md`、`build/assign_unit_uids.py`、`data/index/uid_migration_2027-01-01.json`、`data/index/feature_id_map_2026-12-31.json`、index uid。檢查：uid 全有唯一；抽 2 個 unit uid 與 JSON 核對；uids 與遷移表舊 uid→新 uid 抽樣正確（用 `work/_items_before_m2.json`）；`assign_unit_uids.py` 重跑是否 idempotent（可跑，讀寫 data JSON 前先備份？若會改檔案請在 temp copy 跑）。
7. **SCHEMA/報告**：`data/SCHEMA.md` 新欄位敘述是否與實作一致；報告 §0–§10 是否有誇大/不實（例如「2,982 份」寫成「1,158 種」）。

## 產出
- `work/rules-research/_RECEIPT_R2_REVIEW.md`：結論（通過／須修）、must-fix 清單（若有：檔案、位置、原因、怎麼改）、should/notes、實測數據（audit 輸出摘要、clean rebuild 結果、sha 比對）。
- 最後以訊息回我 3–6 行摘要 + must-fix 數。
