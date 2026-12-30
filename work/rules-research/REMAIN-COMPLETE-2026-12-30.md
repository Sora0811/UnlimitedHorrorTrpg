# 物品／能量池／專長 完成（2026-12-30 早上）

## 產出
- **物品 `data/wupin/` 103 檔、1,773 items**（pilot 6 頁 170 items ＋ W1–W13 writers；13 批＋pilot）。schema 新增 `kind:"items"`（check／renderer／item index／samples 已支援）；item 欄位 `name, essence, price, category, size, level, stats[{k,v}], prerequisite, text, abilities[{name,text}], note`；`###`→abilities；stats 只放非核心軸（描述/價格/分類/尺寸/簡介/介紹/前提 一律歸 text/price/category/size/text/text/prerequisite）。
- **能量池 `data/nengliangchi/` 61 檔**（pilot 4＋E1–E6）：本體頁＝一頁介紹（prose 規則原文）＋可購買用法→skills（674 skills／132 prose）；**不擅自補價**（原文無價→null；R3 核對 170 組共用/整組價、603 有價 skills 全有原文出處、71 為 null）；oncePrice 15 檔有值。
- **專長 `data/specialty/` 130 檔**（pilot 7＋SB1–SB4＋R2 補 3）：五類＝建卡專長 5／一般專長 31（互動系 9、心智系 7、生理系 15）／戰鬥專長 38／輪迴隊專長 31／超魔專長 25（一階 12、二階 10、三階 3）。**一頁一專長**；level 只依原文明示「N 級」（不是括弧數字；特殊身份 1,2,3,5 因原文無 4 級）；**price/oncePrice 全 null（房規調整，不標價）**。
- 缺陷／天賦／怪癖 3 頁不做（之後歸規則書）。

## 流程（writers → R2 → R3 → 整修 → 整體檢查）
- **R2（12 位）**：物品 RW1–RW7、能量池 RE1–RE3、專長 RS1–RS2。
  - 物品確認並修正：RW1 1（魔幻D「警惕」漏抓價）、RW2 1（無支線武器 3 items level→無支線）、RW3 16（W5 4 檔：假 stats k、欄位被吞、體積/生命值/專長等）、RW4 3（無人機被吞 stats、KNIGHTMARE 能源、墨麒麟 5 筆 stats）、RW5 1（陰陽龍鬚扇分隔線）、RW7 11 items（27 stats＋1 描述）、RW6 0。
  - 能量池：RE2 修 1（範 summary 補「強者專用特殊能量」）；RE1／RE3 0。
  - 專長：RS1 0（另補 美麗陷阱／悄無聲息／賽車手 3 檔）、RS2 0。
- **R3（3 位）**：
  - 能量池 `_R3_NENGLIANGCHI_REVIEW.md`：**61/61 PASS**、0 錯、R2 修正驗證通過。
  - 專長 `_R3_SPECIALTY_REVIEW.md`：**130/130 PASS**、0 錯、R2 補 3 檔 PASS。
  - 物品 `_R3_WUPIN_REVIEW.md`：**103/103 PASS**、0 新錯誤；R2 修正全數驗證通過；R3 修 17 個尾端 ===== 分隔線欄位（14 檔）。
- **整修對齊（主線）**：無 id/essence/ref/notes 需改；重建 item index（加物品／專長卡）、samples index、物品總覽。

## 整體檢查（主線）
- 全站 **1,158 JSON PASS**（title 170／child 26／grimoire 20／xiuzhen 17／doujutsu 30／gaizao 176／bloodline 216／jiyi 209／wupin 103／nengliangchi 61／specialty 130）。
- item 索引 **14,699 卡**：特性 5,926／技能 6,318（含能量池 skills +674）／附屬 526／子資源 26／**物品 1,773**／**專長 130**。
- samples **1,132**（標題卡；另含子資源 26 頁）。
- `reader/samples/items_overview.html`：物品總覽三視圖（原文目錄（本質＞等級）／依等級／依類型）＋搜尋＋本質篩選；1,773 件／103 頁；pilot 與 full 截圖 `work/UserEvalShots/items_overview_v1.png`、`items_overview_level.png`。
- 新類 audit：wupin/nengliangchi/specialty regex 命中 0、ref 0、notes 全空。

## 遺留灰色（列各 R2/R3 報告，未自裁）
- 物品：md-v2 多處與原文不一致（漏 ##、假 H2、誤升 ###），writers 依原文 blocks 補漏/修正（例如劇情物品 81、消耗品 68、升級武器 57、A級以上武器 44…）；`分類：魔幻本質` 本質誤植解析、DD/CC/BB/AA 等級原樣、升級/形態/子插件留 abilities、同名重複 item保留、大鐵條 price 去尾句號等；RW2/RW6/RW7 等的灰色取捨列於報告。
- 能量池：原文矛盾照錄（殺氣「不是能量池」、犯二能量、波紋組合價 C+2000 vs 高級逐招 C+2000）、死氣之火 oncePrice 多級字串、鬥氣 4 級價全在 prose 0 skills、魔法力體質 prerequisite null、映魂 B 段但卡內 C+1000、零級補充包 oncePrice 300+3XP 而法術 null、靈能 49 招；R3 報告列明。
- 專長：強者炫招例句提「專長3級」而條目只有 1-2 級（照錄）、多武器戰鬥特殊段在 levels 前、原文重複字照錄、類別共同規則（含 XP 句）不複製進每條（另做類別頁或規則書）、level label 去尾冒號慣例；R3/RS 報告列明。
- writers build script 未同步 R2 修正（重跑會覆蓋；以現行 JSON 為準）。
