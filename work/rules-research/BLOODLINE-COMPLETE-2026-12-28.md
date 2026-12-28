# 血統 216／216 完成（2026-12-28）

## 範圍與產出
- `data/bloodline/` **216 檔**（id `bloodline_*`、type 血統）：一次性血統 23、人類 52、光明生物 14、非人類 73、黑暗生物 54。
- 12 批 writers（X1–X12，名單 `_XUEZAO_BATCHES.md`）＋每批報告 `_XUEZAO_X*_report.md`；X1 中途失敗由接手者收尾補報告。
- 建檔方式：`parse_blocks('資源/血統/'+rel)` 原文為權威（含 `parse_strays` 游離段），md-v2 僅互證；不寫 ref。
- 既有 7 個 bloodline REG 僅供參考（半人馬、光之戰士、邪眼火妖、刺客_刺客信條、第七/第六律者、螺旋族），其段號與 parse_blocks 不同，玩家文字一律原文。

## R2 獨立覆核（12／12 完成）
每位 reviewer 自寫腳本全量驗原文保真（玩家文字切段→原文子串；允許欄位前綴與已披露 CRLF 合併）、blocks/strays 覆蓋、trait↔feature orphan/rank、skills/prose 誤吃段、玩家 regex、ref 0、notes []、check/render。合計確認錯誤 **37 處**（全數最小修正）＋各批灰色疑點未改列報告：

| reviewer | 批次 | 檔數 | 確認錯誤（已修） |
|---|---|---:|---|
| RX1 | X1 | 23 | 0（接手收尾階段已修 3 檔：使徒「自由意志」、蜘蛛俠「蛛絲運動」、光影前綴） |
| RX2 | X2 | 17 | 7 處／5 檔（彭格列 D pool 前綴、倖存者/奇蹟之人限定語、極速者誤吃「A 級」、Orphnoch 3 技能誤吃分組標題） |
| RX3 | X3 | 17 | 3 處／3 檔（阿蘭斯誤吃分支小標、黑洞派系「終末天災」SS、鬼劍士總綱「裂波斬」D） |
| RX4 | X4 | 18 | 1 處／1 檔（永恆之刃 B3–B7 描述誤入 prose → summary） |
| RX5 | X5 | 14 | 0 |
| RX6 | X6 | 21 | 4 處（原始異蟲「天啓」被併入亞空穿行、原始暴怒吞 skill、雷娘 price 誤併、觸手怪 duration 誤併） |
| RX7 | X7 | 17 | 4 處／1 檔（告死鴉 4 件裸價裝備 level D→null） |
| RX8 | X8 | 17 | 0 |
| RX9 | X9 | 18 | 3 處（閻魔 attachments.relation 用字） |
| RX10 | X10 | 18 | 4 項／3 檔（四季/種族契約 prerequisite 前綴、汲取怒意 text/effect 拆分、喪屍重複 feature 去重） |
| RX11 | X11 | 18 | 6 處（妖族 酒葫蘆 relation、花之妖怪 4 花種 relation、日冕 relation） |
| RX12 | X12 | 18 | 5 處（萬物支配者「心理支配學」、血族 4 技能 level null→D） |

註：RX1 期間 X1 writer 失敗，由接手者修 3 檔＋寫報告，之後 RX1 覆核 0 實錯。

## 整修對齊（主線）
- **essence**：18 檔原把目錄分類當本質（光明生物 9／黑暗生物 8／人類 1／等）→ 原文無「本質：」行時 essence 應為 null（不應把目錄分類當本質）→ 全數改 null；含原本 null 者共 19 檔 null，其餘依原文（魔幻本質／特異本質／科技本質）。
- ref 全 0（216 檔）；notes 全 []；summary 全字串（136 text／80 ""）；source 前綴正確；levels section title 209 檔皆「主體等級」；7 檔無 levels（總綱）prose-only。
- 主線最終：全站 **655 JSON PASS**（title 170／child 26／grimoire 20／xiuzhen 17／doujutsu 30／gaizao 176／bloodline 216）；血統 orphan 0、玩家 regex 0、ref 0；**extra features 87**（原文有詳述未列 traits：可選特性/原文漏列 trait 等，已逐批列報告）；item 索引 **10,896 卡**（特性 5,897／技能 4,461／附屬 512／子資源 26）；samples **629**。

## 遺留灰色（已列各批報告／review，未自裁）
1. 特性行名 vs 詳述段名不一致：feature.name 一律取 trait 名、text 去詳述前綴照原文（加百列/加百利、告死鴉「吹響滅世之號角 vs 末日之號角」、富江「加值變化」…）。
2. 原文無詳述段之 trait：feature.text 以原文名稱／同級屬性句充當（placeholder），未補規則。
3. 缺詳述/缺本質/缺價格：price null（多數批次原文無價格欄）、essence null、summary ""；缺級標題以價格或總綱推定者已列（如擬似第四律者 B、流魂街 S label 重建、暮光 D 推導等）。
4. 目錄式/多分支：半妖三分支（branch 12 rows）、希望育成 45 levels（改造）、神族 A 雙分支、告死鴉 S 雙分支、雷娘 attachments 等。
5. 一次性質疑：斯卡雷特「能量池：血量」vs「特殊：沒有能量池」矛盾；血族同；魂系…照原文保留。
6. writer 報告與最終 JSON 有少數計數漂移（RX6 skills 104→105 等），以最終 JSON/review 為準。
7. 部分 writer build script 未同步 review 修正（重跑會覆蓋）；以現行 JSON 為準。

## 技藝／能量池評估
`EVAL-JIYI-NENGLIANGCHI-2026-12-28.md`：技藝 209（17 目錄、avg 80 行、僅 7 technique REG→走無 REG）、能量池 61（20 頂層＋7 夾、無 REG、需先定 schema：levels＝能量池級價／skills＝額外用法／子頁是否獨立資源）。建議：技藝 pilot 4 檔（止戈流、仙風雲體術、霸氣、心法抽樣）；能量池先 schema 決策＋pilot（元氣、查克拉概述、精神力概述/C級技能、魔力概述/法術列表）。
