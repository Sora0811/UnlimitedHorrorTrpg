# PILOT #3｜《劍魔魔導書》JSON 精修報告

- 日期：2026-12-27
- 對象：`data/grimoire/grimoire_劍魔魔導書.json`（初稿來自 `build/convert_grimoire_reg.py`）
- REG：`work/experiment/v6/reg/grimoire_劍魔魔導書.md`
- 原文：`Resource/資源/魔導書/劍魔魔導書/index.html`（`R.parse_blocks('資源/魔導書/劍魔魔導書')`，共 56 段，段號 p1–p56）
- 輸出頁：`reader/samples/grimoire_劍魔魔導書.html`
- 結論：**RESULT: ok**

## 1. 覆核結果

所有原文段落皆以 `rule_digest.parse_blocks()` 取出的文字為準，逐段做字串比對（非以 REG 摘要代替原文）。

| 項目 | 原文依據 | 結果 |
|---|---|---|
| summary | p2 全文 | 完全一致（含原文「介制」） |
| prose：全書規則 | p3–p9 | 7 段全在、逐段一致；含分支互斥、需同等級以上之劍／每低 1 級 -4DP、智力→敏捷／技能→白刃、B 級後限本書法術、無魔術甲冑改每級贈特性、無法升 S、魔力池規則 |
| levels D | p11 | 文字一致；label「D 級劍魔」 |
| levels C | p13–p15 | 文字一致；label「C 級劍魔」 |
| levels B | p17 | 文字一致；label「B 級劍魔」 |
| levels A | p19 | 文字一致；label「A 級劍魔」 |
| levels S | p8 | label「缺級」；text「劍魔魔導書無法提升至S級。」 |
| features | p11／p17／p19／p20 | 4 條全文逐字一致 |
| skills | p28–p56 | 6 條；effect 皆為原文全文（見 §2） |
| attachments | REG §4「無」 | 維持不建；未造任何附屬 |
| notes | — | 維持 `[]` |

### trait ↔ feature 對應

| 等級 row | traits | 對應 feature（level + name） | 頁面 level 卡 |
|---|---|---|---|
| D | 劍魔 | D／劍魔（p11） | 掛到全文 |
| C | （空） | — | 無特性掛載 |
| B | 劍魔 | B／劍魔（p17） | 掛到全文 |
| A | 劍魔、劍之精靈 | A／劍魔（p19）、A／劍之精靈（p20） | 兩條皆掛到全文 |
| S | （空） | — | 正確無 traits |

- 4 條 features 全部被 traits 引用；渲染後 level 卡有 4 個 `tb`、4 個 `tb-text`，皆成功掛載。
- C 級原文無名稱（REG 以語意不造名），維持 traits 空、不新增特性。
- S 級維持缺級列，traits 空。

## 2. 修改內容

### 2.1 prose 重整

- **全書規則／說明**：改為只放 p3–p9（原文照錄、`\n\n` 分段）。移除原先重複放在 prose 的 p13–p15（C 級規則），它已完整保留在 levels C 的 text。
- **新增第二個 prose「劍魔法術書」**（置於 features 之後、skills 之前，依原頁順序）：
  - 標題取 p21「劍魔法術書」；
  - text 收 p22 規則、p23–p26 法術名錄、p27「DC 兩級法術參考核心」；
  - 補回初稿漏掉的 p23「D ：魔力爆發」、p24「C ：劍之精靈」；
  - p25、p26 原本內含 `<br>` 造成的 `\r\n` 與多餘空白，正規化為單行「B: 飛劍之舞，劍靈罩」「A: 大地之劍，流星雨」，文字未改。
- 全書規則不再遺漏「B 後只能選本書法術」「無魔術甲冑改每級送特性」「無法升 S」「魔力池」等句；p4 的「每低1級…-4DP器械減值」原樣保留。

### 2.2 levels

- 將 label 的空格還原為原文標題寫法：`D級劍魔` → `D 級劍魔`、`C級劍魔` → `C 級劍魔`、`B級劍魔` → `B 級劍魔`、`A級劍魔` → `A 級劍魔`；S 維持 `缺級`。
- 各級 text 只收該級原文：D＝p11、C＝p13–p15、B＝p17、A＝p19、S＝p8。移除初稿在 D–A 各列重複附加的 p7「劍魔魔導書不提供給你魔術甲冑，改爲每等級額外附贈一個特性。」（屬全書通用規則，只在 prose 保留一次；做法同其他 pilot 不重複通用規則句）。
- A 級 row text 只收 p19；p20 劍之精靈全文由 A 級 trait 對應的 feature 掛入 level 卡。

### 2.3 features

- 4 條 text 已逐字核對，**未改文字**：D 劍魔＝p11、B 劍魔＝p17、A 劍魔＝p19、A 劍之精靈＝p20。
- `rank` 皆為原文標記「無」；`ref` 依 SCHEMA 保留作溯源。

### 2.4 skills（本次主要修正）

原文的 B／A 級法術在 p39／p44／p49／p55–p56 是**無標籤段落**，初稿的 `effect` 是摘要（改寫）而非原文，已全部換回原文全文；D／C 級原本已是原文，僅覆核。

| 法術 | level | price | action（施法時間） | cost（消耗） | range（施法範圍） | duration（持續時間） | effect 原文 |
|---|---|---|---|---|---|---|---|
| 魔力爆發 | D | D+500（p28） | —（無標籤，不造） | — | — | — | p29–p32 全文 |
| 劍之精靈 | C | DD+1000（p33） | —（無標籤，不造） | — | — | — | p34 全文 |
| 飛劍之舞 | B | —（原文無價格欄） | 一個整輪動作（p37） | 5 點魔力 +X 點（p36） | —（原文無） | 至多 5 輪，每輪消耗 1 點魔力。（p38，補回句末句號） | p39 全文（原為摘要） |
| 劍靈罩 | B | — | 一個標準動作（p42） | 5 點魔力（p41） | — | 5 輪（p43） | p44 全文（原為摘要） |
| 大地之劍 | A | — | 一個整輪動作（p47） | 9 點魔力（p46） | 以你爲圓心，半徑智力 *5 的圓。（p48） | —（原文無） | p49 全文（原為摘要） |
| 流星雨 | A | — | 特殊（p52） | 特殊（p51） | 以你爲圓心，半徑智力 *10 的圓。不識別你以外的敵我。（p53） | 特殊（p54） | p55–p56 全文（原為摘要） |

- 欄位對映：原文「施法時間」→ `action`、「消耗」→ `cost`、「施法範圍」→ `range`、「持續時間」→ `duration`；未把無標籤的敘述句升格為 meta（魔力爆發的「自由動作／一輪一次」、劍之精靈的觸發條件都只留在 `effect`）。
- `text` 全部維持 `null`（原文沒有「描述：」標籤）；`note` 全部維持 `null`（原文沒有「備註：」標籤）。
- **大地之劍**：修正 `range`——初稿把 p49 整段效果也塞進 range，現只留 p48 的施法範圍；移除重複的 note（初稿 note 只是重述 range，且用「為」而非原文「爲」）。
- **流星雨**：移除重複的 note（初稿 note 只是重述 range）；range 以 p53 原文為準。
- 大地之劍／流星雨初稿把「劍之精靈牽動大地波動…」「第一輪逼出全部魔力…」摘要化，已補回 p49、p55–p56 的完整原文（含流星雨的施法代價、反傷、失去意識與武器粉碎判定）。
- 非標準寫法一律照原文，不自行更正：`DD+1000`、`X 點`、`稱號的等級 C1-A3`、`特殊`、`轉專有法術` 等。

### 2.5 未改動

- summary、features 文字、top-level 的 `id/name/source/essence/prerequisite/oncePrice`、`notes: []`、無 attachments。
- 沒有把 REG §7 的未解／待裁定／原文疑誤內容帶入 JSON。

## 3. 玩家向自查

對以下玩家文字欄位跑正則（共 43 個非空欄位）：

- summary、oncePrice；
- prose 的 text；
- levels 的 label／text／special／pick／gift；
- features 的 text；
- skills 的 name／text／effect／note／action／cost／range／area／target／duration／dc／power／profession／components／keywords／opposed／prerequisite／produces。

正則：`§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄`

結果：**0 命中**。另查「原文／語意登錄／REG／未解／覆蓋／守恆／游離文字」亦 0 命中。

- `ref` 欄依 `data/SCHEMA.md` 保留為溯源 metadata（如 `p11`），不屬玩家文字欄位，未納入上述檢查；渲染器會把 feature 的 ref 顯示在標題旁（沿用既有 pilot 慣例）。
- 已確認 JSON 全文無 `\r`。

## 4. 取捨／疑點（均為原文如此，未改字）

1. **levels 與 features 重複顯示（取捨）**：依指示保留 levels D／B／A 的 row.text 全文（p11／p17／p19），同時 features 也放同名同級全文供 trait 掛載；因此渲染後 D／B／A level 卡內，特性區塊（`tb-text`）與下方級別文字（`lv-text`）會各出現一次同段文字。若之後要避免同卡重複，可把 D／B／A 的 row.text 設為 null（文字仍由特性區塊完整呈現）；本次依「levels text 各級全文」指示保留。
2. **A 級 p20 不進 row.text**：p20 是 A 級 trait「劍之精靈」的 feature 全文，已掛到 level 卡；row.text 依 REG §2 特殊欄只放 p19。頁面上 A 級卡會顯示 劍魔（p19）、劍之精靈（p20）兩條特性全文。
3. **p7 只留一處**：p7「每等級額外附贈一個特性」只在 prose p3–p9 出現一次；初稿附加於 D–A 四個 row.text 末尾的重複句已移除，未改 p7 本身文字。
4. **原文未解處不代改**：p2「介制」、p22「轉專有法術」、p34「你稱號的等級 C1-A3」、p36「+X 點」、p33「DD+1000」、p52–p54「特殊」、p53「不識別你以外的敵我」、p4「與比施展法術等級高或者一樣的劍」皆原樣保留，未自行修字或補規則。
5. **p27「DC 兩級法術參考核心」**：屬原文文字，照錄於「劍魔法術書」prose；未把它當成 D／C 法術的規則去推論或補價格／技能樹。
6. **p1「魔劍士――特殊魔導書」**：為原頁標題；JSON `name` 依檔名／指定資源名維持「劍魔魔導書」，未將 p1 另塞入玩家文字（summary 依指示只取 p2）。
7. **S 級 text 用字**：使用原文 p8「劍魔魔導書無法提升至S級。」（無空格），與指示的語意「無法提升至 S 級」一致。
8. **attachments**：REG §4 明言無、p7 明言不提供魔術甲冑，p20／p34 劍之精靈為能力／法術效果非具名實體；依指示不建附件、不拆 child。

## 5. 驗證紀錄

```
> python build/check_resource_json.py data/grimoire/grimoire_劍魔魔導書.json
PASS data/grimoire/grimoire_劍魔魔導書.json {'name': '劍魔魔導書', 'levels': 5, 'features': 4, 'skills': 6, 'attachments': 0, 'matrix': 0, 'prose': 2, 'children': 0, 'options': 0}
files 1 bad 0

> python build/render_resource.py data/grimoire/grimoire_劍魔魔導書.json
rendered D:\Codex\UHTRPG rulebook\reader\samples\grimoire_劍魔魔導書.html 34486 chars
```

- 逐段字串核對：summary／prose／levels／features／skills effect 與 meta 全數 PASS。
- 渲染檢查：5 張 level 卡、4 個 `tb` 與 4 個 `tb-text`（特性全文皆掛載）、6 張 skill 卡。
- 未執行任何索引／站點腳本，未改動其他 JSON。
