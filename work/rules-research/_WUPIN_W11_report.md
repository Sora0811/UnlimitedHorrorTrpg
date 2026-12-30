# 物品批次 W11 報告（3 檔）

範圍：`data/wupin/` W11 名單 3 檔、`reader/samples/<id>.html` 3 檔、`work/rules-research/_WUPIN_W11_build.py` 與本報告。未跑索引／站點腳本，未改其他批次、scripts、schema 腳本。

## 方法

- 原文權威：`R.parse_blocks("資源/物品/"+rel)`；`R.parse_strays` 依錨點插入（3 檔皆無 strays）。md-v2 只用來辨認 item 清單與 `###` 以上能力標題；三頁原 HTML 皆為 flat `<p>`，沒有 h 標籤。
- item 清單逐頁明列；邊界用原文標題行比對（忽略空白），標題後只接受空／冒號／裸價格。同名的連續升級階段（鴻鳴刀、精神繼承）合併為一個 item，內容依原文順序併入。
- 欄位：`本質/價格/分類/體積/尺寸/前提/描述/簡介/介紹/注` → 核心或 text/note；其餘欄位（武器基本屬性、武器特殊屬性、盔甲基本屬性、盔甲特殊屬性、升級、認主、前置、屬性增強、特殊…）依原文 key/value/順序進 `stats`；stats 不含 描述/價格/分類/尺寸/簡介/介紹/前提。
- `###`～`######` 子段→`abilities`；H4+ 形態／解放資料內的欄位留在 ability.text（`認主` 例外：原文屬物品級軸線，回 item stats）。
- 段內 CRLF/LF 合併單空格；跨段落以 `\n\n` 接。玩家文字只去欄位前綴，不改字、不補價；重複且不同的核心欄位（如進階價格）留原文行於 text，重複同值只取一筆。

## 每檔統計

| id | items | md-v2 H2 | blocks | strays | 行 | prose | abilities | stats | 未覆蓋 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `wupin_魔幻本質_升級物品_升級武器` | 57 | 54 | 1231 | 0 | 1255 | 1 | 446 | 325 | 0 |
| `wupin_魔幻本質_升級物品_升級防具` | 11 | 12 | 214 | 0 | 217 | 0 | 84 | 44 | 0 |
| `wupin_魔幻本質_智能神器_武器類智能神器` | 12 | 13 | 378 | 0 | 414 | 0 | 162 | 31 | 0 |

合計 **3 檔 / 80 items**。RESULT: ok。

## 原文覆蓋表

- blocks 去向：每個 p block 的每一行都在 item（標題/核心/stats/text/ability）或 prose 內，未覆蓋 block 數見上表；純 `====` 裝飾線剔除並記於 dropped。
- 玩家文字回查：item name/essence/price/category/size/prerequisite/text、stats.v、stats.k、abilities.name/text、note 去空白後逐段比對原文 blocks 串；rev_fail=0。
- 逐行前查：原文每一有效行均被 parse_item/build_prose 標記 used；uncovered=0。

- `wupin_魔幻本質_升級物品_升級武器`：blocks 1231/1231 覆蓋、strays 0、有效行 1255、dropped 0、uncovered 0。
- `wupin_魔幻本質_升級物品_升級防具`：blocks 214/214 覆蓋、strays 0、有效行 217、dropped 0、uncovered 0。
- `wupin_魔幻本質_智能神器_武器類智能神器`：blocks 378/378 覆蓋、strays 0、有效行 414、dropped 1、uncovered 0。

## md-v2 差異與取捨疑點

1. **升級武器（md H2 54 → 57 items）**
   - md-v2 漏掉 4 個完整物品，本批依原文補入：`崩壞之幻想——刻印弓 Failnaught`（原文獨立段，含本質/價格/分類/體積/描述/武器屬性/能力/注）、`聖劍 Langrisser ·封印狀態`（在「光與暗的永恆」導言內，對稱於已標 H2 的魔劍 Alhazard）、`八雲紫的摺扇`、`八雲卍傘`（原文名稱包在 `====` 分隔線 block 內，已被拆分為 item 標題）。
   - `鴻鳴刀` 在 md-v2 出現兩次 H2（前者只有本質/描述，後者為完整最終形態）→ 合併為 1 個 item，前者描述接在 text 前段。
   - `暗殺匕首“晨露”`、`諸鱗 - 百刃`（前者位於 LV.1 前、後者位於 百龍鱗 前）為系列標題、無物品欄位 → 作為下一 item 的 text 首段保留（不動 item 名）。`刑天血魂`（含 `宿敵`）無價格/物品欄位 → 獨立 prose section。
   - `光與暗的永恆` 只有描述、無價格/stats → 依 md H2 保留為 item（price=null）。
   - `八雲之衣` / `八雲紫的摺扇` / `八雲卍傘` 的 `升級：` 後接 `價格：A+6000`：base price 取 D+500，進階價格不同值留 text 原文行（`升級` stat 保留空值），不覆蓋 base price。
   - `大鐵條` 的 `價格： D+500 。`：price 去尾端句號記為 `D+500`（僅結構化價格去句末標點）。
2. **升級防具（md H2 12 → 11 items）**
   - `精神繼承` 出現兩次 H2（訓練服進階形態）→ 合併為 1 個 item（兩段 stats/能力依序併入）。`桃花塢訓練服` 與 `煉法黑鱗` 等 base item 無價格者 price=null，不補價。
   - `桃花華裳` 的 `前置：` 為原文欄位（不是 `前提`）→ 進 stats（k=前置）。
   - `白子之龍` 的 H4 `解放`／`重甲狀態下數據` 等含 `描述：`、`屬性增強：`、`盔甲基本屬性：` → 留在 ability.text（H4 形態資料），不提升成主 item 欄位；H4 段內的 `認主` 唯一例外回 stats。
3. **武器類智能神器（md H2 13 → 12 items）**
   - md-v2 把 `本體屬性` 誤標為 H2；原文是昆古尼爾的欄位分組標題 → 移出 item 清單，加入 ability 名詞表（空 text ability），其下 `武器基本屬性/武器特殊屬性` 進 stats。
4. **`特殊材質`**：升級武器的多處 `### 特殊材質` 是能力（本文「本武器獲得【銀】特性」），不放進 STAT_KEYS；月光大劍的 H4 `特殊材質` 亦留 ability。
5. **`技能：`（雨紋匕）** 為顯化形態下的分組文字，非物品欄位，留在顯化形態 ability.text。
6. md-v2 中 `解放` 被改寫成 `價格：108XP`，原文實為 `解放：108XP`；本批以原文為準，保留 ability `解放`、text=`108XP`（不用 md-v2 的改寫）。

## Parser warnings

- `wupin_魔幻本質_升級物品_升級武器`: 玄鐵重劍: 體積重複 5（留 text）
- `wupin_魔幻本質_升級物品_升級武器`: 玄鐵重劍: 體積重複 6（留 text）
- `wupin_魔幻本質_升級物品_升級武器`: 八雲紫的摺扇: 價格重複不同 'A+6000'（留 text）
- `wupin_魔幻本質_升級物品_升級武器`: 八雲卍傘: 價格重複不同 'A+6000'（留 text）
- `wupin_魔幻本質_升級物品_升級防具`: 八雲之衣: 價格重複不同 'A+6000'（留 text）
- `wupin_魔幻本質_升級物品_升級防具`: 八雲之衣: 重複本質一致 魔幻本質（只取一筆）

## Validation

- `check_resource_json.py`：PASS ×3
- `render_resource.py`：rendered ×3
- 玩家文字 regex 0（§/pN/待裁定/原文疑誤/原文無此欄/自檢/段號/節錄）；`ref` 0；頂層 `notes: []`；stats 禁用 key 0；原文子串回查 0 fail；逐行前查 0 fail。
- 重建：`python work/rules-research/_WUPIN_W11_build.py`。
