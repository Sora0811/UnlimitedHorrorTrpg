# GZ3／GZ3b 改造資料獨立覆核（R1b）

- 覆核範圍：`data/gaizao/` 18 檔（GZ3 10、GZ3b 8）與其 rendered samples；只讀原 blocks 與 writer 報告。
- 原文：`sys.path.insert(0,'build'); import rule_digest as R; R.parse_blocks('資源/改造/'+rel)` 逐檔抽取；不沿用 writer 的 self-check。
- 方法：自寫腳本（逐檔切段反查原文、block 覆蓋追蹤、結構／orphan、skills 邊界、players regex/ref/notes），另人工抽看高風險檔與 renderer 輸出。
- 結論：**18/18 PASS**（GZ3 10/10、GZ3b 8/8）。確認錯誤 **1 處／1 檔**（Overlord 漏段），已修；未修疑義見第四節。

## 一、批次通過數（修後）

| 批次 | 檔數 | 保真 | 覆蓋 | 結構 | 衛生 | check | render | 原文 blocks |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GZ3（假面騎士 10） | 10 | 10/10 PASS | 10/10 PASS | 10/10 PASS | 10/10 PASS | 10/10 | 10/10 | 2248 |
| GZ3b（契約者 5＋蟲族 3） | 8 | 8/8 PASS | 8/8 PASS | 8/8 PASS | 8/8 PASS | 8/8 | 8/8 | 468 |
| **合計** | **18** | **18/18** | **18/18** | **18/18** | **18/18** | **18/18** | **18/18** | **2716** |

- 內容量：GZ3 26 levels／52 features／150 skills／9 prose；GZ3b 43 levels／93 features／3 skills／9 prose；合計 69／145／153／18。
- 保真：全部玩家文字欄（summary、levels 各欄、traits、features、skills 各文字欄、prose、頂層）切段後皆可由原 blocks 回查；除允許的段內 CRLF 合併（137 段，見第五節）外，**0 非原文文字**、0 改字／改標點／摘要／補寫。
- 覆蓋：2716 blocks 全部有去處（全文子串或結構化為 label/price/attributes/pool/trees/special/traits/name）；7 個非規則列為例外：頁標題 6（Wizard p1「假面騎士Wizard‧改造」、引力操控 p1、漢堡哥 p1、瑪基 p1、貓叔 p1、契約者總綱 p1）、作者列 1（KUUGA p2「作者：探靈」）。無 token 片段湊數的 fallback、無隱藏漏段。
- 結構：必要欄齊全；features text 非空；trait→feature 與 feature→trait orphan 皆 0；rank mismatch 0；trait/feature 同名同級重複 0；skill 重名 0。原文「價格：」block 222 個＝rows＋skills 收錄價格 222 個，無漏無重；逐 skill 名稱→價格配對檢查 0 異常；逐 row 的 price/attributes/special/pool/trees/traits 回所屬原文區段檢查 0 異常。
- 衛生：玩家文字 regex（`§|獨立pN|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄`）0 命中；`ref` 0；`notes=[]` 18/18；id/name/type/source 與名單一致。

## 二、確認錯誤（已修，1 處／1 檔）

1. **`gaizao_Overlord改造` levels row 漏原文 block 15 的「描述：」正文。**
   - 證據：原文 p15「描述：海姆冥界森林的主人，從殘酷的試練之中存活下來的霸主，擁有自如操控海姆冥界森林的能力。」；JSON `levels[0].rows[0].text` 原為 `null`，全檔任何欄位均無此句。writer 的 `pg.mark(1,15)` 把這 block 標成已用，故其 coverage assertion 未抓到。
   - 修正：`rows[0].text` 設為「海姆冥界森林的主人，從殘酷的試練之中存活下來的霸主，擁有自如操控海姆冥界森林的能力。」（去「描述：」前綴，原文照錄）。已重跑 check／render，sample 已更新。
   - 備註：`_GAIZAO_GZ3_build.py` 不在本次允許修改範圍，未動；若日後重跑 writer build，此行會被還原，需同步修 build。

修後重驗：check 18/18 PASS、render 18/18；自寫腳本玩家文字非原文 = 0、覆蓋未對上 = 0（7 個已列例外除外）、orphan = 0、rank mismatch = 0、regex = 0、ref = 0、notes=[]。

## 三、人工抽看（高風險檔）

- **Wizard**（857 blocks）：D/C/B/A 四級、8 features、15 個 skills section 共 69 條、4 prose；原文 73 個價格 block＝4 row price＋69 skill price，全數收錄；逐條配對名稱／價格無誤。4 個無「描述／效果」標籤的裝備（Wizarswordgun 兩形態、Axcalibur、WizarDragon）全文留在 text，未強拆；各 effect 未吃進下一技能標題。原文章節與價格層級不一致 2 處（Chichinpuipui S+8000 在 A級元素戒指區、Plasma Dragon Shining B+2000 在 A級技能樹區）照原文位置，`skill.level` 依各自價格取 S／B，已列第四節。
- **KUUGA**（393 blocks）：D/C/B/A/S 五級、8 features、31 skills（五個技能樹 section 6/10/8/4/3）、2 prose；D 列 pool「封印能量」其餘未自行沿用；B/A 的「前提：」進 row.prerequisite 並於 prose「等級前提」重列（renderer 不顯示 row.prerequisite）。「能源用法：封印／攻擊」等 effect 的互相引用皆為原文句子，非誤吃下一技能。
- **Geiz**（311 blocks）：一次性、1 feature、21 skills（12 裝備＋9 技能樹）、1 prose（裝甲駕馭表）；22 個價格 block 全收；「時間嚴斧（斧形態）」一條 effect 內含弓形態解鎖子段（照原文），未另造重複 skill；無技能標題被吞。
- **Decade**（90 blocks）：一次性、3 features、4 skills；summary 307 字；「變身」feature 內含神賜武裝子塊（本質／分類／描述／盔甲屬性）全文保留；4 個價格 block 全收。
- **EVOL**（133 blocks）：10 個 row（危險等級一–十，level key D/D/C/C/B/B/A/A/S/S）、17 features、0 skills、1 prose；10 個價格 block 對 10 rows；第 1 row 的「D級：危險等級：一」與其餘「危險等級：二…十」label 照原文。
- **Overlord 改造**（68 blocks）：原文標「A級」但特殊列明「一次性改造」；JSON 用 level key「一次性」、label「A級」、oncePrice A+4000；4 features、4 skills；最後一 skill 前的「選開：」已併入該 skill text；本次修正 p15 row.text。
- **契約者（總綱）**（8 blocks）：無 levels/features/skills，summary 220 字（p3–4）＋4 prose（p5–8，契約者／代價／無夢者／契約者能力）；oncePrice null；8 段全覆蓋（p1 頁標題除外）。
- **基礎基因**（273 blocks）：29 rows、58 features、1 prose；29 個價格 block 對 29 rows；裸價「500」兩條（迅足強化 狂野衝刺、腐蝕毒性唾液強化 血清）照錄並以條目名為 level（目錄式）；p19 的分隔線「====」已去裝飾取「迅足」；螳螂刀描述段內嵌「特性：…」已解析且 row.text 保留原文；加值類型改變／更改等無獨立詳述者以該條屬性行作 feature text（不造字）。龍翼 p142（屬性段內換行）合併為單空格；龍翼 description 由 feature「飛行」承載、row.text 只列先決條件／部位，均為原文。
- **雷獸**（33 blocks）：3 rows、7 features；row label「甲殼強化 撼雷裝甲」照原文；3 個價格 block 對 3 rows；summary p3。
- **蟲王**（62 blocks）：5 rows、17 features；「皇帝/女皇」「腦蟲」special 含一次性改造但無單一一次性價格，oncePrice 保持 null、special 原句保留；5 個價格 block 對 5 rows。
- 其他（引力操控、漢堡哥、瑪基、貓叔、Cronus、Grease、kaixa、Rogue）：規格齊、無漏段；引力操控 p20「重力操控：」僅前綴無內容，去前綴後空段略過（非規則內容）；貓叔 p13「注：變成動物後的你喪失基因鎖。」為 trait「失去基因鎖」唯一說明，已置於該 feature 並從「身體轉換」正文分流。

## 四、疑義／取捨（未改）

1. **essence 來源不一致（灰色）**：Cronus、Decade、Grease、kaixa、Rogue 原文無「本質：」行，JSON 依目錄填「特異本質」；GZ3b 的引力操控、漢堡哥、瑪基、貓叔同為無本質行則填 null。屬 metadata 推定非玩家規則文字，且全庫作法不一（R2a 已列同類 Q1），未改。
2. **EVOL 等級 key 重複**：10 列危險等級一–十只用 D/C/B/A/S 五種 key（每 key 兩列），label 保留「危險等級：N」；為原文 10 個獨立價格列的最小表示，未改。
3. **Overlord 一次性／A級**：原文「A級」與特殊「一次性改造」並存，JSON level key「一次性」、label「A級」；照 pilot 一次性體例，未改。
4. **Wizard 原文章節與價格層級不一致**：Chichinpuipui（S+8000）在 A級元素戒指、Plasma Dragon Shining（B+2000）在 A級技能樹；JSON 不搬移、level 依價格。消費者閱讀時 section 名與 skill.level 可能不同調，屬原文問題，未改。
5. **KUUGA 等級前提重複呈現**：B/A row.prerequisite 與 prose「等級前提」各一份；renderer 不顯示 row.prerequisite，故 prose 為實際可讀副本，未改。
6. **目錄式改造的表示**：基礎基因／雷獸／蟲王以「每條改造一列」的 levels rows 呈現（level=條目名，非 D–S）；row.text 前置「先決條件／部位」原標籤、屬性行作 attributes、無屬性者 attributes 留字串「無」；裸價 500 的兩列 level 為條目名而非 null（非 skills）。蟲王兩個條目含「一次性改造」但整頁多條、oncePrice null。均為與 writer 報告一致的呈現取捨。
7. **attributes「無」保留字串（11 列）**：Cronus、Decade、EVOL 五／七、kaixa、Wizard 四級、貓叔、基礎基因鐮刀爪。REVIEW_BRIEF §3 有「無→null」字樣，但全站既有 83 列同型式（R2b 亦接受），本次未單獨改動以免跨批不一致；若要統一，屬全庫清理。
8. **EVOL／KUUGA prose 保留原文「特殊：」段**：EVOL prose 第 2 段以「特殊：」開頭（同 section 第 1 段的「特殊：」已去），KUUGA prose「封印能量」第 5 段亦保留「特殊：」；prose 規格為原文全文，保留標籤可讀，未改。
9. **名稱異體／群組標題**：瑪基 trait「零距離引爆」vs 詳述「零距離內爆」、基礎基因刃狀尾骨「揮擺防禦」vs「揮擺防 御」、鞭狀尾骨 traits 取第 179 段（去重的子集）；均以 trait 名為 feature 名、正文去詳述前綴，規則內容未失。
10. **作者／頁標題未入 JSON**：KUUGA「作者：探靈」、6 個頁標題不入玩家欄位（name 依名單）；非規則文字，已列例外。

## 五、方法與收尾

- 保真腳本逐值切段，先比原始 block，再比允許的段內 CRLF→單空格；137 段僅此差異（Cronus 7、Decade 7、Geiz 34、Grease 10、kaixa 10、KUUGA 2、Rogue 10、Wizard 55、基礎基因 2），無字元／標點增刪。
- 覆蓋追蹤逐 block 嘗試全文→去欄位前綴→特性清單拆解→rank 括號剝除，列出未解者；修前唯一真漏段為 Overlord p15（已修），其餘 7 列為頁標題／作者。
- 未改其他批次、未改 scripts、未跑索引／站點腳本；只寫本批 18 份 JSON（實際改 1 檔）、重 render 的 18 份 samples 與本報告；臨時腳本已清除。
- **RESULT: ok（18/18 PASS；確認錯誤 1 已修；未修疑義 10 項列第四節）**
