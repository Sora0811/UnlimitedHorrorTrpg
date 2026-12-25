# SKILLFIX S4 報告（技能內文缺失補回）

- 日期：2026-12-26
- 範圍：`data/title/title_八卦掌.json`、`title_琴絃師.json`、`title_獵人.json`、`title_疾風劍術.json`、`title_名偵探.json`
- 原文來源：REG `source` 指向的 `Resource/資源/稱號/.../index.html`，以 `build/rule_digest.py` 的 `parse_blocks(source)` 逐段抽取。
- 正規化：只 trim 段落首尾空白、依原文保留全半角／錯字／標點；未改寫任何文字。段落之間以 `\n\n` 連接。
- 欄位對應：`動作→action`、`能耗/消耗→cost`、`射程→range`、`範圍→area`、`目標→target`、`持續→duration`、`描述→text`、`效果→effect`；`前提`／`特殊`／`研發` 收入 `note`（保留「欄位：」前綴，多項以「；」分隔）。`被動`／`被動效果`／`啞穴`／`睡穴`／`麻穴` 屬效果正文，依原文順序留在 `effect` 內。`價格` 不覆寫既有 `price`。
- 只補原本為 `null` 的欄位；既有非空欄位（含 `name`/`level`/`price`/`ref`/`branch`/`prerequisite`）一律不動；未涉及其他技能（例如獵人技能樹的 5 項）未修改。

## 每檔統計

| 檔案 | 補齊技能項 | text 補 | effect 補 | action 補 | cost 補 | range 補 | area 補 | target 補 | duration 補 | note 補 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| title_八卦掌.json | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 4 |
| title_琴絃師.json | 6 | 5 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| title_獵人.json | 5 | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| title_疾風劍術.json | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 0 |
| title_名偵探.json | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

合計補齊 22 個技能項；原本 `text` 與 `effect` 皆為 `null` 的項目，現在每項至少一項非空（缺漏 0）。

## 逐檔明細

### 八卦掌（6/6 項）

| 技能 | 補入欄位 | note |
|---|---|---|
| 八卦掌・暗勁入體 | action、cost、range、area、target、duration、text、effect | 特殊（白眼） |
| 八卦掌・點穴法 | action、cost、range、area、target、duration、text、effect | 前提：需求醫學技能2級以上 |
| 八卦劈空掌 | action、cost、range、area、target、duration、text、effect | — |
| 八卦掌・點穴法進階 | action、cost、range、area、target、duration、text、effect | 前提：八卦掌・點穴法；特殊（白眼） |
| 八卦掌・迴天 | action、cost、range、area、target、duration、text、effect | 研發：支付31XP |
| 八卦六十四掌 | action、cost、range、area、target、duration、text、effect | — |

- 點穴法進階的 `被動效果：…` 與 `啞穴：…`／`睡穴：…`／`麻穴：…` 依序寫入 `effect`，未拆散。
- `特殊：若你處於“白眼”啓動的狀態下…` 收入 `note`。

### 琴絃師（6/6 項）

| 技能 | 補入欄位 | note |
|---|---|---|
| 靜默之舞 | text、effect | — |
| 死神之網 | text、effect | — |
| 死亡演奏 | effect | —（原文無「描述：」段落，`text` 保持 null） |
| 靜默之踏 | text、effect | 前提：靜默之舞（既有 `prerequisite` 也有同名值） |
| 靜默舞踏 | text、effect | 前提：靜默之踏（既有 `prerequisite` 也有同名值） |
| 病蜘蛛 | text、effect | 前提：死神之網（既有 `prerequisite` 也有同名值） |

- `action`／`cost`／`range`／`area`／`target`／`duration` 原檔多數已非空，未覆寫；`死神之網`、`病蜘蛛` 的 `action` 原值「被動（p…）」亦保留。
- `被動：…` 段落留在 `effect` 開頭。

### 獵人（5/5 專長補齊；另 5 項原已有 effect，未動）

| 技能 | 補入欄位 | 原文位置 |
|---|---|---|
| 血與刀（1 級） | effect | 1 級段落 |
| 嗜血屠戮（2 級） | effect | 2 級段落 |
| 老練獵人（3 級） | effect | 3 級段落 |
| 詭術兵器（4 級） | effect | 4 級段落 |
| 火與血（5 級） | effect | 5 級段落 |

- 這 5 項在原文只有無標籤的規則段落，沒有「描述：」／「效果：」欄名，因此全文寫入 `effect`，`text` 保持 null。
- `佯攻`、`進步斬`、`槍反`、`獸？神？`、`靈活身手` 原已有 `effect`，依指示未動。

### 疾風劍術（4/4 項）

| 技能 | 補入欄位 |
|---|---|
| 斬鋼閃 | action、cost、range、area、target、duration、text、effect |
| 踏前斬 | action、cost、range、area、target、duration、text、effect |
| 風之障壁 | action、cost、range、area、target、duration、text、effect |
| 狂風絕息斬 | action、cost、range、area、target、duration、text、effect |

- 風之障壁的「你可以花費反射動作…」「施展本能力後，你需要再經過3個回合…」為效果延續段，已接入 `effect`。
- 狂風絕息斬的多段效果（傳送攻擊、失速點數、旋風烈斬／劍意槽／絕息、特例）全部接入 `effect`。

### 名偵探（1/1 項）

| 技能 | 補入欄位 | 內容 |
|---|---|---|
| 偵探智慧 | text | 由 `可以學習技能：偵探智慧。` 段起收，接「在進行與一個特定案件有關的判定時，名偵探可用 [ 偵探智慧 ] 來代替搜索、政治外的所有精神系技能。」 |

- 原頁無技能樹、無價格、無動作等條目；REG ref 為 p4（p5 提及），全頁可用內文已收錄，無其他可補欄位。

## 仍找不到的 skill

- 無。五檔所有指定技能項皆已補齊（原 null 的 text/effect 至少一項非空，缺漏 0）。

## 驗證

- `python build/check_resource_json.py data/title/title_<名>.json`：五檔皆 `PASS`（bad 0）。
- `python build/render_resource.py data/title/title_<名>.json`：五檔皆成功輸出 reader/samples HTML。
- 自檢腳本 `work/rules-research/_skillfix_s4/verify_s4.py`：22 個原 null 項目缺漏 0；`name`/`level`/`price`/`ref`/`branch`/`prerequisite`/`produces` 未變；未涉入技能未變；原文各段（除已保留的 `price`）皆可在新欄位中找到。
- 備份：`work/rules-research/_skillfix_s4/backup/`（修改前五檔）。
