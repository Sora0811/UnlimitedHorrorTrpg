# 技藝 J3 獨立覆核（RJ3）

RESULT: PASS — 20/20 檔；確認問題 1 項（已修 1、未修 0）；另有疑義 4 項（不改）。

## 結論

- **原文保真 20/20 PASS**：全量將 summary、levels、features、skills、attachments、prose 所有玩家字串切段，去欄位前綴後回查 `parse_blocks`／`parse_strays`；除下列空白合併與結構性換行切分外，無改字、補字或漏字。
- **原文覆蓋 20/20 PASS**：blocks/strays 逐行反向核對，原文內容均有去處，漏段 0。標題、欄位前綴、`名稱＋價格` 拆分、空白佔位欄（`專業：`）及跨 block 合併均列為結構性例外。
- **結構 20/20 PASS**：`check_resource_json.py` 20/20 PASS；20 檔 render 20/20 rendered；levels 必填齊、features text 非空、same-name／level／branch 重複 0；本批無非空 levels.traits，traits↔features orphan 0。
- **玩家向衛生 20/20 PASS**：玩家文字 regex `§|pN|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄` 0 命中；`ref` 0；`notes` 均為 `[]`。
- **表示取捨**：霸氣三個流派 D/C/B/A、S 共 9 個等級式技法全數進 `skills`（同名以 `level`＋`branch` 區分）；六脈神劍、三球法術依原文 `<br>` 行切分，未以整塊塞成一段；通感為 5 行 levels、0 skills；哈利波特只收錄有標價的 18 個法術，其餘兩篇入 prose。

## 已修正（1）

1. **六脈神劍（jiyi_六脈神劍）**：`少衝劍.effect` 尾端誤殘留原分組標題 `\n\n左手劍 :`。原文在少衝劍增幅後、商陽劍前列出此分組標題，該標題已由商陽劍／關衝劍／少澤劍的 `branch="左手劍"` 承接，不應同時成為少衝劍效果的一部分。已移除該尾段，未改動其他文字。
   - 檔案：[jiyi_六脈神劍.json](<D:/Codex/UHTRPG rulebook/data/jiyi/jiyi_六脈神劍.json>)；重 render：[jiyi_六脈神劍.html](<D:/Codex/UHTRPG rulebook/reader/samples/jiyi_六脈神劍.html>)。
   - 修後 `check` PASS、render rendered、全文子串回查 PASS、覆蓋 72/72 行、orphan 0、regex 0。

## 全量覆核表

`blocks/strays` 為原文段數；`levels/features/skills/prose` 為 JSON 最終數量；`覆蓋行` 為原文逐行（含 strays）對應數。

| id | blocks/strays | levels | features | skills | prose | 覆蓋行 | 結果 |
|---|---:|---:|---:|---:|---:|---:|---|
| jiyi_藥王經 | 26/0 | 0 | 0 | 4 | 0 | 27/27 | PASS |
| jiyi_言葉無限欺 | 45/1 | 0 | 0 | 1 | 0 | 46/46 | PASS |
| jiyi_跑路三神技 | 27/0 | 0 | 0 | 3 | 0 | 27/27 | PASS |
| jiyi_通感 | 35/0 | 5 | 0 | 0 | 5 | 36/36 | PASS |
| jiyi_開太極_廣場舞 | 8/0 | 0 | 0 | 2 | 0 | 9/9 | PASS |
| jiyi_霸氣 | 109/0 | 0 | 0 | 9 | 4 | 110/110 | PASS |
| jiyi_饕餮盛宴 | 79/0 | 0 | 2 | 6 | 1 | 85/85 | PASS |
| jiyi_黑暗之力 | 22/0 | 0 | 0 | 4 | 0 | 22/22 | PASS |
| jiyi_先天無相指劍 | 83/0 | 0 | 0 | 13 | 0 | 83/83 | PASS |
| jiyi_六脈神劍 | 2/0 | 0 | 0 | 8 | 0 | 72/72 | PASS（已修） |
| jiyi_基本指法 | 22/0 | 0 | 0 | 9 | 0 | 22/22 | PASS |
| jiyi_驚神指 | 10/0 | 0 | 0 | 6 | 0 | 11/11 | PASS |
| jiyi_三球法術 | 21/0 | 0 | 0 | 12 | 2 | 184/184 | PASS |
| jiyi_五極天式 | 179/0 | 0 | 0 | 6 | 0 | 181/181 | PASS |
| jiyi_元素論 | 77/0 | 0 | 0 | 4 | 1 | 78/78 | PASS |
| jiyi_哈利波特 | 300/0 | 0 | 0 | 18 | 2 | 380/380 | PASS |
| jiyi_現代魔法 | 84/1 | 0 | 0 | 5 | 3 | 85/85 | PASS |
| jiyi_謀略之印 | 9/0 | 0 | 1 | 0 | 0 | 9/9 | PASS |
| jiyi_輝石法咒 | 116/0 | 0 | 0 | 12 | 0 | 116/116 | PASS |
| jiyi_近戰施法者 | 18/0 | 0 | 0 | 2 | 1 | 18/18 | PASS |

## 高風險檔人工抽看

- **霸氣**（109 blocks）：武裝色 D/C/B/A、見聞色 D/C/B/A、霸王色 S 共 9 個 skills，price、level、action、cost、range、area、target、duration、prerequisite 均與來源欄位對應；4 個流派描述入 prose。見聞色 D 的「武裝色」誤字保留（見疑義）。
- **六脈神劍**（2 blocks／72 行）：base 六脈神劍經、右手 3 劍、左手 3 劍、雙手發劍共 8 skills；price `BB+6000`／`B+2000`、branch 與四式級數對應正確；雙手發劍無價格場、經驗規則全文保留在 text。已修正一處分組標題殘留。
- **三球法術**（21 blocks／184 行）：三球法術＋元素祈喚＋奧術寶典 10 法術共 12 skills；`威力值`、`專業`、`等級`、`花費`、`成分`、`動作`、`射程`、`範圍`、`持續`、`對抗` 對應無誤；強襲颶風、寒冰之牆、超震聲波原文無射程，range 保持 null；`奧術寶典` 規則另入 prose，無漏段。
- **哈利波特**（300 blocks／380 行）：18 個有標價法術入 skills，`花費`、`範圍`、`成分`、`專業`、`對抗`、`持續時間`、`施展時間` 對應；`其他備選咒語`、`常用咒語篇` 入 prose。原文大量 `<br>` 行以單空格合併（屬允許例外），見下方披露。
- **元素論**（77 blocks）：4 skills；四式原文明載等級 S、價格 SS+20000，兩欄照原文並存；`專業：` 空白欄為 null；`天外天` 效果「未完成」保留。
- **五極天式**（179 blocks）：6 skills；六式 price／level／action／cost／range／area／duration 逐項比對無誤；SSSSS 對 S+20000、SS 對 SS+40000 為原文本身不一致，保留；六段描述與效果細目未漏。
- **近戰施法者**（18 blocks）：2 skills；作者欄入 prose；頂層與首技法 prerequisite 均照原文保留「需要白刃 3 或肉搏 3」；衝鋒施法末兩段特殊說明入 note。
- **現代魔法**（84 blocks＋S1）：base＋矢量箭／線性規劃／方向向量／橢圓焦點共 5 skills；S1 增幅已併入矢量箭 text 末；缺陷／優勢／通用魔法規則入 prose；base 法術描述 b2-6 置 summary，無漏字。
- **藥王經**（26 blocks）：4 skills；價格 `500`／`D+500`／`C+1000`／`B+2000`；入門前提 b11 的 CRLF 合併為單空格；`效果；` 半角分號前綴已去，內文保留。

## 疑義（未修改）

1. **霸氣—見聞色 D 效果**：原文（b59）首句寫「你獲得了使用武裝色霸氣的能力…」，與見聞色標題不符，屬原文誤字；JSON 原樣保留，不代改。
2. **元素論／五極天式—等級與價格矛盾**：元素論四式 `level=S`、`price=SS+20000`；五極天式連發 `level=SSSSS`、`price=S+20000`；因果轉輪 `level=SS`、`price=SS+40000`。均為原文明載兩欄並存，不自行校正。
3. **哈利波特／現代魔法—`專有：` 前綴**：哈利波特 18 skills、現代魔法 4 skills 將「專有：――」或「專有：無」放入 `note`，保留原欄位前綴。Schema 無專用 `專有` 欄，屬對應取捨；若嚴格執行「只去欄位前綴」，可另立規範再統一處理。
4. **基本指法—乾陽神指**：原文標價作 `DD+1000`、無等級欄；JSON level 由價格前綴取 `DD`、price 保留 `DD+1000`。屬原文用詞／級別異常，不自行改為 D／DD。

## 格式例外披露（允許，非改字）

- **CRLF／段內換行合併為單空格**：藥王經 b11；通感 b10；開太極_廣場舞 b6；霸氣 b4；饕餮盛宴 b20、b31、b42、b54、b66、b77；驚神指 b3；五極天式 b141；元素論 b27；哈利波特 b80-83、b85、b228、b259-300。以上皆以空白正規化後回查原文通過，未改任何字詞／標點。
- **`<br>` 分行表示**：六脈神劍 b1、b2（合計 72 行）與三球法術多個 block（合計 184 行）依原文行切分為欄位／`\n\n`；未將行併成單一長字串。
- **結構性欄位**：`jiyi_開太極_廣場舞`、`jiyi_黑暗之力` 的頂層 name 使用名單指定 id 名（原文無同名標題）；`謀略之印`／`饕餮盛宴` feature rank `無` 為 schema 慣例；headers 的 `簡述：`、空 `專業：`、`技能樹：`、`缺陷：`、`優勢：`、`現代魔法的通用魔法：` 只作標題／空欄，已核對其內容去向。

## 驗證命令

- `python build/check_resource_json.py`（20 檔）：PASS 20/20，bad 0。
- `python build/render_resource.py`（20 檔）：rendered 20/20。
- 獨立腳本：原文保真、逐行覆蓋、levels/features/skills/prose、orphan、regex、ref、notes 全量檢查，最終 errors 0、warnings 0。
- 範圍：僅修改本批 1 個 JSON；重 render 本批 20 個 samples；未改其他批次／scripts，未跑索引或站點腳本。
