# RJ1 技藝批次 J1 獨立覆核報告

- 日期：2026-12-28。範圍：J1 名單 17 檔（`data/jiyi/jiyi_*.json`）、對應 `reader/samples/jiyi_*.html`、本報告。
- 原文權威：逐檔 `R.parse_blocks('資源/技藝/'+rel)`＋`R.parse_strays`（writer 報告僅作參考）。
- 方法：自寫臨時腳本（`work/rules-research/_rj1_*`，收尾已刪）全量重驗：所有玩家欄位逐段回查原文（含精確空白比對）、block/stray 覆蓋、levels 必填、traits↔features orphan/rank、同名重複、features text、skills meta、玩家 regex/ref/notes。人工抽看：止戈流、魔炮使者（217 blocks／5 levels／25 skills）、翎羽門派（227 blocks）、無明神風流、藏劍術、亞馬遜生存技能、槍鬥術（另核 槍械充能術、拔槍術、瘋狂的子彈、杯弓蛇影箭、翎羽門派邊界段）。

## 一、總結

- **RESULT: ok — 17/17 PASS（確認錯誤 0 檔／0 處；未修改任何 JSON）。**
- 保真 17/17 PASS；覆蓋 17/17 PASS；結構 17/17 PASS；玩家向衛生 17/17 PASS。
- 抽看與全量重驗未發現漏段、改字、改標點、摘要、誤吃下一技能標題、錯誤 meta、orphan、ref、內部字樣。
- 官方檢查：`python build/check_resource_json.py` 17/17 PASS（bad 0）；`python build/render_resource.py` 17/17 rendered。
- 原文共 **927 blocks＋1 stray**；JSON：levels 10、features 3、skills 112、prose 18。

| # | id（省略 `jiyi_`） | blocks/strays | L/F/S/P | 保真 | 覆蓋 | 結構 | 衛生 |
|---|---|---:|---:|---|---|---|---|
| 1 | 亞馬遜生存技能 | 97/0 | 0/0/11/1 | PASS | PASS | PASS | PASS |
| 2 | 夜戰八方 | 5/0 | 0/0/1/0 | PASS | PASS | PASS | PASS |
| 3 | 宇宙破壞拳 | 12/0 | 0/0/1/0 | PASS | PASS | PASS | PASS |
| 4 | 止戈流 | 66/0 | 1/3/8/1 | PASS | PASS | PASS | PASS |
| 5 | 無明神風流 | 34/0 | 0/0/7/4 | PASS | PASS | PASS | PASS |
| 6 | 藏劍術 | 9/0 | 0/0/1/0 | PASS | PASS | PASS | PASS |
| 7 | 龍虎連擊式 | 11/0 | 0/0/2/0 | PASS | PASS | PASS | PASS |
| 8 | 杯弓蛇影箭 | 23/0 | 4/0/0/0 | PASS | PASS | PASS | PASS |
| 9 | 翎羽門派 | 227/0 | 0/0/17/6 | PASS | PASS | PASS | PASS |
| 10 | TWO-HAND MODE | 11/0 | 0/0/1/0 | PASS | PASS | PASS | PASS |
| 11 | 拔槍術 | 26/0 | 0/0/5/0 | PASS | PASS | PASS | PASS |
| 12 | 槍擊式 | 4/0 | 0/0/1/0 | PASS | PASS | PASS | PASS |
| 13 | 槍械充能術 | 77/0 | 0/0/15/1 | PASS | PASS | PASS | PASS |
| 14 | 槍鬥術 | 15/0 | 0/0/1/0 | PASS | PASS | PASS | PASS |
| 15 | 瘋狂的子彈 | 89/1 | 0/0/15/0 | PASS | PASS | PASS | PASS |
| 16 | 跳彈射擊法 | 4/0 | 0/0/1/0 | PASS | PASS | PASS | PASS |
| 17 | 魔炮使者 | 217/0 | 5/0/25/5 | PASS | PASS | PASS | PASS |
| **合計** | 17 檔 | 927/1 | 10/3/112/18 | **17/17** | **17/17** | **17/17** | **17/17** |

## 二、逐項驗證

1. **保真**：所有玩家文字（summary、essence/prerequisite/oncePrice、levels row 各文字欄/traits、features、skills 各文字欄、prose）逐段以原文 block/stray 精確子串比對，容許去欄位前綴（`X：`）與已披露的段內 CRLF 合併（TWO-HAND MODE block 10、跳彈射擊法 block 1）。未見改字、改標點、摘要、補寫或空白差異；技能名/標題取自原文標題或名單（結構欄）。
2. **覆蓋**：927 blocks＋1 stray 全有去處。僅以下為結構化/正常化（非規則漏段）：
   - 頁名/標題：無明神風流 block 1「無明神風流・技藝」、杯弓蛇影箭 block 1「技藝：杯弓蛇影箭」、翎羽門派 block 1「技藝――翎羽山莊典籍」、槍械充能術 block 1、魔炮使者 block 1 等；id/name 依名單，標題綴字不逐字收入。
   - 名稱／價格分拆：拔槍術 blocks 4/7/12/17/22、槍械充能術 26 起各技能標題（`名稱 (價格)`）、槍鬥術 block 1、龍虎連擊式 4/9、無明神風流 9 等、魔炮使者 47/90/129/147/175 等級群標題；名稱與價格分別進 name/price/section title，無漏字。
   - 止戈流 block 5「特性：護世之兵； 能量綁定； 陣道初解」拆成 3 個 trait name；block 6 技能樹入 trees；均保留原文。
   - 瘋狂的子彈 stray（51 字）已接在「英雄衝鋒」effect block 83 之後、block 84 之前；1/1 使用。
3. **結構**：`check_resource_json.py` 17/17 PASS；levels row 必填欄位齊（10 rows）；traits↔features 僅止戈流（3 traits／3 features），雙向 orphan 0、rank 一致（「無」）、features text 全非空；同名／同鍵重複 0；skills meta 欄位與原文標籤對應（動作/施展時間→action、能耗/消耗→cost、射程、範圍、目標、持續、前提/前置/先決/要求/需求→prerequisite、分類→note），未見誤吃下一技能標題。
4. **表示取捨**：杯弓蛇影箭為純等級表（D–A）→levels；魔炮使者 5 級（D–S）＋咒字技能 25 條→levels＋skills；止戈流 B 級一次性價格＋特性 → levels/features/skills；無明神風流四項被動以 prose 呈現（本頁無等級列）；藏劍術、TWO-HAND MODE、槍鬥術等單技能頁→skills；槍械充能術新專長 1–4 級以 prose 保留（無分級價）。均合理，無「## 技藝」被當等級或技能樹標題被吞。
5. **衛生**：玩家 regex（`§|pN|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG`）0；`ref` 0；`notes=[]` 17/17；頂層鍵一致。
6. **人工抽看**：止戈流特性列/詳述/8 技能與 summary 對讀；魔炮使者 5 級價格與 25 個咒字分組、5 段 prose（含表格 01、專長）；翎羽門派 6+5+6 技能三段、四段規則 prose、赤蠍粉陷阱無冒號「效果」句保留；無明神風流 4 被動＋7 奧義；藏劍術單技能 9 blocks；亞馬遜 11 技能三系列；槍鬥術 15 blocks 單技能；均與原文一致。

## 三、疑義／灰色取捨（未改，供維護端裁定）

1. **`jiyi_槍械充能術` 4 個 effect 開頭「效果」被當欄位前綴剝除（無冒號）**：原文 blocks 31/43/46/65 為「效果同能量彈射擊技巧 : 誘導。」「效果能量彈射擊技巧 : 砲擊。」「效果同…鑽掘。」「效果同…爆裂。」；JSON effect 以「同…／能量…」開頭。其餘全文保留、仍為原文子串。若嚴格只容許 `效果：` 前綴，可補回「效果」；本覆核視為等價欄位前綴，不改。
2. **`jiyi_亞馬遜生存技能` 技能名合併**：blocks 89「P」＋90「ierce （刺穿）」合併為「Pierce （刺穿）」；JSON name 作「Pierce（刺穿）」（空格被正規化）。writer 報告已披露合併；規則正文無損，未改。
3. **`jiyi_杯弓蛇影箭` 的「需求：」句**：原文 block 6「需求：敏捷 4 ，力量 3 以上；運動3，弓箭 3 ，並在運動和弓箭上擁有專業：杯弓蛇影箭。」目前完整留在 summary（blocks 2–10），頂層 prerequisite=null。依「前提」規格可不填；若「需求」視同前提欄，則宜移至 prerequisite（且 summary 是否重複需定）。未改。
4. **`jiyi_無明神風流` 四項被動（心化虛無／招如清光／劍爲神風／四神奧義）以 prose 而非 features**；summary 取 block 3 世界觀段（原文此頁無「描述：」欄）。內容完整、可讀；屬無等級頁的 prose 取捨，未改。
5. **`jiyi_槍械充能術` blocks 10–25「新專長：槍械充能術（1~4）」**以 prose「基本規則」承載，未拆 levels/features（各級無單獨價格、格式為內文）。內容全在，未改。
6. **`jiyi_止戈流` 開陣／真陣** 的 level、price 為 null（頁級 oncePrice B+4000，技能列於一次性頁；features level=B）。與同批「一次性頁＋子技能」體例一致；若要求技能標 B 級需另訂，未改。
7. **原文錯字/異體照錄**：如翎羽門派 block 217「效果你進行…」（赤蠍粉陷阱 effect 開頭保留「效果」二字）、各頁「他/祂/着/着」等均未改；狙咒字價格全半角（D ＋ 500、C1000 等）照錄。

## 四、執行紀錄

- 未修改任何 `data/jiyi/*.json`（確認錯誤 0）；僅重跑 renderer 確認 samples 與現行 JSON 同步（17/17 rendered）。
- 檢查重跑：check 17/17 PASS；render 17/17；獨立腳本覆蓋 928/928（927 blocks＋1 stray）、orphan 0、rank mismatch 0、regex 0、ref 0、notes=[]。
- 未改其他批次、scripts、索引/站點腳本；臨時腳本與輸出已刪除。
