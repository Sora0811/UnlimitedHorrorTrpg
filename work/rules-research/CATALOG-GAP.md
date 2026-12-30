# 資源書型錄規劃｜現況缺口盤點（CATALOG-GAP）

- 日期：2026-12-21
- 倉庫：`D:\Codex\UHTRPG rulebook`，分支 `main`，HEAD `8baf36f3`（另含未推送工作樹？無；工作樹乾淨）
- 依據：`UHTRPG 2.34 資源書設計與功能規劃`（訪談整理版 1.0，2026-12-21）
- 方式：**唯讀盤點**（未改 `reader/`、`md-v2/`、v6-preview、build 產物）；本報告為唯一新增檔案。
- 未做實機瀏覽器操作（無點擊、無手機實測）；UI 相關結論來自檔案與程式碼閱讀，標為「待驗」者需重建／實測確認。
- 修訂（2026-12-21，維護者回饋）：① item 索引瘦身（分析用短卡片；詳細欄位留在詳情）；② 首批加入 **死靈法師**；③ 試行「子資料來源」：風月等 22 個召喚物／生成物由母資源分離（`data/child/`，母檔 `children` 連結）。
- 施工（2026-12-21）：已修 `build/make_reader_site.py` 截斷並以 `build/rebuild_search_index.py` 原地重建 `reader/search-index.json`（全頁全文；1,083 條、12.6 MB）。深處查詢恢復命中：滋養死靈→死靈法師 1、毒藥大師→唐門 1、納米維修機器人→機裝體 1、鈦合金零件→機裝體 1、提升-二類生命→太陽階梯 1、封鎖領域→3、鐵壁之魂→夜天之書 1、冷鋼太刀→死侍 1、特種手槍→2。仍為頁級結果、提及與取得混合（快速醫療由 21→228 筆，更明顯）→ 待 item 級索引。
- 施工（2026-12-21，item 索引首批）：新增 `build/build_item_index.py` → `data/index/items.json`（瘦身卡片；**340 張**：特性 94／技能 219／附屬 5／子資源 22；6 主資源＋22 子資源）。新 JSON：唐門（levels 4／features 8／skills 11／attachments 1）、機裝體（3／32／16）、太陽階梯（5／15／24）。驗證：滋養死靈 C C+1000 tree；納米維修機器人 D D+500；鈦合金零件 B 但 D+500；提升-二類生命 C、A 兩張。**未接 UI**（下一步：reader/script.js 讀 items.json）。
- 修正（2026-12-21）：機裝體 26 條技能樹特性（產能、電力強化、自動維修…）原本落在頁尾「其他特性」；已加 `features[].tree`（D 級 5、C 級 17、B 級 4；`build/annotate_tree_traits.py`），渲染器改為「技能樹特性」分組，頁尾「其他特性」消失；item 索引 acquisition 改 `tree`（tree 245／direct 62／attached 27／upgrade 6）。另新增樣張首頁 `reader/samples/index.html`（6 主資源＋子資料連結）與腳本 `build/make_samples_index.py`。
- 擴充（2026-12-21）：**特性內嵌子資料拆出**——死靈法師「神之本源」內嵌的風月規格（原 1078 字）拆出：特性只留 276 字＋`children: [{id,name}]` 連結；風月子頁承接召喚／屬性／能力（800 字）。死屍製作 D/C/B/A 加召喚物連結（死靈士兵／骷髏／殭屍／幽靈）。薩滿祭司 4 附屬（圖騰、幽魂狼、土元素、火元素）拆成子資料來源；「製作圖騰」只留 80 字＋圖騰連結。渲染器：特性下方顯示「→ 子資料來源：…」。掃描工具 `build/scan_embedded_children.py` → `EMBEDDED-CHILDREN-CANDIDATES.md`（7 條候選）。
- 分支選擇試行（2026-12-23，鬼滅之刃）：`options` 新 kind — 8 種呼吸法（水／炎／音／霞／雷／獸／蟲／戀）之 D/C/B/A 條文移出「呼吸法」特性（各級只留共通規則），選項區塊置於**主體等級之前**（第一次能選擇的位置上方）；列「全部（自由預覽）」狀態＋可**多選** checkbox＋清除鈕（2026-12-23 維護者回饋：位置太下面→上移；呼吸法可多選，複選方案後續再議）。選定後各級呼吸法只顯示所選流派合併條文，技能只顯示共通＋所選流派（8 個 `branch`）；狀態行列所選清單。多選僅供預覽比較（`previewMulti`），原文 D 級仍為互斥單選。53 技能 branch：共通 1／水 11／炎 5／音 3／霞 7／雷 7／獸 10／蟲 4／戀 5。工具 `build/build_kimetsu_options.py`；schema §7 options。
- 共存／搜尋（2026-12-23）：`options` 加 `allowMulti`（預設 false＝互斥 radio；鬼滅 true＝checkbox 多選，附 `rule` 原文引句「本稱號可反覆購買…修行加值可以疊加計算」）。reader 搜尋接上 `data/index/items.json`（第一版）：項目命中卡（名稱／類型／級／價／取得方式／前提／摘要）→ 依資源分組、種類 chip 篩選；下方頁面全文命中。以無頭 Edge 實測 `reader/index.html?q=滋養死靈` → 項目 1（技能 Lv C C+1000 技能樹）＋頁面 1（死靈法師）。搜尋仍用前 400→全文的 search-index（12.6 MB）。

---

## 0　結論摘要

### 可沿用的模組（概要）

| 模組 | 內容 | 可沿用點 |
|---|---|---|
| 原文與 md-v2 | `Resource/` 1,212 檔；`md-v2/` 1,023 個 md | 全文來源；閱讀頁 HTML 由 md-v2 轉出 |
| 正式閱讀站 `reader/` | 1,019 資源頁＋64 規則頁；左側樹、每頁目錄（扁平）、章節錨點、terms 詞條卡小窗、搜尋面板 | 站體、導覽、詞條卡、原文入口 |
| 索引 | `reader/search-index.json` 1,083 條（1,019 資源＋64 規則）；`reader/tags.json` 1,019 條 facets | 可作為第一版資料源；欄位需重做 |
| v6 登錄 | `work/experiment/v6/reg/` 255 檔（含 README；稱號 168、魔導書 21、瞳術 30、修真 17、血統 7、technique 7、item 2、spell 1、specialty 1） | 語意登錄、價格、分支、裁定已整理的部分 |
| v6 預覽 | `reader/v6-preview/` 25 目錄；9 個 `sections.json`；6 個頁面有複製 | 分區段／複製的先行樣板 |
| 新 JSON 樣張 | `data/title/*.json`（死靈法師／薩滿祭司／鬼滅之刃）＋`build/render_resource.py` | 機器可讀章節結構、等級卡含特性全文、複製本級 |
| 工具 | `rule_digest.py`、`reg_qa.py`、`make_reader_site.py`、`rebuild_previews.py`、`extract_tags.py`、`render_resource.py`、`check_resource_json.py` | 重生流程已存在 |

### 最早缺口（依錯誤發生順序）

1. **索引在生成時被截斷**：`build/make_reader_site.py` 的 `search.append({"t": name, "p": ..., "x": clean[:400]})` —— 每頁只索引前 400 字。深處內容搜不到：`滋養死靈` 0 筆（md-v2 死靈法師 110 KB 內有）、`毒藥大師` 0、`納米維修機器人` 0、`鈦合金零件` 0、`提升-二類生命` 0、`封鎖領域` 0、`鐵壁之魂` 0、`冷鋼太刀` 0、`特種手槍` 0（僅 `韋德裝備包` 因在前 400 字而命中 1 筆 死侍）。
2. **索引粒度＝頁**（1,083 條），不是條目：沒有技能／特性／法術級的記錄；查不到單項價格、前提、等級、能耗、動作、取得方式，也不能分「直接取得 vs 條件提升 vs 規則提及」。
3. **tags.json 欄位太粗**：每頁一筆；`price` 只取每頁第一個「價格：」；`feats` 只收前 8 個；`grades` 由頁面全域推得。CO 指揮官 `price=""`、`feats=[]`；死靈法師 `feats` 只 8 個（實際 17 特性＋多技能）。
4. **資料層沒有條目 ID／替換關係**：v6 REG 與新 JSON 都無 item 級穩定 ID、無 `replaces/replaced_by`、無取得方式欄；章節錨點為 `s{序號}-{標題slug}`（太陽階梯 `s8-提升-二類生命`（C）與 `s12-提升-二類生命`（A）同名不同序號，順序一改就漂）。
5. **玩家畫面**：只有整頁閱讀（md-v2 全文），無「查看特定等級→列先前各級與本級、被替換句標刪線」、無分支勾選／衝突提示（CO 指揮官預覽只有分區 range，無 checkbox、無衝突提示、無複製）、正式站無複製（僅 v6-preview 6 個頁面有複製）、無附屬物獨立面板；預覽目錄未被正式站 shell 連結（`reader/index.html`、`script.js`、`left.htm` 皆無 `v6-preview`）。
6. **維護**：無「提交改善」表單（reader 全站搜無 `提交改善`／Google 表單）、無「未整理」狀態標記、無批次替換流程。
7. **覆蓋**：v6 登錄資源約 254 檔 / 1,019 頁（以稱號、魔導書、瞳術、修真、血統為主）；**改造 178、物品、技藝、法術、專長、能量池、總綱**大多未登錄；v6-preview 25 目錄。

### 分開報告（原文／登錄／整合／畫面）

| 案例 | 原文 | 登錄 | 整合／預覽 | 介／索引 | 玩家畫面 | 最早缺口 |
|---|---|---|---|---|---|---|
| 滋養死靈（死靈法師技能） | 有（md-v2 110 KB） | 有（`title_死靈法師.md`） | `v6-preview/死靈回流` 存在 | 搜尋 0 筆（x 截 400） | reader 頁有、搜無 | **索引**（截斷） |
| 機裝體（快速醫療／鈦合金零件） | 有 | **無**（改造未登錄） | 無 | 快速醫療 21 筆，機裝體不在其中；鈦合金零件 0 | reader 頁有 23 KB | **登錄**（改造未做）＋索引 |
| 太陽階梯（二類生命 D→C） | 有 | **無**（改造未登錄） | 無 | `二類生命` 1 筆（在頁首）；`提升-二類生命` 0 | reader 頁 42 KB，錨點 s3/s8/s12 | **登錄**（替換關係資料） |
| 韋德裝備包（死侍改造） | 有（死侍頁） | **無**（改造未登錄） | 無 | `韋德裝備包` 1 筆（死侍）；`冷鋼太刀` 0 | 死侍頁錨點 s8/s9/s11 | **登錄＋索引**（附屬物無獨立面板） |
| CO 指揮官 | 有 | 有（`title_CO指揮官.md`） | `v6-preview/CO指揮官回流`＋`sections.json`（5 分支 range） | tags `price=""`、`feats=[]`；搜尋有標題 | reader 頁有；預覽無勾選／衝突／複製 | **登錄→tags 抽取**＋**預覽功能** |
| 劍魔／夜天之書 | 有 | 有（`grimoire_*.md`） | `劍魔回流`／`夜天回流`（夜天有複製） | 劍魔 1 筆、夜天 2 筆；`封鎖領域` 0、`鐵壁之魂` 0 | reader 頁有 | **索引**（截斷） |
| 任一未整理頁（例：物品／改造） | 有 | 無 | 無 | 搜尋命中僅就前 400 字 | reader 頁有（無狀態） | **維護／發布流程**（無改善表單／狀態） |

---

## 1　功能逐列對照表（依文件第 1 節格式）

| 需求與題號 | 案例及操作 | 現況證據（檔案、段號或網址） | 達成程度 | 可沿用部分 | 最早缺口與建議改動 | 複驗方式 |
|---|---|---|---|---|---|---|
| 價格與取得 Q05（含 Q29 效果搜尋） | 開啟有價技能（例：死靈法師「滋養死靈」C+1000；唐門技能價），比原文與搜尋摘要 | 原文：`Resource/資源/稱號/黑暗類/死靈法師/index.html`（md-v2 110,734 B 有滋養死靈）；`work/experiment/v6/reg/title_死靈法師.md`（§5 技能表有價）；reader 頁 134,677 B；search-index 死靈法師條目 x 長度 400（無滋養死靈），查 `滋養死靈` 0 筆；tags 死靈法師 price `D+1000`、feats 8 個 | **缺少** | md-v2 全文、v6 REG 技能表（含價格欄）、reader 站體 | 最早：**索引生成截 400 字**（`build/make_reader_site.py`）。其次：無 item 級索引、搜尋摘要不顯價格／前提（`reader/script.js` renderSearch 只顯標題＋x 前 80 字）。建議先由 JSON/REG 建 item 索引（price、level、action、effect、source、parent） | 搜 `滋養死靈`→期望命中 死靈法師技能並顯 C+1000、前提；對照原文；同查 唐門 技能 |
| 型錄與子型錄 Q01–02、07–09、19–20、42–45 | 打開稱號目錄→唐門（子型錄）→查技能樹／未擁有也能看；魔導書總綱按用途 | `reader/資源/` 11 個類型目錄（血統、技藝、改造、物品、修真、能量池、專長、稱號、瞳術、總綱、魔導書）＋`left.htm` 樹；reader 唐門頁 18,849 B；唐代條目僅頁級；無獨立技能樹 URL（技能樹只為頁內章節）；`reader/tags.json` 有 cats 可分類；`v6-preview/CO指揮官回流/sections.json` 有分支 range | **部分符合** | 類型目錄、左側樹、頁內目錄、tags.cats、v6 分支資料 | 頁＝原文頁，無「稱號子型錄」概念；未擁有可查已有（全站可查）但無「某稱號技能樹／稱號特性」標記與回母資源連結；技能樹無獨立網址；總綱無按用途首頁（只有原文總綱頁）。建議：型錄頁由 `data/*.json` 的 levels/sections 生成；技能樹路由 `resource/{id}/tree/{level}` | 開唐門→應見 D–A 級子目錄與技能樹入口；未擁有查技能→標母資源；查魔導書總綱頁→書目／用途入口 |
| 搜尋：字面與效果全文 Q03–06、17–19、29–34 | 查「快速醫療」「滋養死靈」「納米維修機器人」「鈦合金零件」「封鎖領域」 | `reader/search-index.json` 1,083 條（1019 資源＋64 規則）；`make_reader_site.py` `clean[:400]`（規則 300 字）；`script.js`：`SEARCH_DATA.filter` 子字串比對＋標題優先 `.sort`、`hits.slice(0,30)`、文案「實驗功能」；快速醫療 21 命中（狂戰士、夜行神龍、人偶、循環系統、金剛狼、死侍…）、滋養死靈 0、納米維修機器人 0、鈦合金零件 0、封鎖領域 0 | **缺少**（僅頁級、前 400 字子字串） | 搜尋面板 UI、`mark()`、載入器、terms 詞條卡 | 最早：索引截斷與粒度（`make_reader_site.py`）。無類型篩選、無母資源分組、無「最容易取得」預覽、無取得/提及區分、無排序（只標題命中優先）。建議索引每 item 全文（不截）、fields kind/acquisition/price/level/prereq；前端加類型 filter＋分組 | 同上；另查 快速醫療→機裝體「納米維修機器人」應為 direct acquire，構裝體規則「只有自身具備快速醫療…」只列內文提及或排除 |
| 搜尋：摘要欄位與排序 Q05–06、17–19、33 | 看搜尋結果摘要是否有來源、類型、價格、前提；排序是否限制少→易取得→價格 | `script.js` renderSearch：`<b>標題</b><span>x 前 80 字…</span>`；無類型 filter（search panel 只 head + links）；`tags.json` 有 price/grades 但搜尋未使用 | **缺少** | tags.json（可補作摘要來源）、search UI | 最早：索引欄位不足（x 無結構）。建議 hits 帶 `price/prereq/grade/kind/parent`；排序按 物品→能力、無前置→有前置、同前置再價格；同類衝突先列實例 | 同查「快速醫療」→列出 機裝體直得與構裝體提及分開；檢查摘要含類型/價格/前提提示 |
| 閱讀與手機 Q22–28、33 | 手機開「滋養死靈」：見 C+1000、動作、消耗、射程、範圍、目標、持續、B/A 升階、專業、威力值、成分；規則/風味分區；頁首大綱／回到頁首 | reader 死靈法師頁：`class="toc"` 扁平目錄（60+ 連結）、`viewport` 有、章節 `<h3 id="sN-…">`；md-v2 為原文線性全文（110 KB）；無 `<details>`、無「回到頁首」（script 只有 iframe scrollTo）、正式站頁無「複製」；v6-preview 25 目錄中 6 個有複製、0 個 `<details>`；新樣張（`reader/samples/title_死靈法師.html`）有等級卡、特性全文、複製本級 | **部分符合**（有頁面/目錄/行動 viewport；內容未結構化，手機實測待驗） | reader CSS/JS、詞條卡小窗（terms.json）、md-v2 全文、新 renderer 的等級卡與技能卡版式 | 最早：資料未分欄（原文線性）；其後：目錄扁平無折疊、無回頁首、無複製（正式站）、規則與風味未視覺分區。建議：item 頁以 JSON section 渲染（價格欄→屬性列→效果→升階），加折疊目錄、回頁首、複製 | 手機寬度 375px 開 死靈法師→檢查 滋養死靈 C+1000/消耗 3/目標/持續/B-A 升階；按複製→貼山角色卡文字完整 |
| 總覽與選級 Q10–12、35 | 太陽階梯 選 C 級：列 D 與 C 全部特性；二類生命 D→C 被替換句段刪線、新效果接續；局部修改只劃受影響句 | `reader/資源/改造/特異本質改造/太陽階梯/index.html` 42,111 B，anchor `s3-二類生命`、`s8-提升-二類生命`（C）、`s12-提升-二類生命`（A）；無 REG（改造未登錄）、無 v6-preview；reader 頁無選級／刪線／複製 | **缺少** | 章節錨點、md-v2 全文、太陽階梯 tags（feats 含二類生命／提升-二類生命） | 最早：無 item 級 ID 與替換關係（連「提升-二類生命」的 source/target 都只靠文字）；無資料能支援句段級替換。建議先登錄 改造（178 項未開始）＋為 提升- 項目建 `{replaces, replaces_scope(whole/sentence)}` | 以太陽階梯 C 選級：應見 D 的二類生命被刪線、C 新光合支出 3；對照原文三句（呼吸作用、兩段狀態並存） |
| 分支勾選／衝突預覽 Q13、Q16–19、Q39 | CO 指揮官互斥陣營／路線：勾選→預覽最終內容；衝突提示；自由預覽 | `reader/v6-preview/CO指揮官回流/sections.json`（main range 1–21、5 分支 start/end、branch=true）；頁面有「切換」3 次但無 `<input>`／checkbox／`衝突`／複製；正式站無分區段檢視 | **缺少**（僅有 range 元資料） | sections.json 分支 range、v6-preview 頁、REG CO（M-04 分支資料） | 最早：分支選定狀態與互斥關係無資料化（range 只切顯示，不是可勾選選項；無 conflict matrix）；預覽未連正式站。建議：branch/option 實體（id、parent、exclusive_with、level）、預覽器 checkbox＋衝突提示＋「自由預覽」旗 | 開 CO 預覽→勾 紅色恆星＋藍色月亮→應提示衝突且可回自由閱讀；複製時各路線分開 |
| 複製到角色卡 Q15–16 | 選定等級／分支後複製：只留仍有效之前級＋當級文字，去失效舊文、按鈕、工程註記；保留使用條件與限制 | 正式站頁無「複製」（太陽階梯頁 `複製`=False；reader/index 亦無）；`v6-preview` 6 頁有複製（自動_獵人稱號、夜天回流、荷布回流、瞳術、魔導書、魔導書回流）；新 renderer 有「複製本級」（只複製該級 raw text，未做選級/替換） | **缺少**（正式站）；樣板存在 | v6-preview 複製 JS、新 renderer `copyCard`（整張等級卡純文字） | 最早：無「目前有效內容」模型（替換關係、前級承接）。建議複製由預覽狀態生成 active content tree（去 replaced_by、留 prereq/限制），提供「複製本級／複製角色卡」 | 開太陽階梯 C→複製→文字只含 D 未被替之物＋C 新二類生命，無按鈕、無 §7 |
| 附屬物獨立面板 Q13?（Q35–39 相關） | 韋德裝備包：冷鋼太刀／特種手槍各自展開，保留由裝備包取得關係；不在母資源搜尋或限條件 | 原文 死侍頁；reader 死侍頁 anchors `s8-韋德裝備包`、`s9-冷鋼太刀`、`s11-特種手槍`（22 KB 頁）；search `韋德裝備包` 1 筆（死侍）、`冷鋼太刀` 0；無 REG（改造未登錄）；新 JSON 死靈法師 attachments 22（樣張） | **缺少**（僅頁內標題） | 頁內錨點、attachments 資料模型（新 JSON 樣張）、死侍 tags | 最早：附屬物沒有獨立實體/面板與來源關係（「由裝備包取得」只在文字）。建議 attachments 實體（id、parent、relation、searchable:false、條件）＋母頁面板 | 開死侍→韋德裝備包面板列出 2 件；查冷鋼太刀→可查到但標「附屬」並回裝備包；不以單買價計 |
| 資料要求：穩定 ID／同名／替換 Q10–16、Q35、Q39 | 太陽階梯「提升-二類生命」D/C/A 三項各自身分；僅明確替換刪線；不明保留兩段 | 全站無 item ID；reader anchor `s3-二類生命`、`s8-提升-二類生命`、`s12-提升-二類生命`（slug 帶序號，重名依位置）；v6 REG 特性名／段號有但無 ID；`data/title/*.json` 3 份無 id/per-item 欄（僅 name/level） | **缺少** | reader 錨點、v6 段號、JSON section 結構 | 最早：資料模型無 ID。建議 `id = resource_id/kind/level/name-slug`（穩定、重名帶 level），加 `replaces[]/replaced_by`、`ref`、`status`；生成時保留舊 id 對照 | 檢查 太陽階梯 三個 提升-二類生命 id 不同且不依序號；改排序後 id 不變；複製時未明關係不刪 |
| 維護：填寫／整合／複查 Q21、Q35–38、Q46–48 | 維護者依「填寫→整合→複查→發布後維護」流程；工具檢查覆蓋、重複、ID、連結、漏價；閱讀者判斷價格屬誰、效果給誰 | v6 REG 254 檔（稱號 168、魔導書 21、瞳術 30、修真 17、血統 7、technique 7、item 2、spell 1、specialty 1）；`reg_qa.py` 檢查表結構／§7 等；`rule_digest.py` 段號解析；`check_resource_json.py` 驗 3 份 JSON；無 status、無表單 | **部分符合**（有工具/登錄底稿；無完整流程） | v6 REG＋reg_qa＋rule_digest＋新 validator＋v6 報告 | 最早：v6 REG 無 item ID／status、且大部分類型未登錄；無改善表單。建議：資料層加 `status`（未整理/已登錄/待複核/已發布）、表單連結（預填 resource/url/item id）、複查 checklist 接上 ID/price 抽取 | 任選未整理頁：應可看到狀態→原文連結→改善表單預填；無需送出 |
| 發布後維護 Q46–48 | 未整理頁標狀態、留原文入口、依批次替換 | `reader/` 每頁有首頁/指南/提示 breadcrumb 與「原文」？(reader 資源頁 breadcrumb 有 guide/tips；原文另站 `Resource/`）；無「未整理」字樣；`v6-preview` 未被正式站連結；`rebuild_previews.py` 備註「reader 重建清空 reader/，預覽必須重跑」 | **缺少** | preview 生成流程、build 腳本 | 最早：無 status／批次替換機制，preview 為孤島。建議 preview 從正式站路由掛入、版本化（批次 id），正式頁標 status | 開啟任一未整理頁→狀態徽章／原文連結／改善表單；重建 reader 後 preview 仍可重建（rebuild_previews） |
| 需先備資料 Q23、Q27、Q30、Q32 | 規則錨點、各類重點欄位、效果詞彙表 | `reader/terms.json` 101,745 B 詞條卡（script.js termCard 顯示 card／aka／參數）；無「規則錨點」資料、無各類重點欄位清單、無效果詞彙表；`resource/` 規則頁 64 檔可作錨點來源 | **部分符合**（詞條表有） | terms.json、rules 頁、`work/rules-research/` 既有詞彙研究檔 | 待專題：規則頁標題→穩定錨點表、依類型欄位表、效果詞彙/同義 | （待研究） |
| 專題 Q39–41 | 人機改造／縫合怪生體改造按系統／部位分篇；全站首頁另議 | 未做（本報告僅盤點） | **待研究** | — | 需另案：分篇目錄、前置／部位限制、跨篇組合 | （另案） |
| 延後 Q13、Q16–19、Q30、Q38（部分） | 角色已有能力、角卡匯入、完整比較器、多條件篩選、AI 搜尋、平衡補丁 | 未做（預期） | **不在首輪** | — | 依文件延後 | — |
| Q49／Q50：B 方案盤點與最小試用 | 本報告＋首批 **唐門、機裝體、太陽階梯、死靈法師**（維護者追加） | 本檔 | **本輪完成** | 上述可沿用模組 | 建議先做：item 索引＋唐門/機裝體搜尋（價/前置）→太陽階梯選級/複製；死靈法師試「子資料來源」（風月等召喚物分離，`data/child/`） | 重走第 6 節案例 |

---

## 2　第 6 節抽驗清單走查（原文→登錄→整合→索引→畫面）

| 案例 | 原文 | 登錄（v6 REG） | 整合／預覽 | 索引（search／tags） | 玩家畫面（reader） | 最早缺口／備註 |
|---|---|---|---|---|---|---|
| 唐門 | 有（`Resource/資源/稱號/刺客類/唐門/`） | 有（`work/experiment/v6/reg/title_唐門.md`，168 稱號之一；AC 後） | 無唐門 preview 目錄 | search 唐門 1 筆（x 400）；`毒藥大師` 0 筆；tags price D+1000、grades D–A、feats 8 | `reader/資源/稱號/刺客類/唐門/index.html` 18,849 B；無複製 | **索引截斷**：技能詳述在 400 字後；無條目級價格；複製未做 |
| 機裝體 | 有（`Resource/資源/改造/科技本質改造/機裝體/`） | **無**（改造未登錄；`reg/` 無 改造 prefix） | 無 preview | 快速醫療 21 筆但 機裝體 不在內；納米維修機器人 0；鈦合金零件 0；tags 機裝體 8 feats（無納米維修機器人） | `reader/資源/改造/科技本質改造/機裝體/index.html` 23,572 B | **登錄最早缺**（改造未做）；其次索引；條件提升（高強度仿生陶瓷）亦無索引 |
| 滋養死靈 | 有（死靈法師頁；md-v2 110,734 B） | 有（`title_死靈法師.md`；§5 52 技能含滋養死靈） | `reader/v6-preview/死靈回流` 存在（待實測內容） | `滋養死靈` 0（死靈法師 x 400 無此詞） | `reader/資源/稱號/黑暗類/死靈法師/index.html` 134,677 B；扁平目錄、無折疊/複製/回頂 | **索引截斷**（make_reader_site.py clean[:400]）；畫面版式仍線性 |
| 太陽階梯 | 有（`Resource/資源/改造/特異本質改造/太陽階梯/`） | **無**（改造未登錄） | 無 preview | `二類生命` 1 筆（太陽階梯，D 級在前 400 字內）；`提升-二類生命` 0；tags feats 含 二類生命／提升-二類生命 | reader 42,111 B；anchors s3-二類生命、s8-提升-二類生命（C）、s12-提升-二類生命（A）；無選級/刪線/複製 | **登錄最早缺**（替換關係、ID）；錨點同名依序號不穩 |
| 韋德裝備包 | 有（死侍頁；`Resource/資源/改造/特異本質改造/X戰警系列/死侍/`） | **無**（改造未登錄） | 無 preview | `韋德裝備包` 1 筆（死侍）；`冷鋼太刀` 0、`特種手槍` 0；tags 死侍 5 feats 無裝備包 | 死侍 reader 頁 anchors `s8-韋德裝備包`、`s9-冷鋼太刀`、`s11-特種手槍`；無附屬面板 | **登錄最早缺**（附屬物實體）；索引截斷；無獨立面板 |
| 劍魔 | 有（`Resource/資源/魔導書/劍魔魔導書/`） | 有（`grimoire_劍魔魔導書.md`） | `reader/v6-preview/劍魔回流` | search 劍魔 1 筆（劍魔魔導書，x 400）；tags feats 0、grades D/DD/C/B/A | `reader/資源/魔導書/劍魔魔導書/index.html` 存在 | 深處搜不到（待實測「魔術甲冑」等）；待驗 B/A 級與書止於 A 的畫面 |
| 夜天之書 | 有（`Resource/資源/魔導書/夜天之書/`） | 有（`grimoire_夜天之書.md`） | `reader/v6-preview/夜天回流`（有複製） | search 夜天之書 2 筆（魔導書總綱、夜天之書）；`封鎖領域` 0、`鐵壁之魂` 0 | `reader/資源/魔導書/夜天之書/index.html` 存在 | **索引截斷**：法術名逐一對詳述／價格目前做不到；待驗 A 級書魔使／S 級鬼械神 |
| CO 指揮官 | 有（`Resource/資源/稱號/技巧類/CO指揮官/`） | 有（`title_CO指揮官.md`；M-04 分支） | `v6-preview/CO指揮官回流`＋`sections.json`（main 1–21、5 分支 range）；頁有「切換」但無 checkbox／衝突／複製 | tags：price ""、feats []、grades D–AA（抽取缺口）；search 標題命中 | `reader/資源/稱號/技巧類/CO指揮官/index.html` 存在 | **tags 抽取**（`extract_tags.py` 未抓到 price/feats）＋**分支勾選/衝突預覽未做** |
| 任一未整理頁 | 有（1,019 頁） | 多數無（v6 REG 254 檔） | 25 preview | search 僅前 400 字；tags 每頁粗標 | reader 有頁、無「未整理」狀態、無「提交改善」 | **維護/發布流程未做**；例：改造/物品/大部分技藝 |

---

## 3　可沿用模組與相依順序（建議）

### 可沿用

1. `Resource/`（原文）、`md-v2/`（全文）、`reader/`（站體、左側樹、頁內目錄、錨點、terms 小窗、搜尋面板）
2. `work/experiment/v6/reg/`（254 檔語意登錄：稱號 168、魔導書 21、瞳術 30、修真 17、血統 7 等）
3. `reader/v6-preview/`（25 目錄；9 個 sections.json；6 個有複製的頁）
4. `data/title/*.json` 3 份樣張＋`build/render_resource.py`（等級卡含特性全文、技能分組、複製本級）
5. 工具：`rule_digest.py`（段落）、`reg_qa.py`（結構檢查）、`make_reader_site.py`（站台生成）、`rebuild_previews.py`、`extract_tags.py`、`check_resource_json.py`
6. 已完工文件：`work/experiment/v6/TITLE-AC-REWORK-2026-12-20.md`、`SPEC-RESOURCE-v7.md`§28 AD、`REMAINING-RULINGS-TITLE-2026-12-20.md`

### 首批需補的資料（建議最小可行）

1. **item 級索引（瘦身版：只做搜尋卡／分析用）**：由 REG §3/§5 與 `data/*.json` 產出每條目（特性、技能、法術、附屬）的**短卡片**欄位：
   `id, name, kind, resource_id, parent_id, level, price, acquisition(direct/tree/apex/gift/attached/upgrade/mention), prerequisite(一句), summary(原文 1–2 句), ref`。
   **不放入索引**：動作／消耗／射程／範圍／目標／持續／完整效果全文／rank／分支細節——它們留在詳情 JSON／原文；需要時再展開。
   全站先修「md-v2 全文索引不截斷」；item 級先做 4 頁。維護者回饋：欄位別太細，分析資訊夠用就好。
2. **穩定 ID**：`{屬性前綴}_{資源名}/{子資源或 kind}/{level}/{name slug}`（重名以 level 區分；同名跨級不共用；保留 `提升-` 前綴）；舊章節錨點對照表。
3. **取得／替換關係**：前 4 頁（唐門、機裝體、太陽階梯、死靈法師）＋ 劍魔／夜天（魔導書）；「提升－X」建 replaces；分支（CO、薩滿、鬼滅）建 branch/option。
4. **摘要欄位**：price（逐級／逐項）、prereq、type、grade、parent resource、acquisition；tags 由 item 級 aggregate（修正 feats[:8]、price 第一個）。
5. **狀態與表單**：每資源 `status`（未整理／已登錄／已複核／已整合／已發布）、「提交改善」表單連結（預填 resource/url/id）。
6. **各類重點欄位表**：先由已登錄的 5 類（稱號、魔導書、瞳術、修真、血統）＋改造（Q39–41 分篇）定義。
7. **子資料來源（維護者提議，已試行於死靈法師）**：召喚物／生成物（風月等 22 項）由母資源分離成獨立子資料（`data/child/title_死靈法師__*.json`），各有 id、parent、relation、完整內容；母檔用 `children` 清單連結（`data/title/title_死靈法師.json`）。風月子資源含自己的說明、風月專屬技能樹（8 技能）、學習說明。搜尋時子資源可獨立命中，但必標 parent 與「生成（隨母資源）」。

### 相依順序（估）

| 順序 | 工作 | 依賴 | 粗估依據 |
|---|---|---|---|
| 0 | 本報告（唯讀盤點） | — | 0.5 日（已完成） |
| 1 | item 索引 v0：由 `md-v2` 全文不截斷重建 search（立即可修 400 字）；再由 3 份 JSON 樣張＋唐門/機裝體/太陽階梯/死靈法師 建 item 級（瘦身欄位） | data 結構決策 | make_reader_site.py 索引產生器小改＋重建；search UI 小改 |
| 2 | 詳情頁改版（等級卡、特性全文、技能卡）：先 3 個樣張路由／型錄 | 新 renderer、JSON | JSON 3 份已有；站整合 1–2 日 |
| 3 | 搜尋分組／摘要／排序／類型 filter | item 索引 | 前端 1–2 日 |
| 4 | 選級預覽＋替換刪線＋分支勾選＋複製 | ID/替換/分支資料 | 先太陽階梯、CO；前端 2–4 日 |
| 5 | 其他類型登錄（改造 178 起） | 流程/工具 | 每 20 頁一批約 20–40 分鐘代理；改造 178 項需數日 |
| 6 | 其餘 165 稱號轉 JSON（REG 已有） | schema 定案 | 3 份樣張每份約 20–40 分鐘代理；可批次 |
| 7 | 發布後維護：狀態、提交改善表單、批次替換 | 資料層 status | 依表單服務而定 |

### 工作量依據（現有數字）

- 資源頁 1,019（11 類目錄）；規則頁 64；md-v2 1,023 檔；search-index 1,083 條（頁級、截 400）；tags 1,019 條
- v6 REG 254 檔：稱號 168（AC 後 completion：§7 裁定 39、疑誤 288、變補 144、備註 1077）；魔導書 21、瞳術 30、修真 17、血統 7、technique 7、item 2、spell 1、specialty 1
- v6-preview 25 目錄（34 檔）；sections.json 9；有複製 6；details 0
- 改造未登錄約 178 項；稱號之外多數類型未登錄
- 新 JSON 樣張 3 份：死靈法師 137 KB（levels 4、features 17、skills 52、attachments 22、prose 1）；薩滿祭司 84 KB（levels 8、features 14、skills 63、attachments 4、matrix 1、prose 1）；鬼滅之刃 68 KB（levels 4、features 8、skills 53、prose 1）

---

## 4　附錄：待研究／待驗（需重建或實測才能確認）

1. **瀏覽器實測**：本次未開瀏覽器；搜尋 UI（`script.js`）互動、手機斷點、複製 fallback（file:// / http）、term 小窗點擊皆「待驗」。複驗：開 `reader/index.html` 於本機站台，手機 emulation 375px。
2. **重建後驗證**：`make_reader_site.py` 重建會覆蓋 `reader/`（需 `rebuild_previews.py` 重跑預覽）；重建後須重測 1,083→新索引。本次未重建。
3. **v6-preview 狀態**：25 目錄中 9 個有 `sections.json`、6 個有複製；其餘（如 唐門無 preview）待逐頁確認內容；`死靈回流` 是否等於 死靈法師 頁待目視確認。
4. **魔導書細節**：劍魔「魔術甲冑」B/A 不誤授、書止於 A；夜天 A 級書魔使 vs S 級鬼械神；封鎖領域／鐵壁之魂價格；需逐項對原文與頁面。
5. **tags 抽取器**：`extract_tags.py` 的 `feats[:8]`、price 取第一個、grades 粗略——需決定是否保留舊 tags 兼容或改由 item index 生成。
6. **規則錨點 Q23**：目前只有 terms.json 小窗；規則頁（64 頁）尚未建穩定錨點表。
7. **Q39–41 專題**：人機改造／縫合怪生體改造按系統／部位分篇；全站首頁布局；另案。
8. **搜尋正則／成本 Q32**：未評估；先估正則與普通搜尋成本。
9. **向量／AI 搜尋**：延後，不在首輪。

---

## 5　資源母體與批次換算（2026-12-23）

來源：`reader/tags.json`（1,019 資源）＋`work/experiment/v6/reg/`（255 檔含 README）＋`data/title/*.json`（6 樣張）。

| 類別 | 資源數（tags） | v6 REG | 已有 JSON | 待轉 JSON |
|---|---:|---:|---:|---:|
| 稱號 | 172 | 168 | 4（唐門、死靈法師、薩滿祭司、鬼滅之刃） | 168（REG 已具 164；另 4 為總綱類） |
| 改造 | 178（170 個不同名） | 0 | 2（機裝體、太陽階梯） | 176 |
| 血統 | 216（210 名） | 7 | 0 | 216 |
| 技藝 | 209 | 7 | 0 | 209 |
| 物品 | 103（92 名） | 2 | 0 | 103 |
| 能量池 | 61 | 0 | 0 | 61 |
| 瞳術 | 31 | 30 | 0 | 31 |
| 魔導書 | 21 | 21 | 0 | 21 |
| 修真 | 17 | 17 | 0 | 17 |
| 專長 | 10 | 1 | 0 | 10 |
| 總綱 | 1 | 0 | 0 | 1 |
| 合計 | **1,019** | **254**（含 spell 1） | **6** | **1,013** |

- 「同模板家族」（稱號＋改造）：350 → 已完成 6 → **344 待轉**。
- 稱號中 §0 區段表含「分支／路線／陣營／風格／流派」等字樣者 **19 檔**；已做 3（死靈法師、薩滿祭司、鬼滅之刃）→ 16 檔待檢查是否含 `options` 或嵌入式子資料（CO 指揮官、九劍宗師、戰士、暗器使、舞者、術士、超頻連線者、靈魂觸發者、決鬥者、狩魔獵人、聖騎士、聖鬥士、孤命篆刻者、怪物獵人、絕地武士、黑印騎士…）。
- 稱號 4 個「總綱」名（劍士總綱、法師總綱、盜賊總綱、總綱）不在 168 REG 中，屬目錄頁性質；轉換時另行處理（不當作一般稱號）。
- 建議批次：① 稱號 164（REG 已有，補特性全文後轉 JSON；可先 4 批×20）→ ② 改造 176（無 REG，需從原文重建，工作量大）→ ③ 瞳術 30、魔導書 21、修真 17（REG 已有）→ ④ 血統（216，僅 7 有 REG）、技藝、物品、能量池、專長。
- 估算依據：已完成 6 樣張各約 17–138 KB JSON（特性全文回原文抓）；已知 v6 REG 的種類轉換較快（欄位對應＋補全文），改造需重新登錄。

### 5.1 第一批實際進度（2026-12-23）

- 新增 `build/convert_title_reg.py`：REG §1/§2/§3/§5 → JSON；特性全文、頁首描述、全頁特殊、等級描述從 md-v2 抓（標題對應；對不上時退回 §3 節錄）。
- 已轉 **149 檔**（不含 4 個代理樣張與 16 個分支/選項特例）；現 `data/title/title_*.json` 共 **155**（153 稱號＋2 改造）→ 全數 `check_resource_json` PASS（181 檔含子資源）。
- 渲染：`reader/samples/` 155 主頁＋26 子頁（共 182 HTML）。
- item 索引：`data/index/items.json` 340 → **2,980 張**（特性 1,063／技能 1,890／附屬 1／子資源 26）。
- 待補（下一輪代理／人工）：
  - **15 個分支/選項稱號**尚未轉：CO指揮官、九劍宗師、孤命篆刻者、怪物獵人、戰士、暗器使、決鬥者、狩魔獵人、絕地武士_西斯武士、聖騎士、聖鬥士、舞者、術士、靈魂觸發者、黑印騎士。
  - 4 檔沒抓到等級表（嗑藥士兵、島田忍術、符咒術、西鬥月拳）需人工確認 §2 格式。
  - 特性全文退回節錄：335／1,016 條（33%）；需人工/代理對原文補全文（標題對不上或「提升——」變體）。
  - 附件／全頁特殊（部分）／選項／子資料未經處理（轉換器只做 levels/features/skills/prose）。

### 5.2 分支／選項稱號完成（2026-12-25）

- 5 個代理完成最後 15 檔：CO指揮官、戰士、九劍宗師、舞者、術士、聖騎士、超頻連線者（Burst Linker）、靈魂觸發者、暗器使、黑印騎士、狩魔獵人、聖鬥士、決鬥者、孤命篆刻者、怪物獵人、絕地武士_西斯武士（samples JSON 已在）。
- **168 個稱號 JSON 全數完成**（＋2 改造＝170 title JSON）；`data/title`＋`data/child`＝196 檔全部 validator PASS；reader/samples 197 檔（170 主頁＋26 子頁＋index）；item 索引 **3,782 張**（特性 1,246／技能 2,400／附屬 110／子資源 26）。
- `options` 稱號 7 檔：鬼滅之刃（allowMulti true）、暗器使（allowMulti true，重購）、狩魔獵人（6 風格互斥）、絕地（光明／黑暗互斥）、術士（三系互斥）、超頻連線者（九色互斥）、靈魂觸發者（七風格互斥）。其餘用 levels.branch/skills.branch/matrix/attachments。
- QA 待補：特性全文仍退回節錄 205／1,199（17.1%）；levels.traits 與 features 未對上 19 檔／88 項（含九劍 3 分支同名同級 6 項因 featmap 鍵 (level,name) 相撞）；超頻／暗器的 options benefits 用非等級鍵（特色／簡介），選取不會填入 tb-choice（renderer 只支援分級）。
- 代理報告：`_AGENT_A_report.md`～`_AGENT_E_report.md`；QA 詳 `JSON-CONVERSION-QA.md`。

## 6　下一批

- 稱號 QA（205 條節錄全文、19 檔未對上、九劍同名特性、options 非等級鍵）。
- 改造 176（無 REG，需新轉換；先看 2 個樣張機裝體／太陽階梯的格式是否能重用）。

### 6.1 QA 人工審核回執套用（2026-12-26）

- 依 `D:\Codex\2026-12-26\new-chat\JSON-QA-ISSUES-v2.md`（Sora 回執）套用 Q01–Q05：
  - 犬神使：主體 D～S 對應第 1～5 級、7 特性全文回原文（犬神惡咒 231 字）、5 級＝S 同項僅計一次。
  - 死神稱號：斬拳走鬼訓練拆斬／拳／走／鬼四分支（options，D/C 對應提升）；移除 S 佔位列（S+16000）；AA 作第 5 級保留，卍解與額外 1 個特性分列並列；特性全文補自原文 txt。
  - 九劍宗師：三分支分列＋分支切換列；D 級六項同名特性改以 (branch, level, name) 對應；各級 gift（贈送）／pick（擇招）分列。
  - 欺詐師（Q06）：否決原提案，維持原狀。
- renderer：options.traits、branch-aware featmap、分支切換列、pick/gift；validator：pick/gift 可免 special。
- 記錄：`work/rules-research/QA-RULINGS-2026-12-26-APPLIED.md`；工具 `build/apply_qa_rulings_2026_12_26.py`。
- 驗證：196 檔 PASS；重渲染 197 頁；item 3,778 張。

### 6.2 追加（2026-12-26）：死神技能內文回填＋九劍技能依等級重排

- **死神稱號**：轉換器時 REG §5 無描述欄 → 53 技能 text/effect 全 null（內文遺失）。回原文 txt p79–p683 補回 動作／dc（啓動DC）／射程／範圍／目標／持續／描述／效果（含增幅 19 項）；詠唱文等收入 note（15 項有 note）；技能 branch 分破道／縛道；補「鬼道總述」prose（p74–p77）。text/effect null 各 0。
- **九劍宗師**：9 個學校技能樹合併為「九劍武術（依等級）」`group_by:"level"`（D→C→B→A→S，組內依流派）；levels rows 加 `schools`（軍道 5／賢者 6／天誅 3）；分支切換時技能只顯示該分支可選流派（＋共通）。
- renderer：`render_skills` 支援 `group_by=level`／`branch_order`；skill meta 加「啓動DC」；`setBranch` 加 schools 過濾。SCHEMA 同步。工具 `build/fix_shinigami_skills_jiujian_levels.py`。
- **拓展到全部（2026-12-26）**：
  - 同型技能內文缺失全站掃出 19 檔／224 項（S1–S4 代理回原文補回；現全站 2,399 技能 text+effect 皆空＝0）；報告 `_SKILLFIX_S1_report.md`～`_SKILLFIX_S4_report.md`。
  - options benefits 顯示通用化：無 `traits` 的 6 檔（暗器使／狩魔獵人／絕地／術士／超頻／靈魂觸發者）在選項區下方加 `#opt-result` 面板（未選全部／選定所選）；鬼滅補 `traits:["呼吸法"]` 避免重複。
  - 盤點：`SKILL-CONTENT-AUDIT-2026-12-26.md`（技能依等級重排目前只套九劍；其他 18 檔候選待指示；branch 7 檔）。

### 6.3 稱號收尾 QA 完成（2026-12-26 下午）＋ 選級預覽 UI

- **特性全文**（F1–F4）：83 檔回原文核對；真被截短者補回 59 條（F1 40／F2 6／F3 5／F4 8）；其餘 129 條 `text == REG §3 節錄` 經逐條確認「原文本身即此長度／無詳述段」。順手修 火藥聖者 C 槍械掌握 5→7 級。
- **traits↔features**（U1）：16 檔「對不上」全屬原文無等級軸（單一價格＋一組特性）之合理殘差（0 檔需改）；另有一批 agent 回報的「非節錄疑似錯置」待覆核（列於 `JSON-QA-CLEANUP-2026-12-26.md` §1）。
- **summary**（S1）：71 空白 → 補 47、留白 24（無頁首總述，純規則頁）；`summary` 非空 146／170 title JSON。
- **REG §4 附屬**（A1–A3）：54 檔（不含 children 的死靈法師／薩滿祭司）補 attachments，共 **189 件**；附屬缺口 0；items 索引 附屬 110→**299**，總卡 **3,967**。
- **reader UI：選級預覽＋替換劃線＋複製**（太陽階梯 traits 模式＋ CO指揮官 matrix 模式）：`level_preview` 頂層 config、`features[].replaces` 句段標 `<del>` 紅線刪除線、現行版標示、`複製此級` 剔除 `<del>`；無頭 Edge 實測通過（SCHEMA §8）。
- 全站：196 JSON PASS、197 頁、item 3,967；技能 text+effect 皆空 0。收尾紀錄 `JSON-QA-CLEANUP-2026-12-26.md`。
- 未動：18 檔多 skills-section 依等級重排、branch→schools 6 檔、非節錄疑似錯置清單、下一類（改造 176）。

### 6.4 稱號收尾第二輪（2026-12-26 晚；使用者選項 1–3）

- **非節錄疑似錯置**（T1，10 檔／14 條）：features[].text 回原文修正（阿薩辛 C 提升-堅定不移、原力女巫 C/B、戰場廚師 A、魔法殺手 C/B、符咒師 C/B、老惡棍 B、獵人 D、調律師 C/A、狂戰士 C、魔法職人 B）。符咒師 C/B 併入分支條文於 text（無 options）。待覆核：戰場廚師 p40 特殊句目前無處放。報告 `_ANOMALY_T1_report.md`。
- **18 檔多 skills-section 依等級重排**：`build/apply_skills_group_by_level.py` 合併為單一「技能（依等級）」group_by=level（level_order/branch_order；所有技能保留）；renderer 支援 sec.level_order。18 檔：反擊咒術士、太陽階梯、怪物獵人、戰士、植物師、武僧路線、決鬥者、狩魔獵人、獵人、皇家護衛、絕地武士、聖騎士、聖鬥士、舞者、薩滿祭司、術士、青蓮劍歌、鬼滅之刃。
- **branch→schools**（T2，5 檔改；CO 無 skills 未改）：戰士/聖騎士/薩滿祭司/術士/靈魂觸發者；聖騎士依原文三騎士道四樹皆可學（無「第三系禁用」，REG §0 係推讀）；戰士/薩滿跨路線樹只開 D 級但 schools 只能整樹 union（畫面顆粒度限制）。報告 `_BRANCHSCHOOLS_T2_report.md`。
- **太陽階梯 replaces 精修**（T3）：C 二類生命 6 條、A 二類生命 1 條；B 血肉根鬚移除 replaces（無明確替換語，兩段並存）；複製 `.pv-tag` 一併移除（無「舊版/現行」字樣）。報告 `_SOLAR_REPLACES_T3_report.md`。
- 驗證：196 JSON PASS；197 頁；items 3,967；技能 text+effect 皆空 0；無頭 Edge 測試 太陽階梯 C（del=7、複製無舊支付1點/有新3點/保留無能量條件）、戰士/術士/靈魂觸發者分支篩選 OK。紀錄 `QA-CLEANUP-2-2026-12-26.md`。
- 尚未做：下一大類 **改造 176**（無 REG）→ 瞳術 30／魔導書 21／修真 17（有 REG）。

### 6.5 稱號收尾覆核（2026-12-26）

- 獨立覆核：T1 14/14 新 text 為原文子字串；T2 schools 0 問題；T3 replaces 0 找不到；18 檔合併 vs 前 commit 技能 multiset 完全一致；196 PASS、197 頁、items 3,967、技能空 0。
- **新發現並已修**：玩家可見欄位混入內部頁碼/§/內部備註（65 檔 172 欄 236 處 strict）→ CLEAN agent 改 68 檔 183 欄（含 14 欄純頁碼 skills.text：6 補原文描述、8 null）；重掃僅 2 白名單（DR10/魔法 誤中 R\d\d）。報告 `_CLEAN_INTERNAL_REFS_report.md`。
- 覆核報告 `AUDIT-2026-12-26.md`；待拍板：符咒師 C/B text 併分支條文、戰場廚師 p40 特殊句、聖騎士四樹皆可見（原文無第三系禁用）、戰士/薩滿 schools 整樹粒度。
- 下一批（已排定）：**魔導書 21 → 修真 17 → 瞳術 30**（REG 已 R1–R3，尚無 JSON）；計劃 `NEXT-BATCH-PLAN-2026-12-26.md`（schema 擴充、converter type-aware、pilot→batch、QA 閘門）。改造 176 再之後。

### 6.6 下一批開工：魔導書 pilot 3 本（2026-12-27）

- 新建 `build/convert_grimoire_reg.py`（REG→`data/grimoire/grimoire_*.json`；REG 段號 pN = `rule_digest.parse_blocks` 第 N 段，全文自動取原文）；`data/SCHEMA.md` 擴充 levels `attributes`/`bonus`、skills `power`/`profession`/`components`/`keywords`/`opposed`；renderer meta/marks 顯示。
- 索引工具掃描 data/{title,child,grimoire,xiuzhen,doujutsu}：199 docs → **4,018 卡**（特性 1,251／技能 2,431／附屬 310／子資源 26）；samples index 173。
- pilot 3 本（3 代理精修）：
  - 十三夜書：levels 5／features 1／skills 12／att 2／prose 1（S 缺級 price null；鬼械神 feature；附屬去重）
  - 死靈之書：levels 3（特性分級「原書無書本等級價」）／features 4／skills 13／att 9／prose 0；「書魔使（本體：AL.AZIF）」對齊
  - 劍魔魔導書：levels 5（D/C/B/A + S 缺級）／features 4／skills 6／att 0／prose 1
- 驗證：3 JSON PASS、3 頁 render、玩家文字 regex 0；紀錄 `GRIMOIRE-PILOT-2026-12-27.md`；各 `_PILOT_grimoire_*_report.md`。
- 下一步：其餘 17 本魔導書（`_B` 舊檔先比對）→ 修真 17 → 瞳術 30。

### 6.7 魔導書 20 本全數完成 ＋ 修真／瞳術 pilot（2026-12-27 上午）

- **魔導書 20／20**：pilot 3＋G1 4（夜天、天之滅龍、奧術神座、封印之書）＋G2 4（影靈衣、恩至尊、抱朴子、槍火之章）＋G3 4（火之滅龍、生化實驗室、第七之書、至衡之書）＋G4 5（荷布、蓋魯摩尼克、鐵之魔龍、阿爾特水晶、魔導王手札）；舊 `荷布的魔法作戰筆記_B` 不轉。
- **修真 pilot 2**：體修（九層＋屬性層）、五行仙靈元法（D–S 五級）→ `build/convert_xiuzhen_reg.py`（第N層軸、attributes、描述段號 refs）。
- **瞳術 pilot 2**：寫輪眼、直死魔眼 → `build/convert_doujutsu_reg.py`。
- 進度：全站 **220 JSON PASS**；samples **194**；items **4,470 卡**（特性 1,357／技能 2,681／附屬 406／子資源 26）。
- QA：新類別玩家文字 regex 0 真命中（2 誤中：OR10、節錄）；trait↔feature orphan 0；7 條空 text/effect 全在影靈衣（note 有規則文字、武器能力留附屬）。
- 紀錄：`NEXT-BATCH-PROGRESS-2026-12-27.md`；報告 `_GRIMOIRE_G1..G4_report.md`、`_PILOT_xiuzhen_report.md`、`_PILOT_doujutsu_report.md`。
- 下一步：修真其餘 15 → 瞳術其餘 28（含舊 3）→ 改造 176。

### 6.8 修真 17／瞳術 30 全數完成（2026-12-27 下午）

- **修真 17／17**（pilot 2＋X1–X3 15）、**瞳術 30／30**（pilot 2＋D1–D3 28，含舊 3：十字眼、火眼金睛、鐳射眼）；魔導書 20／20 已於 6.7 完成。
- 全站 **263 JSON PASS**；samples **237**；items **5,094 卡**（特性 1,778／技能 2,856／附屬 434／子資源 26）。
- 稽核（新三類）：trait↔feature orphan **0**；空 text+effect 技能 7（全影靈衣，note 有規則）；玩家 regex 6 個假陽性（DR10/20/40、OR10、文言「自檢」、自然詞「節錄」）。
- 問題總整理：`BATCH-PROBLEMS-2026-12-27.md`（12 類問題、各類待拍板原書疑點）；報告 `_XIUZHEN_X1..X3_report.md`、`_DOUJUTSU_D1..D3_report.md`。
- 下一步：改造 176（無 REG）→ 血統/技藝/物品/能量池/專長（多無 REG）；狀態／改善表單／批次替換。

### 6.9 改造（無 REG）pilot 4 檔完成（2026-12-27 晚）

- 盤點：`md-v2/資源/改造` 178 檔（科技本質改造 21／特異本質改造 93／魔幻本質類改造 64；總綱 9）；既有 2 個改造 JSON 在 data/title（機裝體、太陽階梯）。
- **Pilot 4 檔**（`data/gaizao/`）：不死人（一次性／features 2）、克圖格亞（D–S／10）、假面騎士Amazon（D/C/B／features 15／skills 5／prose 1）、假面騎士_總綱（prose 2）；4 檔 PASS；獨立 R2 覆核 **0 確認實錯**（`_GAIZAO_PILOT_A_REVIEW.md`、`_GAIZAO_PILOT_B_REVIEW.md`）。
- 全站 **267 docs／5,126 cards**（特性 1,805／技能 2,861／附屬 434／子資源 26）；samples **241**。
- 流程：writers 建檔（原文 blocks 權威、程式化抽字）→ self-check → 獨立 R2 → 主線 audit → commit/push；計畫與批次表 `GAIZAO-PILOT-2026-12-27.md`。
- 下一步：**GZ-2** 科技本質改造其餘 ~19 → GZ-3…GZ-7（特異 3 批、魔幻 2 批）；每批維持 R2 覆核。

### 6.10 改造 178／178 完成＋整修對齊（2026-12-28 凌晨）

- **178 檔全數有 JSON**：`data/gaizao/` 176＋`data/title/` 既有 2（機裝體、太陽階梯）；批 GZ2a 9／GZ2b 11／GZ3 10／GZ3b 8／GZ4 15／GZ5 16／GZ6 20／GZ7 19／GZ8 14／GZ9 20／GZ10 9／GZ10b 11／GZ11 10。
- **10 位獨立 R2 覆核者**：全量原文保真／覆蓋／orphan／rank／regex／check／render；合計確認錯誤 **24 處（10 類）**全數最小修正（R1a 14、R1b 1、R3a 1、R3b 3、R4b 1、R5a 3、R5b 10＝source 前綴重複；R2a/R2b/R4a 0）。
- **整修對齊**：essence 45 檔依目錄補（科技本質/特異本質/魔幻本質）＋美食細胞「特異 本質」正規化 1；gaizao 176 檔 ref=0、notes=[]、oncePrice 同步；全站 **439 JSON PASS**、改造 orphan 0、玩家 regex 0；items **7,407 卡**（特性 3,528／技能 3,394／附屬 459／子資源 26）；samples **413**。
- 完成報告：`GAIZAO-COMPLETE-2026-12-28.md`；各批 `_GAIZAO_GZ*_report.md`／`_GAIZAO_R*_REVIEW.md`。
- 下一步：剩 血統 216／技藝 209／物品 103／能量池 61／專長 10 → 狀態/改善表單/批次替換；既有問題清單 `OPEN-ISSUES-2026-12-27.md`。

### 6.11 血統 216／216 完成＋整修對齊（2026-12-28 晚）

- `data/bloodline/` 216 檔（id `bloodline_*`、type 血統）：一次性 23、人類 52、光明生物 14、非人類 73、黑暗生物 54；12 批 writers（X1–X12）＋12 位 R2 覆核（RX1–RX12）全數完成。
- R2 確認錯誤 **37 處**全數最小修正（RX1 0、RX2 7、RX3 3、RX4 1、RX5 0、RX6 4、RX7 4、RX8 0、RX9 3、RX10 4、RX11 6、RX12 5；另 X1 接手者修 3 檔）；灰色取捨列各 review。
- 對齊：18 檔把目錄分類當 essence → 改 null（原文無「本質：」行；共 19 檔 null）；ref 0、notes []、summary 字串；levels title 209 檔「主體等級」；7 檔總綱 prose-only。
- 全站 **655 JSON PASS**；血統 orphan 0、玩家 regex 0、extra features 87（原文未列 traits，已披露）；items **10,896 卡**（特性 5,897／技能 4,461／附屬 512／子資源 26）；samples **629**。
- 完成報告：`BLOODLINE-COMPLETE-2026-12-28.md`；技藝/能量池評估：`EVAL-JIYI-NENGLIANGCHI-2026-12-28.md`。
- 下一步：技藝 pilot（止戈流、仙風雲體術、霸氣、心法抽樣）→ 全開；能量池先定 schema＋pilot（元氣、查克拉概述、精神力/魔力清單頁）。

### 6.12 技藝 209／209 完成＋R2>R3＋整修對齊＋整體檢查（2026-12-29 凌晨）

- `data/jiyi/` **209 檔**（id `jiyi_*`、type 技藝）：17 目錄；12 批 writers（J1–J12，報告 `_JIYI_J*_report.md`）；原文 blocks 權威＋parse_strays（21 段游離）全收。
- R2 **12 位**覆核全完成（RX→RJ1–RJ12）：確認錯誤 **16 處（12 檔）**全數最小修正（RJ1 0、RJ2 1、RJ3 1、RJ4 3、RJ5 1、RJ6 0、RJ7 1、RJ8 6、RJ9 2、RJ10 1、RJ11 0、RJ12 0）；灰色取捨列報告。
- R3 **4 位**第三輪覆核（R3-1 J1–J3 55、R3-2 J4–J6 52、R3-3 J7–J9 50、R3-4 J10–J12 52）→ **209/209 PASS**、R2 修正逐項驗證通過、新確認錯誤 **0**。
- 整修對齊：levels title 2 檔（通感「定價」→主體等級、飛燕劍「飛燕劍等級」→主體等級）→ 52 檔全「主體等級」；essence 174 null（原文無本質行）／特異 22／魔幻 13；ref 0、notes []、summary 151 text/58 ""、oncePrice 75/134 null；top-level 11 鍵齊。
- 主線最終：全站 **864 JSON PASS**（title 170／child 26／grimoire 20／xiuzhen 17／doujutsu 30／gaizao 176／bloodline 216／jiyi 209）；技藝 orphan 0、玩家 regex 0、extra features 3；items **12,122 卡**（特性 5,926／技能 5,644／附屬 526／子資源 26）；samples **838**。
- 完成報告：`JIYI-COMPLETE-2026-12-29.md`。
- 下一步／未開：能量池 61（待你拍板 schema 方案 A/B＋子頁是否獨立 → pilot）、物品 103、專長 10、狀態/改善表單/批次替換。

### 6.13 物品／能量池／專長完成（2026-12-30 早上）

- **物品 103 檔／1,773 items**（wupin_*；新增 kind "items"：核心 name/essence/price/category/size/level、stats[{k,v}] 通用軸、text、abilities、prerequisite、note）；13 批 writers（W1–W13）＋pilot 6 頁；md-v2 漏標/誤標多處依原文 blocks 補正（劇情物品 81、消耗品 68、升級武器 57…）。
- **能量池 61 檔**（nengliangchi_*）：本體頁一頁介紹（prose）＋用法拆 skills（674 skills／132 prose）；**不擅自補價**（原文無價→null；603 有價 skills 全有原文出處、71 null；oncePrice 15 檔）；R3 核對 170 組共用/整組價無誤。
- **專長 130 檔**（specialty_*）：五類＝建卡 5／一般 31（互動 9、心智 7、生理 15）／戰鬥 38／輪迴隊 31／超魔 25；一頁一專長、level 只依原文明示、**price/oncePrice 全 null（房規）**；缺陷/天賦/怪癖不做（歸規則書）。
- 流程：writers（pilot＋W1–W13＋E1–E6＋SB1–SB4）→ R2 12 位（RW1–7／RE1–3／RS1–2；物品修 RW1 1、RW2 1、RW3 16、RW4 3、RW5 1、RW7 11 items、RW6 0；能量池 RE2 1；專長 0＋RS1 補 3 檔）→ R3 三位（能量池 61 PASS 0 錯、專長 130 PASS 0 錯、物品見 _R3_WUPIN_REVIEW.md）→ 整修對齊 → 整體檢查。
- 全站 **1,158 JSON PASS**；item 索引 **14,699 卡**（特性 5,926／技能 6,318／附屬 526／子資源 26／物品 1,773／專長 130）；samples **1,132**；物品總覽 
eader/samples/items_overview.html（三視圖切換：原文目錄／依等級／依類型＋搜尋＋本質篩選）。
- 完成報告：REMAIN-COMPLETE-2026-12-30.md。剩：缺陷/天賦/怪癖（規則書）、狀態/改善表單/批次替換、P0（樣張首頁文案／篩選／入口）待辦。
