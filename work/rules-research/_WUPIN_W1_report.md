# W1 物品批次報告（8 檔）

根目錄：`D:\Codex\UHTRPG rulebook`。原文權威：`R.parse_blocks` + `R.parse_strays`；md-v2 只作特性名詞表／內部欄位表／基礎附魔規則表互證。

## 結果

| 檔 | items | prose | matrix | abilities | blocks | strays | 原文 block 去處 | check | regex | 回查 | 前查行 |
|---|---:|---:|---:|---:|---:|---:|---|---|---:|---|---|
| wupin_劇情物品_劇情物品 | 81 | 0 | 0 | 52 | 317 | 0 | 317/317（未覆蓋 0，stray 未覆蓋 0） | PASS | 0 | rev_fail 0 | 238 行/fail 0 |
| wupin_物品附魔與改造_基礎附魔 | 3 | 6 | 2 | 0 | 126 | 0 | 126/126（未覆蓋 0，stray 未覆蓋 0） | PASS | 0 | rev_fail 0 | 8 行/fail 0 |
| wupin_物品附魔與改造_材質改造 | 5 | 1 | 0 | 28 | 60 | 0 | 60/60（未覆蓋 0，stray 未覆蓋 0） | PASS | 0 | rev_fail 0 | 54 行/fail 0 |
| wupin_物品附魔與改造_特殊附魔 | 11 | 0 | 0 | 53 | 148 | 0 | 148/148（未覆蓋 0，stray 未覆蓋 0） | PASS | 0 | rev_fail 0 | 138 行/fail 0 |
| wupin_特異本質_A級以上武器 | 5 | 0 | 0 | 20 | 63 | 0 | 63/63（未覆蓋 0，stray 未覆蓋 0） | PASS | 0 | rev_fail 0 | 69 行/fail 0 |
| wupin_特異本質_A級以上輔助物品 | 2 | 0 | 0 | 4 | 17 | 0 | 17/17（未覆蓋 0，stray 未覆蓋 0） | PASS | 0 | rev_fail 0 | 20 行/fail 0 |
| wupin_特異本質_B級武器 | 18 | 0 | 0 | 71 | 235 | 0 | 235/235（未覆蓋 0，stray 未覆蓋 0） | PASS | 0 | rev_fail 0 | 225 行/fail 0 |
| wupin_特異本質_B級輔助物品 | 14 | 0 | 0 | 56 | 133 | 0 | 133/133（未覆蓋 0，stray 未覆蓋 0） | PASS | 0 | rev_fail 0 | 119 行/fail 0 |

合計 **8 檔 / 139 items**。RESULT: ok。

查驗方式：`check_resource_json.py` PASS、`render_resource.py` rendered；所有玩家文字 regex 0；JSON 內無 `ref`、`notes: []`；stats key 無 描述/價格/分類/尺寸/簡介/介紹/前提/本質/體積。

## 原文覆蓋表（block / stray 去向）

- `wupin_劇情物品_劇情物品`：p blocks 317、strays 0。去向：items 範圍（含標題塊）＋ prose／matrix／頁標題（已用）＝ 317；未覆蓋 block 0、stray 0。頁標題 p1「劇情物品：」略去（標題）。
- `wupin_物品附魔與改造_基礎附魔`：p blocks 126、strays 0。去向：items 範圍（含標題塊）＋ prose／matrix／頁標題（已用）＝ 126；未覆蓋 block 0、stray 0。基礎附魔另有段標 p1/p15/p29/p84 作 title marker；表 p34-83、p88-123 作 matrix。
- `wupin_物品附魔與改造_材質改造`：p blocks 60、strays 0。去向：items 範圍（含標題塊）＋ prose／matrix／頁標題（已用）＝ 60；未覆蓋 block 0、stray 0。材質改造 p1-2 作 prose「說明」。
- `wupin_物品附魔與改造_特殊附魔`：p blocks 148、strays 0。去向：items 範圍（含標題塊）＋ prose／matrix／頁標題（已用）＝ 148；未覆蓋 block 0、stray 0。
- `wupin_特異本質_A級以上武器`：p blocks 63、strays 0。去向：items 範圍（含標題塊）＋ prose／matrix／頁標題（已用）＝ 63；未覆蓋 block 0、stray 0。
- `wupin_特異本質_A級以上輔助物品`：p blocks 17、strays 0。去向：items 範圍（含標題塊）＋ prose／matrix／頁標題（已用）＝ 17；未覆蓋 block 0、stray 0。
- `wupin_特異本質_B級武器`：p blocks 235、strays 0。去向：items 範圍（含標題塊）＋ prose／matrix／頁標題（已用）＝ 235；未覆蓋 block 0、stray 0。
- `wupin_特異本質_B級輔助物品`：p blocks 133、strays 0。去向：items 範圍（含標題塊）＋ prose／matrix／頁標題（已用）＝ 133；未覆蓋 block 0、stray 0。

子串回查：所有 item 名稱／本質／價格／分類／體積／前提／text／stats.v／abilities 名與文／prose text／matrix 格，去空白後均為原文子串；item 內非標題原文行逐行前查（允許去欄位前綴）亦 0 fail。

## md-v2 差異

- `wupin_劇情物品_劇情物品`：md-v2 ## item 候選 3；本批 items 81。md-only=[]；原文-only=['幸運石', '聖櫃（金約櫃）', '聖盃', '墮落天使聖印', '天網', '斯巴達祝福項鍊', '斯巴達祝福之刃', '至尊魔戒', '納西爾聖劍', '真知水晶', …]（共 78）。
- `wupin_物品附魔與改造_基礎附魔`：md-v2 ## item 候選 4；本批 items 3。md-only=['附魔規則', '基礎附魔', '附魔等級', '對於消耗品彈藥']；原文-only=['精製品', '大師級', '傳奇']。
- `wupin_特異本質_B級武器`：md-v2 ## item 候選 17；本批 items 18。md-only=['全技能3，全專業']；原文-only=['SCP ― 668 13 英寸廚刀“殺人狂之刃”', '萬用導彈發射筒']。
- `wupin_特異本質_B級輔助物品`：md-v2 ## item 候選 8；本批 items 14。md-only=[]；原文-only=['預測天線', '晶晶', '歡歡', '迎迎', '妮妮', '五環']。

## 取捨與疑點

1. 劇情物品：md-v2 只標 3 個 `##`（星系座標圖／綠燈戒指／綠燈戰甲），但原文明顯是 79 個「名稱：（出自…）」條目＋綠燈戒指／綠燈戰甲，共 81 items；本批依原文條目切分。`（出自…）` 非核心欄位，放 `stats[{k:"出自",v:…}]`，不改字。
2. B級武器：md-v2 漏 2 items（SCP ― 668 …、萬用導彈發射筒），且把 「全技能3，全專業」（叢雨的屬性區塊）誤標 `##`；本批 items 18，該區塊依 md-v2 的 `###` 先攻／意志／器魂等結構，收作叢雨丸內的能力。
3. B級輔助物品：md-v2 漏 預測天線、晶晶、歡歡、迎迎、妮妮、五環（原文皆獨立條目）；本批 items 14。預測天線原文「本質；特異本質」用分號，依本質欄位解析（疑點）。
4. 基礎附魔：兩張表是規則表（附魔等級、消耗品彈藥箭矢強化），不是商品列表，依 brief 可放 matrix 的原則存 matrix，不機械拆成 item；條目型附魔 精製品／大師級／傳奇 為 3 items。逐格與原文 p34-83、p88-123 互證一致。
5. 特殊附魔：魔力彈系統內的「加長彈匣 50」「捆綁式彈匣 10」在原文本是 `####` 子插件（價格在主項目之後），仍留在魔力彈系統 item 的能力文字內（照原文含「價格：50」），未自行提成頂層 item；items 11＝原文 11 個大條目。
6. level 只由 price 前綴取：黑暗劍「特殊」、見下、長句（黃昏之十二樂章）、能量附魔（無價格欄，僅花費欄）等 level=null；D+500 分、B+20（…）、C + 10 00 空格原樣保留。
7. 材質改造原文「制定物品」（天空聖寶石）照原文 key；玄鐵／祕銀的原文誤字（如玄鐵「使用精金」）一律照錄不改。
8. 聖櫃（金約櫃）等劇情物品依 md-v2 的 `###`（人類／光明生物／各層…) 收入 abilities；其中「若通過」「1 層」～「7 層」亦 abilities。八岐大蛇本體的血之暴走／八尺瓊勾玉／草薙劍／八咫鏡／套裝效果、綠燈戒指與戰甲的各特性亦同。
9. 原文 `=====` 分隔線殘留（如套裝效果、紅寶書、無神論）如實在文字內保留。
10. page essence：特異本質三頁填 特異本質；劇情物品／附魔改造三頁 null；item.essence 只取原文「本質：」，多數劇情物品／福娃散件無 → null。
11. 鐵鷂子原文「使用前置：…」為欄位（md-v2 誤標 `### 使用前置`），收作 stats k=使用前置，後續「價格：D+500」「分類：特殊附魔」正常入 item 欄位。
12. 米德式戰鬥魔導器原文 p73 即「描述：描述：米德其路達世界…」雙前綴，只去一層，text 仍以「描述：」開頭（照原文，疑點）。
13. 能力名詞表以 md-v2 標題為底，另補原文明顯特性：全技能3，全專業／絕不離開／無色飛環／草薙劍（天叢雲劍）／八咫鏡／特殊褲子／敏捷如風／非凡跳躍／御風而行／智力提升／福娃之力。

## warnings

- wupin_特異本質_B級輔助物品: 預測天線：原文「本質；特異本質」分號筆誤，依本質欄位解析

## Validation

```
python build/check_resource_json.py data/wupin/<8 ids>.json  → PASS ×8
python build/render_resource.py data/wupin/<8 ids>.json → rendered ×8
regex 0 / ref 0 / notes [] / stats forbidden 0 / rev_fail 0 / fwd_fail 0
```
