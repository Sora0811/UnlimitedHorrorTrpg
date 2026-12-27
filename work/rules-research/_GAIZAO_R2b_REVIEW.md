# GZ5（16 檔）R2b 獨立覆核報告

- 日期：2026-12-27
- 角色：獨立覆核者 R2b（非建檔者）
- 對象：GZ5 16 檔 `data/gaizao/<id>.json`（變種人系列 6、X戰警系列 9、X戰警系列總綱 1）
- 原文：`sys.path.insert(0,'build'); import rule_digest as R; R.parse_blocks('資源/改造/'+rel)` 獨立重抽；不採用 writer self-check 的計數作依據。
- 方法：自寫臨時腳本（`_r2b_*`，收尾已清除）全量抽 16 檔玩家文字逐段精確子串比對、原文 block 反向覆蓋、traits↔features、欄位語義、skills/attachments、玩家 regex；官方 check/render 實跑；高風險檔人工逐 block 抽看。

## 總結

**RESULT: ok（16/16 PASS；0 確認 JSON 錯誤；0 JSON 修改）**

| 覆核項 | PASS | FAIL | 實測摘要 |
|---|---:|---:|---|
| 原文保真 | 16 | 0 | 693/693 段為原文 block 精確子串；0 空白正規化才命中、0 非原文。含 name/rank 一併驗。 |
| 原文覆蓋 | 16 | 0 | 528/528 blocks 全有落點（含標題、等級頭、特性行、頁首欄位）。 |
| 結構／一致性 | 16 | 0 | 46 levels、93 traits↔93 features；雙向 orphan 0、rank 不一致 0、重複 0；feature text 全非空。 |
| 玩家向衛生 | 16 | 0 | regex 全字串 0 命中；無 `ref`；`notes=[]`。 |
| 可執行驗證 | 16 | 0 | `check_resource_json.py` 16/16 PASS；`render_resource.py` 16/16 rendered。 |
| 問題處置 | — | — | JSON 已修 0、未修 0；僅 1 項 writer 報告合計數字錯誤（非 JSON，未改，見 R1）。 |

## 一、原文保真（PASS 16/16）

- 欄位範圍：`summary`；levels 的 `text/special/attributes/price/pool/trees` 與 `traits.name/rank`；features 的 `name/text/rank`；skills 全部文字欄；attachments 的 `name/text`；`prose.text`。`\n\n` 切段後逐段比對 `cv(block)`。
- 結果：**693 段全部精確命中；0 段需正規化、0 段非原文**。未改字、未摘要、未補規則。
- 原文段內 CRLF 合併為單空格：共 **14 blocks／6 檔**（式發使 1、念力 3、法則洞察 4、操能使 4、幻影貓 1、鋼力士 1），已在 `_GAIZAO_GZ5_report.md` §方法明示披露；屬覆核指示允許例外。其餘空白／標點原樣。
- `traits.rank="無"` 是無括號標記時的結構預設，非原文改寫；非「無」rank 全部可回原文括號。features/levels 標題（如「主體等級」「特性詳述」）與 `branch`／`relation` 屬 schema 結構文字，不列入規則句比對。

## 二、原文覆蓋（PASS 16/16）

- writer 稱 528/528，本覆核獨立重算 **528/528**；未覆蓋 0。
- 落點類型：正文直接入欄、去欄位前綴（本質/前提/價格/屬性/能量池/技能樹/特殊/描述等）、等級標題→label、等級頭+價格同 block→label+price、特性行→traits、頁標題→名單指定 `name`、「能量池：無」→`pool=null`（鎧 p4）。
- 特別確認：
  - 總綱 19/19：p1–p9 → summary（820 字）；p10–p19 → 4 篇 prose（亞種、裝備、戰衣、抑制裝置），無 levels/features/skills、`oncePrice=null`。
  - 死侍 35/35（含 p12「特殊：」併入無敵嘴炮王、兩件武器規格全段）、金剛狼 48/48（含技能樹 20 段）、萬磁王 34/34、風暴 20/20、矢量操作 71/71。
  - 孤獨王者 69/69（S 級特性 block45–69 全在該 feature text，2048 字）。
- 反向亦無錯位：本質/頁首前提/一次性價格與原文一致；成本價格 block 數 = levels + skills（46+3=49）；attributes/pool/trees/special 非空值逐項可回原文。

## 三、結構與欄位語義（PASS 16/16）

- levels：46 列，必填 `level,label,price,pool,trees,traits,special,text` 全齊；`oncePrice` 僅幻影貓/死侍/鋼力士有值且等於 row.price；多級檔均 null。
- traits↔features：93↔93；以 `(level,name,rank)` 雙向比對，orphan 0、rank mismatch 0、同名重複 0；features text 非空 93/93。
- 等級欄位：price 逐列可回原文；attributes 原文「屬性：無」按既有慣例保留字串「無」（金剛狼 D/C/B，全站 83 例同型式）；pool 非空 3 檔（孤獨王者血量、念力念力、操能使相關能量）；trees 非空 2 檔（死侍「開啓韋德裝備包」、金剛狼 C「開啓C級金剛狼技能樹」，照原文）。
- skills：3 條（死侍「韋德裝備包」；金剛狼「金剛狼鐵骨」「狂戰士之怒」）。未吃到下一技能標題；price/prerequisite 可回原文；action/cost/range/area/target/duration 等原文無→null；無誤 meta。
- attachments：死侍 2 條（冷鋼太刀、特種手槍），規格全文入 text；relation 為 schema 結構值。prose：7 篇（矢量 2、孤獨王者 1、總綱 4）皆原文全文。
- 唯一結構例外（已披露、合理）：等級無 heading 的 X 檔 label「D級/C級…」由價格前綴推得；頁首「本質」行在 X戰警 10 檔原文全缺 → `essence=null`（未自行補「特異本質」）。

## 四、玩家向衛生（PASS 16/16）

- 對 16 檔全部字串值（不限玩家規則欄）跑 `§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄`：**0 命中**。
- 無 `ref` 鍵；`notes` 全為 `[]`；無內部備註。

## 五、可執行驗證

```
python build/check_resource_json.py <16 檔>   → files 16 bad 0（16/16 PASS）
python build/render_resource.py <16 檔>       → rendered 16/16（reader/samples 已重生成）
```

- 未跑索引／站點腳本；未改其他批次、未改 scripts。16 檔 JSON 內容全程未改（本覆核沒有寫入 JSON）。

## 六、逐檔計數

| 檔 | blocks | levels | traits=features | skills/att/prose | 保真 | 覆蓋 | 判定 |
|---|---:|---:|---:|---|---:|---:|---|
| 矢量操作_一方通行 | 71 | 5 | 10 | 0/0/2 | PASS | 71/71 | PASS |
| 式發使 | 42 | 4 | 10 | 0/0/0 | PASS | 42/42 | PASS |
| 孤獨王者 | 69 | 5 | 6 | 0/0/1 | PASS | 69/69 | PASS |
| 念力 | 25 | 3 | 6 | 0/0/0 | PASS | 25/25 | PASS |
| 法則洞察 | 35 | 4 | 8 | 0/0/0 | PASS | 35/35 | PASS |
| 操能使 | 61 | 4 | 7 | 0/0/0 | PASS | 61/61 | PASS |
| 幻影貓 | 6 | 1 | 1 | 0/0/0 | PASS | 6/6 | PASS |
| 冰人 | 20 | 3 | 6 | 0/0/0 | PASS | 20/20 | PASS |
| 死侍 | 35 | 1 | 5 | 1/2/0 | PASS | 35/35 | PASS |
| 金剛狼 | 48 | 3 | 11 | 2/0/0 | PASS | 48/48 | PASS |
| 風暴 | 20 | 3 | 6 | 0/0/0 | PASS | 20/20 | PASS |
| 萬磁王 | 34 | 4 | 9 | 0/0/0 | PASS | 34/34 | PASS |
| 鋼力士 | 8 | 1 | 3 | 0/0/0 | PASS | 8/8 | PASS |
| X戰警系列（總綱） | 19 | 0 | 0 | 0/0/4 | PASS | 19/19 | PASS |
| 藍魔鬼 | 14 | 2 | 2 | 0/0/0 | PASS | 14/14 | PASS |
| 鎧 | 21 | 3 | 3 | 0/0/0 | PASS | 21/21 | PASS |
| **合計** | **528** | **46** | **93** | **3/2/7** | **16/16** | **528/528** | **16/16** |

## 七、人工抽看（高風險）

- **總綱**：無等級／特性／技能，僅 summary（p1–p9）＋4 prose；段落順序、標題、oncePrice、notes 均正確；p1 標題「變種人異能」收 summary 首段，無漏。
- **死侍**：5 traits 全對；p10 標題「超級精神病」與特性行「超級神經病」異文，writer 統一取特性行名、text 去原標題，已披露（見疑點 2）；p12 特殊句已入無敵嘴炮王 text；裝備包技能與兩件武器規格完整，技能未吃下一節。
- **金剛狼**：D「野性直覺」vs 描述「野獸直覺」同型異文，統一取特性行名；C/B「提升特性 - 雙特性」rank 原樣；兩技能文字／效果分界正確，未互吃標題；技能樹內「肉體加強／超合金爪」留在 skill text/effect，不建等級 feature，無 orphan。
- **萬磁王**：C p17「特殊：」續段已去前綴併入磁場操縱；A p33–p34 歸「金屬破壞」（見疑點 1）；C special 原文「， 由於…」照留；rank 與 traits 一致。
- **風暴**：B 價格原文即「B+4000」，照錄；3 級 6 features、rank／text 全對。
- **矢量操作**：5 級；每級「前提：」以原文前綴置於 row.text 首段，資訊未失；S「反射：反射：」只去一次前綴、原樣保留；p6/p7 入 prose「特殊」；summary 只取 p4，p5 另立 prose，未混充 summary。
- **孤獨王者**：S 級 feature 收 p45–p69 全部（雙分支＋概念武裝規格），無截短；血量規則另立 prose，D 級 pool 取「血量」。

## 八、問題清單（含證據與處置）

### 已修
- **無**（0 項）。未發現需改 JSON 的確認錯誤。

### 未修／僅記錄
- **R1（writer 報告算術錯誤，非 JSON）**：`_GAIZAO_GZ5_report.md` 逐檔表 levels 合計寫 **42**，但逐檔加總與本次實測（及官方 check 逐檔 `levels`）皆為 **46**。features 93、blocks 528、skills 3、attachments 2、prose 7 均正確。未改 writer 報告（依「報告僅作參考、不改他檔」慣例），以本報告為準。
- **Q1（萬磁王 A 級「金屬破壞」text 歸屬，灰色，未改）**：原文 p32 為「磁場操縱：」，p33–p34 以「你同時現在可以改變金屬的構造和形狀…」續述；writer 將 p33–34 歸入 trait「金屬破壞」的 feature text。此段亦可讀作磁場操縱續文，但「金屬破壞」無其他獨立描述，不歸入則該 feature text 必空。屬已披露的取捨，非可逕行改字的實錯，保留待維護端裁定。
- **Q2（死侍／金剛狼 特性名與描述標題異文，已披露，未改）**：死侍 p5 特性行「超級神經病」／p10 標題「超級精神病」；金剛狼 p6「野性直覺」／p8「野獸直覺」。為滿足 traits↔features 同名同級，writer 統一取特性行名、text 去原標題前綴，原標題變體未保留。屬原文自身不一致，非 writer 改字；保留待裁定。
- **Q3（金剛狼技能樹內特性未建 tree feature，已披露，未改）**：p34「特性：肉體加強（雙特性），超合金爪（雙特性）」及超合金爪規格（p35–43）留在 skill「金剛狼鐵骨」的 text/effect，未另建 `tree` features。等級 traits 不含它們，故 orphan 0；僅為表示層選擇，不影響 SKILL 全文保真。
- **Q4（矢量操作每級前提、死侍/金剛狼 trees 字串，已披露，未改）**：row 無前提欄，故「前提：…」以原文前綴放 row.text；trees 取原文全值「開啓韋德裝備包」「開啓C級金剛狼技能樹」（與 section title「韋德裝備包」「金剛狼技能樹」字面略異）。皆原文照錄，無規則誤置。

## 九、遺留疑點（非已證缺陷）

1. X戰警 10 檔原文皆無「本質：」行，`essence=null` 為字面忠實；如維護端要依目錄統一補「特異本質」，屬規則/呈現決策，非本批可改。
2. writer 報告稱「md-v2 無截短/漏段/異文」；本覆核以原文 blocks 為權威，未另逐字重驗 md-v2 全量（非覆核必要項）。
3. 呈現層沿用 pilot 遺留：renderer 不顯示 skills `prerequisite`、level=None 排序等，與本批資料無關。

**最終：RESULT: ok — 16/16 檔 PASS，0 確認 JSON 錯誤、0 JSON 修改；samples 16 頁已重生成；僅 1 項 writer 報告合計數字錯誤與數項已披露取捨列於上。**
