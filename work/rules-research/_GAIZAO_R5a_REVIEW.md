# GZ10／GZ10b（20 檔）R5a 獨立覆核報告

- 日期：2026-12-28　角色：獨立覆核者 R5a（非建檔者）
- 對象：GZ10 9 檔、GZ10b 11 檔 `data/gaizao/<id>.json`（合計 20 檔）
- 原文：`R.parse_blocks('資源/改造/'+rel)` ＋ `R.parse_strays` 獨立重抽；writer 報告僅作參考。
- 方法：自寫臨時腳本（`_r5a_*`，收尾已清除）全量抽玩家文字逐段精確子串、原文 block/stray 反向覆蓋、traits↔features、欄位語義、玩家 regex；官方 check/render 實跑；高風險檔人工逐 block 抽看。

## 總結

**RESULT: ok（覆核發現 3 項實錯，已最小修正；修正後 20/20 PASS）**

| 覆核項 | PASS | FAIL | 實測摘要 |
|---|---:|---:|---|
| 原文保真 | 20 | 0 | 1,718 段中 1,713 段精確子串（CRLF 正規化後）、5 段為「一次性」結構標籤（蓬萊藥）；0 段需額外正規化 |
| 原文覆蓋 | 20 | 0 | 836 blocks＋10 strays：修正前缺 3 strays，已修；殘餘 12 項皆標題/冒號結構（見 Q1/Q2） |
| 結構／一致性 | 20 | 0 | 60 levels、176 traits↔176 features；雙向 orphan 0、rank/同名不同級 0、重複 0 |
| 玩家向衛生 | 20 | 0 | regex 全字串 0 命中；無 `ref`；`notes` 全 `[]` |
| 可執行驗證 | 20 | 0 | `check_resource_json.py` 20/20 PASS；`render_resource.py` 20/20 rendered |
| JSON 修改 | — | — | 3 檔、每檔 1 個 feature.text 補漏（3 處）；其餘未動 |

## 一、已修確認錯誤（3 項，皆為原文漏段）

| # | 檔 | 原文證據 | 問題 | 最小修正 |
|---|---|---|---|---|
| F1 | 自然賜福 | stray anchor 52.1（緊接 B52，暗之賜福末段）：「當人物處於黑暗的環境下，人物獲得黑暗視覺，並且獲得相當於敏感範圍的盲感。」 | GZ10b 建檔腳本未處理 strays，此段未入 JSON | 併入 feature「元素賜福」text 尾（原文順序） |
| F2 | 英靈契約 | stray anchor 26.1（B26「物品…」之後、B27「saber：」之前）：「職階：第三法中用於將英靈固定化的框架，你在獲得英靈時，可以額外消耗C+1000來選擇一個職階來獲得其特性，可選範圍包括了saber，rider，caster，archer，lancer，assassian，berserker，avenger，ruler，shielder」 | 同上，漏職階導言（含 C+1000 價格規則） | 置於 feature「職階」text 最前；去「職階：」前綴（feature 名慣例），其餘原字照錄 |
| F3 | 渾天寶鑑 | stray anchor 138.1（B138「元氣轉化」之後，檔尾）：「同時，在進行生理相關判定時，可以用自由動作消耗【血蒼穹罡氣】獲得肉體上的強化與加持。每消耗 1 點【血蒼穹罡氣】可以在判定上獲得 1 附加成功或者 4DP ，這是一個無名加值。」 | 同上，漏第九層血蒼穹罡氣規則段 | 依原文順序併入最後 feature「元氣轉化」text 尾（亦可能屬「血蒼穹」，屬歸屬取捨，見 Q5） |

- 另：GZ10b writer 報告稱「454/454 blocks、未覆蓋 0、無漏段」，與實測不符（漏 3 strays）；GZ10 報告的 7/7 strays 經核對屬實。未改 writer 報告，以本報告為準。

## 二、人工抽看（高風險）

- **神孽**：4 總綱（D「D級總綱」／C、B、A 標題）＋11 下屬（D3/C3/B2/A3）＝15 rows；各 row 的 `label`（下屬名）、`attributes`、`traits`、`special`、`text`、`note`（最低神孽等級）與原文逐段對應；7 strays 全數入位（D級總綱、時間之費阿尼之行、創造之阿納希姆之齒輪、A級、夢境之夢蛹之幻想、火之法厄同之熔岩、冰之宙克斯克爾之徹骨寒冷）；26 features 與 traits 對齊，rank 全對；「烈焰」text 開頭保留原文小標「地獄邊緣：」；B86 內兩段（強化之力＋X加強）順序保留。
- **神話英雄**：9 rows／25 features；B18/27/37/48/58/68/80 的 CRLF→單空格、B23 兩特性分為 銅鐵澆築＋超強體魄 兩 feature；「直感」保留原文「堅韌不拔：」；A「超限」B74→B76→B77 三段順序正確；選開→prerequisite、特殊購買順序→prose。
- **瓦爾哈拉轉生**：B13 內 LF 轉段落；summary B8–B11；oncePrice＝row.price＝A+4000；特殊句原文照錄。
- **英靈契約**：5 traits（原特性行重複的「屬性自由分配」去重）；10 職階（saber…ruler）全在「職階」text；F2 補後導言在 B27 前；契約、寶具全文分段無吃段。
- **渾天寶鑑**：9 層／24 features；第 7 層 B113–116 範圍模式併入「滔天勢」；第 8 層 B122 原文無「描述：」照錄；第九層 血蒼穹修煉／血蒼穹／元氣轉化 三 feature 對齊；F3 補後位元組與 B138 連續；「屬性：無」照錄、energy pool 只第一層有「罡氣」（其餘 null 不沿用）。
- **妄想症候羣**：一次性、Di-Sword 武器規格 1 attachment（B19–B28 全文含舉例）；feature「Di-Sword」只放 B17 召喚段；本質「特異本質」原文照錄；屬性「屬性；」解析正確。
- **賢者之石**：5 rows／15 features；「屬性自由分配」text 取同級屬性行之原文慣例；D「致命弱點」text 保留 B15–16 內嵌「特殊：」段；prose「賢者能量」B47–49；pool 只 D「賢者能量」。
- **蓬萊藥**：一次性格（原文無一次性字樣，結構標題）；summary B3–B14、row.text B18；B20–23 為「魂靈」多段全文。
- 其餘 12 檔全量 dump 校對：price/pool/attributes/special/traits、feature 歸屬與段序、summary 邊界、 prerequisites、oncePrice 均與原文一致；無吃下一特性標題/段。

## 三、逐檔計數（修正後）

| 檔 | blocks(+strays) | levels | features | traits | skills/att/prose | 保真 | 覆蓋 |
|---|---:|---:|---:|---:|---|---:|---:|
| 烈日行者 | 18 | 1 | 6 | 6 | 0/0/0 | PASS | PASS* |
| 神話英雄 | 97 | 9 | 25 | 25 | 0/0/1 | PASS | PASS* |
| 安卡如吸血鬼 | 22 | 1 | 6 | 6 | 0/0/0 | PASS | PASS* |
| 巫妖 | 19 | 1 | 6 | 6 | 0/0/0 | PASS | PASS* |
| 耐奧祖之賜 | 12 | 1 | 3 | 3 | 0/0/0 | PASS | PASS* |
| 神孽 | 123＋7 | 15 | 26 | 26 | 0/0/1 | PASS | PASS* |
| 遠古魔靈昇華 | 19 | 1 | 5 | 5 | 0/0/0 | PASS | PASS* |
| 蓬萊藥 | 23 | 1 | 3 | 3 | 0/0/0 | PASS | PASS* |
| 賢者之石 | 49 | 5 | 15 | 15 | 0/0/1 | PASS | PASS* |
| 瓦爾哈拉轉生 | 15 | 1 | 2 | 2 | 0/0/0 | PASS | PASS* |
| 妄想症候羣 | 28 | 1 | 3 | 3 | 0/1/0 | PASS | PASS* |
| 自然賜福 | 52＋1 | 1 | 3 | 3 | 0/0/0 | PASS | PASS（已補） |
| 英靈契約 | 66＋1 | 1 | 5 | 5 | 0/0/0 | PASS | PASS（已補） |
| 食恐靈魂 | 11 | 1 | 1 | 1 | 0/0/0 | PASS | PASS* |
| 冥界の龍 | 14 | 1 | 5 | 5 | 0/0/0 | PASS | PASS* |
| 神羅戰士 | 37 | 3 | 11 | 11 | 0/0/0 | PASS | PASS* |
| 納垢改造 | 53 | 5 | 19 | 19 | 0/0/0 | PASS | PASS* |
| 惡魔人 | 21 | 1 | 4 | 4 | 0/0/1 | PASS | PASS* |
| 惡魔附身者 | 19 | 1 | 4 | 4 | 0/0/0 | PASS | PASS* |
| 渾天寶鑑 | 138＋1 | 9 | 24 | 24 | 0/0/2 | PASS | PASS（已補） |
| **合計** | **836＋10** | **60** | **176** | **176** | **0/1/6** | **20/20** | **20/20** |

`*` 覆蓋詳見 Q1/Q2：殘餘未入玩家字串的 block 僅為頁面標題（改由批次名單 `name` 表示）或標題尾冒號。

## 四、灰色地帶／未改疑義

- **Q1 頁面標題**：11 個檔的 B1 標題與 JSON `name` 的處理：7 檔標題與名單 `name` 相同（等值表示）；4 檔不同（安卡如（Akhkharu）-亞山吸血鬼→`安卡如吸血鬼`、巫妖轉化→`巫妖`、Giga-lo-maniacs『妄想症候羣』→`妄想症候羣`、改造-惡魔人→`惡魔人`），依名單固定 name 未保留原標題全字（非正文規則）。未改。
- **Q2 神孽 `D級總綱` label**：原文 stray 為「D級總綱：」，作為 label 去尾冒號；C/B/A 總綱 label 保留原「C級/B級/A級」heading。屬標題呈現慣例。
- **Q3 蓬萊藥一次性標籤**：level「一次性」、label「一次性改造」及 3 個 feature.level 為結構標籤（原文無此字樣，5 段非原文子串）；已於 writer 報告披露，非規則文字。
- **Q4 神孽 4 總綱＋11 下屬同放 levels**：下屬列 price=null、note=「最低神孽等級：X級」，與「自動獲得同級一個」原文相容；schema 呈現選擇，未改。
- **Q5 渾天寶鑑 F3 歸屬**：補入「元氣轉化」（依原文檔尾順序）；亦可讀作「血蒼穹」延伸，保留原段不改字。
- **Q6 無獨立詳述的特性**：神話英雄/烈日行者「光明生物」、神孽「黑暗生物」、巫妖「命匣」、蓬萊藥「黑暗生物」、納垢改造「信仰導向」「單屬性極限突破」、英靈契約/賢者之石/神羅等「屬性自由分配」→ feature.text 取特性名或同級屬性行原文（GZ2a 慣例）；命匣完整說明在 prerequisite 原文。
- **Q7 特性名 vs 詳述小標不一致**：神話英雄 B「直感」vs「堅韌不拔」、神孽 C「烈焰」vs「地獄邊緣」；writer 以 trait 名建 feature、text 保留原小標，屬原文自身不一致（不硬改）。
- **Q8 神羅戰士無等級標題**：依價格分 C/B/A；B、A label 同為原文「神羅精銳戰士」（原重複）；C label 取原文首標題「Jenova 神羅戰士 改造」。
- **Q9 妄想症候羣本質**：原文「特異本質」歸於魔幻目錄，照錄不改；Di-Sword 前提「妄想症候羣」留在 attachment 內，未誤補頂層 prerequisite。
- **Q10 烈日行者**：原文有 C 級 heading 且特殊句含「一次性改造」，writer 作 C 級單列、oncePrice=null；原文無「一次性價格」欄，符合規則。
- **Q11 神孽 summary**：B3–B16（含 13 個下屬名列表）；頂層「特殊：」B17–B24→prose「特殊」、選開→prerequisite；邊界正確。

## 五、可執行驗證

```
python build/check_resource_json.py <20 檔>  → files 20 bad 0（20/20 PASS）
python build/render_resource.py <20 檔>      → rendered 20/20（reader/samples 重生成）
獨立 audit（_r5a_audit.py，已清除）：
  chunks 1718 = exact 1713 + 結構標籤 5；norm_only 0
  836 blocks＋10 strays 覆蓋 834，未覆蓋 12（標題 11＋神孽冒號 1）
  trait↔feature orphan 0／rank mismatch 0／duplicate 0；feature.text 全非空
  regex 0；ref 0；notes 全 []
```

- 未跑索引／站點腳本；未改其他批次、未改 scripts、未改 writer 報告。JSON 僅 3 檔各補 1 個 feature.text。
