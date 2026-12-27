# R2a 獨立覆核｜GZ4：惡魔果實 15 檔（14 果實＋總綱）

- 日期：2026-12-27。範圍：`data/gaizao/gaizao_<id>.json` 15 檔（火焰、冰霜、沙之、閃光、熔岩、響雷、人人、刀刃、幽靈、炸彈、甜甜、荷爾蒙、震震、橡膠、惡魔果實_總綱）、對應 `reader/samples/*.html`、本報告。
- 原文：`sys.path.insert(0,'build'); import rule_digest as R; R.parse_blocks('資源/改造/特異本質改造/惡魔果實/' + rel)` 逐檔重抽；不沿用 writer 的 self-check。
- 方法：自寫 `_r2_gz4_audit.py` 獨立抽取 15 檔玩家欄位，按 `\n\n` 切段後逐段作精確子串比對；逐 block 核算覆蓋；獨立算 trait↔feature、重複、必填欄；官方 check／render 實跑；再人工抽看高風險檔。writer 報告只作對照。

## 一、總結

- **PASS 15／15，FAIL 0／15**。確認錯誤 **0**；已修 **0**；無需修正。
- **原文保真**：玩家文字段 702 段，700 段精確原文子串、1 段經已披露的 CRLF 合併（震震 summary），0 段為原文以外的玩家文字（另有 1 個非玩家文字欄位 `attachments.relation="生成"`，屬 schema 結構值）。
- **原文覆蓋**：394／394 blocks 全部有去處，0 漏段。
- **結構**：levels 14 rows、features 48、skills 38、attachments 1、prose 29；trait↔feature 雙向 orphan 0；重複 (level,name) 0；必填欄齊；features text 非空。
- **衛生**：玩家 regex 0 命中；`ref` key 0；`notes=[]` 15／15。
- **官方檢查**：`check_resource_json.py` 15 檔 **PASS 15/15（files 15 bad 0）**；`render_resource.py` 15 檔成功。重渲染後 HTML 無「其他特性」／`extra-features`，trait 掛接文字完整。

| 覆核項 | 結果 | 實測摘要 |
|---|---|---|
| 1 原文保真 | **PASS 15/15** | 702 段：700 精確、1 已披露 CRLF、1 非玩家欄位（relation）；0 改字／摘要／補文 |
| 2 原文覆蓋 | **PASS 15/15** | 394 blocks 全覆蓋；標題、系別、頁首欄位均有去向 |
| 3 結構／rank | **PASS 15/15** | orphan 0、重複 0、rank 48/48 對上、必填齊 |
| 4 skills／prose | **PASS 15/15** | 技能邊界無誤吃；無價技能 price null；總綱 19 prose 正確 |
| 5 玩家向衛生 | **PASS 15/15** | regex 0、ref 0、notes [] |
| 6 執行驗證 | **PASS 15/15** | check 15/15、render 15/15 |

## 二、逐檔統計

| 檔 | blocks | 段（精確） | levels | features | skills | attachments | prose | orphan | 判定 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 火焰果實 | 22 | 37（37） | 1 | 2 | 4 | 0 | 1 | 0 | PASS |
| 冰霜果實 | 12 | 28（28） | 1 | 3 | 1 | 0 | 0 | 0 | PASS |
| 沙之果實 | 19 | 42（42） | 1 | 4 | 2 | 0 | 1 | 0 | PASS |
| 閃光果實 | 39 | 67（66） | 1 | 4 | 5 | 1 | 1 | 0 | PASS |
| 熔岩果實 | 28 | 53（53） | 1 | 4 | 4 | 0 | 1 | 0 | PASS |
| 響雷果實 | 36 | 62（62） | 1 | 4 | 5 | 0 | 1 | 0 | PASS |
| 人人果實 | 11 | 29（29） | 1 | 4 | 0 | 0 | 0 | 0 | PASS |
| 刀刃果實 | 9 | 24（24） | 1 | 3 | 0 | 0 | 0 | 0 | PASS |
| 幽靈果實 | 25 | 55（55） | 1 | 4 | 3 | 0 | 0 | 0 | PASS |
| 炸彈果實 | 21 | 38（38） | 1 | 3 | 2 | 0 | 1 | 0 | PASS |
| 甜甜果實 | 27 | 46（46） | 1 | 3 | 3 | 0 | 1 | 0 | PASS |
| 荷爾蒙果實 | 31 | 58（58） | 1 | 4 | 5 | 0 | 1 | 0 | PASS |
| 震震果實 | 15 | 35（34） | 1 | 4 | 0 | 0 | 1 | 0 | PASS |
| 橡膠果實 | 29 | 44（44） | 1 | 2 | 4 | 0 | 1 | 0 | PASS |
| 惡魔果實（總綱） | 70 | 84（84） | 0 | 0 | 0 | 0 | 19 | 0 | PASS |
| **合計** | **394** | **702（700）** | **14** | **48** | **38** | **1** | **29** | **0** | **15/15** |

- 每檔 regex 0、ref 0、notes []；重複 (level,name) 0；features text 皆非空。閃光的 1 段非精確是結構欄 `relation`；震震的 1 段非精確是 summary 的 `ONE \r\nPIECE` → `ONE PIECE`（已披露）。
- 各檔 summary、levels 的 price/pool/trees/attributes/special、traits 的 name/rank 均逐欄與原文行比對一致；XP 技能 price 照錄、level null（與全庫其他批次一致）。

## 三、問題清單

### 已修（0）

- 無確認錯誤，本輪未改任何 JSON。

### 未修／疑點（均為灰色地帶，依「疑義列報告不改」保留）

- **Q1（essence 來源，範圍最大）**：14 個果實頁原文無「本質：」行（例：火焰 blocks 1–22；冰霜 12 blocks；人人 11 blocks 均無），但 JSON `essence="特異本質"`。writer 的理由是目錄「特異本質改造」及同系列總綱 block 2「本質：特異本質」。未改；但全庫作法不一致：另 37 個無「本質：」行的已轉檔 essence 為 `null`（如引力操控、漢堡哥、X戰警系列），僅 15 個補值（本批 14＋假面騎士Decade、星際陸戰隊）。若統一政策為「無本質行→null」，本批需一致調整；若以系列歸類，則其他批可補。待維護端統一裁定。
- **Q2（名單名 vs 原文標題）**：冰霜果實原文標題「冰凍果實（自然系）」、熔岩果實原文「岩漿果實（自然系）」；閃光、刀刃標題有原文空格（「閃光 果實」「刀刃 果實」）；總綱原標題「惡魔果實（改造）」。JSON `name/id` 依 GZ4 名單，技能樹名仍用原文（冰凍／岩漿）。依共同指示「name 由名單給定」未改。
- **Q3（單價頁的 level/label）**：14 頁皆無等級軸，只有單一價格（A/B/C/D 前綴）與標題系別。本批一律 `level` 取價格前綴（A/B/C/D）、`label` 取標題括號系別（如「自然系」「超人系 -超能力」），非「D級」式原文級名。全庫亦有以角色／型號作 label 的先例（如克蘇魯化身「邪神的門徒」），判定為可接受改編；未改。若要求 label 只能是級名，需統一重構本批 14 列。
- **Q4（甜甜特性對名）**：原文特性行「非凡美貌」、詳細段小標「傾城之貌」（block 9）。JSON trait/feature 用「非凡美貌」，feature.text 取「傾城之貌」段正文「你的傾城之貌專長無需同種族的審美即可生效。」，該詞仍在正文。改動會破 orphan 或需另造欄位，保留；原文小標與特性名不一致本身列疑點。
- **Q5（無價能力收為技能）**：炸彈「呼吸爆炸」「惡性爆炸」、橡膠「覺醒」原文無價格，JSON 收在 skills 且 `price:null`、`level:null`；解鎖條件（投入 28／56 XP）與「覺醒：暫無」原文照錄，未補價。屬「技能樹內但無價」的邊界；未改。
- **Q6（總綱藍波球）**：總綱 blocks 33–37「藍波球」及其「本質／價格：500分／分類／描述」規格留在 prose 段（title「藍波球」）。共同指示總綱只 prose＋summary、oncePrice null，故未拆成 levels/attachments；若未來總綱允許附件，可再結構化。

### 已接受之披露例外

- **CRLF 合併**：震震 summary 原文 block 6 `ONE \r\nPIECE` 合併為 `ONE PIECE`（單一空格），writer 報告 §三.11 已披露，依覆核指示接受；其餘玩家文字皆精確子串。
- **技能樹內無價條目**：炸彈 2 條、橡膠 1 條（見 Q5）；其餘 38 個 skills 價格與原文 價格：行一一對應；四擋 `prerequisite="擁有武裝色霸氣"` 對應 block 25 前提行。
- **總綱 prose**：70 blocks → 19 prose，逐段標題與原文小標一致（公共特性、超人系果實、自然系果實、元素化、動物系果實、變身、藍波球、動物系增強／失控／暴走、藥效、智力／腳力／重量／腕力／跳躍／角力／皮毛強化形態、暴走狀態）；超人系 block 9 的「D-S」、自然系 block 13 的「B+」、藍波球 500分 均照原文保留。

## 四、人工抽看（高風險檔）

- **總綱（19 prose、70 blocks）**：逐段核對原文小標、起段與末段；公共特性、超人系、自然系、元素化、動物系、變身、七種強化形態與失控、暴走狀態分組無串段；無 levels/features/skills，summary、essence、oncePrice 正確。
- **火焰、響雷**：技能邊界逐一比對（火達摩／十字火／火拳／大炎戒 ・炎帝；雷震／萬雷／雷迎／神之制裁／雷神）；「增幅」留在該技能 effect 尾，未吃下一技能標題。
- **人人、橡膠、震震**：人人 4 特性無 skills；橡膠二擋／三擋／四擋 text/effect 分段正確、四擋前提單獨入 prerequisite、覺醒 effect「暫無」；震震 summary CRLF、四特性無技能、說明 prose 完整。
- **閃光（39 blocks）**：五技能＋天叢雲劍配件規格（本質／分類／武器基本屬性／武器特殊屬性／三條特性）拆入 attachments，技能 effect 只保留「以一個移動動作，製造一把光能天叢雲劍…」引句；無規格誤塞技能正文。
- **幽靈、荷爾蒙（block 內 LF）**：幽靈 25 blocks 拆出 4 features／3 skills；幽體離脫／幽靈生成／靈視／幽體儲存 segment 正確，情緒幽靈／炸彈幽靈／幽靈巨人邊界無誤；荷爾蒙 block 6 拆成技能樹＋特殊，監控特性的 5 個「・」傷勢級別留在該 feature，五技能 effect 分段正確。
- **炸彈、甜甜**：炸彈修煉 prose 含 X 定義與 28／56 XP 門檻；呼吸爆炸 text/effect、惡性爆炸 effect 正確；甜甜「非凡美貌→傾城之貌」維持 trait 對名；槍吻的升階與奴隸之箭留在該技能 effect 尾。

## 五、執行紀錄

- 本輪**未改 JSON**；僅依 scope 重跑 render 更新 `reader/samples/` 15 檔 HTML。
- `python build/check_resource_json.py <15 files>` → **files 15 bad 0**。
- `python build/render_resource.py <15 files>` → **rendered 15/15**。
- HTML 實測：15 檔皆無「其他特性」／`extra-features`；48／48 個 trait 區塊的 `tb-text` 段落與 JSON feature.text 逐段相符（火焰 2/2、響雷 4/4、總綱 0 trait）。
- 臨時腳本 `_r2_gz4_audit.py`、輸出檔已於收尾刪除。

## 六、結論

**RESULT: ok** — GZ4 15/15 PASS；確認錯誤 0、修改 0；遺留疑點 6 項（essence 來源、名單異名、label 系別、甜甜對名、無價技能、藍波球 prose）均已列明待裁定，無隱藏漏段或改字。

RESULT: ok
