# 物品 R2 覆核報告 — RW2（W3 + W4，27 檔）

範圍：`data/wupin/` W3（14）＋W4（13），名單依 `_WUPIN_REMAIN_BATCHES.md`。
原文權威：`R.parse_blocks("資源/物品/"+rel)`＋`R.parse_strays`；md-v2 僅作 `##`/`###` 對照。
結果：**27/27 PASS**；**378 items／670 abilities／prose 12**；原文 **3472 blocks＋4 strays**。
確認錯誤 **1 件（3 個 item 欄位）已修**；未修確認錯誤 **0**；其餘為原文結構／標籤疑義，列於下。

## 方法（獨立腳本，未用 W3/W4 builder）

- 逐檔重跑原文 blocks/strays、md-v2 headings、JSON 全量對照。
- 每個 item 以「依序在原文字行定位 item 名」切出原文區塊；核心欄位（本質/價格/分類/體積/前提）須在該區塊有原文欄位；stats 的 k+v 依原文順序回查；stats 不得有 核心欄位；abilities.name/text、text、note 逐段回查該區塊；原文每行須落在 item/能力/prose/summary 內（未覆蓋逐行列）。
- 全檔反向保真：JSON 每個玩家字串（去空白）須為原文子串；全檔正向覆蓋：原文每行去欄位前綴後須有去處。
- `基礎冷兵器模板`：直接解析原 HTML 的 2 個 `<table>`（28＋2 列），逐格比對 name/category/size/其餘 stats/text。
- 檢查：schema/id/type/source、item 欄位齊全、extra keys、notes []、無 ref key、玩家 regex、`====` 裝飾、level 與價格前綴/原文、price 無推導。
- `python build/check_resource_json.py` 27 檔 → 27 PASS；`python build/render_resource.py` 27 檔 → 27 rendered（samples 27 更新）。

## 每檔結果

| # | id | items | abilities | blocks/strays | check | render | 自有audit |
|---|---|---:|---:|---:|---|---|---|
| 1 | wupin_特異本質_消耗品 | 68 | 117 | 568/0 | PASS | rendered | PASS |
| 2 | wupin_特異本質_無支線武器 | 3 | 5 | 30/0 | PASS | rendered | PASS（修後） |
| 3 | wupin_特異本質_無支線輔助物品 | 43 | 84 | 361/1 | PASS | rendered | PASS（1 結構例外） |
| 4 | wupin_特異本質_物品改造 | 3 | 10 | 23/0 | PASS | rendered | PASS |
| 5 | wupin_科技本質_B級以上系列武器_B級以上其他武器 | 3 | 12 | 39/0 | PASS | rendered | PASS |
| 6 | wupin_科技本質_B級以上系列武器_B級以上手槍系列 | 4 | 10 | 47/0 | PASS | rendered | PASS |
| 7 | wupin_科技本質_B級以上系列武器_B級以上步槍系列 | 2 | 8 | 27/0 | PASS | rendered | PASS |
| 8 | wupin_科技本質_B級以上系列武器_B級以上炮系列 | 3 | 9 | 39/0 | PASS | rendered | PASS |
| 9 | wupin_科技本質_C級系列武器_C級其他武器 | 13 | 41 | 148/0 | PASS | rendered | PASS |
| 10 | wupin_科技本質_C級系列武器_C級手槍系列 | 4 | 9 | 46/0 | PASS | rendered | PASS |
| 11 | wupin_科技本質_C級系列武器_C級機槍系列 | 2 | 4 | 22/0 | PASS | rendered | PASS |
| 12 | wupin_科技本質_C級系列武器_C級步槍系列 | 2 | 6 | 23/0 | PASS | rendered | PASS |
| 13 | wupin_科技本質_C級系列武器_C級炮系列 | 3 | 7 | 39/0 | PASS | rendered | PASS |
| 14 | wupin_科技本質_D級系列武器_D級其他武器 | 24 | 72 | 265/2 | PASS | rendered | PASS（1 結構例外） |
| 15 | wupin_科技本質_D級系列武器_D級手槍系列 | 6 | 16 | 75/0 | PASS | rendered | PASS |
| 16 | wupin_科技本質_D級系列武器_D級機槍系列 | 2 | 4 | 25/0 | PASS | rendered | PASS |
| 17 | wupin_科技本質_D級系列武器_D級炮系列 | 6 | 13 | 71/0 | PASS | rendered | PASS |
| 18 | wupin_科技本質_基礎冷兵器模板 | 30 | 0 | 235/1 | PASS | rendered | PASS（表格逐格） |
| 19 | wupin_科技本質_基礎特殊武器 | 9 | 16 | 87/0 | PASS | rendered | PASS |
| 20 | wupin_科技本質_消耗品_其他消耗品 | 11 | 20 | 82/0 | PASS | rendered | PASS |
| 21 | wupin_科技本質_消耗品_彈藥 | 33 | 0 | 234/0 | PASS | rendered | PASS |
| 22 | wupin_科技本質_消耗品_爆炸物 | 34 | 88 | 312/0 | PASS | rendered | PASS |
| 23 | wupin_科技本質_消耗品_藥品 | 14 | 28 | 115/0 | PASS | rendered | PASS（1 結構例外） |
| 24 | wupin_科技本質_無支線系列武器_無支線其他武器 | 36 | 63 | 362/0 | PASS | rendered | PASS（1 結構例外） |
| 25 | wupin_科技本質_無支線系列武器_無支線手槍系列 | 9 | 11 | 87/0 | PASS | rendered | PASS |
| 26 | wupin_科技本質_無支線系列武器_無支線散彈槍系列 | 5 | 8 | 49/0 | PASS | rendered | PASS |
| 27 | wupin_科技本質_無支線系列武器_無支線機槍系列 | 6 | 9 | 61/0 | PASS | rendered | PASS |

- regex 0、ref key 0、notes 全為 `[]`、stats 核心鍵 0、price 推導 0。
- 原文覆蓋：每一 block/stray 均有去處；僅下列 4 個「行」為欄位標籤/折行殘留（非內容遺失），已在疑義列出。

## 已修確認錯誤（1）

**`wupin_特異本質_無支線武器`：3 個 item 的 `level` 由 `null` 改為 `"無支線"`。**
- 證據：原文頁名／md-v2 為 `# 無支線武器`；本頁 3 條（暴雨梨花針、針刺步槍、刺針彈）均為裸價（200／1000／10 發 / 分）；brief 明定「原文有『無支線』→無支線」。同類 W4 `無支線其他武器`、`無支線手槍系列`、`無支線散彈槍系列`、`無支線機槍系列` 及 W5 無支線步槍／炮系列全體 item 皆為 `無支線`，W3 此頁漏設。
- 修正：3 處 `level` 改值，未改 price/text/其他欄位；已重跑 audit、check（PASS）、render（rendered）。

## 未修疑義／原文結構取捨

1. **`微型智能 AI 芯片組件` 的 price**：原文接連兩行 `分類： C+1000`、`分類： 插件`（無 `價格：`）。JSON 取前者為 `price="C+1000"`、`level="C"`，後者為 `category="插件"`。屬明顯標籤誤植的修復，值本身照原文；保留，列疑義。
2. **`D型毒品` 的 price**：原文 `價格C+1000`（無冒號，p102）。JSON `price="C+1000"`、`level="C"`，玩家文字已不重複該行；屬欄位分隔符補回，保留。
3. **`主神牌皮箱` 的 prerequisite=null**：來源 p329 `前提：運載程序需要有一臺電腦…` 屬其前面的 prose「程序與軟劍奇物組」，不是皮箱欄位；全文已完整保留於 prose（回查 True）。audit 的 chunk 檢查將它列入皮箱範圍，為誤報。
4. **`狼蛛自動炮臺`／`自動 AI`**：原文該欄為 `自動 AI \r\n ：狼蛛…`，折行後以 `：` 開頭。JSON ability.text 自「狼蛛自動炮臺…」起，無內容遺失（僅折行冒號）。audit 正向覆蓋列 1 行殘留。
5. **`聖銀彈` price=null**：原文無 `價格：` 欄，僅在句中寫「…價格爲 50 分 1 發。」；依不推導原則 null，整句保留於 text。同頁其餘改造彈的 price 欄皆為句子，照原文收。
6. **`交換命運` 的 ability 名 `( 如`**：來源為 `( 如 : 玩家 A 身上有…` 的括號舉例段，md-v2 誤升為 `#### ( 如`；本批依 md 作 ability name，內容完整。標籤不雅但屬原文分段，未改。
7. **`PK74-AR 火箭彈` level=D**：price 為裸 `200`（無 D 前綴），但所在頁為「D 級炮類武器系列」且該 item 為武器；W4 其餘 D 級武器亦取 D，而同批 D 級其他武器的裸價「插件/組件」取 null。頁級等級是否套用非武器仍有解釋空間，保留 D 未改。
8. **W3 無支線輔助物品裸價 level=null**：頁名雖有「無支線」，但屬輔助物品（非武器）；與 W5 科技無支線輔助物品同樣裸價→null 一致，保留。
9. **`主神的萬用材料包 1`**（W3 無支線輔助物品）：原文只有名稱＋說明，無本質/價格/分類；未自創 item，留在「快速打印」能力文內（writer 已記，原文全覆蓋）。
10. **表格頁價格**：`基礎冷兵器模板` 逐列無價格欄，頁首 prose 寫「購買價格都是 10 分」→ 30 item 皆 `price="10 分"`、`essence="科技本質"`；逐格驗證 28＋2 列無誤差。
11. **md-v2 漏標/誤標已驗證**：`消耗品`＋2（神仙醉、高能有機物，皆有本質/價格/分類）；`無支線輔助物品`＋2（男式長靴 / 女士皮靴、萬用通行證）；`D級其他武器`＋7（機械權杖等，皆有完整欄位）；`基礎冷兵器模板` 30 列表格；`D級炮系列` 6 件（H3）、`基礎特殊武器` 9 件（H3）；`彈藥` 33、`爆炸物` 34（H4 有自有本質/價格者升 item）。所有補項與原文字行對應，item 數 378 經驗證。
12. **abilities 與 md `###` 差額**：皆為 md 把欄位/物品名誤升 `###`（例：手槍/長劍武器基本/特殊屬性、武器特殊熟悉、特殊屬性、炮臺屬性、酒蟲級別 4 段依原文保持 abilities）。未改原文 key。
13. **B 級以上手槍系列「雙刃」**：md 的 `### 手槍武器基本屬性`等 4 段實為 stats 欄位（原文 `手槍武器基本屬性：…`），已入 stats，未當能力；text/abilities 完整。
14. **彈藥 `地獄火`、`微聚變高斯子彈` level=D**：price 為句子但句中明示 `D+100`／`D+500`，取 D；非前綴、但屬原文明示等級，保留。

## 高風險抽看

- `特異本質_消耗品`（68 items／117 abilities）：全量 audit 0；神仙醉、高能有機物補項欄位齊全；酒蟲 4 個「級別」、換隊文書、攻擊料理系列順序正確。
- `無支線輔助物品`（43／84）、`無支線武器`（3／5）：條目、stray「死氣增強」、折行標題皆已對原文；僅上述 level 修正。
- `基礎冷兵器模板`：30 列逐格比對 0 誤差。
- `彈藥`（33）、`爆炸物`（34）、`藥品`（14）、`其他消耗品`（11）：item 數／欄位／abilities 全量 0 錯；分組標題保留為 prose/items title。
- 科技 D 級手槍（6）／機槍（2）／炮（6）／步槍（2）與 B 級以上系列 4 檔、C 級系列 5 檔：全量 audit 通過，price/level 與原文一致（PK74-AR 及句子價 token 見疑義 7、14）。

## 驗證（修後）

```
python build/check_resource_json.py <27 files>  → files 27 bad 0
python build/render_resource.py <27 files>      → rendered ×27（samples 已更新）
自製 audit：27 檔 / 378 items / 670 abilities / blocks 3472 + strays 4
regex 0 / ref 0 / notes [] / stats core 0 / price derivation 0
```

## 範圍

僅改 `data/wupin/wupin_特異本質_無支線武器.json`（3 個 level）與對應 sample；重 render 全部 27 個範圍內 samples；新增本報告。未改 scripts、其他批次、索引／站點；臨時腳本已清除。
