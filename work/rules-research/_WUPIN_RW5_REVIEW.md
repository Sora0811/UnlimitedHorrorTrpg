# 物品 W8/W9 獨立覆核報告（RW5）

日期：2026-12-30。範圍：`data/wupin/` W8 四檔＋W9 三檔，共 7 檔；另有 7 個對應 `reader/samples/` 重 render。未改 scripts、其他批次，未跑索引／站點腳本。

## 結果

**RESULT: PASS — 7 檔／282 items；確認錯誤 1 件已修，其餘未結案錯誤 0；取捨疑義 5 項。**

| id | items | blocks | strays | md-v2 H2 | JSON abilities | check | render | audit |
|---|---:|---:|---:|---:|---:|---|---|---|
| `wupin_魔幻本質_A級以上武器` | 44 | 667 | 0 | 43 | 175 | PASS | rendered | PASS |
| `wupin_魔幻本質_A級以上魔法奇物` | 9 | 98 | 0 | 9 | 39 | PASS | rendered | PASS |
| `wupin_魔幻本質_B級武器` | 42 | 596 | 1 | 40 | 164 | PASS | rendered | PASS |
| `wupin_魔幻本質_B級魔法奇物` | 14 | 140 | 0 | 14 | 48 | PASS | rendered | PASS |
| `wupin_魔幻本質_C級武器` | 82 | 1020 | 0 | 81 | 241 | PASS | rendered | PASS |
| `wupin_魔幻本質_C級魔法奇物` | 32 | 354 | 0 | 31 | 126 | PASS | rendered | PASS |
| `wupin_魔幻本質_DOTA合成物品` | 59 | 476 | 0 | 59 | 103 | PASS | rendered | PASS |
| **合計** | **282** | **3351** | **1** | **277** | **896** | **7/7** | **7/7** | **7/7** |

## 獨立覆核方法

- 自寫腳本直接讀 `R.parse_blocks()`／`R.parse_strays()`，不 import W8/W9 builder；以原文順序自行定位 282 個 item 標題，切出每件內容塊。
- 原文保真：逐段回查 JSON 的 name／essence／price／category／size／prerequisite／text／note／stats k,v／abilities name,text；以去空白比對，0 fail。
- 原文覆蓋：逐 block/stray 行核對，全部有去處；未覆蓋 0 行。B 級武器的 stray `精王劍 雲耀` 已作 item 標題收納。
- item 數：以原文塊與 md-v2 逐檔互證。md-v2 的假標題／漏標題列於下；JSON 282 條與原文條目互證一致。
- stats：核心欄位 0 個混入；每筆 k／v 均在原文 item 層找到同欄位、同值（只容許段內 CRLF→單空格），原順序逐項比對。
- price：非 null 值均有原文價格或標題同塊價 token；未見依等級／他處價格推導。level 均等於 price 前綴（含 AB、BC、CCD、特殊價→null 等原文寫法），無自創。
- 玩家 regex 0；`ref` key 0；`notes: []`；無原文 `====` 分隔線殘留玩家文字。

## 確認錯誤（已修，1 件）

1. **`wupin_魔幻本質_B級武器.json`／`陰陽龍鬚扇`／ability `陰陽五行`**
   - 原文 p18 該能力末段後黏著一列 107 個 `=` 的結構分隔線；builder 把同一 block 的分隔線併入 ability.text，玩家文字末尾出現 `這效果最多持續一個場景。   ====...`。
   - 已最小修正：只移除分隔線與尾端填充空白，保留原文全部正文，能力文字止於 `這效果最多持續一個場景。`。
   - 重跑 `check_resource_json.py`、`render_resource.py`；B 級武器 JSON 與 sample 已更新。全 7 檔再掃無 `={4,}` 殘留。

## 高風險抽看（原文互證，未見新錯誤）

- **A 級以上武器（44）**：補漏 `神器：亙古之歌` 為獨立 item；`春日之花／炎夏之炬／秋收之鐮／寒冬之劍` 保留為隨季節變化的條目（原文無本質／價格者維持 null）；`潘多拉魔盒` 的 `形態 1～6`、`赤龍帝之籠手` 的召喚能力、`赤龍帝之鎧` 分界正常；`神器` 只作為被吸收的 md 假 heading，未重複列 ability。
- **B 級武器（42）**：補漏 `精王劍 雲耀`、`孔週三劍之三：宵練`；`史器 - 古刀靈寶` 的 22 個 H4+ 插件收為 abilities，插件內價格未提升為主 item price；`精王槍 緋蓮`（原文分類「重劍」）、`精王劍 龍貫鬼斬`（原文分類「長矛」）等照原文，未以名稱自作修正。`魔槍 Gae Bolg` 同值重複價格只留一筆，價格仍為 B+4000。
- **C 級武器（82）**：補漏 `蠍尾妖弓`（原文在 `名器·恆嶽松雲` 能力後以分離段出現）；`魔杖` 37 個 abilities（杖身／杖芯 H4-H6）；`名器·霸者長槍` 的 `復仇火銃`、`真白之弓` 的 `完全解放` 為內嵌形態，其本質／價格／體積等留在 ability.text；`三青` 由標題同塊取 C+2000；`散夜對劍` 無價、無本質維持 null。
- **C 級魔法奇物（32）**：補漏 `王之財寶【 Gate of Babylon 】`，4 個 abilities 完整；`哈德拉的象棋` 棋子能力、米爾伍德套裝六部件（含補回的 `盔甲／武器`）均在；`D 級／C 級` 為原句括弧內文字，非漏掉的能力。
- **DOTA 合成物品（59）**：同名 `水晶劍（DOTA2）`、`影刃（DOTA2）` 各保留前後兩條（數值／價格不同），未合併；合計仍 59。價格 `1000`、`500/一副`、`特殊（總價D+2000）`、`無` 等照原文；無前綴者 level=null。
- 形態／召喚物／子插件內的價格、體積、分類未誤升為主 item core；`stats` 未見 `描述／價格／分類／體積／本質／前提` 等核心 key。

## 取捨疑義（未改，列報告）

1. **C 級武器 `精準的魔杖`**：原文 p62 為 `本質魔幻本質`（缺冒號）；W9 依語意記為 essence=`魔幻本質`。此為結構解析慣例，非玩家文字改寫；原文該行仍在覆核中被承認，未改。
2. **DOTA 四件**（`治療指環 （DOTA2）`、`攻擊之爪（DOTA2）`、`水晶劍的卷軸`、`力量腰帶（DOTA2）`）：原文先寫 `分類：魔幻本質`，後另有真正 `分類`；W9 依先例把前者視為本質誤標（item.essence=`魔幻本質`），後者作 category。因原文欄名前綴確為「分類」，屬語意裁定，保留並列疑義。
3. **`三青`／`魔槍 Gae Bolg` 等價格**：部分價格在標題同塊或重複欄位，本批只收原文可證的一筆；未從等級推導。W9 報告已列此慣例。
4. **H4-H6 子插件、武器形態、套裝部件**：依 W8/W9 建檔者及 W1/W4 先例收進 abilities，而非各立 item；本覆核確認原文內容未漏，屬 schema 邊界裁定。
5. **DOTA 同名重複**：依原文原順序保留兩條，未為去重改動；是否應合併屬產品規則問題，非本次資料保真錯誤。

## 驗證

- `python build/check_resource_json.py <7 files>` → **7 PASS / bad 0**（items 44+9+42+14+82+32+59=282）。
- `python build/render_resource.py <7 files>` → rendered 7/7；samples 已更新。
- 自寫 audit：**issues=0、uncovered=0、reverse-fidelity fail=0**；regex 0、ref 0、notes []；分隔線殘留 0；覆蓋 3351 blocks + 1 stray 全數有去處。
- 臨時覆核腳本與 log 收尾已清除，未留下可重跑依賴；本報告記錄最終值。
