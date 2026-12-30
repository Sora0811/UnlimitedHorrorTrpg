# 物品／能量池／專長 pilot 驗收（2026-12-29 夜）

## 共通驗收結果（主線重跑）
- `check_resource_json.py`：**17/17 PASS**（wupin 6、nengliangchi 4、specialty 7）
- `render_resource.py`：17/17 rendered（samples 已更新）
- 玩家 regex 0、ref 0、notes 全 `[]`；各 pilot 報告：原文覆蓋 100%、玩家文字子串回查 0 失敗。
- report：`_WUPIN_PILOT_report.md`、`_NENGLIANGCHI_PILOT_report.md`、`_SPECIALTY_PILOT_report.md`。

## 1. 物品 pilot（6 頁 → 170 張物品卡）
- 頁：特異本質/D級武器(30)、魔幻本質/D級武器(43)、科技本質/D級系列武器/D級步槍系列(9)、防具/科技輕甲(15)、載具/D級機械類載具(23)、物品附魔與改造/物品改造(50)。
- schema 新增 `kind:"items"`（check / renderer / item index / samples 已支援）：item = `name, essence, price, category, size, level, stats[{k,v}], prerequisite, text, abilities[{name,text}], note`；`###` 子段→abilities；其他軸照原文 key 進 stats；item-card 帶錨點 `id="item-{sec}-{idx}"`。
- 驗收中發現並修正：pilot writer 原把 `描述` 放進 stats（107 筆）、`價格/分類/尺寸/簡介` 亦混入 → 已全數改回 `text / price / category / size / prerequisite`（現 stats 無上述 key；殘留「特性」欄等 true stats 保留）。`text` 空 46 筆＝原文該物品無描述。
- 總覽頁：`build/make_items_overview.py` → `reader/samples/items_overview.html`：三視圖切換（原文目錄（本質＞等級）／依等級／依類型）＋物品名搜尋＋本質篩選；點卡→該物品頁錨點。pilot 截圖：`work/UserEvalShots/items_overview_v1.png`（6 頁/170 件）。

## 2. 能量池 pilot（4 頁）
- 元氣：oncePrice D+1000；prose 4（介紹/元氣池/能量池強化/基礎用法）＋skills 9（自愈/附加/傳遞/賦予/放出/打消/爆發/補強/同調；皆有原文價 D+1000…B+4000）。
- 殺氣：oncePrice D+600；prose 1（殺氣規則）＋skills 4（收斂殺氣/不倒 C+1200；殺意/化戾爲氣 B+3600）——裸價孤行依原序歸屬、未推導。
- 查克拉概述：prose 5（對應原文 5 h2）＋summary；oncePrice null。
- 精神力C級技能：skills 11（C+1000），無 prose。
- 規則確認：能量池本體＝一頁介紹；用法另拆技能卡；**不擅自補價**（本 4 頁無 null-price skill）。殺氣原文「殺氣不是能量池」照留 prose（type 依名單為能量池）。

## 3. 專長 pilot（7 條）
- 特殊身份（建卡）levels 1,2,3,5——原文標 1~5 但明說不存在 4 級，未補造；洞察人心（一般/互動）1-3；鋼鐵意志（一般/心智）1-5；方向感（一般/生理）1；暗器大師（戰鬥）1-5；能量池強化（輪迴隊）1-3；穿透（超魔/一階）無級標→prose。
- **price 全 null、oncePrice null、essence null**；未加任何 XP/點數換算；原文自帶「價格」字句照原文保留（如暗器大師規則句）。
- category/subcategory 對應表：建卡專長／一般專長(互動系.心智系.生理系)／戰鬥專長／輪迴隊專長／超魔專長(一階/二階/三階)。超魔 18 條含無標題的 血之代償、血液超魔（一階）。

## 下一步（全量）
- 物品 103 頁：pilot 6 已完成；剩 97 頁 → 12 批（W1–W13 扣 pilot 檔；W13 併入前批不另開）。
- 能量池 61 頁：pilot 4 完成；剩 57 頁 → 6 批（E1–E6 扣 pilot 檔）。
- 專長 116 條：pilot 7 完成；剩 109 條 → SB1 29（建卡+互動+心智+生理）／SB2 17（超魔）／SB3 33（戰鬥）／SB4 30（輪迴隊）。
- 全量流程：writers → R2 獨立覆核 → R3 第三輪 → 整修對齊 → 整體檢查（全站 check / 索引 / samples / 物品總覽重建 / 線上驗證）。
