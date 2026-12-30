# 能量池 pilot 報告（4 檔）

日期：2026-12-29　範圍：`data/nengliangchi/` 4 檔＋`reader/samples/` 4 檔＋`work/rules-research/_NENGLIANGCHI_PILOT_build.py`。
原文權威：`R.parse_blocks('資源/能量池/'+rel)`（4 頁 strays 均 0）；md-v2 僅互證。無 REG、不寫 ref、`notes: []`。

## 1. 檔案與計數

| id | rel | 原文 blocks | sections | prose | skills | 其他 | summary | oncePrice | essence / prerequisite |
|---|---|---:|---:|---:|---:|---|---:|---|---|
| nengliangchi_元氣 | 元氣 | 4 | 5 | 4 | 9 | 0 | 8 字 | D+1000 | null / null |
| nengliangchi_殺氣 | 殺氣 | 25 | 2 | 1 | 4 | 0 | 9 字 | D+600 | null / null |
| nengliangchi_查克拉概述 | 查克拉/查克拉概述 | 10 | 5 | 5 | 0 | 0 | 208 字 | null | null / null |
| nengliangchi_精神力C級技能 | 精神力/精神力C級技能 | 170 | 1 | 0 | 11 | 0 | "" | null | null / null |

- 4 頁均無 `levels` / `features` / `attachments`；`branch` 全 null。
- 玩家文字一律原文子串（只去欄位前綴）；無新增改寫字句。原文 `<br>` 行視為語意段：行內文字照錄（parse_blocks 已正規化空白），同一 block 內不同原文行之間用 `\n\n`，不同 block 之間同用 `\n\n`。
- 上述兩行所稱「段落」皆逐段回查為原 block 子串（見 §5）。

## 2. 原文覆蓋表（不含空段；strays 0）

### 元氣（p1–p4）

| 段 | 去處 |
|---|---|
| p1 | name「元氣」／oncePrice「D+1000」 |
| p2 | L0「元氣是特殊能量池」→ summary；L1–L4 → prose「介紹」；L6 → prose「元氣池」；L7 → prose「能量池強化」；L8＋L9–L14 → prose「基礎用法」；L16–L19 → skill 自愈；L21–L26 → skill 附加（effect L27、note L28）；L30–L34 → skill 傳遞；L36–L40 → skill 賦予；L42–L45 → skill 放出（effect L46–L47） |
| p3 | L0–L3 → skill 打消（text L1–L2、effect L3）；L5–L9 → skill 爆發（text L6–L8、effect L9）；L11–L13 → skill 補強 text（name L11）；L14 起為下一段 |
| p4 | L0–L1 → skill 補強 effect；L3–L7 → skill 同調（name L3、text L4–L7） |

（元氣 p2/p3/p4 的行號 0 起算，見 build 的 `pg.ln`；每行皆為 clean(block) 切片。）

### 殺氣

| 段 | 去處 |
|---|---|
| p1 | name／oncePrice D+600 |
| p2 | summary「這是一個特殊能量池」 |
| p3–p8 | prose「殺氣規則」 |
| p9 | C+1200 → skill 收斂殺氣 price、不倒 price |
| p10 / p11–p16 | 收斂殺氣 name / text |
| p17 / p18–p20 | 不倒 name / text |
| p21 | B+3600 → skill 殺意 price、化戾爲氣 price |
| p22 / p23 | 殺意 name / text |
| p24 / p25 | 化戾爲氣 name / text |

### 查克拉概述

| 段 | 去處 |
|---|---|
| p1–p3 | summary（「查克拉 這是一個東方通用能量池」＋介紹＋關鍵屬性） |
| p4 | prose「查克拉的基本用法」title＋body（原「查克拉的基本用法：」標籤升為 title） |
| p5 | prose「查克拉的恢復」title＋body |
| p6 / p7 | prose「仙術查克拉」title / body |
| p8 | prose「仙術查克拉的基礎用法」title＋body |
| p9 / p10 | prose「仙術查克拉的恢復」title / body |

### 精神力C級技能

| 段 | skill | | 段 | skill |
|---|---|---|---|---|
| p1–p16 | 超能感應 | | p99–p119 | 遮蔽心靈 |
| p17–p30 | 惰性護甲 | | p120–p130 | 思想壁壘 |
| p31–p50 | 精神瓦解 | | p131–p140 | 隨時準備 |
| p51–p66 | 精神掃描 | | p141–p155 | 隱匿 |
| p67–p81 | 獵人印記 | | p156–p170 | 並列 |
| p82–p98 | 念控之力 | | | |

## 3. 手切決策

### 3.1 元氣（純文字頁 → 9 張 skill）

- prose：`介紹`（元氣本質四段）、`元氣池`（初始大小／恢復／關鍵屬性）、`能量池強化`（D/C/B/A 強化與 A 級外像力）、`基礎用法`（未受訓的 6 條 bullet）。
- skill（全部原文有價；`level` 由原價字母取，無推導新價）：

| name | price | text 切法 | effect / note |
|---|---|---|---|
| 自愈 | D+1000 | p2 L17–L19：抹消影響／快速醫療／移除不良狀態三段 | effect null |
| 附加 | D+1000 | L22–L26：器物 +2／自身 +2／防禦／同時使用限制 | effect L27「增幅：…」；note L28「* 使用這種用法時…載具…」原樣保留 |
| 傳遞 | D+500 | L31–L34：分予他人／接觸條件／物品與人同持／武器示例 | effect null |
| 賦予 | D+1000 | L37–L40：保存／與傳遞差異／治療或狀態示例／動作相同 | effect null |
| 放出 | D+1000 | L43–L45：推進／阻滯 | effect L46「增幅：…」＋L47「使用這些能力都無需動作。」 |
| 打消 | C+2000 | p3 L1–L2：特質／抵消 | effect L3「增幅：…」 |
| 爆發 | C+2000 | p3 L6–L8：注入他物／造成額外傷害／行走物質 | effect L9「增幅：…」 |
| 補強 | C+2000 | p3 L12–L13：特性／補強數值（持續一場景） | effect p4 L0「增幅：…」＋L1「以一個標準動作…重構…」 |
| 同調 | B+4000 | p4 L4–L7：潛行保護／偵查效果／環境免疫 | effect null |

- 增幅一致性：所有「增幅：」句都放該 skill 的 `effect` 並保留「增幅：」前綴；`補強` 的「重構」段在原文位於增幅之後，原順序放入 effect（text→effect 呈現仍為原文順序）。
- 「使用這些能力都無需動作。」（放出）屬該用法限制，放 effect 尾；「* 使用這種用法時，對象甚至包括載具…」為附加附註，放 note。
- 「A 級元氣能量池強化…獲得一種外像力，視為一個 A+4000 基於元氣推動的自創技能」是能量池強化規則，不另做「自創技能」卡（原文無名稱、無可購買用法清單），留 prose；未因此補任何價格。

### 3.2 殺氣（純文字頁 → 4 張 skill）

- prose：`殺氣規則` p3–p8（指定目標、獲得/失去、上限與疲乏、主動消除、加減值、非能量池但有士氣類型）。
- skill：原文 `C+1200` 一行同時為「收斂殺氣」「不倒」標價；`B+3600` 同時為「殺意」「化戾為氣」標價。兩組各依原文順序確定歸屬（C+1200→p10 收斂殺氣、p17 不倒；B+3600→p22 殺意、p24 化戾為氣），level 由價取 C/C/C/B/B；未補任何其他價格。

| name | price | text | effect |
|---|---|---|---|
| 收斂殺氣 | C+1200 | p11–p16 六段（收斂定義、釋放 DC、成功/不足/嚴重失敗、對應目標） | null |
| 不倒 | C+1200 | p18–p20 三段（延緩傷害、延緩不良、昏迷續行） | null |
| 殺意 | B+3600 | p23 一段（恐懼點數、措手不及、震懾） | null |
| 化戾為氣 | B+3600 | p25 一段（三選一好處、上限） | null |

- 疑點：原文 p8 明言「殺氣不是能量池；…」，但名單/type 歸「能量池」；本頁 type 依名單填「能量池」，p8 原句原樣留 prose，不刪改。
- p6「進行―個意志檢定」的「―」、p7「每點殺氣都你…」等原文異文/錯字均原樣保留。

### 3.3 查克拉概述（5 個 h2 → 5 個 prose）

- 為維持使用者指定的「5 個 h2」，p1–p3（頁首「查克拉」＋東方通用能量池介紹＋關鍵屬性耐力+感知）放 `summary`，不另開第 6 個 prose。
- p4/p5/p8 的「標題：內文」依 md-v2 結構拆為 section title／body（標籤前綴只去「：」）；p6 單行「仙術查克拉」為 title、p7 為 body；p9 只有標籤「仙術查克拉的恢復：」→ title，p10 為 body。
- 5 個 h2：`查克拉的基本用法`、`查克拉的恢復`、`仙術查克拉`、`仙術查克拉的基礎用法`、`仙術查克拉的恢復`。
- 皆無價 → `oncePrice` null；未拆 skills（仙術查克拉是特殊子池規則，非可買用法）。

### 3.4 精神力C級技能（清單式 → 11 張 skill，一個 skills section）

- 每張 skill 的 block 範圍見 §2；name 取各段首 block（原 `<p>` 名稱）。
- 欄位：`價格`→price；`動作`→action；`消耗`（或該頁唯一的 `能耗`）→cost；`射程/範圍/目標/持續`→range/area/target/duration；`描述`→text；`效果`→effect；`增幅`→effect（保留「增幅：」前綴）；`規則`、`特殊`→note（保留前綴與原空白）。
- `text`：`思想壁壘`、`隨時準備` 原文無「描述」→ null（不補）。
- `note`：超能感應原文無「規則」→ null；其餘 `規則：無` 或 `規則： *`；`並列` 另有 `特殊：本能力，每輪只能使用一次。`，以 `\n\n` 接在 note。
- `dc` 全 null（頁面無「啓動DC」欄）；`level` 全 C；`price` 全 C+1000（原文逐張標價）。`branch/prerequisite/produces` null。
- 11 張：超能感應、惰性護甲、精神瓦解、精神掃描、獵人印記、念控之力、遮蔽心靈、思想壁壘、隨時準備、隱匿、並列。
- 未把「效果」正文中的編號清單拆成獨立 skill；全部留在該 skill 的 effect，維持原順序。

## 4. md-v2 差異（md-v2 只互證，不當原文）

- 元氣：md-v2 將 p2 整段壓成一行（`自愈：` 等不設 `##`），p3 的 打消/爆發/補強 同段；本檔依語意拆 9 卡、4 個結構性 prose 小標與 bullet 分行。把 `## 打消` 以外的用法也按同一規則拆卡（使用者指定 9 用法皆可購買）。文字與原文一致。
- 殺氣：md-v2 無小標、無 skill 欄位；本檔以原裸價 `C+1200`/`B+3600` 建 4 卡與 prose。
- 查克拉概述：md-v2 的 5 個 h2 與本檔一致；本檔的 summary 範圍＝md-v2 前 3 段；標籤升 title 的處理與 md-v2 相同。
- 精神力C級技能：md-v2 以 `## 名` 與 `---` 分卡；原 block 以 `<p>` 名稱分卡，內容一致。md-v2 把 `規則： *` 正規化為 `規則：*`，本檔取原文空白「規則： *」；`能耗`（超能感應）與 `消耗` 均照原文映射到 cost。
- md-v2 與原文無實質規則差異；僅空白/heading 呈現差異。

## 5. 驗證

- build：`python work/rules-research/_NENGLIANGCHI_PILOT_build.py` → built 4；每檔 `assert_covered` 通過（uncovered 0）。
- `python build/check_resource_json.py` ×4 → **PASS 4 / files 4 bad 0**。
- `python build/render_resource.py` ×4 → **rendered 4**：元氣 34399 chars、殺氣 26383、查克拉概述 24397、精神力C級技能 38835。
- 獨立掃描：玩家 regex（`§|p\d|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG`）0；`"ref"` 0；`notes []` 4/4；逐段子串回查 0 失敗；strays 0。
- skill 誤吃下一技能標題 0（build audit 中的 next-title 檢查）；price/level 與原文一致（元氣 9、殺氣 4、C 11 張全有原文標價）；summary/title 外的每個字串皆為原文子串。
- 未跑任何索引/站點腳本；未改 scripts/其他批次；僅新增/修改本 pilot 範圍檔案。

## 6. 需留意（給後續批次）

1. **裸價行歸屬**：殺氣 `C+1200`/`B+3600` 是等級段價（其後接多個技能名），不是單一技能價；同頁兩技能共用一段價，照原文順序歸屬，別把兩者當成推導價。
2. **增幅在原文次序中間**：元氣「補強」的增幅後還有一段「重構」；為不重排原文，effect 依「增幅→重構」原序存放。其他頁若遇同樣情形，建議同一處理並在報告註明。
3. **`規則：*` 無 schema 欄**：本 pilot 放 `note` 並保留前綴；若後續統一改放別欄，需全批一致。
4. **`殺氣不是能量池`**：原文自述與批次分類衝突，type 依名單、文字原樣，供裁決參考。
5. 元氣 `A+4000`、C 頁所有 `C+1000` 等只取原文既有價格；元氣無未標價用法，故本 4 檔 skills 沒有 price null 的卡（非漏填）；查克拉/C 頁頁首無價，故 oncePrice null。
