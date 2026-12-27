# R2 獨立覆核｜改造 pilot A：不死人、克圖格亞

- 日期：2026-12-27
- 覆核對象：`data/gaizao/gaizao_不死人.json`、`data/gaizao/gaizao_克圖格亞.json`
- 原文：`Resource/資源/改造/特異本質改造/{不死人,克圖格亞}/index.html`，以 `sys.path.insert(0,'build'); import rule_digest as R; R.parse_blocks(...)` 重抽，**不使用建檔報告的計數作為依據**。
- 方法：重抽 blocks（9／47 段）與 strays（0／0 段）；獨立抽出 JSON 的指定玩家文字，按 `\n\n` 切段後逐段作**精確子字串**比對；另逐段列出覆蓋去向、檢查結構、trait↔feature、regex，並實際執行官方 check 與 render。

## 總結

- 兩份 JSON：**0 確認實錯，0 改動**。
- 1 項覆蓋上的待裁定例外（Q1：不死人 p5 `屬性：無`）；1 項建檔報告的措辭不一致（R1：稱「未對應 0 段」，但同報告另列 1 個已明示例外）。兩者均非新增規則或錯字，未改 JSON。
- 扣除 Q1 所述例外，原文保真、結構、判斷取捨、玩家向衛生、執行驗證均通過。

| 覆核項 | 結果 | 實測摘要 |
|---|---|---|
| 1 原文保真 | **PASS** | 指定欄位共 13／71 個非空欄位、14／78 個 `\n\n` 段，全部是原文 blocks 的精確子字串；無非原文改寫。 |
| 2 原文覆蓋 | **PASS（帶 Q1 明示例外）** | 克圖格亞 47/47 全入欄；不死人嚴格字面 8/9，p5 `屬性：無` 未入欄（Q1，已報告待裁定）。無隱藏漏段、無串級。 |
| 3 結構／一致性 | **PASS** | levels 必填齊全；trait↔feature 同名同級同 rank、無 orphan、無重複；一次性價格一致；essence/prerequisite/summary 正確。 |
| 4 判斷取捨 | **PASS（Q1 待裁定）** | 各項詳見 §4；原文字面可取，沒有需要直接更正的取捨。 |
| 5 玩家向衛生 | **PASS** | regex 全字串（不限玩家欄）0 命中；`notes=[]`，無內部備註。 |
| 6 可執行驗證 | **PASS** | check：`files 2 bad 0`，exit 0；render：兩檔成功，exit 0；trait text 掛接 2/2、10/10；無「其他特性」。 |
| 7 修正 | **無需修正** | 未確認到需改的 JSON 錯誤；依「有疑義不改」保留 Q1。 |
| 8 覆核報告 | **完成** | 本檔。 |

## 1. 原文保真

- 依清單抽欄：`summary`、levels 的 `text/special/attributes/price/pool/trees`、`traits.name/rank`、`features.name/text/rank`、skills 的 `text/effect/note`、`prose.text`。額外把 `features.level` 一併檢查。
- 不死人：13 個非空欄位 → 14 段；克圖格亞：71 個非空欄位 → 78 段。**逐段都能在原文 blocks 內精確命中；0 段只在正規化空白後才命中，0 段非同原文。**
- 多段合併處亦逐段核對，不是整段模糊比對：
  - 不死人「不死人的詛咒」：第 1 段對 p8（去「不死人的詛咒：」），第 2 段對 p9。
  - 克圖格亞 D 級 `text`：p3 級首引文 + p9 咒文 + p10 續述三段；C 級 `text`：p15 引文 + p20、p21 兩段。其餘 B/A/S 同樣按各自 p 段落精確命中。
- 具體字元／標點／空格（例如 `風度 +2 ，感知 +2`、不死人 special 的 `， 由於`、`3個特性`）皆原樣；沒有把 `\r\n` 正規化掉或改字。
- 註：`rank="無"` 是「特性行沒有括號標記」的結構預設，不是原文以括號寫了「無」；此與既有資料慣例一致，trait 與 feature 兩欄一致。`sections[].title`（如「主體等級」「特性詳述」）是 schema 的 UI 分區標題，不在本清單的引文保真欄位內，非新增規則文字。

## 2. 原文覆蓋

### 2.1 不死人（9 段）

| 原文 | 去向 |
|---|---|
| p1 `不死人` | `name` |
| p2 `本質：特異本質` | `essence` |
| p3 `屬性：11點屬性，自由分配，最高不得超過 4 點` | `levels[0].attributes`；同名 feature `自由屬性分配.text` |
| p4 `價格： B+2000` | `oncePrice`、`levels[0].price`（值 `B+2000`） |
| p5 `屬性：無` | **未入任何欄位；Q1** |
| p6 `特性：自由屬性分配，不死人的詛咒（三特性）` | `traits[0..1]`（無標記者 rank 預設 `無`） |
| p7 `特殊：一次性改造…` | `levels[0].special`（同時是 label 的原文來源） |
| p8 `不死人的詛咒：…` | feature「不死人的詛咒」text 第 1 段（去特性名前綴） |
| p9 `你不再視爲活着…` | 同 feature text 第 2 段 |

- **嚴格字面：8/9**。p5 未被單獨保存；不是隱藏漏收，建檔報告有明列，但未解決。
- p5 的判定見 Q1：與 p3 語義衝突、schema 的 `attributes` 僅容單一值；不應自行拼成「11點…／無」或塞進 special/prose。
- 無 stray 文字。無漏段、無級別問題（此檔無多級）。

### 2.2 克圖格亞（47 段）

| 級 | 級首／價格／屬性／池／技能樹／特性／特殊 | 描述 | 特性詳述 |
|---|---|---|---|
| D | p3／p4／p5／p6 `魔力`／無樹行（special 言明）／p7／p8 | p9–p10 | p11–p14（4 條） |
| C | p15／p16／p17／無池行／無樹行（special 言明）／p18／p19 | p20–p21 | p22 |
| B | p23／p24／p25／無池行／p27 `技能樹：無`／p26／p28 | p29 | p30 |
| A | p31／p32／p33／無池行／無樹行（special 言明）／p34／p35 | p36 | p37 |
| S | p38／p39／p40／無池行／p42 `技能樹：無`／p41／p43 | p44 | p45–p47（3 條） |

- **47/47**：每級級首、價格、屬性、能量池、技能樹、特性、特殊、描述與特性詳述全數有去向；各級引文在該級 `row.text` 第一段，無漏段、無串級。
- D 級 p6 是全文唯一的能量池行；C/B/A/S 原文各級確實沒有 `能量池：` 行，因此 `pool=null` 是逐級字面正確，不是漏抄。
- B、S 的 `技能樹：無` 以 `trees=[]` 表示無技能樹；D/C/A 雖無技能樹行，special 明言「沒有技能樹」，亦為 `[]`。無 skills section，符合原文。
- 級首引文（p3/p15/p23/p31/p38）與「描述：」正文分段落入該級 `text`；`label` 只存級別。無 stray 文字。

## 3. 結構與一致性

- 兩檔 levels row 皆具 `level,label,price,pool,trees,traits,text`，另均有 `attributes`（schema 允許的附加欄）；features item 皆具 `name,level,rank,text`。sections 皆為 `levels` → `features`。
- traits 與 features 的 **(level, name, rank) 多重集合完全相等**：不死人 2↔2、克圖格亞 10↔10；無 trait orphan、無 feature orphan、無重名、無 rank mismatch。
- 不死人 `oncePrice == levels[0].price == "B+2000"`；克圖格亞 `oncePrice=null`，五級各自有價，無一次性總價可填。
- `essence="特異本質"`、`prerequisite=null`（原文無「前提：」行）、`summary=""`（兩頁都沒有頁首級總描述；克圖格亞的引文屬各級）均合理。
- 所有 `special` 都是原文 `特殊：` 行的正文，不是內部摘要；克圖格亞五級同句，逐級對應原文 p8/p19/p28/p35/p43。
- 已以 HTML 解析確認渲染頁的 `.tb[data-trait][data-level]` 有文字：不死人 2/2、克圖格亞 10/10 的 `tb-text` 與對應 feature.text 相符，全部 trait 都有文字。頁面沒有 `其他特性`／`extra-features`；renderer 會把有 trait 對應的 feature 直接掛回各級，不另開獨立 features section，因此無孤兒區塊。

## 4. 判斷取捨

| 判斷 | 覆核 |
|---|---|
| 不死人 `attributes` 取 p3、忽略 p5 | **合理但保留 Q1**。p3 是具體的可操作規則，p5 是衝突的空白宣告；schema 只有單一 `attributes`，不應拼接或改語義。這是覆蓋例外而非已證錯字。 |
| 不死人 feature「自由屬性分配」的 text 取屬性行、rank `無` | **合理**。原文特性行只有名稱，p3 是唯一可用的原文說明；以同一原文句充 text 不捏造規則。既有 `doujutsu_黑與白之瞳` 有同型做法。rank 無括號標記→`無` 是結構預設。 |
| 不死人 label `一次性改造` | **合理**。原文無獨立等級 heading；`一次性改造` 是 p7 原文片段。level `一次性`、price `B+2000`、特殊句中的 `3個特性` 均照原文。 |
| 不死人 oncePrice=price=`B+2000` | **正確**。二者皆隨原型 p4 的價格，且無第二個價格。 |
| 不死人 summary 空字串 | **正確**。p1–p9 無頁首總描述；唯一敘事段是特性「不死人的詛咒」，已在 feature，不應重複塞 summary。 |
| 克圖格亞 D `pool=魔力`；C/B/A/S `null` | **正確（字面）**。逐級核原文只有 D p6 有能量池行；其餘各級無該欄。是否在玩法上由 D 延續，原文無明文，不應自行補。 |
| 克圖格亞 label `D 級` 等含空格 | **正確**。`parse_blocks` 的級首／label 對應字串即為 `D 級`、`C 級`、`B 級`、`A 級`、`S 級`；JSON 未增減空格。 |
| 克圖格亞 D 咒文保留 `\r\n` | **與權威 blocks 一致**。p9 原文確含兩個 `\r\n`（在 `nafh ` 後、`Ia ！ ` 後兩處），JSON 原樣保留。renderer 的 `paras()` 會按換行拆 `<p>`，故頁面視覺上咒文成多段；屬既有呈現行為，非資料漏字。未改。 |
| 克圖格亞 S 三個 traits rank `無` | **正確**。p41 的三個名稱後均無括號標記，不能自行補成「三特性」；依同一慣例填 `無`，並與 features 一致。 |
| 克圖格亞 summary 空、oncePrice null、prerequisite null | **正確**。原文無頁首總描述、只有 D–S 分級價、無「前提：」行；D 級引文放 row.text，不冒充 summary。 |
| 克圖格亞各級 special、attributes、label 與報價 | **全部原文對應**；五級 special 逐字相同但分別對應各級原文，attributes 空格／加號照原文，無錯配。 |

## 5. 玩家向衛生

- 以 regex `§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄` 搜尋兩檔的**全部字串值**：**0 命中**。
- `notes=[]`；未見內部備註、段號、待裁定字樣。玩家欄位只有原文句、結構欄位與正向的 rank／標籤。

## 6. 可執行驗證

實際執行（均 exit 0）：

```text
python build/check_resource_json.py data/gaizao/gaizao_不死人.json data/gaizao/gaizao_克圖格亞.json
PASS data/gaizao/gaizao_不死人.json {'name': '不死人', 'levels': 1, 'features': 2, 'skills': 0, 'attachments': 0, 'matrix': 0, 'prose': 0, 'children': 0, 'options': 0}
PASS data/gaizao/gaizao_克圖格亞.json {'name': '克圖格亞', 'levels': 5, 'features': 10, 'skills': 0, 'attachments': 0, 'matrix': 0, 'prose': 0, 'children': 0, 'options': 0}
files 2 bad 0

python build/render_resource.py data/gaizao/gaizao_不死人.json data/gaizao/gaizao_克圖格亞.json
rendered .../reader/samples/gaizao_不死人.html 23144 chars
rendered .../reader/samples/gaizao_克圖格亞.html 30240 chars
```

- 依指定執行 render，重生成上述兩份 `reader/samples` HTML；未跑索引／站點腳本，未改其他源碼或 JSON。
- 渲染後 HTML 實測：不死人 2 個 trait 掛接、克圖格亞 10 個；`tb-text` 對應全部命中；無「其他特性」、無 `extra-features`。

## 7. 問題清單與處置

### Q1（覆蓋例外，待裁定；未改）— 不死人 p5 `屬性：無`

- 原文證據：p3 = `屬性：11點屬性，自由分配，最高不得超過 4 點`；p5 = `屬性：無`。
- JSON 現狀：`levels[0].attributes` 只存 p3；全檔無任何欄位保存 p5 這一段。嚴格「每段入欄」為 **8/9**。
- 為何不逕改：`attributes` 是單一字串欄；把 p5 拼入會造出「11點…無」的矛盾，將它放進 special/text/prose 也會錯置欄位語義。p3 與 p5 何者為最終規則需維護端裁定。
- 判定：**不是無意識漏收，是已標示的待裁定例外**；依「有疑義不改」保留現狀。

### R1（建檔報告措辭，非 JSON；未改）—「未對應 0 段」與例外並存

- 報告 §一寫「不死人 9 段、克圖格亞 47 段；**未對應 0 段**（…；不死人第二行『屬性：無』為已說明之例外）」，但 §二表列 p5「未入欄」，§三亦明列為例外；同報告自檢輸出亦記 `documented exceptions=1`。
- 建議報告口徑改為「不死人 8/9 入欄，p5 為已明示例外；克圖格亞 47/47」。這不影響 JSON；本次覆核不改建檔報告。

### 已修／未修

- **已修：0 項**（未發現可直接證明的 JSON 錯字、錯配、漏字、rank／level 不一致或 schema 錯）。
- **未修：Q1**（需裁定），以及 R1 的報告文字（非 JSON，且不在本次可改檔範圍）。

### 遺留疑點（非目前已證缺陷）

- 克圖格亞 C/B/A/S 是否應「沿用」D 的魔力池：原文各級均未寫，現填 `null` 是字面忠實；若玩法上要求延續，屬規則裁定，不是此次可從原文直接修正的錯誤。
- D 級咒文的 `\r\n` 在頁面會被 renderer 拆成多個 `<p>`；JSON 保存的是權威 block 原樣。若維護端要求視覺上合併，應改呈現慣例，而不是改這兩個 JSON 的原文資料。

## 8. 結論

**RESULT: ok** — 兩份 JSON 未發現確認錯誤，無 JSON 修改；僅遺留 Q1 覆蓋例外（不死人 p5 `屬性：無`）及建檔報告的口徑不一致，均已列明，待維護端裁定。
