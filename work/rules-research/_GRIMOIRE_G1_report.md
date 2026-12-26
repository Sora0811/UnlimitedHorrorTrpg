# 魔導書批次 G1 精修報告（4 本）

- 日期：2026-12-27
- 範圍：只修改以下 4 個 JSON；未改其他 JSON，未跑索引／站點腳本；依指示執行 `render_resource.py` 而更新對應的 `reader/samples/*.html`。
  - `data/grimoire/grimoire_夜天之書.json`
  - `data/grimoire/grimoire_天之滅龍魔導書.json`
  - `data/grimoire/grimoire_奧術神座.json`
  - `data/grimoire/grimoire_封印之書.json`
- 依據：`build/convert_grimoire_reg.py` 初稿、三篇 pilot 報告、各本 REG，以及 `rule_digest.parse_blocks()` 的原文 pN 段號。
- 結論：**RESULT: ok**（4/4 check PASS、4/4 render 成功、玩家文字 regex 0 命中）。

## 一、欄位數／區塊清點

下表「非 ref 字串葉」指 JSON 中不計 `ref` 的子字串值（含 summary、頂層 metadata、各區塊 title／text／name／meta 等），供對照精修前後欄位完整度。

| 書 | 原文 blocks | 頂層 keys | prose | levels rows | features | attachments | skills | 非 ref 字串葉 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 夜天之書 | 290 | 11 | 2 | 3（B／A／S） | 4 | 5 | 16 | 283 |
| 天之滅龍魔導書 | 137 | 11 | 2 | 2（B／A） | 2 | 3 | 8 | 155 |
| 奧術神座 | 221 | 11 | 2 | 5（D／C／B／A／S 缺級） | 0 | 0 | 12（10 法術＋2 超魔專長） | 181 |
| 封印之書 | 348 | 11 | 1 | 2（B／A） | 2 | 7 | 39 | 412 |

技能數：夜天 16、天龍 8、奧術 12（法術 10、超魔專長 2）、封印 39；均與 REG §5 條目數一致。

---

## 二、夜天之書

### 修正點

1. **summary**：改用原文 p4 全文，只移去欄位前綴「描述：」。
2. **prose**：
   - 「全書規則／說明」收原文 p3（作者）、p5（人格設定）、p6（相關專業）、p7（A 級後可召喚風雲四騎士）全文。
   - 新增「專有法術」prose，收原文 p33–p38 的法術導言與 D–S 名錄。
3. **levels**：
   - 原書沒有書本 D–S 等級價／等級描述，只有 B／A／S 特性分級；`title` 改為 **「特性分級（原書無書本等級價）」**。
   - 保留 B／A／S 三列，`price: null`、`text: null`、`pool: null`、`trees: []`；不再把 p7 全書特殊塞進 A 列 `text`，也不造 D／C 空列或價格。
4. **trait ↔ feature 對齊（有改名）**：
   - B／A「魔術甲冑」本來同名同級，掛全文。
   - A 級 REG §2 trait「書魔使」與 §3 feature「人型：夜天之書管制人格」不同名；依 pilot 的「書魔使（本體：AL.AZIF）」折衷方式，**trait 與 feature 同步改名為「書魔使（人型：夜天之書管制人格）」**。feature `ref` 仍為 p23–p30。
   - S 級 trait／feature 均為「鬼械神：夜天之書自動防禦程式」，同名同級，原名保留。
5. **features**：4 條 text 均由原文正文段重取，未用 REG 摘要／節錄：
   - B 甲冑 p9–p15；A 甲冑 p17–p22；書魔使人格 p24–p30（p26「管制人格」小標照原文保留在全文內）；鬼械神 p32。
   - `ref` 保留 REG §3 含標題的範圍（p8–p15／p16–p22／p23–p30／p31–p32）；feature `text` 不重收已在 `name` 的標題列。
6. **attachments**：依 REG §4 與規格段號重取 5 條，`ref` 改規格段號：
   - 魔術甲冑（B）p9–p15、魔術甲冑（A）p17–p22、人型：夜天之書管制人格 p24–p30、鬼械神：夜天之書自動防禦程式 p31–p32、風雲四騎士 p7。
   - 未去重：A 級人格 feature 已改名，與附屬舊名不同；B／A 甲冑附屬名含級別、feature 名為「魔術甲冑」；鬼械神附屬收 p31–p32（含標題），feature 只收 p32 正文，均非「完全同名同文」。依 pilot 死靈之書保留 REG §4 的較保守做法保留全部 5 條。
7. **skills（16 條）**：
   - 初稿把 p39／p40 等法術級標題、法術標題及部分下一條的標頭混入 `effect`；已全部重抽，`effect` 不再含這些標頭。
   - 逐條依原文標籤重建：`描述`→`text`；`效果`→`effect` 首段；`增幅／研發／升階／選開`依序接在 `effect` 尾並保留前綴；`注`→`note`。
   - 例如「終世夕曲」p287 的「注：…」移入 `note`，p290「選開：…」完整保留在 `effect`；p72、p85 等增幅、p54–p57 研發、p123–p124 升階均在。
   - 無標籤的敘述／詠唱段留在所屬欄位（多數在 `text`，效果延續段在 `effect`）；不再用 REG §5 摘要。
   - meta 以原文標籤值重抽（如 `成分：語言，動作，器材`、`射程：10米*智力*威力值` 等原半形／標點）；`價格`、`level`、`name` 維持既有正規化命名。

### 取捨／疑點

- **「風雲四騎士」僅有名稱提及**：REG §4 列為附屬，但規格欄記「原文無此欄（僅名稱）」。本檔保留此條，`text` 用原文 p7 的唯一提及句、`ref: p7`；若採「無獨立規格就不列附屬」的嚴格口徑，可再移除。
- **S 級列不是缺級列**：原書沒有書本 S 級價格，但 S 級有鬼械神特性；依 pilot 十三夜書前例保留 S 列作特性掛載，`price: null`、`text: null`，不造價、不造級文。D／C 無特性且無書本級文，未另造空列。
- **附屬與 features 重複顯示**：本檔保留 REG §4 全部 5 條，頁面可能重複顯示甲冑／人格／鬼械神全文；若後續驗收容許以語意去重，可在報告說明的範圍內再刪附屬，本次未刪。
- **標題列省略**：各法術 title 行只作 `name`／`level`／`price`，不重複倒進 `text`／`effect`；p39／p86／p171／p213／p274 等「X 級專有法術：」小標不另存。

---

## 三、天之滅龍魔導書

### 修正點

1. **summary**：原文 p2 全文（補回初稿缺失的後半段：溫柔之書、法術專業）。
2. **prose**：
   - 「全書規則／說明」收 p3 龍魔力、p4 只獲技能樹下一個法術／B、A 不得放棄魔術甲冑／S 不贈法術、p5 真龍血統與龍脈背景加值、p6 天龍龍脈改造擴展，全文。
   - 新增「特有法術」prose，收 p18–p23 名錄全文（含 D／C／B／A／S 級列，S 級空白原樣保留）。
3. **levels**：
   - 原書無書本 D–S 等級價，只有 B／A 甲冑分級；`title` 改為 **「特性分級（原書無書本等級價）」**。
   - 保留 B／A 兩列（`price: null`、`text: null`、`pool: null`、`trees: []`）；不再把 p4 重複塞入 D–S 各列，也不造 D／C／S 書本列。
4. **trait ↔ feature 對齊**：B／A 特性均名「魔術甲冑」，與同名同級 feature 對上；無改名。`levels` B／A traits 掛到兩條 feature。
5. **features**：
   - B 文本 p9、A 文本 p11 全文；`ref` 依 REG §3 為 p7–p9／p10–p11。
   - p8「B 級：」、p10「A 級：」為分級標題，已由 `level` 表達，不重複塞進 feature `text`。
6. **attachments**：3 條依 REG §4 規格段號重取：
   - 魔術甲冑（B 級）p8–p9、魔術甲冑（A 級）p10–p11、本體：超越者夏露露 p13–p17。
   - 甲冑附屬 `text` 與 feature 不同（附屬含 p8／p10「級：」標題列，符合規格段號原文全文），故未去重。
7. **skills（8 條）**：
   - `text` 取各條「描述：」全文；`effect` 取「效果：」首段＋「增幅／特殊」等原標籤段；`note` 不再放初稿自造的「動作／施展時間：動作：標準」類串接，原文無附註者一律 `null`。
   - 修正初稿「動力」`effect` 開頭混入 `Vernier（D+500）` 標題；8 條 `effect` 均從首段效果重新起算。
   - 以原文 meta 為準（如「花費」→`cost`、「施展時間」→`action`、「持續時間」→`duration`；保留原半形／空格及 `1 米 * 每風度 * 威力值` 等寫法）。

### 取捨／疑點

- **無書本等級，故不列 S 書本列**：原書 S 級只出現在 p4 的「不贈送法術」與 p23 空白名錄，已全文進 `prose`；未把 S 當成有特性的書本等級列。
- **甲冑附屬與 feature 文本差異**：feature 只放正文 p9／p11；附屬依 REG §4 規格段號放 p8–p9／p10–p11，故附屬會多出「B 級：／A 級：」標題行。此為刻意保留規格段號全文，非漏對齊。
- **超魔／其他欄**：本書無超魔專長、無其他附屬；未造條件、價格或特性。
- **原文錯字照錄**：p108「天龍的翼擊的翼擊的效果」、p23 空 S 級等均原樣保留，未自行更正。

---

## 四、奧術神座

### 修正點

1. **summary**：原文 p5–p6 全文（p4 的「描述：」空標籤不灌進正文）；移去初稿的「描述：\n\n」前綴。
2. **oncePrice**：原文沒有一次性價格欄；初稿的 `無（分級購買）` 屬 REG 編輯欄，改為 `null`（不帶入玩家文字）。
3. **prose**：
   - 「全書規則／說明」收 p3 專業、p7 無通用法術／無魔術甲冑／無鬼械神、p8 每級提供特殊能力＋只贈一個專有法術＋兩個超魔專長，全文。
   - 新增「專有法術」prose，收 p39–p44 名錄（D／C／B／A／S）。
4. **levels**：
   - 原書有 D／C／B／A 四級「描述＋效果」正文（p9–p11／p12–p14／p15–p17／p18–p20），故 title 仍為「書本等級」；各列 `text` 只放該級原文，`price: null`、`pool: null`、`trees: []`。
   - 原文沒有 S 級書本區塊，新增 S 列，`label: 缺級`、`price: null`、`text: null`（不造 S 級效果，也不把 S 級法術／超魔短語重複塞進該列）。
   - 移除初稿在各級 `text` 重複塞入的 p7／p8 全書規則（現只在 prose 一次）。
5. **features／attachments**：原書明文無魔術甲冑、無鬼械神、無本體／具名生成物，維持不建（0／0）；未新增任何自造特性。
6. **skills**：
   - 10 條法術：全部依原文重抽 `text／effect／note` 與 meta；p56–p62 的論文式描述、p98「特殊的…」、p99「研發：…」、p220–p221 陽電子炮後續效果均完整保留，未用 REG 摘要。
   - 另立 **「超魔專長」skills section**，收 2 條子資源：「波與粒的二象性」`level: 一階`、「不確定之手」`level: 三階`；均只從原文 p23–p27／p29–p38 重取，`note` 放原文「前提：…」整句，`prerequisite` 保留該值作 metadata。`price` 為原文 D+500／B+2000。
   - `level: 一階／三階` 僅表示超魔專長的原文階級，不是書本 D–S 等級；其 trait 不掛等級表（原書無此特性欄）。

### 取捨／疑點

- **S 級列「缺級」**：原文名錄與法術有 S 級（永恆熾陽、陽電子炮、前提需求 S 級的超魔專長），但書本只有 D–A 級正文；以「缺級」列明示，未補造 S 級書本價或效果。
- **超魔專長的分類**：由初稿混在「法術」skills 的 12 條中拆出成獨立「超魔專長」section，保留原書 p21–p38 的先後順序；技能總數仍 12（10＋2）。原 p21「超魔專長：」、p22／p28 的階別小標以 section title／item level 表達，不重複灌進 `text`。
- **描述式標題**：p4／p91／p187 等只有「描述：」的空標籤不再倒進正文；法術名稱、`price` 使用初稿既有正規化名稱，正文不改字。
- **未決原文**：p98 只對「人類」生效、p99 研發 8XP 等原文照錄；`§7` 的待裁定／疑誤文字未進 JSON。

---

## 五、封印之書

### 修正點

1. **summary**：改為原文 p2 全文（總描述）；p3 的「每等級改贈 2 個專有法術…」自 summary 移回 prose，不再被當成描述重複。
2. **prose**：「全書規則／說明」收原文 p3 全書特殊規則＋p24 特有法術通則（無特殊說明皆標準動作；所有精靈一場景只能召喚一次）。
3. **levels**：
   - 原書無書本 D–S 等級價，只有甲冑 B／A 分級；`title` 改為 **「特性分級（原書無書本等級價）」**。
   - 僅保留 B／A 兩列（`price: null`、`text: null`、`pool: null`、`trees: []`），不再把 p3 全書規則重複到 D–S 五列，也不造 D／C／S 書本等級。
4. **trait ↔ feature 對齊**：B／A「魔術甲冑」同名同級，feature 各掛全文（B p6、A p8）；`ref` 依 REG §3 為 p4–p6／p7–p8。無改名需求。
5. **attachments**：7 條全部依 REG §4 規格段號重取：
   - 魔術甲冑（B）p6、魔術甲冑（A）p8（初稿曾誤用含標題的 p5–p6／p7–p8，已修）；
   - 守護者（可魯貝洛斯）p10–p14、審判者（月）p16–p22、月光之劍 p20、月之甲冑 p20、鏡像 p245–p247。
   - 月光之劍／月之甲冑為同一原文 p20 的兩個具名物品，兩條均完整放該段，合規格段號原文全文；未去重（附屬名與 feature「魔術甲冑」不同，非同名同文）。
6. **skills（39 條）**：
   - 所有 `text` 維持 `null`（原文無「描述：」欄）；`effect` 從各牌「效果：」段重取，不再混入標題列；`note` 僅放原書附註／前提，例如鏡牌的 p246–p247「注：…」由 effect 移入 `note`，p237「增幅：…」留在 effect；S 級三牌 p327／p336／p345 的「前提：…」同時放進 `note` 與 `prerequisite` metadata。
   - meta 依原文（射程「神祕學米 / 米」、消耗「5 點魔力」、威力值「6」等）；p24 通則「沒有特殊說明」的牌 action 補「標準動作」，原文另有迅捷動作的牌依原文。`level`、`price`、`name` 保留初稿整理值，不改原卡牌名詞。
   - `鏡牌` 保留 `produces: 鏡像`，對應第 7 條附屬；不再把鏡像規格倒進法術 effect。

### 取捨／疑點

- **「魔法甲冑」原標題 vs feature「魔術甲冑」**：原文 p4 標題作「[ 魔法甲冑 ]」，REG §3 特性名作「魔術甲冑」。本檔依 §3 使用「魔術甲冑」與 trait 對齊；p4 標題列不進玩家正文，保留此差異在報告。若要求玩家頁原標題逐字，可再於 prose／feature 補原標題，但會與 trait 名稱不一致。
- **月光之劍／月之甲冑共用 p20**：REG §4 兩者規格段號同為 p20，原文該段同時列出兩件物品全部數值；因此兩條附屬 `text` 相同且各自完整，無法只切單件而不改原文。
- **守護者／審判者無購買價**：依 REG 列附屬，不造價格；審判者的 p22 召喚維持句已隨審判者 p16–p22 全文保留。
- **原文錯字／異文照錄**：p3「正常洗的通用黑魔法」、p132「失之精靈」、p280 標題重出「A+6000」、p336 前提「土牌」等均不更正；`§7` 全部未放進 JSON。

---

## 六、通用處理與取捨

1. **全文而非 REG 摘要**：summary／prose／levels text／features text／attachments text 逐段以 `R.parse_blocks()` 原文取回；skills 的 `text` 取「描述」全文，`effect` 取「效果＋增幅／研發／特殊／升階／選開」全文，`note` 取原文附註／時間／前提等。沒有把 REG §5 的摘要式「效果」欄當技能內文。
2. **欄位前綴**：只有原文的欄位名（如「描述：」「效果：」「前提：」）在放入對應欄位時去除或保留：首段「描述／效果」去除前綴，附加的「增幅／研發／升階／選開／特殊／注／前提」保留前綴；名稱欄已消化的標題／級別小標不重複放入正文（與 pilot 一致）。空「描述：」標籤不保存空段。
3. **levels**：有書本 D–A 級正文者（奧術神座）各列只放該級原文；只有特性分級、無書本等級價者（夜天、天龍、封印）title 改為「特性分級（原書無書本等級價）」，不造價、不重複全書規則；缺 S 書本級文而奧術有 S 級線索者，以「缺級」標示、不造文字。
4. **trait ↔ feature**：B／A「魔術甲冑」以同名同級對齊；夜天 A 級「書魔使」與「人型：夜天之書管制人格」依 pilot 折衷同步改名為「書魔使（人型：夜天之書管制人格）」；鬼械神於夜天為原名全稱同名，天龍／奧術／封印按原文有無特性處理，不硬造鬼械神。
5. **ref**：保留為來源 metadata，feature／skill 用 REG 段號；attachments 一律改為 REG §4 規格段號。玩家文字欄不含 pN／§／待裁定等；`ref` 不屬玩家文字（沿用 pilot 與既有 schema 慣例）。
6. **重複項**：本批均有保留 REG §4 全部附屬（夜天 5、天龍 3、封印 7、奧術 0）；未遇到可機械去重且不影響 REG 對應的「完全同名同文」案例，因此沒有刪任何附屬。後續若要求頁面去重，可在不改全文的前提下另案刪除重複附件。
7. **未做**：未改 `essence`、`prerequisite`、`source`、`id`、`name` 等身分欄（夜天 `essence` 保留原文「魔幻本質」；只有奧術 `oncePrice` 依原文無此欄改為 null）；未跑 `build_item_index.py`、`make_samples_index.py` 或任何站點腳本；未改其他 JSON。`ref` 的頁碼仍會在渲染頁以 `.ref` metadata 小標顯示，這是既有 renderer 行為。

## 七、驗證紀錄

### 1. `check_resource_json.py`（4/4 PASS）

```text
PASS data/grimoire/grimoire_夜天之書.json {'name': '夜天之書', 'levels': 3, 'features': 4, 'skills': 16, 'attachments': 5, 'matrix': 0, 'prose': 2, 'children': 0, 'options': 0}
PASS data/grimoire/grimoire_天之滅龍魔導書.json {'name': '天之滅龍魔導書', 'levels': 2, 'features': 2, 'skills': 8, 'attachments': 3, 'matrix': 0, 'prose': 2, 'children': 0, 'options': 0}
PASS data/grimoire/grimoire_奧術神座.json {'name': '奧術神座', 'levels': 5, 'features': 0, 'skills': 12, 'attachments': 0, 'matrix': 0, 'prose': 2, 'children': 0, 'options': 0}
PASS data/grimoire/grimoire_封印之書.json {'name': '封印之書', 'levels': 2, 'features': 2, 'skills': 39, 'attachments': 7, 'matrix': 0, 'prose': 1, 'children': 0, 'options': 0}
files 1 bad 0（四檔各自皆 PASS）
```

### 2. `render_resource.py`（4/4 成功）

```text
rendered D:\Codex\UHTRPG rulebook\reader\samples\grimoire_夜天之書.html 52752 chars
rendered D:\Codex\UHTRPG rulebook\reader\samples\grimoire_天之滅龍魔導書.html 40634 chars
rendered D:\Codex\UHTRPG rulebook\reader\samples\grimoire_奧術神座.html 45308 chars
rendered D:\Codex\UHTRPG rulebook\reader\samples\grimoire_封印之書.html 55712 chars
```

渲染後檢核：四本均無「其他特性」區塊；夜天 4 個特性、天龍 2 個、封印 2 個 `tb-text` 全掛載，奧術無特性；法術卡數分別 16／8／12／39。

### 3. 玩家文字 regex 自查（4/4 零命中）

對象：`summary`、`oncePrice`、`prose.text`、`levels` 的 `label`／`text`／`special`／`pick`／`gift`／`price`／`pool`／trait `name`、`features` 的 `name`／`text`、`attachments` 的 `name`／`relation`／`text`、`skills` 全部玩家可見字串欄（含 `action`／`cost`／`range`／`area`／`target`／`duration`／`power`／`profession`／`components`／`keywords`／`opposed`／`text`／`effect`／`note`／`prerequisite`／`produces`），不含 `ref`。

正則：`§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄`

結果：四本均 **0 命中**；另掃 `原文|REG|疑誤|待裁定|§` 亦 0 命中。

### 4. 逐段覆蓋自查

- 4 本全部原文 blocks 均與 JSON 玩家字串比對過：未被收入玩家字串者只有標題／欄位標籤／已在 `name`／`level`／`price` 消化的段（清單見各小節取捨），無規則正文漏收。
- skills 各段（含空「描述：」標籤除外）逐段比對：夜天 0 缺、天龍 0 缺、奧術僅 p91／p187 兩個空「描述：」標籤（無文字可收，屬正常）、封印 0 缺。
- feature 正文與 attachment 規格段號逐段檢查：附屬 5／3／0／7 條全部與指定規格段號原文相等（含換行正規化）；feature 4／2／0／2 條正文與原文段落一致（僅不含已由 name／level 表達的標題列）。

RESULT: ok
