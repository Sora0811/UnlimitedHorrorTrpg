# 技藝 R3 第三輪覆核共同指示

根目錄 `D:\Codex\UHTRPG rulebook`。你是 **R3 獨立覆核者**：在 R2 已修錯後做最後一輪驗證（不重做 R2 全文深挖，但要用腳本全量重跑 + 檢查 R2 修正是否真的到位、沒修壞）。

## 讀
- `work/rules-research/_JIYI_COMMON_BRIEF.md`（規格）
- `work/rules-research/_JIYI_REVIEW_BRIEF.md`（R2 標準）
- `work/rules-research/_JIYI_BATCHES.md`（你負責的 3 個批次名單）
- 各批 R2 報告 `_JIYI_RJ*.md` 與 writer 報告 `_JIYI_J*_report.md`（依你負責批次）

## 你要做的事（每批）
1. **全量腳本重驗**現行 `data/jiyi/*.json`（用你自己的腳本，不沿用任何人的）：
   - 原文保真：`R.parse_blocks('資源/技藝/'+rel)`（+parse_strays）；玩家文字切段去欄位前綴後是否為原文子串（允許 CRLF 合併／已披露結構標題）；列出非原文文字。
   - 原文覆蓋（未覆蓋段與理由）。
   - 結構 orphan/rank（traits↔features 同名同級）、同名重複、features text 非空、必填。
   - 玩家 regex `§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄` 0；ref 0；notes []。
   - `python build/check_resource_json.py`（你批次檔案）PASS、`python build/render_resource.py` rendered。
2. **R2 修正驗證**：把 R2 報告列出的已修項目逐項重驗（diff/欄位值/原文對應），確認真的修好且未引入新問題（如 summary 少了內容、branch 錯、effect 掉前綴等）。
3. **高風險抽看**：R2 動過或 R2 列為灰色的檔、長文/多技能檔，快速人工核 2–5 檔。
4. **修正**：只修確認錯誤（最小）；疑義不改、列報告。修完重跑 check/render/audit。
5. **報告**：`work/rules-research/_JIYI_R3_<n>_REVIEW.md`（≤150 行）：每批 PASS/FAIL 計數、R2 修正驗證結果（通過/未通過）、發現的新問題（已修/未修）、遺留疑點。最終訊息簡短：RESULT: ok/問題摘要＋檔數。
6. 範圍：只改你負責批次的 `data/jiyi/*.json`、重 render samples、報告與臨時腳本（收尾清掉）。不改其他批次/scripts、不跑索引/站點腳本。效率：腳本全量 + 抽看，盡快收尾。
