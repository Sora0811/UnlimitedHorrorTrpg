# 改造 pilot（無 REG，首批）A 報告：不死人、克圖格亞

- 日期：2026-12-27
- 範圍：只新建 `data/gaizao/gaizao_不死人.json`、`data/gaizao/gaizao_克圖格亞.json`。未改動其他 JSON，未執行索引／站點腳本。
- 原文權威：`build.rule_digest.parse_blocks`（`資源/改造/特異本質改造/不死人` 9 段、`.../克圖格亞` 47 段）。
- 互證：`md-v2/資源/改造/特異本質改造/不死人.md`、`.../克圖格亞.md`。

## 一、產出與驗證

| 檔案 | schema | levels 列 | traits | features | skills | prose | notes | summary 字數 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `data/gaizao/gaizao_不死人.json` | `uhtrpg-resource/1` | 1（一次性） | 2 | 2 | 0 | 0 | 0 | 0 |
| `data/gaizao/gaizao_克圖格亞.json` | `uhtrpg-resource/1` | 5（D/C/B/A/S） | 10 | 10 | 0 | 0 | 0 | 0 |

欄位數：

- 兩檔頂層皆 11 個鍵：`schema,id,type,name,source,essence,prerequisite,oncePrice,summary,sections,notes`。
- 兩檔 sections 皆 2 個：`levels` → `features`（本批無技能樹，故無 `skills`；無其他全書規則段，故無 `prose`）。
- 每列 levels row 皆 9 個鍵：`level,label,price,pool,trees,traits,special,text,attributes`。
- 每個 features item 皆 4 個鍵：`name,level,rank,text`（無 `ref`）。
- 不死人：summary 0 字、feature 文字 21／112 字；克圖格亞：5 列 text 161／181／57／239／88 字，10 條 feature 逐條全文。

驗證結果（實際執行）：

```
PASS data/gaizao/gaizao_不死人.json {'name': '不死人', 'levels': 1, 'features': 2, 'skills': 0, 'attachments': 0, 'matrix': 0, 'prose': 0, 'children': 0, 'options': 0}
PASS data/gaizao/gaizao_克圖格亞.json {'name': '克圖格亞', 'levels': 5, 'features': 10, 'skills': 0, 'attachments': 0, 'matrix': 0, 'prose': 0, 'children': 0, 'options': 0}
files 2 bad 0
rendered D:\Codex\UHTRPG rulebook\reader\samples\gaizao_不死人.html … chars（成功）
rendered D:\Codex\UHTRPG rulebook\reader\samples\gaizao_克圖格亞.html … chars（成功）
```

自查（`work/rules-research/_GAIZAO_PILOT_A_verify.py` → `_GAIZAO_PILOT_A_verify.txt`）：

- trait→feature orphan **0**、feature→trait orphan **0**、rank mismatch **0**（兩檔）。
- 玩家 regex（summary／levels／traits／features／notes 全部字串，`ref` 不存在）：**0 命中**（兩檔）。
- 原文覆蓋：不死人 9 段、克圖格亞 47 段；**未對應 0 段**（詳下「原文對照方式」；不死人第二行「屬性：無」為已說明之例外）。
- 渲染頁無「其他特性」孤兒區塊。

## 二、原文對照方式

- `work/rules-research/_GAIZAO_PILOT_A_build.py` 直接呼叫 `R.parse_blocks` 取得原文 blocks，所有玩家文字**由 block 字串程式化去前綴／分段**後寫入，不經由 md-v2、不手抄改字；因此異體字（爲／着／羣等）、全形標點、數值間空格均保留原文。
- 只去掉欄位名前綴：`本質：`、`屬性：`、`價格：`、`能量池：`、`技能樹：`、`特性：`、`特殊：`、`描述：`，以及特性段首 `特性名：`。`價格：` 僅去除冒號後用於排版的一個空格（值仍為 `B+2000` 等）。
- 多段描述以 `\n\n` 連接（不死人「不死人的詛咒」兩段；克圖格亞 D／C 級各兩段描述）。
- md-v2 僅作完整性互證（正規化空白後逐 block 子字串比對：不死人 9/9、克圖格亞 47/47 段內容皆在 md-v2 中，未發現截短或漏段）。

### 不死人（9 段 → 欄位）

| 原文 block | 去向 |
|---|---|
| 不死人 | `name` |
| 本質：特異本質 | `essence` |
| 屬性：11點屬性，自由分配，最高不得超過 4 點 | `levels[0].attributes`；並作為 feature「自由屬性分配」全文（原文無獨立特性詳述，見取捨 2） |
| 價格： B+2000 | `oncePrice`、`levels[0].price`（值 `B+2000`） |
| 屬性：無 | 未入欄（屬性欄只收一個字串；見取捨 1） |
| 特性：自由屬性分配，不死人的詛咒（三特性） | `traits`：自由屬性分配（無）、不死人的詛咒（三特性） |
| 特殊：一次性改造額外獲得兩個特性， 由於沒有技能樹，額外獲得3個特性 | `levels[0].special`（保留原文逗號後空格） |
| 不死人的詛咒：你獲得構裝體特性，… | feature「不死人的詛咒」第 1 段（去「名：」） |
| 你不再視爲活着，… | feature「不死人的詛咒」第 2 段（`\n\n` 連接） |

level=`一次性`、label=`一次性改造`（原文「一次性改造」字樣取自特殊行）、`pool=null`、`trees=[]`、`text=null`。

### 克圖格亞（47 段 → 欄位）

| 級 | 原文 block 範圍 | 去向 |
|---|---|---|
| D | 1–14 | 1 name、2 essence；3 級頭（`D 級：炎之精，克圖格亞的火焰造物`）→ level D／label `D 級`／級首引文入 row.text 首段；4–8 → price `D+500`、attributes `風度 +2 ，感知 +2`、pool `魔力`、traits 4 項、special；9–10 → row.text（去「描述：」、兩段 `\n\n`）；11–14 → D 級 4 條 features 全文 |
| C | 15–22 | 15 級頭（`C 級：炎之精，弗塔古亞的火焰吸血鬼`）；16–19 → price `C+1000`、attributes `風度 +3 ，感知 +3`、traits 元素生物（三特性）、special；20–21 → row.text；22 → feature 元素生物 |
| B | 23–30 | 23 級頭（`B 級：弗塔古亞，克圖格亞的大祭司`）；24–28 → price `B+2000`、attributes、traits 冰焰（三特性）、trees（原文 `技能樹：無` → []）、special；29 → row.text；30 → feature 冰焰 |
| A | 31–37 | 31 級頭（`A 級：極圈之神，阿弗姆·扎`）；32–35 → price `A+4000`、attributes、traits 火焰化身（三特性）、special；36 → row.text；37 → feature 火焰化身 |
| S | 38–47 | 38 級頭（`S 級：居於火焰者，克圖格亞`）；39–43 → price `S+8000`、attributes、traits 爆燃者／居於火焰者／舊日的支配者、trees（原文 `技能樹：無` → []）、special；44 → row.text；45–47 → S 級 3 條 features 全文 |

- 每級 row.text = 級首引文 + `\n\n` + 「描述：」全文（去前綴、多段 `\n\n`）；屬性、能量池、技能樹、特性、特殊均不重複塞入 text。
- features 共 10 條（D 4、C 1、B 1、A 1、S 3），每條去「特性名：」前綴、取該 block 全文；rank 依同級 traits 括號標記，「無」標記者與 S 級無標記者填 `無`。
- label 保留原文「D 級」等字間空格；`level` 用 `D/C/B/A/S`。

## 三、缺漏／異文／取捨／疑點

### 不死人

1. **兩個「屬性：」行**：第一行 `屬性：11點屬性，自由分配，最高不得超過 4 點` 放 `levels[0].attributes`；第二行 `屬性：無` 未對應到任何欄位（schema 的 attributes 只容一個字串，且原文只有這一句「無」，沒有可另立的規則）。`pool=null`，未推測它是能量池或技能樹欄；`trees=[]` 另有特殊行「沒有技能樹」佐證。此為覆蓋自查中唯一 documented exception，對 traits／text 無影響。
2. **「自由屬性分配」無獨立特性詳述**：原文只在「特性：」行列名，沒有「自由屬性分配：……」段落。為達成 trait↔feature orphan 0 且不捏造文字，feature.text 採原文屬性行內容 `11點屬性，自由分配，最高不得超過 4 點`（與 `attributes` 同一原文句；比照 `doujutsu_黑與白之瞳` 既有做法）。rank 無標記 → `無`。若維護端不接受以屬性規則充當特性全文，需另行裁定。
3. **summary 為空字串**：原文沒有全書總描述；唯一敘事段是特性「不死人的詛咒」，已完整放進 feature，不以特性文字充 summary（避免重複與誤導）。既有 title JSON 也有 24 檔 summary 為空字串的先例。
4. **一次性**：原文無等級軸、無「描述：」行 → level/label 用 `一次性`／`一次性改造`，`text=null`；price 與 oncePrice 皆原文 `B+2000`；特殊行原文逗號後空格保留。無技能樹故不建 skills；無其他全書規則故不建 prose。
5. **prerequisite=null**：原文無「前提：」行。`ref` 省略（無 REG、無頁碼）。

### 克圖格亞

1. **級首引文**：`炎之精，克圖格亞的火焰造物`（D）及 C/B/A/S 各級同位置的引文（`炎之精，弗塔古亞的火焰吸血鬼`／`弗塔古亞，克圖格亞的大祭司`／`極圈之神，阿弗姆·扎`／`居於火焰者，克圖格亞`）均未漏，放在該級 `row.text` 的第一段（`\n\n` 後接「描述：」全文）。`label` 仍只作 `D 級` 等；若維護端偏好把引文放 label，可再移動，本文已確保玩家文字不遺失。
2. **能量池**：只有 D 級原文有 `能量池：魔力` → D `pool="魔力"`；C/B/A/S 原文無能量池行 → `null`，未自行沿用到後級（是否應沿用在原文本無明文，留疑點）。
3. **技能樹**：B、S 級原文明確 `技能樹：無`；D、C、A 級無此欄；各級特殊行皆說明沒有技能樹 → 全部 `trees=[]`，不建 skills section。
4. **rank**：D：意志施法 `雙特性`、外神信仰 `負特性`、蜂巢式集體意志與高溫之體 `無`；C 元素生物 `三特性`；B 冰焰 `三特性`；A 火焰化身 `三特性`；S 三特性名單原文**沒有**括號標記 → 全部 `無`（未自行把「三個名稱」寫成「三特性」）。全部與同名同級 feature 一致。
5. **D 級咒文換行**：原文 block 在 `nafh ` 後、`Ia ！ ` 後各有一個 `\r\n`；本 JSON 照原文保留這兩個 `\r\n`（渲染時各自成段），未改為空格。其餘字詞／標點／空格照原文。
6. **summary 為空字串、oncePrice=null**：原文無全書總描述（級首引文屬各級，不入 summary）；本改造有 D–S 分級價格，無一次性總價。prerequisite=null（無「前提：」行）；`ref` 省略。
7. **屬性字串**：依原文 `風度 +2 ，感知 +2` 等（保留加號前後與全形逗號前後空格），不重排、不加「屬性：」前綴；由 renderer 自行加欄位標籤。

## 四、md-v2 與原文 blocks 差異

比對方法：正規化空白後，逐 block 檢查全文是否為 md-v2 的子字串；另逐行比對僅差空白者。結果：**md-v2 無截短、無漏段**（不死人 9/9、克圖格亞 47/47 段內容皆在）；差異全為排版空白或標題拆行：

| 檔 | 原文 blocks | md-v2 | 影響 |
|---|---|---|---|
| 不死人 | `價格： B+2000`（冒號後有空格） | `價格：B+2000` | 僅排版；本 JSON 值 `B+2000` |
| 不死人 | 「不死人的詛咒：…影響。」與「你不再視爲活着…」為兩個 block | 兩句以單一換行相接（無空行）；md-v2 以 `## 不死人的詛咒` 為標題 | 無缺字；本 JSON 依 block 分段為 `\n\n` |
| 克圖格亞 | `價格： D+500` 等 D/C/B/A 冒號後有空格（S 無） | 冒號後空格被去 | 僅排版 |
| 克圖格亞 | `特性： 元素生物 （三特性）`、`特性： 冰焰（三特性）` 冒號後有空格 | `特性：元素生物 （三特性）`、`特性：冰焰（三特性）` | 僅排版；trait 名／rank 解析一致 |
| 克圖格亞 | `D 級：炎之精，克圖格亞的火焰造物` 等同 block 為「級＋冒號＋引文」一行 | 拆成 `## D 級` 標題＋下一行引文 | 無缺字；本 JSON 將引文收入 row.text |
| 克圖格亞 | D 級咒文內含兩個 `\r\n` | 兩個 `\r\n` 改成單一空格 | 僅換行／空格差異；字詞標點不變 |
| 兩檔 | 無「來源」行 | md-v2 頂部有「> 來源：…」 | md-v2 後設資料，非原文玩家文字，不收入 JSON |

另外，md-v2 中 `## 特性名` 標題是把原文 `特性名：全文` 的欄名前綴提升為標題（原文特性段首前綴即該特性名）；正文沒有被壓縮或改寫。`技能樹：無` 只在 B、S 出現，兩來源一致。

## 五、執行記錄與輔助檔

- 撰寫／重建：`python work/rules-research/_GAIZAO_PILOT_A_build.py`
- 自查：`python work/rules-research/_GAIZAO_PILOT_A_verify.py`（輸出 `_GAIZAO_PILOT_A_verify.txt`）
- 官方驗證：`python build/check_resource_json.py data/gaizao/gaizao_不死人.json data/gaizao/gaizao_克圖格亞.json`（PASS）
- 渲染：`python build/render_resource.py data/gaizao/gaizao_不死人.json data/gaizao/gaizao_克圖格亞.json`（成功；輸出 `reader/samples/gaizao_不死人.html`、`reader/samples/gaizao_克圖格亞.html`）
- 其他：`_gaizao_blocks.json`、`_gaizao_md_diff.txt`、`_gaizao_md_wsdiff.txt`、`_gaizao_counts.txt` 為本次研究/比對暫存。未改其他 JSON，未跑索引或站點腳本。

RESULT: ok
