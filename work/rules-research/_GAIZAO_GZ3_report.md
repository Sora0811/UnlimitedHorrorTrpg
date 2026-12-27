# GAIZAO GZ3 報告｜假面騎士批次（10 檔）

## 一、範圍與產出

- 批次：GZ3（10 檔）— Cronus、Decade、EVOL、Geiz、Grease、kaixa、KUUGA、Rogue、Wizard、Overlord改造。
- 建檔腳本：`work/rules-research/_GAIZAO_GZ3_build.py`（只寫本批 10 份 JSON）。
- 輸出：`data/gaizao/gaizao_<id>.json` 10 份；依指示逐檔 render 至 `reader/samples/<id>.html` 10 份。
- 來源權威：`rule_digest.parse_blocks('資源/改造/特異本質改造/假面騎士/<rel>')`；md-v2 只作互證，未取用其文字。
- 無 REG；全部省略 `ref`；`notes` 均為 `[]`。未改其他批次檔、未改腳本、未跑索引／站點腳本。

## 二、原文覆蓋表

| id | 原文 blocks | 已覆蓋 | levels rows | traits ↔ features（同名同級） | skills | prose | summary 字 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 假面騎士Cronus | 213 | 213 | 1 | 3 ↔ 3 | 15 | 1 | 148 |
| 假面騎士Decade | 90 | 90 | 1 | 3 ↔ 3 | 4 | 0 | 307 |
| 假面騎士EVOL | 133 | 133 | 10 | 17 ↔ 17 | 0 | 1 | 120 |
| 假面騎士Geiz | 311 | 311 | 1 | 1 ↔ 1 | 21 | 1 | 119 |
| 假面騎士Grease | 53 | 53 | 1 | 3 ↔ 3 | 2 | 0 | 72 |
| 假面騎士kaixa | 53 | 53 | 1 | 2 ↔ 2 | 2 | 0 | 203 |
| 假面騎士KUUGA | 393 | 393 | 5 | 8 ↔ 8 | 31 | 2 | 228 |
| 假面騎士Rogue | 77 | 77 | 1 | 3 ↔ 3 | 2 | 0 | 61 |
| 假面騎士Wizard | 857 | 857 | 4 | 8 ↔ 8 | 69 | 4 | 38 |
| Overlord改造 | 68 | 68 | 1 | 4 ↔ 4 | 4 | 0 | 381 |
| **合計** | **2248** | **2248** | **26** | **52 ↔ 52** | **150** | **9** | — |

- 未覆蓋段：**0**（全部 2248 個 blocks 均有去處：標題／本質／前提／價格／屬性／能量池／技能樹／特性／特殊列，進而由 summary、levels、features、skills、prose 承載）。
- 玩家文字逐段切查：共 **1158 個非空文字塊**（以 `\n\n` 切段），全部可在原文 blocks 中找到，**0 非原文文字**。
- 抽取方式：`parse_blocks` → 只去欄位前綴（如「描述：」「特性名：」「效果：」「價格：」「前提：」）；特徵／技能多段以 `\n\n` 串接。段內 CRLF 合併為一個空格（僅排版），未改字、未摘要。原文異體字、錯字、標點、全半形空格均照錄。

## 三、逐檔取捨與疑點

- **Cronus**：原文無獨立「本質」列，依本頁所屬類別用「特異本質」。一次性 A+8000；3 特性和 3 個 feature（變身／BugvisorⅡ／Pause）。技能樹有 7 個標價條目；能量道具系列另有 8 個標價條目，拆成第二個 skills section；該系列前言（描述＋特殊）入 prose。武器子模式、聖劍／聖盾等無獨立價格，依原文收在對應 skill／feature 內。
- **Decade**：同為無「本質」列（用「特異本質」）。一次性 B+4000；3 traits／3 features；4 個技能樹標價條目。變身手槍／劍為變身／騎士武裝之附屬武裝，未另造 skills。
- **EVOL**：危險等級 1–10 共 10 個 level rows；價格前綴 D/C/B/A/S 為 level key，label 保留原文級名（第二階起原文只寫「危險等級：二」等，未自行補 D級／C級字樣）。特性共 17 個；沒有技能，改把「改造物品購買／等級換算」兩條全域規則放 prose。
- **Geiz**：一次性 B+2000；1 trait「騎士武裝」。21 個 skills：專屬裝備 12、技能樹 9。原文段 50「裝甲駕馭表：你同時只能使用一個裝甲駕馭表」是夾在裝備條目之間的獨立註記，放 prose。時間嚴斧弓形態的解鎖、各表頭的研發條件等原文未立獨立「價格：」條目，保留在該 skill 的 text／effect 內。
- **Grease**：一次性 B+2000；3 traits／3 features。skills 清單名為「B級專屬變身形態購買權」，含 Cross-Z（B+2000）與 Let's Break！（B+2000）。
- **kaixa**：一次性 A+8000。原特性行在「Orphnoch印記（負特性）」與「kaixa變身（九特性）」之間是換行、無逗號；依原文層級拆為 2 個 traits／features（未改名稱字樣，只去欄位排版空白）。專屬物品 2 件入 skills。
- **KUUGA**：D/C/B/A/S 五個 level rows；只有 D 列明載能量池「封印能量」，其餘未自行沿用。B、A 列的「前提：…」是原文行：除保留於 row 的額外 `prerequisite` 欄外，亦收成 prose「等級前提」以確保玩家閱讀版（renderer 不顯示 row 的 prerequisite）。封印能量全域規則另入 prose。五級技能樹共 31 個 skills，含各式升階／研發段。
- **Rogue**：一次性 A+8000；3 traits／3 features（好戰／變身／星雲煙霧步槍）；技能樹 2 個 skills。技能樹原文拼作「Rougue」，保留於 row.trees；skills section 名依原文標題「假面騎士Rogue技能樹」。
- **Wizard**：原文首行「假面騎士Wizard·改造」、第二行「本質：特異本質」、第三行無「描述：」前綴的導言；依名單用 name「假面騎士Wizard」，導言作 summary。D/C/B/A 四級、8 traits／features。裝備、戒指、技能樹按原文 15 個分類各成 skills section，共 69 個標價 items；四段裝備／戒指／技能樹前言入 prose。原文把 S+8000 的「Chichinpuipui」放在「A級元素戒指」區，把 B+2000 的「Plasma Dragon Shining」放在「A級技能樹」區：JSON 照原文位置，skill.level 依各自價格取 S／B，未自行搬移。4 個沒有「描述：／效果：」標籤的裝備條目（Wizarswordgun 兩形態、Axcalibur、WizarDragon）整段保留在 text，不強拆 effect。
- **Overlord改造**：原文頁有「A級」一行，但特殊列明「一次性改造」；依 brief 一次性體例用 level key「一次性」、label 保留原文「A級」、oncePrice A+4000，另有 1 個 row。4 traits／features；原「自由屬性分配」沒有獨立特性詳述段，依 pilot 不死人體例以屬性列文字作其 feature text。最後一個 skill「黃金果實的力量：起源之男／起源之女」前有「選開：」一行，已併入該 skill 的 text（未獨立成 prose）。inves 資料等子表全收在「智慧果實的力量：極鑰匙」的 effect。

## 四、md-v2 互證

- 逐檔把原文 blocks（允許 md-v2 去掉「欄位標籤：」並把標籤改成 heading 後）與 md-v2 全文化空白正規化比對：**未見正文截短／漏段／異文**；差異主要是 md-v2 的標題層級與欄位標籤編排。md-v2 中未逐字保留的少數標題行如下：
  - Cronus：技能樹標題行「假面騎士Cronus技能樹：」；另多數「欄位名：」被改為 heading。
  - Decade：技能樹標題行「假面騎士Decade技能樹：」。
  - EVOL：正文全在；等級／特性的 heading 形式調整。
  - Geiz：技能樹標題行、部分武器能力標題層級調整。
  - Grease：技能樹標題行與「你的盔甲獲得以下額外特性：」一行。
  - kaixa：正文全在；欄位標籤改 heading。
  - KUUGA：五個「D/C/B/A/S級假面騎士KUUGA技能樹：」標題行。
  - Rogue：技能樹標題行「假面騎士Rogue技能樹:」。
  - Wizard：多個裝備／戒指分類標題及「可選能力：」等標題行。
  - Overlord改造：技能樹標題行與「inves屬性：」標題行。
- 以上缺失僅屬標籤／標題編排；本批 JSON 仍以原文 blocks 全部逐段保留（見覆蓋表）。

## 五、最重要的疑點（供覆核優先看）

1. **原文缺「本質」列**：Cronus、Decade、Grease、kaixa、Rogue 五頁沒有「本質：」行，本批依目錄「特異本質改造」填 `essence: 特異本質`；屬最小推定，已在此披露。
2. **等級 key 的邊界**：Overlord 原文有「A級」但明言一次性，本批用「一次性／label A級」；EVOL 兩階共用同一 D/C/B/A/S key（labels 保留危險等級）。請覆核是否接受此表示。
3. **Wizard 原文章節與價格層級不一致**：Chichinpuipui（S+8000）位於 A級元素戒指、Plasma Dragon Shining（B+2000）位於 A級技能樹；本批照原文位置、skill.level 依價格（S／B），不自行搬移。
4. **KUUGA 等級前提**：原文 B／A 級有「前提：」列，JSON 的 row 多放了 `prerequisite` 欄位並在 prose「等級前提」重列保讀；renderer 本身不顯示 row.prerequisite。
5. **技能／裝備拆分**：Wizard 4 個無「描述：／效果：」label 的裝備全文在 text；Cronus 聖劍／聖盾、Geiz 變形解鎖等無獨立價格的子段均保留在母 skill／feature 的 text／effect 內，未另造重複 skills。

## 六、驗證紀錄

- 建檔腳本：10 檔全部 built；原文覆蓋 assertions 全過；traits↔features 同名同級 52／52、orphan 0、rank 全部一致；玩家 regex（§／獨立 pN／待裁定／原文疑誤／原文無此欄／自檢／段號／節錄／REG）0 命中。
- `python build/check_resource_json.py`：**PASS 10／10**，bad 0。
- `python build/render_resource.py`：**rendered 10／10**，輸出 10 個 `reader/samples/gaizao_*.html`。
- 逐段原文比對：1158 個非空輸出文字塊，非原文文字 0；未覆蓋 blocks 0（2248／2248）。
