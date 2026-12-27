# D2 瞳術批次精修報告（9 份）

- 精修對象：`data/doujutsu/` 的 9 份 JSON——狂氣之瞳、生命之眼、白眼、看破之眼、瞳人語、石化魔眼、緋紅之眼、螺旋魔眼、見稽古之瞳。
- 原文：`Resource/資源/瞳術/<名>/index.html`，以 `sys.path.insert(0,'build'); import rule_digest as R; R.parse_blocks('資源/瞳術/<名>')` 取段，第 N 段＝pN。
- REG：`work/experiment/v6/reg/doujutsu_<名>.md`；另核對 `R2F-CHANGELOG-DOUJUTSU.md`、`R2B-REVIEW-DOUJUTSU.md`、`_PILOT_doujutsu_report.md`。
- 範圍：只修改上述 9 份 JSON；另新增本報告與暫存核對腳本。依指示執行 `build/render_resource.py`，輸出更新既有 `reader/samples/doujutsu_<名>.html`。未跑索引／站點腳本，未改 REG／原文／其他 JSON。

## 一、總表（修正後）

| 檔 | levels | traits 合計 | features | attachments | skills | prose |
|---|---:|---:|---:|---:|---:|---:|
| 狂氣之瞳 | 4 | 11 | 11 | 0 | 0 | 0 |
| 生命之眼 | 4 | 4 | 4 | 0 | 0 | 0 |
| 白眼 | 4 | 6 | 6 | 2 | 0 | 1 |
| 看破之眼 | 1 | 1 | 1 | 0 | 0 | 0 |
| 瞳人語 | 1 | 1 | 1 | 1 | 0 | 0 |
| 石化魔眼 | 4 | 4 | 4 | 0 | 0 | 1 |
| 緋紅之眼 | 1 | 1 | 1 | 0 | 0 | 0 |
| 螺旋魔眼 | 3 | 3 | 3 | 0 | 0 | 0 |
| 見稽古之瞳 | 4 | 12 | 12 | 0 | 0 | 0 |

## 二、全批共通修正

1. `levels[].title`：全部由「書本等級」改為**「稱號等級」**。
2. `levels[].text`：
   - 有原文「描述：」者，去掉該前綴，只留該級描述全文，未串入下一級；逐級以 REG §2「描述段號」回原文重算核對。
   - 原文該級沒有「描述：」欄者，設為 `null`（不再把「特殊：」句誤當描述）。適用：生命之眼 D–A、石化魔眼 D–A、螺旋魔眼 B。
   - 單一兌換單位（看破之眼、緋紅之眼）用頁首描述（看破之眼 p8–p9、緋紅之眼 p8）。
3. `price`：原文無此欄者維持 `null`；看破之眼 `C+1200`、瞳人語 `C+1200`、緋紅之眼 `D+600` 照原文保留。
4. `pool`：只取該級原文「能量池：」欄。原文寫「無」者 `pool: null` 並在該列 `note` 記「能量池：無」；原文無此欄者 `null`、不向下承接。
5. `trees`：原文皆「技能樹：無」→ `[]`，未造技能樹。
6. `attributes`：原文無屬性欄者不新增（生命之眼、白眼、瞳人語、緋紅之眼、螺旋魔眼、見稽古之瞳）；狂氣之瞳（自由屬性點）、看破之眼、石化魔眼沿用初稿由 REG 正規化的屬性字串（見各檔說明）。
7. `special`：26 列全部改為原文「特殊：」句（去前綴），未搬入 REG 的 +N 特性核算摘要。
8. `features[].text`：有特性詳述者全部去掉首段「特性名：」前綴（含冒號後空格的清理），全文由原文首段＋續段以 `\n\n` 串接；`ref` 沿用 REG §3。修正初稿 converter 的「丟掉 ≤50 字首段」與個別截字問題（見生命之眼 A、白眼 忍術）。
9. `traits`：以同級同名 feature 的 rank 對齊；修正白眼 C/B「洞察」與見稽古之瞳 C「洞察」的 rank。修正後所有 level 的 traits 都有同級同名同 rank feature，orphan 0；所有 feature 也都有對應 trait，反向 orphan 0。本批 REG §2 特性名與 §3 feature 名無差異，未改名。
10. `prose`：只保留全頁一般規則（原文明列在頁首、不屬於任何一級的「特殊：」）——白眼 p4、石化魔眼 p5。看破之眼、瞳人語、緋紅之眼的初稿 prose 其實是單一兌換單位的「特殊：／前提：／屬性：」欄位，已歸回該列或頂層，prose section 移除。不放 REG §7。
11. `summary`：取原文頁首「描述：」全文（含原文「描述：」標籤，比照 pilot）；見稽古之瞳原文無總描述 → 空字串。不放 REG §7。
12. `skills`：9 份 REG §5 全為「無」，未造 `skills` section（0 條）。
13. `attachments`：只保留 REG §4 具名者；`text` 取「規格段號」原文全文，`name／relation／ref` 依 REG §4。與 feature 完全同名同文者本批沒有；部分重疊者保留（見白眼、瞳人語）。

## 三、逐檔修正與取捨

### 1. 狂氣之瞳（4 levels／11 features／0 attachments／0 skills／0 prose）

- levels：D 補 `note: 能量池：無`；4 列 `text` 去「描述：」；4 列 `special` 補原文（D「由於沒有技能樹和能量池，額外獲得2個特性。」；C／B／A「由於沒有技能樹，額外獲得1個特性。」）。`price` 全 `null`；C／B／A 原文無能量池欄，未承接 D 的「無」。
- features：波視覺、波改變、B 波長改變、振幅改變、提升-波視覺、相位爲正/相位爲逆 6 條有詳述者去前綴。
- 取捨：D／C／B／A 的「屬性自由分配」4 條與 C「波長改變」1 條，原文特性欄有列但**無獨立詳述**；JSON 保留為 feature，`text` 沿用原文「特性：…」該行（非自造、非節錄），traits 才能對齊。C 特性欄「波長改變」與詳述「波改變」的異寫照原文保留（REG §7 #4）。
- 原文疑誤照錄：p37 振幅段「目標的波長會立刻變回初始值」、p41「支付支付」、p48「勝出樹」均未改（REG §7 #6、#8）。
- attributes：沿用初稿 `待定｜自由屬性點 N（單屬性上限 M）｜內在加值`（REG 正規化字串；未另改）。

### 2. 生命之眼（4 levels／4 features／0 attachments／0 skills／0 prose）

- levels：D–A 原文均無「描述：」欄；初稿誤把「特殊：」句放進 `text`，已改 `text: null`，`special` 放原文句（D +4、C／B／A +3）。D 補 `note: 能量池：無`。`price` 全 `null`；C–A 無能量池欄未承接。
- features：4 條「詛咒打擊／提升-詛咒打擊」皆去前綴；**A 級補回被 converter 丟掉的首段 p31**「現在，本瞳術造成的所有效果皆爲S級詛咒效果，持續時間爲永久。」，其後 p32–p34 全文保留（含例子）。
- 取捨：A 級原文稱效果皆爲「S級詛咒效果」，層級標示仍是 A；照原文保留，不改字（REG §7 #6）。D「六特性」照原文（REG §7 #5）。全頁無屬性欄，未新增 attributes。
- 全頁只有 p3 總描述，summary 保留；D–A 不再重複處理總描述。

### 3. 白眼（4 levels／6 features／2 attachments／0 skills／1 prose）

- levels：D–A `text` 去「描述：」（B p26 原文句末「，」照錄）；4 列 `special` 補原文（p9／p17／p25／p33）。C、B 的 traits「洞察」rank 由「四特性」改**「五特性」**，與同級 feature 對齊；A traits 對齊提升-洞察（三特性）、月之魔像（雙特性）。D `pool: 查克拉`；C–A 無能量池欄未承接。
- features：洞察 D／C／B、提升-洞察、月之魔像去前綴（原文「洞察： 」「提升-洞察：」等）。**D 忍術補回初稿被截掉的後半**「，本能力並非開啓本瞳術後施展。」（p11 全文）。
- prose：p4 全頁特殊保留（含「特殊：」前綴）；summary p3 保留。
- attachments（REG §4）：
  - 月之魔像：`relation: 生成`、`ref: p38–p54`（段號範圍）、`text` = 規格段號 p40–p54 原文全文（p38–p39 為特性敘述，不在附件規格內）。
  - 轉生求道玉：`relation: 生成`、`ref: p37`、`text` = p37 全文。
  - 兩者與 feature 部分重疊但非完全同名同文（月之魔像 feature 含 p38–p39；轉生求道玉出自提升-洞察 p37），依指示保留，未去重。
- 取捨：C／B 特性原名「洞察（五特性）」，原文無「提升-」字；照原文保留，未依 REG 備註改名（REG §7 #4）。原文未列 S 級，JSON 未造 S 列。

### 4. 看破之眼（1 level／1 feature／0 attachments／0 skills／0 prose）

- 單一兌換單位：原文無等級行，初稿 `level/label = 原文無此欄` 會命中玩家文字禁詞；依頁首價格 `C+1200` 與「一次性瞳術」推為 `level: C`、`label: C級（一次性）`，feature level 同步 `C`。這是顯示層推導，非原文另有 C 級行（REG §7 #1）。
- levels：`special` 補 p7 原文（去「特殊：」）；`text` = p8–p9 全文去「描述：」；`price: C+1200`；`pool: null`；`trees: []`；attributes 沿用初稿「感知+3、決心+3（內在加值）」。
- features：識破去「識破：」前綴，p10 全文；`ref: p6、p10`。R2F E3 已確認 p8 確有「描述：」標籤，本次取 p8–p9。
- prose：初稿 prose 實為 p7「特殊：」＋p4「屬性：」，兩者已分別歸入 row；無全頁一般規則，移除 prose section。
- 取捨：原文 p2「本質：特異本質、」末尾頓號疑誤，`essence` 依 REG／初稿維持「特異本質」，不把頓號帶進結構欄；原文 p7 特殊句未改字。全頁無能量池欄，未造 pool／note。

### 5. 瞳人語（1 level／1 feature／1 attachment／0 skills／0 prose）

- levels：C 級；`special` 補 p10 原文（去「特殊：」）；`text` = p11 去「描述：」；`price: C+1200`；`pool: null`；`trees: []`；無 attributes。summary = p5–p6 總描述全文（含原文「描述：」）。
- features：瞳人去「瞳人：」前綴，p12–p20 全文。
- prose：初稿 prose 為 p4「前提：」＋p10「特殊：」；前提已在頂層 `prerequisite`，特殊已入 row，兩者皆非全頁一般規則，prose section 移除。
- attachments（REG §4）：瞳人、關係「生成」、`ref: p13–p20`、`text` = p13–p20 規格全文。此段同時是 feature「瞳人」的後半（feature 另有 p12），**非完全同名同文**，故兩處都保留，未去重。
- **玩家文字 regex 例外（重要）**：summary p6 原文「由是益自檢束，鄉中稱盛德焉」含「自檢」二字，是原文文言「自我檢束」的一部分，並非內部自檢標記。依「原文照錄不改字」保留；全批 regex 掃描僅此 1 筆命中（見第四節）。若驗收要求機械 0 命中，需由維護者裁定是否寧可改動原文（本檔未改）。

### 6. 石化魔眼（4 levels／4 features／0 attachments／0 skills／1 prose）

- levels：D–A 原文均無「描述：」欄；初稿把「特殊：」當 `text`，已改 `text: null`、`special` 放原文句（p11／p18／p25／p33）。D 補 `note: 能量池：無`；C–A 無能量池欄未承接。attributes 沿用初稿 REG 正規化字串（D「耐力+1、感知+1、風度+2（內在加值）」等 4 列）。
- features：凝固、提升-凝固 ×3 去前綴，全文保留（含 C p20、B p27–p28、A p35–p36 續段）。
- prose：p5 全頁特殊保留（含「特殊：」前綴）；summary p4 保留。
- 取捨：p4「美杜沙」與同段「美杜莎」異寫照原文保留（REG §7 #6）；屬性原以空格分隔，JSON 沿用既有正規化頓號＋加值類型（REG 已記，未再改結構）；無價格欄全 `null`。

### 7. 緋紅之眼（1 level／1 feature／0 attachments／0 skills／0 prose）

- 單一兌換單位：原文無等級行；依頁首 `D+600` 與「一次性瞳術」推 `level: D`、`label: D級（一次性）`，feature level 同步 `D`（REG §7 #1 同理）。
- levels：`pool: 念能力`；`price: D+600`；`special` 補 p7 原文；`text` = p8 去「描述：」；`trees: []`；無 attributes。summary p8 保留（與該列 text 同源，單一兌換單位本來只有這一段描述）。
- features：絕對時間去「絕對時間：」前綴，p9–p11 全文。
- prose：初稿 prose p7「特殊：」屬單一兌換單位，已入 row；無全頁一般規則，移除 prose section。
- 取捨：原文未列 D–S 等級軸，D 為價格推導；原文 p10 的風度／決心表現加值是特性效果，未放入 attributes（照原文無屬性欄）。

### 8. 螺旋魔眼（3 levels／3 features／0 attachments／0 skills／0 prose）

- levels：D、C `text` 去「描述：」（D「描述： 開啓…」前綴後空格一併清）；**B 級原文無「描述：」欄，`text: null`**，初稿誤放特殊句已修正。3 列 `special` 補原文（p8／p16／p22）；D 補 `note: 能量池：無`；C／B 無能量池欄未承接；`price` 全 `null`。
- features：扭曲、提升-扭曲 ×2 去前綴，全文保留（B 含 p24 續段）。
- 取捨：D「扭曲（九正特性三負特性）」照原文保留（REG §7 #4），未因超出模板而改；原文只列 D–C–B，未造 A／S 列；全頁無屬性欄，未新增 attributes。

### 9. 見稽古之瞳（4 levels／12 features／0 attachments／0 skills／0 prose）

- levels：D–A `text` 去「描述：」；4 列 `special` 補原文（p7／p15／p28／p38，句末無標點照錄）；D 補 `note: 能量池：無`；C–A 無能量池欄未承接；`price` 全 `null`。
- traits：C「洞察」rank 由「無」改**「三特性」**，與同級 feature 對齊；其餘 traits 不變。D「鷹視／看破／洞察」、B「提升-鷹視／提升-看破／記憶」、A「明晰／提升-記憶／提升-看破」均對齊。
- features：C 洞察、B 記憶、A 提升-記憶 去前綴；其餘原本已無前綴或只有「特性名：」前的稱謂；12 條全文均回原文。C 洞察含 p19–p24 成功數表全文。
- summary：原文無頁首「總描述：」欄；初稿放內部說明文字，已改空字串 `""`（無總描述）。
- 取捨：A 明晰 p40 稱「鷹眼」特性，但本頁特性名為「鷹視」（REG §7 #5）；feature 名依原文特性欄「鷹視」，內文「鷹眼」照原文不改。C「洞察」與 D「洞察」同名而無「提升」字，原文特性欄與 REG §3 皆如此，未改名（REG §7 #4）。A 描述取 p39（R2F E1 已修正），已核對。
- R2F E2（p1–p43、p35–p43）是 REG 段號修正，不影響 JSON 欄位；本檔原文 43 段。

## 四、驗證紀錄

1. **JSON 檢查**：`python build/check_resource_json.py data/doujutsu/doujutsu_<名>.json` 9 檔全 **PASS**；計數如上表（skills 全 0）。
2. **渲染**：`python build/render_resource.py data/doujutsu/doujutsu_<名>.json` 9 檔全成功，更新 `reader/samples/doujutsu_<名>.html`（約 23.5k–33.4k chars）。
3. **trait ↔ feature**：逐檔雙向檢查——level 的每條 trait 都有同級同名同 rank feature；每條 feature 都有對應 trait。**orphan 0、rank mismatch 0**。
4. **全文回源**：
   - level 的 `text` 與 REG §2「描述段號」原文逐段比對：9 檔全符（無此欄者 `null`）。
   - `special`、`summary`、`prose`、`attachments.text` 的每一段皆為原文連續段落；attachments 3 件與 REG §4 規格段號逐字相符。
   - features 逐條以 REG §3 段號重建全文比對：9 檔全符（單一兌換單位僅 level 由「原文無此欄」推為 C／D，差距已說明）；全文無截字、無串級。
5. **玩家文字 regex** `§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄`：除 `ref` 欄外掃描全部字串（summary、prose、levels 欄位、traits、features、attachments、skills/notes 等）。
   - 結果：**僅 1 筆命中**——瞳人語 summary 原文「益自檢束」的「自檢」。其餘 8 檔 0 命中，瞳人語其他欄位 0 命中。此為原文文言詞，不是內部標記；為守「原文照錄不改字」未改（見上）。其餘內部詞（待裁定／原文誤／原文無此欄／段號／節錄／§／pN）全批 0 命中。
6. **未動**：`id／type／name／source／schema／essence／prerequisite／oncePrice／notes` 與 REG 原文檔、其他 JSON 未改（attributes 僅依原文／初稿保留，未另行改寫）。

## 五、剩餘疑點與取捨（集中）

- **regex 例外**：瞳人語「自檢束」。若「0 命中」是硬性驗收，需裁定改原文或放寬 regex；本魚未改字。
- **無等級行單一兌換單位的 level 表示**：看破之眼→C、緋紅之眼→D 是依頁首價格與「一次性」推導的顯示值（label 加「（一次性）」），避免玩家卡出現「原文無此欄」；REG §2 原文欄仍記無等級行。
- **attributes 正規化**：狂氣之瞳「待定｜自由屬性點…」、看破之眼「感知+3、決心+3（內在加值）」、石化魔眼「耐力+…（內在加值）」沿用初稿 REG 正規化字串；若要求 attributes 逐字原文（如「共4點屬性自由分配，最高項不超過2」／「耐力+1 感知+1 風度+2」），需另行統一全批。
- **無詳述的 trait**：狂氣之瞳「屬性自由分配」×4 與 C「波長改變」無原文詳述，feature 保留原文「特性：…」行。這是本批唯一不是獨立詳述全文的 feature 文字；不造文字、不刪 trait。
- **附件與特性重疊**：白眼月之魔像（feature 含 p38–p39，附件只 p40–p54）、瞳人語瞳人（feature 含 p12，附件 p13–p20）非完全同名同文，故兩處並存；未按「完全同名同文」去重。
- **月之魔像 ref 口徑**：JSON `ref` 用 REG §4 段號範圍 p38–p54，`text` 用規格段號 p40–p54；若下游要求 ref＝實際收錄範圍，可改 p40–p54。
- **缺描述列**：生命之眼、石化魔眼各 4 列與螺旋魔眼 B 列原文無「描述：」，`text` 一律 `null`，未用特性文充數。
- **REG vs 原文**：本批 REG／R2 修正後與原文核對，JSON 特徵名、rank、描述段號均以原文為準；已知異文（狂氣「勝出樹／支付支付／波長」、生命 A「S級詛咒」、白眼 C/B「洞察」無提升、見稽古「鷹眼」、石化「美杜沙／美杜莎」）皆照原文保留，未擅改。
