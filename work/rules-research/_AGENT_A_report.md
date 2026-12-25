# Agent A 報告：CO指揮官／戰士／九劍宗師

產出：

- `data/title/title_CO指揮官.json` → `reader/samples/title_CO指揮官.html`
- `data/title/title_戰士.json` → `reader/samples/title_戰士.html`
- `data/title/title_九劍宗師.json` → `reader/samples/title_九劍宗師.html`

轉換腳本：`work/rules-research/_AGENT_A_build.py`（REG 結構＋原文逐段；可重跑）。
驗證：`python build/check_resource_json.py` 三檔皆 **PASS**（files 3 bad 0）。

## 數量

| 稱號 | levels | features | skills | 其他 |
|---|---|---|---|---|
| CO指揮官 | 28（主體 5＋風格 23） | 0 | 0 | matrix 1、prose 1、attachments 0 |
| 戰士 | 6（3 路線×D/C） | 17 | 27（4 樹） | prose 3、attachments 1 |
| 九劍宗師 | 15（3 分支×D–S） | 35 | 120（9 派） | prose 2 |

## 分支呈現

### CO指揮官
- 主體 `levels`：D／C／B／A／AA（價格依 REG §2 價表；原文等級區塊無「價格：」欄，REG 已登錄）。
- 第二個 `levels`「CO 風格（陣營分支）」：`branch`＝5 陣營（紅色恆星…黑洞軍團），`label`＝風格名，`price`＝原始逐階成長價（D+500／DD+1000／C+2000／B+3000；死亡隕石、末日閃電為 A、B+3000），`text`＝全風格條文（被動＋CO POWER＋SUPER POWER，含 pN+k 游離段）。
- `matrix`「CO 等級→風格上限矩陣」：等級／可擁有風格數／陣營上限／起效規則／星槽與能力。
- 風格總則（p21）與主體互斥／切換規則放在 `prose` 與主體等級條文。原文明文可購買多個風格（非一次性擇一），故用 `levels.branch`＋matrix，不用 options。

### 戰士
- `levels`「路線等級」：`branch`＝防護戰／武器戰／狂暴戰；每路線 D、C 各一列。`pool`（D 怒火）、`trees`、`traits`、D 級 `text` 依原文；C 級原文無描述與價格 → `text`/`price` null。
- 三選一不得變更、技能樹總則、怒火池全頁規則放 `prose`。
- `features` 17 項（16 名；武器大師、狂暴姿態同名不同級各列），名稱與 `levels[].traits` 完全一致；`rank` 照原文標記。
- `skills` 4 個 section（通用／防護戰／武器戰／狂暴戰），item `branch` 為樹名。
- 風暴之錘（技能生成武器）另列 `attachments`，技能加 `produces`。破甲打擊名稱取自游離段 p103+1。

### 九劍宗師
- `levels`「路線分支等級」：`branch`＝軍道之劍／賢者之劍／天誅之劍，各 D–S 五列；`special`＝免費招式原文；`traits`＝該級具名能力；`price` null（原文無稱號等級價；招式價在 prose p7）。
- `features` 35 項：`name`＝原文能力名、`text`＝原文全文（含續段）、`ref` 為段號範圍。
- `skills` 9 個 section（鐵心、石龍、白鴉、漠風、鋼魂、暮日、虔心、虎爪、影手），`branch`＝流派；120 招全收，`text`＝原文引文、`effect`＝規則全文、`note`＝類型、`cost` null（原文無能耗欄）。
- 三分支三選一、信仰前提、招式準備、統一招式只能準備一次、架勢視為身法等放 `prose`「全頁規則」；分支引言放 `prose`「路線分支」。

## 無法判定／照原文保留

- **九劍宗師 feature level 對接**：renderer 的 featmap 只以 `(level, name)` 為鍵，三個分支 D 級都有「準備招式」「所知架勢」且文字不同（1+／4+／3+ 等），會互相覆蓋。為避免等級卡顯示錯誤內文，這 6 項的 `level` 記為「軍道之劍 D」等（另附 `branch`），落到 HTML「其他特性」區塊顯示；其餘 29 項保持標準等級字母，直接顯示於各分支等級卡。`name` 仍與 `levels[].traits` 完全一致。
- **九劍宗師**：分支配方「紅蓮之劍?改」「夢魘劍?青玉」「夢魘劍?金剛」的「?」照原文；龍攫原文無「發動時間」→ `action` null；正義之活力打擊原文無「目標」欄 → `target` null（REG 表填「單體生物」，本檔不另加原文沒有的欄位）；血光擊同段「耐力／體質」不一致照原文；「紅蓮之陣」D10 範圍重疊照原文。
- **九劍宗師**：各分支 D–S 無價格、能量池、描述欄；未以技能價回填稱號價（REG §7 #8）。
- **CO指揮官**：死亡隕石、末日閃電限稱號 A 級、B+3000、無法使用 TAG POWER、無 CO POWER；深海巨鯊與大地猛獸各有兩條 CO POWER 且無 SUPER POWER；這些皆照原文，未補列。冬日之花原文開頭「。」照錄。「兵貴神速」（游離段 p15+1，原文無風格歸屬）依頁面位置放入 A 級主體條文。主體等級價格依 REG §2 價表登錄（原文無「價格：」欄）。
- **戰士**：D／C 各級無稱號價格欄 → `price` null；C 級三分支無描述欄 → `text` null；C 級技能樹互開另一路線 D 級樹（循環互指）照原文；怒氣／怒火用字照原文。
- 未放任何 §7／原文疑誤／待裁定／「原文無此欄」字樣；原文錯字照錄。
