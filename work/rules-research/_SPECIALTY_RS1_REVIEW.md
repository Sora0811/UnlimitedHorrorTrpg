# 專長 R2 獨立覆核 — RS1（非戰鬥、非輪迴隊 61 檔）

- 根目錄：`D:\Codex\UHTRPG rulebook`
- 範圍：pilot 5（特殊身份／洞察人心／鋼鐵意志／方向感／穿透）＋ SB1 29 ＋ SB2 24 ＝ 58 檔；經主線訊息特許擴增，補做原清單漏列的 **美麗陷阱／悄無聲息／賽車手** 3 檔。合計 **61 檔**（＝五個原文檔全部條目：建卡 5＋互動 9＋心智 7＋生理 15＋超魔 25）。
- 原文權威：自寫腳本直接呼叫 `build.rule_digest.parse_blocks('資源/專長/<rel>')`；未使用 writer 的 build script 結果作為判準。
- 自寫審核：`_SPECIALTY_RS1_audit.py`（58 檔全量，臨時已刪）；3 條新增以同一體例另寫 builder／audit 重驗（臨時已刪）。

## RESULT

**RESULT: PASS — 61/61 檔；confirmed data errors 0。**

- 獨立 audit：原 58 檔 **58/58 PASS**；新增 3 檔 **3/3 PASS**；合計 **61/61 PASS，errors 0**（4 條 whitespace-normalized allowed，見下）。
- `check_resource_json.py`：**files 61 bad 0**。
- `render_resource.py`：原 58 檔 58/58 rendered；新增 3 檔 3/3 rendered；`reader/samples/specialty_*.html` 對應 61/61 存在且非空。
- 原文簡單 blocks：**323/323 有去處**（61 條目範圍內）；五檔原文全部 334 blocks，其餘 11 段＝建卡類別前言 p1–p4（4）＋超魔類別前言／組別小標 p1–p5、p29、p55（7）。
- levels 合計 **95**、prose sections 合計 **31**。
- regex（`§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG`）：**0**。
- `ref` 鍵：**0**；`notes`：全部 `[]`；`essence`：全部 null。
- `price`／`oncePrice`：所有層級皆 **null**（非 null 0 筆）。
- 新增 XP／點數換算：**0**；JSON 內 XP 字樣僅 `語言` 原文兩處（「1XP」「3XP」），均為原文子串。

| 批次 | 檔數 | levels | prose | 原文 blocks | audit |
|---|---:|---:|---:|---:|---|
| pilot 5 | 5 | 13 | 2 | 42 | 5/5 PASS |
| SB1 | 29 | 75 | 5 | 205 | 29/29 PASS |
| SB2 | 24 | 0 | 24 | 52 | 24/24 PASS |
| RS1 補做 3 | 3 | 7 | 0 | 24 | 3/3 PASS |
| **合計** | **61** | **95** | **31** | **323** | **61/61 PASS** |

## 全量驗證方法與結果

1. **條目一一對應**：由原文 blocks 自行辨識 61 個專長標題（建卡 5、互動 9、心智 7、生理 15、超魔 25）。61 個名稱全部找到，無 JSON 缺檔、無範圍內異名；61 個 JSON 的 `id`、`name`、`source` 全對應原條目。
2. **category/subcategory**：建卡專長/null（5）、一般專長-互動系（9）、一般專長-心智系（7）、一般專長-生理系（15）、超魔專長-一階（12，含 pilot 穿透）/二階（10）/三階（3）全數正確，共 61/61。
3. **level 只依原文明示級**：以每條原文實際出現的 `N 級：` heading 比對 rows 的 `level`、數量、順序與 label；61/61 一致，未由標題括弧補級。無 heading 的超魔條目一律不建 levels。
4. **玩家文字保真**：每個 level text／prose text 的段落都回查該條原文 block 的子集；另做「原文內容行 → JSON 玩家文字」逐行覆蓋與原順序檢查。結果：全部子集、全部覆蓋、順序一致；無改字、異體、標點、全半角。
5. **玩家文字例外**：僅 4 個段落是把同一 block 內 `<br>`／CRLF 接為單空格（原文有斷行），屬共同 brief 允許的「段內 CRLF→單空格」，不改任何字：
   - `靈異第六感` p27（「… \n 人物在感知…」→單空格）；
   - `狼孩 / 人猿泰山` p40、p41（`<br>`／CRLF 接行，兩段）；
   - `幽默（誤）大師` p67（「1 \r\n 點意志力」→「1 點意志力」）。
   這 4 條為 audit 的 allowed warning，不是內容錯誤。
6. **結構性欄位前綴**：`前提：`／`先決條件：` 入 `prerequisite`；`特殊：`／`注：` 入 prose title；`描述：`／`效果：` 前綴依既有戰鬥系體例去除（見新高風險項）。條名、描述性引言、各級正文皆保留。
7. **原文覆蓋**：每條範圍內 blocks 逐行檢查，名稱／前提／level heading／`特殊：`／`注：` 前綴皆入結構欄，其餘內容行皆入 text；323/323 無漏。無 JSON 條目多出（61 對 61）。
8. **結構**：TOP keys 完整且無多餘（無 `ref`）；sections 只含 levels/prose；level row 的 `price/pool/special` 全 null、`trees/traits` 全 `[]`；prose title 與原文前綴一致；超魔單一 prose「說明」。

## 新高風險／補做 3 條（全部 PASS）

| id | 原文 | blocks | levels（級：label） | prose | 覆蓋去向 |
|---|---|---:|---|---:|---|
| `specialty_美麗陷阱` | 互動系專長 p25–28 | 4/4 | 1：2 級 | 0 | p25=name；p26=prerequisite（需求傾城之貌 2 ，掩飾技能 3 級）；p27=level 2 label；p28=text |
| `specialty_悄無聲息` | 生理系專長 p66–73 | 8/8 | 3：1 級：無聲無息、2 級：落葉無蹤、3 級：虛無縹緲 | 0 | p66=name；p67=prerequisite（**先決條件：**需求敏捷 4 ，躲藏技能 2 級）；p68–69=level 1；p70–71=level 2；p72–73=level 3 |
| `specialty_賽車手` | 生理系專長 p82–93 | 12/12 | 3：1 級：極速漂移、2 級：直道飛馳、3 級：野地疾行 | 0 | p82=name；p83=prerequisite（需求敏捷 3 ，駕駛技能 2）；p84 `描述：` 空前綴（結構性去除）；p85–87=level 1（描述＋效果）；p88–90=level 2；p91–93=level 3 |

- **賽車手 p84**：原文獨立 `<p>描述：</p>`，其後每級第一段（「華麗的駕駛技巧。」等）為該級描述、再接效果。依既有戰鬥系（如 `鞭撻`）體例，`描述：` 前綴不作為玩家文字；各級描述與效果兩段都保留在該級 `text`（`\n\n` 分段）。p84 有去處（結構前綴），無文字遺漏。
- **美麗陷阱** 只建實際標註的 2 級（標題括弧「（2）」未另造其他級）；**悄無聲息** 三級皆有級名；**賽車手** 三級皆有級名。
- 3 條 `prerequisite` 分別照原文：重要性質中含全形逗號、空格皆保留；`先決條件：` 前綴去除後欄值為「需求敏捷 4 ，躲藏技能 2 級」。
- 3 條 `price/oncePrice` 全 null、無 XP 換算、`notes:[]`、無 `ref`、regex 0；check 3/3 PASS、render 3/3 rendered。
- 補做後原檔條目覆蓋率＝**61/61**（先前因名單漏列造成的 3 條缺口已補齊）。

## 原 58 條高風險抽看（全部 PASS；摘要）

- **特殊身份** p5–20：levels = `["1","2","3","5"]`，**無 4 級**（原文明示「本專長不存在 4 級」）；5 條「特殊：」合為 prose，文字保留。未按標題「（1~5）」補 4 級。✔
- **鋼鐵胃袋** p5–9：標題寫「（2）」，原文實際只有「3 級：」；JSON levels = `["3"]` 且僅 1 列，未造 2 級。依規則以「原文實際標註級」為準。✔
- **強效** p12：標題與正文同一個 `<p>`（`強效 \n 你可以增幅…`）；JSON `name:強效`、prose 文字由「你可以增幅自己的法術：」起，原文 `<br>` 後文字無漏。✔
- **血之代償** p19–20：標題無冒號；`name/id` 正確，prose 全文保真。✔
- **血液超魔** p21–22：原文標題跨 span 作「血液超 魔」；JSON 依名單 `name/id:血液超魔`（標題空格屬結構，非正文），正文保真。✔
- **法術引導** p46–54：無級標註、無前提；單一 prose「說明」，8 段內文順序與文字完整（含 p47–54）。✔
- **狼孩 / 人猿泰山** p40–41：JSON `id: "specialty_狼孩 / 人猿泰山"` 保留 `/`；檔名為 `specialty_狼孩 __ 人猿泰山.json`、sample 同名（`/`→`__` 慣例）；`prerequisite: 需求智力1以下`；levels = `["3"]`；p40（標題／前提／3級頭／正文）與 p41 均覆蓋。✔
- **穿透** p6–7：無級標註，prose「說明」，一階，`prerequisite:null`。✔
- **超魔前提**：`龍語吟唱`「必須有強效」、`法術瞬發`／`無表徵施法`「必須有定發和默發」、`完美`「必須有龍語施法」、`強力穿透`「穿透」，均由原標題的前提句拆入 `prerequisite`；其餘超魔 null。✔
- **特殊身份前提**：原文「前提：無」→ `prerequisite:null`（共同 brief 規則）。✔

## 疑義／慣例備忘（未改）

1. **超魔 prerequisite 字面**：原文用「前提必須有強效」「前提穿透」，JSON 值為去掉「前提」後的「必須有強效」「穿透」，渲染統一加「前提：」；屬結構欄慣例，文字語意無改。若要求欄值保留「前提」二字，需主線統一裁定。
2. **`血液超魔` 名稱與原文標題空格**：原始標題為「血液超 魔」（跨 span 空白），JSON 採名單的「血液超魔」；若要求逐字保留標題，需另定 `name` 例外策略（目前依名單與既有 SB2 報告）。
3. **4 條 CRLF→單空格** 如上；均非改字，記錄備查。
4. **3 條補做前**：原 `_SPECIALTY_BATCHES.md`／`_SPECIALTY_REMAIN_BATCHES.md` 未列這 3 條，已由主線特許擴增補做；現無遺留缺檔。

## 修改與產出

- 原 58 檔 JSON **未修改**（無 confirmed error）。
- 新增 3 檔：`data/specialty/specialty_美麗陷阱.json`、`specialty_悄無聲息.json`、`specialty_賽車手.json`。
- 重新 render：原 58 檔＋新增 3 檔，共 61 個 `reader/samples/specialty_*.html` 已生成；新增 3 個 sample 為 `specialty_美麗陷阱.html`、`specialty_悄無聲息.html`、`specialty_賽車手.html`。
- 新增本報告 `work/rules-research/_SPECIALTY_RS1_REVIEW.md`；臨時 audit／builder 腳本與暫存檔已清理。
- 未改 scripts、其他批次、索引或站點檔案。
