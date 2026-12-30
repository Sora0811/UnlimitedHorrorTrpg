# 專長批次共同指示（無 REG；一頁一專長）— writers 必讀

根目錄：`D:\Codex\UHTRPG rulebook`。決策（用戶 2026-12-29 晚，最終）：

- 範圍＝7 個原文檔、**5 類**：**建卡專長／一般專長（生理系、心智系、互動系＝社交）／戰鬥專長／輪迴隊專長／超魔專長**。**缺陷／天賦／怪癖不做**（之後歸規則書）。
- **每條專長各自做成一個資源 JSON（一頁一專長）**；索引每條一張「專長」卡。
- **等級依原文實際標註的「1 級」「2 級」…**，**不是**標題括弧「（1~5）」的數字（括弧只是可購範圍）；只有原文真的標出的級才建 level row。超魔的「一階／二階／三階」是分組，不是等級。
- **專長不標價格**（房規會調整）：不要寫 price 欄的值（一律 null）、不要加任何價格／XP／專長點換算、也不要寫「每級 6XP」這種換算句。原文若自帶價格句，照原文保留文字即可，但**不要**把它當 price 欄、也不要另加推導。
- 輸出一個 JSON 一專長；source 指向原檔；**五類配對如下**（category／subcategory）：

| 原檔 rel | category | subcategory |
|---|---|---|
| 建卡專長 | 建卡專長 | null |
| 互動系專長 | 一般專長 | 互動系 |
| 心智系專長 | 一般專長 | 心智系 |
| 生理系專長 | 一般專長 | 生理系 |
| 戰鬥系專長 | 戰鬥專長 | null |
| 輪迴隊專長 | 輪迴隊專長 | null |
| 超魔專長 | 超魔專長 | 一階／二階／三階（原組小標） |

## 先讀
1. 原文：`sys.path.insert(0,'build'); import rule_digest as R; R.parse_blocks('資源/專長/' + rel)`（原文權威）；md-v2 `md-v2/資源/專長/<rel>.md` 互證。
2. 範例：`data/jiyi/jiyi_仙風雲體術.json`（levels 卡寫法）、`data/bloodline/bloodline_血族.json`。
3. `build/check_resource_json.py`（TOP keys 必須齊：schema,id,type,name,source,**essence(null)**,prerequisite,oncePrice,summary,sections；notes []）。

## 輸出 JSON
- 路徑 `data/specialty/<id>.json`；id `specialty_<名>`（名見 pilot 名單）；type `"專長"`；source `資源/專長/<rel>`。
- 頂層：`schema,id,type,name,source,category,subcategory,essence(null),prerequisite,oncePrice(null),summary,sections,notes([])`。
  - `prerequisite`：原文「前提：」值（無→null）；`summary`：該專長自帶的引言/說明（多數→""）；**不要**把類別共同規則（如輪迴隊開頭、超魔開頭、建卡專長開頭）複製進每條專長——那些屬類別說明，報告列其原文位置，主線另做。
  - **不要**放價格：`oncePrice:null`；levels rows `price:null`。
- sections：
  - 有原文分級（`### 1 級`／`### 1 級：袖裏乾坤`／`### 1級：次級強化`…）→ `levels`（title「主體等級」或「等級」）rows：
    `{ "level": "1", "label": 原文該級標題（含級名；去 heading 標記，原文照錄例如「1 級：袖裏乾坤」）, "price": null, "pool": null, "trees": [], "traits": [], "special": null, "text": 原文該級內容全文 }`
    - **level 只取原文實際標註的級數**（1、2、3…；不能因標題括弧（1~5）補出未標註的級）。
  - 無分級標註（如超魔 穿透/增壓…單條）→ 不造 levels；用 `prose`（title「說明」或原文小標；text＝原文全文）。
  - 條目內若有其他原文小標/說明段落，依原文順序放 prose（title 用原文小標）。
  - 玩家文字照原文（不改字/異體/錯字/標點/全半角/空白；只去欄位前綴；段內 CRLF→單空格；段間 `\n\n`）；不得含 `§`、`pN`、`待裁定`、`原文疑誤`、`原文無此欄`、`自檢`、`段號`、`節錄`、`REG`。
  - 不寫 ref；notes []。

## 自檢
- `check_resource_json.py` PASS；`render_resource.py` rendered
- regex 0（同上規則）；ref 0；notes []
- 原文覆蓋表（該條目被切出的所有 blocks 有去處）；玩家文字回查原文子串（CRLF 合併例外）
- levels 數量＝原文實際標註級數；level 值＝原標註（非括弧）

## 報告
`work/rules-research/_SPECIALTY_PILOT_report.md`／`_SPECIALTY_S<# >_report.md`（≤200 行）：每條統計（levels 數/級名）、原文 blocks、未覆蓋段與理由、md-v2 差異、疑點、validation 一行。

## 範圍
只改/新增名單內 `data/specialty/<id>.json`、`reader/samples/<id>.html`、報告、build script（`work/rules-research/_SPECIALTY_<批次>_build.py`）。不改其他批次/scripts、不跑索引/站點腳本。最終回報短：`RESULT: ok`＋檔數/最重要疑點。
