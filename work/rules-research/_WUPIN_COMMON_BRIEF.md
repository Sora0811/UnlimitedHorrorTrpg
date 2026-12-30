# 物品批次共同指示（無 REG；新增 `items` section kind）— writers 必讀

根目錄：`D:\Codex\UHTRPG rulebook`。

## 先讀
1. `work/rules-research/_WUPIN_BATCHES.md`（批次名單；pilot 名單另給）
2. 既有 schema 範例：`data/jiyi/jiyi_止戈流.json`、`data/bloodline/bloodline_血族.json`（uhtrpg-resource/1 頂層與 sections 寫法）
3. `build/check_resource_json.py`、`build/render_resource.py`（已支援 `kind:"items"`）

## 來源
- 原文：`sys.path.insert(0,'build'); import rule_digest as R; R.parse_blocks('資源/物品/' + rel)`（**原文權威**；`R.parse_strays` 游離段照收）
- md-v2：`md-v2/資源/物品/<rel>.md`  فقط 互證
- 無 REG；**不寫 ref**；notes `[]`。

## 輸出 JSON（uhtrpg-resource/1）
- 路徑 `data/wupin/<id>.json`（id/name 見名單，id 已含目錄避免同名：`wupin_特異本質_D級武器`）。
- `type:"物品"`；`source:"資源/物品/"+rel`。
- 頂層：`schema,id,type,name,source,essence,prerequisite,oncePrice,summary,sections,notes`。
  - `essence`：頁面層級本質（目錄頂層就是 特異本質／科技本質／魔幻本質 才填；防具/載具/附魔改造/劇情物品 或混合→null；個別物品本質放 item.essence）。
  - `prerequisite`：頁面級前提（多數 null）；`oncePrice`：頁面一次性價（多數 null）；`summary`：頁首導言（無→""）。
- sections：
  - `prose`：頁首說明/規則（title 用原文小標或「說明」）。
  - `items`（核心）：頁內每個 `## 物品名` 一條；表格頁每列一條。item 欄位：
    - `name`（必填，原文名）
    - `essence`（原文「本質：」；無→null）
    - `price`（原文「價格：」；無→null；原文怎麼寫就怎麼寫，如 `D+100`、`C+2000`）
    - `category`（原文「分類：」；無→null）
    - `size`（原文「體積：」；無→null）
    - `level`：支線等級——取自原文（價格前綴 `D+100`→`D`；頁標題「D級武器」只是若原文等級；若原文有「無支線」→`無支線`；真的沒有→null）。**不要自創等級**。
    - `stats`：`[{ "k": 原文欄位名, "v": 原文值 }]`，放所有「非 name/essence/price/category/size/level/描述/### 特性」的欄位——例如 武器基本屬性、武器特殊屬性、武器傷害、武器傷害類型、耗能、能耗、盔甲基本屬性、盔甲特殊屬性、盔甲防禦、護甲、速度、載具類型、載具本質、出力、載員、能源、升級、認主、套裝、專長、屬性增強、武器系統、重武器、防禦、生命、生命值、攻擊、體積調整、特殊、效果、需求、前置、增幅、非封閉、武器、攻擊類型、專業…**照原文 key（去冒號）、照原文值、原順序**；不要改名、不合併。k 重複可保留（原順序）。
    - `prerequisite`（原文「前提：」值；無則 null；若已在 stats 有「前提」，這裡可省或 null——建議放 prerequisite，不再重複進 stats）
    - `text`：原文「描述：」全文（去前綴）；若該物品另有無欄位名的正文段落，接在後面（`\n\n`）。無→""。
    - `abilities`：`[{ "name": 原文 ### 小標（去前綴）, "text": 該 ### 全文 }]`——`### 特性名/能力/插件` 都收；無→[]。
    - `note`（可選）：原文「注：」等；無則省略或 null。
  - 其他：如頁首有表格/規則矩陣可放 `matrix`；若原文有需要保留的順序，依原文順序排 sections。
- **表格頁**（基礎冷兵器模板、其他 4 頁）：每列 1 個 item——`name`=第一欄；其餘欄位進 `stats`（k=表頭）；`text`=表頭屬性或特性欄的原文（若欄名是 武器基本屬性/武器特殊屬性/特性 則 stats 值本身已含；總之呈現原文）；等級/價格照原文（若表頭有「價格」欄或頁面統一 10 分→price 原文/ null；不要自創）。
- **附魔/改造頁**：每一條附魔/改造 = 1 個 item（`name`、`price`、`stats`（適用法則/限制等）、`text`、`abilities`）。
- **鐵律**：玩家文字全部照原文（不改字/異體/錯字/標點/全半角/空白；只去欄位前綴；原文段內 CRLF 合併單空格，段落間 `\n\n`）；不補原文沒的規則/數值/價格；不確定→null + 報告疑點。玩家文字不得含 `§`、`pN`、`待裁定`、`原文疑誤`、`原文無此欄`、`自檢`、`段號`、`節錄`、`REG`。

## 自檢
- `python build/check_resource_json.py data/wupin/<id>.json` PASS；`python build/render_resource.py data/wupin/<id>.json` rendered
- 玩家文字 regex 0（`§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄`）；ref 0；notes []
- **原文覆蓋表**：原文每 block/stray 有去處（列未對應段與理由）；玩家文字切段後回查原文子串（允許欄位前綴、CRLF 合併）
- items 數＝原文 `##` 數（表格頁例外，說明換算）

## 報告（簡潔 ≤250 行）
`work/rules-research/_WUPIN_PILOT_report.md`（pilot）／`_WUPIN_<W# >_report.md`：每檔 items/prose/abilities 數、原文 blocks、未覆蓋段與理由、md-v2 差異、取捨疑點、validation 一行。

## 範圍
只改/新增你名單內的 `data/wupin/<id>.json`、`reader/samples/<id>.html`、報告與 build script（`work/rules-research/_WUPIN_<批次>_build.py`）。不改其他批次/scripts（schema 腳本已由主線改好）、不跑索引/站點腳本。最終回報短：`RESULT: ok`＋檔數/最重要疑點。
