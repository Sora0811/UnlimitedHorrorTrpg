# 技藝 J2 獨立覆核報告（RJ2，18 檔）

- 範圍：`_JIYI_BATCHES.md` J2 18 檔（BGM → 萬智牌關鍵詞能力組）；僅處理本批 JSON、render 後 samples、本報告與臨時腳本。
- 方法：自寫 `_rj2_audit.py`、`_rj2_dump.py`（收尾已刪），不沿用 writer self-check。逐檔 `R.parse_blocks('資源/技藝/其他能力/'+rel)`＋`R.parse_strays`；所有欄位切段回查原文子串（容許欄位前綴與段內換行→單空格）；逐 block 覆蓋；trait↔feature／rank／重名／必填；skills meta 標籤在原技能區段內定位；全 JSON 玩家 regex／ref／notes。另人工抽看 BGM、一次性能力合集、丹特麗安的書架、心象世界、能量池強化、獻祭、升格之路、萬智牌關鍵詞能力組。

## 總結

| 項目 | 結果 |
|---|---|
| `check_resource_json.py` | PASS 18/18（bad 0） |
| `render_resource.py` | rendered 18/18（samples 已更新） |
| 原文保真 | PASS 18/18；非原文規則文字 **0**；35 段僅段內換行併單空格（已披露） |
| 原文覆蓋 | PASS 18/18；934 blocks＋0 strays；35 個「複合標頭行」旗標皆已分入欄位，無實質漏段 |
| 結構 | PASS 18/18；orphan 0、rank mismatch 0、same-name 重複 0、空 feature text 0、必填缺漏 0 |
| 玩家衛生 | PASS 18/18；regex 0、`ref` 0、`notes` 全 `[]` |
| 計數 | levels 4、traits/features 3/3、skills 97、attachments 2、prose 9 |
| 確認問題 | **1（已修）**；未修爭議/取捨 6 |

## 已修（確認錯誤）

1. **`jiyi_一次性能力合集` —「現實拆分法」`prerequisite` 為 `"無"`**
   - 原文 b16：`前提：無`。
   - `_JIYI_COMMON_BRIEF.md` 明定 `prerequisite` 的「無」→ `null`。原 JSON 保留字串 `"無"`，與規格不符（同批其餘 prerequisite 無此殘留）。
   - 最小修正：`"prerequisite": "無"` → `null`；未改其他欄位/原文。
   - 修後重跑：全量稽核非原文 0、`check` 18/18 PASS、`render` 18/18。

## 覆蓋旗標（35；均非漏段）

`_rj2_audit.py` 以「整行」檢查時，35 個 block 行因原文把名稱/價格/級別/備註合在同段而未整行命中；逐個核對後均為欄位拆分或結構標題：

| 檔案 | 數 | 內容 |
|---|---:|---|
| BGM | 2 | b1 頁題「技藝――BGM（背景音樂）」→ 名單 name `BGM`；b4 特性列 → levels.traits 三項 |
| 一次性能力合集 | 9 | 名稱＋價格/備註（b268 死神、b308 貞潔、b313 浮游、b316 切嗣、b345 鬼醫、b360 蓄力、b366 共鳴、b373 自爆、b377 黑子）→ name/price/note/level |
| 冥星紋身 | 1 | b17 `十臂聖子 D ＋ 400` → name/price |
| 升格之路 | 1 | b1 `升格之路 C+2000` → name/oncePrice |
| 只爲你一人的世界 | 2 | b1 名稱＋價；b26 特殊技能名＋支線等級 S → name/price/level |
| 基礎技藝 | 6 | b7/b10/b13/b16/b28/b33 名稱＋價 → name/price |
| 多重腦域分割 | 4 | b1/b5/b8/b11 名稱＋價 → name/price |
| 換裝空間 | 2 | b1 名稱＋價；b14 `增幅：` ＋子技藝名＋價 → 主技能／第二技能 |
| 生命強化 | 4 | b1/b3/b6/b9 名稱＋價 → name/price |
| 能量池強化 | 4 | b3/b5/b7/b9 編號＋名稱＋價 → name/price（編號屬結構） |

## 未修疑點／表示取捨

1. **能量池強化（前提表示）**：原文 b2「必須擁有前一級的強化纔可以購買後一級的強化。」目前完整保留在 prose，四個 skill 的 `prerequisite` 為 null；各 skill 內文也自述「已接受 D/C/B 級強化的能量」。是否再填各 skill.prerequisite 屬體例選擇，不涉漏字，未改。
2. **丹特麗安的書架（附屬物分類）**：三本幻書（20xp）與「史爾特的災厄之杖」（C+2000）放入 `skills` 而非 `attachments`。原文未標「道具/分類」，且各有價格與效能；skills 可承載其獨立價格，attachments 則只能整體入 text。維持現狀，列供 parent 統一體例。
3. **BGM（BGM 特性含動作）**：原文特性列明「絕對唯一，BGM，調音師」，故 BGM 本體列 features，雖然內文有動作/消耗；與 traits→features 一致，未改。
4. **一次性能力合集（主動段）**：`身心相印` 等原文用「主動：…」而無「效果：」標籤，該等段現留在 skill.text；內容完整、無漏，只是 text/effect 分界取捨，未改。
5. **一次性能力合集（自爆前言）**：b371–372 位於 b373「自爆」標題前，語意指向自爆，已併入自爆 text；b373 的限定語入 note。視為合理，未改。
6. **原文字形保留**：`煙霧`、`但 不限於`、`設法`、全形價格、`===` 等原字樣均照保留；35 段換行合併單空格屬共同指示允許例外。

## 每檔結果

| id | blocks | levels/features/skills/attachments/prose | 保真 | 覆蓋 | 結構 | 衛生 |
|---|---:|---|---|---|---|---|
| jiyi_BGM | 37 | 1/3/0/2/1 | PASS | PASS（2 複合） | PASS | PASS |
| jiyi_一次性能力合集 | 397 | 0/0/38/0/0 | PASS（修後） | PASS（9 複合） | PASS | PASS |
| jiyi_丹特麗安的書架 | 104 | 3/0/4/0/2 | PASS | PASS | PASS | PASS |
| jiyi_六法聚合法 | 13 | 0/0/1/0/0 | PASS | PASS | PASS | PASS |
| jiyi_冥星紋身 | 22 | 0/0/3/0/1 | PASS | PASS（1 複合） | PASS | PASS |
| jiyi_剛達爾夫之契 | 17 | 0/0/1/0/0 | PASS | PASS | PASS | PASS |
| jiyi_升格之路 | 15 | 0/0/2/0/1 | PASS | PASS（1 複合） | PASS | PASS |
| jiyi_只爲你一人的世界 | 28 | 0/0/2/0/0 | PASS | PASS（2 複合） | PASS | PASS |
| jiyi_基礎技藝 | 35 | 0/0/8/0/1 | PASS | PASS（6 複合） | PASS | PASS |
| jiyi_多重腦域分割 | 13 | 0/0/4/0/0 | PASS | PASS（4 複合） | PASS | PASS |
| jiyi_夢境與現實的詛咒 | 26 | 0/0/1/0/0 | PASS | PASS | PASS | PASS |
| jiyi_心象世界 | 58 | 0/0/4/0/1 | PASS | PASS | PASS | PASS |
| jiyi_我要這智力有何用！ | 12 | 0/0/1/0/0 | PASS | PASS | PASS | PASS |
| jiyi_換裝空間 | 16 | 0/0/2/0/0 | PASS | PASS（2 複合） | PASS | PASS |
| jiyi_獻祭 | 19 | 0/0/1/0/0 | PASS | PASS | PASS | PASS |
| jiyi_生命強化 | 11 | 0/0/4/0/0 | PASS | PASS（4 複合） | PASS | PASS |
| jiyi_能量池強化 | 10 | 0/0/4/0/1 | PASS | PASS（4 複合） | PASS | PASS |
| jiyi_萬智牌關鍵詞能力組 | 101 | 0/0/17/0/1 | PASS | PASS | PASS | PASS |

## 高風險人工抽看結論

- **一次性能力合集**：397 blocks 對 38 skills；逐技能核對名稱/價格/前置/動作/能耗/射程/範圍/目標/持續/描述/效果/備註邊界。p130（氣氛破壞者）、p151（你並不勇敢）多欄併段已按欄位拆；p371–372 併入自爆合理；無下一技能標題被吞入。僅修「現實拆分法」prerequisite。
- **萬智牌關鍵詞能力組**：17 關鍵詞完整；「超載」p24 名稱/價格/動作/效果同段已拆，效果內射程/目標/範圍是被附結技能變更條目，保留 effect 正確；升級段在 effect；無誤吃。
- **BGM**：1 level＋3 traits↔3 features 全對；BGM 三種效果、自身演奏 prose、2 個道具附件皆覆蓋；rank 全 `無` 且一致。
- **丹特麗安的書架**：D/C/B 等級價與三本幻書、災厄之杖全覆蓋；價/背景/規則無漏。物品放 skills 僅列體例疑點。
- **心象世界**：D/C/B/A 四階 skills，B 階六 meta（能耗/動作/範圍/目標/射程/持續）與原文對應；前言 prose、前提置頂正確。
- **能量池強化／獻祭／升格之路**：整體覆蓋完整；獻祭 b4 前綴已去、升格 mutually-exclusive 規則在 prose；能量池全域前置列疑點。
- **其他 11 檔**：逐段回查與結構驗證通過，無確認錯誤。

## 驗證（修正後）

- 全量自寫稽核：934 blocks／0 strays；玩家非原文 0；trait↔feature orphan 0；rank mismatch 0；duplicate 0；empty feature 0；required missing 0；regex 0；ref 0；notes [] 18/18；prerequisite 無殘留 0。
- `python build/check_resource_json.py <18 files>` → PASS 18、bad 0。
- `python build/render_resource.py <18 files>` → rendered 18（samples 全部更新）。
- 抽看 8 高風險檔及相關邊界；未改其他批次、scripts、索引或站點檔；`_rj2_*` 臨時腳本已清理。
