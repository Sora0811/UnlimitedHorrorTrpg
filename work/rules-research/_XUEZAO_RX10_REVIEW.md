# X10 血統批次獨立覆核（RX10，重跑）

- 範圍：X10 名單 18 檔現行 `data/bloodline/<id>.json`（不死者、四季契約、種族契約、仙靈技能樹（總綱）、通用契約、元素精靈、妖精仙子、歐葛饕餮、仙靈（總綱）、化龍祕術、喪屍、噬血狂襲吸血鬼、夜之君、乾枯大地、命運火焰、息吹暴風、天國神族（總綱）、荒狂電光），對應 `reader/samples/*.html`、writer 報告與原 blocks。
- 方法：自寫獨立腳本，對每檔重跑 `R.parse_blocks('資源/血統/'+rel)` 與 `R.parse_strays`；逐玩家文字段落反查原文子串，另做 block 覆蓋、欄位落層（levels 各級區間）、skill meta 與原文標籤配對、orphan/rank、重複、正則、ref、notes 檢查。未沿用 writer self-check。
- 日期：2026-12-28。RESULT：**ok（18/18 PASS；確認錯誤 4 項、3 檔，均已最小修正）**。

## 一、總覽（修後）

| 面向 | PASS | 結果 |
|---|---:|---|
| 原文保真 | 18/18 | 玩家文字 2627 段：2600 段原文精確子串、27 段僅段內換行合併（原文 CRLF／`<br>` → 單空格，均為原文；0 段非原文文字） |
| 原文覆蓋 | 18/18 | blocks 2745＋strays 5 全有去處；1 個頁面 H1 依「頁名標題」略（見下）；無規則內容漏段 |
| 結構 | 18/18 | levels 62、features 220、skills 162、attachments 6、prose 18；必填欄齊、features text 非空、trait→feature orphan 0、rank 不配對 0、feature 同名同級重複 0 |
| skills／meta | 18/18 | 162 條技能；非空 meta 值逐項與原文對應欄位標籤（動作/能耗/射程/範圍/目標/持續/先決/價格等）配對 0 失配；契約 80 條 price 全 null |
| 玩家衛生 | 18/18 | regex（`§`／`pN`／待裁定／原文疑誤／原文無此欄／自檢／段號／節錄）0；`REG` 亦 0；ref 欄 0；notes `[]` 18/18 |

- 官方檢查：`python build/check_resource_json.py` → **files 18 bad 0**（18/18 PASS）。
- 官方渲染：`python build/render_resource.py` → **rendered 18/18**；修正後的 sample 已更新。
- 原文游離段 5 段全收：不死者 `血之燼` → attachments；四季契約 `永夏：`、`暫冬：` → skills 分區標題；通用契約 `黑暗：`、`1 級：恐懼蔓延` → skills 分區／技能名。
- 覆蓋唯一腳本殘差：仙靈（總綱）p1 `仙靈血統（迷途者）` 為頁面 H1，JSON name 依名單為「仙靈（總綱）」；屬頁名標題，不輸出為玩家文字，非規則漏段。

## 二、確認錯誤與已修正（4 項／3 檔）

1. **四季契約｜skills prerequisite 保留欄位前綴「先決：」（3 條）**
   - 技能：怒火焚血（3 級，原文 p172）、正午的豔陽（3 級，p230）、女巫的直覺（1 級，p265）。
   - 原文 p172「先決：你的生命槽至少有 1 點已經被嚴重或惡性傷害填滿。」等；原 JSON prerequisite 值含「先決：」標籤，與同批其他 prerequisite 值（只存值）不一致。
   - 已只去前綴「先決：」，值逐字保留；未改任何字詞。
2. **種族契約｜skills prerequisite 保留欄位前綴「先決：」（2 條）**
   - 技能：岩石／蠻勇無雙（4 級，原文 p196）、岩石／復仇狂怒（5 級，p209）。
   - 原文 p196「先決：在使用此契約的同時，人物必須要誇耀自己的某項身體屬性。」等；同理已只去「先決：」。
3. **四季契約｜暫夏／汲取怒意：效果正文誤留在 text，effect 為 null**
   - 原文 p182 同一 block 內為 `描述：利用這個契約…打擊敵人。 \n 效果：你進行施法檢定，目標意志豁免…`；p183「這是一個影響心靈的效果。」、p184「每一個在此意志對抗中失敗的生物…」為後續效果。
   - 原 JSON 把「…。 效果：你進行施法檢定…」及 p183/p184 全放 text，effect 為 null，違反 text＝描述、effect＝效果。
   - 已依原文標籤拆分：text 只留描述；effect 收「你進行施法檢定…」＋p183＋p184（含原段間 `\n\n`），未改字；其餘 meta 不動。
4. **喪屍｜B 級 feature「不死生物」同級同名同文重複 3 條**
   - 原文 p71、p82、p92 三段皆為「不死生物：你獲得不死生物特性。」，分別對應 B 級力量／敏捷／耐力三路線；三列 traits 各自合法列「不死生物」。
   - features 不需各放一份完全相同的詳述；原 JSON 產生 3 個相同 (name=不死生物, level=B, rank=無, text 同文) 項目。已只刪去重複兩筆、保留首筆（features 41→39；levels 與三列 traits 不動）；同名同級重複 0、orphan 仍 0。

## 三、高風險檔人工抽看（修後）

- **仙靈技能樹（總綱）**：44 blocks，純 prose 3 段（特殊規則仙境／契約／教派），無 levels/features/skills；summary 空、essence 依目錄填黑暗生物；3 段小標與全文覆蓋完整。
- **仙靈（總綱）**：18 blocks；D 級 1 列、features 5、prose 1（C 級分支句）；summary 收 p2–p5 導言，H1 作頁名略；魔力汲取續段全文在內。
- **四季契約／種族契約／通用契約**：skills-only；四季 8 校×5＝40、種族 3×5＝15、通用 5×5＝25；school section 與 1–5 級齊；price 全 null；meta 標籤配對抽驗與全量 0 失配。四季「夏至的啓示」原文無「持續」欄 → duration null（非漏收）。
- **元素精靈／妖精仙子／歐葛饕餮**：各 C/B/A/S 4 列，levels 屬性/技能樹/特殊/描述均落在對應原文層區間；C/B 天賦選項（行動如風、大地之力…）層級正確，extra features 14/10/12 條；首段前置要求放 prerequisite（見疑點）。
- **天國神族 4 支（乾枯大地／命運火焰／息吹暴風／荒狂電光）**：各 5 列 D–S、13 features；skills 6/7/6/7；力量/耐力/敏捷/感知屬性列與原文對應；C 級「瘋狂之血」只作 trait 佔位（見疑點）；essence 填特異本質（見疑點）。
- **化龍祕術**：4 列、13 features；A 級「氣勢兇猛」詳述規則實際在 A 級特殊續文，已留在 row.text；feature text 為名稱佔位（見疑點）；D 黑暗生物亦為 trait 佔位。
- **不死者**：83 blocks＋1 stray；4 列、11 features、1 attachment（血之燼：p37–p83 共 47 blocks 規格全文＋stray 名「血之燼」）；A 級 trait「斬命之拳」對詳述「提升 - 斬命之拳」以 trait 名為 feature.name，正文完整。
- **荒狂電光**：155 blocks；5 列、13 features、7 skills；「雷神之杖」prerequisite「無月之雷雲」是原文技能引用，不是誤吃下一技能標題（腳本僅以同名字串提示，人工排除）。

## 四、未修疑點／結構取捨（不改）

1. **天國神族 4 支 essence**：原頁無「本質」；目錄路徑為黑暗生物，但同系列《天國神族（總綱）》p2 明載「本質：特異本質」，writer 四支統一填「特異本質」。嚴格按「原文無→目錄」會是黑暗生物；屬系列同源判定，保留並列疑點。
2. **元素精靈／妖精仙子／歐葛饕餮 prerequisite**：原頁 p1「你必須購買 D 級的換生靈纔可以購買本等級…」無「前提：」標籤，writer 將全文放入 prerequisite 而非 null。功能上是前置要求，但非原標籤欄位；未改。
3. **無獨立詳述的 placeholder features（text＝名稱）共 18 條**：仙靈（總綱）D 黑暗生物；化龍 D 黑暗生物、A 氣勢兇猛；喪屍 C/B/A 屬性突破上限、S 自由分配屬性／單項屬性突破；噬血 D/C/B 自由屬性分配、A/S 屬性自由分配；夜之君 S 單屬性突破上限；天國四支 C 瘋狂之血。均為原文 trait 有列但無獨立詳述段；規則句若存在（如化龍 A 氣勢兇猛）留在所屬 row.text，不補原文沒有的規則。
4. **features 多於 traits 共 38 條（原文有詳述、特性清單未列；未硬加 traits）**：元素精靈 14（C/B 天賦選項）、妖精仙子 10、歐葛饕餮 12、噬血 A 血液魔儲、夜之君 S 蒼血轉 化；writer 報告已列，保留。
5. **別名**：仙靈（總綱）trait/feature 名「幻象生靈」vs 原詳述小標「幻想生靈」；不死者 A trait「斬命之拳」vs 詳述「提升 - 斬命之拳」。依「trait 名為 feature.name」取 trait 名，正文照原文保留；腳本覆蓋以詳述正文核對無漏。
6. **通用契約「錯誤的步伐」**：原文用「影響：一個目標」（非「目標：」）；JSON target=null，該行留在 effect 開頭，未自行改欄或補值。屬原文欄位異名，保留疑點。
7. **喪屍分支 label**：C/B/A 力量／敏捷／耐力型與 S「暴君」label 由原文章節與分支名組合（如「C 級：力量型」「S 級：暴君」），row 另設 branch；屬多分支表示取捨，原文大段及各分支 trait/feature 均完整。
8. **噬血狂襲吸血鬼技能樹小標**：p87「吸血鬼異能」保留在 prose「技能樹」導言尾，skills 各 section 用原文下層級標題（D/C/B 級噬血狂襲吸血鬼、各級眷獸技能樹）；內容無漏，屬標題層級取捨。

## 五、修後複驗

- `check_resource_json.py`：18/18 PASS（files 18 bad 0）。
- `render_resource.py`：18/18 rendered；四季／種族 prerequisite 已不含「先決：」，四季「汲取怒意」效果句在 sample；喪屍 features 已去重。
- 獨立腳本重跑：保真 bad 0；覆蓋殘差僅上述 1 個頁面 H1；orphan trait→feature 0、feature→trait 38（列於疑點 4）；rank 不配對 0；skill meta 0；feature 同名同級重複 0；regex 0；ref 0；notes [] 18/18。
- 僅修改 3 個 X10 JSON（四季契約、種族契約、喪屍）與對應 18 個 samples（全部重 render），新增本報告；未改其他批次、scripts、索引或站點；臨時腳本與輸出已清理。

RESULT: ok｜18/18 PASS｜確認錯誤 4 項／3 檔已修；未修疑點 8 類列上。
