# 物品／能量池／專長 R2 獨立覆核共同指示

根目錄 `D:\Codex\UHTRPG rulebook`。你是**獨立覆核者**（不是建檔者；writer 報告只參考）。用**自己的腳本**對原文 blocks 全量重驗，再抽看高風險檔；只修確認錯誤（最小）；疑義列報告不改。

## 共通
- 讀該類共同 brief：`_WUPIN_COMMON_BRIEF.md`／`_NENGLIANGCHI_COMMON_BRIEF.md`／`_SPECIALTY_COMMON_BRIEF.md`；批次名單對應檔；各批報告。
- 原文權威：`sys.path.insert(0,'build'); import rule_digest as R; R.parse_blocks('資源/<類>/'+rel)`＋`R.parse_strays`。
- 玩家文字保真：切段去欄位前綴後是否為原文子串（只允許段內 CRLF→單空格；結構性 title/name/kind 等可例外，列明）。原文覆蓋：每個 block/stray 有去處（列未覆蓋段與理由）。
- 結構：`python build/check_resource_json.py <files>` PASS、`render_resource.py` rendered；玩家 regex `§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄` 0；`ref` 0；notes `[]`。
- 修正後重跑 check/render 與你自己的 audit。報告：`work/rules-research/_<X>_REVIEW.md`（≤200 行）：每份 PASS/FAIL 計數、問題（已修/未修＋證據）、遺留疑點。最終訊息短：RESULT＋檔數/問題數。
- 範圍：只改你負責批次的 `data/<類>/*.json`、重 render 的 samples、報告、臨時腳本（收尾清掉）；不改 scripts/其他批次、不跑索引/站點腳本。

## 物品（wupin_）覆核重點
- 1 頁 1 JSON（id 名單）；`type:"物品"`；`sections` 的 `kind:"items"` item 欄位：`name, essence, price, category, size, level, stats[{k,v}], prerequisite, text, abilities[{name,text}], note`。
- **stats 不得含核心欄位**（描述/價格/分類/尺寸/簡介/介紹/前提→應分別在 text/price/category/size/text/text/prerequisite）；stats 的 k/v 必須是原文欄位名/值（不改名、不臆造）。
- **原文條目數**：items 數應等於原文可辨識條目（md-v2 常漏 ##；以原文為準，作者補的漏條目要驗證存在）；表格頁逐列；abilities＝原文 `###` 子段。
- 價格/等級：price 照原文（無價→null，不可推導；level 只從原文價前綴/原文明示等級取）。

## 能量池（nengliangchi_）覆核重點
- 本體頁＝一頁介紹（prose 規則原文）＋可買用法→skills；概述頁 prose-only（除非原文明示可買用法）；清單頁 skills 照技藝（meta 對原文、不誤吃下一技能標題）。
- **不擅自補價格**：任何非 null 的 price/oncePrice 必須能在原文找到對應價（該用法或共用句）；原文無價→null（不可依等級、同級行情、他處價格推導）。多級並列 oncePrice 照原文。
- level 只依原文明示（等級/價前綴）。
- skills 名稱/price/text/effect 邊界正確（增幅行留在該用法 effect；純文字頁切分合理）。

## 專長（specialty_）覆核重點
- **一頁一專長**；category 五類（建卡專長／一般專長〔subcategory 生理系・心智系・互動系〕／戰鬥專長／輪迴隊專長／超魔專長〔subcategory 一階・二階・三階〕）。
- **等級依原文實際標註的「N 級」，不是括弧數字**（沒標的級不許造；每條 levels 值比對原文 `### N 級`）；無級標註者用 prose（不造 levels）。
- **所有 price/oncePrice 必須 null**；不得新增 XP/點數換算文字（原文自有句可留原文文字，但不能變成 price 或新增）。
- **條目不可漏/多**：以原文 blocks 為準（有些條目不是 ## heading：如戰鬥系 劍擊/中華劍術/精通虛招/狙擊大師/重甲大師、超魔 強效/龍語吟唱/…/血之代償/血液超魔 等）。抽驗原文全部條目皆有一檔（可列 missing 清單）。
- essence null、notes []、ref 0。
