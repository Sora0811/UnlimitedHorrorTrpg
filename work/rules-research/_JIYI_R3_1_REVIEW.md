# 技藝 J1–J3 第三輪覆核（R3-1）

- 日期：2026-12-29。範圍：`_JIYI_BATCHES.md` J1（17）、J2（18）、J3（20），共 **55 檔**；只讀原文 `R.parse_blocks('資源/技藝/'+rel)`＋`R.parse_strays`，自寫臨時腳本全量重驗（不沿用他人腳本）。
- **RESULT: ok — 55/55 PASS；確認錯誤 0（已修 0）；新問題 0；R2 修正 2 項全數到位。**

## 一、總結

| 批次 | 檔數 | blocks+strays | levels/features/skills/prose | 保真 | 覆蓋 | 結構 | 衛生 |
|---|---:|---:|---|---|---|---|---|
| J1 | 17 | 927+1 | 10/3/112/18 | PASS | PASS | PASS | PASS |
| J2 | 18 | 934+0 | 4/3/97/9 | PASS | PASS | PASS | PASS |
| J3 | 20 | 1272+2 | 5/3/124/19 | PASS | PASS | PASS | PASS |
| **合計** | **55** | **3133+3** | **19/9/333/46** | **55/55** | **55/55** | **55/55** | **55/55** |

- `python build/check_resource_json.py`（55 檔）：**PASS 55，bad 0**。
- `python build/render_resource.py`（55 檔）：**rendered 55**（`reader/samples/jiyi_*.html` 已同步）。
- 全量自寫稽核：原文保真 PASS 55；覆蓋 PASS 55；orphan/rank mismatch 0；同名重複 0；features text 非空 55/55；玩家 regex 0；`ref` 0；`notes=[]` 55/55。
- 未修改任何 JSON；僅重 render 55 個 samples。

## 二、R2 修正驗證（逐項）

1. **J2 `jiyi_一次性能力合集`／現實拆分法 `prerequisite`**：現值 `null`（原 `"無"` 已移除），`level=C`、`price=C+1000` 與原文一致；全 209 檔無 `"無"`/`"无"` 殘留。原文 `前提：無` 的內容依規格以 null 表示。**通過**。
2. **J3 `jiyi_六脈神劍`／少衝劍 `effect` 殘留「左手劍 :」**：`effect` 現止於「…上限是內力等級。」，不含「左手劍 :」；商陽／關衝／少澤三劍 `branch="左手劍"`、少商／中衝／少衝 `branch="右手劍"`，欄位承接未受影響；全文子串回查 PASS。**通過**。
3. **J1（RJ1 0 修）**：全量重驗 17/17 PASS，無待修項、無回歸。**通過**。

## 三、全量腳本結果

- **原文保真**：summary、levels（label/price/pool/trees/traits/text/special）、features、skills（name/price/meta/text/effect/note/prerequisite）、prose 全部切段，去欄位前綴並容許段內換行／CRLF 合併為單空格後回查原文 blocks/strays：**非原文文字 0**。唯一機器旗標為 `jiyi_杯弓蛇影箭` 的 `price`（原原文「D 級： +1000」，JSON 價欄作 `D+1000`）——屬「等級＋價格」的結構性定價正規化，`label` 保留原文整句，R2 已接受，本次不改（見灰色）。
- **原文覆蓋**：3133 blocks＋3 strays 全有去處。腳本逐行比對命中的「缺行」全數為結構性拆分：`名稱＋價格` 同段（拆入 name/price）、純欄位標題（`效果：`／`描述：`／`技能樹：`／`專業：` 空欄）、特性列拆分（止戈流、BGM、饕餮盛宴）、等級標題（`D級：`、`二級咒字， C1000`）、分組標籤（六脈「右手劍 :」「左手劍 :」→branch）、`價格；` 半角分號前綴（藥王經）、頁名/標題（`無明神風流・技藝`、`技藝――翎羽山莊典籍`、`技藝――BGM（背景音樂）` 等）。逐類核對後**無實質漏段**；3 strays（瘋狂的子彈 1、言葉無限欺 1、現代魔法 1）均已吸收。
- **結構**：check 55/55；levels rows 必填齊；traits↔features 僅止戈流 3/3、BGM 3/3，name/level/rank 全對、雙向 orphan 0；饕餮盛宴 2 features、謀略之印 1 feature 無對應 levels traits（屬可接受 extra feature，非 orphan）；同 name/level/branch 重複 0；features text 全非空；skills meta 欄位在原文定位正常。
- **玩家向衛生**：regex `§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄` 0；`ref` 0；`notes []`。

## 四、高風險人工抽看（結構＋關鍵內容）

- **一次性能力合集**（397 blocks／38 skills）：現實拆分法修後正確；主動型技能（光暈推進、身心相印、月衣等）`effect` 為空但規則全文在 `text`，無漏字；價格含全形／`分`／`XP` 照錄；名稱＋價格同段者已拆。未見下一技能標題被吞。
- **霸氣**：9 skills＝武裝色 D/C/B/A、見聞色 D/C/B/A、霸王色 S；`branch` 為流派名、meta 對應原文；見聞色 D 的原文「武裝色」誤字照留；3 流派說明入 prose 4 段。
- **六脈神劍**：8 skills（base＋右 3＋左 3＋雙手發劍）；branch、B+2000、雙手發劍無價欄皆與原文一致。
- **三球法術**：12 skills（三球法術＋元素祈喚＋奧術寶典 10 法術）＋2 prose；強襲颶風等原無射程者 range=null。
- **哈利波特**：18 個標價法術 skills＋2 prose（其他備選咒語／常用咒語篇）；300 blocks 全覆蓋。
- **元素論**：4 skills；level=S／price=SS+20000 的原文矛盾並存；`天外天` effect「未完成」照留；4 個空 `專業：` → null。
- **止戈流**：1 levels（B，3 traits）＋3 features（rank 無，全對）＋8 skills；oncePrice B+4000。**魔炮使者**：5 levels（D–S）＋25 skills＋5 prose。**翎羽門派**：17 skills＋6 prose；三篇分段與赤蠍粉陷阱無冒號「效果」句保留。
- 以上皆與原文對讀一致，未發現 R2 修正引入的新問題。

## 五、新發現問題

- **已修 0；未修 0（本輪未修改任何 JSON）。**

## 六、遺留疑義／灰色取捨（未改，供維護端）

1. **杯弓蛇影箭 price 正規化**：原文「D 級： +1000」，JSON `label` 原文保留、`price=D+1000`；與全站「價欄含級前綴」體例一致，非改字（本輪唯一機器保真旗標）。
2. **一次性能力合集**：`月衣.price="C"`、`自爆.price="Ｄ＋１０００"` 等原文字樣照錄；主動型技能無 `effect` 而以 `text` 承載（R2 已列）。
3. **現代魔法**：本體 skill 只有 name/price，描述在 summary（J3 writer 已披露）；非漏段。
4. **能量池強化**：跨級前置規則在 prose，4 個 skill 的 `prerequisite` 為 null（RJ2 疑點 1）。
5. **元素論／五極天式**：等級與價格原文明載互相矛盾（S／SS+20000、SSSSS／S+20000 等），照錄不校正；**基本指法**乾陽神指 `DD+1000` 照錄。
6. **哈利波特／現代魔法**「專有：」欄內容存 `note`、**丹特麗安的書架**幻書／法杖入 skills、**BGM** 本體列 feature：均屬 J2/J3 R2 已列體例取捨，本次維持。

## 七、執行紀錄

- 自寫 `_r31_audit.py`（全量保真/覆蓋/結構/衛生）、`_r31_verify.py`（R2 修正）、`_r31_high.py`（高風險結構抽看）、`_r31_official.py`（check/render），輸出檢查後收尾刪除。
- 未改其他批次 JSON／scripts；未跑索引、站點腳本；未改 `build/` 下檔案。
