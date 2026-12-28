# 血統 X6 獨立覆核報告（RX6，21 檔）

- 範圍：`_XUEZAO_BATCHES.md` X6 名單 21 檔（BLACKLIGHT原型體、Vendread、不可視狼人、凶兆先生、月之民、現人神、知識與歷史的半獸變化、觀察者效應綜合症、觸手怪、雙王血統、九重、雷娘（lang）龍、鴿子、光石網絡守護者、原始異蟲、夜兔、神族PROTOSS、賽亞人、鐵血戰士、巨噬蠕蟲、黃衣之王）。
- 方法：自寫 `_rx6_*` 腳本（收尾已清）全量重驗，未沿用 writer self-check。用 `R.parse_blocks('資源/血統/'+rel)`＋`R.parse_strays`；逐欄位切段回查原文子串（含 summary／levels 全欄／traits／features／skills 全欄／attachments／prose title,text）；block 覆蓋；trait↔feature 同級同名同 rank 雙向 orphan；level／skill 原子區段歸屬（正向包含＋反向覆蓋）；skill 內重複 meta 欄偵測監看誤吞；玩家 regex、ref、notes；另人工抽看高風險檔（原始異蟲、雷娘、神族PROTOSS、黃衣之王、觀察者效應綜合症、月之民、雙王血統、賽亞人、觸手怪）。
- 前輪 RX6 留下的 `_rx6_*` 暫存已檢查並重用其結果；本輪重新全量跑過，不採信其舊輸出。

## 總結

| 項目 | 結果 |
|---|---|
| validate `check_resource_json.py` | PASS 21/21（bad 0） |
| render `render_resource.py` | rendered 21/21（含修後重 render） |
| 原文保真 | 玩家文字切段 3361 段：3342 精確子串、9 段僅段內換行併單空格（已披露）、10 段為區段標題／附件 relation（非規則文字，見下）；規則文字非原文 **0** |
| 原文覆蓋 | 2189 blocks＋0 strays；實質漏段 **0**（10 個 token 旗標皆為下列標題／異寫／裝飾線） |
| 結構 | orphan（雙向）0；rank mismatch 0；traits 251＝features 251；same-name 重複僅神族 A 雙分支「力場護盾」1 組（合理） |
| skills 誤吃 | 修後 0（區段正向/反向 0、重複 meta 僅 1 組原位雙「效果：」，見下） |
| 玩家 regex | 0 |
| `ref` 欄 | 0 |
| `notes` | [] 21/21 |
| 合計 | levels 94、traits 251、features 251、skills 105、attachments 5、prose 11、summary 1918 字 |

## 每檔結果

| id | blocks | levels/features/skills/prose/attachments | 保真 | 覆蓋 | 結構 | 衛生 |
|---|---:|---|---|---|---|---|
| bloodline_BLACKLIGHT原型體 | 272 | 4/22/24/1/0 | PASS* | PASS* | PASS | PASS |
| bloodline_Vendread | 70 | 4/12/0/1/0 | PASS* | PASS* | PASS | PASS |
| bloodline_不可視狼人 | 55 | 5/10/0/1/0 | PASS（1 WS） | PASS | PASS | PASS |
| bloodline_凶兆先生 | 36 | 4/11/0/0/0 | PASS | PASS* | PASS | PASS |
| bloodline_月之民 | 51 | 4/13/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_現人神 | 33 | 4/6/0/0/0 | PASS（1 WS） | PASS | PASS | PASS |
| bloodline_知識與歷史的半獸變化 | 56 | 5/13/0/0/0 | PASS | PASS* | PASS | PASS |
| bloodline_觀察者效應綜合症 | 57 | 4/8/12/2/0 | PASS* | PASS* | PASS | PASS |
| bloodline_觸手怪 | 250 | 4/6/22/0/0 | PASS（修後，1 WS） | PASS | PASS | PASS |
| bloodline_雙王血統 | 87 | 4/13/0/0/0 | PASS | PASS* | PASS | PASS |
| bloodline_九重 | 26 | 3/5/0/1/0 | PASS* | PASS* | PASS | PASS |
| bloodline_雷娘（lang）龍 | 224 | 5/12/13/3/3 | PASS（修後，1 WS）* | PASS* | PASS | PASS |
| bloodline_鴿子 | 126 | 5/11/8/1/0 | PASS | PASS | PASS | PASS |
| bloodline_光石網絡守護者 | 57 | 4/7/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_原始異蟲 | 358 | 5/25/25/1/0 | PASS（修後，2 WS）* | PASS | PASS | PASS |
| bloodline_夜兔 | 45 | 4/10/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_神族PROTOSS | 129 | 9/20/1/0/2 | PASS（2 WS） | PASS | PASS（A 雙分支同名） | PASS |
| bloodline_賽亞人 | 45 | 5/11/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_鐵血戰士 | 42 | 3/7/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_巨噬蠕蟲 | 49 | 4/15/0/0/0 | PASS | PASS* | PASS | PASS |
| bloodline_黃衣之王 | 121 | 5/14/0/0/0 | PASS | PASS | PASS | PASS |

`*` 見下方「非原文但屬結構／已披露」；「覆蓋 PASS*」指無實質漏段、僅旗標為標題或異寫名。

## 已修（確認錯誤）

1. **`bloodline_原始異蟲` A 技能「天啓」漏列、前一技能「亞空穿行」被覆蓋（本輪新修）**
   - 原文 b348「天啓」、b349「花費：A+4000」、b350–b358 動作／能耗／射程／目標／範圍／持續／描述／效果。writer 解析器只以「價格：」為技能錨點，故「天啓」只以「花費：」列價時被吞進前一技能；原 JSON「亞空穿行」的 action／cost／range／area／target／duration 已變成天啓的值，text 併入兩段描述、effect 併入天啓效果（含「天啓」名稱段）。
   - 最小修正：拆出獨立 skill「天啓」（A、price `A+4000`、b349–b358 各欄）；「亞空穿行」還原為 b335–b347（action 見下／目標自身／範圍無／描述「你能輕鬆的穿越空間。」／effect 至「本能力每場景可以使用血統等級/次。」）。原文一字未改，只重新分欄。修後原始異蟲 skills 24→25，反向區段覆蓋 0。
2. **`bloodline_原始異蟲` S 特性「原始暴怒」誤吞 D 級技能樹與全部技能（前輪留存修正，本輪重驗成立）**
   - 原文 b109「原始暴怒：你獲得S級免疫負面心靈效果和眩暈點數。」，b110 即「變異D級技能樹」。已收至 b109 單句；D/A 技能樹仍各歸 skills。
3. **`bloodline_雷娘（lang）龍` C 技能「無雙獵人」price 誤併入「本能力共有3個效果：」（前輪留存修正，本輪重驗成立）**
   - 原文 b101「價格：C+2000」、b102「本能力共有3個效果：」、b103 起為被動效果。已改為 price `C+2000`、effect 以 b102 開頭。
4. **`bloodline_觸手怪` C 技能「狂暴鞭撻」duration 誤併入「鞭撻：…」「例：…」（前輪留存修正，本輪重驗成立）**
   - 原文 b133「持續：特殊」、b134「鞭撻：…」、b135「例：…」。已改為 duration `特殊`，b134–b135 移入 effect；原文未改字。

## 非原文但屬結構／已披露（不改）

1. **prose title `總述`（7 檔）**：BLACKLIGHT原型體、Vendread、不可視狼人、觀察者效應綜合症、九重、雷娘（lang）龍、原始異蟲。原文無此小標，屬通用區段標題；比照 RX9「區段標題非玩家文字」不列保真失敗。
2. **attachments.relation（雷娘 ×3）**：`血統專屬改造` ×2、`血統專屬物品` ×1，為 schema 結構關聯值（非原文句子）；`name`／`text` 全為原文。比照 RX4 對 relation 的慣例列為結構值，不改（RX9 對閻魔採較嚴標準，此處如 parent 要全庫一致可另行考慮）。
3. **10 個覆蓋旗標（均非漏段）**：
   - 頁標題 6：BLACKLIGHT 原形體、血統：Vendread、凶兆先生血統、知識與歷史的半獸變化、雙王血統、雷娘（lang）龍 → 由批次 name 承載（原名／空格／「血統：」前綴差異）。
   - 特性行名 vs 詳述標題異寫 3：Vendread「復仇死者誕生」← b21「復仇死者的誕生」；九重「機械操控」← b12「機械操縱」；巨噬蠕蟲「粗糙外皮」← b18「粗糙表皮」。feature.name 依 trait 名，正文完整保留，屬原文異寫，已披露。
   - 觀察者 b2 的兩行 `====…` 裝飾分隔線未收。
4. **9 段換行併單空格（已披露）**：不可視狼人 1、現人神 1、觀察者效應綜合症 1、觸手怪 1、雷娘 1、原始異蟲 2、神族PROTOSS 2；非空白字元全同原文。
5. **神族PROTOSS**：A 級「聖堂武士」「末日執政官」為分支頁首列；光明／黑暗聖堂武士各有「力場護盾」，故 A 同名同文重複 1 組、屬原文雙分支（rows 皆以 branch 標明）；S 級「暮光審判」S+16000 列為獨立 skill（原文標「可選：」）。
6. **原始異蟲共用負特性**：b9「原始抗拒」、b10「基因編輯」為各級 trait 行都會列出的共用特性；JSON 在各 level feature 重複同文（逐級 trait 齊全）。故 level 區段檢查報 10 筆共用文字不在單一該級區域，非漏段或錯配。
7. **20 筆無詳述 trait**：屬性自由分配類以該級「屬性：」句為 feature.text（凶兆先生 D/C/B、月之民 D/C/B/A、雙王血統 D/C/B/A）；其餘以特性名為 text（BLACKLIGHT D/C/B/A 單／屬性上限突破、雷娘 S 屬性突破、鴿子 S 單屬性上限突破、原始異蟲 B/A 單／屬性上限突破、巨噬蠕蟲 D 黑暗生物）。已確認原文無對應詳述小標。
8. **黃衣之王裝備數值**：「永恆的黃衣」「虛假的面具」「提升 - 永恆的黃衣」各級裝備 stats 留在對應 feature.text（原文無獨立價格／技能樹）；故 B「傾城的假面」、A/S「提升 - 永恆的黃衣」正文內含裝備名段「虛假的面具」，非誤吞 sibling。
9. **觀察者／BLACKLIGHT 段內逐行拆 atom**：為還原 D 級表格與同段多技能（原 HTML 多行同一 `<p>`），按行拆後以 `\n\n` 連接；可能出現句中斷段（如觀察者「固有結界指令」之 `Reality\n\nmarble`），字詞仍逐一原文子串，屬排版取捨。
10. **觸手怪「神經毒素-催眠」**：原文 b110、b111 連續兩行皆以「效果：」開頭，JSON effect 合併兩段（去第二個欄位標籤），非誤吞下一技能。
11. **writer 報告數字**：`_XUEZAO_X6_report.md` 仍記 skills 104；修後實計 105（原始異蟲 25）。本報告未改 writer 報告，供 parent 知悉。

## 驗證（修後）

- `python build/check_resource_json.py <21 files>` → PASS 21、bad 0。
- `python build/render_resource.py <21 files>` → rendered 21（samples 已更新）。
- 自寫全量稽核：blocks 2189／strays 0；orphan 0；rank mismatch 0；regex 0；ref 0；notes [] 21/21；skill 區段反向覆蓋 0、重複 meta 僅上述合法 1 例；原文非子串規則文字 0。
- 人工抽看：原始異蟲（找到並修天啓）、雷娘、神族PROTOSS、黃衣之王、觀察者效應綜合症、月之民、雙王血統、賽亞人、觸手怪；未再見確認錯誤。
- 臨時 `_rx6_*` 腳本與輸出已清理；未改其他批次、scripts、索引或站點檔。
