# 專長 R3 獨立覆核 — 全 130 檔

- 根目錄：`D:\Codex\UHTRPG rulebook`
- **RESULT: PASS — 130/130 檔；確認錯誤 0，JSON 修改 0。**
- 範圍：`data/specialty/` 全 130 檔＝建卡 5＋一般（互動 9、心智 7、生理 15）＋戰鬥 38＋輪迴隊 31＋超魔 25。
- 原文權威：另寫臨時腳本直接呼叫 `build.rule_digest.parse_blocks('資源/專長/<原檔>')` 與 `parse_strays`；未引用 writer build 結果當判準。
- 本輪沒有修改任何 `data/specialty/*.json`；僅重 render 全部 130 個 samples，並新增本報告。

## 全量計數與覆蓋

| 原檔 | 原文 blocks | 類別未入條目 | 條目 blocks | JSON 檔 | levels | prose sections |
|---|---:|---:|---:|---:|---:|---:|
| 建卡專長 | 41 | 4 | 37 | 5 | 11 | 2 |
| 互動系專長 | 70 | 0 | 70 | 9 | 25 | 1 |
| 心智系專長 | 49 | 0 | 49 | 7 | 22 | 2 |
| 生理系專長 | 113 | 0 | 113 | 15 | 37 | 1 |
| 超魔專長 | 61 | 7 | 54 | 25 | 0 | 25 |
| 戰鬥系專長 | 460 | 1 | 459 | 38 | 152 | 24 |
| 輪迴隊專長 | 308 | 5 | 303 | 31 | 95 | 13 |
| **合計** | **1102** | **17** | **1085** | **130** | **342** | **68** |

- 條目定位：以原文逐 block 起始名稱核對，130 個名稱各有唯一標題 block，順序與名稱皆對應；無缺檔、無多檔、無重複 id。
- 類別未入條目的 17 blocks＝15 個類別前言／一階組頭（建卡 4、超魔 5、戰鬥 1、輪迴 5）＋超魔 2 個跨條目的二／三階組頭；皆為類別結構，未複製進任何專長。
- 原文 coverage：1085/1085 條目 blocks 逐行有去處；`parse_strays` 7 原檔全為 **0**。
- 類別／子類別：建卡 5、一般互動 9、一般心智 7、一般生理 15、戰鬥 38、輪迴隊 31、超魔一階 12／二階 10／三階 3，全部 130/130 正確；一般與輪迴隊子類別 null 正確。
- `summary` 全空、`essence` 全 null、`notes` 全 []；TOP keys 完全一致。

## 保真／等級／價／結構

- 玩家文字：`prerequisite`、全部 342 個 level text、全部 prose text 逐段回查本篇原文；空白正規化後子串比對 **0 不符、0 警告**。原文合併 block（標題＋前提＋描述／級標題黏在一起、`====` 頁分隔線）已按結構拆讀，未漏正文。
- 覆蓋：逐行去除條名／標題範圍、`前提`／`先決條件`、`描述`／`效果`／`特殊` 等欄位前綴與級標題後，所有殘餘文字都在該檔玩家文字中；未覆蓋正文 0。
- 等級：原文逐級標題精確抽出 **342** 個；JSON level row 數、順序、級數字及 label 全一致。超魔 25 檔原文無分級標題，JSON 全為 prose，未造 levels；未依標題括號範圍補級。
- 價格：`oncePrice` 130/130 null；所有 level row `price` 342/342 null；無其他非 null price。全檔未新增 XP／專長點換算；`XP` 字樣僅 `語言` 2 處，屬原文既有文字。
- 結構：TOP 13 keys；sections 只含 levels／prose；row 的 `pool/special` null、`trees/traits` []、`price` null；無 `ref`。
- 衛生：玩家 regex **0**、`ref` 0、`notes` [] 130/130；無遺留腳本輸出字串。
- 原文 blocking：`check_resource_json.py` **PASS 130/130（files 130 bad 0）**；`render_resource.py` **rendered 130/130**；130 個 `reader/samples/specialty_*.html` 全數存在且非空、無多餘。

## R2 修正／補做逐項重驗

R2 報告列為已修 JSON 的項目：RS1 補 3 檔、其餘列 0；RS2 列 0。本輪皆重驗通過：

| 檔案 | 原文 blocks | 模態 | 關鍵驗證 |
|---|---:|---|---|
| `specialty_美麗陷阱` | 4/4 | levels 1 | 原文明示只有 2 級；label「2 級」、前提「需求傾城之貌 2 ，掩飾技能 3 級」保真；互動系。 |
| `specialty_悄無聲息` | 8/8 | levels 3 | 1／2／3 級級名「無聲無息／落葉無蹤／虛無縹緲」齊全；`先決條件：` 正確入 prerequisite；生理系。 |
| `specialty_賽車手` | 12/12 | levels 3 | 1／2／3 級級名齊全；p84 獨立「描述：」空前綴去除，各級描述與效果兩段皆保留；生理系。 |

- 三檔 sample 均存在；check 3/3 PASS、render 3/3 rendered。RS1 原 61 檔與 RS2 69 檔在全量重驗中同為 PASS，補做後無缺口。
- 修正未造成新問題；三檔價全 null、無 ref、notes []、regex 0、原文覆蓋無漏。

## 高風險抽看（皆 PASS）

- **特殊身份**：`levels = ["1","2","3","5"]`，無 4 級；5 段「特殊：」合為 prose，文字保留；未依標題（1~5）補造 4 級。
- **鋼鐵胃袋**：標題（2），原文實際只有「3 級：」，JSON 僅 1 列 level 3，未造 2 級。
- **雙武器戰鬥**：原文明示 1–5 級（含 5 級「雙武器狂舞」），5 列完整；未受標題（1~4）誤導。
- **強者炫招**：僅 1–2 級；2 級範例的「專長3級」照原文保留，未補造 3 級或改原文矛盾。
- **超魔高風險**：`強效`（標題與正文同 block，正文無漏）、`血之代償`（標題無冒號，prose 全文）、`血液超魔`（原文標題跨空白「血液超 魔」，正文完整）、`法術引導`（p46–54，8 段說明原文全收；級組頭未混入）、`完美`（三階，prose 與條件欄正確）。
- 另抽 `暗器大師`、`寰宇行者`、`劍擊 / 中華劍術`、`多武器戰鬥`、`無敵鐵拳` 等 R2 高風險，全部與原文明示級數、順序、類別相符。

## 遺留疑點（未改）

1. **完美前提的字面**：原文標題作「完美：必須有龍語施法」，沒有「前提」二字；JSON `prerequisite` 取「必須有龍語施法」，是沿用 R2 已載明的欄位慣例，語意未變。
2. **劍盾戰鬥 p206 尾部頁分隔雜訊**：原文結束為「…5DP專長加值。 = =====」，JSON 只保留句末「。」；此為轉檔頁分隔線（`=` 串）清除慣例，非正文漏字。
3. **R2 既有灰色慣例維持**：無級名標題尾冒號正規化（7 檔）、「前提：無」→ null、強者炫招原文級數自相矛盾、多武器戰鬥「特殊」依原文置前、超魔前提欄省去「前提」字樣、`血液超魔` 名與原文標題跨空白差異。以上皆未改；若要統一改字面，需另立全庫慣例。
4. **類別規則位置**：15 個類別前言與 2 個超魔跨條目組頭留在類別層，未複製進專長；與 brief 一致。

## Validation 摘要

```
audit: files=130; source_blocks=1102; entry_blocks=1085/1085; excluded_class_blocks=17; strays=0
       levels=342 (source=342; rows=342); prose_sections=68
       title/name/source=130/130; category/subcategory=130/130
       fidelity=0 fail/0 warn; order=0 fail; coverage=0 miss; level/label=0 fail
       oncePrice null 130/130; row.price null 342/342; ref=0; notes=[] 130/130; regex=0
check_resource_json.py: files 130 bad 0 (PASS)
render_resource.py: rendered 130/130; samples 130/130 present, no extra
R2 fixes: 美麗陷阱 / 悄無聲息 / 賽車手 3/3 PASS; R3 modifications=0
```
