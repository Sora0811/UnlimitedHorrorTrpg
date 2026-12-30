# 物品 R2 覆核報告 — RW1（21 檔）

範圍：pilot 6 檔＋W1 8 檔＋W2 7 檔（名單依 `_WUPIN_REMAIN_BATCHES.md` 與 pilot 名單）。
原文權威：`R.parse_blocks`＋`R.parse_strays`；md-v2 僅作 `###`／對照。
結果：**21/21 PASS**；**423 items／1044 abilities／4019 blocks＋3 strays**。
確認錯誤 **1 件已修**；未修正的確認錯誤 **0**；疑義見下。

## 方法（獨立腳本）

- 逐檔重跑原文 blocks/strays、md-v2 headings、JSON 三方的全量對照。
- 玩家文字（name／essence／price／category／size／prerequisite／stats.v／text／abilities.text／prose／matrix 格）逐段去空白回查原文子串；反向以 JSON 內容遮罩原文，檢查未覆蓋內容。
- item 數以原文條目邊界核對；md-v2 的假漏 `##` 與 `###` 逐項分類（見末節）。
- 所有 abilities.name 回查原文字段標籤或 md heading；所有 stats.k 回查原文欄位標籤（唯一例外見疑義 1）。
- 檢查 stats 核心欄位禁令、price 欄位來源、level／price 前綴一致、regex、ref、notes、schema/type、matrix 尺寸。
- 原文覆蓋：4019/4019 blocks、3/3 strays 有去處；僅 `====` 裝飾分隔線無去處（非內容）。
- md-v2 僅用於互證；作者採用的例外均記於報告，未以 md 假標題改壞原文。

## 每檔結果

| # | id | items | abilities | blocks / strays | md h3+ | check | render | 自有audit |
|---|---|---:|---:|---:|---:|---|---|---|
| 1 | wupin_特異本質_D級武器 | 30 | 74 | 347 / 0 | 74 | PASS | rendered | 0 issues |
| 2 | wupin_魔幻本質_D級武器 | 43 | 75 | 432 / 0 | 75 | PASS | rendered | 0 issues（修後） |
| 3 | wupin_科技本質_D級系列武器_D級步槍系列 | 9 | 20 | 108 / 0 | 20 | PASS | rendered | 0 issues |
| 4 | wupin_防具_科技輕甲 | 15 | 60 | 177 / 1 | 60 | PASS | rendered | 0 issues |
| 5 | wupin_載具_D級機械類載具 | 23 | 105 | 311 / 1 | 139 | PASS | rendered | 0 issues |
| 6 | wupin_物品附魔與改造_物品改造 | 50 | 102 | 316 / 0 | 103 | PASS | rendered | 0 issues |
| 7 | wupin_劇情物品_劇情物品 | 81 | 52 | 317 / 0 | 137 | PASS | rendered | 0 issues |
| 8 | wupin_物品附魔與改造_基礎附魔 | 3 | 0 | 126 / 0 | 5 | PASS | rendered | 0 issues |
| 9 | wupin_物品附魔與改造_材質改造 | 5 | 28 | 60 / 0 | 28 | PASS | rendered | 0 issues |
| 10 | wupin_物品附魔與改造_特殊附魔 | 11 | 53 | 148 / 0 | 54 | PASS | rendered | 0 issues |
| 11 | wupin_特異本質_A級以上武器 | 5 | 20 | 63 / 0 | 20 | PASS | rendered | 0 issues |
| 12 | wupin_特異本質_A級以上輔助物品 | 2 | 4 | 17 / 0 | 3 | PASS | rendered | 0 issues |
| 13 | wupin_特異本質_B級武器 | 18 | 71 | 235 / 0 | 70 | PASS | rendered | 0 issues |
| 14 | wupin_特異本質_B級輔助物品 | 14 | 56 | 133 / 0 | 39 | PASS | rendered | 0 issues |
| 15 | wupin_特異本質_C級武器 | 45 | 125 | 499 / 0 | 130 | PASS | rendered | 0 issues |
| 16 | wupin_特異本質_C級輔助物品 | 11 | 32 | 96 / 0 | 32 | PASS | rendered | 0 issues |
| 17 | wupin_特異本質_D級輔助物品 | 26 | 65 | 241 / 1 | 65 | PASS | rendered | 0 issues |
| 18 | wupin_特異本質_帝具系列 | 18 | 54 | 215 / 0 | 56 | PASS | rendered | 0 issues |
| 19 | wupin_特異本質_成長武器 | 5 | 27 | 80 / 0 | 28 | PASS | rendered | 0 issues |
| 20 | wupin_特異本質_手錶插件 | 8 | 14 | 71 / 0 | 14 | PASS | rendered | 0 issues |
| 21 | wupin_特異本質_概念武裝 | 1 | 7 | 27 / 0 | 0 | PASS | rendered | 0 issues |
| **合計** | **21 檔** | **423** | **1044** | **4019 / 3** | **1152** | **21 PASS** | **21 rendered** | **0 failing** |

## 已修問題（1）

1. **`wupin_魔幻本質_D級武器`／「警惕」：價格漏入 text。**
   - 證據：原文 block 42 為 `價格； D+500`（分號為原文誤植）；原 JSON `price:null`、`level:null`，同句留在 `text`。
   - 修正（最小）：`price:"D+500"`、`level:"D"`；`text` 移除該價格行，只留描述。
   - 依據：同頁／同批的 `本質；`、`描述；` 已按欄位解析；此處為直接原文價格，非推導。
   - 檔案：`data/wupin/wupin_魔幻本質_D級武器.json`（已重 render sample）。

## 未修疑義（不改）

1. **劇情物品 `出自`：** 79 件的 `stats.k="出自"` 來自標題括號 `（出自…）`，不是原文獨立欄位前綴。這是 W1 既有結構化慣例；保留不改，若嚴格要求 `stats.k` 必為原文字段名，需全批統一改存 `note`／text。
2. **`特殊專長 - 追翼傳承 1`：** 位於魔幻 D 武器頁，但內容更像追翼弓箭的專長條目；md-v2 亦作 `##`，故保留為 1 item，無價格。
3. **載具／物品改造的標題內價格與前綴：** 載具多數 price 來自標題行（如 `熱氣球 1 分`），物品改造「重量級」原文題名為 `武器改造：重量級`，名稱去掉前綴。均為原文直接值、未推導，但非 `價格：` 或完整原標題。
4. **`wupin_特異本質_手錶插件`／「主神手錶幻化附魔」的 `效果`：** 原文 p8、p9 兩段在 stats.v 中以單一空格接合；各段文本保真，但段落分隔非 `\n\n`。保留不改。
5. **其餘：** 部分 abilities.text 保留升級／子件內的 `價格：`、`分類：` 等字樣（如 IXA、魔力彈系統），屬原文能力內文字；未提升為頂層欄位，也未改字。

## md-v2 `###`／`##` 對照差異（均已核對原文）

- `載具_D級機械類載具`：md h3+ 139，JSON 105。差額為 35 個技術欄位標籤（成員／動力／裝甲值…）與 `附加裝置`（原文子標題，JSON 補為 ability）；非漏能力。
- `劇情物品`：md h3+ 137，JSON 52。77 個是物品標題、10 個是 `解讀前置條件`／`解讀DC` 欄位；JSON 另補原文能力 `草薙劍（天叢雲劍）`、`八咫鏡`。
- `物品改造`：md h3+ 103，JSON 102；差 1 為 `武器改造` 包裝標題（非能力）。items 50 已涵蓋 md 漏標的 `大口徑`、`重量級`、`演算槍炮『Smart Weapon』`。
- `基礎附魔`：md h3+ 5，JSON abilities 0；3 個是物品標題，`子彈類`／`炮彈類` 是 prose 小標。兩張規則表共 9×5＋10×4 格，已逐格驗證。
- `C級武器`：md h3+ 130，JSON 125；差額為 `野獸切割刀本質` 與 4 個誤成標題的軸值（特殊屬性／裝甲值／基礎防禦值／操縱範圍）。
- `帝具系列`：md h3+ 56，JSON 54；`帝具使的命運` 為 prose，`脅迫5（咆哮）` 折行內容留在百臂巨人 ability text。
- `成長武器`：md h3+ 28，JSON 27；`基礎屬性` 是 stats。其他 JSON-only 補項（如 `全技能3，全專業`、`絕不離開`、概念武裝 7 個 md `##`）均能在原文欄位／標題定位。
- `魔幻D`、`C級武器`、`B級武器`、`B級輔助物品`、`D級輔助物品`、`手錶插件` 的 item 數高於 md `##`，分別補回 `鳳翅鎦金钂`／`冥火之牙`／`名器·搖光槍`、`20mm 大口徑手槍彈`／`野獸切割刀`、`SCP ― 668 …`／`萬用導彈發射筒`、福娃 6 件、`精靈球/超級球/特級球/究極球`、`夜笠`、`雙手高舉徽章`、`主神腕錶用插件・存儲空間 RANK ― D` 等原文獨立條目；亦已排除 md 假 `##`。

## 驗證

- `python -X utf8 build/check_resource_json.py`（21 檔）→ **21/21 PASS**。
- `python -X utf8 build/render_resource.py`（21 檔）→ **21/21 rendered**，samples 已更新。
- 自查：玩家 regex 0；`ref` key 0；`notes []`；stats 核心欄位 0；item／ability／prose／matrix 名稱與原文回查 0 fail；price 不在原文 0；level 與 price 前綴不一致 0；abilities.name 無法回查 0。
- 範圍內未改 scripts、其他批次、索引／站點腳本；未留下臨時腳本。
- 唯一 JSON 內容修正：`wupin_魔幻本質_D級武器`；其餘 samples 僅重 render。
