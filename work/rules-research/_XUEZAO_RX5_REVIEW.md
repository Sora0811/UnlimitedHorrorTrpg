# 血統 X5 獨立覆核報告（RX5，14 檔）

- 範圍：`_XUEZAO_BATCHES.md` X5 名單 14 檔（亞斯加德神性武者、人魚、光明神、圓桌騎士、加百列、拉斐爾、沙利爾、米迦勒、天使之塵（總綱）、路西法、晨光之子、瓦爾基里、艾爾拉思天使轉生、草薙家族之不滅神焰血脈）。
- 方法：自寫腳本（`work/rules-research/_rx5_audit2.py`、`_rx5_audit3.py`，收尾已刪）重驗，未沿用 writer self-check。原文用 `build/rule_digest.parse_blocks('資源/血統/'+rel)`＋`parse_strays`（14 檔 strays 全 0）。
  1. 每個玩家文字欄（summary、levels 各欄、traits name/rank、features name/text/rank、skills 各欄、prose title/text）依 `\n\n` 切段、去欄位前綴，驗證是否為原文 block 子串（允許段內換行合併單空格）。
  2. 以「原文 block 由左至右」對 JSON 文字 token 做位置式貪心覆蓋（保留冒號以區分欄位前綴），每段列出殘餘；避免舊版 char-mark 假覆蓋。
  3. 每級欄位逐一分別回原文區段比對（價格/屬性/能量池/技能樹/特殊）；每個 skill 的 name/text/effect/meta 必須落在自身 heading 與下一 skill 之間；feature 不得吞下一 feature 標題。
  4. validate、orphan（同名同級同 rank 雙向）、重複、空 text、regex、ref、notes、頂層 schema/id/source 檢查。

## 總結

| 項目 | 結果 |
|---|---|
| validate `check_resource_json.py` | PASS 14/14（files 14 bad 0） |
| render `render_resource.py`（覆核後重跑） | rendered 14/14，samples 14/14 存在 |
| 原文保真 | PASS 14/14（非原文文字 0；僅頁標題/目錄本質/名單名稱等結構性差異，見下） |
| 原文覆蓋 | 1390 blocks＋0 strays；實際漏段 0（僅 4 檔 b1 頁標題殘餘，屬標題） |
| 結構 orphan（同名同級同 rank 雙向） | 0；traits 213＝features 213；重複 0；features text 全非空 |
| skills 區段歸屬 | 44 技能全數落在自身原文區段；無誤吃下一技能標題/漏段；meta 與原文價/動作/能耗/射程/範圍/目標/持續/前提一致 |
| levels 區段歸屬 | 62 級全部欄位/特性落在該級原文區段；「無」→null 正確 |
| 玩家 regex（§/pN/待裁定/原文疑誤/原文無此欄/自檢/段號/節錄/REG） | 0（raw JSON 亦 0） |
| `ref` 欄 | 0（全 JSON scan） |
| `notes` | [] 14/14 |
| 確認錯誤數 | **0**（無 JSON 需修改） |

- 合計：levels 62、traits 213、features 213、skills 44、prose 8、attachments 0、blocks 1390、strays 0。

## 每檔結果

| id | blocks | L/F/S/P/A | 保真 | 覆蓋 | 結構 | 衛生 |
|---|---|---|---|---|---|---|
| bloodline_亞斯加德神性武者 | 61 | 5/14/0/0/0 | PASS | PASS（b1 標題） | PASS | PASS |
| bloodline_人魚 | 176 | 5/15/10/1/0 | PASS | PASS（b1 標題） | PASS | PASS |
| bloodline_光明神 | 48 | 5/19/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_圓桌騎士 | 313 | 5/19/24/2/0 | PASS | PASS（b1 標題） | PASS | PASS |
| bloodline_加百列 | 109 | 5/19/0/0/0 | PASS | PASS（b1 標題，名稱依名單） | PASS | PASS |
| bloodline_拉斐爾 | 96 | 5/19/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_沙利爾 | 113 | 5/23/0/1/0 | PASS | PASS | PASS | PASS |
| bloodline_米迦勒 | 91 | 5/18/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_天使之塵_總綱 | 11 | 0/0/0/1/0 | PASS | PASS | PASS | PASS |
| bloodline_路西法 | 91 | 5/18/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_晨光之子 | 44 | 4/12/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_瓦爾基里 | 37 | 4/9/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_艾爾拉思天使轉生 | 58 | 5/19/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_草薙家族之不滅神焰血脈 | 142 | 4/9/10/3/0 | PASS | PASS | PASS | PASS |

## 非原文但屬結構性／已披露（不改，非錯誤）

1. **b1 頁標題**：4 檔殘餘為亞斯加德「亞斯加德神性武者血統」、人魚「人魚血統」、圓桌「圓桌騎士變化」、加百列「加百利」；均為頁標題，JSON 無玩家標題欄，top-level `name` 依名單（加百列 b1 原文作「加百利」，摘要內文保留「加百利」原文）。總綱 b1「天使之塵（修正版）」由 prose.title 承載；其餘 b1 與 name 相同或為 name＋「血統／變化」。
2. **essence 依目錄補填**（原文本質欄缺失）：亞斯加德、圓桌、天使之塵 6 檔（5 分檔＋總綱）填「光明生物」；其餘取原文（人魚/光明神/晨光之子/瓦爾基里/草薙「魔幻本質」、艾爾拉思「光明生物」）。common brief 明允。
3. **CRLF 合併單空格**（writer 已披露）：圓桌 blocks 17、19、35、48、63；草薙 blocks 21、24、37、89、130。核對後僅排版換行合併，無改字。
4. **結構標題**：`主體等級`、`特性詳述` 為通用標題；技能樹／prose 標題取自原文 heading（人魚、圓桌、草薙、沙利爾「特殊」、總綱「天使之塵（修正版）」）。

## 人工抽看高風險檔

- **圓桌騎士**：D 特性行以空白分隔（B7 原文就無逗號）者依同級詳述切為 戰鬥如勇氣／盔甲大師／騎士七藝／光明生物／謙卑，無漏 trait；C 特性行同樣無逗號已切 3 項。D 圓桌勇氣無「效果」段，`text` 保留 b82–83「被動…此能力可多次購買…」，`effect:null`（與原文一致）。每個 tier 只有一行共通價（D+500/C+1000/B+2000/A+4000/S+8000），writer 套用到該 tier 每技能，`level` 依價推得，與同檔 A 段另有 AA+6000 的慣例一致。「怒氣」prose 取 b72–77（含 b77 特殊句）；「真容」preamble 取 b234（b233 為 heading）；A 段 4 技能、S 段 2 技能皆歸屬正確，`分類：真容` 進 `note`。
- **草薙**：4 級（無 S）；D/C/B/A 全部 `price:null`（原文各級無價格行），C 起無能量池、無特殊。（**CC 價**）技能原文 `CC+1500`、`CC+3000`×2，JSON `price` 逐字保留，`level` 記「CC」、`AA+6000` 記「AA」（由價格推導，matching writer 慣例）；`CC` 不在 brief 的級別舉例，屬下方疑點，未改。C 樹首招「外式轟斧陽」價 D+500、level D（原文即以 D 價列於 C 樹）；技能 10 項皆對上原文。超必殺技/MAX 超必殺技為 prose（title 超必殺技 text `B+2000`；title MAX 超必殺技 text `A+4000（每次發動耗費 2 點意志）`），未吞 A 技能。`技能樹：開啓 C 級草雉流古武術` 照原文「雉」，技能 section title 照 b31「薙」。
- **加百列**：`name` 依名單「加百列」，b1/摘要保留「加百利」；D 天使降臨 feature text 內含「黃銅號角」法器子段（本質：魔幻本質／分類：法器（號角）／鼓舞士氣…），A 至高之力 text 內含「復活號角」規格（整輪動作、消耗 5 點意志力、範圍 3 公里、目標、持續 7 輪、描述、效果）；依「feature.text＝原文全文」保留，未拆欄。無獨立 skill/attachment。
- **瓦爾基里**：原文各級確實只有價格行（b9 D+600、b17 C+1200、b24 B+3600、b31 A+7200）而無級名；writer 以價格行作 `label`、`level` 由價推得、`price` 同值，已披露且忠實；各級屬性/特性/特殊逐字吻合；D 特殊「由於沒有無能量池…」保留原文字（原文如此）。
- **天使之塵（總綱）**：無 levels/features/skills，只有 prose＋summary；summary＝b2–b10（總綱敘事），prose＝b11（崇拜天使選擇規則），prose title 取 b1「天使之塵（修正版）」；`name` 依名單「天使之塵（總綱）」，`essence` 補光明生物。
- **光明神**：各級 label 保留原文級名長句（D「或許曾經我也是正義的」等）；C/B/A 原文「描述：無」→ `text:"無"`（原文如此，非誤吃）；屬性自由分配 feature.text 用各級 `attributes` 屬性句（無 `屬性自由分配：` 詳述）。
- **艾爾拉思天使轉生**：D–S 五級齊；attribute 自由分配類 trait（自由屬性分配／全屬性自由分配／全自由屬性分配）feature.text 用該級 `attributes`；b8「這是一個信仰導向的能力。」位於 D 級 heading 前，writer 放入 summary（見疑點 4），未誤入其他段。

## 灰色取捨／遺留疑點（未改，僅列）

1. **草薙 CC／AA level**：`CC+1500`／`CC+3000` → skill `level:"CC"`、`AA+6000` → `level:"AA"`；若下游以 level 列舉（限 D/C/B/A/S/AA）過濾，`CC` 可能需要映成 C 或自訂；價格本身正確，且有其他資源以價格推導 level 的先例。未改。
2. **天使之塵 法器／至高能力未拆附件或技能**：黃銅號角（加百列 D）、真本聖經（拉斐爾 D）、各檔 A 至高之力內的至高能力（復活號角／生命禮讚／終極審判／戰爭之吼／晨星閃耀）皆嵌在 feature.text；原文明確隸屬該 feature 詳述，拆出會改變欄位歸屬，保持現狀並列疑點。
3. **無獨立詳述 trait**：沙利爾 B/A/S「邪眼之力（負特性）」原文無獨立詳述（僅 C 有），feature.text＝「邪眼之力」；光明神/艾爾拉思之「屬性自由分配」等 text＝屬性句；天使之塵「信徒」「光明生物」等 text＝trait 名；屬 review brief 允許的 fallback，未改。
4. **艾爾拉思 b8**：句子疑似「信仰導向」trait 說明，但位於 preamble（D 級前）；現放 summary，屬性/特行 fallback 為 trait 名。原文無 `信仰導向：` 標題，維持現狀。
5. **trait 名 vs 詳述名**：亞斯加德 C「瓦爾希里亞之珍饈」↔詳述「瓦爾希里亞珍饈」、A「提升勇者之路」↔「勇者之路」；圓桌 C/B/A「提升特性 - 高傲決鬥者」、S「提升特性 - 傲決鬥者」↔「高傲決鬥者」。feature.name 用 trait 行原文（review brief 指定），orphan 0。
6. **草薙「超必殺技：B+2000」、MAX 行**：B+2000 與 A+4000 的標題價格行放 prose（title 超必殺技/Max 超必殺技），同價也出現在各技能 `price`；原文此兩行為區段標題＋價格，未拆成欄位屬灰色。
7. **說明行進 summary 的取捨**：晨光之子 summary＝b3+b4；瓦爾基里 summary＝b2（副標）＋b4（去「描述：」）＋b5–8；艾爾拉思 summary＝b2–8；亞斯加德 summary＝b2。均為原文子串，僅整併範圍選擇，無改字。

## 修正與重跑

- 確認錯誤 0 → **未修改任何 `data/bloodline/*.json`**。
- 重跑：`check_resource_json.py` PASS 14/14；`render_resource.py` rendered 14/14（samples 已更新）；`_rx5_audit2.py` 僅剩 4 個 b1 標題殘餘＋11 個 feature 內子段標籤（皆屬上述可接受項），無 FIDELITY/PREFIX-FEATNAME/ORPHAN/DUP/REGEX/KEY/NOTES。

**RESULT: ok — X5 14/14 檔 PASS，確認錯誤 0，未改檔；疑點如上（CC level、feature 內法器/至高能力未拆等）。**
