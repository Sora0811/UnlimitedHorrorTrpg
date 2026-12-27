# 瞳術批次精修 D3 報告（9 份）

- 範圍：`data/doujutsu/doujutsu_赤與藍之瞳.json`、`超視`、`遠與近之瞳`、`邪王真眼`、`金橙之瞳`、`銀白之瞳`、`鐳射眼`、`鷹眼視覺`、`黑與白之瞳`。
- 原文：`Resource/資源/瞳術/<名>/index.html`，以 `build/rule_digest.py` 的 `parse_blocks` 重取；`pN` = 第 N 個有效段。REG：`work/experiment/v6/reg/doujutsu_<名>.md`。
- 方法：逐份先回原文重建 player-facing 文字，再以 REG §1–§5 核對段號、特性標記與附屬；REG §6／§7（核算、待裁定、原文疑誤等）不進玩家文字。`ref` 僅作溯源 metadata，依既有慣例保留，不列入玩家文字 regex 掃描。
- 對照 pilot：`work/rules-research/_PILOT_doujutsu_report.md`（寫輪眼／直死魔眼）之口徑：levels 去描述前綴、features 去特性名前綴並補回正文、special 用原文明句、attributes 原文照錄、summary 不放 REG 內部註記。

## 一、全批統計

| 檔案 | summary | prose | levels | traits | features | attachments | skills |
|---|---:|---:|---:|---:|---:|---:|---:|
| 赤與藍之瞳 | 82 字（p4） | 1（70 字） | 4 | 10 | 10 | 0 | 0 |
| 超視 | 0（無頁首總述） | 0 | 4 | 4 | 4 | 0 | 0 |
| 遠與近之瞳 | 89 字（p3–p4） | 0 | 3 | 3 | 3 | 0 | 0 |
| 邪王真眼 | 0（無頁首總述） | 0 | 4 | 7 | 7 | 1 | 0 |
| 金橙之瞳 | 213 字（p4） | 1（58 字） | 4 | 13 | 13 | 0 | 0 |
| 銀白之瞳 | 202 字（p3–p4） | 0 | 4 | 4 | 4 | 0 | 0 |
| 鐳射眼 | 0（無頁首總述） | 0 | 1 | 1 | 1 | 1 | 0 |
| 鷹眼視覺 | 65 字（p3） | 0 | 3 | 6 | 6 | 0 | 0 |
| 黑與白之瞳 | 116 字（p3–p4） | 0 | 1 | 3 | 3 | 0 | 0 |
| **合計** | 6 份有文／3 份空 | **2** | **28** | **51** | **51** | **2** | **0** |

- 全批 28 個等級列，`levels[].title` 均為「稱號等級」。
- 全批 51 個 trait 均對得上同級同名 feature，rank 全部一致；51 條 feature 也全部被等級列掛用（雙向 orphan 0）。
- 全批沒有 `skills` section；REG §5 九份均為「無」，不另造。
- 只有 2 份有全頁 general prose：赤與藍之瞳 p5、金橙之瞳 p5（均為頁首綁定池特殊規則）。

## 二、共通修正

1. `levels[].text` 一律只留該級原文描述，去掉「描述：」；原文無描述欄者改為 `null`，不再把「特殊：」或上一級／下一級文字塞進描述；原文「描述：無」照錄為「無」。
2. `levels[].special` 全部改用原文「特殊：」句去前綴，不搬 REG 的 +N 特性核算摘要。
3. `pool`：原文寫「能量池：無」者，`pool: null`，該列 `note: "能量池：無"`；沒有池欄的等級列維持 `pool: null`、不加 note。全批 `trees` 均為 `[]`（原文各級技能樹皆「無」）。
4. `attributes` 有欄者取原文「屬性：」後全文（保留原文逗號／空白，不補「內在加值」、不改寫成 REG 的「待定｜自由屬性點…」）。
5. `features[].text` 全數去特性名（或該段實際欄名）前綴，改用原文全段；補回 converter 誤丟的首段，並移除誤收進來的下一級標題。`rank` 一律照 REG §3 所列標記。
6. `summary` 只放頁首總描述；原文無頁首總述者用空字串（不把首個等級的「D級」或 D 級描述充當總述）。`prose` 只放全頁一般規則；各級屬性、特殊、描述不重複搬進 prose。
7. 玩家文字 regex `§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄`：九份除 `ref` 外全部 0 命中。
8. 未改：`schema`、`id`、`type`、`name`、`source`、`essence`、`prerequisite`、`oncePrice`（逐檔與原 JSON 相同）；`levels.price` 有原文價格者保留（鐳射眼、黑與白之瞳 C+1200），其餘 `null`。未跑索引／站點腳本，未改其他 JSON。

## 三、逐檔紀錄

### 1. 赤與藍之瞳

- **欄位數**：summary 82 字；prose 1 段（70 字）；levels 4 列；traits/features 10/10；attachments 0；skills 0。
- **取文**：summary p4；prose p5（全頁綁定池規則）；levels p6–p41；10 條 features 依 §3。
- **修正點**：
  - D 描述去前綴；C／B／A 原文無描述欄，原先把「特殊：…」放在 `text`，已移回 `special`，`text` 改 `null`。
  - D–A `special` 補原文 p11／p19／p27／p37；D 補 `note: "能量池：無"`；attributes 改原文（如「智力+2，操控+2」，保留逗號）。
  - 10 條 features 全部去前綴；B「停滯領域」補回 converter 漏掉的 p30「本能力有兩種使用方法：」（現為 p30–p32 全文）；A「提升-停滯領域」的原文段落標籤作「停滯領域：」，已去前綴，feature 名仍照 §3 保持「提升-停滯領域」。
  - 所有 traits／features 同名同級同 rank。
- **取捨／疑點**：
  - REG R2f Q1 的缺級（S）不寫進 JSON；本檔只有原文 D–A 四級。
  - p5 綁定池與 D「能量池：無」並存：自身無池，消耗用綁定池；`pool` 仍為 null，只在 D `note` 保留原文「能量池：無」，p5 prose 保留。
  - C–A 原文無描述、無能量池欄；不承接 D 的資料，不補描述。attributes 原文未寫加值類型，照錄而不加「內在加值」。

### 2. 超視

- **欄位數**：summary 0；prose 0；levels 4 列；traits/features 4/4；attachments 0；skills 0。
- **取文**：無頁首總描述（p3 直接 D 級）；levels p3–p28；features p6、p9／p12、p15／p18、p21／p24、p27–p28。
- **修正點**：
  - summary 由誤填的「D級」改空字串；全頁沒有總描述／一般 prose。
  - D–A 描述全部去「描述：」；四級 `special` 補原文 p7／p13／p19／p25（C–A 句末無標點照錄）；D 加 `note: "能量池：無"`。
  - D–A features 四條全部去前綴；A 的 p27–p28（白色強光遠程攻擊）保留為同一條「提升-超級視力」全文，不切技能。
- **取捨／疑點**：
  - 原文無總描述，summary 留空；不把 D 級標題或 D 描述當總述。
  - 全頁無屬性欄；C–A 無能量池欄、不承接 D 的「無」。
  - D「六特性」原樣保留（REG §7 對此有受控詞彙備註，但本次不刪原文標記）。R2f 的缺級（S）不造列。

### 3. 遠與近之瞳

- **欄位數**：summary 89 字；prose 0；levels 3 列；traits/features 3/3；attachments 0；skills 0。
- **取文**：summary p3–p4；levels D（無等級行，p5–p12）／C p14–p24／B p26–p33。
- **修正點**：
  - 移除初稿 prose（原先把 D 屬性與 C／B 特殊各重複搬入，且漏了 D special）；全頁沒有一般規則。
  - 三個 `special` 改回原文 p9（D）、p17（C）、p29（B）；B／C 描述去前綴；D `note: "能量池：無"`；attributes 改原文。
  - C／B traits rank 由「四特性」修正為「三特性」，對齊同級 features；D label 去掉內部的「（原文無等級行）」，作「D級」。
  - D feature 原文詳述只到 p12；移除誤收的 p13「C級」，`ref` 由 REG 的 `p8、p11–p13` 收窄為 `p8、p11–p12`。C feature 補回漏掉的 p19 首段，現為 p19–p24 全文。三條均去前綴。
- **取捨／疑點**：
  - **REG §3 原列 D 特性段號 p8、p11–p13，但 p13 是下一級標題「C級」**；依「原文為準、不串下一級」，`text` 不收 p13，ref 收窄為 p8、p11–p12。
  - 原文 C／B special 均作「由於技能樹，額外獲得1個特性。」而同頁技能樹寫「無」；這是原文疑誤，本次照錄不改字（REG 已記）。
  - D 原文無等級行，依 REG §2 與 C／B 順序判為 D 級，label 用「D級」。
  - 缺級（A、S）不寫進 JSON。

### 4. 邪王真眼

- **欄位數**：summary 0；prose 0；levels 4 列；traits/features 7/7；attachments 1；skills 0。
- **取文**：無頁首總描述；D–A p3–p37；附件規格 p11–p20。
- **修正點**：
  - summary 的內部註記「原文無『總描述：』欄…」改空字串；移除重複 D 描述的 prose。
  - D 描述去前綴；C／B／A 原文無描述，原先把特殊句放 `text`，已改 `text: null`，`special` 補 p24／p30／p36；D special p7；D 加 `note: "能量池：無"`。
  - A 級 trait rank 由「雙特性」修正為「五特性」，與 feature p37 的 §3 標記一致。
  - 7 條 features 全部去前綴（含 D 長特性名與武器規格全文 p10–p20）；附件維持「漆黑澤克斯原始型第二／生成」，`ref` 由舊 `p10–p20` 改為規格段號 `p11–p20`，`text` 為 p11–p20 全文。
- **取捨／疑點**：
  - 全頁沒有總描述；p8 只作為 D 級描述，不升格 summary。沒有一般 prose。
  - 附件與 D feature 同武器但不同名／不同全文（feature 另含 p10 使用規則），**不去重**；附件只收規格 p11–p20，完整特性 p10–p20 仍留在 feature。
  - R2f Q3 已把 D feature 段號補為 p6、p10–p20，本檔依原文收入 p11–p20 武器規格；武器名「漆黑／黑暗」異寫照錄。
  - 缺級（S）不造列；全頁無屬性欄。

### 5. 金橙之瞳

- **欄位數**：summary 213 字；prose 1 段（58 字）；levels 4 列；traits/features 13/13；attachments 0；skills 0。
- **取文**：summary p4；prose p5（道力／真氣綁定規則）；levels p6–p41；13 條 features 依 §3。
- **修正點**：
  - D–A `special` 補原文 p10／p22／p30／p37；D multi-paragraph 描述 p11–p14 去首段前綴並全文保留；C、A 描述去前綴；B 原文無描述欄，先前把 special 放 `text`，已改 `text: null`、`special` 收 p30；A「描述：無」保留為「無」。
  - D 加 `note: "能量池：無"`；全頁無屬性欄。
  - 13 條 features 全部去前綴，包括原文用基本名「力量：」「智慧：」「後發先至：」、A p41 用「提升-後發先制：」者；名稱／trait 依 §2、§3 的「提升-後發先至」保持不變。
  - D「天命」原本被 converter 摘要漏掉開頭「本瞳術開啓期間，」，已依原文 p18 補回全文；A「至人」去掉前綴。其餘各條全文重建。
- **取捨／疑點**：
  - p41 的詳述標題「提升-後發先制」與等級列／§3「提升-後發先至」有異字；以 §2／§3 全名為 trait／feature 名；p41 段首的異名欄名前綴已去除，其後正文保留。
  - D 的「能量池：無」與 p5 綁定池並存（R2f Q5）：自身無池、消耗用綁定池；`pool: null`、D note 保留「能量池：無」、prose p5 保留綁定規則。
  - 全頁沒有屬性欄，各特殊句直接說沒有屬性；不補 `attributes`。

### 6. 銀白之瞳

- **欄位數**：summary 202 字；prose 0；levels 4 列；traits/features 4/4；attachments 0；skills 0。
- **取文**：summary p3–p4；levels p5–p34；features 四級各一條。
- **修正點**：
  - 移除初稿 prose（原僅重複各級屬性，不是全頁一般規則）。
  - D–A `special` 補原文 p10／p18／p25／p32；四級描述去前綴（B「描述：無」留「無」）；D 加 `note: "能量池：無"`。
  - attributes 改原文，保留原空白分隔（如「智力+2 決心+1 沉着+1」），不改成頓號、不補「內在加值」。
  - 四條 features 全去前綴；D 的 p12–p13 全文保留。
- **取捨／疑點**：
  - 原文無頁首一般規則；各級屬性只放該級，不進 prose。
  - C–A 無能量池欄，不承接 D「無」；全頁無屬性加值類型，照錄。

### 7. 鐳射眼（舊 3 檔之一）

- **欄位數**：summary 0；prose 0；levels 1 列；traits/features 1/1；attachments 1；skills 0。
- **取文**：無頁首總描述；p3 價格、p4 屬性、p5 技能樹、p6 特性、p7 特殊、p8 描述、p9–p14 特性詳述；附件 p11–p13。
- **修正點**：
  - summary 原本把 p1–p14 整頁塞入，改空字串（REG §1 明言無總描述；p8 是此一次性單位的描述，放 level `text`）。
  - 等級欄原為內部字串「原文無此欄」，依原文 p7「一次性瞳術」改 `level: "一次性"`、`label: "一次性瞳術"`；feature 的 level 同步為「一次性」，trait／feature 才掛得上。未因 C+1200 價格前綴擅自推定為 C 級。
  - `price` 及 `oncePrice` 均為 C+1200；`special` 補 p7 原文句；`text` 為 p8 去「描述：」；attributes 改原文「耐力+3，沉着+3」。
  - feature「鐳射」補回 converter 漏掉的 p9 首段「兌換本瞳術後…初始武器傷害爲6L。」，現為 p9–p14 全文並去前綴。
  - 附件「抑制裝置／生成」保留；`ref` 由「原文 p11–p13」正規化為「p11–p13」，`text` 為 p11–p13 原文全文。
- **取捨／疑點**：
  - 鐳射眼屬舊 3 檔，REG §7 仍是舊五欄體例、較簡；本檔以 REG §1／§2／§3／§5 能讀到的內容加原文為準。REG §2 的等級欄本即填「原文無此欄」，本檔依原文 p7 的一次性稱呼補上自訂等級軸「一次性」；沒有原文等級軸，不造 D–S 多列。
  - 原文沒有「能量池：」欄（不是寫「無」），依指示 `pool: null` 且不記「能量池：無」note。
  - 抑制裝置沒有完整物品規格，維持 attachments 而不升為技能或子資源；附件與鐳射 feature 不同名／不同全文（feature 另含 p9–p10、p14），不去重。
  - 原文 p12「本裝置裝置」重字、「週期爲分鐘」缺數字照錄；p14 XP 強化也只留在特性全文，不另造 skills／升級欄。

### 8. 鷹眼視覺

- **欄位數**：summary 65 字；prose 0；levels 3 列；traits/features 6/6；attachments 0；skills 0。
- **取文**：summary p3；levels D–B（p4–p27）；features 六條依 §3。
- **修正點**：
  - D–B `special` 補 p8／p18／p25；三級描述去前綴；D 加 `note: "能量池：無"`；全頁無屬性欄。
  - B 級 trait「提升-察覺敵意」rank 由「四特性」修正為「五特性」，對齊 p27／§3；其他 traits 已對齊。
  - 六條 features 全部去前綴（含 D 的黑暗視覺、鷹之覺察、察覺敵意；C 的察言觀色、提升-察覺敵意；B 的提升-察覺敵意）。
- **取捨／疑點**：
  - 原文沒有全頁一般 prose；D 級標題「鷹之感官」等替換名依 REG §2 作 label「鷹之感官（D）／真實視域（C）／未來視界（B）」。
  - D 描述「鷹眼視覺是是人類」重「是」字照錄（REG §7 已記）。
  - C／B 無能量池欄、不承接 D；缺級（A、S）不造列。

### 9. 黑與白之瞳

- **欄位數**：summary 116 字；prose 0；levels 1 列；traits/features 3/3；attachments 0；skills 0。
- **取文**：summary p3–p4；C 級 p5–p15；features 依 §3。
- **修正點**：
  - 移除初稿 prose（p10 是唯一 C 級的 `special`，不是全頁一般規則），改放入該列 `special`；描述 p11 去前綴；`price: "C+1200"`、`oncePrice: "C+1200"`。
  - attributes 改原文 p7「共6點屬性自由分配，最高項不超過3。」（移除 REG 的「待定｜自由屬性點…｜內在加值」內部式寫法）。
  - 「是與非的判別」「黑與白的裁決」去前綴並保留 p12–p13／p14–p15 全文。
  - 「自由屬性分配」原本是 converter 的 §3 節錄（且含相鄰特性名），改為 p7 的完整自由屬性規則句「共6點屬性自由分配，最高項不超過3。」；`ref: "p7、p9"`（p9 為特性列名、p7 為實質規則）。
- **取捨／疑點**：
  - 原文只在 p9 特性列列「自由屬性分配」，**沒有獨立特性詳述**；為使 trait 有全文可掛且不捏造，保留此 trait／feature，正文採原文 p7 的屬性規則，ref 記 p7、p9。REG §7 仍列此為是否計 1 格特性的待裁定項；本次未把 REG 的待裁定寫進玩家文字。
  - label 保留「C級（一次性）」（原文 p5 為 C 級、p10 自述一次性）；若要求 label 只留原文等級字面，可再收成「C級」。
  - 全頁無能量池欄（也不是寫「無」），`pool: null`、不加 note；無一般 prose。

## 四、REG／原文差異與主要取捨一覽

1. **遠與近之瞳 D feature 段號**：REG §3 記 p8、p11–p13，但 p13 實際是「C級」下一級標題；依原文不收 p13，ref 收窄為 p8、p11–p12。
2. **遠與近之瞳 C／B special 錯字**：原文均寫「由於技能樹，額外獲得1個特性。」但同頁技能樹為「無」；保留原文，不改寫成「沒有技能樹」。
3. **金橙之瞳 A「提升-後發先至／先制」**：等級列與 §3 作「提升-後發先至」，p41 詳述標題作「提升-後發先制」；以 §2／§3 全名為 trait／feature 名，實際 p41 欄名前綴去除，正文保留。
4. **赤與藍之瞳／金橙之瞳 D 無池 vs 頁首綁定池**：兩檔 D 都有「能量池：無」，兩檔的 p5 prose 又說購買時要綁定能量池；依 R2f Q5 口徑，本體自身無池、消耗用綁定池；`pool: null`、D note 留「能量池：無」、prose 留綁定規則。
5. **超視／邪王真眼／鐳射眼無頁首總描述**：依原文不造總結，summary 用空字串；不把首個等級的描述升格。邪王 p8、鐳射 p8 只作該等級 `text`。
6. **缺級列**：R2f 新增的缺級（赤與藍 S、超視 S、遠與近 A／S、邪王 S）是 REG 表格列，不是原文段落；JSON 只列原文實際等級，不造等級列。
7. **鐳射眼舊 REG**：REG §2 的等級欄「原文無此欄」不是玩家文字；依原文 p7「一次性瞳術」建立自訂軸。REG §7 舊五欄體例的內部項目（無池是否 +1、抑制裝置是否完整物品等）不寫入玩家文字。
8. **黑與白之瞳「自由屬性分配」**：原文無獨立詳述，暫以 p7 屬性規則作其全文（ref p7、p9）；是否應計入特性的裁定仍留 REG §7，不影響本次 trait↔feature 對齊。
9. **玩家文字清理**：summary、prose、levels（title／label／text／special／price／note／attributes／trait 名與 rank）、features（name／rank／text）、attachments（name／relation／text）全部 regex 0 命中；`ref` 依慣例排除。正文中的原文錯字、異體字、標點（如「是是人類」「由於技能樹」「本裝置裝置」「週期爲分鐘」「纔／爲」）一律照錄；欄位名前綴依規則去除（含 p41 異名標籤）。
10. **附件去重**：本批兩件附件（邪王真眼「漆黑澤克斯原始型第二」、鐳射眼「抑制裝置」）都沒有與所屬 feature **同名同文**，故均保留；規格正文依 REG §4 規格段號取原文全文。

## 五、驗證紀錄

1. `python build/check_resource_json.py data/doujutsu/doujutsu_<名>.json`：9/9 **PASS**（逐檔 levels／features／attachments／skills／prose 計數見第一節）。
2. `python build/render_resource.py data/doujutsu/doujutsu_<名>.json`：9/9 成功，更新既有 `reader/samples/doujutsu_<名>.html`（24,734–30,321 chars；各檔皆含「稱號等級」，無「書本等級」或「原文無此欄」字樣）。
3. Trait↔feature 自查：28 個等級列、51 個 traits、51 個 features；同級同名同 rank，trait 無 feature 0、feature 未被掛用 0、rank mismatch 0。
4. 玩家文字 regex（不含 `ref`）：九份 **0 命中**；另掃 summary／prose／levels 文字／features／attachments 等玩家欄，無 §7、待裁定、原文疑誤、段號、節錄或「原文無此欄」。
5. 原文對位自查：全部 features 的每個正文段落均能在所引 `ref` 範圍內找到對應原文（含去欄名前綴），0 problems；levels text／special／attributes、summary、prose、attachments 均以 `R.parse_blocks` 原文重建。源文未被直接收錄者只剩結構化的「特性：」清單列與「技能樹：無」。
6. 隔離性：本次只改上述 9 個 JSON 與新增本報告；`render_resource.py` 依指示更新 9 個既有 reader sample HTML；未改其他 JSON，未跑索引／站點腳本，未改原文。
