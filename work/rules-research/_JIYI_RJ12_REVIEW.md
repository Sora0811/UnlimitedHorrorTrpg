# 技藝 J12 獨立覆核報告（RJ12，14 檔）

- 範圍：`_JIYI_BATCHES.md` J12 14 檔（氣掌握 → 雷電神腿）；僅處理本批 JSON、render 後 samples、本報告與臨時腳本。
- 方法：自寫全量稽核腳本（`_rj12_verify.py`／`_rj12_dump.py`／`_rj12_assign.py`，收尾已刪），不沿用 writer self-check。逐檔 `R.parse_blocks('資源/技藝/肉搏技藝/'+rel)`＋`R.parse_strays`；全 JSON 玩家文字逐段回查原文子串；逐 block 覆蓋；結構／orphan／rank／重名／必填；skills meta 標籤與原文定位；玩家 regex／ref／notes；另人工抽看 8 個高風險檔全部原文 blocks。
- 對照：`_JIYI_J12_report.md` 只作參考；結論以原文與重跑結果為準。

## 總結

| 項目 | 結果 |
|---|---|
| `build/check_resource_json.py` | **PASS 14/14**，files 14 bad 0 |
| `build/render_resource.py` | **rendered 14/14**（14 個 J12 samples 已重新產生） |
| 原文保真 | **PASS 14/14**；非原文規則文字 **0**；僅結構性 name/section title/kind/level token（見取捨） |
| 原文覆蓋 | **PASS 14/14**；356 blocks＋0 strays 全部有去處，漏段 0 |
| 結構 | **PASS 14/14**；levels 16 rows 必填齊、orphan 0、rank mismatch 0、空 feature 0、同級同名重複 0、skills 53 欄位齊 |
| 玩家衛生 | **PASS 14/14**；regex 0、`ref` 0、`notes=[]` 14/14 |
| 計數 | blocks 356、strays 0、levels 16、traits/features 0/0、skills 53、attachments 0、prose 18 |
| 確認錯誤 | **0（已修 0／未修 0）**；未修疑點／取捨 10 項 |

> 保真口徑：JSON 玩家字串切 `\n\n` 後逐段為原 block 子串；容許去欄位前綴與已披露的段內換行合併單空格。全部非結構文字命中 0；`summary`、levels text、skills text/effect/note/prerequisite/price、prose 全部回查通過。覆蓋口徑：原 block 整理後各原文行皆可對到 JSON 欄位值（去「前提／價格／描述／效果／招式效果／先決／加成／能量／分類／前置／本質／說明」等前綴）；初版腳本 7 行因 CRLF 或前綴被旗標，逐行人工核對皆為拆欄所致，非漏段。

## 每檔結果

| id | blocks / strays | levels / features / skills / prose | 保真 | 覆蓋 | 結構 | 衛生 |
|---|---:|---|---|---|---|---|
| jiyi_氣掌握 | 17 / 0 | 4 / 0 / 0 / 0 | PASS | PASS | PASS | PASS |
| jiyi_波動拳 | 25 / 0 | 0 / 0 / 5 / 0 | PASS | PASS | PASS | PASS |
| jiyi_海虎爆破拳 | 22 / 0 | 4 / 0 / 0 / 1 | PASS | PASS | PASS | PASS |
| jiyi_無名肉搏技 | 5 / 0 | 0 / 0 / 2 / 1 | PASS | PASS | PASS | PASS |
| jiyi_無限拳 | 27 / 0 | 0 / 0 / 5 / 0 | PASS | PASS | PASS | PASS |
| jiyi_獸王拳 | 34 / 0 | 4 / 0 / 0 / 2 | PASS | PASS | PASS | PASS |
| jiyi_真釋迦擲象功 | 6 / 0 | 0 / 0 / 9 / 1 | PASS | PASS | PASS | PASS |
| jiyi_究極亡靈踢 | 8 / 0 | 0 / 0 / 1 / 1 | PASS | PASS | PASS | PASS |
| jiyi_聖堂防身術 | 81 / 0 | 0 / 0 / 11 / 2 | PASS | PASS | PASS | PASS |
| jiyi_花神七式 | 33 / 0 | 0 / 0 / 7 / 4 | PASS | PASS | PASS | PASS |
| jiyi_蛇咬之拳 | 34 / 0 | 4 / 0 / 0 / 2 | PASS | PASS | PASS | PASS |
| jiyi_蠻子也學得會的初級法術 | 10 / 0 | 0 / 0 / 3 / 1 | PASS | PASS | PASS | PASS |
| jiyi_釘拳 | 3 / 0 | 0 / 0 / 1 / 1 | PASS | PASS | PASS | PASS |
| jiyi_雷電神腿 | 51 / 0 | 0 / 0 / 9 / 2 | PASS | PASS | PASS | PASS |

- 本批無 `traits`／`features`，故 orphan 雙向檢查為 0/0；無 levels traits 可錯配。
- 各檔 `source`、`id`、`type="技藝"`、`schema="uhtrpg-resource/1"`、頂層必填欄位齊；`notes` 全 `[]`；全 JSON 無 `ref` key。
- `essence` 僅 `真釋迦擲象功`＝「特異本質」、`蠻子也學得會的初級法術`＝「魔幻本質」，與原文一致；其餘 null。`prerequisite`「無」殘留 0。

## 高風險人工抽看（原文 blocks 全讀）

1. **真釋迦擲象功（6 blocks → 9 skills）**：b1 名＋本質、b2 分類、b3 intro＋釋迦穩固體式＋釋迦佛掌、b4 大摔碑式／金剛粉碎／飛星傳恨／羅摩擒龍／須彌周流（前半）、b5 須彌周流（後半）、b6 如露如電／達摩拔山。九招名稱、價格、前提、描述分段逐項對回原文；如露如電、達摩拔山、飛星傳恨的價格／前提倒掛為原文所有，未改。**PASS**。
2. **海虎爆破拳（22 blocks）**：b3「氣灌雙拳」D+1000、b7 C+2000、b11 B+4000、b16 A 級 +6000；C/B 原文沒有技名，JSON 只以 `C`／`B` 作 label，無杜撰；A 段「海虎爆破拳」小標與 b18–22 全文在 text。**PASS**。
3. **雷電神腿（51 blocks → 9 skills）**：b26「２１ＸＰ進化―雷電分飛（招式）：…」→ name「雷電分飛（招式）」、price「２１ＸＰ進化」、level null、cost b27、text 進化敘述、effect b28–30；b7「技能樹：」成為 section title，b8 技能樹說明為 prose，未吞下一招。全形價照錄。**PASS**。
4. **究極亡靈踢（8 blocks）**：b3 B+3000、b4–5 text、b6 基本需求→prerequisite（頂層＋skill）、b7 消耗→cost、b8「效果：：」去一個「效果：」後 effect 保留前導「：」。無漏字。**PASS**。
5. **氣掌握（17 blocks）**：b2 summary；b3–10 D、b11–13 C、b14–15 B、b16–17 A 四列，價格與全文對應，level C/D/B/A 正確，無技能欄誤吃。**PASS**。
6. **波動拳（25 blocks → 5 skills）**：b2 D+500、b3 前提、b4–6 波動拳、b7–10 真・波動拳（3XP）、b11–15 豪波動 C+1000、b16–20 龜派氣功波動拳（6XP）、b21–25 真空波動拳 B+1500；各 skill 邊界與 prerequisite 正確（真空波動拳前提原文為「豪波動」）。**PASS**。
7. **獸王拳（34 blocks）**：b1 分類、b2 summary、b3–5 修習說明→prose、b6–8 D（800）、b9–16 C（1600）、b17–24 B（3200）、b25–34 A（6400）；A 級內「白金之拳／世界之拳」全文留在 A text。**PASS**。
8. **無限拳（27 blocks → 5 skills）**：b2 前提、b3–6 基礎、b7–10 C 級無限拳 C+1500、b11–17 B 級 B+4000、b18–22 A 級 A+8000、b23–27 真・無限拳 S+12000；名稱與價格、level 對應。**PASS**。

其餘 6 檔（無名肉搏技、聖堂防身術、花神七式、蛇咬之拳、蠻子也學得會的初級法術、釘拳）亦逐段回查：skills/levels 邊界、summary、prose、price/prereq、誤吃下一標題皆無確認錯誤（尤其聖堂 11 招 81 blocks、花神 7 招 33 blocks、雷電 8 招 51 blocks 的標題均在正確欄位）。

## 未修疑點／表示取捨（不改，原文有據）

1. **真釋迦擲象功 價格／前提倒掛**：飛星傳恨 `C+1000` 前提「B 級擲象祕傳」；如露如電 `B+1000` 前提「A 級師子縛手」；達摩拔山 `B+1000` 前提「A 級擲象祕傳」。原文如此，JSON 照錄，不自行調價或改前提。
2. **海虎爆破拳 C/B 原文無名**：C/B 列 label 用裸 `C`／`B`（並非新增技名）；D 列 label「氣灌雙拳」、A 段名「海虎爆破拳」在 text 內。屬 label 體例，未改。
3. **無名肉搏技**：b1「以一個自由動作啓動」是系列共用敘述，保留於 prose；兩 skill 的 `action` 因無逐招「動作：」欄位而 null。`oncePrice` 取 b1「每個價值 DD+1000」（同價亦入兩 skill.price），沿用既有慣例。
4. **獸王拳**：A 級「白金之拳」「世界之拳」在原文明列於 A 級正文，故仍在 A text，未另切成 skills；四級以 levels 表示（純等級價表）。
5. **花神七式**：七招單招價皆原文 b1「D+1000」，故每招 price D+1000／level D；總價 CC+3000 入 oncePrice；前提在頂層（性別價差原文）；只有花須蝶芒「特殊：…」移入 note，其餘各招段保留於 text。
6. **聖堂防身術**：每招「加成：…」保留在 note（含原文「加成：無」兩處）；無逐招「動作／消耗：」標籤，故 action/cost null；招式效果在 effect，連續技／進化留 effect；價格「D+1000 分」等照錄。
7. **雷電神腿**：`雷電分飛（招式）` price「２１ＸＰ進化」、level null；全形價格（Ｃ＋３０００ 等）與「（招式）」後綴照錄；基礎身法與技能樹分兩個 skills section，原 b7「技能樹：」為 section title。
8. **究極亡靈踢**：原文 b8「效果：：」雙冒號，去「效果：」後 effect 以「：」開頭，係原文保留；「基本需求」入頂層與 skill prerequisite 為語義所需，未改。
9. **oncePrice 取頁首／基礎價**：波動拳 D+500、無限拳 D+500、無名 DD+1000、花神 CC+3000、雷電 Ｃ＋３０００、釘拳 D+500、究極 B+3000（單技）；無分級頁 oncePrice=null。與先前 RJ7 明示慣例一致。
10. **分欄／標題取捨**：波動拳、無限拳、真釋迦、花神原文無「效果：」標籤，招式全文入 `text`、effect null；聖堂與雷電有「招式效果：」故拆入 `effect`。結構性 section title（主體等級、修習說明、精神集中、單招價格、狀態持續時間、技能樹說明、通用「技能／分類」等）不在原文逐字出現，屬規格允許標題；頂層 name 依名單（無名肉搏技、真釋迦擲象功原文標題另有空格／分隔點）；真釋迦 summary 為同 block 多段合併單空格，屬已披露 CRLF 合併例外。

## 覆核結論

- 14/14 保真 PASS、14/14 覆蓋 PASS、14/14 結構 PASS、14/14 衛生 PASS；check 14/14 PASS、render 14/14 rendered。
- **確認錯誤 0**；本魚未改動任何 JSON（無最小修正可做），僅重跑驗證與重新產生 14 個 samples；未修改其他批次、scripts、索引或站點檔案。
- 臨時腳本與中間輸出（`_rj12_verify.py`、`_rj12_dump.py`、`_rj12_assign.py`、`_rj12_blocks.txt`、`_rj12_verify.json`、`_rj12_assign.out.txt`）已清理；本報告保留。
