# 物品 W12＋W13 覆核報告（RW7，獨立覆核）

日期：2026-12-30。範圍：`data/wupin/` W12 14 檔＋W13 4 檔，共 18 檔；對應 `reader/samples/` 18 檔。未改 `build/`、其他批次，未跑索引／站點腳本。

## 方法（自己的腳本，未 import writer builder）

1. 原文權威：`R.parse_blocks("資源/物品/"+rel)`＋`R.parse_strays(rel)`；保留 blocks/strays 原順序，strays 依錨段插入。
2. 反向保真：item 的 name/essence/price/category/size/prerequisite/text/note、stats.k/v、abilities.name/text、prose、note 以 `\n+` 分段、去空白後逐段回查原文串 → **0 fail**。
3. 正向覆蓋：以 JSON 玩家文字在原文的區間覆蓋所有 block/stray；只餘 2 處結構性標籤（見下），**內容未覆蓋 0**。
4. 核心欄位：stats 不得含 `描述/價格/分類/尺寸/簡介/介紹/前提/本質/體積` → **0**；stats 以原文字串 `k：v` 相鄰核對 → **0 mismatch**。
5. price：非 null 均為原文子串；11 個 null-price item 原文均無價格欄，未補價。level 除兩頁「無支線」外，全部等於 price 前綴；無自創。
6. regex（`§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄`）→ 0；`ref` → 0；`notes` → 全 `[]`；`type:"物品"` 全對。
7. `python build/check_resource_json.py <18 files>` → **files 18 bad 0**；`python build/render_resource.py <18 files>` → **rendered 18**。

## 逐檔結果（修後）

| id | items | abilities | stats | prose | blocks | strays | check | render | 回查 |
|---|---:|---:|---:|---:|---:|---:|---|---|---:|
| `wupin_魔幻本質_智能神器_物品類智能神器` | 2 | 13 | 20 | 0 | 37 | 1 | PASS | rendered | 0 fail |
| `wupin_魔幻本質_智能神器_防具類智能神器` | 1 | 8 | 9 | 0 | 31 | 0 | PASS | rendered | 0 fail |
| `wupin_魔幻本質_概念武裝_事象兵器_、剣·ユキアネサ（雪女）` | 9 | 7 | 10 | 1 | 31 | 0 | PASS | rendered | 0 fail |
| `wupin_魔幻本質_概念武裝_事象兵器_斬魔·鳴神` | 14 | 5 | 16 | 1 | 25 | 0 | PASS | rendered | 0 fail |
| `wupin_魔幻本質_概念武裝_事象兵器_蛇雙·Ouroboros（銜尾蛇）` | 13 | 6 | 11 | 1 | 34 | 0 | PASS | rendered | 0 fail |
| `wupin_魔幻本質_概念武裝_事象兵器_魔銃_ベルヴェルク（貝伯克）` | 11 | 13 | 13 | 1 | 41 | 0 | PASS | rendered | 0 fail |
| `wupin_魔幻本質_概念武裝_其他概念武裝` | 39 | 135 | 17 | 0 | 314 | 0 | PASS | rendered | 0 fail |
| `wupin_魔幻本質_概念武裝_武器概念武裝` | 4 | 24 | 4 | 0 | 58 | 0 | PASS | rendered | 0 fail |
| `wupin_魔幻本質_概念武裝_防具概念武裝` | 12 | 79 | 37 | 1 | 224 | 0 | PASS | rendered | 0 fail |
| `wupin_魔幻本質_法寶與煉器` | 33 | 118 | 17 | 3 | 405 | 0 | PASS | rendered | 0 fail |
| `wupin_魔幻本質_消耗品_丹藥` | 18 | 42 | 2 | 1 | 143 | 0 | PASS | rendered | 0 fail |
| `wupin_魔幻本質_消耗品_其他消耗品` | 25 | 55 | 10 | 2 | 234 | 0 | PASS | rendered | 0 fail |
| `wupin_魔幻本質_消耗品_毒藥` | 13 | 13 | 26 | 1 | 114 | 0 | PASS | rendered | 0 fail |
| `wupin_魔幻本質_消耗品_爆炸物` | 4 | 8 | 5 | 0 | 34 | 0 | PASS | rendered | 0 fail |
| `wupin_魔幻本質_消耗品_神油` | 4 | 0 | 8 | 1 | 27 | 0 | PASS | rendered | 0 fail |
| `wupin_魔幻本質_消耗品_藥水` | 28 | 37 | 2 | 0 | 184 | 0 | PASS | rendered | 0 fail |
| `wupin_魔幻本質_無支線武器` | 19 | 31 | 25 | 0 | 162 | 1 | PASS | rendered | 0 fail |
| `wupin_魔幻本質_無支線魔法奇物` | 12 | 17 | 1 | 0 | 89 | 0 | PASS | rendered | 0 fail |

合計 **18 檔 / 261 items / 611 abilities / 233 stats**。check **18 PASS（bad 0）**、render **18 rendered**。

覆蓋殘餘 2 行：`斬魔·鳴神` b23 原文作 `價格 A+4000`（無冒號）；`其他概念武裝` b65 原文作 `描述“米迦勒，帶我飛翔！”`（無冒號）。兩者內容均已在 JSON price/text，屬原文標籤缺冒號之結構例外。

## 已修確認錯誤（11 items，4 檔，27 個 stats 欄位＋1 個描述欄位）

以下欄位原本被 writer 吞進前一 ability 的 text，未進 stats／text。皆為原文獨立標籤行，最小修復為：切回 ability 只留該能力本體、把欄位原值搬入 stats（描述搬入 text）；未改字、未增價、未動 item 數。

1. `其他概念武裝`
   - `戰法師指環`、`聖域卷軸`、`法力潮汐`：各有獨立的 `認主：本物品擁有【認主】特性。`；補入 stats 3 筆，ability text 移除尾段。
   - `大天使之祝福`：兩段 `升級：你可以花費 CC+3000…`／`…BB+4000…`；補入 stats 2 筆，保留三階 `帶我飛翔` abilities。
2. `防具概念武裝`
   - `烈陽鎧甲`：`認主：本物品擁有【認主】特性。`；補入 stats 1 筆。
   - `概念武裝-碎裂之星`：三階升級區塊共 15 個 stats 欄位（`升級／需求／盔甲基本屬性／盔甲特殊屬性／認主` ×3）；補入 stats，三處 ability text 僅移除升級區塊。
3. `武器概念武裝`
   - `Zabaniya （珍貴的幻想）`：`基本武器屬性`、`武器特殊屬性` 兩行補入 stats；`珍貴的幻想` ability 保留能力本文，不再吞屬性欄。
4. `法寶與煉器`
   - `他化自在眉骨輪`：`認主：獲得同名特性。` 補入 stats；`描述：眉骨之處以心血染之，是爲禍心。` 移入 item.text；`神兵` ability 只留「獲得同名特性。」
   - `萬魂幡`、`真·賢者之石`、`被時光遺忘的沙漏`：各有 `認主：獲得同名特性。`；各補 stats 1 筆並移除 ability 尾段。

修後 stats 由 206 → 233；abilities 數、items 數不變。上述 4 檔已重 render。

## 高風險抽看

- **事象兵器 4 頁**：9／14／13／11 items；所有帶價術式/技能（含 `雪華塵`、`紅蓮`、`蛇骸`、`貝伯克壹式` 等）與本體、OverDrive 一對一存在；無價技能未補價。`虛空陣奧義 夢幻` 原文缺冒號的 price 正確解析為 `A+4000`；`神帰來` 的 `被動：` 為無欄位正文，留在 text。
- **智能神器 2 頁**：2／1 items；`阿拉丁的戒指` 的 `魔幻來源` 照原文入 essence、`寒冬之戒` essence null（原文無本質欄）；本體/器魂/部位/意志/心智/親和等進 stats，`長生不老` stray 進 abilities；`普睿特之盾` 摺行名稱已合併為原文全名。
- **其他概念武裝 39**：`魔眼殺`、`概念武裝 Trombe！`、`虎踞龍盤/虎嘯龍吟/虎爪龍牙`、各徽章均在；`非唯一性` 為 `魔眼殺` ability，非 item。5 個無價條目原文確實無 price。
- **法寶與煉器 33**：`獬豸角`、`嫦娥箸`、`被時光遺忘的沙漏` 等 md-v2 漏標條目均在；A/S 級與末尾清單為 prose。除下述 `鐵葫蘆` 疑義外，已檢出的 `認主`/`描述` 吞併皆修復。
- **藥水 28**：`永生之酒(BACCANO！大騷動！)` 為獨立 item；`原素瓶` individually `essence="特異本質"`、price `CC+2000`、level `CC`，與頁面 `魔幻本質` 分開；`萬年靈乳` price 保留原文 `C+30 00`。
- **神油 4**：4 items，頁首 3 blocks 為 prose；`效果/注意` 在 stats、無 abilities，無價 column 0。
- **無支線武器 19**：`風切之刃` 取自 stray 標題並補回 item；`手杖劍` 同名兩 item（p29/p36）、`僞裝鞘` 獨立 item；2 個 null price（手杖劍第二段、僞裝鞘）原文無價。
- **無支線魔法奇物 12**：全部 12＝md-v2 H2；`黃梁枕` note 與 `僞裝鞘`／`黃梁枕` 末尾 `====` 是原文即有的文字，保留照錄。

## 遺留疑義（未改，請上級裁定）

1. **`法寶與煉器／鐵葫蘆` 二階區塊仍嵌在 `煉丹` ability 文字**：原文 b137-142 的 `升級：花費 A+8000／分類／體積／前提／武器基本屬性／武器特殊屬性` 是二階內容；因其含 `分類/體積/前提` 三個核心欄位，schema 無二階專用欄位，強搬進頂層會覆蓋一階值，故本次未強拆。此為明確結構疑義，不是漏文。
2. **事象兵器未標價的具名效果**（如蛇雙 OverDrive 的 `Force Eater`、`Nightmare Reaper`）依 writer 取捨留在所屬 `蛇剎` ability，md-v2 未給 H3；若要求每個具名效果各一 ability，需另行裁定。內容已在 JSON，未丟失。
3. **「無支線」level 慣例**：W13 兩頁依頁名統一 `level:"無支線"`（即使 price 為純分數）；W3 的 `特異本質_無支線武器` 對純分數 price 曾用 null。兩者皆非價格推導，列為慣例差異。
4. **原文異常字面**：`藥水／萬年靈乳` 的 `C+30 00`、`無支線武器／圓月扇刃` 的 `2 00`、`無支線武器／僞裝鞘` 的 `====`、`丹藥／金鱗丹、虎狼丹` 的 `種類` 欄、`刷新球碎片` 的 `分類：魔幻本質` 均照原文／依本質慣例處理，未清字。
5. **Builder 同步**：本次僅修 `data/wupin` 4 檔並重 render；未改 `work/rules-research/_WUPIN_W12_build.py`（不在本次允許修改範圍）。若日後重跑該 writer builder，上述 27 個 stats 搬移會被還原，需另行同步 builder。

## Validation

```
python build/check_resource_json.py <18 files>  → files 18 bad 0
python build/render_resource.py <18 files>      → rendered 18
自寫 audit：items 261、abilities 611、stats 233；reverse fail 0；stats core 0；stats k:v fail 0；issues 0；regex 0；ref 0；notes []
```

RESULT: ok。18 檔 / 261 items；已修 11 items（27 stats＋1 描述）。臨時腳本、log、備份已清。
