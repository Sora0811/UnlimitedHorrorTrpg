# RJ10 技藝批次 J10 獨立覆核報告

- 日期：2026-12-29。範圍：J10 名單 23 檔（`data/jiyi/jiyi_*.json`）、對應 `reader/samples/jiyi_*.html`、本報告。
- 原文權威：逐檔 `R.parse_blocks('資源/技藝/'+rel)`＋`R.parse_strays`（writer 報告僅參考）。
- 方法：自寫臨時腳本（`work/rules-research/_rj10_verify.py`，收尾已刪）全量重驗：所有玩家欄位逐行回查原文（空白正規化子串）、block/stray 字元覆蓋、levels 必填、traits↔features orphan/rank、同名重複、skills level/price 一致、玩家 regex（含 REG）/ref/notes。人工抽看：仙風雲體術（含 REG §7）、裝甲格鬥術、體感格鬥術、亂鞭、強化衝擊（block 74）、機甲術（stray）、舞空術、逍遙劍法、無限制功夫、書法：風雨雷電、妙筆丹青、玲瓏骰、宮天梳、鶴翼三連等。

## 一、總結

- **RESULT: ok — 23/23 通過；確認錯誤 1 檔／1 處，已修。**
- 保真 23/23 PASS；覆蓋 23/23 PASS；結構 23/23 PASS；玩家向衛生 23/23 PASS；表示取捨 22 PASS＋1 已修。
- 官方檢查：`python build/check_resource_json.py` 23/23 PASS；`python build/render_resource.py` 23/23 rendered。
- 原文共 **880 blocks＋2 strays**；JSON：levels 57、features 0、skills 70、attachments 5、prose 21。
- 修正後重跑獨立腳本：保真失敗 0、orphan 0、rank mismatch 0、regex 0（含 `REG`）、ref 0、notes 全部 `[]`。

| # | id（省略 `jiyi_`） | blocks/strays | L/F/S/A/P | 保真 | 覆蓋 | 結構 | 衛生 |
|---|---|---:|---:|---|---|---|---|
| 1 | 仙風雲體術 | 27/0 | 4/0/0/0/0 | PASS | PASS | PASS | PASS |
| 2 | 內接圓－圈境 | 13/0 | 0/0/1/0/0 | PASS | PASS | PASS | PASS |
| 3 | 利古雷斯身法 | 25/1 | 4/0/0/0/0 | PASS | PASS | PASS | PASS |
| 4 | 強化衝擊 | 92/0 | 9/0/3/0/1 | PASS | PASS | PASS | PASS |
| 5 | 機甲術 | 22/1 | 4/0/9/0/1 | PASS | PASS | PASS | PASS |
| 6 | 無名輕功 | 2/0 | 0/0/1/0/0 | PASS | PASS | PASS | PASS |
| 7 | 舞空術 | 5/0 | 0/0/1/0/0 | PASS | PASS | PASS | PASS |
| 8 | 裝甲格鬥術 | 45/0 | 5/0/5/0/3 | PASS | PASS | PASS | PASS |
| 9 | 逍遙劍法 | 27/0 | 0/0/3/0/1 | PASS | PASS | PASS | PASS |
| 10 | 醉仙望月步 | 32/0 | 0/0/3/0/2 | PASS | PASS | PASS | PASS |
| 11 | 險鋒閃走 | 37/0 | 5/0/0/0/0 | PASS | PASS | PASS | PASS |
| 12 | 體感格鬥術 | 42/0 | 5/0/5/0/2 | PASS | PASS | PASS | PASS |
| 13 | 亂鞭 | 109/0 | 4/0/5/0/2 | PASS | PASS | PASS | PASS |
| 14 | 基本鞭法 | 8/0 | 0/0/4/0/0 | PASS | PASS | PASS | PASS |
| 15 | 妙筆丹青 | 106/0 | 0/0/9/0/2 | PASS | PASS | PASS | PASS |
| 16 | 宮天梳 | 3/0 | 0/0/4/0/1 | PASS | PASS | PASS | PASS |
| 17 | 書法：風雨雷電 | 37/0 | 0/0/4/1/1 | PASS | PASS | PASS | PASS |
| 18 | 殺威棒 | 43/0 | 0/0/3/0/1 | PASS | PASS | PASS | PASS |
| 19 | 無限制功夫 | 50/0 | 6/0/0/0/1 | PASS | PASS | PASS | PASS |
| 20 | 玲瓏骰 | 62/0 | 0/0/7/4/0 | PASS | PASS | PASS | PASS |
| 21 | 螺旋舞步 | 28/0 | 4/0/0/0/1 | PASS | PASS | PASS | PASS |
| 22 | 鐮影傷天法 | 41/0 | 4/0/3/0/1 | PASS | PASS | PASS | PASS |
| 23 | 鶴翼三連 | 24/0 | 3/0/0/0/1 | PASS | PASS | PASS | PASS |
| **合計** | 23 檔 | 880/2 | 57/0/70/5/21 | **23/23** | **23/23** | **23/23** | **23/23** |

## 二、確認錯誤（已修）

1. **`jiyi_體感格鬥術` 多出原文不存在的 prose「變體：D+500」（已修）**
   - 證據：原文 42 blocks，block 6 為 D 級價格 `D+500`，全頁無「變體」段（「變體」僅存在於裝甲格鬥術 block 6）。JSON 卻有 `{"kind":"prose","title":"變體","text":"D+500"}`，內容與 D 級 row 的 price 重複、標題誤導。
   - 成因：writer 建檔腳本 `_armored_like` 對兩頁共用，無條件把 `d.B(6,'變體')` 加為 prose；裝甲格鬥術 block 6 確為變體，體感格鬥術 block 6 只是價格。
   - 修正：從 `jiyi_體感格鬥術.json` 移除該 prose 段（僅此一處；D 級 price 仍保留 `D+500`，無規則正文損失；prose 3→2）。已重跑 check/render（體感格鬥術 sample 同步無「變體」）＋獨立腳本全量重驗。
   - 備註：`_JIYI_J10_build.py` 未改（非本次覆核腳本）；維護端若重跑該 builder，應加條件「block 6 以『變體』開頭才建 prose」，否則會復發。

## 三、全量重驗細節

1. **保真**：summary、essence/prerequisite/oncePrice、levels 各文字欄、skills 各文字欄、attachments 各欄、prose 逐行以「空白正規化→子串」比對原文；0 失敗。段內 CRLF 合併單空格、去欄位前綴（`前提：`/`價格：`/`效果：` 等）皆為規格允許。未見改字、改標點、摘要、補寫。
2. **覆蓋**：880 blocks＋2 strays 全有去處。
   - 字元覆蓋殘差僅為：被剝除的欄位標籤（如 `前提：`、`效果：`、`經驗值消耗：`、`身法效果：`、`射程：無`→null）、結構性改名（`【威】`→`威`、`招式 - 月射寒江`→`月射寒江`、`進化（7XP）`→名稱+price、`螺旋舞步（招式?身法）`→name）、`先決：`/`介紹`/`D 級：`/`效果：`/`身法效果：`/`可以選學以下絕招：` 等純標題。
   - 1 段純略過（與 writer 報告一致且核實）：強化衝擊 6、逍遙劍法 3/17/25、醉仙望月步 6/15/24、險鋒閃走 7/13/19/26/33、基本鞭法 6、玲瓏骰 1/4（1、4 確與 3、2 重複）；均為標題/提示語，無規則正文。
   - 2 strays：利古雷斯身法 after-25（`・啓動是…5 輪。`）入 A 列 text；機甲術 after-11（`機甲大師 A 4800`）拆入 A 列 label/price/level，其效果 block 12 入 A text。
3. **結構**：57 levels rows 必填齊；70 skills 全欄齊、name 非空；attachments 5 全欄齊；features 0、traits 0，orphan 0；skills level 與 price 支線一致；同名重複僅醉仙望月步 3 個同名不同 level（原文 D/C/B 三級，預期）；一名多段 cross-section 無其他重複。
4. **抽看要點**：
   - 強化衝擊：9 級（含 DD/CC/BB/AA）標籤/價對原文；block 74 `身法 軍道殺拳·戰機翱翔 CC+1500` → skill level CC、price CC+1500、branch 身法，effect＝75–83；夜空火花前提 block 85、機關鎗炮前提 block 88 皆正確；特殊專長 69–73 入 prose。
   - 機甲術：D/C/B 三級＋stray A 級；6 個 D500 機甲術（建議價 block 13 入 prose）＋高週波拳 C/克敵機先 C/高週波針 B，prerequisite「要求掌握 N 個機甲術」正確。
   - 裝甲/體感：5 級＋各 5 個 XP 強化 skills（level D/C/B/A/AA、price 5/10/15XP、branch 強化），無誤吃下一技能標題；裝甲變體（block 6）正確入 prose。
   - 亂鞭：4 級 price D+600/C+1200/B+3000/A+10000；4 風格 price null（購買價留在各級 text）、卸 CC+3000 為 CC 級 skill；`?` 字元照留。
   - 舞空術：summary block 2、oncePrice C+1000、skill 前提「擁有氣」、effect 3–5。
   - 逍遙劍法：總綱 dd+1000、兩式 d+500、prerequisites 正確；原典 prose。
   - 書法：風雨雷電：prerequisite＝block 2 條件句；四式各 63XP、action「迅捷動作」出自 summary block 4「皆以迅捷動作發動」；輕舞煙羅筆 attachment 含完整規格。
   - 無限制功夫：6 層 labels 第一～六層、price 原文形式（`600`、`D+800 5xp`…）、level 依 price/自訂。
   - 妙筆丹青 9 skills meta 完整；宮天梳 3 blocks 拆行後 4 skills＋特殊 prose；玲瓏骰 4 attachments（relation 【暗器】）＋7 skills。
5. **衛生**：玩家 regex（`§`｜`pN`｜待裁定｜原文疑誤｜原文無此欄｜自檢｜段號｜節錄｜REG）0；`ref` 0；`notes=[]` 23/23；頂層鍵一致；source=原文 rel。

## 四、疑義／灰色取捨（未改，供維護端裁定）

1. **仙風雲體術 vs REG §7**：三倍分數（C+3000/B+6000/A+12000）、每級僅 1 個具名構件 vs 模板額度 3、每輪耗能計價、無「動作：」欄與「啓動心法是自由動作」之歸屬等，皆為原文/REG 既有疑點；JSON 照原文建 4 levels（輕身/雲體/踏風/流空），不補不寫 ref，留待裁定。
2. **裝甲格鬥術／體感格鬥術 XP 強化歸 skills**：原文未稱特性，各強化有獨立名稱與 XP 價格、可單獨購買（「獨立的，並沒有順承關係」）；以 skills（branch 強化、level 取標示可購買級）承載，合理但屬體例取捨。
3. **亂鞭四風格 price/level null**：各級 text 保留「可以花費 D+500/C+1000/B+2500/A+6000 學習任意一種攻擊風格」；風格本身無獨立定價，未硬填。
4. **舞空術 action/cost null、無名輕功動作句壓縮**：舞空術 effect 首句「花費標準動作，消耗 3 點氣」未抽成 action/cost；無名輕功 block 1「…，以一個自由動作啓動」→ action「自由動作」、oncePrice、price，句尾「以一個…啓動」未另存文字（語義保留）。同類：強化衝擊 prerequisite「啓動…是一個自由動作」、內接圓/殺威棒/書法等僅依標籤欄抽 meta。
5. **技能名去裝飾**：亂鞭 `【威】【疾】【纏】【陣】【卸】`→`威/疾/纏/陣/卸`、玲瓏骰 `【貴人】…`→無框、逍遙 `招式 - 月射寒江`→`月射寒江`；屬結構名正規化，正文無損。
6. **書法：風雨雷電 頂層 prerequisite**：取 block 2（無「前提：」欄名的條件句，含文科 4、專業漢語、C 級東方通用能量）；attachment 的「前提：白刃要求 8…」為該法器條件，未誤升為頁前提。本質「魔幻本質」屬法器（block 27），頂層 essence=null、玲瓏骰同理（科技本質在各骰子）。
7. **逍遙劍法 prerequisite 保留尾逗號**：`擁有內力，習得總綱，`（block 23 原文如此，照錄）。
8. **oncePrice 慣例**：基本鞭法/宮天梳/玲瓏骰等多技能頁 still 以頁首/主技能價填 oncePrice，與其他批次既有慣例一致，未改。
9. **略過提示語**：基本鞭法 block 6「可以選學以下絕招：」、逍遙 block 3「介紹」為純提示，未入 JSON（無規則資訊）。

## 五、執行紀錄

- 修改：僅 `data/jiyi/jiyi_體感格鬥術.json`（移除誤建的「變體」prose 段，1 處）。
- 重跑：check 23/23 PASS、render 23/23（samples 同步）；獨立腳本全量重驗（保真 0 失敗、orphan 0、regex 0、ref 0、notes []）。
- 未改其他批次、scripts、索引/站點腳本；臨時腳本與輸出已刪除。
