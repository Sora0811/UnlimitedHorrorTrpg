# 魔導書 pilot（3 本）完成紀錄（2026-12-27）

下一批第一階段：魔導書 pilot 3 本（十三夜書、死靈之書、劍魔魔導書）→ `data/grimoire/grimoire_<名>.json`。

## 1. 新建工具與 Schema

- **`build/convert_grimoire_reg.py`**（type-aware 魔導書轉換器）：
  - 讀 REG `grimoire_<名>.md`（§1 身分/總描述/備註、§2 階級表、§3 特性清單、§4 附屬、§5 法術）→ `uhtrpg-resource/1` JSON。
  - **REG 段號 pN = `rule_digest.parse_blocks(source)` 的第 N 段**（已核對）；全文直接由 pN 取原文段落（§2 特殊 refs→levels text；§3 refs→feature text（去標題段）；§4 規格段號→attachment text；§5 refs→技能 blocks 以欄名標籤解析 text/effect/note/meta）。
  - 玩家向清理：頁碼/§/R\d\d/原文無此欄等 regex 移除；不輸出 §7。
  - `--only 名1,名2`、`--force`；已存在預設略過。
- **Schema 擴充**（`data/SCHEMA.md` 已記）：levels rows 可選 `attributes`／`bonus`（renderer 等級卡 marks「屬性：…」「基本加成：…」）；skills 可選 `power`／`profession`／`components`／`keywords`／`opposed`（renderer meta 顯示 威力值／專業／成分／關鍵詞／對抗）。
- **索引**：`build_item_index.py` 掃描 data/{title,child,grimoire,xiuzhen,doujutsu}；`make_samples_index.py` 同（new categories 排序在稱號後）。現 199 docs → **4,018 卡**（特性 1,251／技能 2,431／附屬 310／子資源 26）；samples index 173（170 title + 3 grimoire）。

## 2. Pilot 結果（3 檔，validate PASS、頁面已出）

| 書 | 產出 | levels | features | skills | attachments | prose | 頁長 |
|---|---|---:|---:|---:|---:|---:|---:|
| 十三夜書 | `grimoire_十三夜書.json` | 5 | 1 | 12 | 2 | 1 | 46,022 |
| 死靈之書 | `grimoire_死靈之書.json` | 3 | 4 | 13 | 9 | 0 | 53,991 |
| 劍魔魔導書 | `grimoire_劍魔魔導書.json` | 5 | 4 | 6 | 0 | 1 | 34,762 |

精修重點（各 report：`_PILOT_grimoire_十三夜書_report.md`、`_PILOT_grimoire_死靈之書_report.md`、`_PILOT_grimoire_劍魔魔導書_report.md`）：

- **十三夜書**：summary 補 p3 別名；prose = p5 全書規則＋p20 法術導言＋p21–24 名錄；levels D–A 每級僅該級原文（p6–7／p8–9／p10–11／p12–13，不重複 p5）；S 級 price=null（缺級）、text=null，traits 掛鬼械神（features 全文 p14–19）；attachments 去重鬼械神（features 已有）→ 2 件（長矛與歌唱骷髏 p71–72、哥布爾 p93）；12 條夜禮法術逐條對原文，text=原文描述全文、effect 僅原文 增幅（3 條）、note 開閉/準備/移植時間、meta 取施展時間/激活時間/花費/範圍/持續/威力值/專業/成分/關鍵字/對抗。
- **死靈之書**：trait↔feature 對齊：A 級「書魔使」→ feature/trait 同名 **「書魔使（本體：AL.AZIF）」**（B/A 魔術甲冑、S 鬼械神本已對上）；levels title 改 **「特性分級（原書無書本等級價）」**（B/A/S 三列、不造價）；attachments 9 件 ref 改規格段號；巴爾塞偃月刀／召喚拜亞基：effect 只留法術效果段落，武器/召喚物完整規格留在 attachments，note 指向附屬；13 條法術 meta 依原文重抽；text/effect 與原文一致。
- **劍魔魔導書**：prose p3–p9 全書規則 7 段；levels D/C/B/A（原文 p11/p13–15/p17/p19 + p7）＋S「缺級」text「劍魔魔導書無法提升至S級。」；features 4（D/B/A 劍魔、A 劍之精靈）全文字；skills 6 條 effect 全文；attachments 0（REG §4 無）；trait↔feature 4/4 對齊。
- 全部：玩家文字欄位內部痕跡 regex 0 命中（ref 溯源欄依既有慣例保留；renderer 標題右側小字 `.ref` 會顯示 — 與稱號頁一致，屬顯示政策）。
- 驗證：`check_resource_json.py` 3 PASS；`render_resource.py` 3 頁；`build_item_index.py`／`make_samples_index.py` 已重建。

## 3. 下一步

1. 魔導書其餘 **17 本**（21 REG − pilot 3 − 舊 `荷布的魔法作戰筆記_B`；`_B` 先比對/不轉；荷布主檔 `荷布的魔法作戰筆記` 是正檔）→ 跑 converter → 分批 agent 精修（同 pilot 清單：refs 全文、trait↔feature、meta、玩家文字衛生）。
2. 修真 17（pilot 體修／五行仙靈元法；自訂等級軸、attributes）。
3. 瞳術 30（pilot 寫輪眼／直死魔眼；27 新＋舊 3）。
4. 全庫 validate/render/index/reader 搜尋來源/線上驗證。
