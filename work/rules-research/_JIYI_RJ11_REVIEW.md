# RJ11 技藝批次 J11 獨立覆核報告

- 日期：2026-12-29。範圍：J11 名單 15 檔（`data/jiyi/jiyi_*.json`）、對應 `reader/samples/jiyi_*.html`、本報告。
- 原文權威：逐檔 `R.parse_blocks('資源/技藝/肉搏技藝/'+rel)`＋`R.parse_strays`（writer 報告 `_JIYI_J11_report.md` 僅作參考）。
- 方法：自寫臨時腳本（`work/rules-research/_rj11_*`，收尾已刪）全量重驗：所有玩家字串逐行回查原文（原始/CRLF 合併/AND flatten 三種 hay）、char-level block 覆蓋、skills 各技能原文區塊內 scope、levels 必填、traits↔features orphan/rank、同名重複、keysets、玩家 regex/ref/notes。人工抽看全部 15 檔之高風險點（CQC 價格、佈雷格利德空格＋拳套、八極拳分級價、友情九層、太極八勁、居合拳同名、廣播衍生招、心佛掌單 block、木葉升級、創作術式一次性）。

## 一、總結

- **RESULT: ok — 15/15 PASS（確認錯誤 0 檔／0 處；未修改任何 JSON）。**
- 保真 15/15 PASS；覆蓋 15/15 PASS；結構 15/15 PASS；玩家向衛生 15/15 PASS。
- 原文共 **477 blocks＋0 strays**；476 blocks 進玩家文字，1 block（友情破顏拳 block 2「類型：技藝」）依慣例不收入玩家資料（理由見二.2）；strays 0。
- JSON 統計：levels 14 rows、features 4、skills 87、prose 11、attachments 1。
- 官方檢查：`python build/check_resource_json.py` 15/15 PASS（bad 0）；`python build/render_resource.py` 15/15 rendered。

| # | id（省略 `jiyi_`） | blocks/strays | L/F/S/P/A | 保真 | 覆蓋 | 結構 | 衛生 |
|---|---|---:|---:|---|---|---|---|
| 1 | CQC格鬥技 | 17/0 | 0/0/2/0/0 | PASS | PASS | PASS | PASS |
| 2 | 佈雷格利德流血鬥術 | 72/0 | 0/0/5/1/1 | PASS | PASS | PASS | PASS |
| 3 | 八極拳 | 58/0 | 0/0/12/3/0 | PASS | PASS | PASS | PASS |
| 4 | 六合拳 | 18/0 | 0/0/5/0/0 | PASS | PASS | PASS | PASS |
| 5 | 制空圈 | 10/0 | 0/0/2/0/0 | PASS | PASS | PASS | PASS |
| 6 | 創作術式-睦月 | 30/0 | 0/0/3/1/0 | PASS | PASS | PASS | PASS |
| 7 | 勁柔拳 | 35/0 | 0/0/7/0/0 | PASS | PASS | PASS | PASS |
| 8 | 友情破顏拳 | 43/0 | 9/0/0/2/0 | PASS | PASS | PASS | PASS |
| 9 | 基礎拳法 | 17/0 | 0/0/5/1/0 | PASS | PASS | PASS | PASS |
| 10 | 太平拳 | 9/0 | 1/4/0/0/0 | PASS | PASS | PASS | PASS |
| 11 | 太極拳 | 62/0 | 4/0/17/1/0 | PASS | PASS | PASS | PASS |
| 12 | 居合拳 | 11/0 | 0/0/4/1/0 | PASS | PASS | PASS | PASS |
| 13 | 廣播體操殺人拳 | 62/0 | 0/0/10/0/0 | PASS | PASS | PASS | PASS |
| 14 | 心佛掌 | 1/0 | 0/0/7/1/0 | PASS | PASS | PASS | PASS |
| 15 | 木葉體術（忍術） | 32/0 | 0/0/8/0/0 | PASS | PASS | PASS | PASS |
| **合計** | 15 檔 | 477/0 | 14/4/87/11/1 | **15/15** | **15/15** | **15/15** | **15/15** |

## 二、逐項驗證

1. **保真（15/15 PASS）**：所有玩家文字（summary、essence/prerequisite/oncePrice、levels 各文字欄與 traits、features、skills 各文字欄、attachments、prose）逐行均為原文 block 子串（容許欄位前綴去皮、CRLF 合併單空格）。無改字、改標點、摘要、補寫。段內 CRLF 合併者：CQC blocks 3/11/13/15/17；基礎拳法 4/11；太極拳 6/11/18/25/46 等；勁柔拳 27；均僅將換行處合為單空格。玩家文字維持原文異體字/錯字/空格（如「肉博」「拌摔」「爲」「着」「 ， 」）。
2. **覆蓋（15/15 PASS）**：477 blocks 全有去處，strays 0。結構性/正常化佔位（非漏段）：
   - 頁名/標題：各檔 block 1；友情破顏拳 block 3「介紹」（summary 的原文小標）；標題綴字/審批標記不逐字收入。
   - 欄位前綴與分隔符：`價格：`、`前提：`、`動作：`、`能耗：`、`射程：`、`目標：`、`範圍：`、`持續：`、`效果：`、`描述：`、`特殊：`、`花費：`、`先決條件：`、`類型：` 等及環繞括號/冒號（如制空圈「（技能。需要…）」、居合拳「c 級：…（ 2000 ）」、友情「第一層（ 500 點）：」、太極八勁「（未標明的每項 D+600）」）。
   - 依規格「無」→null/保留：佈雷格利德能耗/範圍等 `無` 欄；創作術式目標/範圍同行其中一欄 `無`（jīyì 其他批次同慣例保留 `無`）。
   - 居合拳 blocks 1/8「（已批准）」為審批標記，writer 報告已披露，未收入玩家文字。
   - **友情破顏拳 block 2「類型：技藝」**：與 schema `type:"技藝"` 重複，依 J8 先例不收入；獨立掃 `data/jiyi/*.json` 全部 209 檔均無「類型：」玩家文字，判定為合理 drop（全批唯一未對應 block，已列明）。
3. **結構（15/15 PASS）**：check 15/15 PASS；頂層鍵一致（schema/id/type/name/source/essence/prerequisite/oncePrice/summary/sections/notes）；section keys 一致；skills 87 條全 16 欄、levels 14 rows 全 8 欄（level/label/price/pool/trees/traits/special/text）、features 4 條全 4 欄、attachments 1 條全 3 欄、prose 全 3 欄；無額外/缺漏鍵。traits↔features 僅太平拳 4↔4，雙向 orphan 0、同名同級同 rank「無」、features text 全非空。同名重複僅居合拳 3 條同名「居合拳」以 level C/B/A 區分（合規格）；同層無重複。所有 skill/feature/label/attachment 名稱均可在原頁 `page_flat` 找到。
4. **skills meta**：87 條 skills 之 action/cost/range/area/target/duration/prerequisite/price/effect/text 全部逐條回查，除以下分段群組宣告（見二.5）外均在**自身技能原文區塊 span 內**；scope 檢查 0 筆誤吃下一技能標題/誤接鄰技能內容。meta 對原文：`動作/施展時間`→action、`能耗/消耗/花費`→cost、`射程/範圍/目標/持續`、`前提/先決/要求/需要`→prerequisite、`分類`→note；原文無欄→null。價格個別形式照錄：佈雷格利德「B + 2 000」、拳套「D+ 5 00」；居合拳「2000/4000/8000」裸價；木葉旋風「500」裸價；太極拳大小寫（DD+800、CC+1500）等。
5. **表示取捨**：友情破顏拳九層→levels（每層價 500 點/d+1000…a+6000；第一層 level null；小寫價格照錄）；太平拳單層 B+8000→levels+4 features（等級無獨立描述 text=null）；太極拳 D/C/B/A 四級選購→levels，太極八勁 8 招與其他拳招→skills（捋 DD+800、採 C+1000、其餘依群組宣告 D+600，前提「太極拳入門」由 block 48 群組宣告取用；與 skills 原區塊 scope 不同但屬正確讀取）；八極拳三群組「所有技能均為/都為 D+500/C+1000/B+2000」作 section title＋逐 skill price；友情「效果：」/「變體：」、八極「六大開」、太極「太極八勁」、創作「能量池」等作 prose title；無「## 技藝」wrapper 被當等級。佈雷格利德拳套→attachments（relation=拳套，text 保留原文 本質/價格/分類/體積/描述/武器屬性/特殊屬性 全規格與欄位前綴，依附件全文規範）。
6. **玩家向衛生（15/15 PASS）**：regex `§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄` 0 命中；`ref` 全樹 0；`notes==[]` 15/15。
7. **人工抽看**：
   - CQC：block 1「CQC 格鬥技 -1000 分」之連字號按分隔符→price/oncePrice「1000 分」；同段另見「6 點 XP」學習（原文兩套說法並存，見三.1）。
   - 佈雷格利德：block 2 本質入 top essence，block 6 拳套本質保留於 attachment；95 式 price「B + 2 000」空格為原文 span 分片照錄；5 skills 的 動作/能耗/射程/目標/範圍/持續 皆逐一對 block 15–72。
   - 友情破顏拳九層：labels 第一層…第九層、9 prices/levels、每層 text 逐段對 blocks 14–43；第 1 層二段（blocks 15–16 line）未併入第 2 層；prose 效果含 blocks 11–13；「介紹」為 block 3 標題。
   - 太極八勁 8 條（掤捋擠按採挒肘靠）：name/price/效應逐一對 blocks 51–58；捋 DD+800、採 C+1000 有括號價，其餘依 block 48 D+600；「八勁合一」「太極化勁」在續節，前提對 blocks 59/61。
   - 廣播體操殺人拳：基礎+九式 10 skills；各式「?當你學會…支付 XP 領悟」衍生句完整保留於原式 text，未另拆（blocks 内「?」原樣）；price 依 D+1000…S+16000。
   - 木葉體術：8 skills；木葉旋風裸價 500（level null）、升級木葉烈風句與擊退句留在 text；表蓮華/裏蓮華 prerequisite「開啓開門/生啓休門」照錄。
   - 心佛掌單 block：`<br>` 行拆為 summary/special/7 skills；7 skills 共用「以下技能每個 C+1000」price、逐條 cost 與 effect，「習得 2/4/6/7 個…」句子完整在各自技能後；前提「內力或者佛力」取入 top prerequisite。
   - 另抽：八極拳六力合一先決「六大開全部技法」、疾步「活步」、疊勁「寸勁」；居合拳 c/b/a price 2000/4000/8000、豪殺 aa+12000→AA；創作術式 3 skills price null/level D 與 oncePrice D+500、本質「特異本質」；太平拳四特性全文（含續段「什麼？…」「而且，當…」）；制空圈前提「肉搏 4 ，感知 4」與「制空圈」；基礎拳法「要求：基本拳法/基本掌法」入 prerequisite、金玉滿堂 block 11 名稱/價/描述拆分；勁柔拳 prerequisites 依 blocks 7/12/17/22/27/32（27 的 CRLF 合併由 source span 驗證）；六合拳施展條件句入 prerequisite、DD+2000 照錄。皆與原文相符。

## 三、疑義／灰色取捨（未改，供維護端裁定）

1. **CQC「-1000 分」vs「6 點 XP」**：原文 block 1 為「CQC 格鬥技 -1000 分」，block 4 為「可以用 6 點 XP 來學習」。JSON price/oncePrice=「1000 分」（連字號作分隔符），6 點 XP 留在 text；原文無調和規則，照錄不補。若「-1000 分」有其他解讀（非價格分隔），需規格端裁定。
2. **六合拳 prerequisite 推導**：連環全身掌/伏虎拳/氣絕崩擊把原文效果句中的施展條件句摘入 prerequisite（如「要施展此招式，你必須首先以六合拳打中對手並造成傷害」），原文該句仍完整留在 text，重複表示但不改字；屬「句子非標籤」的推導欄位。
3. **居合拳 prerequisite 複製**：頁級「前提：肉博技能」同時寫入 top prerequisite 與三個 c/b/a 居合拳 skills 的 prerequisite（豪殺另依其前提）；原技能段沒有逐一重述該前提，屬頁級前提下放。
4. **居合拳「（已批准）」**：blocks 1/8 的審批標記已 drop；非規則文字，writer 已披露。
5. **創作術式-睦月 3 skills level=D**：技能本身無獨立價格（price=null），D 級由頁級 oncePrice D+500 推得；同批其他一次性頁（如修羅不死身）有 level=null 先例，屬慣例不一，規則文字無損。
6. **太平拳 oncePrice 與 levels 並存**：單層「太平拳：B+8000」同時寫 oncePrice 與 row.price（同批 BGM/止戈流已有先例）；traits 無原文 rank 標記，4 條以「無」補齊與 features 對齊（全 jiyi 特徵 rank 僅出現「無」）。
7. **群組價／前提不在單一 skill 區塊**：八極拳 blocks 8/30/40 的「所有技能均為/都為 X」、太極拳 block 48「太極八勁（未標明的每項 D+600）前提：太極拳入門」、心佛掌「以下技能每個 C+1000」為群組宣告，已正確套入各 skill；scope 腳本對這些刻意回報，經人工核對為正確讀取。
8. **非原文小標的結構 title**：多檔 prose/section title 為整理用標題：「技能」「主體等級」「特性詳述」「太極拳技能（續）」「內力消耗」（八極拳 block 6 無原小標）、「能量池」（創作術式 block 6）、「使用」（居合拳 block 4）；僅結構標籤，非玩家規則文字，原文段落全保留。
9. **八極拳本質/太極拳「前提：X 級內力」**：太極拳 levels row 無 prerequisite 欄，故「前提：D/C/B/A 級內力」保留在 row.text 開頭（原文前綴）；未另造欄位。
10. **「無」字保留**：skills 的 area/range/cost/action/target 等原文寫「無」時保留字面「無」（如創作術式 area、佈雷格利德 range/area/target），未轉 null；全 `data/jiyi`（1183 條 skills）其他批次亦同慣例（area 78、range 53、cost 50、action 28、target 16 條保留「無」）。levels 的 special/attributes/pool/trees 則全 null/空陣列。

## 四、執行紀錄

- 未修改任何 `data/jiyi/*.json`（確認錯誤 0 處）；僅重跑 renderer 確認 samples 與現行 JSON 同步（15/15 rendered，samples 已更新）。
- 檢查重跑：check 15/15 PASS（bad 0）；render 15/15；獨立腳本 477 blocks＋0 strays 全數有去處（476 player-used＋1 declared drop）、orphan T/F 0/0、rank mismatch 0、regex 0、ref 0、notes=[] 15/15。
- 未改其他批次、scripts、索引/站點腳本；臨時腳本與輸出已刪除。
