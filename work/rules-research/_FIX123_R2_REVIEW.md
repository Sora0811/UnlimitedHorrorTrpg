# R2 覆核報告：① levels 價格欄位 ② 稱號特性對位／special 原文 ③ 等級列索引卡＋`lv-` 錨點

- 覆核日期：2026-12-31
- 基線：`HEAD = ebe981a3`（`git archive HEAD data` 快照，放在專案外 `D:\Temp\r2\head`）
- 範圍：`data/<11 類>/*.json` 共 **1,158** 份資源 JSON、`data/index/items.json`、`data/index/page_map.json`、`reader/samples/*.html`（1,160 檔）、`reader/script.js`
- 真值：`Resource/<source>/index.html`，一律以 `build/rule_digest.py` 的 `parse_blocks()` + `parse_strays()` 取原文，再以 NFKC／去空白／小寫正規化比對
- 本次除 `work/rules-research/_FIX123_R2_REVIEW.md` 外**未寫入專案任何檔案**；自查腳本放專案外 `D:\Temp\r2\*.py`

## 結論

| 項目 | 結果 | must-fix |
|---|---|---|
| ① `priceDefault` / `effectivePrice`（2,982 列） | **PASS** | 0 |
| ② 稱號特性 level 對位（37）＋ special 原文（26） | **PASS** | 0 |
| ③ 等級列索引卡（2,640）＋ `lv-{si}-{j}` 錨點 | **PASS** | 0 |
| 回歸（JSON 驗證、索引重建、樣張、JS、搜尋） | **PASS**（2 個既有壞連結除外） | 0 |

**本次三項改動 must-fix 數：0。** 另有 1 個文件數字需更正（brief 的「2,640 個 `lv-` id」；實際 HTML 有 2,982 個，見③），以及 4 類**既有、非本次引入**的待決事項（見末節）。

---

## 0. 工作樹實際改了什麼（先確認範圍）

把 HEAD 與現況的 1,158 份資源 JSON 做遞迴結構比對（不只比 stats）：

- 新增鍵：`priceDefault` / `effectivePrice` 共 **5,964** 個＝2,982 列 × 2
- `special` 變更：**26** 列（全在稱號）
- `feature.level` 變更：**37** 個（全在稱號，皆 `None → "C/D/A"` 字串；故類型 diff 計為 TYPE，不是 CHG）
- **其他任何欄位／陣列長度／值：0 個變更**（`price`、`label`、`attributes`、`text`、trait 文字等全部與 HEAD 相同）

> 提醒：2 份放在 `data/title/` 的檔案其實 `type = "改造"`（`title_太陽階梯`、`title_機裝體`，共 8 列），所以「稱號 168 檔／改造 178 檔」是以 `type` 計；以資料夾計是 title 170／gaizao 176。兩者皆合理，勿混用。

---

## ① `priceDefault` / `effectivePrice`

### 1.1 數據（全量，依 `type`）

| 類型 | rows | `price` 非空 | `priceDefault` 非空 | `effectivePrice` 非空 |
|---|---:|---:|---:|---:|
| 血統 | 860 | 134 | 815 | 855 |
| 瞳術 | 95 | 11 | 93 | 95 |
| 稱號 | 600 | 509 | 570 | 596 |
| 改造 | 643 | 632 | 0 | 632 |
| 技藝 | 246 | 245 | 0 | 245 |
| 修真 | 136 | 136 | 0 | 136 |
| 魔導書 | 60 | 0 | 0 | 0 |
| 專長 | 342 | 0 | 0 | 0 |
| **合計** | **2,982** | **1,667** | **1,478** | **2,559** |

與 brief 自述的逐類數字完全一致。

### 1.2 驗證結果（全量 2,982 列，0 反例）

- `price` 與 HEAD 逐列相同（0 列改動）。
- `priceDefault` 僅出現於 `血統／瞳術／稱號` 的標準級 `D/C/B/A/AA/S`，值逐一等於規則表：
  - 血統／瞳術：D+600、C+1200、B+3600、A+7200、AA+10800、S+14400
  - 稱號：D+1000、C+2000、B+4000、A+8000、AA+12000、S+16000
- 非標準級（一次性、自訂層、D–A、第N級、楷覆功N級、上位…、無、None 等）→ `priceDefault = null`；改造／技藝／修真／魔導書／專長一律 null。
- `effectivePrice = price || priceDefault` 逐列成立（null 才回退）。
- `priceDefault` / `effectivePrice` 只出現在 `sections[k].rows[j]`（遞迴掃描：其他位置 0 個）。
- `data/index` 的 2 個 JSON 未被加入這些欄位；`data/title` 內 2 份 `type=改造` 的檔案也沒被誤加 default（正確為 null）。

### 1.3 renderer

- `build/render_resource.py` 的 `render_levels()`：有 `price` 時照舊輸出 `.price`；`price` 空但 `effectivePrice` 非空時輸出 `<span class="price price-rule" title="原文未標此級價格；依規則預設價">…<small>（預設價）</small></span>`，CSS `.price-rule` 已定義。
- 全部 1,158 份樣張中 `.price price-rule` 共 **892** 個，恰等於「`price` 空且 `effectivePrice` 非空」的列數（855−134 + 95−11 + 596−509 = 721+84+87 = 892）。抽看內容（如血統 D 的 `D+600（預設價）`）正確。

### 1.4 發現

- **Risk（既有，非本次引入）**：`price` 欄雖「未改」，但並非全是原文價。稱號 600 列中 `price` 非空 509 列；其中 5 列屬 `死神稱號`（原文路徑失效，無法比對）；其餘 504 列中：
  - 268 列可在原文 blocks+strays 中找到；
  - **236 列找不到原句**：215 列等於該級預設價（例：`CO指揮官 B/A/AA` 的 B+4000/A+8000/AA+12000），另外 **21 列是 `CO指揮官` 的 D–A 列**，其 `price = "D+500／DD+1000／C+2000／B+3000"`（合併多級價格的摘要字串，非原文逐字）。
  - 影響：這些列的 `effectivePrice` 直接等於 `price`（不會用新 `priceDefault`），因此不會把標準級的數值算錯；但 `price` 的語義「原文價」對這 236 列不成立，搜尋卡 `price` 也會顯示該摘要字串。
  - 建議：若要維持「`price` = 原文逐字價」契約，應把這 236 列（至少 21 列合併價）改為 null 或另立 `priceText` 欄位；本次未動是正確的「不改原欄」做法，但需明確註記／另案處理。
- 其餘類型（血統 134／瞳術 11／改造 632 等）`price` 非空者全部可在原文找到，無此問題；技藝 4 列、修真 10 列、稱號 236 列為 `_fix_scope.py` 的 `price_fail`（修真多為 XP 價、技藝 4 列，屬既有其他議題）。

---

## ② 稱號：特性 level 對位（37）＋ special 原文（26）

### 2.1 特性 level 改動：37 個、15 檔，全部合理

- 由 HEAD→現況比對：**37** 個 feature 的 `level` 由 `None` 變成字串，分布 **15** 份稱號檔；無其他型別被改。
- 逐一驗證：每個被改 feature 的 `name` 在其文件中
  - 只被 **1 個** level row 的 traits 引用；
  - 該 row 的級別 = 新 level；
  - 同檔同名 feature 僅此 1 個；
  - 舊值皆為 `None`。
  → 反例 **0**（`unjustified 0`）。
- 例：`title_neo的傘劍術` 的 傘防／伺機／快速格擋 → C；`title_東方不敗` 的 刻苦訓練／明鏡止水／兵法大師 → A；`title_降龍十八掌` 的 剛柔並濟／英魂 → D。

### 2.2 trait 引用解析（新 renderer 邏輯）

對 168 份稱號、**1,196** 個 trait 引用，以 `(branch, level, name)`→`(None, level, name)`→同名唯一 fallback 的順序解析：

| 來源 | 數量 |
|---|---:|
| k1（branch+level+name）命中 | 1,116 |
| k2（level+name）命中 | 80 |
| featname fallback 命中 | **0** |
| 未解析 | **0** |

- 以 HEAD 資料、不開 fallback 重算：稱號未解析 **37** → 現在 **0**；其他型別 HEAD 未解析也是 0。故 37 個 level 修正已完全解決原缺口，新加的 `featname` fallback 目前是備援（未實際觸發），無害。
- `_fill_demo.py` 等以 `(branch,level,name)/(None,level,name)` 查特性者，現在也能直接命中這 37 個。

### 2.3 special：26 列改回原文，全部逐字通過

- 與 HEAD 比對：special 變更 **26** 列（`manual 10` + `auto 16`，與 brief 相符）：
  - 手動 10：FLAG A、化妝師 D、奇蹟劍士 D/B、牧師路線 B/A、精血養劍術 C、詠唱師 D、植物師 D→`''`、黑客 D→`''`。
  - 自動 16：FLAG D/C/B、一拳超人 D、兵聖 D、劍舞者 D、巫師路線 B/A、武僧路線 C、漫遊槍手 D、特工之路 D、福音傳道者 D、老惡棍 D、鬼畜戰士 D、魔法殺手 D、黑暗殺手 D。
- 全量：稱號（`type=稱號`）600 列中，special 非空 **84** 列 → 84 列 `text_ok` 全過（整串或逐段出現在原文 blocks+strays）；空/null 511 列；`死神稱號` 5 列因原文缺失無法比對（見未決）。
- 26 列新值全部可在原文找到，且都落在正確列標題之下。
- 取樣人工核對（原文定位）：
  - **FLAG A**（終極 FLAG 使用者）：原文 p25 標題後 p26–p28＝「可攜帶 8 個模因／加值上限 16／再贈送 2 個模因」→ 新值正確。順帶發現 `_special_fix_map.json` 原先把第 4 列（index 3）抓成技能區的「特殊：相同檢定是指…」（p65 附近，錯列），手動覆寫才修對，這個覆寫是必要的。
  - **植物師 D**：原文 p5「D 級：」後直接「技能樹」，**無特殊行** → `''` 正確。
  - **黑客 D**：原文 p7「D 級：」後直接技能樹，**無特殊行** → `''` 正確。
  - **奇蹟劍士 D**：原文 p8「特殊：由於沒有能量池，額外獲得一個特性」→ 正確（B 的「開啓技能樹，額外減少一個特性」亦在 p22 正確列）。
  - **化妝師 D**：原文 p10「特殊：由於沒有能量池，額外獲得 1 個特性。」→ 正確。
  - 自動抽驗 **一拳超人 D**（p20）、**兵聖 D**（p16）、**劍舞者 D**（p11）、**武僧路線 C**（p5）、**黑暗殺手 D**（p8）：皆為該列標題下的「特殊：」，不是其他技能/同字句誤抓。

### 2.4 發現（皆既有，非本次引入）

- **6 個 feature `text` 仍與原文不符**（`ttext_fail = 6`，全部在稱號；本次未改 `text`）：
  - 奇蹟劍士／百戰之軀（D）— 文字中混入 `##### 本能閃避` 等 Markdown 標題與相鄰特性內容
  - 小刀使／看破（C）
  - 華山劍派／因材施教（D）
  - 記憶獵人／記憶超載（B）
  - 遊戲主播／專業眼光（D）
  - 阿薩辛刺客／死亡切割（A）
  - 因此 brief 的「`text_ok` 全過」只對 **special** 成立；feature 文字仍有 6 個殘留，不宜寫成全面通過。
- **`死神稱號` 原文不可取得**：`source = work/experiment/v6/in/資源_稱號_戰士類_死神稱號.txt`，`Resource/.../index.html` 不存在；5 列（1 列 special 非空、11 個 feature）無法做原文比對。其 special `由於沒有技能樹，額外獲得1個特性` 未驗。
- **連帶資料變動（合理但需留意）**：因 feature.level 由 null 補上，索引中 37 張既有「特性」卡的
  - `id`：`…/feature/x/<name>/<j>` → `…/feature/<level>/<name>/<j>`
  - `level`：null → 該級
  - `price`：null → 該級稱號價（例 `C+2000`）
  - `anchor`（`f-{si}-{j}`）不變。
  - reader 搜尋結果連結是用 `resource_id + anchor` 組的（`script.js`），不是用卡片 `id`，所以導航不會壞；但若外部有任何快取／書籤指向舊卡 `id`，需知這 37 張已改名。

---

## ③ 等級列索引卡＋ `lv-{section}-{row}` 錨點

### 3.1 `data/index/items.json`

| 指標 | 結果 |
|---|---:|
| 卡片總數 | **18,471**（HEAD 15,831 + 2,640） |
| 有 `anchor` 的卡 | **17,441**（14,801 + 2,640） |
| 等級列卡 | **2,640** |
| 重複 `id` | **0** |
| 同資源重複 `anchor` | **0** |

等級列卡 by kind：血統 860、改造 643、稱號 600、技藝 246、修真 136、瞳術 95、魔導書 60（合計 2,640）；專長 342 列不建卡（既有專長卡），正確。

逐卡驗證 2,640 張（0 反例）：

- `id = {rid}/level/{si}-{j}`、`anchor = lv-{si}-{j}`，指向的 section 必為 `kind=levels`；
- `kind == category == 文件 type`、`name == 文件 name`、`level == row.level`、`price == effectivePrice || price`、`resource_id` 正確；
- `extra` 含 label／attributes／special／pool／trees／traits／text／summary（截斷處以 `…` 結尾），且僅在「`price` 空、`effectivePrice` 非空」時加「預設價」；標記與資料一致；
- 欄位齊全（14 欄）。

**獨立重建**：把 `build/build_item_index.py` 的 `OUT/OUT_MAP` 指到專案外暫存檔重跑 → 產生 18,471 卡，**解析後內容與現行 `items.json` 完全相同，位元組也完全相同**；`page_map.json` 亦完全相同（1,000 筆）。

### 3.2 樣張與錨點

- 1,158 份資源皆有對應樣張；`items.json` 全部 17,441 個 anchor 都能在對應樣張的 `id="…"` 找到，**missing 0**。
- 由 JSON 推得每個資源應有的 `lv-{si}-{j}`，與樣張中 `<article class="level-card" id="lv-…">` 逐份比對：**2,982 個 id、0 份不符、0 重複**。
  - 注意：HTML 中 `.level-card` 有 **2,982** 張（含專長 342 張也拿到 `lv-` id），但索引只建 **2,640** 張（排除專長）。brief 說「每張 .level-card 加 id…2,640 個」稍有語病；功能上無誤（專長的 `lv-` id 目前沒有索引卡指向，屬未使用錨點）。
- 樣張內無任何重複的 `id`（排除 `sec-` 動態 hash 與 `toast`）；`items_overview.html` 的 1,773 個項目錨點全部存在（bad 0），與 `work/_anchor_check.py` 的輸出一致（該腳本實跑：anchors 17,441／missing 0／dup 0／overview 1773 bad 0）。
- **新渲染**：對 `title_FLAG`、`title_300玩家`、`bloodline_Doom`、`title_古典盜賊訓練` 以 `render_resource.render()` 重新渲染到記憶體比對，正規化 `id="sec-<hash>"` 後與現行樣張**完全相同**，`lv-` id 順序亦相同。

### 3.3 `reader/script.js`

- `node --check reader/script.js` → exit 0。
- `kindRank` 已含 7 種等級列 kind（血統/改造/稱號/瞳術/修真/魔導書/技藝）皆 rank 1，與「資源」同級；`資源·*` 前綴仍走 rank 1；未知 kind 仍 9。無語法/排序回歸。
- 重現 `itemHay` 搜尋（token 全含、S2T 轉換與其餘邏輯同 JS）：

| 查詢 | 命中「該 kind」卡數 | 全部 kind 命中 |
|---|---:|---:|
| `D級 血統` | 血統 **174** | 495 |
| `D級 改造` | 改造 **115** | 364 |
| `D級 稱號` | 稱號 **164** | 356 |
| `D級 物品` | 物品 **371** | 523 |

與 brief 的 174/115/164/371 相符（brief 的數字是「該 kind」的數量，不是全部命中數）。

### 3.4 `reader/samples/index.html`

- 以 `build/make_samples_index.py` 指向專案外暫存檔重建 → 與現行檔**逐字相同**；1,132 張卡、皆唯一。
- 但其中 **2 個連結是壞的（既有，非本次）**：`specialty_劍擊 / 中華劍術.html`、`specialty_狼孩 / 人猿泰山.html`。成因：`make_samples_index.py` 產 `href="{d['id']}.html"` 時未把 `id` 內的 `/` 換成 `__`（實際樣張檔名是 `specialty_劍擊 __ 中華劍術.html` 等）；子資料連結（line 75）有做 `replace("/", "__")`，頁卡連結漏做。建議 `href` 也套 `d['id'].replace('/', '__')`。
- 另：`index.html` 的 lead 文案「稱號 168、改造 2、子資源 26、魔導書 pilot 3」是舊的硬編字串，與目前（改造 178、魔導書 20）不符，屬既有文宣落差。

---

## 4. 回歸

- `build/check_resource_json.py` 對全部 **1,158** 份資源 JSON（以 `check()` 逐檔執行，等同 CLI）：**0 bad**。
- `work/_fix_scope.py`：稱號 `special_fail` 0、`trait_fail` 0、`ttext_fail` 6（上述）、`price_fail` 236（上述）、`no_orig` 1（死神稱號）。其餘型別的 label/attributes/text 殘留如下（全部與 HEAD 相同，非本次引入，本次未深入覆核）：
  - 血統：label_fail 12
  - 改造：label_fail 46、text_fail 1
  - 稱號：label_fail 68、price_fail 236、ttext_fail 6
  - 修真：label_fail 117、price_fail 10、attributes_fail 16
  - 瞳術：label_fail 20、attributes_fail 9
  - 魔導書：label_fail 4、trait_fail 12
  - 技藝：price_fail 4
  （這些是 `text_ok` 的既有抽取落差，不在本次三項改動的驗收目標內，但若要宣稱「全資料原文對得上」，仍非 0。）

---

## 5. 未決事項／風險（既有，非本次引入；建議另案決策）

| # | 事項 | 影響 | 建議 |
|---|---|---|---|
| 1 | 稱號 `price` **236 列**非原文逐字（215 列等於預設價、21 列為 `CO指揮官` 合併 D–A 價） | `price`/`effectivePrice` 欄的「原文價」語義不純；但數值多與規則預設一致，不致算錯 | 決定是否把非逐字價改 null（由 `priceDefault`/`effectivePrice` 承接）或加 `priceText`/`priceSource` 標記 |
| 2 | 6 個稱號 feature `text` 逐字比對失敗（名單見 2.4） | 特性文字可能混入 Markdown 標題或摘要有缺；不影響本次 trait 對位 | 另案修 `text` 抽取，重跑 `_fix_scope.py` 確認 0 |
| 3 | `死神稱號` 原文路徑失效（5 列、11 特性） | 無法驗證其 special/text；`_fix_scope` 只能 skip | 找回來源或補 `Resource/.../index.html` |
| 4 | `reader/samples/index.html` 2 個壞連結（id 含 `/`） | 使用者點擊 404 | 修 `make_samples_index.py` 的頁卡 href 做 `/`→`__` 轉義 |
| 5 | brief 數字「2,640 個 `lv-` 錨點」 | 描述不精確：HTML 2,982 個（含專長 342），索引 2,640 張 | 僅需改文件／註記，程式無誤 |

---

## 6. 證據指令（皆唯讀）

```powershell
cd 'D:\Codex\UHTRPG rulebook'
$env:PYTHONIOENCODING='utf-8'

# HEAD 快照（寫到專案外）
git archive -o 'D:\Temp\r2\head_data.zip' --format=zip HEAD data
Expand-Archive 'D:\Temp\r2\head_data.zip' -DestinationPath 'D:\Temp\r2\head' -Force

# 全量 JSON 驗證（1158 檔；CLI 等價寫法）
python -X utf8 -c "import glob,importlib.util as u; s=u.spec_from_file_location('c','build/check_resource_json.py'); m=u.module_from_spec(s); s.loader.exec_module(m); fs=[p for p in glob.glob('data/*/*.json') if 'data/index' not in p.replace('\\','/')]; bad=[p for p in fs if m.check(p)[0]]; print(len(fs),'files bad',len(bad),bad[:3])"

# 範圍外殘留（special/text/price/trait 對原文）
python -X utf8 work/_fix_scope.py

# 錨點（items.json ↔ samples ↔ overview）
python -X utf8 work/_anchor_check.py

# JS 語法
node --check reader/script.js

# 本次自查腳本（專案外，不隨 repo 提交）
python -X utf8 D:\Temp\r2\analyze1.py   # HEAD↔現況全檔結構 diff；① 全量規則表/回退邏輯
python -X utf8 D:\Temp\r2\analyze2.py   # ② trait 解析、37 level 正當性、special text_ok、ttext
python -X utf8 D:\Temp\r2\analyze3.py   # price 出處、無原文來源、special 缺口探測
python -X utf8 D:\Temp\r2\analyze4.py   # ③ items.json 逐卡、錨點、重建、fresh render
python -X utf8 D:\Temp\r2\analyze5.py   # check_resource_json 全量、S2T、搜尋模擬、samples/index 重建
```

自查腳本的核心斷言：`priceDefault == 表[level]`、`effectivePrice == price or priceDefault`、trait 依 `(branch,level,name)`/`(None,level,name)`/唯一同名解析、`items.json` 解析記得全部卡片內容、`lv-{si}-{j}` 由 JSON sections 直接推導、`build_item_index.main()`/`make_samples_index.main()` 的 OUT 指到專案外重建後與現行比對。

---

## 7. 給維護者的簡短結論

三項改動的實作與資料都正確，可以提交；**沒有本次引入的 must-fix**。提交時建議在 commit message／CHANGELOG 明確記兩件事：

1. 37 張既有「特性」卡的 `id/level/price` 隨 feature.level 補值而變（`anchor` 不變，導航不受影響）。
2. 既有的 `price` 236 列非原文、6 個 feature text、`死神稱號` 缺來源、samples/index 2 個壞連結，屬另案待決，不要被「全數 PASS」掩蓋。
