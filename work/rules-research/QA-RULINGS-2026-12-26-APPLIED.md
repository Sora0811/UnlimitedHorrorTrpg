# QA 人工審核回執（2026-12-26）套用紀錄

依據：`D:\Codex\2026-12-26\new-chat\JSON-QA-ISSUES-v2.md`（Sora 已確認回執；原 QA 表在下方）。
套用工具：`build/apply_qa_rulings_2026_12_26.py`（可重跑）。Q06 未改 JSON。
裁定原則：依原規則保留，不解決原文自身問題；其他部分交返測試與 R2>R2F>R3。

## Q01＋Q04　犬神使（`data/title/title_犬神使.json`）

- 主體等級由「1 級～5 級」拆分並對應 D～S：**D＝第 1 級、C＝第 2 級、B＝第 3 級、A＝第 4 級、S＝第 5 級**；label 記「第 1 級」～「第 5 級」。
- 第 1 級列 犬神惡咒、犬神操作、追襲之犬；第 2 級 警戒之犬；第 3 級 詛咒之犬；第 4 級 撕咬之犬；第 5 級 僕役惡犬（5 級＝S，同一項、僅計一次）。
- 本體價依撰寫規則價表補：D+1000／C+2000／B+4000／A+8000／S+16000（原文未列價格）。
- 7 個特性全文回原文 `rule_digest.parse_blocks('資源/稱號/黑暗類/犬神使')`：犬神惡咒 231 字（含妖力/黑暗生物條件、三代直系後代、裂口女、解除限制）、犬神操作 77、追襲之犬 577、警戒之犬 451、詛咒之犬 823、撕咬之犬 197、僕役惡犬 358。

## Q02＋Q03　死神稱號（`data/title/title_死神稱號.json`）

- D 級「斬拳走鬼訓練」拆四分支：新增 `options`（title「斬拳走鬼訓練選擇」，`allowMulti:false`、`choose:1`，`rule` 引 p13「你從以下四項訓練中選擇一項並獲得之。」）；`traits:["斬拳走鬼訓練","提升雙特性——斬拳走鬼訓練"]`，benefits D 對應 p14 斬／p15 拳／p16 走／p17 鬼，C 對應 p25 斬／p26 拳／p27 走／p28 鬼。
- 特性全文補齊：D 斬拳走鬼訓練（p12–13 共通）、靈絡（p18）、靈力技能（p19）；C 提升雙特性（p24 共通）、刃禪修行（p29）、靈絡（p30）；B 斬魄刀（p36–41）、死霸裝（p42–48）；A 始解（p54–58）；AA 卍解（p65–71）＋ 額外獲得的1個特性（原文未具名）（p63）。
- 移除無原文依據的 S 佔位列（原 S+16000 可購買等級）；保留 D/C/B/A/AA 五級（AA＝第 5 級 T5）。
- AA「卍解（八特性）」與「由於沒有技能樹，額外獲得1個特性」**分列**（levels[].traits 兩項、features 兩項）；是否計入八特性依原文並列、不另裁決。
- 等級 label 修正：D 真央靈術院學員、C 見習死神、B 助勤席官、A 番隊副次、AA 死神隊長。

## Q05　九劍宗師（`data/title/title_九劍宗師.json`）

- 三分支照原文分列（`levels[].branch`、`features[].branch`、`skills[].branch` 九派）；頁面新增**分支切換列**（全部／軍道之劍／賢者之劍／天誅之劍），切換時只顯示該分支等級卡。
- D 級「準備招式」「所知架勢」六項（3 支×2 名）改回 `feature.level = "D"`＋`branch`，渲染器改以 **(branch, level, name)** 對應 → 六份詳述皆可到達，不再落「其他特性」。
- 各支各級 `special` 拆為 `gift`（贈送：免費獲得 N 個 D 級招式與 1 個 D 級架勢，或各級 1 個招式或架勢）與 `pick`（擇招：必須從指定流派中選擇）；頁面顯示為「贈送：…」「擇招：…」兩段。

## Q06　欺詐師

- 否決原提案；`data/title/title_欺詐師.json` 維持原狀（白鷺／紅鷺／黑鷺各級資料不動）。

## 渲染器／驗證器調整（配合回執）

- `build/render_resource.py`：
  - `options.traits`（字串陣列，未指定時相容舊資料＝`["呼吸法"]`）；options JS 依目標特性填 benefits。
  - 特性 lookup 改 (branch, level, name)；同名同級分支特性不再互蓋。
  - levels rows 支援 `pick`／`gift` 分列輸出（「贈送：」「擇招：」）。
  - levels 有多個 branch 時自動加分支切換列＋ JS `setBranch()`；level-card 加 `data-branch`。
- `build/check_resource_json.py`：levels rows 有 `pick` 或 `gift` 時可免 `special`。
- `data/SCHEMA.md`：補 `options.traits`、`levels[].pick/gift`、分支切換、branch-aware 特性對應。

## 驗證

- `python build/check_resource_json.py` 全站 **196 檔 PASS**（170 title＋26 child）。
- 重渲染全部頁面：`reader/samples/` 197 檔；item 索引 **3,778 張**（特性 1,242／技能 2,400／附屬 110／子資源 26）。
- 頁面檢查：死神稱號＝4 radio＋D/C tb-choice 四分支文字＋無 S 級卡；九劍宗師＝分支列＋15 張等級卡（data-branch）＋「贈送」15 段／「擇招」15 段＋無其他特性落單；犬神使＝D～S 五卡、第 1～5 級 label、犬神惡咒含「裂口女」全文。

## 追加（2026-12-26）：兩個回報問題

### 1. 死神稱號技能內文（確實缺失 → 已補回）

- 原因：`convert_title_reg.py` 從 REG §5 表轉技能，而死神 REG §5 只有「名稱／級／價格／段號／產生實體」五欄（無描述、效果欄）→ 53 項技能 `text`、`effect` 全為 null，頁面只看得到名稱與價格。 **技能內文是在轉換時丟失的，原文本就存在。**
- 現回原文 `work/experiment/v6/in/資源_稱號_戰士類_死神稱號.txt`（p79–p683）解析補回：
  - 動作、`dc`（啓動DC，52 項）、射程／範圍／目標／持續、`text`（描述）、`effect`（效果＋增幅 19 項）
  - `note`：詠唱文（12 項）、分類／武器基本屬性／靈力凝結／靈巧武器／武器適應性／特殊／描述詞等額外欄
  - 技能 `branch` 分 破道／縛道；補「鬼道總述」prose（p74–p77）
  - 驗證：53 項 text null 0、effect null 0；`check_resource_json` PASS；頁面 83,569 字（原 46,324）。
- 工具：`build/fix_shinigami_skills_jiujian_levels.py`。

### 2. 九劍宗師「跟著分支」的技能樹 → 改依等級重排（可）

- 原 9 個學校 skills section（鐵心／石龍／白鴉／漠風／鋼魂／暮日／虔心／虎爪／影手）合併為「九劍武術（依等級）」：`group_by:"level"` → 先 D→C→B→A→S 分組，各組之下再依流派（`branch_order`：鐵心／石龍／白鴉／漠風／鋼魂／暮日／虔心／虎爪／影手）。
- levels rows 加 `schools`（由各級 pick 解析）：軍道之劍 5（鋼魂、鐵心、石龍、虎爪、白鴉）／賢者之劍 6（漠風、鋼魂、暮日、影手、石龍、虎爪）／天誅之劍 3（虔心、石龍、白鴉）。
- 分支切換列按下某 branch：等級卡只顯示該分支，技能把 `.skill-branch` 篩到該分支 `schools`（＋共通）；按「全部」恢復全部。
- renderer：`render_skills` 支援 `group_by=level`；skill meta 加顯示「啓動DC」；`setBranch` 加 schools 過濾。SCHEMA 同步。
