# 技藝 R3-2 覆核報告（J4／J5／J6，52 檔）

- 日期：2026-12-29。範圍：`_JIYI_BATCHES.md` J4 16 檔＋J5 16 檔＋J6 20 檔（共 52 檔）之 `data/jiyi/<id>.json`、對應 `reader/samples/*.html`、本報告。
- 方法：另寫獨立臨時腳本（`_R3_2_audit.py`，收尾已刪），逐檔以 `sys.path.insert(0,'build'); import rule_digest as R; R.parse_blocks('資源/技藝/'+rel)`＋`R.parse_strays(rel)` 重驗；未沿用 writer／R2 的 self-check。人工快速抽看：一字電劍、六翼刀法、劍道十三章、飛燕劍、翔流活心無銘劍、虛刀流、玄鐵劍法、冰火雙亟功、黑暗修羅道、將軍令。

## 一、總結

- **RESULT: ok — 52/52 PASS（J4 16／J5 16／J6 20）。確認錯誤 0；本輪未修改任何 JSON。**
- 保真 52/52、覆蓋 52/52、結構 52/52、衛生 52/52。
- 原文合計 **2084 blocks＋8 strays**（J4 615/3、J5 894/2、J6 575/3）；無實質漏段。
- 官方重跑：`python build/check_resource_json.py <52 檔>` → **files 52 bad 0**；`python build/render_resource.py <52 檔>` → **rendered 52**（52 個 J4–J6 samples 已更新）。

| 批次 | 檔數 | blocks/strays | levels | features | skills | attachments | prose | 保真 | 覆蓋 | 結構 | 衛生 |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|
| J4 | 16 | 615/3 | 4 | 0 | 99 | 1 | 12 | 16/16 | 16/16 | 16/16 | 16/16 |
| J5 | 16 | 894/2 | 13 | 16 | 163 | 2 | 21 | 16/16 | 16/16 | 16/16 | 16/16 |
| J6 | 20 | 575/3 | 55 | 0 | 36 | 0 | 16 | 20/20 | 20/20 | 20/20 | 20/20 |
| **合計** | **52** | **2084/8** | **72** | **16** | **298** | **3** | **49** | **52/52** | **52/52** | **52/52** | **52/52** |

## 二、R2 已修項目逐項重驗

| 批次 | 項目 | 重驗證據 | 結果 |
|---|---|---|---|---|
| J4 | 一字電劍 skill.level 漏填 | `jiyi_一字電劍.json` 唯一 skill「一字電劍」之 `level="D"`；原文 b6「價格： D+500」，`price="D+500"`、top `oncePrice="D+500"`；其他欄位與原文一致 | **通過** |
| J4 | 古之六劍 summary 去「分類：技藝」 | summary 以「悲傷大陸的傳古劍技…」開頭，不含「分類」前綴；去空白正規化後與原文 b3 去掉「分類：技藝」的正文 **逐字相等**（449 字），無少字、無補寫 | **通過** |
| J4 | 唐門絕技-金蛇捕影 summary 去「分類：技藝」 | summary 以「唐門武學聞名的天下的莫過於暗器與機關…」開頭；去空白正規化後與原文 b3 正文 **逐字相等**（295 字），附註「特殊地，要求白刃 4…」仍在 | **通過** |
| J5 | 飛燕劍 最終奧義 branch | skill「奧義·飛燕姬神恍舞」之 `branch="最終奧義"`；原文 b22 分妖／斬／舞／魔劍技·雷光／最終奧義五大分組；其餘 24 個 skill 的 branch 仍為原分組，無誤改 | **通過** |
| J6 | 0 修（R2 未改 JSON） | R2 報告明載未改；20 檔 JSON mtime 全為 `12-28 21:52:55`（writer 產出時間，早於 RJ6 覆核），其後無改動；現行檔全量重驗 PASS | **通過** |

- 重驗未發現上述修正引入新問題：summary 未截短或改字、branch 未影響其他技能、level 修正未動價格／前提／effect。

## 三、全量腳本結果

- **保真**：玩家內容欄位切段（summary、levels/features/skills/attachments/prose 內文與 meta、top 欄位）逐段正規化回查原文 blocks/strays；**非原文規則文字 0**。唯一非原文者為結構欄：section title、level、branch、group_by 及 3 個名單指定 name（唐門絕技-金蛇捕影、葵花寶典_辟邪劍法、能量護體_外套），共 69 個結構字串（J4 5／J5 28／J6 36），均非規則正文。
- **覆蓋**：以「整段比對 → 去欄位前綴 → token 比對」三層檢查 2084 blocks＋8 strays；**實質漏段 0**。殘餘 30 個 token（J4 7／J5 11／J6 12）全為欄位標籤或頁題綴字，非內容：
  - J4：古之六劍「價格／前提」標籤（內容已在 price／prerequisite／text）；唐門頁題「唐門絕技其一 . 金蛇捕影」→ 名單 name；末日頁題「（武學・劍招）」類型綴字（name、oncePrice 已收）。
  - J5：百分百被空手接白刃「價格／前提」標籤（內容已在 price／prerequisite）；霸刀三式頁題「技藝-」前綴；鴻翼刀法八式「要求」標籤（內容已在各 skill.prerequisite，抽樣核第一式／第四式確認）。
  - J6：九死邪功／帝胄心經／氣海無涯／紫霞神功／黑暗修羅道 頁題括號類型綴字（心法、護身勁等）；滄海殺法七式「需求」標籤（內容已在各 skill.prerequisite）。
  - 以上頁題綴字均與 R2 已披露的體例取捨同類，未補入玩家正文。
- **結構**：官方 validate 52/52 PASS；levels 必填欄（level/label/price/pool/trees/traits/text/special）無缺；trait↔feature 同名同級 **orphan 0**（J5 葵花寶典 16↔16 配對、rank 一致）；同名 skill（name+level+branch）重複 0；features text 空 0；skills/attachments 標題邊界無誤吃下一標題（全量切段＋抽看）。
- **衛生**：玩家 regex（`§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄`）**0 命中**；`ref` **0**；`notes=[]` **52/52**。

## 四、高風險檔抽看（皆 PASS，無新錯）

- **一字電劍**：level=D 修正到位；summary、text、effect（保留「特殊：」原標籤）對原文；oncePrice/prerequisite 一致。
- **六翼刀法**：D/C/B/A 四級 levels rows、價格（D+1000／C+3000／B+6000／A+9000）與每級兩段效果完整；無動作欄，走 levels 合理。
- **劍道十三章**：11 skills、`oncePrice` 依原文；章價 CD+3000／BC+3500／AB+5500 與章次 level（C/B/A）逐項相符；兩條 strays 位置不變、無誤吃。
- **飛燕劍**：5 levels（D–S）＋25 skills；最終奧義 branch 已修正；兩條 strays 位置正確；其餘 branch 維持妖／斬／舞／魔劍技·雷光。
- **翔流活心無銘劍**：6 組 skills（6/6/5/4/8/5/8）＋6 prose；分支名與原文分組一致；skill 子技名稱與原文對應，未見跨組誤吃。
- **虛刀流**：7 式＋8 奧義；7 個式 skill branch「虛刀流式」、8 奧義 branch「虛刀流奧義」；DD/CC/BB 價原樣保留。
- **玄鐵劍法**：4 境界 skills（D／C／B／A，D+600…A+6500）＋11 技能樹 skills；「（需…）」已入 prerequisite，未留於名稱；branch 分組正確。
- **冰火雙亟功**：5 levels（D–S；price「+1000」等原樣）＋3 特殊技；特殊技購買價仍在正文（skill.price null，R2 已列體例疑點）；無漏字。
- **黑暗修羅道**：6 式 skills，level D/DD/C/CC/B/A、price D+500…A+8000 與原文逐項一致；1 stray 仍在第二式正文末；prose「等級」完整。
- **將軍令**：5 levels（銅鎧甲…蓋天裳）與全形價一致；2 strays 仍分別接在第四／第五階正文；「先決：」保留在 text（R2 已列體例疑點）。

## 五、新發現問題

- **確認錯誤 0（已修 0、未修 0）**；未修改任何 J4–J6 JSON。無新增保真、漏段、ORPHAN、rank、regex、ref、notes、必填或誤吃問題。

## 六、遺留疑點／灰色取捨（沿用 R2，未改，不影響 PASS）

1. J4 劍道十三章雙字母章價（CD/BC/AB）為原文寫法；太玄「特性：武器嫺熟（劍）」無詳述，保留 prose；氣魔劍／唐門行內「需求／要求」留在正文；古之六劍原文僅五主招（未補第六招）。
2. J5 玄鐵劍法 DD+1500、虛刀流 DD/CC/BB、鴻翼第四式 CC+3000 的 skill.level 為 null（原文無級名）；虛刀流「分類」留在 text；翔流共用價與子技表示、飛燕劍增幅上限矛盾、霸刀三式「兩個招式」實列三式、鬥流血法「刃身之壹?焰丸」缺字均照原文。
3. J6 冰火雙亟功各級 price 只寫「+1000」等、特殊技無 price／level；紫霞神功 prerequisite 取明示前提句；將軍令「先決」留在列 text；帝胄心經 8 技 text 首段重現「前提技能：…」；生體自構法 range/area 原文即「無」；頁題括號類型綴字未收入正文。

## 七、執行紀錄

- 未修改資料：52 個 JSON 皆未改動；僅 `build/render_resource.py` 重產 52 個對應 `reader/samples/jiyi_*.html`。
- 官方檢查：`check_resource_json.py` 52 檔 → files 52 bad 0；`render_resource.py` 52 檔 → rendered 52。
- 臨時腳本與輸出（`_R3_2_audit.py`、`_R3_2_audit.out.txt`）收尾已刪；未改其他批次、scripts、索引或站點檔。
