# 魔導書批次精修 G3 報告

- 日期：2026-12-27
- 範圍：`data/grimoire/grimoire_火之滅龍魔導書.json`、`grimoire_生化實驗室流漿手冊.json`、`grimoire_第七之書.json`、`grimoire_至衡之書.json`
- 對照：`work/experiment/v6/reg/grimoire_<名>.md`（REG）、`Resource/資源/魔導書/<名>/index.html`（`rule_digest.parse_blocks`，pN）
- 參考體例：`_PILOT_grimoire_十三夜書_report.md`、`_PILOT_grimoire_死靈之書_report.md`
- 結論：**RESULT: ok**（4 檔 JSON 驗證 PASS、渲染成功、指定玩家文字 regex 0 命中）

## 一、總覽

四檔皆保留 `uhtrpg-resource/1` 原有頂層 11 欄與 5 個 sections；只改內容，不新增資源類型或欄位格式。

| 魔導書 | top keys | sections | summary | prose | levels | features | attachments | skills |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 火之滅龍魔導書 | 11 | 5 | 1 | 1 | 2 | 3 | 3 | 7 |
| 生化實驗室流漿手冊 | 11 | 5 | 1 | 1 | 3 | 3 | 4 | 9 |
| 第七之書 | 11 | 5 | 1 | 1 | 3 | 3 | 2 | 7 |
| 至衡之書 | 11 | 5 | 1 | 1 | 2 | 2 | 3 | 9 |

- 四本的 `summary` 均已逐字核為原文：火之＝p2；生機＝p2＋p3；第七＝p2；至衡＝p2＋p3（段間以空行連接）。
- 四本原書皆無書本 D–S 等級價，`levels.title` 均改為 **「特性分級（原書無書本等級價）」**；不造價，`price: null`、`text: null`。
- `levels.rows` 只保留原書實際有具名特性分級者（B／A／S），不再虛列 D／C 等空書本等級，與死靈之書 pilot 相同。原書的一般規則、法術名錄仍完整保留在 `prose`。
- 所有 `ref` 依既有慣例保留作溯源 metadata，不列入玩家文字掃描。
- 原文錯字、異體字、全半形、重複句號、`?` 缺字、`。`／`,` 等一律照錄，不改字。

## 二、火之滅龍魔導書

### 欄位數

`summary 1 / prose 1（p3–p5）/ levels 2（B、A）/ features 3 / attachments 3 / skills 7`。

### 修正點

1. **prose**：保留 p3 龍魔力全文、p4 購買限制全文、p5 滅龍魔法與紅龍改造全文，段間空行，沒有把一般規則塞進各級。
2. **levels**：移除原本 D／C／B／A／S 五列重覆的 p4 文字與 `pool: 龍魔力（p3，全書）` 的頁碼註記；改列 B、A 兩列，`price: null`、`text: null`、`pool: 龍魔力`、`trees: []`。B 級 trait 為「魔術甲冑」；A 級為「魔術甲冑」＋「書魔使（本體：超越者哈比）」。
3. **trait ↔ feature**：A 級本體 feature 原「火之滅龍魔導書的本體：超越者哈比」，依原文 p11 標題與 REG §2 A 級「書魔使」語意，改名為 **「書魔使（本體：超越者哈比）」**，與 trait 同名同級；`ref` 改 p11–p16，`text` 補入 p16「超魔專長：無」，由外貌、屬性、技能、特殊能力到超魔專長均為原文全文。B／A「魔術甲冑」本身已同名同級。
4. **attachments**：三條 `ref` 全部改為規格段號：魔術甲冑（B）＝p8、魔術甲冑（A）＝p10、本體＝p12–p16；`text` 均為對應規格段全文（本體含 p16）。
5. **skills 全文補回**：七條法術的 `text` 全部改為各條完整描述段，`effect` 全部補回原本遺漏的「效果本體」段，再接增幅段：
   - 火龍的鐵拳：text p26；effect p27–p31（補 p27）。
   - 火龍的晚餐：text p40；effect p41–p43（補 p41）。
   - 火龍的咆哮：text p53；effect p54–p57（補 p54）。
   - 火龍的煌炎：text p68；effect p69–p72（補 p69）。
   - 火龍的翼擊：text p83；effect p84–p86（補 p84）。
   - 火龍的碎牙：text p96；effect p97–p100（補 p97）。
   - 火龍的劍角：text p110；effect p111–p112（補 p111）。
   - 原初稿 effect 僅有增幅、text 僅截取描述首句，現已不再使用摘要或節錄。

### 取捨／疑點

- 原書沒有書本等級價，故 levels 只留 B／A 特性分級；D／C／S 無特性級可列，不造空列。p4「S 級不贈送任何法術」與「只獲技能樹下一個法術」等一般限制已完整留在 prose。
- 本體特徵與附件同文（p12–p16），但兩者名稱依 REG §3／§4 不同：feature 為「書魔使（本體：超越者哈比）」，attachment 為「火之滅龍魔導書的本體：超越者哈比」，不構成「完全同名同文」，故不移除附件。玩家頁會分別在特性與附屬區看到本體資料。
- `pool: 龍魔力` 只保留能量池名稱；原 REG 的段號說明不入玩家欄位。

## 三、生化實驗室流漿手冊

### 欄位數

`summary 1 / prose 1（p8–p13）/ levels 3（B、A、S）/ features 3 / attachments 4 / skills 9`。

### 修正點

1. **prose**：由原本書名 p1＋四條法術名錄，改為 p8「法術列表：」至 p13「解鎖法術：」全文；書名 p1 已由 `name` 表達，不在 prose 重覆。D～A 法術名錄以原文順序、原文標點照錄。
2. **levels**：title 改「特性分級（原書無書本等級價）」；B／A／S 三列 `price: null`、`text: null`。B／A trait＝魔術甲冑，S trait＝鬼械神（巨型生化實驗室），皆與 feature 同名同級。
3. **attachments**：
   - 魔術甲冑（B） `ref: p5`、魔術甲冑（A） `ref: p6`（原為 p4–p5／p6，B 改為規格段 p5）。
   - 粘濘守衛（觸手／水窪） `ref: p87`（原 p84–p91，改為規格段 p87）。
   - 虛空粘濘膠質 `ref: p106`（原 p106，保留）。
   - **去重**：移除附件「鬼械神（巨型生化實驗室）」；它與 feature 完全同名、同文（p7）、同 relation「生成」，依指示可去重。REG §4 原有 5 條，JSON 附件保留 4 條；鬼械神全文仍在 features 與 S 級 trait 展開，未遺失。
4. **skills**：九條皆由原文段落重建／覆核，`text`／`effect` 不再混入 REG 摘要或剩餘欄位標頭：
   - 護身粘濘：text `null`（原文無描述）；effect p24–p28（含進化）；`components` 由內部註記 `（原文作「要素：語言，動作」）` 改回原文值「語言，動作」。
   - 乙太培養室：text p39；effect p40–p41。
   - 生機成長：text p52；effect p53–p55。
   - 接殖術：text `null`；effect p68–p73（移除舊稿誤納入的 p58 專業／p59 等級標頭）；p73 研發特殊全文保留。
   - 粘濘守衛：text p84；effect p85–p91（移除舊稿 p75 專業標頭）；進化 p89–p91 全文保留。
   - 虛空粘濘：text `null`；effect p103–p106（移除舊稿 p94 專業標頭）；`price` 由 `B+300（標題作 B＋4000）` 改為原文價格欄值 **`B+300`**。
   - 頓成雜種：text `null`；effect p117–p123（移除舊稿 p108 專業標頭）。
   - 獵者智慧：text p135；effect p136–p141（移除舊稿 p126 專業標頭）。
   - 生命先知：text p152；effect p153。
5. 原文疑誤全部保留：p2「析米克至力」、p5「噹噹」、p85「? 範圍」、p152「洞察先機。。」等，未改字，也未把 REG §7 的疑點帶入玩家文字。

### 取捨／疑點

- 虛空粘濘價格原文欄作 `B+300`、標題作 `B＋4000`；JSON 以「價格：」欄為準取 `B+300`，差額與異文只在報告記錄，不把「標題作……」塞入 price。
- 接殖術價格原文欄作「-」，JSON 維持 `price: null`，未自行比照 C+1000。
- `components` 採原文值、不帶「要素：／成份：」標籤；原文用語混用只在報告備註。
- 粘濘守衛附屬 p87 與法術 effect p85–p91 有重疊；p87 是敵方法術效果內的召喚物規格，法術 effect 不可截掉，附件只放規格段，兩者用途不同，保留。
- 鬼械神附件已去重；若下游硬性要求附件數＝REG §4 的 5 條，可原樣加回，但其全文已在 feature，會重覆。

## 四、第七之書

### 欄位數

`summary 1 / prose 1（p7、p29–p34）/ levels 3（B、A、S）/ features 3 / attachments 2 / skills 7`。

### 修正點

1. **prose**：由原本只有 D／C 名錄，補入 p7「魔術甲冑：沒有魔術甲冑，而是使持有者產生永久的變化，因此你也不能選擇放棄」一般規則，並補齊 p29「專有法術」與 D／C／B／A／S 全文名錄（p29–p34）。p7 是永久變化替代甲冑的全書規則，不放入 B／A 特性正文；B／A 特性正文仍只收各自原文。
2. **levels**：title 改「特性分級（原書無書本等級價）」；B／A／S 三列 `price: null`、`text: null`。S 級不再重覆整段伊甸武器規格，改由 feature 全文展開。
3. **trait ↔ feature 合併對齊**：原書 p4 明言書魔使「同時也是《第七之書》真正的本體，既鬼械神『伊甸』」，故將原 feature「書魔使」（level 頁首（共用））與「鬼械神」（S）合為單一 S 級 feature **「鬼械神（本體：書魔使）」**，S 級 trait 同步改名。`text` 為原文 p4–p6（書魔使外貌、性格、屬性／技能）＋p15–p28（伊甸武器全規格），`ref: p3–p6、p14–p28`（p3、p14 為標題，不重覆抄入本文）。這消除了「頁首（共用）」無等級可掛、渲染落入「其他特性」的問題。B／A 魔術甲冑仍同名同級。
4. **feature 原文核對**：合併後的 S feature 使用第七之書原文 p4–p6、p15–p28，非死靈之書 p29 的鬼械神文字；p15 本質、p16 分類、p17 體積、p18 前提、p19 描述、p20–p28 武器屬性與七項特性全部在內，沒有死靈之書內容混入，亦無 REG 摘要句。
5. **attachments**：
   - 書魔使／鬼械神『伊甸』：`ref` 由 p3–p6、p14–p28 改為規格段 **p6、p15–p28**；`text` 為 p6＋p15–p28 全文。
   - 黑暗旌旗：`ref` 由 p124–p130 改為規格段 **p125–p130**；`text` p125–p130（本質、分類、勝利鼓舞、意志之力、戰術指揮）全文。
6. **黑暗旌旗 skill**：原文 p124 效果只說旗幟「擁有以下數據」，p125–p130 為獨立附件規格，故 `effect` 只留 p122「特殊：必須空出一隻手」＋p124 法術效果；`note` 加「規格見附屬「黑暗旌旗」。」；完整規格只在附件。舊稿把 p125–p130 拆到 effect 尾與 note，已修正。
7. 其餘六條法術逐段覆核：text 為各條「描述：」全文，effect 為「效果：」＋「特殊：」＋「增幅：」全文；奈落紅蓮 p90 特殊、鋼之破滅 p48 特殊均保留在 effect 尾。

### 取捨／疑點

- 書魔使與伊甸合併為一個 S 特性是依原文 p4 的同一本體關係；若下游要求忠實保留 REG §3 的 4 條 feature，可拆回「書魔使」與「鬼械神」，但會重新出現無同級 trait 可掛的頁首項，且渲染顯示重覆。
- 附件「書魔使／鬼械神『伊甸』」與合併 feature 有 p6、p15–p28 重疊；名稱依 REG §4 不同，且附件只收規格、feature 另含書魔使外貌與性格，故保留，不視為完全同名同文。
- 原書 p4「既鬼械神『伊甸』」、p6「體魄」、p136「9+1 點意志」等異文均照錄；「假節錄／死靈之書 p29」問題已用第七之書原文逐段核對排除。
- 黑暗旌旗 note 是附件指向語，不是原文段落；與死靈之書 pilot 的「規格見附屬…」同一體例。

## 五、至衡之書

### 欄位數

`summary 1 / prose 1（p9–p13）/ levels 2（B、A）/ features 2 / attachments 3 / skills 9`。

### 修正點

1. **prose**：補齊 p9「專有法術：」、p10–p13 D／C／B／A 全文名錄（原稿缺 A 級「永生之酒」與頭尾標題）。
2. **levels**：title 改「特性分級（原書無書本等級價）」；保留 B／A 兩列，`price: null`、`text: null`；B／A trait 均為魔術甲冑，與 feature 同名同級。
3. **attachments**：名稱、relation 依 REG §4；`ref` 全改規格段號：魔術甲冑（B 級）＝p5、魔術甲冑（A 級）＝p6、本體《至衡》＝p8；`text` 各為 p5／p6／p8 原文全文。
4. **skills**：九條逐條核對，`text` 均為原文「描述：」全文；無描述者（魔水融合）維持 `text: null`；`effect` 均為「效果：」全文，含增幅／注（如精魂萃取 p64–p69、寶石炸彈 p95–p97、虛空精餾 p109–p114、賢者之石 p126–p131、永生之酒 p143–p151）。本檔法術欄位原本即接近全文，覆核後無漏段，未改動文字。
5. 原文異文照錄：名錄 C 級「寶石魔術」與詳述「寶石炸彈」並存（分屬 prose／skill 原文）；p40「時間終止時」、p71「查覺」、p113「不和超過一輪」、p125「philosophizer's stone」、p152 重覆句號等均保留，不混入 REG §7。

### 取捨／疑點

- 原書只有魔術甲冑 B／A 兩個特性分級，無 S 特性；levels 不列 S 空列，與死靈之書 pilot 相同。
- 本體《至衡》只在 REG §4 列為附屬，無書本特性 trait；不強行加 trait，亦不把外貌描述升格為 feature。
- 魔水融合無「描述：」欄，`text: null`；其效果全文 p39–p40 仍在 effect，沒有以「原文無此欄」等內部文字填充。

## 六、驗證紀錄

### 1. JSON 驗證

```text
python build/check_resource_json.py data/grimoire/grimoire_火之滅龍魔導書.json
PASS … {'name':'火之滅龍魔導書','levels':2,'features':3,'skills':7,'attachments':3,'matrix':0,'prose':1,'children':0,'options':0}
files 1 bad 0

python build/check_resource_json.py data/grimoire/grimoire_生化實驗室流漿手冊.json
PASS … {'name':'生化實驗室流漿手冊','levels':3,'features':3,'skills':9,'attachments':4,'matrix':0,'prose':1,'children':0,'options':0}
files 1 bad 0

python build/check_resource_json.py data/grimoire/grimoire_第七之書.json
PASS … {'name':'第七之書','levels':3,'features':3,'skills':7,'attachments':2,'matrix':0,'prose':1,'children':0,'options':0}
files 1 bad 0

python build/check_resource_json.py data/grimoire/grimoire_至衡之書.json
PASS … {'name':'至衡之書','levels':2,'features':2,'skills':9,'attachments':3,'matrix':0,'prose':1,'children':0,'options':0}
files 1 bad 0
```

### 2. 渲染

```text
python build/render_resource.py data/grimoire/grimoire_火之滅龍魔導書.json
rendered …/reader/samples/grimoire_火之滅龍魔導書.html 41094 chars

python build/render_resource.py data/grimoire/grimoire_生化實驗室流漿手冊.json
rendered …/reader/samples/grimoire_生化實驗室流漿手冊.html 42159 chars

python build/render_resource.py data/grimoire/grimoire_第七之書.json
rendered …/reader/samples/grimoire_第七之書.html 43351 chars

python build/render_resource.py data/grimoire/grimoire_至衡之書.json
rendered …/reader/samples/grimoire_至衡之書.html 45127 chars
```

四檔皆 exit 0；依指示執行 render，故 `reader/samples/` 的對應 HTML 也由腳本更新，屬驗證產物，不是另行修改的來源 JSON。

### 3. 玩家文字自查

指定 regex：

```regex
§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄
```

掃描 `summary`、`prose.text`、`levels` 的 `title/label/price/pool/text/traits.name`、`features.name/text`、`attachments.name/relation/text`、`skills` 全部文字欄位（`ref` 作為 metadata 排除）：

| 檔案 | 命中 |
|---|---:|
| 火之滅龍魔導書 | 0 |
| 生化實驗室流漿手冊 | 0 |
| 第七之書 | 0 |
| 至衡之書 | 0 |

另以「原文／原書／標題作／REG／缺級／內部／摘要／節錄」擴大掃描：除四檔皆有的必要欄位 `levels.title`「特性分級（**原書**無書本等級價）」外，無其他命中；這是依指示必須採用的 title 字樣，不是玩家內文。

### 4. 修改範圍

- 只修改指定四檔 JSON，及新增本報告。
- 未改其他 JSON；未跑索引／站點生成腳本。
- 依要求執行 `render_resource.py`，因此四個 `reader/samples/grimoire_<名>.html` 為驗證副產物。
