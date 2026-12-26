# 下一批轉換計劃：魔導書 → 修真 → 瞳術

日期：2026-12-26（由 稱號收尾覆核後排定）
前提：這三類 **REG 已存在並走過 R1→R2/R2b→R2f→R3**（2026-12-17/18），但 **JSON 尚未產出**（`data/` 只有 title / child）。本計劃＝把三類 REG 轉成 `uhtrpg-resource/1` JSON＋玩家樣張＋index＋reader UI。

## 0. 現況（REG）

| 類型 | REG 檔 | §2 等級列 | §5 子資源列 | REG 特徵 |
|---|---:|---:|---:|---|
| 魔導書 | 21（20 本＋`荷布的魔法作戰筆記_B` 舊檔） | 106 | 242 | §5 欄位逐書不同（威力值／關鍵詞／專業／成分／對抗／施展時間／增幅・特殊・研發…）；§2 常無價格／特性，改有「特殊能力」文與「基本加成」；S 常「缺級」但有鬼械神 |
| 修真 | 17 | 139 | 208 | 自訂等級軸：九層／八層／十層／五級 D–S／自訂（拳修）／一次性無層；等級欄「淬體（第一層／D）」；屬性層（力量+2 修行加值…）；§3 級用「第一層」等 |
| 瞳術 | 30（27 新＋舊 3：十字眼／火眼金睛／鐳射眼） | 122 | 51 | 線性 D–S；§2 無屬性欄；§3 級 D–S；「永久瞳術固化」歸技藝不在此 30 |

REG 依據：`work/experiment/v6/reg/{doujutsu,grimoire,xiuzhen}_*.md`；R2/R2f/R3 紀錄：`R2B-REVIEW-*`、`R2F-CHANGELOG-*`、`R3-CHECK-*`。
舊檔注意：瞳術舊 3 檔與魔導書 `_B` 仍在 R3 標 WARN（五欄 §7 等體例差），轉換前先確認取新檔或一併整理。

## 1. Schema 擴充（轉換前先做）

1. **levels rows 擴充**（相容現有）：
   - `attributes`（字串；修真／需要的類型：原「屬性」欄）
   - `bonus`（字串；魔導書「基本加成」欄）
   - `sourceLevel` / `note`（原文特殊／缺級說明；例如魔導書 S 缺級）
   - 自訂等級軸：`level` 用於 key（建議 `第1層`… 或 D/C/B/A/S/SSS 原文級），`label` 放原文等級字串；section 可加 `level_order`（renderer 已支援给 group_by=level 的技能；levels 顯示可用 rows 次序）。
2. **skills meta 擴充**（魔導書／瞳術常駐）：
   - `power`（威力值）、`profession`（專業）、`components`（成分／成份）、`keywords`（關鍵詞／關鍵字）、`opposed`（對抗）、`castTime`→action；其他欄（增幅／特殊／研發）→`note` 或 effect 尾段（照稱號慣例）。
   - renderer skill meta 加顯示標籤：威力值／專業／成分／關鍵詞／對抗（沒值就省略）。
3. **玩家文字衛生**：新增 `build/audit_player_text.py`（本次稱號覆核教訓：166 處頁碼／§ 標記混進玩家欄位）；轉換輸出必須 0 命中（`p\d+`、`§`、`待裁定`、`原文疑誤`、`原文無此欄`、`R\d\d`、`段號`、`節錄`）。
4. **特性全文**：REG §3 原文節錄 ≤40 字 → 需由原文補全文（與稱號同法：`rule_digest.parse_blocks`＋agent；原文真的短的列白名單）。

## 2. 轉換器：`build/convert_resource_reg.py`（type-aware）

- 以 `build/convert_title_reg.py` 為基礎擴充 type profile：
  - **doujutsu**：§2 等級 D–S → levels；§3 → features；§5 技能（有 前提／動作／消耗／射程／目標／範圍／持續／描述／效果／段號／產生實體）→ skills；§1 總描述＋頁首特殊 → prose/notes（玩家向：不放 §7）。
  - **grimoire**：§2 特殊能力 → levels rows 的 text/special（逐級）；基本加成 → `bonus`；鬼械神等 §3 特性 → features；§5 各書不同欄位以「欄名→schema 欄位」對照表＋未知欄位落 `note`（保留原文欄名）；多表／續表合併（§5 每書可能有多個表頭）；「增幅／特殊／研發」併入 effect 或 note。
  - **xiuzhen**：等級軸 canonical 映射（層名／第N層／D–S／自訂），§2 屬性 → `attributes`＋`traits`、trees、special；§5 技能（武技／神通）可依 REG 章節分 section 或單一 section＋branch；§3 級（第一層…）對應 rows。
- 產出：`data/<type>/<slug>.json`（`data/title` 保留給稱號；或放 `data/doujutsu`、`data/grimoire`、`data/xiuzhen`），並更新 `build_item_index.py`、`make_samples_index.py`、reader 搜尋的 sources。
- 命名/ID：`type` 用 `瞳術`／`魔導書`／`修真`；id 用原文名；`source` 用 REG `- source:`。

## 3. QA 閘門（每批必過）

1. `check_resource_json.py` PASS（含新欄位 validator 支援）。
2. 數量對账（REG→JSON）：§2 列=levels rows、§3 列=features、§4 列=attachments、§5 列=skills items；0 漏 0 多；sections 次序保留。
3. Provenance：feature text / skill text/effect 可由原文 `parse_blocks` 追到；節錄殘留清單由 agent 逐條確認（原文真短者白名單）。
4. 玩家文字衛生 0 命中（上文 audit 腳本）。
5. Render：`render_resource.py` 全數成功；無頭 Edge 抽檢（含選項／分支／選級預覽如適用）；`build_item_index.py`、`make_samples_index.py` 重建；GitHub Pages 線上驗證。
6. 不動 REG 的 §6 算術（JSON 不呈現配點核算）；§7 待裁定／原文疑誤不入玩家文字。

## 4. 批次與順序（依指定：魔導書 → 修真 → 瞳術）

| 階段 | 內容 | 產出 |
|---|---|---|
| P1 魔導書 pilot | 3 本（建議 十三夜書、死靈之書、劍魔魔導書）校準 converter／schema／meta 顯示 | 3 JSON＋樣張 |
| P2 魔導書 batch | 其餘 17 本（20 本正檔；`_B` 舊檔先比對再決定是否保留）；agent 回原文補特殊能力／法術 text・effect | 20–21 JSON |
| P3 修真 pilot | 2 份（體修＝九層＋屬性層；五行仙靈元法＝D–S 五級）校準自訂等級軸 | 2 JSON |
| P4 修真 batch | 其餘 15 份（含拳修自訂軸、大鵬十層、一次性的 一念斬三生） | 17 JSON |
| P5 瞳術 pilot | 2 份（寫輪眼＝線性＋研發；直死魔眼） | 2 JSON |
| P6 瞳術 batch | 其餘 28 份（27 新＋舊 3） | 30 JSON |
| P7 整合 | 全庫 validate/render/index/reader 搜尋來源/線上驗證 | items 索引＋samples |

Agent 切分（轉換後全文補齊階段）：
- 魔導書 20 本：3 個 agent（約 7／7／6 本；每本 242 條法術總量，注意 §5 逐書欄位差）
- 修真 17：2 個 agent（9／8）
- 瞳術 30：3 個 agent（10／10／10；舊 3 檔一併）
- 每批後主線：validate → render → audit_player_text → index → 線上抽驗。

## 5. 風險與備註

- **魔導書最高風險**：§5 欄位逐書不同、特殊能力在 §2 的「特殊」欄、S 缺級／鬼械神語意登錄；pilot 需逐欄對照。
- **修真自訂等級軸**：`level` key 設計（層名 vs 第N層 vs 原文級）會影響 features 對應與顯示排序；pilot 先定案（建議 level=`第1層`… 供排序，label=原文；標準 D–S 沿用）。
- **瞳術**：30 檔但 §5 只 51 條；3 舊檔體例差需一併處理。
- **時間**：以稱號經驗（168 檔＋全文補齊＋QA 多輪），三類合計 68 檔 + 501 子資源列，估 pilot 後每類 1–2 工作天（agent 並行）。
