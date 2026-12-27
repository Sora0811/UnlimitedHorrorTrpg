# DOUJUTSU D1 精修報告｜10 份瞳術

- 精修名單：六道輪迴眼、十字眼、塑命瞳、妖精眼、審判眼、幻視瞳、殲滅眼、洞察之眼、火眼金睛、煉魂瞳。
- 對象：`data/doujutsu/doujutsu_<名>.json`。
- 原文：`Resource/資源/瞳術/<名>/index.html`（以 `parse_blocks` 段號 `pN` 為準）。
- REG：`work/experiment/v6/reg/doujutsu_<名>.md`；以 §1／§2／§3／§5 的結構與段號校對，§7 內部判定不寫入玩家文字。
- 範圍：只改上述 10 個 JSON；依指示執行 `render_resource.py`，更新既有的 10 個 `reader/samples/doujutsu_<名>.html`。未跑索引／站點腳本，未改其他 JSON。
- 基準：沿用 `_PILOT_doujutsu_report.md` 的 寫輪眼／直死魔眼 經驗。

## 一、總覽

### 1. 各檔區塊數

| 檔 | summary 字數 | levels 列 | traits | features | attachments | skills | prose |
|---|---:|---:|---:|---:|---:|---:|---:|
| 六道輪迴眼 | 82 | 4 | 12 | 12 | 1 | 0 | 0 |
| 十字眼 | 296 | 4 | 4 | 4 | 0 | 8 | 0 |
| 塑命瞳 | 69 | 4 | 5 | 5 | 0 | 0 | 0 |
| 妖精眼 | 207 | 3 | 3 | 3 | 0 | 0 | 1 |
| 審判眼 | 74 | 4 | 6 | 6 | 1 | 0 | 0 |
| 幻視瞳 | 352 | 3 | 7 | 7 | 0 | 1 | 1 |
| 殲滅眼 | 317 | 1 | 4 | 4 | 0 | 0 | 0 |
| 洞察之眼 | 58 | 4 | 10 | 10 | 0 | 0 | 1 |
| 火眼金睛 | 0 | 1 | 1 | 1 | 0 | 0 | 0 |
| 煉魂瞳 | 38 | 3 | 3 | 3 | 0 | 0 | 0 |
| **合計** | **1,493** | **31** | **55** | **55** | **2** | **9** | **3** |

### 2. 共通修正

1. `levels` 的 section title 全部改為「稱號等級」；31 列的 `text` 全部去掉開頭「描述：」，只留該級描述全文。審判眼 C 的 p18 內含原始 `\r\n`，照錄。
2. `levels[].price` 一律依原文逐級「價格：」填寫；原文沒有分級價格者為 `null`。火眼金睛、殲滅眼的頁首一次性價格仍保留在 `oncePrice`；火眼金睛另把頁首 C+1200 放在唯一列的 price。
3. `levels[].pool`：原文寫「能量池：無」者，`pool: null` 並在該列 `note` 記「能量池：無」；原文完全沒有此欄者，`pool: null`、不記 note。共補 7 個 D／C 列的 note（六道 D、十字 D/C、塑命 D、審判 D、洞察 D、煉魂 D）。
4. `levels[].trees` 依原文「技能樹：」；寫「無」者為 `[]`，十字眼 D/C/B 的三個「開啓…技能樹」照錄。
5. `levels[].attributes` 依原文「屬性：」字面保留：六道 D–A 及火眼金睛均為「無」；殲滅眼為「耐力+4，決心+4」。沒有把特性中的加值類型自行併入屬性或另造屬性；其餘檔原文沒有屬性欄，未新增。
6. `levels[].special` 全部改取原文「特殊：」句去前綴，不用 REG 的 `+N 特性` 核算摘要。原文只有「特殊：無」者（十字眼 B）保留玩家向的「無」；原文沒有特殊欄者為 `null`。
7. `levels[].traits` 全部按 REG §3 的 feature 全名、級別與 rank 重建；同名同級同 rank，且每個 trait 都有 feature、每個 feature 都掛回 trait。共修正初稿的 rank 錯配（最明顯是審判眼 C「加斯特衝擊波」由六特性改為四特性），六道輪迴眼 C／B／A 的「提升-修羅道／提升-地獄道」也統一為 REG §3 的無空格全名。
8. `features[].text` 全部依 §3 refs 取原文全文，移除「特性名：」樣式的前綴，不再使用 §3 的 ≤40 字段摘。converter 因首段 heuristic 丟掉的段落已補回。
9. `attachments` 依 REG §4：六道輪迴眼為「巨蟒」，`text` 取規格段號 p18–p28、`ref` 依段號範圍 p16–p28；審判眼為「龍骨炮」，`text` 取規格段號 p11、p19、p34、`ref` 依段號範圍同三號。沒有名稱與全文都相同於 feature 的附件，故本次未去重。
10. `summary` 取原文總描述全文；`prose` 只放全頁一般規則（妖精眼 p10、洞察之眼 p5、幻視瞳 p12），不再把各級特殊句掃進 prose。
11. 玩家向 regex `§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄`：排除溯源 `ref` 後，全 10 檔所有字串欄位 0 命中。原文異體字、錯字、重字、缺標點一律照錄。

## 二、逐檔紀錄

### 1. 六道輪迴眼

- 欄位數：4 級、12 traits／12 features、1 attachment、0 skills、0 prose。
- 修正點：
  - D–A 的描述去「描述：」；四級 special 分別取 p9／p33／p42／p51 原文句（D 的「4 個」空格照錄）。
  - D `note` 補「能量池：無」；四級 attributes 讀為「無」；price 均 `null`。
  - 12 個 feature 全去前綴補全文：D 地獄道／修羅道／畜生道、C 地獄道・修護／提升-修羅道／提升-地獄道、B 提升-地獄道／提升-修羅道／實體轉換、A 人間道／天神道／提升-地獄道。
  - 巨蟒附件保留規格全文（體積、屬性、技能、專長、天生武器與防禦），並以畜生道特性和 `ref: p16–p28` 對應。
- 取捨／疑點：
  - A「提升-地獄道」在 §3 refs 只有 p50，原文沒有同名詳述；本檔保留 p50 的完整原始特性行，未改用 p57 的另一名稱「提升-地獄道・修護」。若驗收要求特性必須有描述行，需再裁定是否把 p50 行視為合法全文。
  - p57「提升 - 地獄道・修護： C 級同名特性提供的快速醫療提升 2 點。」未列入原文 A 特性行，也未列入 REG §3；本檔依範圍不硬掛成 feature，亦未塞入 traits；列為唯一未入 JSON 的原文陳述。
  - 六道原文本來沒有價格欄，未回流模板價。

### 2. 十字眼（舊檔）

- 欄位數：4 級、4 traits／4 features、8 skills、0 attachments、0 prose。
- 修正點：
  - 等級 D/C/B/A 的描述、特殊、技能樹全依原文；D／C 各補「能量池：無」note；B special 取原文「特殊：無」為「無」。
  - 四條 feature 全去前綴補全文；B 補回 converter 丟掉的 p33 首段「現在開啓本瞳術只需要一個自由動作…」並接 p34。
  - 8 條技能逐條核對 text／effect／meta：精準打擊、魔眼的祈禱、高臺射手、魔眼集中、反應力強化、快速瞄準、重點射擊、跳彈/跳矢。`ref` 由「原文 p…」正規為「p…」；補齊 `action/cost/range/area/target/duration/prerequisite/produces/dc` 的顯式欄位，原文沒有者為 `null`。
  - 高臺射手：`prerequisite` 取「需求專長：狙擊大師2級以上」，移除初稿重複的 `note`「前提：…」。精準打擊價格仍照原文 `500`（不改成 D+500）。
  - 移除 converter 誤放在 prose 的 D／C 特殊句（這兩個是等級特殊，不是全頁規則）。
- 取捨／疑點：
  - 舊 REG 為舊五欄式、內容較簡；本檔依其 §1／§2／§3／§5 可讀到的內容修正，缺的欄位回原文補，不造 D／S 之外的新級別；原文只到 A，S 未補。
  - 原文 B／A 沒有「屬性：」欄，也未明寫「沒有屬性」；本檔均不填 attributes／不加屬性值。
  - 8 技能無研發／增幅／特殊尾段；`effect` 已包含原文的續段（如快速瞄準 p83、重點射擊 p94–p95）。
  - 本批名單的舊檔只有十字眼、火眼金睛；工作提示所稱第三個舊檔「鐳射眼」不在 D1 這 10 檔內，未由本檔修改。

### 3. 塑命瞳

- 欄位數：4 級、5 traits／5 features、0 attachments、0 skills、0 prose。
- 修正點：
  - D–A 描述去前綴；D note「能量池：無」；四級 special 取 p8／p16／p23／p30；price 均 `null`。
  - D 預知眼、C 觀察眼、B 自塑眼、A 外塑眼、A 操縱命運全部去前綴補全文。A 外塑眼補回 converter 丟掉的 p32 首段「本瞳術主動開啓期間，你再獲得以下兩項效果：」。
  - A 的「三秒輪迴」只作為 p33 原文效果引用；原文沒有該技能條目與價格，不造子資源。
- 取捨／疑點：
  - A 的兩個 trait／feature 同級，rank 依原文為「三特性」「雙特性」；沒有把「外塑眼」「操縱命運」改寫成提升關係。
  - 原文無價格、無技能樹、無附件；未回流模板價或技能樹。

### 4. 妖精眼

- 欄位數：3 級、3 traits／3 features、0 attachments、0 skills、1 prose（p10）。
- 修正點：
  - 全文只收 C／B／A，D、S 缺級不造。各級描述去前綴；special 取 p14／p21／p29；price 均 `null`。
  - prose 保留全頁特殊 p10（魔力或靈力、混合支付與靈感疲勞）。
  - 三 feature 去前綴補全文；B「提升-法術洞察」補回 p23「現在本瞳術開啓期間，你還會再獲得一下好處：」，A 補回 p31「…以下好處：」。
  - 原文錯字「一下好處」照錄，未改成「以下」。
- 取捨／疑點：
  - 全頁無「能量池：」欄；p10 只在 prose 說明消費魔力／靈力，不在逐級 `pool` 造值。
  - 原文自 C 起，故無 D 特性；沒有技能、附件。
  - 修正：本檔 prose 數為 1，見上表。

### 5. 審判眼

- 欄位數：4 級、6 traits／6 features、1 attachment、0 skills、0 prose。
- 修正點：
  - D–A 描述去前綴（C 的 p18 多行原文照錄）；special 取 p9／p17／p25／p32；D note「能量池：無」；price 照原文 D+600／C+1200／B+2400／A+4800。
  - 6 features 全去前綴補全文：D 加斯特衝擊波、C 加斯特衝擊波、C 業報懲罰、B 特殊攻擊、A 提升-加斯特衝擊波、A 走捷徑。C 加斯特的 rank 由錯的六特性修正為四特性，traits 同步。
  - A「提升-加斯特衝擊波」原文首段的前綴是「加斯特衝擊波：」，已依實際前綴去除，不把名稱錯當成「提升-加斯特衝擊波：」。
  - 龍骨炮附件：`text` 取規格段號 p11、p19、p34 全文（保留原文的「加斯特衝擊波：」段首），`ref` 依 REG §4 為 p11、p19、p34。
- 取捨／疑點：
  - 原文 A 級價格 A+4800 與一般 A 級階梯不同；照原文，不改價。
  - 原文 D「屬性」欄不存在、whole page 無屬性欄；本檔未新增 attributes。D 的特殊句仍明稱沒有屬性。
  - 原文「並且並且」「甩來甩來甩去」等重字照錄。
  - 龍骨炮與「加斯特衝擊波」feature 非同名同文（附件取 p11／p19／p34 規格段落，feature 另含 p12 畫面段），未去重。

### 6. 幻視瞳

- 欄位數：3 級、7 traits／7 features、1 skill、0 attachments、1 prose。
- 修正點：
  - C／B／A 描述去前綴；special 取 p16／p24／p45；price 均 `null`；prose 保留全頁特殊 p12（綁定能量池／意志力替代／靈力疲勞）。
  - 7 features 全去前綴補全文。B「虛與實的狹間」補回 converter 丟掉的 p28 首段「現在本瞳術開啓期間，你可以施展以下能力：」、p29 小標題，以及 p30–p41 完整技能格式；C 幻視、B 提升-幻視的前綴也修正乾淨。
  - 唯一技能「幻視・虛與實的狹間」：text 取 p36，effect 取 p37–p41，meta 取 p30–p35（動作／能耗／射程／目標／範圍／持續）；原有 `price` 為 `null`，無前提、無產生實體、無 DC，相關欄位顯式為 `null`。
- 取捨／疑點：
  - REG §3 的「幻術識破」refs 為 p23、p27–p28，但 p28 實為下一特性「幻視・虛與實的狹間」的首段；本檔將 p28 歸回「虛與實的狹間」，並把幻術識破的 `ref` 同步改為 `p23、p27`。這是刻意修正 REG 的跨特性段號重疊，報告留存。
  - B「虛與實的狹間」的 feature 全文內含 p29–p41 技能格式；另依 §5／指示保留 1 條 skill，因此同一段原文在 feature 與 skill 各出現一次，非附件，未去重。
  - 原文無價格、無附件；D／S 缺級不造。
  - 全頁無「能量池：」欄，只有 p12 綁定既有池；逐級 `pool` 均 `null`，不硬填。

### 7. 殲滅眼

- 欄位數：1 級、4 traits／4 features、0 attachments、0 skills、0 prose。
- 修正點：
  - summary 改為原文 p4–p5 的「描述：…」全文；剔除 REG 總描述段號 p3–p5 所含的 p3「前提：必須爲人類」，前提已在頂層 `prerequisite` 與玩家欄位。
  - 唯一 B 級列：label 保持「B級（一次性）」；special 取 p11；price B+2400、`oncePrice` B+2400；attributes 依 p8 原文「耐力+4，決心+4」；trees `[]`；pool `null`。
  - 4 features 去前綴補全文：吞噬者（補回 p13 首段）、加值轉換、精靈吸收、精靈力；B 的「正負特性」「四特性」rank 依 §3。
  - 移除 converter 誤放的 prose（p11 是該級特殊句，不是全頁規則）。
- 取捨／疑點：
  - p16「屬性加值為增強加值」留在「加值轉換」feature；未把「（增強加值）」併入 attributes 字面。
  - 原文只有 B 級、無技能樹、無附件；A／S 等未補。summary 修正不影響 p3 前提。
  - 原文「加值轉換」是否單獨計格、一次性與 B 級並存等仍屬 REG §7 的內部裁定；本檔不寫入玩家文字。

### 8. 洞察之眼

- 欄位數：4 級、10 traits／10 features、0 attachments、0 skills、1 prose（p5）。
- 修正點：
  - D／C／B／A 的 label 保留「魔法探知（D級）」等 REG 可讀名稱；level 仍為 D/C/B/A。描述去前綴；special 取 p10／p17／p24／p33；D note「能量池：無」；price 均 `null`。
  - prose 保留全頁特殊 p5（能量池綁定、靈力累積靈感疲勞）。
  - 10 features 全部去前綴補全文；D 魔法探知、C 奧術視覺／洞悉未來、B 高等奧術視覺／廣域能量池探知／高等洞悉未來／看透表象、A 真實之眼／提升-看透表象／提升-洞悉未來。
  - 所有 §3 features 與 traits 同名同級同 rank；原文無屬性欄，故未填 attributes。
- 取捨／疑點：
  - 原文 C 的「心智系屬性內在加值」是特性效果，不是等級屬性欄；保持不進 attributes。
  - 原文「洞悉之眼」與頁面名稱「洞察之眼」照檔名／REG；此檔 name 未改。
  - 沒有技能、附件；S 缺級不造。
  - 修正：本檔 prose 數為 1，見上表。

### 9. 火眼金睛（舊檔）

- 欄位數：1 級、1 trait／1 feature、0 attachments、0 skills、0 prose。
- 修正點：
  - 依舊 REG §1／§2／§3 及原文補：原文沒有 D–S 等級行，本檔列為 `level: "一次性"`、`label: "一次性瞳術"`，feature 的 level 同步為「一次性」。
  - summary 設為空字串 `""`：原文沒有「總描述：」或等價描述段，p1–p7 是頁首欄位與特性，p8–p10 是特性詳述；不再把整頁混進 summary。
  - 唯一列：price C+1200（原文 p4）、oncePrice C+1200、trees `[]`、pool `null`、attributes「無」（p3）、special 取 p7 原文句、text `null`（原文無「描述：」欄）。
  - feature「火眼金睛」依 p6、p8–p10 全取，移除「火眼金睛：」前綴；補回 converter 丟掉的 p8 首段「角色可以直接看破B級以下的幻覺、變形效果。同時角色免疫幻覺。」。
  - 無 prose；p7 是等級特殊，不是全頁規則。
- 取捨／疑點：
  - 此檔是無等級軸的一次性兌換單位；`level: "一次性"` 是依原文 p7 自稱與 REG §2 的一次性判定所做的玩家向標示，不假造 C/D 等階。
  - 原文沒有總描述；若驗收要求 summary 必須為非空，需由規則方另行指定文案；本檔不從特性或頁首硬造描述。
  - 舊 REG 的 §2 已把價格 C+1200 與屬性「無」放入可讀欄位；本檔照回原文，沒有多加 S 或技能。

### 10. 煉魂瞳

- 欄位數：3 級、3 traits／3 features、0 attachments、0 skills、0 prose。
- 修正點：
  - D／C／B 描述去前綴；D note「能量池：無」；special 取 p8／p21／p27；price 均 `null`；trees `[]`。
  - 3 features 去前綴補全文：D 魂視（含靈魂色彩表 p11–p17）、C 提升-魂視、B 提升-魂視。
  - A／S 缺級不造；原文全頁無技能樹，故無 skills。
- 取捨／疑點：
  - D 的 skill 段落「靈魂色彩」是 feature 內容的一部分，未拆成新技能；p8 特殊句的「技能樹和能量池」照錄。
  - 原文無價格、無屬性欄、無附件；未回流模板價或技能。

## 三、驗證紀錄

1. `python build/check_resource_json.py <10 檔>` → **10 檔全 PASS**（levels／features／skills／attachments／prose 計數見上表）。
2. `python build/render_resource.py <10 檔>` → **10 檔全成功**，輸出更新 `reader/samples/`：
   - 六道輪迴眼 31756 chars、十字眼 35055、塑命瞳 27943、妖精眼 26695、審判眼 28129、幻視瞳 33020、殲滅眼 26590、洞察之眼 29955、火眼金睛 22851、煉魂瞳 25697。
3. 玩家向 regex：排除 `ref` 後，10 檔所有字串欄位 **0 命中**（含 summary、prose、levels 的 text/special/label/note/price/pool/trees/attributes、features 的 name/level/rank/text、attachments、skills 的 name/text/effect 與 meta）。
4. trait ↔ feature：每檔同級同名同 rank；**trait orphan 0、feature orphan 0、rank mismatch 0**。
5. 逐段覆蓋（以原文 `parse_blocks`）：除「特性：…」列本身由 traits／levels 結構表達外，所有原文段落都有對應；唯一未入 JSON 的一般敘述為六道輪迴眼 p57「提升 - 地獄道・修護…」，原因見 §二.1。
6. 技能全文核對：十字眼 8 條、幻視瞳 1 條；逐條以原文 refs 比對 text／effect／meta 與缺少欄位，**0 mismatch**。
7. 摘要核對：10 檔 summary 均等於原文總描述指定段落；火眼金睛無總描述，保留 `""`；殲滅眼只取「描述：」p4–p5，不含 p3 前提。
8. prose 核對：只存在妖精眼 p10、洞察之眼 p5、幻視瞳 p12；均為該全頁特殊原文全文；其餘檔案沒有 prose section。
9. 附件核對：六道輪迴眼〔巨蟒〕text p18–p28、ref p16–p28；審判眼〔龍骨炮〕text p11、p19、p34、ref 同。附件與 features 無同名同文可去重者。

## 四、遺留取捨摘要

- **六道輪迴眼 p57**：REG §3 未列，原文 A 特性行亦未列；本檔不硬加 feature／trait，保留為唯一未入 JSON 的原文敘述。
- **幻視瞳 幻術識破 ref**：由 REG §3 的 p23、p27–p28 改為 p23、p27，p28 歸回「虛與實的狹間」；避免同一特性串入下一特性。
- **幻視瞳 虛與實的狹間重複**：feature 保存 p28–p41 全文，另按 §5 及指示保留 1 條 skill（p29–p41）；同一技能格式在 JSON 會出現兩次，本次未去重。
- **火眼金睛無總描述**：summary 為空字串；唯一列為一次性，不假造 C/D 級。這是舊檔體例限制，不是漏填。
- **屬性字面**：六道／火眼的「屬性：無」保留為 `attributes: "無"`；殲滅眼保留原始逗號寫法「耐力+4，決心+4」，不把特性內的「增強加值」併入字面。
- **`ref` 與 regex**：各 features／attachments／skills 仍保留溯源 `ref`；與 pilot 同口徑，玩家文字 regex 掃描排除 `ref`。若驗收把 `ref` 也計入，需另案移除所有 pN 溯源。
- **舊檔名單**：工作提示提及舊 3 檔，但 D1 名單實際含十字眼、火眼金睛；鐳射眼不在這 10 檔內，未修改。

## 五、結論

- 10 份 JSON 均已逐檔對原文與 REG §1／§2／§3／§5 核對並修正；JSON validate PASS、render 成功、玩家文字 regex（排除 ref）0、trait↔feature orphan 0。
- 未改其他 JSON，未跑索引或站點腳本。
