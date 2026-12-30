# 物品批次 W8 報告（4 檔）

範圍：`data/wupin/` W8 名單 4 檔、`reader/samples/<id>.html` 4 檔、`work/rules-research/_WUPIN_W8_build.py` 與本報告。未跑索引／站點腳本，未改其他批次、scripts、schema 腳本。

## 方法

- 原文權威：`R.parse_blocks("資源/物品/"+rel)`；`R.parse_strays` 依錨點插入。md-v2 只用於標題名稱／`###` 以上層級與少數 H4+ 子插件名稱，不當 item 唯一清單。
- item 以原文標題塊切分：標題後只接受空、冒號、價格 token（避免正文中的同名句誤切 item）；原文另有 3 個被 md-v2 H2 漏掉／折進 H3 的完整物品，依原文明列補入。
- item 欄位：`本質/價格/分類/體積/前提` → 核心；`描述/簡介/介紹` → `text`；`注` → optional `note`；其餘原文欄位依 key/value 原順序進 `stats`；未知欄位文字留在 `text`（能力內則留在該 ability）。
- `###`～`######` 子段→`abilities`；H4+ 子插件與 H3 武器形態（形態 1~6）／召喚物（夜翼影）內部的分類、體積、價格、武器屬性等資料行留在該 ability.text，不提升成主 item 的 core/stats；其餘 H3 能力後的 `套裝/特殊/選開` 等軸欄位回 item stats。
- 段內 CRLF 合併單空格；跨段落以 `\n\n` 接。玩家文字只去欄位前綴，不改字、不補價。

## 每檔統計

| id | items | blocks | strays | prose | abilities | 無價格 items | check | regex | 回查 | 前查行 |
|---|---:|---:|---:|---:|---:|---:|---|---:|---|---|
| `wupin_魔幻本質_A級以上武器` | 44 | 667 | 0 | 0 | 175 | 7 | PASS | 0 | rev_fail 0 | 624 行/fail 0 |
| `wupin_魔幻本質_A級以上魔法奇物` | 9 | 98 | 0 | 0 | 39 | 0 | PASS | 0 | rev_fail 0 | 89 行/fail 0 |
| `wupin_魔幻本質_B級武器` | 42 | 596 | 1 | 0 | 164 | 2 | PASS | 0 | rev_fail 0 | 555 行/fail 0 |
| `wupin_魔幻本質_B級魔法奇物` | 14 | 140 | 0 | 0 | 48 | 0 | PASS | 0 | rev_fail 0 | 126 行/fail 0 |

合計 **4 檔 / 109 items**。RESULT: ok。

## 原文覆蓋表

- `wupin_魔幻本質_A級以上武器`：blocks 667、strays 0；全部 blocks 落在 items 範圍（667/667），未覆蓋 blocks=0、strays=0。item 數 44＝md-v2 H2 43＋原文補入 1。
- `wupin_魔幻本質_A級以上魔法奇物`：blocks 98、strays 0；全部 blocks 落在 items 範圍（98/98），未覆蓋 blocks=0、strays=0。item 數 9＝md-v2 H2 9＋原文補入 0。
- `wupin_魔幻本質_B級武器`：blocks 596、strays 1；全部 blocks 落在 items 範圍（596/596），未覆蓋 blocks=0、strays=0。item 數 42＝md-v2 H2 40＋原文補入 2。
- `wupin_魔幻本質_B級魔法奇物`：blocks 140、strays 0；全部 blocks 落在 items 範圍（140/140），未覆蓋 blocks=0、strays=0。item 數 14＝md-v2 H2 14＋原文補入 0。

- blocks 去向：每個 p block 皆在對應 item 標題～下一個 item 標題之前，作為核心欄位、stats、text、ability 或 title；無 prose／附錄。B級武器的 stray `精王劍 雲耀` 作 item 標題（其後 p 為本質/價格/分類…）。
- 玩家文字回查：item name/essence/price/category/size/prerequisite/text、stats.v、abilities.name/text、note 去空白後逐段比對原文串；0 fail。
- 非標題原文行逐行前查（去欄位前綴）：0 fail。

## md-v2 差異與取捨疑點

1. **md-v2 H2 漏 3 個完整物品，本批依原文補入**：
   - A級以上武器 `神器：亙古之歌`：原文 `神器：亙古之歌` 後接本質/價格/分類/體積/描述/武器基本屬性/武器特殊屬性/認主，md-v2 折成 `### 神器`＋內文「亙古之歌」。本批列為 item `神器：亙古之歌`，並把 md 的 H3 `神器` 從 ability 名單排除。
   - B級武器 `精王劍 雲耀`：原文標題是游離段（p471+1 錨點），其後是本質/價格/…；md-v2 誤成 `### 精王劍 雲耀 本質`。本批以 stray 作 item 標題。
   - B級武器 `孔週三劍之三：宵練`：原文標題同塊為 `孔週三劍之三：宵練`，md-v2 折成 `### 孔週三劍之三`＋內文「宵練」。本批列為 item 並排除同名 H3。
2. **B級武器 `史器 - 古刀靈寶`**：原文 H4/H5/H6 的 `黑色株香`～`白色靈魂 - 拯救`、`靈氣天池` 是升級插件；保留為 `abilities`，其內 `價格/描述/效果` 原文行留在 ability.text，不各立 item。`精王劍 雲耀`、`孔週三劍之三：宵練` 則是完整物品，與插件不同。
3. **無價格 items（price=null，不補價）**：
   - `wupin_魔幻本質_A級以上武器`：長劍數值、短劍數值、赤龍帝之鎧、春日之花、炎夏之炬、秋收之鐮、寒冬之劍
   - `wupin_魔幻本質_B級武器`：銀槍、邪刃
   - A級以上武器 `長劍數值/短劍數值`、`赤龍帝之鎧`、`春日之花/炎夏之炬/秋收之鐮/寒冬之劍` 原文無價格欄（部分為形態／部件）；B級武器 `銀槍/邪刃` 原文也無價格欄。
4. **B級武器 `魔槍“ Gae · Bolg ”（刺穿死棘之槍）`**：原文標題塊自帶 `B+4000`，後面又有 `價格：B+4000`；本批只保留一個 price，重複同值記 warning，不重複進 stats。
5. **B級武器 `史器 - 古刀靈寶` 價格**：取第一個物品層級 `價格：BB+4000`；後文 `######` 子插件的 `C+1000` 等不是主 item 價格，留在 ability.text。
6. **A級以上武器 `大龍牙` 的 `前臺：力量需求 16`**：原文即作 H3 `前臺`，本批保留為 ability（不改字），後續 `體積：10` 回 item core。
7. **A級以上武器 `噬魂奪血暗魔槍`**：原文同一 p block 的 `本質`/`分類` 以 `<br>` 分行，builder 以 block_lines 分行，兩者分別進 essence/category。
8. **A級以上武器 `黑暗（ The Darkness)`** 等名稱含跨行空白：只忽略空白比對標題，玩家文字保留原字。
9. **md-v2 H4~H6 子插件**：依 W1/W4 先例收進 abilities（非只收 H3）；item 數仍以 H2 為主、另補 3 個完整物品。
10. **A級以上武器 `潘多拉魔盒（ Pandora ）` / B級武器 `死靈夜翔`**：H3 `形態 1`～`形態 6`、`夜翼影` 自帶的分類／體積／前提／武器屬性等留在 ability.text；主 item 不吸收這些子段欄位，避免 category/size 被最後形態或召喚物覆蓋。
11. **`特殊/選開/套裝` 等軸欄位**：原文 `特殊/選開/套裝` 為 item-level 軸線，依 brief 放 stats；若在 H4+ 子插件內則留在 ability 文字。

## Parser warnings

- wupin_魔幻本質_B級武器: 魔槍“ Gae · Bolg ”（刺穿死棘之槍）：價格重複一致 'B+4000'，只取一筆

## Validation

- `python build/check_resource_json.py <4 W8 JSON>` → **PASS ×4**（files 4 bad 0）
- `python build/render_resource.py <4 W8 JSON>` → **rendered ×4**
- 玩家文字 regex 0（§/pN/待裁定/原文疑誤/原文無此欄/自檢/段號/節錄）；`ref` 0；頂層 `notes: []`；stats 禁用 key 0；原文子串回查 0 fail；逐行前查 0 fail。
- 重建：`python work/rules-research/_WUPIN_W8_build.py`。
