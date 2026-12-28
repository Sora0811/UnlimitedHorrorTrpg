# J6 技藝批次獨立覆核（RJ6，20 檔）

- 日期：2026-12-28。範圍：`_JIYI_BATCHES.md` J6 名單 20 檔、其 `reader/samples/*.html`、本報告。writer 報告只作參考。
- 方法：自寫臨時腳本（`_rj6_*`，收尾已刪）全量重驗：`R.parse_blocks('資源/技藝/'+rel)`＋`R.parse_strays`；逐欄位切段回查原文；block/stray 覆蓋；validate；trait↔feature orphan/rank；重複／必填；skills meta 與誤吞標題；玩家 regex、ref、notes、頂層鍵與 meta 對名單。另人工抽看指定高風險檔及全部 skills 標題／價格／正文頭尾。

## 一、總結

- **RESULT: ok — 20/20 PASS（無須修改；確認錯誤 0）**。JSON 未改動；仍重跑 check/render。
- 原文：**575 blocks＋3 strays**（黑暗修羅道 1、將軍令 2），全部有去處（僅結構性標題例外，見第三節）。
- 保真：玩家文字切段全部為原文子串；**改字／改標點／摘要／補寫 0**。本文統計不含結構欄（section title、name、level、branch）。
- 結構：`validate PASS 20/20`；levels 55、features 0、skills 36、prose 16、summary 2063 字；traits 0、features 0 ⇒ orphan 0、rank mismatch 0、同名重複 0；features text n/a。
- 衛生：玩家 regex **0**、`ref` **0**、`notes=[]` **20/20**、`essence/prerequisite/oncePrice` 皆原文。
- 官方重跑：`check_resource_json.py` → **files 20 bad 0**；`render_resource.py` → **rendered 20**（samples 已更新）。
- 問題數：確認錯誤 **0**（已修 0）；未修疑點／灰色取捨見第四節第 3、5、7、9、11 組。

## 二、逐檔結果

| id（省略 `jiyi_`） | blocks/strays | levels | features | skills | prose | 保真 | 覆蓋 | 結構 | 衛生 |
|---|---:|---:|---:|---:|---:|---|---|---|---|
| 上天下地至尊功 | 57/0 | 4 | 0 | 1 | 0 | PASS | PASS* | PASS | PASS |
| 九死邪功 | 44/0 | 8 | 0 | 0 | 0 | PASS | PASS* | PASS | PASS |
| 九玄大法 | 20/0 | 4 | 0 | 0 | 0 | PASS | PASS | PASS | PASS |
| 冰心訣 | 46/0 | 7 | 0 | 0 | 1 | PASS | PASS | PASS | PASS |
| 冰火雙亟功 | 23/0 | 5 | 0 | 3 | 0 | PASS | PASS* | PASS | PASS |
| 婆羅魔經 | 18/0 | 4 | 0 | 0 | 0 | PASS | PASS | PASS | PASS |
| 嫁衣神功 | 25/0 | 9 | 0 | 0 | 4 | PASS | PASS | PASS | PASS |
| 帝胄心經 | 70/0 | 0 | 0 | 11 | 1 | PASS | PASS* | PASS | PASS |
| 智識 | 15/0 | 0 | 0 | 2 | 0 | PASS | PASS | PASS | PASS |
| 氣海無涯 | 14/0 | 0 | 0 | 0 | 3 | PASS | PASS | PASS | PASS |
| 滄海殺法 | 24/0 | 0 | 0 | 7 | 3 | PASS | PASS | PASS | PASS |
| 紫霞神功 | 10/0 | 0 | 0 | 1 | 0 | PASS | PASS* | PASS | PASS |
| 青雲護身法門 | 18/0 | 4 | 0 | 0 | 1 | PASS | PASS | PASS | PASS |
| 黑暗修羅道 | 40/1 | 0 | 0 | 6 | 1 | PASS | PASS* | PASS | PASS |
| 修羅不死身 | 5/0 | 0 | 0 | 1 | 0 | PASS | PASS | PASS | PASS |
| 將軍令 | 41/2 | 5 | 0 | 0 | 0 | PASS | PASS* | PASS | PASS |
| 戰鬥中回覆 | 8/0 | 0 | 0 | 1 | 0 | PASS | PASS | PASS | PASS |
| 生體自構法 | 21/0 | 0 | 0 | 1 | 1 | PASS | PASS | PASS | PASS |
| 能量護體_外套 | 20/0 | 0 | 0 | 2 | 0 | PASS | PASS | PASS | PASS |
| 金鐘罩 | 56/0 | 5 | 0 | 0 | 1 | PASS | PASS* | PASS | PASS |
| **合計** | **575/3** | **55** | **0** | **36** | **16** | **20/20** | **20/20** | **20/20** | **20/20** |

`PASS*`＝無實質漏段，僅頁名／結構標題未逐字收入（第三節）。

## 三、未直配區塊（均為標題／結構，非漏內容）

1. **頁名括號綴字（6 檔、block 1）**：九死邪功（內功心法）、冰火雙亟功（心法）、帝胄心經（同時佔用心法與護身勁）、黑暗修羅道（心法）、將軍令（武學·護身勁）、金鐘罩（護身勁）。玩家 `name` 依名單；括號綴字不在任何玩家欄位。其餘檔 block 1 為「名＋價」，已拆入 name／oncePrice。
2. **紫霞神功 block 2「介紹：」**：獨立小標，僅為欄位標題；摘要取 block 3。writer 已披露。
3. **結構性 section title**：`主體等級`（levels）、`技能`（skills）為體例通用標題；`修煉說明`（冰心訣 prose）為本批唯一自定泛用標題。其餘 prose/skills/levels 標題均取自原文小標或去冒號後的原文標題。`level` 值（D/DD/第一重/第一層等）、skill `branch` 屬結構欄，非玩家正文。
4. **其他全覆蓋**：575 blocks 中除上述標題外，每段內容均見於 summary／levels／skills／prose；3 strays 全部進入正文（見下）。

## 四、抽看與疑點（均未改）

1. **冰火雙亟功 price「+1000」**：原文 b3「D 級： +1000」、b6「C 級： +3000」、b11／b16／b21 對應 +6000／+12000／+24000，JSON `price` 逐字相同、`level` D–S 正確、`prerequisite` 取各行「前提」。此為原文加價寫法，不補支線字母，**正確保留**。
2. **婆羅魔經標題「Ｄ＋１０００」**：已作基礎列（label 婆羅魔經（內功）、price Ｄ＋１０００、text b3–4），另列絕息／煉骨／鍛筋三關各Ｄ＋１０００；四筆價與 b1/b5/b10/b14 一致。分級購買不塞 oncePrice，取捨合理。
3. **紫霞神功 prerequisite**：`prerequisite`＝b5「習得此功法必須先具有高深內功修爲…」，oncePrice＝b4 C+1200，summary＝b3，skill text＝b6–10。原文無「前提：」欄名但屬明示前提句；本魚接受為前提句（同類：上天下地至尊功 b4「修煉此功需要東方系血統…」）；若採「僅認前提欄」嚴格口徑，兩檔可回退正文，列疑點不改。
4. **黑暗修羅道**：6 招式 skills 名稱／level（D/DD/C/CC/B/A）／price（D+500、DD +1000、C+1500、CC +2000、B+3000、A+8000）逐項對 b4/9/13/21/25/31；b3 入 prose「等級」；stray p12+1「每多使用2點電磁力量，則武器傷害+1…」正確接在第二式地獄輪迴劍正文末，無誤吃下一式標題。
5. **將軍令**：5 列 D–S，名稱銅鎧甲／銀戰袍／金縷衣／黃袍身／蓋天裳與全形價格一致；stray p23+1（第四階級…）接於黃袍身 b23 後、p31+1（第五階級…）接於蓋天裳 b31 後，位置正確。b23/b31「先決：…」保留在列 `text`（未另填列 prerequisite，schema 選填；無資訊缺失），列體例疑點。
6. **戰鬥中回覆**：oncePrice C+3000、prerequisite（死硬 5…）、summary b3、skill text b4–8（引用段＋啓動＋1–3 條效果）齊全。b5「消耗 5 點意志以及一個整輪動作」是正文句，原文無「動作／消耗」欄，故 action/cost 保持 null 屬合理（meta 只依原文欄位）。
7. **生體自構法**：essence 魔幻本質、prerequisite、summary、prose 特殊、skill 多重皮膚構造（D／D+1000／迅捷動作／1點能量／自身／傳奇操控/輪）逐一對 b2–14；effect b15–21 完整保留「研發：」「增幅：」原始段（允許），射程／範圍「無」依原文保留（非缺值），列體例疑點。
8. **能量護體_外套**：2 skills 能量護體（D／D+1000／護身勁）、能量外套（C／C+2000／護身勁／先決能量護體）；升級五級與增幅／各級效果文字全在正文，無誤吃。`note` 取原文「護身勁」。
9. **帝胄心經**：11 skills 名稱／level／price／prerequisite 對 b7–70 正確（含 神威九重「應用技」入 note、龍帝之胄 prerequisite 取前置 b61）。注意 8 個技能（龍氣之軀、天命之胄、御靈之胄、遁影游龍、龍王之胄、金剛之胄、神威九重、龍魂之鏈）之 `text` 首段仍保留原文「前提技能：…」，同時已抽入 `prerequisite`（原文字串、無改寫，屬重複呈現）；龍魂之鏈本身 S／+12000，但因原文 b60 僅有「AA 級能力」分組標題，仍歸 AA 分節／branch。兩者列體例疑點，未改。
10. **其他抽看**：上天下地至尊功 b5「D 或 C」併列為 D/C 兩列、共用 b7–15 正文與 b6 special，A「天罡氣決」原文無價故 price null；冰心訣 7 列 level 第一重…第七重、要求入列 prerequisite、b3–4 入 prose（標題修煉說明）；九死邪功 8 列 DD/BB 價階依原文；嫁衣神功 9 列（層＋副標）與 4 prose；智識 oncePrice 10 XP、七曜之氛 12XP；氣海無涯 3 prose、oncePrice B+4500；滄海殺法 7 招式（含 DD/AA）與 3 prose；青雲 4 列、summary ""（原文無總描述）、b1 作 prose title；修羅不死身 oncePrice B+4000；金鐘罩 5 列 D–AA、price「800 分」等原文。以上皆與原文相符。
11. **冰火特殊技 meta**：吸納／霜炎斬／冰火雙翼的購買價（C+3000／B+4000／A+6000）只寫在正文句子，skill `price`／`level` 留 null、branch=特殊技；依「meta 只取原文欄位」不強行推論，列疑點。玩家正文仍完整含價。
12. **總結**：本批無確認錯誤可修；上述第 3、5、7、9、11 組及頁名綴字屬體例口徑，未改，供 parent 裁定。

## 五、執行紀錄

- 未修改任何 `data/jiyi/*.json`。只以官方 renderer 重產生 20 個 `reader/samples/jiyi_<id>.html`。
- 官方：`python build/check_resource_json.py <20>` → files 20 bad 0；`python build/render_resource.py <20>` → rendered 20。
- 獨立重驗（修後）：玩家文字非原文子串 **0**（不含結構欄）；regex **0**；ref **0**；notes [] **20/20**；orphan 0；rank mismatch 0；同名 feature 重複 0；levels 必填欄 0 缺；block/stray 實質漏段 **0**。
- 臨時腳本與輸出（`_rj6_*`、根目錄臨時 dump）已刪除；未改其他批次、scripts、索引或站點。
