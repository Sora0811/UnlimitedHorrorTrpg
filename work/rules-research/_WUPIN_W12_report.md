# W12 物品批次報告（14 檔）

根目錄：`D:\Codex\UHTRPG rulebook`。原文權威：`R.parse_blocks` + `R.parse_strays`；md-v2 只作能力名詞表與互證。

## 結果

| 檔 | items | prose | abilities | blocks | strays | 未覆蓋 block/stray | check | regex | 回查 |
|---|---:|---:|---:|---:|---:|---|---|---:|---|
| wupin_魔幻本質_智能神器_物品類智能神器 | 2 | 0 | 13 | 37 | 1 | 0 / 0 | PASS | 0 | rev_fail 0 |
| wupin_魔幻本質_智能神器_防具類智能神器 | 1 | 0 | 8 | 31 | 0 | 0 / 0 | PASS | 0 | rev_fail 0 |
| wupin_魔幻本質_概念武裝_事象兵器_、剣·ユキアネサ（雪女） | 9 | 1 | 7 | 31 | 0 | 0 / 0 | PASS | 0 | rev_fail 0 |
| wupin_魔幻本質_概念武裝_事象兵器_斬魔·鳴神 | 14 | 1 | 5 | 25 | 0 | 0 / 0 | PASS | 0 | rev_fail 0 |
| wupin_魔幻本質_概念武裝_事象兵器_蛇雙·Ouroboros（銜尾蛇） | 13 | 1 | 6 | 34 | 0 | 0 / 0 | PASS | 0 | rev_fail 0 |
| wupin_魔幻本質_概念武裝_事象兵器_魔銃_ベルヴェルク（貝伯克） | 11 | 1 | 13 | 41 | 0 | 0 / 0 | PASS | 0 | rev_fail 0 |
| wupin_魔幻本質_概念武裝_其他概念武裝 | 39 | 0 | 135 | 314 | 0 | 0 / 0 | PASS | 0 | rev_fail 0 |
| wupin_魔幻本質_概念武裝_武器概念武裝 | 4 | 0 | 24 | 58 | 0 | 0 / 0 | PASS | 0 | rev_fail 0 |
| wupin_魔幻本質_概念武裝_防具概念武裝 | 12 | 1 | 79 | 224 | 0 | 0 / 0 | PASS | 0 | rev_fail 0 |
| wupin_魔幻本質_法寶與煉器 | 33 | 3 | 118 | 405 | 0 | 0 / 0 | PASS | 0 | rev_fail 0 |
| wupin_魔幻本質_消耗品_丹藥 | 18 | 1 | 42 | 143 | 0 | 0 / 0 | PASS | 0 | rev_fail 0 |
| wupin_魔幻本質_消耗品_其他消耗品 | 25 | 2 | 55 | 234 | 0 | 0 / 0 | PASS | 0 | rev_fail 0 |
| wupin_魔幻本質_消耗品_毒藥 | 13 | 1 | 13 | 114 | 0 | 0 / 0 | PASS | 0 | rev_fail 0 |
| wupin_魔幻本質_消耗品_爆炸物 | 4 | 0 | 8 | 34 | 0 | 0 / 0 | PASS | 0 | rev_fail 0 |

合計 **14 檔 / 198 items**。RESULT: ok。

查驗：`check_resource_json.py` PASS、`render_resource.py` rendered；玩家文字 regex 0；無 ref、notes []；stats 無 描述/價格/分類/尺寸/簡介/介紹/前提/本質/體積。

## 原文覆蓋表

- `wupin_魔幻本質_智能神器_物品類智能神器`：blocks 37、strays 1、used 37；未覆蓋 0 / 0。智能神器：原文物品標題（名稱＋價格＋器魂屬性）切 item；本體屬性/器魂屬性/部位/意志/心智/親和等進 stats。
- `wupin_魔幻本質_智能神器_防具類智能神器`：blocks 31、strays 0、used 31；未覆蓋 0 / 0。智能神器：原文物品標題（名稱＋價格＋器魂屬性）切 item；本體屬性/器魂屬性/部位/意志/心智/親和等進 stats。
- `wupin_魔幻本質_概念武裝_事象兵器_、剣·ユキアネサ（雪女）`：blocks 31、strays 0、used 31；未覆蓋 0 / 0。事象兵器：本體武器、術式強化（OverDrive）、技能樹中每個標價技能各 1 item；技能樹/特性依原文 ### 進 abilities，未標價的技能說明留在所屬能力。
- `wupin_魔幻本質_概念武裝_事象兵器_斬魔·鳴神`：blocks 25、strays 0、used 25；未覆蓋 0 / 0。事象兵器：本體武器、術式強化（OverDrive）、技能樹中每個標價技能各 1 item；技能樹/特性依原文 ### 進 abilities，未標價的技能說明留在所屬能力。
- `wupin_魔幻本質_概念武裝_事象兵器_蛇雙·Ouroboros（銜尾蛇）`：blocks 34、strays 0、used 34；未覆蓋 0 / 0。事象兵器：本體武器、術式強化（OverDrive）、技能樹中每個標價技能各 1 item；技能樹/特性依原文 ### 進 abilities，未標價的技能說明留在所屬能力。
- `wupin_魔幻本質_概念武裝_事象兵器_魔銃_ベルヴェルク（貝伯克）`：blocks 41、strays 0、used 41；未覆蓋 0 / 0。事象兵器：本體武器、術式強化（OverDrive）、技能樹中每個標價技能各 1 item；技能樹/特性依原文 ### 進 abilities，未標價的技能說明留在所屬能力。
- `wupin_魔幻本質_概念武裝_其他概念武裝`：blocks 314、strays 0、used 314；未覆蓋 0 / 0。一般頁：原文「名稱 → 本質/價格/分類」條目切 item；同 block 的多欄位依原文 key 拆回 stats/abilities。
- `wupin_魔幻本質_概念武裝_武器概念武裝`：blocks 58、strays 0、used 58；未覆蓋 0 / 0。一般頁：原文「名稱 → 本質/價格/分類」條目切 item；同 block 的多欄位依原文 key 拆回 stats/abilities。
- `wupin_魔幻本質_概念武裝_防具概念武裝`：blocks 224、strays 0、used 224；未覆蓋 0 / 0。一般頁：原文「名稱 → 本質/價格/分類」條目切 item；同 block 的多欄位依原文 key 拆回 stats/abilities。
- `wupin_魔幻本質_法寶與煉器`：blocks 405、strays 0、used 405；未覆蓋 0 / 0。一般頁：原文「名稱 → 本質/價格/分類」條目切 item；同 block 的多欄位依原文 key 拆回 stats/abilities。 prose range：286-286, 388-405。
- `wupin_魔幻本質_消耗品_丹藥`：blocks 143、strays 0、used 143；未覆蓋 0 / 0。一般頁：原文「名稱 → 本質/價格/分類」條目切 item；同 block 的多欄位依原文 key 拆回 stats/abilities。
- `wupin_魔幻本質_消耗品_其他消耗品`：blocks 234、strays 0、used 234；未覆蓋 0 / 0。一般頁：原文「名稱 → 本質/價格/分類」條目切 item；同 block 的多欄位依原文 key 拆回 stats/abilities。 prose range：161-186。
- `wupin_魔幻本質_消耗品_毒藥`：blocks 114、strays 0、used 114；未覆蓋 0 / 0。一般頁：原文「名稱 → 本質/價格/分類」條目切 item；同 block 的多欄位依原文 key 拆回 stats/abilities。
- `wupin_魔幻本質_消耗品_爆炸物`：blocks 34、strays 0、used 34；未覆蓋 0 / 0。一般頁：原文「名稱 → 本質/價格/分類」條目切 item；同 block 的多欄位依原文 key 拆回 stats/abilities。

子串回查：所有 item 名稱/本質/價格/分類/體積/前提/text/stats.v/abilities 名與文、prose text 去空白後均為原文子串。

## md-v2 差異

- `wupin_魔幻本質_智能神器_物品類智能神器`：md-v2 H2 是「本體屬性／器魂（即戒指中的巨靈）屬性／器魂性質／顯化形態」等欄位標題（非 item）；本批 items 2＝原文物品標題。
- `wupin_魔幻本質_智能神器_防具類智能神器`：md-v2 H2 是「本體屬性／器魂屬性／器魂性質／顯化形態」等欄位標題（非 item）；本批 items 1＝原文物品標題。
- `wupin_魔幻本質_概念武裝_事象兵器_、剣·ユキアネサ（雪女）`：md-v2 H2 7 個（本體＋技能）→ 本批 items 9。本批把術式強化與技能樹內每個標價技能補成 item；md-only=0；原文-only=['術式強化（ OverDrive ） - 【虛空刃 · 雪風】', '氷翼月鳴']。
- `wupin_魔幻本質_概念武裝_事象兵器_斬魔·鳴神`：md-v2 H2 12 個（本體＋技能）→ 本批 items 14。本批把術式強化與技能樹內每個標價技能補成 item；md-only=0；原文-only=['術式強化（ OverDrive ） - 【斬時】', '虛空陣奧義 夢幻']。
- `wupin_魔幻本質_概念武裝_事象兵器_蛇雙·Ouroboros（銜尾蛇）`：md-v2 H2 8 個（本體＋技能）→ 本批 items 13。本批把術式強化與技能樹內每個標價技能補成 item；md-only=0；原文-only=['蛇骸', '術式強化（ OverDrive ） - 【 Jormungandr （世界蛇）】', '蛇境滅閃牙', '皇蛇懺牢牙', '神帰來 · 大蛇斬頭烈封餓']。
- `wupin_魔幻本質_概念武裝_事象兵器_魔銃_ベルヴェルク（貝伯克）`：md-v2 H2 1 個（本體＋技能）→ 本批 items 11。本批把術式強化與技能樹內每個標價技能補成 item；md-only=0；原文-only=['術式強化（ OverDrive ） - 【零銃 ?Sleipnir （斯雷普尼爾）】', '壹式 ·CHAIN REVOLVER （連鎖左輪）', '貳式 ·BLUE TRIGGER （厄運扳機）', '參式 ·SPRING RAID （空氣衝擊）', '伍式 ·ASSAULT THROGH （強襲鐵山靠）', '陸式 ·FLASH HIDER （閃光華爾茲）', '玖式 ·MUZZLE FRITTER （零距離絞殺）', '拾壱式 ·OPTEC BARREL （光銃）', '拾參式 ·REVOLVER BLAST （左輪爆破）', '拾漆式 ·Chamber shot （全彈爆發）']。
- `wupin_魔幻本質_概念武裝_其他概念武裝`：md-v2 H2 38 → 本批 items 39；md-only=['非唯一性']；原文-only=['魔眼殺', '概念武裝 Trombe ！']。
- `wupin_魔幻本質_概念武裝_武器概念武裝`：md-v2 H2 4 → 本批 items 4；md-only=0；原文-only=0。
- `wupin_魔幻本質_概念武裝_防具概念武裝`：md-v2 H2 12 → 本批 items 12；md-only=0；原文-only=0。
- `wupin_魔幻本質_法寶與煉器`：md-v2 的 ## 是「特殊狀態／A 級法寶／S 級法寶」章節，本批 items 33（含 md 漏的 獬豸角／嫦娥箸／被時光遺忘的沙漏）。
- `wupin_魔幻本質_消耗品_丹藥`：md-v2 H2 18 → 本批 items 18；md-only=0；原文-only=0。
- `wupin_魔幻本質_消耗品_其他消耗品`：md-v2 H2 25 → 本批 items 25；md-only=0；原文-only=0。
- `wupin_魔幻本質_消耗品_毒藥`：md-v2 H2 14 → 本批 items 13；md-only=['塗毒武器的攻擊']；原文-only=0。
- `wupin_魔幻本質_消耗品_爆炸物`：md-v2 H2 3 → 本批 items 4；md-only=0；原文-only=['重生態炸彈（ Deep Ecological Bomb ）']。

## 取捨與疑點

1. 智能神器兩頁：md-v2 把「本體屬性/器魂屬性/意識/心智」等欄位標成 ##；本批依原文物品標題（阿拉丁的戒指、寒冬之戒、普睿特之盾）切 item，本體屬性/器魂屬性/部位/意志/心智/親和/器魂性質/顯化形態/可升級進 stats 或 abilities。
2. 阿拉丁的戒指原文以「魔幻來源」一行代替本質欄，essence 照錄「魔幻來源」；寒冬之戒無本質欄，essence 留 null（頁面 essence 魔幻本質）。
3. 事象兵器四頁：md-v2 把技能條目誤標 ##/####、把 OverDrive 塞進上一技能；本批以原文為準，本體武器、術式強化、技能樹中每個標價技能各立 1 item，擴充卡式（雪女 9、鳴神 14、蛇雙 13、貝伯克 11）；未標價特性收 abilities。貝伯克技能樹 9 個「○式」技能亦各 1 item；技能樹宣告行留 abilities。
4. 其他概念武裝：md-v2 把「非唯一性」誤當 item、漏「魔眼殺」「概念武裝 Trombe ！」；本批修正為魔眼殺（非唯一性改 abilities）/概念武裝 Trombe ！各 1 item，天使命運僅收自身條目。虎踞龍盤/虎嘯龍吟/虎爪龍牙為原文明列價格的升級條目，各立 item。
5. 法寶與煉器：md-v2 把獬豸角、嫦娥箸誤作 ###；本批依原文獨立條目（價格/分類）立 item。'特殊狀態'、A 級法寶、S 級法寶、末尾僅列名的清單作 prose，不擅自補價。
6. 其他消耗品：S級BOSS模板（已經計算調整）md-v2 標 ##，本批依其原文獨立資料塊立 item；其前 roshan 段（p161-186）作 prose。刷新球碎片原文「分類：魔幻本質」疑為本質欄筆誤，本批依本質解析（見 warnings）。S級BOSS模板外漏的「進化」、佛滅手雷的「增幅」、阿拉丁的「召喚」、智能神器的「可升級」、雪女的「冰翔劍」均依原文補為 abilities。
7. price 原樣：`500`、`200/1 粒`、`D+1000/一枚`、`BB+4000` 等皆照錄；level 只由 price 前綴取，無前綴→null。
8. 純分隔線（====、————）不進玩家文字（結構符號）；同 block 多欄位依原文 key 拆開，同 block 內文字以單空格合併，不同 block 以空行分段。
9. 原文「注：」進 item.note；「前提：」進 prerequisite；「效果/種類/淬毒 DC/攝入方式/發作」等軸欄位進 stats（照原文 key/value）。
10. 大天使之祝福原文「描述“米迦勒，帶我飛翔！”」漏冒號（非「描述：」），本批仍視為描述並只去前綴「描述」，引號起首文字照錄。

## warnings

- wupin_魔幻本質_智能神器_物品類智能神器: 物品類智能神器／阿拉丁的戒指：原文以「魔幻來源」表示本質（非「本質：」欄）
- wupin_魔幻本質_消耗品_其他消耗品: 其他消耗品／刷新球碎片：原文「分類：魔幻本質」疑為本質欄筆誤，依本質解析

## Validation

```
python work/rules-research/_WUPIN_W12_build.py
python build/check_resource_json.py data/wupin/<14 ids>.json → PASS
python build/render_resource.py data/wupin/<14 ids>.json → rendered
```
