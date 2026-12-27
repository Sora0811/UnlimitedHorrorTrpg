# XIUZHEN X1 精修報告

- 批次：修真 X1（5 份）
- 精修對象：`data/xiuzhen/xiuzhen_一念斬三生.json`、`xiuzhen_三生命運紫闕天書.json`、`xiuzhen_上清神霄感應雷法真傳.json`、`xiuzhen_五仙道.json`、`xiuzhen_劍仙.json`
- 原文：`Resource/資源/修真/<名>/index.html`，以 `build/rule_digest.py` 的 `parse_blocks(src)` 取段；段號 `pN` 即 REG 段號，五仙道另承接 HTML 游離文字 `p85+1「體內循環」`。
- REG：`work/experiment/v6/reg/xiuzhen_<名>.md`
- 範圍：只改上述 5 個 JSON，新增本報告；未改其他 JSON，未跑索引／站點腳本。依指示執行 `render_resource.py`，連帶更新既有的 `reader/samples/xiuzhen_<名>.html` 5 檔。
- 取文方式：所有玩家文本逐段取自 `parse_blocks`（五仙道含 `p85+1`），以 `\n\n` 連接；只移除欄位標籤（`描述：`／`效果：`／`特殊：`／特性名 `名稱：`）與技能範圍內不屬於該技能的下一節標題；原文用字、異體字、錯字、標點與段內空白照錄，行尾 `\r\n` 正規化爲 `\n`。

## 一、總覽（最終狀態）

| 檔 | levels 列 | features | attachments | skills | prose 區塊 | level traits 筆數 | summary 字數 | 玩家文字字元數（不含 ref） |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 一念斬三生 | 1（一次性） | 4 | 0 | 0 | 1 | 4 | 39 | 1,087 |
| 三生命運紫闕天書 | 9 | 23 | 2 | 13 | 1 | 23 | 347 | 8,438 |
| 上清神霄感應雷法真傳 | 8 | 17 | 1 | 23 | 1 | 17 | 86 | 5,561 |
| 五仙道 | 9 | 17 | 2 | 21 | 1 | 17 | 46 | 9,207 |
| 劍仙 | 9 | 18 | 0 | 25 | 1 | 18 | 58 | 8,665 |

- 五檔的 trait↔feature `(level, name)` 雙向 orphan 皆 0、重複 0、rank 不一致 0。
- 所有 features 的 `text` 已不再是 REG §3 的 40 字節錄或摘要；所有資料段落皆可在原文尋得。skills 的 `text`／`effect` 均為原文全文（含 `增幅：`／`研發：`／`特殊：`／`選開：` 等續段）。

## 二、逐份修正與取捨

### 1. 一念斬三生

**欄位數**：levels 1 列（一次性）、features 4、attachments 0、skills 0、prose 1、traits 4。

**修正點**

- `prose`：初稿把 p1 的名稱／價格 `一念斬三生 \r\nA+12000` 與 p3 挑戰規則混在一起；現只保留 p3 全書挑戰規則（223 字），移出 p1。
- `levels`：`title` 由「書本等級」改為「一次性」；列 `level`／`label` 由初稿的「原文無此欄」改為 `level: 一次性`、`label: 一念斬三生`，`price` 保留 `A+12000`。原因：`原文無此欄` 屬玩家向 regex 禁用字樣，且本檔無層級軸。
- `levels.rows[0].traits`：依 REG §3 的語意登錄，掛回 `過去身／現在身／未來身／一念斬三生` 四項（rank 皆「無」），使四條 feature 有同級 trait 承接。
- `features`：四條 `text` 依原文 p4–p7 全文重建，移除「過去身：」等名稱前綴；不改原文。
- `summary`：原 p2 全文，無前綴，維持 39 字。

**取捨／疑點**

- 本檔原文無「第 N 層」、無「特性：」行；REG §3 係以 p4–p7 具名小節語意登錄為特性。本次沿用，LEVEL key 用「一次性」而非 D–S；若上層要求 `level: null` 或另一自訂鍵，只需改該檔。
- p3 原句「你可以分別需要與自己的過去身…戰鬥」語序疑誤，照原文保留。

### 2. 三生命運紫闕天書

**欄位數**：levels 9 列、features 23、attachments 2、skills 13、prose 1、traits 23。

**修正點**

- `summary`：改取 p3–p6 全文並去掉 p3 的「描述：」前綴（350→347 字）。
- `levels.title`：改「修煉層級」。九列 `text` 全數去掉「描述：」前綴；第五／七／八層保留該層兩段全文；第九層移除只有「描述：」的空段 p90，只留 p91 全文。
- `levels.label`：第二／四／六層補上 `DD／CC／BB`（原 converter 只對單字母級別加括號，造成同樣式不一致）；第七／八層同名「元神真人」以 `（A）／（AA）` 區分。
- `levels.special`：補回原文「特殊：」句（去前綴）：第二層 p18、第四層 p41、第六層 p57、第八層 p76；其餘層維持 null。
- `features`（23 條）：逐條回原文取全文，去名稱前綴。修正初稿仍用 REG 節錄者，例如：
  - 心血來潮 p14、天眼通 p20、引氣入體 p32、魂與魄合 p44（補回「同時你在意志檢定上獲得【9加骰】」）、三生命運神光 p52、元神 p72、因果之眼 p33–p37、三生水鏡 p62–p64 等。
  - 多段特性補齊：圓光回溯 p21–p24、望氣 p25–p26、因果之眼 p33–p37、陰神 p60–p61、三生水鏡 p62–p64、忘川水/三生石 p83–p86。
- `attachments`：忘川水 p83–p84、三生石 p85–p86 皆取規格段號原文全文（含「忘川水/三生石：」及「此外，…」原文前綴）。
- `skills`（13 條）：
  - 全部 `text`／`effect` 改從原文重建，移出 REG §5 摘要。例：五行滅仙靈光 text 取 p137–p138 兩段、追趕光陰 effect 補回 p224「被動效果：你的先攻增加16點。」＋p225 效果、氣運加身 area 改回原文「以自身爲中心半徑爲操控*100米的範圍」（「爲」）。
  - 遁去的三：`text` 取 p180 全段（該段內含「這一門步法…」續行）、`effect` 取 p181–p182；`ref` 維持 REG 的 p172–p182（p181 才是效果段）。
  - meta 依原文重抽，欄位缺失者不填（不造值）。
- `prose`：p7 資源級「特殊：如無特殊說明…專業皆爲道術」；原文照錄「特殊：」前綴，未放 §7。

**取捨／疑點**

- 忘川水／三生石兩條附件之 `text` 是 feature「忘川水/三生石」全文的子集，但名稱（忘川水 vs 忘川水/三生石）與全文不同；依「與 features 完全同名同文才可去重」保留兩者。
- 第七／八層原文同名「元神真人」；本次以 label 的 `（A）／（AA）` 區分，未改原文，也未造新境界名。
- 第八層「提升-三生水鏡」原文無括號標記，rank 維持「無」。

### 3. 上清神霄感應雷法真傳

**欄位數**：levels 8 列（原文缺第九層 S，未補）、features 17、attachments 1、skills 23、prose 1、traits 17。

**修正點**

- `levels.title`：改「修煉層級」。各層 `text` 去「描述：」前綴；第三／四／五／八層原文無「描述：」欄，`text` 設 null（第三層初稿誤把「特殊：」當描述，已移出）。
- `levels.special`：補回原文特殊句：第二層 p20（掌心雷強化疊加規則）、第三層 p27（順天而爲加值上限與反傷）；其餘層 null。
- `levels.trees`：第二／四／六層由「開啓」改回原文「打開D／C／B級技能樹」。
- `features`（17 條）：全文取原文並去名稱前綴。補齊初稿被截者：掌心雷 p17–p19（含 p18「所有雷法擁有【魔法】【能量武器】特性」、p19 傷害上限）、雷火天衣 p32 全句、招引天雷 p56 全文。
- **trait↔feature 對齊**：初稿兩條「天雷鍛體」都標第三層，造成第五層 trait 無 feature；現第二條（p47「全傷害吸收」）改為 **第五層**，與第五層 trait「天雷鍛體」對上。特性行名「招引天雷」保留；內文 p56 作「召引天雷：」，已依特性名語意去前綴，正文「召引天雷是一個標準動作…」仍照原文。
- `attachments`：雷火天衣 p32–p43 全文（p32 開啓句＋p33–p43 裝備本質／分類／盔甲防禦／盔甲屬性／力場防護／能量抵抗／顯赫雷光／輔助法器／真氣強化／雷光護主）。
- `skills`（23 條）：
  - **七條空欄全補**：大五行顛倒九宮神雷（effect＝p130 全文 39 字；前提 p122「掌握所有五行神雷」；price 14XP；無 level）、疾壑神雷（effect＝p177 全文 60 字，原文無「效果：」標籤）、除穢 p69、誅絕 p70、通明 p71、無前 p72、慈悲 p73（五者原文為「名：效果」單段，effect 去名稱前綴後全文，分別 81／37／50／31／104 字；level BB、price BB+6000）。
  - 其餘 skills 的 text／effect 也全部改回原文全文：例如庚金～戊土各含「研發：」續段、連環神雷含「增幅：」、太乙神雷含「增幅：」、上清太乙神雷含「增幅：」、太乙／摩天雷翅／天雷海等嚴格取段。
  - `meta` 依原文重抽並保留原空白（例：大五行 range 取原句「你掌心雷的射程變爲 感知×100米」）；上清太乙神雷由價格行拆出 `price: B+4000`、`prerequisite: 可由太乙神雷差價升級`（不加「前提：」註）。
- `prose`：p4 三派修真引文、p75「五行神雷以下每個D+ 5 00…獲得【貫穿】特性」、p131「C級技能樹：每個需要C+2000」；僅有空標題的 p74／p168 不收。原文價格空隙（`D+ 5 00`）照錄。

**取捨／疑點**

- 五行道途（除穢～慈悲）依 REG §5 列為五條 skills（原文是第八層「五行道途」特性的五選一子項，各有 BB+6000 價）；其原文無「描述／效果」標籤，本次把名稱前綴剝掉後放入 `effect`。
- 大五行顛倒九宮神雷原文無級別前綴（只寫 14XP），REG §5 記「原文無此欄」；JSON 不設 `level`，不硬塞 D–S。
- D 樹 p75 共有規則與 C 樹 p131 價格句放入 `prose`；若上層認為技能樹標題行不應進 prose，可只移除而不影響技能本身（技能 price 欄已各自保留）。
- 「天雷鍛體」在第三層（全能量抗力）與第五層（全傷害吸收）同名不同級，已依原文分列，不再 orphan。

### 4. 五仙道

**欄位數**：levels 9 列、features 17、attachments 2、skills 21、prose 1、traits 17。

**修正點**

- `summary`：p3 去「描述：」前綴（50→46 字；「仙有五等…」）。
- `levels.title`：改「修煉層級」。九列 `text` 去「描述：」前綴：
  - 第一層補回 p14「你將精氣全部用來供應自身…」、第七層補回 p60「你運轉天地元氣…」。
  - 「描述：無」的層（第二／六／八）改存原文 `無`，不再留「描述：」。
- `levels.special`：九層皆依原文設定；第一～八層原文「特殊：無」存 `無`，第九層為 p72「由於沒有技能樹，額外獲得一個特性。」。
- `features`（17 條）：全文取原文並去名稱前綴（降白虎／魂存／臨終解脫／地氣補益／須彌／脫凡／淬氣等初稿仍帶前綴者已清）。
- `attachments`：豆兵 p128–p141、分身 p178–p181 全文。
- `skills`（21 條）：
  - 體內循環：`text` 由空／誤收改為 p88「無」；`effect` 只取 p89，移除初稿混入的 p85「人仙技能樹：」標題。
  - 附體：`effect` 由 REG 摘要改為 p306–p309 全文（280 字，含「你進行一次意志檢定…」「同時，你的你的肉體…」「異能持續時間內…」「這是一個附身效果。」）；原文無「描述：」欄，`text: null`。
  - 其餘 19 條的 text／effect 全部改回原文全文（含增幅／研發續段）；meta 依原文重抽，保留原空白（例：`1 點炁`、`傳奇耐力 *1 小時`、`決心 *10 米`）。
  - `內壯` 價格由 `C +1000` 正規化為 `C+1000`（原文空白是排版空隙；其餘價格亦做同樣空白正規化）。
  - 撒豆成兵 `produces: 豆兵`、分身 `produces: 分身`；依「note 指向附屬」補 `note: 規格見附屬「豆兵」`／`規格見附屬「分身」`。
- `prose`：p4 購買順序規則、p5 功法等級換算、p6 直接獲得炁、p77–p84 炁能量池全段（補回 p77「炁：」、p83「炁的回覆方式：」兩個原標題）。

**取捨／疑點**

- 第一層能量池：p9 原文欄寫「能量池：無」，p6 全頁規則卻寫「無論購買哪一層，都直接獲得能量池『炁』」。JSON `pool` 維持 null（converter 對「無」的既有處理），未自行改「炁」；此矛盾已列 REG §7 #2，建議上層另裁。
- 原文「特殊：無」保留為 `special: 無`；「描述：無」保留為 `text: 無`（不是 null）。
- 體內循環技能名來自 HTML 游離文字 `p85+1`（REG §5 已如此記）；`ref` 保留 `p85+1–p89`。
- 豆兵／分身附件與撒豆成兵／分身技能的 effect 有重疊（規格本來就在效果段內），但附件不是 feature 同名同文重複，故保留；以 note 指路。

### 5. 劍仙

**欄位數**：levels 9 列、features 18、attachments 0、skills 25、prose 1、traits 18。

**修正點**

- `summary`：p4 去「描述：」前綴（61→58 字）。
- `levels.title`：改「修煉層級」。原文各層無「描述：」欄，9 列 `text` 皆 null；第七／九層原文無境界替換名，label 維持「第七層／第九層」（渲染時與 badge 相同而隱藏）。
- `features`（18 條）：全文取原文並去名稱前綴（含半形冒號「天劍:」「一心:」「化芒:」「孕神:」），補齊多段：
  - 驚鴻 p23–p31、天劍 p35–p38、孕神 p49–p50、滿腔紅 p57–p59。
  - 「入微之感」第一／六層、「御劍」第二／四層依原文分列，同級唯一。
- `skills`（25 條）：全部 `text`／`effect`／meta 改由原文重建；修正初稿把效果子標籤誤併入 text 者：
  - 傾國劍：text p105–p106、effect p107–p110（保留「傾國：」子標）。
  - 三才劍：text p131、effect p132（「誅敵：」子標留在 effect）。
  - 馭神決：text p147、effect p148–p151（劍訣／聚氣／馭神）。
  - 一心寧神：text p207、effect p208（「寧神：」）。
  - 劍體：text p212、effect p213–p215（琉璃／通明／劍體）。
  - 劍之宗：text p339、effect p340（「劍宗：」）。
  - 千里蒼穹雲流蘇：effect 補 p141「被動：」＋p142–p143；五星聚首 effect 補 p235「被動：」＋p236–p237；七曜星河補 p247「被動：」＋p248–p249；浮雲劍心 effect 取 p268–p270。
  - 長庚劍 range 改回原文「以自己爲中心」（「爲」）。
  - 所有 `ref` 與原文範圍核對，無需改動。
- `prose`：p5「飛劍和心劍是2個概念」、p6「無法兼容查克拉能量池」兩條資源級特殊規則（保留「特殊：」前綴）。

**取捨／疑點**

- 以凡化聖、千里蒼穹雲流蘇、萬劍訣、萬劍歸宗原文無「描述：」欄，`text` 為 null，效果全文在 `effect`。
- 第七／九層無境界名，未自行命名；若上層要 label 為 null 或補名，可再調整。
- 本檔 REG §4 無附屬（飛劍／心劍是既有劍類武器加上心神，不是生成實體）；本次未新增附件。

## 三、trait↔feature 與玩家向自查

- 逐檔以 `(level, name)` 比對 `levels[].traits` 與 `features[]`：
  - 一念斬三生：4 ↔ 4；三生命運紫闕天書：23 ↔ 23；上清神霄感應雷法真傳：17 ↔ 17；五仙道：17 ↔ 17；劍仙：18 ↔ 18。
  - 雙向 orphan **0**、重複 **0**、rank 不一致 **0**。
- 上清第五層「天雷鍛體」已由第三層改正為第五層，與 trait 對上。
- 玩家文字 regex（掃描 JSON 全部字串欄位、排除 `ref` 溯源欄）：
  `§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄`
  → **5 檔皆 0 命中**。
- 另掃 rendered HTML（去掉 `.ref` span 與 script/style 後的 visible text）→ **5 檔皆 0 命中**。
- 另檢查：feature／level／skill 的 text／effect 不以「名稱：」「描述：」「效果：」開頭；皆 0 異常。
- 原文錯字、異體字照錄（例：三生「己經」「己確定」、上清 p183「貫心神雷」誤植、五仙 p84「恢復而被成功數的炁」、劍仙「被成爲心劍」「你的你的肉體」等）。

## 四、驗證

```
python build/check_resource_json.py data/xiuzhen/xiuzhen_一念斬三生.json
PASS ... {'levels': 1, 'features': 4, 'skills': 0, 'attachments': 0, ...}

python build/check_resource_json.py data/xiuzhen/xiuzhen_三生命運紫闕天書.json
PASS ... {'levels': 9, 'features': 23, 'skills': 13, 'attachments': 2, ...}

python build/check_resource_json.py data/xiuzhen/xiuzhen_上清神霄感應雷法真傳.json
PASS ... {'levels': 8, 'features': 17, 'skills': 23, 'attachments': 1, ...}

python build/check_resource_json.py data/xiuzhen/xiuzhen_五仙道.json
PASS ... {'levels': 9, 'features': 17, 'skills': 21, 'attachments': 2, ...}

python build/check_resource_json.py data/xiuzhen/xiuzhen_劍仙.json
PASS ... {'levels': 9, 'features': 18, 'skills': 25, 'attachments': 0, ...}
```

五檔皆回報 `files 1 bad 0`。另執行：

```
python build/render_resource.py data/xiuzhen/xiuzhen_一念斬三生.json       → rendered 25,318 chars
python build/render_resource.py data/xiuzhen/xiuzhen_三生命運紫闕天書.json → rendered 56,223 chars
python build/render_resource.py data/xiuzhen/xiuzhen_上清神霄感應雷法真傳.json → rendered 49,850 chars
python build/render_resource.py data/xiuzhen/xiuzhen_五仙道.json         → rendered 59,757 chars
python build/render_resource.py data/xiuzhen/xiuzhen_劍仙.json           → rendered 59,051 chars
```

- 自查腳本另確認：所有玩家文本段落（summary／prose／levels text／features text／attachments text／skills text/effect）皆可於原文段落中找到對應子字串（0 筆 not-found）。
- `ref` 欄依既有 schema 保留 pN（含五仙道 `p85+1`）；渲染頁的 `.ref` 小標屬既有 renderer 行為，不在本次只改 JSON 的範圍；玩家向 regex 掃描時已排除 `ref`。

## 五、遺留疑點與取捨（彙總）

1. **一念斬三生的一次性鍵**：`levels.title` 與列 key 用「一次性」，以避開玩家 regex 禁用的「原文無此欄」；若上層偏好其他寫法（如 `一次性購買` 或 `level: null`），只需改該檔標題／key。
2. **五仙道第一層 pool 矛盾**：原文欄「能量池：無」vs p6「直接獲得炁」；本次保留 null，未擅自改「炁」，列入待裁。
3. **上清 prose 的範圍**：p75 D 樹規則、p131 C 樹價格句已收入 prose；若認為只需全書總則，可移除這兩段，不影響技能欄。
4. **上清五行道途五項**：依 REG §5 作為 skills 呈現（名稱去前綴後放 effect）；原文另有第八層「五行道途」feature 全文保留。
5. **上清大五行顛倒九宮神雷**：原文無級別前綴，未造 level；price 14XP、prerequisite 掌握所有五行神雷。
6. **三生／五仙的附件重疊**：三生 忘川水／三生石附件是 feature「忘川水/三生石」的子集；五仙 豆兵／分身附件與技能 effect 重疊。因不是「與 features 完全同名同文」，依指示未去重，另以 note 指向附屬。
7. **劍仙第七／九層無名**：原文只作「第七層：」「第九層：」，未自行補名；label 保留層號。
8. **ref 顯示**：既有 renderer 會顯示 `ref` 小標（如 `p96–p105`）；這些屬內部溯源 metadata，玩家文字 regex 0 命中的結論以排除 `ref` 的玩家欄位為準。

RESULT: ok
