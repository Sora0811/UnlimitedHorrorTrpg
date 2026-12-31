# R2 覆核（2027-01-01）：剩餘四項修補（稱號 price、6 feature text、死神稱號原文、uid/samples index）

專案：`D:\Codex\UHTRPG rulebook`（Windows；`$env:PYTHONIOENCODING='utf-8'`）。
請**獨立覆核**（自己抽樣／全量重算，不信下方自述），結果寫入 `work/rules-research/_FIX2027_R2_REVIEW.md`（PASS/FAIL、每項發現、證據指令），只讀資料（除 review 檔外不寫）。
原文真值＝`Resource/<source>/index.html`（`build/rule_digest.py` 的 `parse_blocks`／`parse_strays`；NFKC＋去空白小寫正規化比較）。基線 commit：`c7e2a8d7`（改動前）；本次改動尚未 commit。

## 本次改動
### A. 稱號 price 非原文（236→0）＋ priceSource
- 稱號 215 列 `price` 原為規則預設價填入（如 D+1000/C+2000/B+4000/A+8000/AA+12000/S+16000），原文無此句 → 改為 `price=null`（由 `priceDefault` 承接，`effectivePrice` 值不變）。
- CO指揮官 21 列 `D–A`（CO 風格）`price` 原為「D+500／DD+1000／C+2000／B+3000」→ 改成原文逐字片段「D+500 ， DD+1000 ， C+2000 ， B+3000」（原文句：購買價格按等級依次爲： D+500 ， DD+1000 ， C+2000 ， B+3000）。
- 全部 2,982 levels rows 新增 `priceSource`：`原文`（1438）／`規則預設`（1107）／`整理`（14）／null（423）；`effectivePrice = price or priceDefault` 重算（非 null 仍 2,559）。
  - `整理` 14 列＝修真 10（北辰斬仙雷法／大鵬逍遙訣的 7XP/14XP/…，原文為「第二層： [7]XP」格式）＋技藝 4（杯弓蛇影箭 D/C/B/A，原文「D 級： +1000」→ 整理成 D+1000）。
- `work/_fix_scope.py` 預期：title price_fail 0；xiuzhen price_fail 10、jiyi 4（皆 priceSource=整理）。
### B. 6 個稱號 feature text 回原文
- 奇蹟劍士「百戰之軀」、小刀使「看破」、華山劍派「因材施教」、記憶獵人「記憶超載」、遊戲主播「專業眼光」、阿薩辛刺客「死亡切割」：原 JSON text 曾混入後續特性（含 `#####` 小標）、加 `- ` 項目符號、或贅 `---`；已用原文 blocks 重組（首段去「名稱：」前綴、段與段間 `\n\n`、原樣保留原文列表與標點）。
- 預期 title ttext_fail 0（ttext_n 1216 全過）。
### C. 死神稱號（#3）
- `source`：`work/experiment/v6/in/資源_稱號_戰士類_死神稱號.txt` → `資源/稱號/戰士類/死神稱號`（`Resource/資源/稱號/戰士類/死神稱號/index.html` 存在且可解析）。
- `oncePrice`：「無（原文未標一次性；各級另列價格，第一級 D+1000）」→ null。
- C/B/A 列 `pool`：「—（D 級已開）」→ null（原文 C/B/A 無能量池行；D 有「能量池：靈力」）。
- AA 列 traits 與 features：移除假特性「額外獲得的1個特性（原文未具名）」（原文 AA「特性：卍解（八特性）」只列卍解）→ feature 總數 6042→6041，index 卡 18,471→18,470。
- notes[0] 同步更新（移除「假特性分列並列」字樣）。
### D. samples index（#3）
- `build/make_samples_index.py`：頁卡 href 改 `d['id'].replace('/', '__')`（修 2 個既有壞連結 `specialty_劍擊 / 中華劍術`、`specialty_狼孩 / 人猿泰山`）；lead 文案改動態計數（血統 216、改造 178、稱號 168、瞳術 30、修真 17、魔導書 20、技藝 209、物品 103、能量池 61、專長 130，共 1132 份）。
- 預期：samples/index.html 內 1,159 個 `.html` 連結全部存在（0 missing）。
### E. #4 穩定識別
- `build/build_item_index.py`：每張卡新增 `uid = resource_id + '#' + (anchor or id)`（18,470 卡皆有、全唯一）。
- 新增 `data/index/feature_id_map_2026-12-31.json`：37 個 2026-12-31 feature.level 補值造成的特性卡 id 舊→新對照（含 uid/anchor）。
### F. 重建
- 全 1,158 樣張重渲染（另死神稱號改 notes 後再渲染一次）、index 重建（18,470 卡、anchor 17,440）、overview、samples index、id map。

## 請覆核
1. **A**：title price 改動是否恰好 215 列（=預設價且非原文）＋21 列 CO（值確為原文片段、可逐字尋得）；有無誤改其他列/型別；`priceSource` 全 2,982 列分類是否正確（原文／規則預設／整理／null）、`effectivePrice` 是否仍 2,559 且值正確；title price_fail 是否 0、xiuzhen/jiyi 是否只餘「整理」14。
2. **B**：6 個 feature text 是否逐段＝原文（首段去前綴、其餘原樣、段間 `\n\n`）；有無殘留 `#####`、`- ` 項目符號、`---`；全 title ttext_fail 0。抽核每一個（共 6 個）。
3. **C**：死神稱號欄位修正是否合理（source/oncePrice/pool/trait/feature/notes）；用原文重算：稱號 rows 的 label/attributes/price/special/text/traits/features text 是否 0 不符；`Resource` 解析 now 成功（_fix_scope no_orig 0）；移除假特性後 index/anchor 是否一致（無缺錨點）。
4. **D**：samples index 1,159 連結是否 0 missing（含先前 2 壞連結）；lead 動態計數是否與資料一致。
5. **E**：uid 是否 18,470 全有且唯一；37 對照表是否正確（舊 id 為 `/feature/x/`、新 id `/feature/<級>/`，且對到現行卡）；`anchor` 未變。
6. **F／回歸**：check_resource_json 1,158 檔 0 bad；`work/_anchor_check.py`（anchors 17,440、missing 0、dup 0、overview 1773 bad 0）；`page_map.json` 1,000；搜尋模擬（用 `_s2t_pairs.txt`）「D級 血統」「D級 改造」「D級 稱號」「D級 物品」仍正常；全量重建是否可重現（若有疑慮）。
7. 指出任何 FAIL／風險／本次未處理（例如：其他約 15 檔仍有「（原文 pXX…）」內部註記外洩在 pool/trees/oncePrice/name 等玩家欄位、稱號 label 68 等既有落差、23 檔 notes 非空）。

可用腳本：`work/_fix_leftover_2027.py`、`work/_fix_scope.py`、`work/_feature_id_map.py`、`work/_anchor_check.py`、`work/_special_fix2.py`、`work/_online_check_123.py`（後者為線上檢查，別跑網路）。
