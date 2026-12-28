# 技藝 J5 獨立覆核報告（RJ5，16 檔）

- 日期：2026-12-28。範圍：J5 名單 16 檔 `data/jiyi/<id>.json`、對應 `reader/samples/*.html`、本報告。
- 原文：逐檔 `sys.path.insert(0,'build'); import rule_digest as R; R.parse_blocks('資源/技藝/'+rel)`＋`R.parse_strays`。`_JIYI_J5_report.md` 只作對照，未沿用 writer self-check。
- 方法：自寫 `_rj5_*` 臨時腳本（收尾已刪）全量重驗玩家文字回查原文、block/stray 覆蓋、levels 必填、traits↔features orphan/rank、同名重複、skill 標題邊界／誤吃、玩家 regex/ref/notes；另人工抽看玄鐵劍法、翔流活心無銘劍、虛刀流、飛燕劍、霸刀三式、鬥流血法、鬼谷縱橫劍、葵花寶典_辟邪劍法。

## 一、總結

- **RESULT: PASS — 16/16 PASS（修後）；確認錯誤 1 檔／1 處，已最小修正；未修實質錯誤 0。**
- 保真：16/16 PASS；玩家內容欄位切段 1228 段，1219 段為原文精確子串、9 段僅原文段內換行併成單空格；另頂層 `name` 16 個中 15 個等原文、1 個為名單指定；非原文規則文字 **0**。
- 覆蓋：16/16 PASS；原文 **894 blocks＋2 strays** 全部有去處，strays 2/2 均入玩家文字，實質漏段 **0**。
- 結構：16/16 PASS；官方 check `files 16 bad 0`；levels 13、features 16、skills 163、prose 21、attachments 2；trait↔feature orphan 0、rank mismatch 0、同名重複 0、features text 空 0。
- 衛生：16/16 PASS；玩家 regex 0、`ref` 0、`notes=[]` 16/16。
- 官方重跑：`check_resource_json.py` 16 檔 PASS（bad 0）；`render_resource.py` rendered 16（samples 已更新）。

## 二、每檔統計

| id（省略 `jiyi_`） | blocks/strays | levels | features | skills | prose | attachments | 保真 | 覆蓋 | 結構 | 衛生 |
|---|---:|---:|---:|---:|---:|---:|---|---|---|---|
| 玄鐵劍法 | 74/0 | 0 | 0 | 15 | 2 | 0 | PASS | PASS | PASS | PASS |
| 百分百被空手接白刃 | 4/0 | 0 | 0 | 1 | 0 | 0 | PASS | PASS | PASS | PASS |
| 紅蝶十三斬 | 14/0 | 0 | 0 | 1 | 0 | 0 | PASS | PASS | PASS | PASS |
| 翔流活心無銘劍 | 277/0 | 0 | 0 | 42 | 6 | 0 | PASS | PASS | PASS | PASS |
| 葵花寶典_辟邪劍法 | 106/0 | 4 | 16 | 7 | 2 | 0 | PASS | PASS | PASS | PASS |
| 藏劍武學 | 50/0 | 4 | 0 | 7 | 1 | 0 | PASS | PASS | PASS | PASS |
| 虛刀流 | 104/0 | 0 | 0 | 15 | 6 | 0 | PASS | PASS | PASS | PASS |
| 霸刀三式 | 14/0 | 0 | 0 | 3 | 2 | 0 | PASS | PASS | PASS | PASS |
| 靈狐劍訣 | 28/0 | 0 | 0 | 9 | 0 | 0 | PASS | PASS | PASS | PASS |
| 飛燕劍 | 57/2 | 5 | 0 | 25 | 1 | 0 | PASS（修後） | PASS | PASS | PASS |
| 鬥流血法 | 46/0 | 0 | 0 | 8 | 0 | 2 | PASS | PASS | PASS | PASS |
| 鬼谷縱橫劍 | 18/0 | 0 | 0 | 8 | 0 | 0 | PASS | PASS | PASS | PASS |
| 魔神劍式 | 15/0 | 0 | 0 | 4 | 0 | 0 | PASS | PASS | PASS | PASS |
| 鴻翼刀法 | 33/0 | 0 | 0 | 8 | 1 | 0 | PASS | PASS | PASS | PASS |
| 龍家劍法 | 49/0 | 0 | 0 | 9 | 0 | 0 | PASS | PASS | PASS | PASS |
| 龍氣劍 | 5/0 | 0 | 0 | 1 | 0 | 0 | PASS | PASS | PASS | PASS |
| **合計** | **894/2** | **13** | **16** | **163** | **21** | **2** | **16/16** | **16/16** | **16/16** | **16/16** |

## 三、已修確認錯誤（1 檔／1 處）

1. **飛燕劍｜最終奧義 branch 誤歸「魔劍技·雷光」**
   - 原文 block 22 明定「飛燕劍技法分爲妖、斬、舞和魔劍技·雷光四大類和最終奧義」；block 57 為「奧義·飛燕姬神恍舞：…」，是獨立的最終奧義，不屬魔劍技·雷光。
   - 原 JSON 將此 skill 的 `branch` 寫作「魔劍技·雷光」，會誤導玩家分組；最小修正為 `branch:"最終奧義"`，未動名稱、效果或原文文字。
   - 修後重跑 check／render、orphan、正規化子串回查、regex 均 PASS；[jiyi_飛燕劍.json](<data/jiyi/jiyi_飛燕劍.json>) 與對應 sample 已更新。

## 四、保真／覆蓋細核

- 原文保真：玩家內容欄位 1228 段中，僅 9 段需將原文段內換行合併為單空格（百分百被空手接白刃 2、葵花寶典_辟邪劍法 2、鬥流血法 5），均已披露；其余皆為原文精確子串。頂層 name 的 1 個非原文段為名單指定「葵花寶典_辟邪劍法」（來源頁題「葵花寶典」），非規則正文。
- 原文覆蓋：894 blocks＋2 strays 全數有去處；飛燕劍 stray「飛燕劍的增幅上限解除」入 LV5 text，stray「增幅 - 真理蓬妖舞」入同名技法，2/2 使用。
- 自動覆蓋旗標 13 個皆為欄位標籤／頁題綴字，非漏內容：玄鐵劍法 block 1「（招式・劍法）」；百分百 blocks 2/3 的「價格／前提／描述」標籤；霸刀三式 block 1「技藝-」綴字；鴻翼刀法 block 1「（招式・刀招）」及 8 個招式名後的「要求／價格」標籤。名稱、價格、前提等值均已分入結構欄位。
- 結構：葵花寶典 traits 16＝features 16、同級同名同 rank「無」，orphan 0；藏劍武學／飛燕劍 levels 無 traits、無 features，無虛造 rank。所有 levels rows 必填欄位齊。

## 五、高風險人工抽看

- **玄鐵劍法**（74 blocks／15 skills）：四階主體（初識重劍、漸入佳境、心神合一、心返歸真）與技能樹 11 技皆收；括號「需…」正確入 prerequisite；`技能樹：` 以 section title／branch 承接，無漏文或誤吃。
- **翔流活心無銘劍**（277 blocks／42 skills）：五勢、通用／擔刀／引刀／架刀／逸刀／納刀六組、各進化子技全數對上；各組共用「沒有特別說明每個都是 D+500 或 8XP」只套用於無個別標價的基礎技法，B/C 明確標價者保留原價；`先決／加成／類別／特殊／效果／進化／·強化` 全在正確欄或 note；未見跨 skill 標題誤吃。
- **虛刀流**（104 blocks／15 skills）：七式、七奧義及無價八之奧義全收；DD/CC/BB 等級前綴原樣保留；`分類：…` 留在 text、無漏字；skill 區段邊界無誤吃。
- **飛燕劍**（57 blocks＋2 strays／5 levels／25 skills）：5 級價格、兩條 strays 位置（LV5 與蓬妖舞後）正確；LV5「增幅上限解除」與後文「上限爲等級 *2」矛盾為原文並存，未裁定；最終奧義 branch 已修正（第三節）。
- **霸刀三式**（14 blocks／3 skills）：原文明言「以下兩個 招式」但實列蒼生劫、衆生滅、還汝一刀三式，三式全收；共用價「每式均爲C+1000」保留於各 skill；差額為原文歧異，不改。
- **鬥流血法**（46 blocks／8 skills／2 attachments）：名稱缺字「刃身之壹?焰丸」半形 `?` 原樣保留；打火機與焰丸附件全文（含欄位標籤）完整；8 個刃身招式先決、加成、效果分欄無誤吃。
- **鬼谷縱橫劍**（18 blocks／8 skills）：摘要保留原 page 首段與注記；`鬼谷縱劍術` 分支及八式價／效果對應；未誤把 summary 內「注：」或頁題塞入 skill。
- **葵花寶典_辟邪劍法**（106 blocks／4 levels／16 features／7 skills）：四重價／特性／詳述逐級配對，16 個特性均 rank 無且雙向 orphan 0；辟邪劍譜七技 meta（價格、動作、能耗、射程、目標、範圍）與原文欄位一致，無誤吃。

## 六、遺留疑點／灰色取捨（未改）

1. **雙字母價格與 level**：玄鐵劍法「衝鋒斬」（DD+1500）、虛刀流 DD/CC/BB 價技法、鴻翼刀法「第四式」（CC+3000）的 skill.level 均為 null；依「原文有級名才填」保留，但與既有批次部分 DD/CC 級填字做法不同，供 parent 統一體例。
2. **虛刀流「分類」表示**：七式的「分類：格擋／移動」現留在 skill.text；內容完整、可讀，若統一體例可改入 note，本輪不改。
3. **先訣的「特性：揮刀自宮」**：先訣為 skill 非 level，現以 skill.note 保留特性行、詳述在 skill.effect，未另造 feature；無 orphan、無漏文，列為體例取捨。
4. **翔流子技分割**：五勢及進化後續技（翔尾旋、真無明·贄等）以無價子 skill 單列，係 writer 已披露的表示法；五勢本身屬 root 技法內容，無另標價，未改。
5. **原文字面歧異保留**：飛燕劍增幅上限兩說矛盾；霸刀三式「兩個招式」實列三式；鬥流血法「刃身之壹?焰丸」缺字；紅蝶十三斬原 block 4「效果：：…」雙冒號（JSON effect 以「：」起）——皆照原文不改。
6. **oncePrice 與單技價並存**：紅蝶十三斬、百分百被空手接白刃、龍氣劍、龍家劍法等單頁總價同時存於 oncePrice 與 skill.price；為全庫既有多數體例，非本批新增錯誤，未改。
7. **結構性自造標籤**：玄鐵劍法 branch「玄鐵劍法技能樹」、虛刀流 branch「虛刀流式」及若干 section title 為結構分組名，非原文句子；已用於分組且不影響玩家規則文字保真。
8. **葵花寶典辟邪劍譜 prose 含「本質：特異本質」**：top-level essence 已取「特異本質」，prose 仍完整保留原文欄位句，屬重複呈現而非漏字；不影響 essence 值。

## 七、執行紀錄

- 修改 JSON：`data/jiyi/jiyi_飛燕劍.json`（僅最終奧義 branch）；其餘 15 檔未動。
- 重跑：`build/check_resource_json.py` 16 檔 → files 16 bad 0；`build/render_resource.py` 16 檔 → rendered 16；獨立腳本重跑：玩家子串／覆蓋／orphan／regex／ref／notes PASS。
- 臨時腳本與輸出（`_rj5_*`）已刪除；未改其他批次、scripts、索引或站點檔。
