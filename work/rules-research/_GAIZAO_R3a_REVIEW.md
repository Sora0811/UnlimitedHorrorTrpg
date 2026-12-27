# R3a 獨立覆核｜GZ6：特異本質改造 20 檔

- 日期：2026-12-27/28。範圍：`data/gaizao/gaizao_<id>.json` 20 檔（乙HiME、吐槽能量改造、肉體操縱術、克蘇魯化身、希望育成計劃、技能製造軟件、究極生命體、貝薩因都、足球機械人GGO、邪神許願機、奈亞拉拖提普、武中無相、星脈改造、毒液改造、紅馬尾戰士改造、美食細胞、食腦祕術、病毒性不死者、馬里奧、偉大種族）、對應 `reader/samples/*.html`、本報告。
- 原文：`sys.path.insert(0,'build'); import rule_digest as R; R.parse_blocks('資源/改造/特異本質改造/<rel>')` 逐檔重抽；writer 報告只作對照。
- 方法：自寫 `_r3a_audit.py`（玩家欄位逐段子串比對＋原 block 覆蓋＋orphan/rank/重複/必填/regex/ref/notes）與 `_r3a_assoc.py`（技能 meta、層級 price/pool/attributes/special/traits 是否落在原文對應區間）。不沿用 writer self-check。收尾已刪除。

## 一、總結

- **PASS 19／20，FAIL 0／20（修復後 20／20 PASS）**。確認錯誤 **1**（貝薩因都「愛與寬容」特性條件被當成前綴刪去），已最小修復；其餘 0 修改。
- 原文保真：玩家文字 **3572 段**，3492 段精確子串、80 段僅空白合併（原文 CRLF/`<br>` 合併，全部披露於 writer 報告）、**0 段非原文文字**。
- 原文覆蓋：**3149／3149 blocks** 有去處；腳本列出的 11 個部分未直配 block 全為標題／rank 標記／「提升」前綴（見下），無內容漏失。
- 結構：levels 96、features 256、skills 162、attachments 4、prose 10；trait→feature orphan 0；feature→trait 無 pair 4（貝薩因都 2「可選特性」、美食細胞 2 未列 traits 的詳述特性，均已披露）；rank 不一致 0；重複 (branch,level,name) 0；必填欄齊。
- 衛生：玩家 regex 0 命中（20/20）；`ref` 欄 0；`notes=[]` 20/20。
- 官方檢查：`check_resource_json.py` **PASS 20/20**；`render_resource.py` **rendered 20/20**（貝薩因都修後重 render，HTML 含恢復的條件句）。

| 檔 | blocks | 玩家段（精確/WS） | levels | feats | skills | atts | prose | orphanF |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 乙HiME | 67 | 74（72/2） | 1 | 2 | 0 | 4 | 0 | 0 |
| 吐槽能量改造 | 39 | 54（54/0） | 4 | 8 | 0 | 0 | 0 | 0 |
| 肉體操縱術 | 8 | 10（10/0） | 1 | 1 | 0 | 0 | 0 | 0 |
| 克蘇魯化身 | 47 | 73（73/0） | 4 | 12 | 0 | 0 | 0 | 0 |
| 希望育成計劃 | 382 | 526（526/0） | 45 | 79 | 0 | 0 | 1 | 0 |
| 技能製造軟件 | 235 | 259（242/17） | 4 | 13 | 12 | 0 | 2 | 0 |
| 究極生命體 | 13 | 24（24/0） | 1 | 4 | 0 | 0 | 0 | 0 |
| 貝薩因都 | 1415 | 1381（1345/36） | 5 | 30 | 106 | 0 | 4 | 2 |
| 足球機械人GGO | 332 | 343（343/0） | 1 | 5 | 31 | 0 | 1 | 0 |
| 邪神許願機 | 87 | 104（95/9） | 1 | 6 | 7 | 0 | 0 | 0 |
| 奈亞拉拖提普 | 63 | 97（92/5） | 5 | 17 | 0 | 0 | 0 | 0 |
| 武中無相 | 31 | 41（41/0） | 1 | 4 | 0 | 0 | 0 | 0 |
| 星脈改造 | 61 | 104（104/0） | 5 | 20 | 0 | 0 | 0 | 0 |
| 毒液改造 | 78 | 98（98/0） | 5 | 12 | 0 | 0 | 0 | 0 |
| 紅馬尾戰士改造 | 177 | 193（182/11） | 4 | 10 | 6 | 0 | 1 | 0 |
| 美食細胞 | 47 | 88（88/0） | 4 | 18 | 0 | 0 | 1 | 2 |
| 食腦祕術 | 26 | 30（30/0） | 1 | 2 | 0 | 0 | 0 | 0 |
| 病毒性不死者 | 11 | 26（26/0） | 1 | 5 | 0 | 0 | 0 | 0 |
| 馬里奧 | 18 | 28（28/0） | 2 | 5 | 0 | 0 | 0 | 0 |
| 偉大種族 | 12 | 19（19/0） | 1 | 3 | 0 | 0 | 0 | 0 |
| **合計** | **3149** | **3572（3492/80）** | **96** | **256** | **162** | **4** | **10** | **4** |

## 二、問題清單

### 已修（1）

- **貝薩因都｜feature「愛與寬容」失條件句**：原文 block 81 為 `愛與寬容（當ST和PC都同意開啓難覓歸途及終將歸於沉寂特性時，此特性開放）：就在你的眼前…`。原 JSON 把括號當「特性名（標記）：」前綴剝掉（rank 只寫「可選特性」），text 自「就在你的眼前」開始，**「此特性開放」的開啟條件完全遺失**（全 20 檔唯一未覆蓋的實質文字）。已把原文前綴以本體文字接回：text 開頭改為 `（當ST和PC都同意開啓難覓歸途及終將歸於沉寂特性時，此特性開放）：就在你的眼前…`，逐字照原文、不加字。修後保真 0 bad、check PASS、render 成功、HTML 已含該句。

### 未覆蓋 block 的核對（11 個，均非漏內容）

- 頁標題 4：肉體操縱術 block 1 `S-00001 肉體操縱術`、技能製造軟件 block 1 `Angel Player技能製造軟件`、星脈改造 block 1 `星脈改造（來源：…）`、紅馬尾 block 1 `紅馬尾戰士改造（來源：…）` → 由 `name`/`level.label` 承載或依名單略（頁名、來源）。
- 結構／切分 2：貝薩因都 block 91 `貝薩因都D級技能樹`（樹小標，row.trees 已存「開啓D級貝薩因都技能樹」等）；block 81 只剩 `愛與寬容（…）` 名稱部分未直配（name 欄＋text 條件句合起來已全收）。
- rank 標記 1：希望育成計劃 block 100 `特性：男子漢就需要這樣飆車！（四特性）` 的 `（四特性）` 入 trait.rank。
- 「提升」前綴 3：紅馬尾 blocks 37/59/82 `特性：提升三特性――空想具限；…` → 入 trait name「空想具限」＋rank「三特性」等（見疑點 Q4）。
- 原文漏逗號 1：病毒性不死者 block 5 `黑暗生物（負特性）血肉溶解（正負特性）…` 無分隔符，已拆成 2 traits；`黑暗生物` text 用特性行片段（已披露）。

### 疑點／灰色取捨（未改，列待裁定）

- **Q1 希望育成計劃的 level 表示**：45 個才能各一 level row（level=D/C/B/A/S/SS，label=「D級才能」等，`branch`=才能名）；features 同以 branch 分組。原文只有 6 個層名小標，無 45 列；語義完整、orphan 0、必填齊，屬表示層選擇。同檔 4 個「單屬性上限突破」無詳述，text 取該才能屬性行（如「智力+2，沉着+2」）、「屬性自由分配」C–A 取「6/8/12點自由屬性」，均原文子串。
- **Q2 貝薩因都 物品／使徒收 skills**：6 使徒、5 生物兵器、3 專屬物品、神文共 15 項收入 skills（level null、branch 分群、價格可兌換）；S 級 2 個可選特性只做 features（rank=可選特性）不列 traits；共用特性「失去瞳術／超位生命體」各級重複掛回；trait 名保留「提升——入侵者細胞」前綴。orphanF 2 即此。
- **Q3 無獨立詳述的特性 text 來源**：希望育成計劃 4 項「單屬性上限突破」、紅馬尾「人類限定」（用強化前提句）、病毒「黑暗生物」（特性行片段）、邪神「單屬性突破上限」（風度+8）、美食 C–A「屬性自由分配」、貝薩因都「自由屬性分配」、足球機械人「屬性自由分配」（屬性行）— 全部是原文子串，但非獨立條目；要不要另補原典待定。
- **Q4 紅馬尾「提升…」語義**：特性行「提升三特性――空想具限」拆成 name＋rank（其餘檔案如貝薩因都保留「提升——」），升級語義只由等級列推得；未改。
- **Q5 同名異寫**：紅馬尾 空想具現/空想具限、馬里奧 頂磚/頂轉、乙HiME 標準GEM活躍之珊瑚（特性行無連字符）vs 詳述標題有連字符 → feature 名取特性行、內文取詳述；原文異寫未改。
- **Q6 乙HiME 附件**：乙HiME 4 個 attachments 的 text 保留原小標行（如 `標準GEM-活躍之珊瑚\n\n本質：…`），與 name 欄重複顯示；屬「規格全文」策略，非漏文。
- **Q7 邪神許願機 skills 的 level**：技能樹原文無 D/C/B/A 分層小標，7 技能 level 全 null（price 仍 D+500…A+4000）；同理 足球裝備 7 階同名升級（足球腰帶×4、腳力增強鞋×3，level null，note 存「支付…升級」）與貝薩因都兌換物 level null。原文無「等級：」欄 → null，符合指示「原文無→null」。
- **Q8 屬性「無」**：克蘇魯 C/B/A、武中無相、美食等 `attributes="無"` 照錄字串（pilot 不死人亦有此例），未轉 null；`special` 無欄→null 已照規。

## 三、人工抽看（高風險檔）

- **貝薩因都（1415 blocks/106 skills）**：5 層 price/pool/attributes/special/traits/evolve 逐欄對源無誤；106 技能 name 逐條在原文找到且 meta（price/action/cost/range/area/target/duration/prerequisite）落在自身標題到下一個技能標題的區間（association check 0）；抽看 神祕感知／冰鏈長槍／地脈火衝 的 `持續` 怪異長文為**原文本身**（block 799/855），非誤塞；`升階/研發/增幅` 留 effect 尾。skills 分 6 群（常規 D/C/B/A/S 16/8/9/17/9、類法術域 6/9/7/8/2、專屬物品 3、神文 1、使徒 6、其他生物兵器 5）與原文順序一致。
- **希望育成計劃**：45 rows 的 branch/price/attributes/traits/text 逐 row 對照原文塊序（樣本 D 文學/藥劑師、C 程序員、B 機械師/護理、A 殺人鬼/軍人、S 格鬥家/幸運、SS 希望）無錯位；SS label 取自 block 373「選開（基本不開，純觀賞性）」，前提句在 row.text；special 6–13 入 prose（title「特殊」）；prose 1 段。
- **乙HiME**：summary=原文 blocks 3–16 全收（含 2 段 CRLF 合併）；納米改造機械 C+1000、前提入 prerequisite；2 features、4 attachments（珊瑚、聖潔珍珠、五柱紅玉 BB+4000、風火輪）全文無截；`價格；CC+1500` 原標點保留。
- **克蘇魯化身**：D/C/B/A 四列 label=邪神的門徒/信徒/使徒/化身；屬性「無」照錄；信徒三分支全文入 feature；D 才有 `能量池：無`（pool null），C–A 無 pool 不沿用。
- **美食細胞**：D 有「美食之人」「卡路里槽」詳述但特性行未列 → 2 extra features；C–A 無描述（text 空字串，原文確無）；「卡路里」規則 prose 1 段；D traits 4 項與原文特性行一致。
- **星脈改造**：D–S 五列、C–A/S 無 pool（原文無能量池行）；特性行 ASCII 逗號已相容；作者行不輸出；D 才有 trees「無」。
- **紅馬尾**：4 列 + 6 skills（D 樹 4 條含 3 研發；強裝髮飾 C+1000 雙模式 text/effect 全收）；技能 price/action/cost/range/area/target/duration 逐條對源；「人類限定」text=強化前提句；feature 對名見 Q5。
- **馬里奧**：2 列（水管工人馬里奧/蘑菇改造），D 列 text 與 1 feature 對應；馬里奧頂磚/頂轉對名同 Q5；C 列「喫蘑菇」有音訊差異以原文為準（feature text 照原文）。
- **技能製造軟件**：4 列初心者/達人/專家/大師；大師（A）原文無描述 → text 空字串；12 技能（V1–V5、V22、Overdrive、Wing、Delay、Howling、Harmonics、Distortion）；V2–V4 無價格→null；技能名中 `Handsonic \r\nVersion1 …` 的 CRLF 已合併為單空格；`Guard Skill・Harmonics` effect 末 Numbered 列表與 `Absord` 原文錯字保留。
- 其餘 12 檔以全量腳本＋meta 抽看為主：一次性改造 price/label、屬性、特殊、特性行一致；`病毒` 特性行漏逗號、`偉大種族` B+2 000 空格、`足球` 裝備多階同名字、`邪神` 三條特殊合併 special 均如報告。

## 四、執行紀錄

- 修改：`data/gaizao/gaizao_貝薩因都.json` 1 處（愛與寬容 text 恢復條件前綴）；其餘 19 檔未動。
- `python build/check_resource_json.py <20 files>` → files 20 bad 0。
- `python build/render_resource.py <20 files>` → rendered 20/20（貝薩因都 HTML 含恢復句）。
- 獨立 audit 重跑：TEXT bad 0、orphanT 0、orphanF 4、rankMis 0、dupT/dupF 0、reqMiss 0、RX 0、REF 0、notes []。
- 臨時腳本 `_r3a_audit.py`、`_r3a_assoc.py`、輸出 `_r3a_*_out.txt`、`_r3a_tmp*.txt` 已刪除。

## 五、結論

**RESULT: ok** — GZ6 20/20 PASS；確認錯誤 1（已修：貝薩因都「愛與寬容」失去開啟條件），另 8 項表示層取捨／疑點已列；0 隱藏漏段、0 改字。

RESULT: ok
