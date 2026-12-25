# Agent B 報告｜舞者、術士、聖騎士

## 產出
- `data/title/title_舞者.json`
- `data/title/title_術士.json`
- `data/title/title_聖騎士.json`
- `reader/samples/title_舞者.html`
- `reader/samples/title_術士.html`
- `reader/samples/title_聖騎士.html`

## 數量
| 檔 | levels | features | skills | 其他 |
|---|---:|---:|---:|---|
| 舞者 | 3 | 5 | 24 | prose 1、matrix 1、attachments 3 |
| 術士 | 17 | 12 | 54 | prose 2、options 3（allowMulti false）、attachments 9 |
| 聖騎士 | 20 | 19 | 36 | prose 3、matrix 1 |

- 舞者技能：通用 2、刀鋒舞者 10、魔靈舞者 12。
- 術士技能：通用 9、痛苦系 14、惡魔系 17、毀滅系 14。
- 聖騎士技能：通用 6、守護系 10、祝福系 10、狂熱系 10。
- levels 為呈現分支而含分支列：舞者 3 列主體；術士 D 主體 1＋C/B/A/AA 各主體＋3 分支（17）；聖騎士 每級 1 主體列（價格、共通定罪）＋3 騎士道列（20）。

## 分支呈現
- **舞者**：原文為刀鋒舞者／魔靈舞者二選一，但無各級分支特性列；以 `matrix`（路線→技能樹、互斥）、`skills[].branch`（通用／刀鋒／魔靈）與全頁 prose 呈現。未硬造 options。
- **術士**：以 `options` 表示痛苦系／惡魔系／毀滅系三選一（choose 1、allowMulti false、rule 引 p17 原文）；C–AA 以 `levels[].branch` 列痛苦／惡魔／毀滅天賦；技能 `branch` 為共通／痛苦系／惡魔系／毀滅系。`共通` 讓選取 options 後通用法術仍顯示（Chrome DOM 實測：選痛苦系時顯示共通、痛苦系）。選項名稱「痛苦系」對應特性名「痛苦天賦」。
- **聖騎士**：以 `matrix`（三騎士道→各級能力、優勢／劣勢技能樹）＋ `levels[].branch` 逐級列皇冠雄獅／薔薇十字／白銀之手能力＋技能 `branch`（通用／守護／祝福／狂熱）呈現。未用 options，因騎士道不是直接等於單一技能分支，而是影響三樹的優勢／劣勢開啓。
- 術士附屬：小鬼、虛空行者、魅魔、地獄犬、地獄火、惡魔守衛，以及惡魔之鞭、狂戰之斧「培爾賽爾」、盔甲；皆列入 `attachments`。
- 舞者附屬：人偶、女鬼、地獄之門；列入 `attachments`。

## 驗證
```text
PASS data/title/title_舞者.json  levels 3 features 5 skills 24
PASS data/title/title_術士.json  levels 17 features 12 skills 54
PASS data/title/title_聖騎士.json levels 20 features 19 skills 36
```
- 已執行 `python build/check_resource_json.py` 三檔皆 PASS。
- 已執行 `python build/render_resource.py` 三檔皆產出 HTML。
- 另做原文子字串檢查：三檔所有 summary、特性、技能 text/effect、prose 段落、attachments 與 options 各級 benefits 的文字，去除空白／markdown 符號後皆可在原文找到；特性名稱與 `levels[].traits` 完全對齊。

## 照原文保留／判斷點
- 舞者「科茲污點」原文第二個「描述：」依 REG 判為效果，已拆分至 `effect`，文字未改；「小甜甜圓周」的升級、「幽靈之爪」的研發保留在 effect，未另造技能。
- 術士 D 級只寫「獲得該天賦中的一個 D 級法術」，未另行枚舉各天賦 D 法術；options 的 D benefit 照原句。末日守衛僅見名稱、無規格，保留在 D 級內文與厄運詛咒 effect，不造附屬。
- 術士「惡魔之魂」價格原文 A+6000；聖騎士「神之恩寵」價格原文 A+8000、守護／祝福／狂熱技能價依原文 DD／CC／BB／A 前綴；均照錄。
- 原文錯字照錄（如聖騎士「此此」、術士「地獄獵犬」）；A 與 AA 的短／長休息差異照原文。
- 三檔中原文未列的各級本體價格，依 REG §2 的價表登錄；身分欄 essence／prerequisite／oncePrice 依 REG §1，缺者為 null。
