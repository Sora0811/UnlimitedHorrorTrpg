# GZ7 改造資料獨立覆核（R3b）

- 日期：2026-12-27
- 範圍：GZ7 名單 19 檔 `data/gaizao/gaizao_<id>.json`（寄生獸、異形、最屌之人、最蔡之人、最蘇之人、富江、替身使者、植入式主角光環、萌化、詛咒之子、黑暗獵手改造-花之舞、愛莉莎之骨、源計劃、腦內限制解除、戰姬絕唱、機關人、雙一、魔化異構、One·for·All），對應 `reader/samples/`。
- 原文：`sys.path.insert(0,'build'); import rule_digest as R; R.parse_blocks('資源/改造/特異本質改造/'+rel)`；另以 `R.parse_strays` 覆核 HTML 游離文字。writer 報告 `_GAIZAO_GZ7_report.md` 只作線索，全部獨立重驗。
- 方法：自寫腳本全量抽玩家文字切段反查、反查 block／stray 去向、算 trait↔feature 與重名、skills 名稱邊界及欄位範圍、衛生 regex/ref/notes；人工抽看 7 個高風險檔；重跑官方 check/render。
- 原文母體採 blocks＋strays（R1a 循例）；本批只有 2 段 strays（寄生獸、替身使者），皆為漏掉的規則句，詳三.1、三.2。

## 一、總結（修後）

| 覆核項 | PASS | FAIL | 實測摘要 |
|---|---:|---:|---|
| 原文保真 | 19 | 0 | 2,080 段玩家文字：2,064 精確 block、2 精確 stray、14 已披露 CRLF→單空格、0 非原文 |
| 原文覆蓋 | 19 | 0 | 1,460 blocks＋2 strays（1,462/1,462）有去向；4 個頁標題為名單名稱，8 個特性行屬名稱對齊（見四） |
| 結構／rank | 19 | 0 | trait↔feature 雙向 orphan 0、rank mismatch 0、features text 非空、`(branch,level,name)` 重複 0；levels 60、features 167 |
| 玩家向衛生 | 19 | 0 | 指定 regex 0 命中；`ref` 0；`notes=[]` 19/19 |
| skills／附件／prose | 19 | 0 | skills 48（源計劃 14、戰姬 24、雙一 5、One·for·All 5）；附件 2；prose 16；未見誤吃下一技能名或錯置 meta |
| 官方檢查 | 19 | 0 | `check_resource_json.py`：`files 19 bad 0`、exit 0 |
| render | 19 | 0 | 19/19 rendered、exit 0；頁面 trait 掛文與 feature 數一致（167/167），無 leftover / `extra-features` |

**RESULT: 修後 19/19 PASS；確認錯誤 3 處／3 檔已修；未修疑點列第四節。**

- 修正檔：`gaizao_寄生獸.json`、`gaizao_替身使者.json`、`gaizao_最屌之人.json`；其餘 16 檔未改 JSON。
- 規模：1460 blocks、60 levels、167 features、48 skills、2 attachments、16 prose。修前 writer 報告的「未覆蓋 0」漏了 2 段 parse_strays；已補入並於第三節列證。

### 逐檔計數（修後）

| 檔 | blocks（strays） | levels | features | skills | attach | prose |
|---|---:|---:|---:|---:|---:|---:|
| 寄生獸 | 33（1） | 1 | 5 | 0 | 0 | 0 |
| 異形 | 44 | 4 | 14 | 0 | 0 | 0 |
| 最屌之人 | 61 | 6 | 17 | 0 | 0 | 2 |
| 最蔡之人 | 42 | 4 | 11 | 0 | 0 | 1 |
| 最蘇之人 | 43 | 4 | 8 | 0 | 0 | 1 |
| 富江 | 50 | 4 | 12 | 0 | 0 | 1 |
| 替身使者 | 116（1） | 1 | 7 | 0 | 0 | 2 |
| 植入式主角光環 | 44 | 4 | 9 | 0 | 0 | 0 |
| 萌化 | 85 | 11 | 14 | 0 | 0 | 1 |
| 詛咒之子 | 202 | 4 | 16 | 0 | 1 | 1 |
| 黑暗獵手改造-花之舞 | 12 | 1 | 4 | 0 | 0 | 0 |
| 愛莉莎之骨 | 50 | 4 | 16 | 0 | 0 | 0 |
| 源計劃 | 170 | 1 | 3 | 14 | 0 | 3 |
| 腦內限制解除 | 21 | 1 | 4 | 0 | 0 | 0 |
| 戰姬絕唱 | 299 | 4 | 12 | 24 | 1 | 2 |
| 機關人 | 11 | 1 | 4 | 0 | 0 | 0 |
| 雙一 | 56 | 3 | 6 | 5 | 0 | 0 |
| 魔化異構 | 40 | 1 | 3 | 0 | 0 | 2 |
| One·for·All | 81 | 1 | 2 | 5 | 0 | 0 |

## 二、原文保真／覆蓋／結構細節

- 保真欄：summary、頂層 essence/prerequisite/oncePrice、levels 的 text/special/attributes/price/pool/trees/prerequisite/note、traits.name/rank、features.name/rank/text/tree、skills 全部文字欄、attachments.name/relation/text、prose.title/text；以 `\n\n` 切段逐段比對。schema 結構標題（主體等級、特性詳述、技能樹等）不計玩家文字。
- 14 段 CRLF→單空格（已由 writer 披露）：最屌之人 1（p45）、最蔡之人 2（p32、p41）、替身使者 2（p18、p114）、詛咒之子 1（p34）、戰姬絕唱 8（p74、p77、p93、p98、p116、p123、p135、p294）；其餘玩家段皆精確子串。另最蘇之人 3 個等級 label 的 CRLF 合併屬結構欄，未計入上述 14。
- 覆蓋：1,462 來源單位全部有去向。4 個頁標題不入玩家規則欄（最蔡之人改造、詛咒之子（來源：漆黑的子彈）、愛莉莎之骨（改造）、魔化異構（化性應身）），依名單使用 id/name；8 個特性行 block 的顯示名採 feature 標題正規化，列第四節。無漏掉的一般規則段。
- 結構：levels 必填 `level/label/price/pool/trees/traits/text` 齊全；60 rows 的 traits 與 167 features 對應，雙向 orphan 0、rank mismatch 0；features text 非空 167/167。
- skills：48 條，逐條核 name/price/level/branch/prerequisite/action/cost/dc/range/area/target/duration 及 text/effect；各效果限於自身來源 block 範圍，未吃進下一技能名。源計劃 14 條的 C+1000／B+2000 來自同頁群組 prose（非逐技價）；One·for·All 的 33XP/48XP/18XP 依既有 XP 技能慣例 level=null；戰姬 2 條純 500 價依 D 級技能樹取 level D，ASGARD 的 C 級技能樹／B+2000 取 level B（依 R1b Wizard 先例）。
- 附件：詛咒之子「原腸病毒抑制劑」與戰姬「linker」規格全文在 text；relation 均為「專屬物品」／「特殊購買物品」。
- 衛生：全部字串 regex `§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄` 0 命中；無 `ref`；`notes=[]`。
- 渲染：19 檔皆重新 render；167 個 trait 區塊均有 `tb-text`；無 leftover 特性和 `extra-features`；最屌之人修後 17 個 trait 全部掛文，3 個「同時習得」文字各自正確。`魔化異構` 字串中的「其他特性」是原文規則句，非 leftover UI。

## 三、確認錯誤（已修，3 處／3 檔）

1. **`gaizao_寄生獸` 漏掉 parse_strays 的「人格」引導段。**
   - 證據：`R.parse_strays('資源/改造/特異本質改造/寄生獸')` 回傳 anchor p15+1：`人格：寄生獸有自己的人格和思考，在遊戲處理中，一般不會將它視爲一個NPC處理，但它會依自己的性格對你做出一些幫助，你可以在下面五種性格中任選兩個獲得，不可更改`。原 JSON `features["人格"].text` 直接從 `1、好奇：…` 開始。
   - 修正：把去前綴後全文置於該 feature text 首段（`\n\n` 後接原五項性格）；原文照錄，未改字。此段不在 `parse_blocks`，故純 blocks 覆蓋腳本不會發現；writer 報告的 0 未覆蓋不準確。
2. **`gaizao_替身使者` 漏掉 parse_strays 的「基本形態」引導段。**
   - 證據：`R.parse_strays(.../替身使者)` anchor p22+1：`基本形態：當你獲得替身能力時，從以下四種基本形態中選擇一種免費獲得。`；原 JSON `features["基本形態"].text` 直接從「近距離力量型…」開始。
   - 修正：去「基本形態：」前綴，置於 feature text 首段（`\n\n` 後接四個形態）；原文照錄。
3. **`gaizao_最屌之人` 3 個 B 級「同時習得」feature 的 `(level,name)` 重複，造成 renderer 錯掛。**
   - 證據：原 B 三列（李殺神／王誅魔／劉斬仙）各有 trait `同時習得`；三個詳述內容各異（分別可購買「王誅魔」與「劉斬仙」／「李殺神」與「劉斬仙」／「王誅魔」與「李殺神」）。原 JSON 三 feature 皆為 `level="B", name="同時習得"`，無 branch；renderer 以 `(branch,level,name)` 建 map 並 `setdefault`，會把三個 trait 都掛到第一個文字，其餘兩個落入「其他特性」potential leftover。
   - 修正：三列與三個 feature 各加 `branch`（李殺神／王誅魔／劉斬仙，皆原文列名，非新增規則文字）。修後 `(branch,level,name)` 重複 0；renderer 三個「同時習得」各自掛文，頁面 17 trait／17 文字，`其他特性` 0、`extra-features` 0。
   - 註：raw `(level,name)` 仍見 3 個同名，係原文三個角色有共同 trait 名、不同內文；以 branch 消歧是現有 schema/renderer 的既有做法（參 GZ2a／星際陸戰隊等）。

## 四、未修疑點／取捨（灰色，未改 JSON）

1. **特性名愈正規化（原文 trait 行與詳述標題不一致）**：
   - 富江 4 級：trait 行「加值變化」、詳述標題「加值轉換」；JSON 兩邊用「加值轉換」（4 列）。
   - 戰姬絕唱 C/B/A：trait 行「提升 - 可變武器」、詳述標題「提升 - 可變式武器」；JSON 兩邊用「提升 - 可變式武器」（3 列；writer 報告只列 C/B，漏列 A）。D 級 trait 行是「戰姬甲（三特性）」而詳述標題是「戰姬甲（正負特性）」，JSON 用 trait 行的「三特性」；A 級詳述標題「戰姬甲」對 trait「提升 - 戰姬甲」，JSON 用 trait 名。以上皆為原文內部矛盾，維持 trait↔feature 同名以保 orphan 0。
   - 最蔡之人 A：trait 行「“你XX像蔡徐坤”」、詳述標題帶「！」；JSON 兩邊加「！」。同樣為對齊詳述標題。
   - 最蘇之人／詛咒之子的「提升X特性——Y」拆成 name=Y、rank=提升X特性，是結構化拆欄，規則文字未改。
2. **萌化「冒失」無定義**：原文 p12 的購置清單列 11 項（含「冒失」），但 p15–p85 只有 10 個能力條目與價格（三無、腹黑、傲嬌、天然呆、女僕／執事、雙色瞳、強氣、弱氣、元氣、黑化），全文無「冒失」的標題／價格／特性。JSON 只有 10 列，非漏收；屬原文列而不定義，需維護端裁定是否補條目。
3. **無詳述的 trait，feature.text 以 trait 名回填**：最屌之人「人類限定／絕不後退」、詛咒之子「人類限定」、富江「黑暗生物」、萌化「加值類型改變」。原文只有特性列、無詳述段；不造規則。沿 pilot／其他批次慣例，列疑點不修。
4. **`attributes=\"無\"` 保留字串**：本批 13 列（異形 3、替身 1、萌化 2、源計劃 1、戰姬 4、魔化異構 1、One·for·All 1）。REVIEW_BRIEF 有「無→null」字樣，但全庫既有慣例及 R1b／R2b 均接受保留「無」；本批未單獨改動，若統一清理屬全庫課題。
5. **作者列**：最蔡／最蘇／詛咒之子的「作者：赤鳴」收為 prose，title=作者、text=赤鳴；不影響規則欄。頁標題與名單名不同者依名單，已列覆蓋例外。
6. **最蘇之人 3 個等級 label 的 CRLF 合併**：p17/26/35 的等級標題在 JSON label 只保留「C級／B級／A級」，原文合併處理已披露；不作玩家規則句比對。
7. **`最屌之人` branch 顯示副作用**：加入 branch 後 renderer 會顯示三個分支按鈕；這是為消歧而啟用的既有功能，非規則新增。若維護端不接受分支 UI，需改採全庫統一的重名特性方案（例如改名或另設實例鍵），不在本批自行擴大修改。

## 五、高風險檔人工抽看摘要

- **戰姬絕唱**（299 blocks／24 skills）：D 級技能樹前兩條價格僅 500，依樹取 level D；ASGARD 原文置 C 級技能樹、價格 B+2000，level 取 B（R1b 先例）。逐條邊界無下一技能誤吃；8 個 CRLF 合併均已披露；能量池「Phonic Gain」全文在 prose，linker 全文在附件，無漏。
- **詛咒之子**（202 blocks／16 features／1 附件）：D 級 special 正確併入兩個原文「特殊：」段（等級 special＋因子自選規則）；因子轉錄的動物因子與下級子特性留在該級 feature，未自行拆成 traits；附件抑制劑含例 1／例 2 全文；無漏段。
- **源計劃**（170 blocks／14 skills／3 prose）：進階／終極模塊的群組價格 C+1000／B+2000 由同頁 prose 承載，逐技繼承；各技 meta 均在自身 block 範圍；無技能誤吃下一標題；裝甲規格與群組規則 prose 完整。
- **萌化**（85 blocks／11 rows／10 能力）：主體 1 列＋萌化能力 10 列（區分 section）；購置總則與 RP 規則 prose 完整；「冒失」無定義另列四.2；「弱氣」屬性帶「（增強加值）」照錄；「加值類型改變」name-only 回填已列四.3。
- **替身使者**（116 blocks＋1 stray／7 features／2 prose）：「基本形態」引導段已補（三.2）；進化特性表與示例（黃金體驗／THE WORLD）prose 完整；無漏段／未吃段。
- **異形**（44 blocks／4 levels／14 features）：A 級原文誤將價格寫成「屬性： A+4000」，JSON price=A+4000、attributes=null；D/C/B 屬性「無」保留字串（四.4）；14 特性與四級 traits 對應。
- **富江**（50 blocks／4 levels／12 features）：4 級的「加值變化→加值轉換」名稱對齊已列四.1；「重生複製」prose 全文；「黑暗生物」name-only 回填已列四.3；無漏段。

## 六、執行紀錄與收尾

```text
python build/check_resource_json.py <19 檔>   → files 19 bad 0（exit 0）
python build/render_resource.py <19 檔>       → rendered 19/19（exit 0）
```

- 修改 JSON 3 檔（寄生獸、替身使者、最屌之人）；對應 3 檔與其餘 16 檔的 samples 均重新 render（合共 19 個）。
- 未改其他批次 JSON／scripts／索引或站點腳本；未跑索引、站點腳本。
- 臨時腳本及輸出檔（`work/rules-research/_r3b_*`）已於收尾清除。
- 本報告行數 ≤200 行。**RESULT: ok（19/19 PASS；3 處確認錯誤已修；未修疑點見第四節）**
