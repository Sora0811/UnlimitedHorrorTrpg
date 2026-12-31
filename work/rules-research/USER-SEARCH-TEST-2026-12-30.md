# 使用者視角搜尋測試（2026-12-30）

測試對象：線上 reader 搜尋面板（`reader/index.html?q=…`，2026-12-30 上線版）＋物品總覽頁（`reader/samples/items_overview.html`）。
方法：① 依 `reader/script.js` 的實際邏輯（itemMatches = name+summary 子字串；頁面命中 = `search-index.json` 的 title+內文的子字串；term 卡 = `terms.json` 的 exact/aka/prefix）對 **45 條自然查詢**做全量模擬；② 線上實際開 8 條查詢截圖（`work/UserEvalShots/search_*.png`）；③ 對「索引漏掉多少」做定量比對（`work/_searchtest.py`、`work/_searchgap.py`、`work/_overviewtest.py`，原始表 `_searchtest_raw.json`）。

## 一句話結論
**熱門名字／技能名／專長等級名導向的搜尋已可用**（有詞條卡、類型 chips、等級/價格/前提、可分享 `?q=`）；但**資源本體頁、深層文字、價格/等級、分類名、多詞輸入**是目前的洞，**命中連結只到頁頂沒有錨點**，大量結果時 panel 會一次畫爆。以下逐項給證據。

## 一、測了哪些（全 45 條見 `_searchtest_raw.json`，這裡節錄）

| 查詢 | 意圖 | 項目 | 頁面 | 判定 | 備註 |
|---|---|---:|---:|---|---|
| 空氣槍 | 物品名 | 1 | 1 | ✅ | 物品卡：價格 D+100、Lv D、分類 手槍 |
| IXA變身器 | 物品名 | 1 | 2 | ✅ | |
| 暗器大師 | 專長名 | 4 | 3 | ✅ | 1 張專長卡＋其他資源同名段落 |
| 袖裏乾坤 | 專長等級名 | 1 | 1 | ✅ | 命中「專長 暗器大師」卡，摘要列出 1~5 級名稱並 highlight |
| 自愈 | 元氣用法 | 7 | 7 | ✅ | 含 能量池/元氣 的「自愈」技能卡 |
| 火球術 | 法術 | 2 | 12 | ✅ | 法師稱號＋通用C級法術 各 1 |
| 火遁 | 忍術 | 8 | 6 | ✅ | 火遁 7 技能 |
| 破甲 | 詞條 | 368 | 440 | ⚠️ | **詞條卡「破甲」＋破甲 2/3/4/6/8/10 chips**（好）；但 368 項、198 組、部分組被截 12 個 |
| 專長 | 類別 | 152（專長只 44） | 231 | ❌ | 130 張專長卡中只有 44 張 summary 含「專長」；「超魔專長」只 4/25；「輪迴隊」0 張專長卡 |
| 查克拉概述 | 能量池本體頁 | **0** | 1 | ❌ | 唯一命中是「頁面全文命中」連到**舊 md-v2 頁**；新的一頁介紹從搜尋不可達 |
| 查克拉 | 能量池 | 19 | 26 | ⚠️ | 19 項皆是技能/特性/瞳術；能量池 查克拉本體頁 0 卡 |
| 元氣 | 能量池 | 19 | 29 | ⚠️ | 含元氣 9 個用法技能 ✅；但本體頁無卡 |
| 仙風雲體術 | 技藝名（prose-only 頁） | **0** | 2 | ❌ | 技藝 36 檔無卡（levels/prose-only），搜名字只得舊頁 |
| D+1000 | 價格 | 12 | 268 | ❌ | 價格不是比對欄位；12 項只是剛好 summary 出現此字串 |
| D級 | 等級 | 124 | 268 | ❌ | level 不是比對欄位；全資料 268 檔有「D級」 |
| 能量池 | 概念/類別 | 156 | 603 | ⚠️ | 名字/摘要剛好含「能量池」者；61 檔能量池本體頁幾乎都沒被當卡 |
| 物品 | 類別 | 228 | 394 | ⚠️ | 詞條 prefix 命中「物品前提」卡；物品卡只 24 |
| 技能樹 | 概念 | 105 | 590 | ⚠️ | summary 命中的特性居多 |
| 元氣 池 | 多詞（有空白） | 0 | 0 | ❌ | 「沒有符合的結果」——純子字串，不切詞 |
| 元气 | 簡體 | 0 | 0 | ❌ | 無簡繁正規化 |
| 力場武器 | 物品能力名 | 1 | 12 | ❌ | 命中的是「物品改造」頁同名附魔，不是 空氣槍 的 abilities「力場武器」 |
| 衝擊武器 | 空氣槍 ability 名 | **0** | 0 | ❌ | 全資料 3 檔有（items 3＋skills 1），但都不在 name/summary |
| 額外攻擊 | 常見規則詞 | 4 | 25 | ❌ | 全資料 25 檔有；21 檔無任何 item hit（skills 13、items 7、levels 4、attachments 1） |
| 增幅 | 常見欄位詞 | 175 | 270 | ⚠️ | 257 檔有「增幅」，180 檔無 hit（skills 423、items 36、features 21…） |
| 傷害 | 超常見詞 | 2697 | 930 | ⚠️ | 616 組、大量組 >12；panel 一次生成上千卡 |
| 能量 | 超常見詞 | 1135 | 879 | ⚠️ | 399 組；詞條 prefix 顯示「能量武器」卡 |
| 輪迴隊 | 類別名 | 9 | 40 | ❌ | 0 張輪迴隊專長卡 |
| 絕對不存在的詞 | 空結果 | 0 | 0 | ✅ | 訊息清楚「沒有符合的結果」 |

截圖：`search_破甲.png`、`search_查克拉概述.png`、`search_袖裏乾坤.png`、`search_專長.png`、`search_D_1000.png`、`search_能量.png`、`search_元氣_池.png`、`search_絕對不存在的詞.png`。

## 二、做得好（要保留）
1. **名字導向命中正確**：物品（空氣槍/IXA變身器）、專長（暗器大師、袖裏乾坤）、技能（自愈/火球術/火遁）、詞條（破甲/破甲N chips）。卡片有 kind 徽章、Lv、價格、技能樹/附屬、前提、摘要 highlight。
2. **專長等稽名前綴可搜**：專長卡 summary 放 `1 級：袖裏乾坤；2 級：…`，所以「袖裏乾坤」查得到並正確指向 暗器大師。
3. **詞條卡（terms.json）品質好**：破甲出現定義＋出處 p9＋93 頁使用＋參數 chips；破甲 2/3/4/6/8/10 可點。
4. **空結果訊息清楚**、`?q=` 可分享、type chips 可再篩（全部/技能/特性/物品/附屬/專長）。
5. 物品總覽頁：三視圖＋本質下拉可用；空氣槍、手槍、盾牌、藥水、劍等名稱/分類/摘要查詢有結果。

## 三、問題（依嚴重度；含證據與建議）

### P0-1　75 份資源沒有「卡」：本體頁搜不到，只回到舊頁
- 無卡文件：**75 檔**＝能量池 22（查克拉概述/魔力概述/精神力概述/內力概述/靈力概述/道力概述/妖力概述/劍氣/忍術概述/死氣之火? no… ；`nengliangchi` 22 檔 prose-only）、技藝 36（levels/prose-only，如 仙風雲體術）、稱號 5（CO指揮官/楷覆功/槍俠/不動の大圖書館…）、血統 4（總綱）、改造 8（總綱）。
- 實測：「查克拉概述」→ `項目 0 個、頁面 1 個`，唯一命中是**頁面全文命中 → 舊 md-v2 頁**；新樣張的一頁介紹完全從搜尋入口不可達（截圖 `search_查克拉概述.png`）。
- 建議：`build_item_index.py` 對 **1,158 檔每檔補一張「資源卡」**（無 items/skills/features 者；name=頁名，kind 用 type〔能量池/技藝/稱號/血統/改造/資源〕，summary=summary 或首段 prose），並讓「頁面全文命中」在該資源已有新樣張頁時優先連新頁（舊 `search-index` 只作 fallback 或用來做「內文命中」但不對外主 link）。可先只做卡、後做 page redirect。

### P0-2　索引只比 name＋summary（前 90 字）：能力名、後段文、價格、等級都搜不到
- 定量（`_searchgap.py`）：「D+1000」全資料 306 檔有，索引只 12 項（漏 skills 300、items 136、levels 194）；「D級」268 檔有，索引 124 項（漏 levels 121、skills 84、features 41）；「能量池」508 檔有，索引 156 項（漏 levels 249、skills 73、items 69）；「增幅」257 檔有、索引 175 項（漏 skills 423、items 36）；「衝擊武器」3 檔有、索引 0。
- 具體：「衝擊武器」是 空氣槍 的 abilities 名 → 0 項目命中（「力場武器」查到的是別頁同名附魔，不是 空氣槍）；物品 summary 只用 `text`（前 90 字），abilities/stats 全沒進去。
- 建議：索引卡新增可搜欄位 `extra`（或擴充 summary）：物品＝abilities 名＋stat 值＋category/level/price；技能＝effect 後段；特性＝全文；專長＝已含 levels prose。`script.js` 的 `itemMatches` 改為 `name||summary||extra`。**price / level 另外做成可比對欄位**（或 UI filter：等級 D~S、價格含 D+1000），不然「想找 D+1000 的東西」只能靠內文巧合。
- 另註：`itemMatches` 目前會把「物品」「專長」本身也當一般關鍵字比對 summary → 泛詞（能量 1135 項、傷害 2697 項）大量命中，篩選價值低；有了 `extra` 與 kind/level/price filter 才能解決。

### P0-3　點命中只開頁面頂端（沒有錨點）
- `renderItemHits` 的 href 只有 `samples/<rid>.html`（`script.js` 408 行），沒有 `#...`。`render_resource.py` 目前只有 section `#s{i}`、物品 `#item-{sec}-{j}`；feature/skill/attachment 的 `<article class="feature|skill">` 沒 id。
- 實測：「破甲打擊」在 戰士 頁（很長）；點擊落頁頂，要自己找。專長卡只 1 張/頁（影響小），技能/特性/物品影響大。
- 建議：renderer 給 feature/skill/attachment/child 卡加 id（如 `f-{sec}-{j}`／`k-{sec}-{j}`／`a-{sec}-{j}`），index 卡加 `anchor` 欄（物品用現成 `item-{sec}-{j}`），`renderItemHits` 的 href 拼 `#<anchor>`。

### P0-4　分類名搜不到該類專長（卡上沒有 category 文字）
- 130 張專長卡 summary＝levels 標籤＋prose，沒寫「戰鬥專長」「超魔專長」「輪迴隊專長」：搜「專長」只 44 張、搜「超魔專長」只 4 張（共 25）、搜「輪迴隊」0 張專長卡（截圖 `search_專長.png`）。
- 建議：專長卡 summary 前綴類別（`【超魔專長·一階】…`），或 `itemMatches` 比 `category/subcategory`（cards 加欄位）。同類：能量池本體頁若補資源卡，卡上帶「能量池」kind 文字可解決「能量池」泛查。

### P1-1　多詞／空白／簡體完全無結果
- 「元氣 池」→ 0（沒有詞切分）、「元气」→ 0（簡體）。使用者很常打「元氣 池」「火球 法術」。
- 建議：查詢按空白切 token，**各 token 都需命中**（name/summary/extra 任一）；簡→繁用一張常用對照表 normalize（至少幾百個常用字）或同義提示。

### P1-2　大量結果：無上限渲染、每組截 12 無告知
- 「傷害」2,697 項/616 組、「能量」1,135 項/399 組；`renderItemHits` 一次 `appendChild` 全部組（每組最多 12 張卡）→ 量大時 DCL 重、面板超長。每組 `slice(0,12)` 直接丟掉多出的（例如 符咒術 技能樹 12 項全顯但 貝薩因都 38 項只顯 12），沒有「還有 N 個」。
- 建議：初始只渲染前 20–30 組＋「顯示更多」；組內改「前 6 ＋ 還有 N 個」或連結到該資源頁。輸入框 `input` 事件每次都 runSearch（無 debounce），可加 150–200ms debounce。

### P1-3　頁面全文命中連到舊頁（與新樣張並存）
- 「查克拉概述」唯一命中是舊 `資源/能量池/查克拉概述/` 頁（`search-index.json` 1,083 頁全部是 md-v2 舊頁）。新樣張已有 1,132 頁，但全文本索引沒走它。
- 建議：當資源 id 有對應樣張時，page hit 的 `p` 改指樣張（或顯示兩個連結）；否則「新的一頁介紹」的設計在搜尋動線上被繞過。

### P1-4　物品總覽頁搜尋欄位少
- 只比 name/category/text 前 70 字：「衝擊武器」0（空氣槍 ability）、「魔法奇物」0（不是 category）、「無支線」0（level）、「D+1000」1（只有名稱含者）、「特異本質」0（需用下拉）；「D」119 只是文字巧合。
- 建議：`x` 擴充為 abilities 名＋stats 摘要；match 納入 level/type（derive_type）與 price；或加「等級」「類型」下拉。

### P2（小）
- 詞條 prefix 太寬：搜「能量」→ 顯示「能量武器」詞條卡（能量為其 prefix）；搜「物品」→「物品前提」卡。不算錯但會讓人以為問的是別的東西。可只對 exact/aka 出卡，prefix 僅在無其他結果時提示。
- `search-index.json` 12.02 MB ＋ `items.json` 7.28 MB 全部下載才能搜（第一次搜尋會 load 兩個大檔）；可用 gzip/拆分或精簡 summary。

## 四、建議修復順序（估工）
1. **S（小改、高回報）**：F1 資源卡＋F4 專長 category 文字、F3 錨點（renderer id＋index anchor＋script href）、F5 空白切詞＋F6 簡繁 normalize。
2. **M**：F2 索引 `extra`（物品 abilities/stats、技能 effect）＋price/level 可搜/filter；F9 總覽 match/欄位擴充；F7/P1-2 顯示上限與「更多」；F debounce。
3. **L**：P1-3 page hit 轉新樣張；`search-index` 重建（新樣張全文）——這個才真的讓「全文搜尋」用新資料。
4. 另：`items_overview.html` 的「依類型」分類目前 DOTA/升級/附魔類多落「其他」（derive_type 可細分：合成/升級/附魔/改造/奇物/消耗品）。

## 五、範圍說明（2026-12-30 測試）
- 本次只做測試與文件，**未改任何站點程式或資料**。測試腳本暫存 `work/_searchtest.py`、`work/_searchgap.py`、`work/_overviewtest.py`、`work/rules-research/_searchtest_raw.json`。

## 六、修補記錄（2026-12-31：S→M 已實作）

### S（小改）
1. **資源頁卡**：`build_item_index.py` 為每份資源（除專長＝專長卡、子資源＝父頁子資源卡）加一張 `kind:"資源·<type>"` 卡（例：資源·能量池／資源·物品／資源·技藝）＋summary（無 summary 取首段 prose）→ 查克拉概述、仙風雲體術、元氣（本體頁）、物品頁名…都能搜到。共 **1,002** 張資源卡（稱號 168、改造 178、魔導書 20、修真 17、瞳術 30、血統 216、技藝 209、物品 103、能量池 61）。
2. **專長類別**：專長卡 summary 前置 `【戰鬥專長】`／`【超魔專長·一階】`… → 搜「專長」130 張、搜「超魔專長」25 張、搜「輪迴隊」31 張（原本 44／4／0）。
3. **錨點**：`render_resource.py` 加 `id`：技能 `k-{sec}-{j}`、附屬 `a-{sec}-{j}`、物品 `item-{sec}-{j}`（既有）、特性 trait-block `f-{sec}-{j}`（首現）、features leftover（技能樹特性／其他特性）`_a`；`build_item_index.py` 每卡加 `anchor`；`script.js` 命中連結改 `samples/<rid>.html#anchor`。專長卡 anchor=`s{section}`（等級段）。全部 **14,801** 個 anchor 在樣張中可解析（`work/_anchor_check.py`：0 missing、0 dup id；overview 1,773 物品錨點 0 bad）。
4. **空白切詞＋簡→繁**：`script.js` 內嵌 2,644 對單字 S2T（zhconv zh-tw 產生；查詢與索引文字同轉換）；查詢以空白切 token、全部命中才顯示 →「元氣 池」→ 1 資源卡；「元气」→ 30 個項目（含 元氣 頁卡）。
5. **term prefix**：findTerm 只有 exact／aka 才出詞條卡（或無其他結果時）；搜「能量」不再跳「能量武器」卡。

### M（中改）
6. **索引 extra（深層文字）**：每卡加 `extra`（物品＝stats＋abilities 名/文＋說明，最多 520 字；技能＝meta＋text＋effect 480 字；特性 420 字；附屬 360 字；專長 420 字）＋ `category`；`itemMatches` 比 name/summary/extra/kind/category/level＋「級」/price。
   - 驗證：`衝擊武器` 0→4 項（空氣槍 item-0-0、空氣炮、重擊棍棒、步擲明王變化）；`力場武器` 1→14；`D+1000` 12→881（物品 132、技能 310、特性 425…）；`D級` 124→3,605；`能量池` 156→423（含 61 張 資源·能量池）；`破甲` 368→1,261。
7. **結果上限／更多**：每群最多 8、首次最多 20 群＋「顯示更多資源群組（還有 N 組）」；每群超出顯示「此資源還有 N 個命中」；kind chips 依數量排序（前 7＋「+ 其他 N 類」可展開、chip 帶數量）；面板 `max-height: calc(100vh - 110px); overflow-y:auto`；輸入 180ms debounce；命中在 extra（不在名/摘要）時顯示「內文：…」snippet（跳脫 HTML＋highlight）。
8. **頁面全文命中 → 新樣張**：`data/index/page_map.json`（舊 `search-index` 的 p 去尾斜線 → resource_id，來源唯一者 **1,000** 筆；1,083 頁中 999 頁可映〔總綱 1 頁重複／未轉 7 頁／規則 64 頁／專長共用來源 7 來源除外〕）；`script.js` 有映射就開 `samples/<rid>.html` 新分頁，否則維持舊頁 `navigate`。
9. **物品總覽**：`make_items_overview.py` 的 `x` 擴充為 text＋stats＋abilities（前 240 字），match 加 type/level/price/essence → 「衝擊武器」0→3（空氣槍/空氣炮/重擊棍棒）、「無支線」0→123、「特異本質」0→320、「D+1000」1→130；placeholder 更新。

### 資料/檔案狀態
- `data/index/items.json`：**15,831 卡**（特性 6,042／技能 6,332／附屬 526／物品 1,773／專長 130／子資源 26／資源·* 1,002）；feature/skill/attachment 卡 id 尾加 `/{j}` 保唯一（+130 張重複名）、唯讀欄位 anchor/extra/category 新增。
- `reader/samples/*`：1,158 頁全部重 render（僅加 id；內容語意不變）；`items_overview.html`、`index.html` 重建。
- data/*.json 未改（全站 1,158 JSON PASS 維持）。
- 獨立覆核：`_SEARCH_SM_REVIEW.md`（PASS；4 已修、1 未修不阻斷）：修了 ① S2T 表含非 BMP 字（𣈶、𣯶）時以 UTF-16 code unit 切表錯位 → 改 Array.from/for...of/regex u（2,644 對逐對 Node 驗證）；② `mark()` 未跳脫 → 先 escHtml（索引有 `天使：<封解主（Michael）>`）；③ 多詞 snippet 標記長度用 q.length → 改實際命中 token 長度；④ 搜尋併發競態 → 共用 in-flight Promise＋SEARCH_RUN 版本號+submit 清 debounce。未修：樣張 `sec-<hash>` 因 Python hash randomization 抖動（要重 render 1158 檔才修，另案）。commit：`cf92efaa`（S>M 本體）、`5d9cbef0`（R2 修正＋報告）。
- 仍未做（L/P2）：`search-index.json`（12 MB，1,083 舊頁全文）換成新樣張全文／瘦身；`items_overview` 的 derive_type 對「魔法奇物」等類名仍未對上（0 命中）；「魔法奇物」類別名不在 card；簡→繁表只做單字（詞彙轉換如「滑鼠」→「滑鼠」等照 zhconv 單字）。
