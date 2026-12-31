# R2 覆核：①priceDefault/effectivePrice ②稱號特性對位＋special 原文 ③等級列索引卡＋lv- 錨點

專案：`D:\Codex\UHTRPG rulebook`（Windows，Python：`python`，`$env:PYTHONIOENCODING='utf-8'`）。
請**獨立覆核**（不要信下方自述，自己抽樣／全量驗），把結果寫到 `work/rules-research/_FIX123_R2_REVIEW.md`（PASS/FAIL、每項發現、證據指令），並在最終訊息回報摘要。**只讀不寫資料**（除了那份 review 檔）。

## 背景
資料 `data/*/*.json`（1,158 檔，uhtrpg-resource/1；`data/index/` 不是資源）；原文＝`Resource/<source>/index.html`（`build/rule_digest.py` 的 `parse_blocks(path)`／`parse_strays(path)`）；舊轉檔 `md-v2/` 不可當真值。
規則書預設價（`reader/規則/遊戲玩法/主神空間/index.html`）：
- 血統：若無特殊說明 D+600/C+1200/B+3600/A+7200/AA+10800/S+14400
- 瞳術：價格一般與同級血統一樣
- 稱號：若無特殊說明 D+1000/C+2000/B+4000/A+8000/AA+12000/S+16000
- 改造：無預設條文

## 本次改動（commit 前工作樹）
### ① priceDefault／effectivePrice（全部 11 類的 levels rows，2,982 列）
- 每列新增：`priceDefault`（規則預設價，無→null）、`effectivePrice`（＝原 `price`，原價 null 才用 `priceDefault`）。
- `price` 欄**未改**（原文價）；血統/稱號/瞳術標準級（D/C/B/A/AA/S）才有 `priceDefault`；非標準級（一次性、自訂層、D–A、第N級、無…）→ null。
- 統計：血統 rows 860（price 134、default 815、eff 855）；瞳術 95（price 11、default 93、eff 95）；稱號 600（price 509、default 570、eff 596）；改造 643（price 632、eff 632）；技藝 246（price 245）；修真 136（price 136）；魔導書 60；專長 342。合計 priceDefault 1,478、effectivePrice 2,559。
- renderer（`build/render_resource.py`）：level-card 無原文價但有 effectivePrice 時顯示 `<span class="price price-rule">D+600<small>（預設價）</small></span>`（title 提示「原文未標此級價格；依規則預設價」），CSS `.price-rule`。
### ② 稱號
- 特性對位：稱號 37 個 trait 引用（15 檔）原本因為 feature 的 `level` 是 null 而配不到；已把這些 feature 的 `level` 設為引用它的那一個列級（`feat_level_fixed` 37）；renderer 另加 featname fallback（同名 feature 唯一時）。
- special：稱號列 26 個 special 原本與原文不符（多是「+1 特性（…）」改寫摘要）；已改回原文：手動 10 個（FLAG A、化妝師 D、奇蹟劍士 D/B、牧師路線 B/A、精血養劍術 C、詠唱師 D、植物師 D→''、黑客 D→''〔原文無特殊〕），自動 16 個（FLAG D/C/B、一拳超人 D、兵聖 D、劍舞者 D、巫師路線 B/A、武僧路線 C、漫遊槍手 D、特工之路 D、福音傳道者 D、老惡棍 D、鬼畜戰士 D、魔法殺手 D、黑暗殺手 D）。
- 驗收（自述）：對原文 `text_ok` 全過、trait unresolved 0（原 37）。
### ③ 等級列索引卡＋錨點
- 每張 `.level-card` 加 `id="lv-{section_index}-{row_index}"`（`render_levels` 用 `_i`；2,640 個，排除專長）。
- `build/build_item_index.py` 新增等級列卡：kind＝type（血統/改造/稱號/瞳術/修真/魔導書/技藝），`anchor=lv-{si}-{j}`、`level`、`price=effectivePrice`、`extra` 含 label/attributes/special/pool/trees/traits/text +「預設價」標記，summary 取 label/text/special。專長不重複（已有專長卡）。
- index：cards 15,831→18,471；有 anchor 17,441（14,801+2,640）。`reader/script.js` kindRank 加入 7 種 row kind（rank 1，與資源卡同級）。
- 自述驗收：`work/_anchor_check.py` 0 missing/0 dup/overview 0 bad；模擬搜尋「D級 血統」→ 血統 174、『D級 改造』→ 改造 115、『D級 稱號』→ 稱號 164、『D級 物品』→ 物品 371。

## 請覆核（重點）
1. **①**：抽血統/稱號/瞳術/改造各 ≥10 檔，對原文核對：`price` 未變、`priceDefault` 值符合上面規則表、只給標準級、`effectivePrice` 邏輯正確；非標準級（一次性/自訂層/D–A/第N級）確實 null。並確認沒有型別以外的檔案（`data/index` 除外）被誤加。
2. **②**：全量驗：稱號 rows 的 trait 引用是否都已能配到（level+branch 對位）、feature `level` 改動是否 37 個且合理（唯一引用）、有無誤改其他型別；稱號 `special` 全量對原文（`text_ok`：整串或逐段在原文 blocks+strays 中）應 0 不符；抽 5 個 manual（含 FLAG A、植物師 D 空、奇蹟劍士 D）、5 個 auto 看語意是否真的是該列的特殊（不是別處抓來的同字句）。
3. **③**：`reader/samples/*.html` 抽 ≥10 檔（含一次新渲染）確認 `.level-card` id 與 JSON/index anchor 對上；全量 anchor 解析（可跑 `work/_anchor_check.py` 並自行抽驗）；`data/index/items.json` 卡數/kind/level/price/anchor 正確、無重複 id；`reader/script.js` 改動語法（`node --check`）與 kindRank、搜尋模擬合理；有無規則被破壞（eg. 舊卡 id/欄位沒變）。
4. **回歸**：`python build/check_resource_json.py <每目錄全部檔案>` 應 0 bad（可抽 2-3 目錄或全跑）；`reader/samples/index.html` 重新產生後標題數、頁數正常；搜尋模擬（用 `_s2t_pairs.txt`）「D級 血統」等。
5. 指出任何 **FAIL / 風險 / 未做**（例如：特性文 `ttext` 仍有 6 個與原文不符、稱號 price 236 列 default-filled 仍混在 `price` 欄等——是否應處理或註記）。

可用腳本：`work/_fix_scope.py`（全型別／全級別欄位對原文）、`work/_special_extract.py`、`work/_special_fix2.py`、`work/_special_dump.txt`、`work/_fill_demo.py`、`work/_anchor_check.py`、`work/_searchtest2.py`。自查用指令請自行組合。
