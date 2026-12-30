# 物品批次 W13 報告（4 檔）

範圍：`data/wupin/` W13 名單 4 檔、`work/rules-research/_WUPIN_W13_build.py` 與本報告；`render_resource.py` 已產出 W13 的 `reader/samples/<id>.html` 4 檔。未跑索引／站點腳本，未改其他批次、scripts、schema 腳本。

## 方法

- 原文權威：`R.parse_blocks("資源/物品/"+rel)`；`R.parse_strays` 依錨點插入。md-v2 只用於 H2/H3 標題名與層級，不當 item 唯一清單。
- item 以原文標題塊切分：標題後只接受空、冒號、價格 token；本批依原文補入 3 個 md-v2 漏標／折進他段的完整物品（見下）。
- item 欄位：`本質/價格/分類/體積/前提` → 核心；`描述/簡介/介紹` → `text`；`注` → optional `note`；`效果/注意/特性/武器基本屬性/武器特殊屬性/屬性增強` 等其餘原文欄位依 key/value 原順序進 `stats`；未知欄位文字留在 `text`（能力內留在該 ability）。
- `###` 子段→`abilities`；能力名稱與同行 `能力名：內文` 皆照原文。段內 CRLF 合併單空格（分類的 CRLF 續行折成單空格）；跨段落以 `\n\n` 接。
- 頁首（神油）3 個 p block → `prose`（title 說明），其餘 3 檔無頁首導言。`summary` 依既有批次慣例留空。
- 等級：價格前綴 `D+500`→D 等；`無支線武器`／`無支線魔法奇物` 兩頁依頁標「無支線」統一 `level=無支線`（與 `科技本質_無支線系列武器` 既有做法一致）；神油價格為純數字→null，藥水照各物品價格前綴。

## 每檔統計

| id | items | blocks | strays | prose | abilities | 無價格 items | check | regex | 回查 | 前查行 |
|---|---:|---:|---:|---:|---:|---:|---|---:|---|---|
| `wupin_魔幻本質_消耗品_神油` | 4 | 27 | 0 | 1 | 0 | 0 | PASS | 0 | rev_fail 0 | 20 行/fail 0 |
| `wupin_魔幻本質_消耗品_藥水` | 28 | 184 | 0 | 0 | 37 | 0 | PASS | 0 | rev_fail 0 | 157 行/fail 0 |
| `wupin_魔幻本質_無支線武器` | 19 | 162 | 1 | 0 | 31 | 2 | PASS | 0 | rev_fail 0 | 144 行/fail 0 |
| `wupin_魔幻本質_無支線魔法奇物` | 12 | 89 | 0 | 0 | 17 | 0 | PASS | 0 | rev_fail 0 | 77 行/fail 0 |

合計 **4 檔 / 63 items**。RESULT: ok。

## 原文覆蓋表

- `wupin_魔幻本質_消耗品_神油`：blocks 27、strays 0；全部 blocks 落在 prose 或 items 範圍（27/27），未覆蓋 blocks=0、strays=0。item 數 4＝md-v2 H2 4＋原文補入 0。
- `wupin_魔幻本質_消耗品_藥水`：blocks 184、strays 0；全部 blocks 落在 prose 或 items 範圍（184/184），未覆蓋 blocks=0、strays=0。item 數 28＝md-v2 H2 27＋原文補入 1。
- `wupin_魔幻本質_無支線武器`：blocks 162、strays 1；全部 blocks 落在 prose 或 items 範圍（162/162），未覆蓋 blocks=0、strays=0。item 數 19＝md-v2 H2 17＋原文補入 2。
- `wupin_魔幻本質_無支線魔法奇物`：blocks 89、strays 0；全部 blocks 落在 prose 或 items 範圍（89/89），未覆蓋 blocks=0、strays=0。item 數 12＝md-v2 H2 12＋原文補入 0。

- blocks 去向：每個 p block 皆在對應 item 標題～下一個 item 標題之前，作為核心欄位、stats、text、ability 或 title；神油頁首 3 blocks 為 prose；無 prose 的檔無附錄。
- 玩家文字回查：item name/essence/price/category/size/prerequisite/text、stats.v、abilities.name/text、note、prose 去空白後逐段比對原文串；0 fail。
- 非標題原文行逐行前查（去欄位前綴）：0 fail。

## md-v2 差異與取捨疑點

1. **藥水 補 `永生之酒(BACCANO！大騷動！)`**：原文 p168 為完整物品標題，md-v2 變成裸文（非 H2），且把 `永生酒/不死者` 折成前一物品 `對光明者的庇佑 / 對黑暗者的詛咒` 的 H3。本批依原文立 item，兩個 H3 歸回永生之酒；H3 `永生酒` 不是主標題。
2. **無支線武器 補 `阿爾法法杖`**：原文 p116 為完整物品，md-v2 以 `====` 併進薙刀段尾，未給 H2。本批依原文立 item（含 `木棍/神祕` 兩個 H3）。
3. **無支線武器 補 stray 標題 `風切之刃`**：原文 p77 後的游離段標題 `風切之刃`，其後 p78 起為完整物品（本質/價格/分類/前提/描述/武器基本屬性/高速/近戰）。md-v2 把它折成 戰闊劍 的 H3 `風切之刃 本質`。本批以 stray 立 item，並排除該 H3。
4. **無支線武器 `手杖劍` H2 重複**：md-v2 有兩個 `## 手杖劍`（原文 p29 與 p36）；第一個是核心+描述，第二個只有武器基本/特殊屬性。本批照原文 H2 各立一條 item（同名），不擅自合併。
5. **無支線武器 `僞裝鞘`**：本身即 `##` item（武器基本屬性/武器特殊屬性），其內另有同名 H3 `僞裝鞘`（拔劍特性）＋功能性/社會性/通用性僞裝，皆依原文收進 abilities。
6. **`無支線` 等級**：兩頁 item 全設 `無支線`。既有 `特異本質_無支線武器`（W3）同為無支線頁但價格純數字者 level=null；此處取與科技無支線系列一致的作法，列為取捨疑點。
7. **item 本質 vs 頁本質**：4 檔頁面 essence 皆 `魔幻本質`；藥水頁 `原素瓶` 個別 essence=`特異本質` 照原文保留。
8. **`注意`／`效果`／`特性`**：依 brief 所有非核心軸欄位進 stats，故神油 `效果/注意`、百草囊 `特性：百草、神農` 留在 stats；只有 `注：` 進 optional `note`。
9. **原文分隔線殘留**：無支線武器 `通用性僞裝` 末與黃梁枕 `注` 末的 `====` 字串為原文即有的內容，依鐵律照錄，未清理。
10. **分類 CRLF**：如 `分類：神油 \r\n消耗品` 依 brief 合併為單空格 `神油 消耗品`；`本質：… \n 價格：…` 這類 <br> 分行仍拆成兩個欄位。
11. **`注` 的續行**：`化身戒指` 的 `注：` 後無欄位行 `本戒指的最終效果以 ST 判斷爲準。` 併入 note；`例：…` 屬前一能力 `社交正常`，留在該 ability。

## 無價格 items（price=null，不補價）

- `wupin_魔幻本質_無支線武器`：手杖劍、僞裝鞘

## Validation

- `python build/check_resource_json.py <4 W13 JSON>` → **PASS ×4**（files 4 bad 0）
- `python build/render_resource.py <4 W13 JSON>` → **rendered ×4**
- 玩家文字 regex 0（§/pN/待裁定/原文疑誤/原文無此欄/自檢/段號/節錄）；`ref` 0；頂層 `notes: []`；stats 禁用 key 0；原文子串回查 0 fail；逐行前查 0 fail。
- 重建：`python work/rules-research/_WUPIN_W13_build.py`。
