# 能量池 R2 覆核報告（RE1：pilot 4＋E1 11＋E2 10）

- 日期：2026-12-30
- 範圍：25 檔 `data/nengliangchi/*.json`、對應 `reader/samples/*.html`、本報告；未修改 JSON 或其他批次的資料／腳本。
- 原始權威：`sys.path.insert(0,'build'); import rule_digest as R; R.parse_blocks('資源/能量池/'+rel)`，另以 `R.parse_strays` 收游離段。
- **RESULT: PASS — 25/25 檔；確認問題 0（已修 0、未修 0）。**

## 1. 獨立檢查結果

以獨立腳本（不沿用 writer 的 build 腳本邏輯）重驗：

- 原文覆蓋：**2362/2362 blocks＋4/4 strays** 均有去處，未覆蓋 0。去處含 `summary`、prose、skill 欄位、section title、`oncePrice`／價格表；只排除原文欄位前綴等結構性文字。
- 玩家文字保真：所有非結構性字串（去欄位前綴、段內空白正規化後）逐段回查為原文子串，失敗 0；`name` 188/188 為原文子串。
- 結構性例外僅為 section/prose 標題（原文標題去掉冒號或分組用結構標題），如「介紹」「基礎用法」「元氣用法」「殺氣規則」「劍氣規則」「佛家六神通規則」「恥力規則」「死氣之火規則」等，共 12 個不逐字取自原文的標題。
- skills：**188 張**；`price` 非 null **158**、null **30**（全為死氣之火）；`oncePrice` 非 null **4**。所有非 null price／oncePrice 均在對應原文中可找到；沒有從等級、同級行情或其他頁補價。
- skill 名稱未誤吃下一技能標題 0；source label 與 JSON meta 欄位（動作／能耗／射程／目標／範圍／持續／專業／威力值／成分／關鍵字等）逐張對位，無錯位；例外只有原文本身使用「持續時間：」「動作；」的寫法，和嵌套在 effect 內的 LV／法寶內容。
- `level`：188/188 均來自原文明示的分級區段或原價前綴；未自行新增等級。八門遁甲保留原文的 `DD/CC/BB/AA`。
- 玩家 regex（`§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄`）0；JSON key `ref` 0；`notes:[]` 25/25。
- `python build/check_resource_json.py` 25 檔：**25 PASS / files 25 bad 0**。
- `python build/render_resource.py` 25 檔：**rendered 25**，已重生對應 samples。

## 2. 逐檔計數（自行重算）

| id | blocks | strays | sections | prose | skills | 結果 |
|---|---:|---:|---:|---:|---:|---|
| nengliangchi_元氣 | 4 | 0 | 5 | 4 | 9 | PASS |
| nengliangchi_殺氣 | 25 | 0 | 2 | 1 | 4 | PASS |
| nengliangchi_查克拉概述 | 10 | 0 | 5 | 5 | 0 | PASS |
| nengliangchi_精神力C級技能 | 170 | 0 | 1 | 0 | 11 | PASS |
| nengliangchi_佛力 | 315 | 0 | 21 | 12 | 44 | PASS |
| nengliangchi_內力心法 | 37 | 0 | 1 | 0 | 4 | PASS |
| nengliangchi_內力概述 | 5 | 0 | 2 | 2 | 0 | PASS |
| nengliangchi_通用武學 | 82 | 0 | 2 | 1 | 7 | PASS |
| nengliangchi_劍氣 | 15 | 0 | 3 | 3 | 0 | PASS |
| nengliangchi_妖力概述 | 8 | 0 | 2 | 2 | 0 | PASS |
| nengliangchi_妖力通用技能 | 130 | 0 | 4 | 0 | 11 | PASS |
| nengliangchi_念力 | 25 | 3 | 5 | 5 | 0 | PASS |
| nengliangchi_恥力 | 27 | 0 | 5 | 5 | 0 | PASS |
| nengliangchi_星辰力 | 7 | 0 | 4 | 4 | 0 | PASS |
| nengliangchi_仙術 | 45 | 0 | 1 | 0 | 3 | PASS |
| nengliangchi_土遁 | 83 | 0 | 1 | 0 | 5 | PASS |
| nengliangchi_忍術 | 261 | 0 | 1 | 0 | 16 | PASS |
| nengliangchi_忍術概述 | 4 | 0 | 1 | 1 | 0 | PASS |
| nengliangchi_水遁 | 201 | 0 | 1 | 0 | 12 | PASS |
| nengliangchi_火遁 | 128 | 0 | 1 | 0 | 7 | PASS |
| nengliangchi_通靈術 | 200 | 0 | 1 | 0 | 7 | PASS |
| nengliangchi_雷遁 | 111 | 0 | 1 | 0 | 7 | PASS |
| nengliangchi_風遁 | 54 | 0 | 1 | 0 | 3 | PASS |
| nengliangchi_八門遁甲 | 138 | 0 | 2 | 1 | 8 | PASS |
| nengliangchi_死氣之火 | 277 | 1 | 7 | 3 | 30 | PASS |
| **合計** | **2362** | **4** | **80** | **49** | **188** | **25/25 PASS** |

## 3. 高風險抽驗

- **元氣 9 用法**：4 prose＋9 skills（自愈／附加／傳遞／賦予／放出／打消／爆發／補強／同調）；9 張 price 全有原文出處。`補強` 的「增幅→重構」原次序保留在 effect，未重排；文中 `A+4000` 自創技能描述留在 prose，沒有誤造第 10 張卡。
- **殺氣裸價**：原文 p9 `C+1200` 統攝收斂殺氣／不倒，p21 `B+3600` 統攝殺意／化戾爲氣；4 張卡依原順序各取所屬裸價，頁首 `D+600` 仍只作 oncePrice，未把兩組價互相搬用。
- **佛力**：44 張卡與原文 44 個明王／六神通／大手印／五相／八功德／九字條目一一對應；價格表 `D 600／C 1500／B 3000／A 10000` 歸入對應明王卡，未補「+」。原文明文重複的「前提：前提：五大明王變化任一」只去一層，保留原文重複，列為疑點不改。
- **內力心法**：依共同 brief 的清單頁 skills 規則建 4 張（D 級／C級／B 級／A 級），價格 D+500／C+1000／B+2000／A+4000；未另設 `levels`、未自創等級。
- **妖力通用技能**：D/C/B 三段共 10 張＋炎殺黑龍波 1 張；炎殺黑龍波 `A +4000`、前提「擁有妖力能量池，黑暗生物」與「升級：花費 98XP」均照原文，98XP 留在 effect 而非 price。
- **忍術／通靈術／八門遁甲**：16／7／8 張與原文定價技能數一致。飛雷神 LV1–5 的 XP 價、動作與效果留在 effect（非獨立可購買 skill）；螺旋丸的風遁／仙法子研發與通靈獸屬性表留在 parent，不誤吃成新卡；八門 8 門價格與 DD/CC/BB/AA 均原樣。
- **精神力 C**：11 張、11 個 C+1000，`規則：`／`特殊：` 保留在 note，沒有把編號效果誤切為技能。
- **死氣之火**：oncePrice 逐字為 `D+500，C+1000，B+2000，A+4000`；D/C/B/A 各 7 屬共 28 張＋A 級雷之火下電磁屏障／雷之角 2 張＝30 張，30 張 price 全 null；A 級雷之火母卡與兩張子能力邊界正確。
- **精神力 C 級技能**：11 張逐段覆蓋 170 blocks；超能感應的「能耗」與其他卡的「消耗」都映射到 cost，`規則： *` 原空白保留。
- **念力**：3 條 stray 全數收錄（s2+1、s2+2、s5+1）；s5+1 標題不吞正文，順序與原文一致。
- **查克拉概述／內力概述／妖力概述**：均為 prose-only；沒有可購買價的用法，未自行拆 skills 或補價。

## 4. 疑點（保留原文，未修改）

1. **佛力重複前提前綴**：天耳通、他心通、宿命通、漏盡通原文即寫「前提：前提：五大明王變化任一」；JSON `prerequisite` 保留一層「前提：」，屬原文異文，不擅自修正。
2. **佛力價格格式**：明王價表作 `D 600` 等無 `+`；依「price 必須在原文」保留原格式。`魔幻本無` 等原文錯字同樣未修。
3. **殺氣類型**：原文 p8 自述「殺氣不是能量池」，本批 type 依名單及 schema 仍為 `能量池`；只影響分類標籤，未改文字。
4. **死氣之火 oncePrice 為多級字串**：非單一基礎價，依原文與任務要求保留四級並列字串，未拆成 array 或逐張補價。
5. **八門遁甲等級**：原文明示的是價格字頭 `DD/CC/BB/AA`；schema level 用原字串，未自行壓成 D/C/B/A 或造新級。
6. **忍術 nested 內容**：飛雷神 LV1–5 的 XP、螺旋丸的子研發及通靈術的召喚獸資料表均無獨立「價格」欄，留在 parent effect／text；若日後要當獨立技能，需另行裁定來源與價格。
7. **內力心法形制**：依共同 brief 以 skills 呈現四級；未用 `levels`，避免同一內容雙軌重複。

## 5. 驗證紀錄

- 上述獨立覆核腳本：覆蓋、子串保真、價格來源、level 來源、skill 標題誤吃、regex／ref／notes 全數通過。
- `build/check_resource_json.py`：PASS 25、bad 0。
- `build/render_resource.py`：rendered 25。
- samples：25 個對應 HTML 均已重生；未跑索引／站點腳本。

（臨時覆核腳本與中間輸出已於收尾清除；本報告與 25 個 samples 為本次產物，JSON 無修正。）
