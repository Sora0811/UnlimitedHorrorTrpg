# 技藝 R3-4 覆核報告（J10–J12，52 檔）

- 日期：2026-12-29。範圍：`_JIYI_BATCHES.md` J10 23 檔、J11 15 檔、J12 14 檔，共 **52 檔**；僅處理本批 `data/jiyi/*.json`、對應 `reader/samples/*.html`、本報告與臨時腳本。
- 原文權威：逐檔 `R.parse_blocks('資源/技藝/'+rel)`＋`R.parse_strays`；不沿用 writer／R2 腳本，結論以原文與重跑為準。
- 方法：自寫 `_R3_4_verify.py`（收尾已刪）全量重驗：
  1. **保真**：全部玩家文字欄（summary、essence、prerequisite、oncePrice；levels 各文字欄與 traits；features；skills 各欄；attachments；prose）切段→空白正規化→回查原文 blocks＋strays 子串；另列跨行合併例外。
  2. **覆蓋**：blocks/strays 逐行比對＋「JSON 內容字元遮罩」殘差雙軌，逐檔人工核對殘差；另核 skills 名稱可在原頁找到。
  3. **結構**：頂層/section/item 鍵集、levels rows 必填、traits↔features 同名同級同 rank、同名重複、features text 非空。
  4. **衛生**：regex、`ref`、notes；`python build/check_resource_json.py`、`python build/render_resource.py`。
- 修正：**無確認錯誤（0 檔／0 處），未修改任何 JSON。**

## 一、總結

| 批次 | 檔數 | blocks/strays | levels/features/skills/attachments/prose | 保真 | 覆蓋 | 結構 | 衛生 | check | render |
|---|---:|---:|---|---|---|---|---|---|---|
| J10 | 23 | 880 / 2 | 57 / 0 / 70 / 5 / 21 | 23/23 | 23/23 | 23/23 | 23/23 | 23/23 | 23/23 |
| J11 | 15 | 477 / 0 | 14 / 4 / 87 / 1 / 11 | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 |
| J12 | 14 | 356 / 0 | 16 / 0 / 53 / 0 / 18 | 14/14 | 14/14 | 14/14 | 14/14 | 14/14 | 14/14 |
| **合計** | **52** | **1713 / 2** | **87 / 4 / 210 / 6 / 50** | **52/52** | **52/52** | **52/52** | **52/52** | **52/52** | **52/52** |

- **RESULT: ok — 52/52 全項 PASS；確認錯誤 0 檔／0 處。**
- 全量結果：保真失敗 0（含 strays；僅允許段內換行合併單空格、去欄位前綴）；頂層鍵不符 0；section/item 鍵缺 0；orphan 0（J11 太平拳 traits 4 ↔ features 4，rank 全「無」）；rank mismatch 0；同級同名重複 0；features 空 text 0；不可回查名稱 0。
- 玩家 regex 0（`§`／`pN`／待裁定／原文疑誤／原文無此欄／自檢／段號／節錄）；全樹 `ref` 0；notes `[]` 52/52；source/id/name/type 全對名單。
- 覆蓋殘差僅為結構性字元：頁首/技能名/等級標題/價格/欄位標籤（如 `價格：`、`效果：`、`前提：`）與「強化：X」之名稱前綴；無規則正文漏段。樣本：仙風雲體術 4 個等級行（『輕身：』等名）、強化衝擊 3 個技能名、裝甲/體感 5 個『強化：X』、真釋迦 9 個『師子縛手 ・ X』名、雷電神腿 9 個『X（招式）』名，皆已另入 label/name/meta。
- 例外：J11 友情破顏拳 block 2「類型：技藝」依 R2/J8 先例不進玩家資料（與 schema `type` 重複），其餘 476/477 blocks 有去處；strays 0。此為 R2 已披露取捨。
- 價格／等級檢核：skills/levels 的 level 與 price 支線字母 52 檔全一致（0 mismatch）；J10 仙風/裝甲/體感價格與等級對原文；J11 太極八勁、友情九層、CQC 價格；J12 真釋迦、海虎、雷電、究極皆於抽看核對。

## 二、R2 修正驗證

1. **RJ10 體感格鬥術：移除誤建 prose「變體：D+500」— 通過**
   - 現行 JSON sections：prose 僅 `身法`、`等級與強化`（2 段），全樹已無「變體」字串；`_JIYI_J10_build.py` 共用片段未改，維護端重跑前請注意復發風險（R2 已註記）。
   - D 級 price 仍為 `D+500`；5 levels（D+500／C+1500／B+3500／A+6000／AA+10000）、5 skills、42 blocks 全部有去處；保真 0 失敗、結構 0 問題、check/render PASS，無新問題。
   - 對照：裝甲格鬥術真正的「變體」prose（block 6，正文「傳說，在日本戰國時代…」）仍在，未被誤刪。
2. **RJ11：R2 列 0 修** — 現行狀態與 R2 一致；15/15 全項 PASS，477 blocks 中僅上述 1 段已披露 drop；無待複驗修正。
3. **RJ12：R2 列 0 修** — 現行狀態與 R2 一致；14/14 全項 PASS，356 blocks 全覆蓋；無待複驗修正。

## 三、高風險抽看（原文 blocks 對現行 JSON）

- **仙風雲體術**：4 levels（輕身 D+1000／雲體 C+3000／踏風 B+6000／流空 A+12000）；前提「擁有最少一項東方背景的能量池，以及敏捷 5+」；每輪耗能文在 text；REG §7 疑點照原文保留、無 ref。
- **裝甲格鬥術／體感格鬥術**：各 5 levels＋5 個 XP 強化 skills（level D/C/B/A/AA，price 5XP/5XP/10XP/10XP/15XP，branch 強化）；裝甲 3 prose（含變體）、體感 2 prose；無誤吃下一技能。
- **亂鞭**：4 levels（D+600／C+1200／B+3000／A+10000）；風格 skills 威/疾/纏/陣（level/price null，購買價留在等級 text），卸為 CC+3000；「?」原樣保留。
- **舞空術**：oncePrice C+1000；skill「鶴仙流奧義 - 舞空術」C 級 C+1000、前提「擁有氣」；effect 首句「花費標準動作，消耗 3 點氣」完整。
- **友情破顏拳**：9 levels（第一層 500 點 → 第九層 a+6000）；前題「道德值爲 7」；prose 變體/效果完整；block 2 類型為已披露取捨。
- **太極拳／太極八勁**：D/C/B/A 4 levels＋17 skills；八勁 掤/擠/按/挒/肘/靠 D+600、捋 DD+800、採 C+1000，前提「太極拳入門」正確套用；八勁合一 B+3000、太極化勁 A+5000。
- **CQC格鬥技**：2 skills；CQC 格鬥技 price/oncePrice「1000 分」（原文「-1000 分」連字號作分隔）、完美 CQC C+1000；6 點 XP 文留在 effect。
- **真釋迦擲象功**：9 skills、essence 特異本質、summary 224 字；飛星傳恨 C+1000 前提 B 級、如露如電/達摩拔山 B+1000 前提 A 級之倒掛為原文照錄。
- **海虎爆破拳**：4 levels；D label 氣灌雙拳、C/B label C/B（原文無技名）、A 級 price「A 級 +6000」；prose 分類「招式 . 拳法」。
- **雷電神腿**：9 skills；全形價照錄（Ｃ＋３０００、Ｄ＋１０００…）；雷電分飛（招式）price「２１ＸＰ進化」、level null；技能樹說明入 prose。
- **究極亡靈踢**：1 skill B+3000、oncePrice B+3000；effect 保留原文雙冒號後的前導「：」；基本需求入頂層與 skill prerequisite。

## 四、遺留疑點／取捨（原文有據，未改）

1. **仙風雲體術 REG §7**：三倍分數、每級僅一個具名構件 vs 模板額度、每輪耗能計價、無「動作：」欄等，皆原文/REG 既有疑點；本輪不補不寫 ref，待規格端裁定。
2. **裝甲／體感 XP 強化歸 skills**：原文未稱特性，有獨立名稱與 XP 價，以 skills（branch 強化）承載，屬體例取捨。
3. **亂鞭風格 price/level null**：風格無獨立定價，購買價保留於等級 text。
4. **舞空術 action/cost null**：首句花費/動作在 effect 文中保留，未抽 meta。
5. **真釋迦價格/前提倒掛**：飛星傳恨、如露如電、達摩拔山原文如此；「拌碑／摔碑」用字不一亦照錄。
6. **海虎 C/B 無名**：label 用裸 C/B，並非新增技名。
7. **雷電神腿**：全形價格、進化價 `２１ＸＰ進化`、level null 照原文。
8. **CQC「-1000 分」vs「6 點 XP」**：原文兩套說法並存，照錄未調和。
9. **友情破顏拳 block 2「類型：技藝」**：與 schema 重複，依 J8 先例不收入。
10. **究極亡靈踢「效果：：」**：去一層前綴後保留前導冒號，原文如此。
11. **太極八勁群組價**：未標明者依原文 D+600、捋 DD+800、採 C+1000；前提由群組宣告正確下放。

## 五、執行紀錄

- `python build/check_resource_json.py`（J10–J12 全部 52 檔）：**PASS 52/52（files 52 bad 0）**。
- `python build/render_resource.py`（同上）：**rendered 52/52**（對應 samples 已重新產生）。
- 獨立腳本：保真失敗 0、orphan 0、rank mismatch 0、regex 0、ref 0、notes 全 `[]`；覆蓋殘差全部人工核為結構性字元。
- 修改：JSON 0 檔；僅重 render samples、新增本報告。未改其他批次／scripts／索引／站點；臨時腳本與中間輸出已刪除。
