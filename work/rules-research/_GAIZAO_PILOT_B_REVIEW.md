# 假面騎士Amazon／假面騎士（總綱）— R2 獨立覆核報告

- 覆核日期：2026-12-27
- 角色：獨立覆核者（R2），非建檔者
- 覆核對象：
  - `data/gaizao/gaizao_假面騎士Amazon.json`
  - `data/gaizao/gaizao_假面騎士_總綱.json`
- 原文：`Resource/資源/改造/特異本質改造/假面騎士/假面騎士Amazon/index.html`（`parse_blocks` 100 段）、`.../假面騎士/總綱/index.html`（13 段）
- 建檔自述：`work/rules-research/_GAIZAO_PILOT_B_report.md`（僅作線索，逐項另驗）
- 覆核版本（最終讀取）：
  - Amazon SHA-256 `C4D177D6BEACE76DB8EB045345B5AF971A7557463C0BF9AD03E96318D30E0887`（17,947 bytes）
  - 總綱 SHA-256 `778B478DEA4EF60B31074103905A6BCD7D494F8B1EFFD29800D20A02EB378A99`（2,972 bytes）
  - 兩檔 mtime 2026-12-27 17:34:19。覆核起始時看到的 Amazon 版本三列 levels 尚帶 `"branch": null`；最終版本已無該鍵（非本覆核者修改）。以下一切結論以最終版本為準。

## 方法

1. 以 `sys.path.insert(0,'build'); import rule_digest as R; R.parse_blocks('資源/改造/特異本質改造/假面騎士/<名>')` 取得 blocks（tuple：`(序號, 位置, 文字)`）。
2. 遞迴取出 JSON 所有玩家文字（summary、levels 的 label/price/pool/trees/traits/special/text/attributes、features 的 name/rank/text、skills 的 text/effect/note/action/cost/range/area/target/duration/prerequisite、prose text、section title），以 `\n\n` 切段，去掉欄位邊界前綴（「描述：」「前提：」「價格：」「特殊：」「屬性：」「技能樹：」「本質：」「總描述：」「變身：」「額外特性：」「特性名：」等）後，比對是否為原 block 字串的子串。
3. 反向逐 block 檢查完整文字（去前綴後）是否進入 JSON 欄位；標題／等級頭／特性列另行檢查結構落點。
4. 結構檢查：levels 必填欄、traits↔features 的 level/name/rank 對應、skills 欄位、section kind、notes、玩家文字 regex。
5. 實際執行 `build/check_resource_json.py`、`build/render_resource.py`，再解析輸出 HTML 核對特性 text 掛載與「其他特性」。

---

## 逐項結果

| # | 項目 | 結果 | 摘要 |
|---:|---|---|---|
| 1 | 原文保真 | **PASS**（附註） | 所有規則文字逐字可對回原 block；嚴格原始字串比對有 6 段僅因原文段內 CRLF 被正規化成單空格而不為子串，無字元／標點增刪，已在建檔報告披露；另有 2 個新增結構標題，非規則文字 |
| 2 | 原文覆蓋 | **PASS** | Amazon 100/100、總綱 13/13 blocks 全有落點；前言、失去基因鎖、D/C/B 各級獨有段、15 特性全文、5 道具各段（含所有子規則）、總綱「變身」「額外特性」全文皆在 |
| 3 | 結構／一致性 | **PASS** | levels 必填 7 欄＋special 全齊；14 核心 traits ↔ 14 features 同名同級同 rank；1 個 tree feature；skills 5 檔欄位齊；level 推導合理（實為 **2** 條 null，非題目所述 3 條） |
| 4 | 判斷取捨 | **PASS** | 「失去基因鎖」保留 prose＋三級 feature（同一段原文，文字一致）；B 級 `####` 五件標價物歸 skills 正確（前提＋價格＋道具描述／效果，非特性）；總綱 type/oncePrice/sections/summary 正確 |
| 5 | 玩家向衛生 | **PASS** | 兩檔全部字串（154＋13 個葉節點）題目 regex 0 命中；REG／摘要等延伸詞 0；notes=[]、無 ref、渲染無「其他特性」 |
| 6 | 可執行驗證 | **PASS** | 兩檔 check PASS（exit 0）；render 兩檔成功（exit 0）；Amazon 14 個 tb-text 全有文字、0「其他特性」；總綱兩條 prose 全文在 |
| 7 | 修正 | **0 修改** | 無確認錯誤；兩份 JSON 未改（全程 hash 不變） |
| 8 | 本報告 | **完成** | `work/rules-research/_GAIZAO_PILOT_B_REVIEW.md` |

**總判定：RESULT: ok（無確認錯誤，JSON 未修改；保留數項已披露的表示層疑點，見末節）**

---

## 一、原文保真（PASS，附空白正規化例外）

### 1.1 嚴格原始字串比對

以 `parse_blocks` 原始字串為母體、JSON 玩家段落逐段做子串比對，未命中者：

| 來源 block | JSON 欄位 | 內容 | 判定 |
|---:|---|---|---|
| 69 | skills「A mazons驅動器」`.effect` | `“Condorer \r\nCore”` → JSON `“Condorer Core”` | 僅段內換行正規化 |
| 82 | skills「新Amazons驅動器」`.text` | `“Neo Condorer \r\nCore”` → `“Neo Condorer Core”` | 同上 |
| 90 | skills「新Amazons驅動器」`.effect` | `“Amazons \r\nNeo之針”` → `“Amazons Neo之針”` | 同上 |
| 91 | 同上 | `“Blade \r\nLoading”`（前有 `Amazons \r\nNeo之刃`）→ 單空格 | 同上 |
| 92 | 同上 | `“Needle \r\nLoading”`（前有 `Amazons \r\nNeo之針`）→ 單空格 | 同上 |
| 93 | 同上 | `“Claw \r\nLoading”` → 單空格 | 同上 |

- 這 6 段（5 個文字欄位中的 6 個 `\n\n` 段）**沒有增刪任何字元或標點**；差異只有原文 HTML 段內換行（`\r\n`）與其兩側空白被 `clean()` 收斂成單一空格。
- 建檔報告 §二.3 已主動披露此處理。原文 HTML 的段內 `\r\n` 在瀏覽器只顯示為一個空白，JSON 的單空格與原文視覺一致；而 `render_resource.py` 的 `paras()` 會把 `\n` 切成新段落，若硬還原 `\r\n` 會把一句話斷成兩個 `<p>`，反而偏離原文。故**不認定為錯誤、未修改**。
- 另 2 個未命中是 JSON 自建 section 標題 `主體等級`、`特性詳述`（見 1.2），不是題目所列玩家規則欄位。

把上述空白正規化後（`\s*\r?\n\s*` → 單空格）重跑：**所有規則段落 0 個非子串**。

### 1.2 非原文文字清單

| 類型 | 文字 | 歸屬 | 處置 |
|---|---|---|---|
| 自建結構標題 | `主體等級` | levels section title | 非原文文字；僅導航標題，不改（題目保真範圍為 summary／levels 各欄／traits／features／skills／prose） |
| 自建結構標題 | `特性詳述` | features section title | 同上；該 title 不會渲染（renderer 跳過 features section，只渲染有 trait 掛載的文字） |
| 自建結構標題 | `技能樹特性` | renderer 對 tree feature 的標題 | renderer 既有的 UI 文案，非 JSON 文字 |

除此之外，JSON 無自行改寫、摘要化、合併或補寫的規則文字；也沒有把標題前綴（「描述：」「前提：」「價格：」等）以原文照抄方式重複塞入（它們已結構化到對應欄位，只有技能 `text` 保留原文的「本質／分類／體積」行，屬原文子串）。

---

## 二、原文覆蓋（PASS，Amazon 100/100、總綱 13/13）

### 2.1 Amazon 逐段落點

| 原 blocks | 內容 | JSON 落點 |
|---:|---|---|
| 1 | `假面騎士 Amazons`（頁標題） | 頂層 `name` 採任務／目錄名 `假面騎士Amazon`；「假面騎士 Amazons」字樣仍完整存在於 `trees`/`branch`/tree feature 的樹名中（見 4.4） |
| 2 | `本質：特異本質` | 頂層 `essence: 特異本質` |
| 3–4 | 描述、選開 | `summary`（block 3 去「描述：」、block 4 保留「選開：」） |
| 5 | `失去基因鎖：…` | `prose/失去基因鎖` ＋ D/C/B 三個同名 feature（全文一致） |
| 6, 23, 34 | `D級：`／`C級：`／`B級：` | levels 三列 `level`/`label` |
| 7, 24, 35 | 價格 | rows `price`：D+1000／C+2000／B+4000 |
| 8, 25, 36 | 屬性 | rows `attributes`：力量+2耐力+2／+3／+4 |
| 9 | `能量池：無` | D row `pool: null`（專案多數慣例：無→null，渲染不顯示） |
| 10 | `技能樹：開啓 假面騎士 Amazons專屬道具` | D row `trees: ["開啓 假面騎士 Amazons專屬道具"]` |
| 11, 27, 38 | `特性：…` | rows `traits`（5／4／5 項，名稱、順序、rank 均依原文行） |
| 12, 28, 39 | `特殊：…` | rows `special`（D 句末無標點、C/B 有句號，照原文） |
| 13–22 | D 級特性詳述 | features D：Amazons、傳承的覺悟、食人的怪物、失去基因鎖、加值轉化、開放專屬道具 |
| 29–33 | C 級特性詳述 | features C：Amazons、大切斷、加值轉化、失去基因鎖 |
| 40–43 | B 級特性詳述 | features B：Amazons、野性堅韌、野性直覺、加值轉化、失去基因鎖 |
| 26, 37 | `技能樹：無` | C/B rows `trees: []` |
| 44 | `開放專屬道具：` | skills section title `開放專屬道具` |
| 45–100 | 五件道具全部文字 | skills 5 項（見 2.3） |

無整段遺漏。7 個掃描時未以全文子串命中的 block（6、11、23、27、34、38、44）全部是等級頭／特性列／清單標題，已結構化為 label／traits／section title，內容逐項核對無缺。

### 2.2 特性全文（15 items；14 核心＋1 樹特性）

| 級 | 特性 | 原 blocks | 全文核對 |
|---|---|---|---|
| D | Amazons | 13–14 | 兩段均在（含「此變身能力可以一直維持…」） |
| D | 傳承的覺悟 | 15–17 | 三段均在（含暴走與持續時間） |
| D | 食人的怪物 | 18–20 | 三段均在（黑暗生物／6小時／好感度） |
| D | 失去基因鎖 | 5 | 全文在（98 字） |
| D | 加值轉化 | 21 | 全文在 |
| D | 開放專屬道具（tree） | 22 | 全文在（`tree: 假面騎士 Amazons專屬道具`） |
| C | Amazons | 29–30 | 兩段均在 |
| C | 大切斷 | 31–32 | 兩段均在 |
| C | 加值轉化 | 33 | 全文在 |
| C | 失去基因鎖 | 5 | 全文在 |
| B | Amazons | 40 | 全文在 |
| B | 野性堅韌 | 41 | 全文在 |
| B | 野性直覺 | 42 | 全文在 |
| B | 加值轉化 | 43 | 全文在 |
| B | 失去基因鎖 | 5 | 全文在 |

### 2.3 五件道具逐段（沒有把下一技能名／段吃進 effect）

| 道具 | 原 blocks | `text` | `effect` | 尾端檢查 |
|---|---:|---|---|---|
| Amazons記錄器 | 45–53 | 48–52（本質／分類／體積＋描述 51–52） | 53「馴養的怪物」 | 止於 block 53，未吃進「新Amazons記錄器」(54) |
| 新Amazons記錄器 | 54–61 | 57–60 | 61「軍用怪物」 | 止於 61，未吃進「A mazons驅動器」(62) |
| A mazons驅動器 | 62–75 | 65–68 | 69–75：加速者握柄 69、Amazons盔甲 70–73、戰鬥者握柄 74、成長盔甲 75 | 止於 75，未吃進「新Amazons驅動器」(76) |
| 新Amazons驅動器 | 76–93 | 79–83（block 83 為描述續段，放 text 正確） | 84–93：強化變身 84、Amazons盔甲 85–88、屬性增強 89、細胞變化 90、Neo之刃 91、Neo之針 92、Neo之爪 93 | 止於 93，未吃進「高濃縮蛋白質藥劑」(94) |
| 高濃縮蛋白質藥劑 | 94–100 | 97–99 | 100「蛋白質吸收」 | 止於 100（file 末） |

- 每件的「前提：Amazons 改造」「價格：…」「本質：特異本質／分類／體積」都在：前提與價格進結構欄位，其餘原文照錄（去「描述：」前綴）。
- `Amazons驅動器`、`新Amazons驅動器` 內的 Amazons盔甲／戰鬥者握柄／成長盔甲／Neo 武器等均為原道具的從屬規則（原文緊接在同一道具的說明流內、無獨立價格／前提），整段收在該道具 `effect` 內是正確的；沒有另造 skills/features。
- 原文異文照錄未改：`A mazons驅動器`、`對多爲友好`、`完美控制直接體內`、`使用該變生器`、`假面騎士Amazons NeoAmazon Neo之爪`、`成長盔甲` 連兩次「C級」等。

### 2.4 「增幅／研發／特殊」

- 於原 blocks 搜尋：`增幅` 0 次、`研發` 0 次；`特殊` 僅 blocks 12、28、39（三級 `特殊：` 行），全部已進 `levels[].special`。**無漏段**。
- 總綱亦無「增幅」「研發」段落。

### 2.5 總綱（13/13）

| 原 blocks | 內容 | 落點 |
|---:|---|---|
| 1 | `假面騎士`（前言標題） | `summary` 首段（全文） |
| 2 | `本質：特異本質` | `essence` |
| 3 | `總描述：…` | `summary`（去「總描述：」） |
| 4–5 | 昭和／平成說明、收錄與房規 | `summary`（全文兩段） |
| 6–12 | `變身：…` 及後續六段 | `sections[0] prose/變身`（去「變身：」，7 段全文） |
| 13 | `額外特性：…` | `sections[1] prose/額外特性`（去「額外特性：」，全文） |

逐段子串檢查 13/13 命中（去前綴後）。「變身」內的腰帶／道具／變身動作／裝備位／盔甲／解除／裝備等級全部在；「額外特性」的「變身特性額外獲得1個同級特性」全文在。

---

## 三、結構／一致性（PASS）

### 3.1 levels

| 級 | level/label | price | pool | trees | traits 數 | special | text | attributes |
|---|---|---|---|---|---|---:|---|---|---|
| D | D／D級 | D+1000 | null | 1 條（開啓 假面騎士 Amazons專屬道具） | 5 | 有（原文無句末標點） | null | 力量+2，耐力+2 |
| C | C／C級 | C+2000 | null | [] | 4 | 有 | null | 力量+3，耐力+3 |
| B | B／B級 | B+4000 | null | [] | 5 | 有 | null | 力量+4，耐力+4 |

- 三列均含必填 `level,label,price,pool,trees,traits,text`，另有 `special,attributes`。`text: null` 合理：原文本級除價格／屬性／特性／特殊外無級別敘述段，特性正文在 features。
- C/B 原文沒有「能量池」行，`pool: null` 與原文不顯示相符；D 原文「能量池：無」以 null 表示（專案慣例，826 列如此）。`trees: []` 對應原文「技能樹：無」。
- **與建檔報告的小差異（非 JSON 錯）**：報告 §一 寫「等級列 D／C／B 各 10 欄（含 attributes、branch）」，但最終 JSON 三列皆為 9 鍵、**沒有 `branch`**。`branch` 非 check 必填、絕大多數既有 JSON 的 level row 也沒有（725 no_branch／183 has_branch），渲染正常。這是報告自述過時／不一致，不改 JSON。

### 3.2 traits ↔ features

- 三級 traits 共 5＋4＋5＝14 項；features 共 15 項＝14 核心＋1 個 D 的 `開放專屬道具`（`tree` 欄，不在 traits 行）。
- 14 個核心 trait 全部找到 **同名、同級、同 rank** 的 feature；無缺、無 rank 不符、無重複 (level,name)。
- `開放專屬道具`：原 block 22 是 D 級 body 的樹權限段（原文本來就不在 block 11 特性行），以 features item + `tree` 落點，renderer 把它放到「技能樹特性」區而不是「其他特性」。這是唯一 `FEATURE WITHOUT TRAIT` 的結構例外，屬 renderer 支援的 tree feature，合理。
- 順序：`traits` 依原特性行順序；features 依原文詳述順序（B 的 `野性直覺`／`野性堅韌` 兩處順序不同是原文本來如此）。不影響對應。

### 3.3 「失去基因鎖」原文層級（重要）

- 原文 **只有一段規則全文**（block 5：`失去基因鎖：因爲你的基因序列已經被Amazons細胞所改變了…同時，你每級獲得一個同級特性。`，98 字），位置在 D級 之前，屬頁級規則。
- 該負特性在原文 **被三級特性列各引用一次**：block 11 `失去基因鎖（負特性）`、block 27 `失去基因鎖（負特性）`、block 38 `失去基因鎖（負特性）`。
- JSON：`prose/失去基因鎖` 收 block 5 全文一次；D/C/B 三個 feature 也各以**完全相同**的 98 字掛回，rank 均為 `負特性`；traits 各列一次 `失去基因鎖／負特性`。
- 因此：**不是原文兩處不同規則，也不是 JSON 文字不一致**；是同一段原文為滿足「trait 要掛得到全文」及保留頁級 prose 而做的表示層重複。三級需要各自 feature 才能讓 renderer 以 (level,name) 掛文；prose 則保留原文的頁首位置。兩邊都不刪，維持現狀。
- 原文特性列另有 4 個 D/C/B 重複的 `Amazons`、`加值轉化`（各級文字不同：Amazons 三級內容不同；加值轉化三級同文）皆為原文本就分級重列，正常。

### 3.4 skills（5 件道具）

| 道具 | 原 blocks | price（原文） | JSON level | 依據 |
|---|---:|---|---|---|
| Amazons記錄器 | 45–53 | 500 | **null** | 原文無等級字樣；純點數價 |
| 新Amazons記錄器 | 54–61 | D+500 | D | 價格前綴 |
| A mazons驅動器 | 62–75 | D+2000 | D | 價格前綴 |
| 新Amazons驅動器 | 76–93 | C+2000 | C | 價格前綴 |
| 高濃縮蛋白質藥劑 | 94–100 | 200 | **null** | 原文無等級字樣；純點數價 |

- 每項欄位：`name, level, price, branch, prerequisite, action, cost, range, area, target, duration, text, effect, note`（14 鍵）。`branch` 均為 `假面騎士 Amazons專屬道具`；`prerequisite` 均為 `Amazons 改造`（去掉「前提：」）；action/cost/range/area/target/duration/note 為 null，原文無此類欄位（道具不是主動技能），合理。
- **level 判定**：原文五件均無「等級：」欄；三件價格明確寫 `D+…`、`C+…`，以價格前綴取 D／D／C 是合理分組。兩件只寫 `價格：500`、`價格：200`（block 47、96），是**道具點數價**而非階級價，原文無等級依據，設 `null` 而非猜 D 級，符合「不確定就 null、疑義不改」。`price` 保留原樣 `500`／`200`，未自行補成 `D+500` 等。
- **題目所述「有 3 條 level 為 None」與實檔不符**：最終 JSON 只有 **2 條** None（Amazons記錄器、高濃縮蛋白質藥劑）；其餘 3 條為 D／D／C。本覆核未找到第三條 None。
- 五件皆為「前提：Amazons 改造」＋「價格」＋「本質：特異本質／分類：裝置或消耗品／體積：1」＋描述／能力效果，屬**可購買道具**。schema 無獨立 items kind，放 `skills`（非 `features`）是正確歸類；它們不是特性，不應改 features。`text` 放本質／分類／體積／描述（含續段 52、83），`effect` 放道具能力（53、61、69–75、84–93、100）。無混入下一道具名稱，見 2.3。
- `新Amazons驅動器` 原文描述續段 83 被放進 `text`（正確，屬「描述」流），能力段 84 起才進 `effect`；`高濃縮蛋白質藥劑` 原文無「描述：」，`text` 只有本質／分類／體積，不替它補字，正確。

---

## 四、判斷取捨是否合理（PASS）

1. **失去基因鎖**：保留 prose＋三級 feature，文字同一來源、完全一致；原文一段全文＋三處引用。判定合理（見 3.3）。不因「看起來重複」而硬刪任一側。
2. **B 級 `####` 道具**：md-v2 把道具標題置於 B 級「開放專屬道具」下並自行用 `####`／`#####` 分層；原文的 `####` 道具本質是**可購買道具**（前提、價格、本質、分類、體積、描述、效果），歸 `skills` 而非 `features` 正確。其從屬小標（Amazons盔甲、戰鬥者握柄等）無獨立價格，留在對應道具 `effect`，不臆造新 skill/feature。
3. **總綱**：`type: 改造`、`essence: 特異本質`、`prerequisite: null`、`oncePrice: null`；無 levels/features/skills；summary＝原文前言（block 1「假面騎士」）＋總描述（block 3 去前綴）＋blocks 4–5，全文皆在；block 2 本質進 essence；「變身」「額外特性」為兩條 prose，全文在。總綱頁無等級／價格／特性軸，不造資料，正確。
4. **名稱**：
   - Amazon：原文 block 1 為 `假面騎士 Amazons`（有空格、複數 s）；JSON `name` 依任務／目錄用 `假面騎士Amazon`。該差異不影響規則文字，且原字樣仍完整出現在樹名 `假面騎士 Amazons專屬道具` 中；建檔報告已披露，維持。
   - 總綱：原文 `<title>`／目錄為「總綱」、正文首行為「假面騎士」；JSON 用複合名 `假面騎士（總綱）` 以便與個別改造區分，`id` 仍 `gaizao_假面騎士_總綱`、`source` 正確。該名稱非原文逐字，但屬既有命名取捨且不影響玩家規則，未改。
5. **原文疑點照錄不校對**：成長盔甲兩次「C級」、`假面騎士Amazons NeoAmazon Neo之爪`、`對多爲友好`、`使用該變生器`、`完美控制直接體內`、`A mazons驅動器` 等皆原文如此；JSON 保留，未修正。正確（原文保真優先）。

---

## 五、玩家向衛生（PASS）

- 對兩份 JSON 全部字串葉節點（Amazon 154、總綱 13）套題目 regex：
  `§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄` → **0 命中**。
- 延伸檢查 `REG|摘要|TODO|FIXME|待查|疑義|存疑|段\d` → 0 命中。
- `notes` 皆 `[]`；無 `ref`、無內部備註、無段號、無編輯標記。section title 亦無命中。
- 渲染 HTML：無「其他特性」、無 `>None<`／`>null<` 外露、無內部備註；tree feature 的「技能樹特性」是 renderer UI 標題。

---

## 六、可執行驗證（PASS）

實際執行（cwd `D:\Codex\UHTRPG rulebook`）：

```
python build/check_resource_json.py data/gaizao/gaizao_假面騎士Amazon.json data/gaizao/gaizao_假面騎士_總綱.json
→ PASS data/gaizao/gaizao_假面騎士Amazon.json {'name':'假面騎士Amazon','levels':3,'features':15,'skills':5,'prose':1,...}
→ PASS data/gaizao/gaizao_假面騎士_總綱.json {'name':'假面騎士（總綱）','levels':0,'features':0,'skills':0,'prose':2,...}
→ files 2 bad 0, exit 0

python build/render_resource.py data/gaizao/gaizao_假面騎士Amazon.json data/gaizao/gaizao_假面騎士_總綱.json
→ rendered …\reader\samples\gaizao_假面騎士Amazon.html 38916 chars
→ rendered …\reader\samples\gaizao_假面騎士_總綱.html 23468 chars
→ exit 0
```

渲染後 HTML 核對：

- Amazon：`level-card` 3 個；`tb` 14 個、`tb-text` 14 個（**14/14 核心 traits 都掛到特性全文**）；`其他特性` 0 次、`id="extra-features"` 0；`技能樹特性` 1 區（`開放專屬道具`，D，全文「你現在獲得購買專屬道具的權限。」）；skill 卡片 5 張（價格 500／200／D+500／D+2000／C+2000 都顯示）；兩條 prose 中「失去基因鎖」在頁尾。
- 總綱：`其他特性` 0；`h2` 為「變身」「額外特性」；「變身」與「額外特性」全文皆在。
- 註：報告 §七 寫 Amazon 輸出 38,964 chars；本次重新 render 為 38,916 chars（總綱同為 23,468）。差異原因未追（可能是報告寫作時版本不同），以本次實際輸出為準；不影響內容判定。

---

## 七、修正

- **沒有確認錯誤 → 未修改兩份 JSON**（全程 SHA-256 與覆核最終版本一致）。
- 題目要求的 render 已執行（更新兩份 reader/samples HTML）；未跑索引／站點腳本；未改其他既有檔。
- 覆核用暫存腳本／輸出（`work/rules-research/_r2_*`）已清除，只留本報告。

---

## 八、問題清單（原文證據、已修／未修）

| # | 問題／疑點 | 原文證據 | 判定 | 已修？ |
|---:|---|---|---|---|
| 1 | 6 段 JSON 文字不是原始 block 的**嚴格**子串 | 原 blocks 69、82、90–93 段內含 `\r\n`（如 `Condorer \r\nCore`）；JSON 為單空格 | 顯示空白正規化，非文字／標點改寫；建檔報告已披露。還原 CRLF 會使 renderer 把一句切成兩段，反而不符原渲染 | 未修（不認定錯誤） |
| 2 | 失去基因鎖 prose 與 D/C/B feature 重複 | block 5 為唯一規則全文；blocks 11／27／38 只在特性列引用 `失去基因鎖（負特性）` | 原文一段全文＋三處 trait 引用；JSON 文字完全一致、無規則矛盾。prose 保留頁級位置、三級 feature 供 renderer 掛文；屬表示層重複 | 未修（非錯誤） |
| 3 | 建檔報告說 levels row 有 10 欄含 `branch` | 報告 §一；最終 JSON 3 列均 9 鍵、無 `branch`；schema 不要求、既有資料多數無此鍵 | 報告自述過時／不一致，非 JSON 錯誤 | 未修 JSON；本報告記錄 |
| 4 | 題目稱有「3 條 level 為 None」 | 最終 JSON 僅 2 條（Amazons記錄器、高濃縮蛋白質藥劑）；另 3 條為 D／D／C | 題目計數與實檔不符；2 條 null 皆為純點數價、原文無等級，判定正確 | 不適用（未改） |
| 5 | 兩件裸價道具的 level 是否應推為 D？ | blocks 47／96 僅「價格：500」「價格：200」；blocks 56／64／78 明寫 D+500／D+2000／C+2000；整頁無道具等級欄 | 裸價是道具點數價、無階級依據，level=null 保守正確；不自行補 D | 未修（正確） |
| 6 | 原文 `## 失去基因鎖` 究竟是 prose 還是 D 特性？ | block 5 在 D級 之前、以 `失去基因鎖：` 開頭；D/C/B 特性列都列此負特性 | 兩者皆是：頁級規則全文＋各級 trait 引用；JSON 兩邊都留，合理 | 未修 |
| 7 | B 級 `####` 道具是否應為 features？ | blocks 45–100 每件有前提、價格、本質／分類／體積、描述、效果；五件標價、無 trait 標記 | 是可購買道具，歸 skills 正確；放 features 會錯 | 未修（正確） |
| 8 | 總綱是否誤造成有等級／價格？ | 原 13 blocks 無等級、無價格、無 traits 行；block 6–13 為一般規則 | type=改造、oncePrice=null、無 levels/features/skills、summary 含前言、兩條 prose 全文，正確 | 未修 |
| 9 | `name` 與原 block 1 不完全逐字 | Amazon block 1 `假面騎士 Amazons` vs JSON `假面騎士Amazon`；總綱 block 1 `假面騎士` / title `總綱` vs `假面騎士（總綱）` | 依目錄／任務命名，報告已披露；不影響規則欄位 | 未修（取捨） |
| 10 | 原文異文／疑誤（成長盔甲兩次 C級、`NeoAmazon Neo之爪` 等） | blocks 75、93、53 等原文如此 | 照原文保留，不擅改，正確 | 未修（正確） |

---

## 遺留疑點／附帶觀察（不改 JSON）

1. **失去基因鎖呈現重複**：頁面（若在閱讀視圖）同一段 98 字規則會在 D/C/B 三個 trait 及頁尾 prose 各出現一次；這是 schema／renderer 掛文所需與原文頁級 prose 並存的結果，非內容錯誤。若日後專案導入「共用特性文字參照」機制可再評估，本批不應刪任一側。
2. **renderer 觀察（非本批 JSON 錯誤）**：
   - 現行 `render_skills` 不輸出 `prerequisite` 欄，JSON 內 5 件道具的 `Amazons 改造` 前提在 HTML 中看不到（`前提` 0 次命中）。題目未要求修正 renderer，且不得改其他檔，故僅記錄。
   - 無等級道具（level=null）被 renderer 歸在空白組、排在 D/C 之前，故頁面顯示順序為「Amazons記錄器、高濃縮蛋白質藥劑、D：新記錄器、D：A mazons驅動器、C：新驅動器」，與 JSON items 的原文順序（記錄器→新記錄器→驅動器→新驅動器→藥劑）不同。是 renderer 分組效果，不影響內容完整性；本覆核未為此臆改 level。
3. **建檔報告小差異**：§一 所述 levels row 10 欄（含 branch）與實檔不符（實際 9 欄無 branch）；§七 Amazon render 字數 38,964 與本次 38,916 不同。推測為報告寫成後 JSON／版本有微調，非規則內容問題。
4. **無確認錯誤、無需修正項目**；兩份 JSON 可直接沿用目前版本。
