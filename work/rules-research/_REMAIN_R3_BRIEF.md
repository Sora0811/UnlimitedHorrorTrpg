# 物品／能量池／專長 R3 第三輪覆核共同指示

根目錄 `D:\Codex\UHTRPG rulebook`。你是 **R3 獨立覆核者**。R2 已完成；你做最後一輪驗證：腳本全量重跑 + 驗 R2 修正是否到位、沒修壞 + R2 灰色取捨有無被誤修成違規 + 抽看高風險。

## 讀
- `work/rules-research/_REMAIN_REVIEW_BRIEF.md`、對應共同 brief（`_WUPIN_COMMON_BRIEF.md`／`_NENGLIANGCHI_COMMON_BRIEF.md`／`_SPECIALTY_COMMON_BRIEF.md`）
- 各批 R2 報告（`_WUPIN_RW*_REVIEW.md`／`_NENGLIANGCHI_RE*_REVIEW.md`／`_SPECIALTY_RS*_REVIEW.md`）與 writer 報告

## 你要做的事
1. **全量腳本重驗**你負責的類別（自己寫，不沿用別人的）：
   - 原文保真（`R.parse_blocks`＋strays；玩家文字切段→原文子串，允許欄位前綴／已披露 CRLF 合併／結構標題）
   - 原文覆蓋（未覆蓋段與理由）
   - 結構／衛生（check PASS、render rendered、regex 0、ref 0、notes []）
   - 類別關鍵規則（物品：stats 不得含核心欄位、item 數對原文；能量池：不得自創價格、非 null price 必在原文；專長：價全 null、level 依原文標註、條目完整無漏）
2. **R2 修正驗證**：逐項重驗 R2 報告列為「已修」的項目；確認修後沒有新問題。
3. **抽看高風險**：R2 動過或列灰色的檔（各類 3–6 檔）。
4. 只修確認錯誤（最小）；修完重跑 check/render/audit。疑義不改列報告。
5. 報告：`work/rules-research/_R3_<類別>_REVIEW.md`（≤150 行）：全量計數、R2 修正驗證結果（通過/未通過）、新發現問題（已修/未修）、遺留疑點；最終訊息短：RESULT＋檔數/問題數。
6. 範圍：只改你負責類別的 `data/<類>/*.json`、重 render samples、報告、臨時腳本（清掉）。不改 scripts/其他類別、不跑索引/站點腳本。
