# 能量池 E3 報告（11 檔）

日期：2026-12-30　範圍：`data/nengliangchi/` E3 11 檔＋`reader/samples/` 11 檔＋本報告＋`work/rules-research/_NENGLIANGCHI_E3_build.py`。
原文權威：`R.parse_blocks('資源/能量池/'+rel)`（E3 共 507 個 block，strays 均 0）；md-v2 僅互證。無 REG、不寫 ref、`notes: []`。
規則依 `_NENGLIANGCHI_COMMON_BRIEF.md`：本體頁 prose＋可買用法 skills；概略／無具名用法頁 prose-only；清單頁照技藝 skills。**原文有標價才填 price/oncePrice，未推導。**

## 1. 檔案與計數

| id | rel | 原文 blocks | sections | prose | skills | summary | oncePrice | essence / prerequisite |
|---|---|---:|---:|---:|---:|---:|---|---|
| nengliangchi_氣 | 氣 | 9 | 3 | 3 | 0 | 12 字 | null | null / null |
| nengliangchi_法力 | 法力 | 11 | 3 | 3 | 0 | 32 字 | null | 魔幻本質 / null |
| nengliangchi_波紋功法 | 波紋功法 | 39 | 7 | 4 | 10 | 98 字 | D+2000 | null / null |
| nengliangchi_浩然之氣 | 浩然之氣 | 2 | 6 | 5 | 7 | 13 字 | D+1000 | null / null |
| nengliangchi_犯二能量 | 犯二能量 | 19 | 3 | 3 | 0 | 209 字 | C+2000 | null / null |
| nengliangchi_真元力 | 真元力 | 17 | 3 | 3 | 0 | 12 字 | null | null / null |
| nengliangchi_真氣 | 真氣 | 9 | 3 | 3 | 0 | 67 字 | null | null / null |
| nengliangchi_範 | 範 | 67 | 5 | 5 | 0 | 18 字 | B+5000 | null / 先決（稱號・港漫強者…） |
| nengliangchi_精神力A級以上技能 | 精神力/精神力A級以上技能 | 32 | 1 | 0 | 2 | "" | null | null / null |
| nengliangchi_精神力B級技能 | 精神力/精神力B級技能 | 197 | 1 | 0 | 13 | "" | null | null / null |
| nengliangchi_精神力D級技能 | 精神力/精神力D級技能 | 105 | 1 | 0 | 8 | "" | null | null / null |

- 合計：507 blocks、0 strays、36 sections、29 prose、40 skills（無 levels/features/attachments/options）。
- 玩家文字全部為原 block（clean 後）子串；只去欄位前綴。段內換行合併單空格、段間 `\n\n`；同一 block 內多行亦以 `\n\n` 分語意段。
- skill 的 name 皆逐字取自原文；price 原文有才填。price null 共 7 張（見 §3.3）。

## 2. 原文覆蓋表（blocks 全覆蓋；strays 0）

### 2.1 氣

| 段 | 去處 |
|---|---|
| p1 | 頁名「氣」 |
| p2 | summary |
| p3–p7 | prose「介紹」（p3 去「描述：」前綴） |
| p8 | prose「氣的基礎用法」（原「氣的基礎用法：」拆 title／body） |
| p9 | prose「氣的恢復方式」（原「氣的恢復方式：」拆 title／body） |

### 2.2 法力

| 段 | 去處 |
|---|---|
| p1 | 頁名「法力」 |
| p2 | essence「魔幻本質」（去「本質：」） |
| p3–p4 | summary（p4 去「描述：」） |
| p5–p6 | prose「法力池」（關鍵屬性、上限） |
| p7–p10 | prose「法力的基礎用法」（p7 title；p8＋p9/p10 二選一用法） |
| p11 | prose「法 力的恢復方式」（原標題保留「法 力」空格，標題標籤拆出） |

### 2.3 波紋功法

| 段 | 去處 |
|---|---|
| p1 | name「波紋功」／oncePrice「D+2000」（一列） |
| p2–p3 | summary（起源介紹＋臺詞） |
| p4–p5 | prose「波紋能量」 |
| p6 / p7–p11 | prose「呼吸法」title／本文 |
| p12–p13 | skill 紫色波紋疾走 |
| p14 | prose「波紋能力的價格」（整組價句） |
| p15–p17 | skill 關節控制法 |
| p18–20 | skill 青緑波紋疾走 |
| p21–23 | skill 銀色波紋疾走 |
| p24–26 | skill 緋色波紋疾走 |
| p27–29 | skill 波紋養生法 |
| p30–31 | skill 波紋保存 |
| p32 | prose「高級波紋能力的價格」 |
| p33–34 | skill 山吹色波紋疾走 |
| p35–36 | skill 治 愈法 |
| p37–39 | skill 生物控制法（p38＋p39 皆其說明） |

### 2.4 浩然之氣

| 段 | 去處 |
|---|---|
| p1 | name／oncePrice「D+1000」（「浩然之氣」＋「D+1000」兩行） |
| p2 L0 | summary「浩然之氣是東方通用能量池。」 |
| p2 L1–L2 / L3 / L4 / L5 / L6 | prose「介紹」/「浩然之氣池」/「基本用法」/「恢復」/「後續用法」 |
| p2 L8–12 | skill 四神劍 ・ 爲天地立心（L8 name、L9 price、L10 先決、L11–12 text） |
| p2 L14–18 | skill 四神劍 ・ 爲生民立命（L14 name＋price、L15 先決、L16–17 text、L18 note） |
| p2 L20–27 | skill 四神劍 ・ 爲往聖繼絕學（L20 name、L21 price、L22 先決、L23–24 text、L25–27 note） |
| p2 L29–38 | skill 四神劍 ・ 爲萬世開太平（L29 name、L30 price、L31 先決、L32–34 text、L35–38 note） |
| p2 L40–43 | skill 三絕技 ・ 威武不能屈（L40 name、L41 price、L42 text、L43 note） |
| p2 L45–48 | skill 三絕技 ・ 富貴不能淫（L45 name、L46 price、L47 text、L48 note） |
| p2 L50–53 | skill 三絕技 ・ 貧賤不能移（L50 name、L51 price、L52 text、L53 note） |

（L 為 clean 後 block 內原文行序，0 起算。）

### 2.5 犯二能量

| 段 | 去處 |
|---|---|
| p1 | name／oncePrice「C+2000」（兩行一列） |
| p2 | summary |
| p3–p5 | prose「犯二能量規則」（關鍵屬性、取得、非能量池） |
| p6 / p7–p11 | prose「你通過以下方式獲得犯二能量」title／本文（p6 去「：」） |
| p12 / p13–p19 | prose「你可以用以下方式使用犯二能量」title／本文（p12 去「：」） |

### 2.6 真元力

| 段 | 去處 |
|---|---|
| p1 | 頁名「真元力：」（去「：」） |
| p2 | summary |
| p3–p11 | prose「真元力規則」 |
| p12–p15 | prose「真元力的用法」（含 p12 引導句與三條支付用法） |
| p16–p17 | prose「補充說明」（注＋如） |

### 2.7 真氣

| 段 | 去處 |
|---|---|
| p1 | summary（關鍵屬性／當內力用／可買內力前提強化） |
| p2 | prose「介紹」 |
| p3 | prose「真氣的回覆通常有四種方式」title（去「：」） |
| p4–p8 | 同上本文（四種回覆＋道德／功德說明） |
| p9 | prose「天道」 |

### 2.8 範

| 段 | 去處 |
|---|---|
| p1 | name「範」／oncePrice「B+5000」（「強者專用特殊能量 範 B+5000」） |
| p2 | prerequisite（去「先決：」） |
| p3 | summary |
| p4–p5 | prose「能量池規則」 |
| p6–p16 | prose「獲得【範】」 |
| p17–p25 | prose「失去【範】」 |
| p26–p29 | prose「【範】跌到負值」 |
| p30–p67 | prose「【範】值具有以下能力」 |

### 2.9 精神力 A 級以上技能

| 段 | skill | | 段 | skill |
|---|---|---|---|---|
| p1–p16 | 精神分裂 | | p17–p32 | 奴役術 |

### 2.10 精神力 B 級技能

| 段 | skill | | 段 | skill |
|---|---|---|---|---|
| p1–p16 | 惡意郵件附檔僞裝 | | p121–p135 | 心靈毒藥 |
| p17–p36 | 靈魂之矛 | | p136–p154 | 心靈屏障 |
| p37–p49 | 神出鬼沒 | | p155–p170 | 粉碎心靈屏障 |
| p50–p65 | 心靈鞭撻 | | p171–p182 | 精神鎖鏈 |
| p66–p80 | 折光 | | p183–p197 | 心靈鏈接 |
| p81–p92 | 潛影 | | | |
| p93–p107 | 靈能衝擊 | | | |
| p108–p120 | 心靈穿刺 | | | |

### 2.11 精神力 D 級技能

| 段 | skill | | 段 | skill |
|---|---|---|---|---|
| p1–p15 | 網域服務器快取污染 | | p57–p68 | 神祕之盾 |
| p16–p32 | 堆疊式緩衝區 | | p69–p83 | 危險感知 |
| p33–p44 | 思想探針 | | p84–p94 | 潛息 |
| p45–p56 | 心靈指引 | | p95–p105 | 狩獵本能 |

**未覆蓋段：無。**

## 3. 手切決策

### 3.1 無具名可買用法的本體頁 → prose only（氣、法力、犯二能量、真元力、真氣、範）

- 這些頁的用法都是「能量池本身規則／池值效果／支付能量使用」（無招式名、無強化購買價），不是可另行購買的強化卡 → 全部留 prose，不造 skill、不造名。
- 氣：描述前綴去除後併入「介紹」；「氣的基礎用法」「氣的恢復方式」兩個標籤句拆為 prose 小標與本文。
- 法力：`本質：魔幻本質` → essence（去前綴）；基礎用法兩項是取得能量池時二選一，非另購 → prose。標題「法 力的恢復方式」原文如此（含空格），照錄。
- 犯二能量：規則→獲得方式→使用方式 3 段 prose；p6/p12 的引導句升為 prose 標題。p4「你獲得了特殊的能量池：犯二能量」仍留本文。
- 真元力：p12「通過使用真元力，你可以輕易的上天入地。」作用法引導句，與 p13–15 三條支付句同置「真元力的用法」；p16–17 注／如合置「補充說明」，保留「注：」「如：」前綴。
- 真氣：p3 標題句「真氣的回覆通常有四種方式」拆分；p9 天道獨角戲另置 prose「天道」。
- 範：p2 有明示「先決：」→ 頂層 prerequisite（去前綴）；p1 自帶「B+5000」→ oncePrice。p30–p67（含――每有3點、5/10/15點以上、最大值、決死、消耗範）合為一個 prose「【範】值具有以下能力」，不拆成購買卡（無價、無具名購買項）。

### 3.2 浩然之氣（2 blocks；b2 單一多行 block 手切 7 技能）

- b1「浩然之氣／D+1000」→ name／oncePrice；b2 L0 作 summary，L1–6 拆 5 個結構性 prose（介紹／浩然之氣池／基本用法／恢復／後續用法）。
- L8 起為技能：四神劍 ×4、三絕技 ×3，各 price D+500、level D（原文逐招標價）。
- 每個技能名取原標題行（如「四神劍 ・ 爲天地立心」；「爲生民立命」的 name 與 price 同一行，以空白切 name/price，price 取自原文）。
- 「先決條件：」值 → skill `prerequisite`（去前綴；作風天地立心為「擁有浩然之氣」，其後為前招名；三絕技無先決 → null）。
- 主句 → `text`；「特殊：…」行 → `note`，保留「特殊：」前綴與原空白，不重排。爲萬世開太平 L36–38 原文三行（原特殊續行）依原序放 note，段間 `\n\n`。
- 技能無 effect 欄（原文無「效果：」欄位）。

### 3.3 波紋功法（39 blocks；本體頁＋10 skills）

- p2–p3 作 summary（介紹＋臺詞）；p4–p5「波紋能量」prose；p6「呼吸法」title，p7–p11 本文（含「可能使呼吸法中斷的情況」，md-v2 把它升為 h2，本檔留段內）。
- p12–13「紫色波紋疾走」→ skill，**price null、level null**：原文未給此招任何價格或級別（不在 C+2000 整組內）。
- p14「波紋能力，投入 C+2000 可以選擇 2 個：」→ prose「波紋能力的價格」；其後六招（關節控制法、青緑波紋疾走、銀色波紋疾走、緋色波紋疾走、波紋養生法、波紋保存）→ skill，**price null、level C**。
  - 理由：原句是「C+2000 買兩個」的整組組合價，不是每招 C+2000；逐招填 C+2000 會誤導成單招價，屬推導，故不填 price；level 取同句 C 級字樣。組合價規則原文完整保留在前面的 prose。
- p32「高級波紋能力，每個價值 C+2000：」→ prose「高級波紋能力的價格」；其後三招（山吹色波紋疾走、治 愈法、生物控制法）→ skill，**price C+2000、level C**（原文明言「每個價值」）。
- 各招 text 取標題 block 後續說明 blocks（例：緋色＝p25＋p26；生物控制法＝p38＋p39），依原序。
- 名稱「治 愈法」原文含空格，照錄不清理。

### 3.4 精神力 A 級以上 / B 級 / D 級技能（清單頁，照 pilot 精神力 C 解析）

- 每張 skill 的 block 範圍見 §2；name 取各段首 block（原 `<p>` 名稱），與 md-v2 的 `##` 標題逐一核對一致。
- 欄位：`價格`→price；`動作`→action；`消耗`／`能耗`→cost；`射程/範圍/目標/持續`→range/area/target/duration；`描述`→text；`效果`→effect；`增幅`→effect（保留原文「增幅：」前綴與原空白）；`規則`、`特殊`→note（保留前綴與原空白）。
- 原文無「描述」欄者 text=null，不補：精神分裂、奴役術（A）；心靈屏障、粉碎心靈屏障、心靈鏈接（B）；潛息、狩獵本能（D）。全文共 7 張。
- `規則：無`／`規則：*`／`規則： *` 原樣進 note（不統一空白）；靈魂之矛 note 接「規則：無」＋「特殊：本能力，每輪只能使用一次。」。
- 增幅的編號條目（1./2./3.／1。/2。等）全部留在該 skill 的 effect，不拆卡、不改編號標點。
- price 全數原文逐張標價（A：A+4000、S+8000；B 全 B+2000；D 全 D+500）；level 由 price 字頭；branch/prerequisite/produces/dc 全 null。
- 未把 effect 中的編號清單拆成獨立 skill。

## 4. md-v2 差異（md-v2 只互證，不當原文）

- 氣：md-v2 保留「描述：」前綴於本文；本檔依 brief 去前綴（文字本身相同）。
- 法力：md-v2 保留「描述：」前綴；本檔去前綴。md-v2「法 力的恢復方式」縮為 `###`，本檔保留原標題文字（含空格）。
- 波紋功法：md-v2 把 p1 拆成「波紋功」＋「價格：D+2000」；本檔依名單 name=波紋功法、oncePrice=D+2000。md-v2 把「可能使呼吸法中斷的情況」升 h2，本檔留於呼吸法本文；其餘技能名與本文一致；md-v2 也未給六招逐招價。
- 浩然之氣：md-v2 以 `## 名` 分 7 技能、價格 `價格：D+500`；本檔同 7 技能，price 只取值，`先決條件`→prerequisite，`特殊`→note。文字一致。
- 犯二能量：md-v2 有「## 你獲得了特殊的能量池」「## 你通過以下方式獲得犯二能量」「## 你可以用以下方式使用犯二能量」；本檔把前兩者留在 prose 本文/標題（p6、p12 升標題），p4 未升標題。
- 真元力：md-v2 把 p17「如：」升 `## 如`；本檔 p16+p17 合於「補充說明」，保留「注：」「如：」前綴。文字一致。
- 真氣：md-v2 把 p9（【天道永恆…】）留在回覆方式文末；本檔另立 prose「天道」。文字一致。
- 範：md-v2 把「決死」升 `## 決死`；本檔留在「【範】值具有以下能力」本文。文字一致。
- 精神力 A/B/D：md-v2 以 `##` 分卡、來源 block 相同；md-v2 把 `規則： *` 正規化為 `規則：*` 等空白差異，本檔依原文保留原始空白（例：A 奴役術「規則： *」、B 心靈鞭撻「規則： *」）。

## 5. 疑點／需留意

1. **波紋功法組合價（最重要）**：p14「投入 C+2000 可以選擇 2 個」是六招的整組組合價，不是單招或每招價；本檔六招 price null、level C，price 規則放 prose。若上層要改成「每招 price=C+2000」請統一裁決；本檔不做推導。
2. 波紋「紫色波紋疾走」無任何標價（p12–13），本檔 price null；是否波紋池自帶基礎技，原文未明言。
3. 犯二能量 p3「該能量池的關鍵屬性是風度 + 決心」與 p5「在任何情況下它不被視作一個能量池，也沒有關鍵屬性」原文自相矛盾，兩句皆原文照錄，未裁改。
4. 浩然之氣三絕技無「先決條件」行 → prerequisite null；四神劍有先決，照原文。summary 僅取 p2 L0（其餘規則皆擴為 prose），無遺漏。
5. 真元力/真氣/氣/法力 頁首無價格 → oncePrice null；未因「通用能量池」同級行情補價。
6. 範 prerequisite 為「先決：」後全文；原文同頁也有 B+5000，兩者並存照填。
7. 波紋「治 愈法」名稱中間空格、md-v2 亦同；正文「[ 死硬 5]」原空白照錄。

## 6. 驗證

- `python -X utf8 work/rules-research/_NENGLIANGCHI_E3_build.py` → built 11；每檔 `assert_covered` 通過（507 blocks、0 strays、uncovered 0）。
- `python -X utf8 build/check_resource_json.py` ×11 → **PASS 11 / files 11 bad 0**。
- `python -X utf8 build/render_resource.py` ×11 → **rendered 11**（氣 23666、法力 23551、波紋功法 31492、浩然之氣 30391、犯二能量 25706、真元力 24661、真氣 23914、範 28810、精神力A 25624、精神力B 41109、精神力D 31337 chars）。
- 獨立掃描：玩家 regex（`§|p\d|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG`）0；`"ref"` 0；`notes []` 11/11；逐段子串回查 0 失敗；uncovered 0；strays 0。
- skill 誤吃下一技能標題 0（build audit + next-title check）；price/level 與原文一致；price null 共 7 張（波紋 紫色波紋疾走＋六招）；summary/title 外的每個字串皆為原文子串。
- 未跑任何索引/站點腳本；僅新增/修改 E3 的 json、samples、本報告、本 build script；未改 scripts/其他批次。
