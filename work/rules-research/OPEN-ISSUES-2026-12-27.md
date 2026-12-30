# 既有問題清單（OPEN ISSUES）2026-12-27

現況：全站 267 JSON（title 170／child 26／grimoire 20／xiuzhen 17／doujutsu 30／gaizao pilot 4）＋ 改造批次進行中（應到 66/172 草稿）；items 5,126 卡（pilot 後）；samples 241。
分類：**A 待拍板（內容）**、**B 顯示/政策**、**C 資料/覆蓋債**、**D 工程/流程債**。

## A. 待拍板（原文疑點／取捨，目前保留原文或 null）

### 改造 pilot
| # | 問題 | 現況／建議 |
|---|---|---|
| A1 | 不死人原文兩行「屬性：」：p3「11點屬性，自由分配，最高不得超過 4 點」vs p5「屬性：無」 | attributes 只放前句；p5 未入欄（R2 Q1）。是否另立 note / 兩個屬性欄？ |
| A2 | 不死人「自由屬性分配」原文無獨立詳述 | feature text 借用屬性行（21 字）；可接受或改 null？ |
| A3 | 假面騎士Amazon「失去基因鎖」原文只有一段，但 D/C/B 特性行各引用 | prose＋三級 feature 同文重複顯示；保留（呈現層） |
| A4 | 總綱 page 型別 | 現以 type「改造」、無 levels、只 prose（假面騎士（總綱））；9 個總綱都同法？或立獨立「總綱」type/首頁？ |
| A5 | 改造 個別「一次性」頁 | level key「一次性」、label「一次性改造」（不死人）；其他一次性頁沿用？ |
| A6 | 改造 道具 skills level=null（如 Amazons記錄器 500） | 裸價＝道具點數價、原文無等級 → null；renderer 會把 level=None 排最前 |
| A7 | 克圖格亞 pool 只有 D 級原文「魔力」 | C/B/A/S pool null（不自行沿用）；OK？ |
| A8 | 克圖格亞 label「D 級」有空格 vs Amazon「D級」無空格 | 照原文；不統一（或要統一？） |

### 魔導書
| # | 問題 | 現況 |
|---|---|---|
| A9 | 多本原書無書本等級價（死靈、影靈衣、恩至尊、槍火、蓋魯、鐵龍、阿爾特、魔導王…） | levels title「特性分級（原書無書本等級價）」、不造價 |
| A10 | 生機「虛空粘濘」價格欄 B+300 vs 標題 B+4000 | 取欄位 B+300（報告記） |
| A11 | 第七之書 書魔使(p4–6)＋鬼械神伊甸(p15–28) 合併為 S「鬼械神（本體：書魔使）」 | 已合併；原文層級關係 |
| A12 | 火之滅龍/至衡 只留 B/A 特性級（D/C/S 無特性級） | 照 REG/原文 |
| A13 | 影靈衣 7 條影靈衣 skills text/effect=null（武器能力在附件、note 有規則） | 設計；是否想 effect 放 note 全文？ |
| A14 | 火之滅龍 本體特徵與附件同文但名稱不同 → 未去重 | 保留 |
| A15 | 荷布 summary 原文自然詞「節錄」 | 原文照錄（regex 誤中） |

### 修真
| # | 問題 | 現況 |
|---|---|---|
| A16 | 五仙道 第一層 能量池 原文欄「無」vs p6「直接獲得炁」矛盾 | pool null 待裁 |
| A17 | 大品「撒酒成雨」p99「效果：決心值/公里」疑為範圍誤標 | 照原文留 effect、未造 area |
| A18 | 五行仙靈元法 巨石翻滾 REG ref p191–p201（原文只 200 段） | 已用 p191–p200；**建議回修 REG §5** |
| A19 | 五神獸附屬 REG §4 範圍尾端含下一選項標題句 | text 已切，ref 照 REG（要縮 ref？） |
| A20 | 大鵬 p54 天魔之血、p60 天鵬十八擊；化劍術/片羽化劍；勾陳 長生不死/長生合併 | REG §7 疑點未裁，保留原文 |
| A21 | 北辰 L7/L9/L10、大鵬 7 層無標籤敘述 | 入 levels.text（REG §2 記原文無描述欄） |
| A22 | 拳修 D–A 原文無具名特性 → 該層敘述＋能力全文入 levels.text | 避免正文遺失 |
| A23 | 阿鼻 41 特性語意掛回各層 traits（REG §2 原文無特性欄） | 最大語意取捨；想保留 traits=[] 還是照 now？ |
| A24 | 天河 缺級第九層（REG §2 有「缺級（第九層／S）」） | 維持 8 層、不造列 |
| A25 | 混元「提升 - 化境」保留段首「化境：」、全樹前提並存 prerequisite/prose | 保留 |

### 瞳術
| # | 問題 | 現況 |
|---|---|---|
| A26 | 六道輪迴眼 A p57「提升-地獄道・修護」REG §3／原文 A 特性行皆未列 | 未硬掛 features |
| A27 | 幻視瞳 REG §3 幻術識破 refs 含下一特性 p28 | 已把 p28 歸「虛與實的狹間」、ref 改 p23/p27；其 feature 與 1 條 skill 重複保留 |
| A28 | 直死魔眼 name 用目錄「直死魔眼」，原文 p1「直死之魔眼」 | 未改；要改？ |
| A29 | 看破之眼/緋紅之眼 原文無等級行 | 依頁首價推 C/D（一次性） |
| A30 | 超視/邪王真眼/鐳射眼 無頁首總描述 → summary 空；火眼金睛 無總描述＋一次性 | 照原文 |
| A31 | 黑與白之瞳「自由屬性分配」無獨立詳述 | 以原文 p7 屬性規則作全文（ref p7/p9） |
| A32 | 遠與近 C/B 原文錯字「由於技能樹」 | 照錄 |

### 稱號（早期遺留）
| # | 問題 | 現況 |
|---|---|---|
| A33 | 129 個 features 仍是原文短節錄（已驗證是短原文，非摘要） | 接受 |
| A34 | 16 個稱號 traits↔features 無 level 軸（合法殘差 77 項） | 設計 |
| A35 | 符咒師 C/B branch text 187/221 字（原 18 字 intro） | 可回退，未決 |
| A36 | 戰場廚師 p40「特殊：目標身上的烹油…」無處放 | 待安排 |
| A37 | 聖騎士四棵樹全顯示（原無第三系禁令）；戰士/薩滿 schools 整支粒度 | 已記，未改 |
| A38 | 附屬 .ref pN 小字顯示給玩家（見 B） | 政策 |

## B. 顯示／政策（renderer／共用）

| # | 問題 | 影響 |
|---|---|---|
| B1 | `render_skills` 不顯示 `prerequisite` | 技能前提看不到（Amazon review 發現） |
| B2 | `levels[].note` 不顯示 | 瞳術 S／直死 D「能量池：無」在 JSON note 但玩家看不到 |
| B3 | `ref` 溯源欄以 `.ref` 小字顯示頁碼（features/attachments/children/skills） | 玩家頁見 pN；要隱藏需改共用 renderer（目前 kept） |
| B4 | level=None 的道具 skills 排最前（分組順序） | 內容無誤、閱讀順序怪 |
| B5 | 同文重複顯示：失去基因鎖（prose＋三級 feature）；十三夜書鬼械神（feature/S；附件已去重） | 可接受 |
| B6 | items.json 整包載入；卡數將隨改造增至 ~6–10k+ | 手機/首屏效能要留意（分頁/延遲載入未做） |
| B7 | samples index lead 文案 stale（寫「魔導書 pilot 3」etc.） | 文案過時，待更新 |
| B8 | 魔導書/修真/瞳術/改造 skills 在 item 索引仍標 kind「技能」 | 對玩家是否改「法術／技能／道具」？ |

## C. 資料／覆蓋債

| # | 事項 | 狀態 |
|---|---|---|
| C1 | 改造 178 檔：pilot 4 done、既有 機裝體/太陽階梯 done；**其餘 172 進行中**（6 writers；66 草稿已出） | 進行中；之後 7 writers + 6 reviewers |
| C2 | 9 個改造 總綱：pilot 已做 1（假面騎士）；其餘 8 在各批（人機改造、契約者、惡魔果實、X戰警、空間震精靈、星靈、正義星靈、縫合怪） | 進行中 |
| C3 | 舊 `荷布的魔法作戰筆記_B`（魔導書）未轉、未計入 20 | 決議：不轉（舊重複） |
| C4 | 改造 `機裝體`、`太陽階梯` 仍在 data/title（id title_*）而非 data/gaizao | 未搬（是否統一目錄/id？） |
| C5 | 未開始類別：血統 216、技藝 209、物品 103、能量池 61、專長 10（多無 REG） | 待做 |
| C6 | 其他類別：狀態/改善表單、批次替換、總綱類頁 | 待做 |
| C7 | 交叉引用未做：修真相容改造位/瞳術位、改造與其他資源互通（玩家頁無互連） | 待做 |
| C8 | 改造 178 檔中多種文體（68 等級式、110 無等級式、12 技能樹；假面騎士 `## D`、縫合怪系列等）→ 無單一 converter，靠 writers 程式化抽取＋覆核 | 已用 brief 統一 |
| C9 | `data/SCHEMA.md` 未記 data/gaizao 慣例（一次性 level、總綱 prose-only、id 規則） | 待補 |

## D. 工程／流程債

| # | 事項 |
|---|---|
| D1 | 待裁定條目散在 14+ 份報告；本檔為集中清單起點（後續裁決請在此更新） |
| D2 | REG 需要回修：修真 五行仙靈元法 §5 巨石翻滾 p191–p201 → p191–p200；五神獸 §4 尾端；修真 §3 特性級 D–S vs §2 第N層 的對應慣例（converter 已自動對，但 REG 本身可更清楚） |
| D3 | 大量 `work/rules-research/_*` 臨時/一次性腳本（_r2_*, _tmp_*, _patch_*, _GAIZAO_*_build.py 等）未清；部分可能有用 | 待整理 |
| D4 | `_GAIZAO_BATCHES.md`／manifest 是進行中名單，完成後可歸檔 |
| D5 | 改造完成後要重建 items/samples index、線上驗證、補 SCHEMA、更新 CATALOG-GAP/DOCS-MAP、改名『全類別』驗收報告 |
| D6 | 「一起整修對齊」項目（改造全部完成後）：label 空格、section title（開放專屬道具 vs 技能樹）、一次性頁命名、總綱命名/type、trait rank 寫法、prose title、summary 空 vs null、feature 段首前綴（混元「化境：」）等 |
| D7 | 歷史 title 對齊：`data/title/title_機裝體`（4 移?）、`機裝體` 的 levels title「主體等級」與 pilot 一致、其它 title 稱號 168 的 id 前綴 title_（新類別用 gaizao_/grimoire_…）→ 全站 id 命名不一（可保留：舊 title 目錄相容） |

## 相關報告
- `BATCH-PROBLEMS-2026-12-27.md`（魔導書/修真/瞳術 問題總結）
- `GAIZAO-PILOT-2026-12-27.md`、`_GAIZAO_PILOT_A_REVIEW.md`、`_GAIZAO_PILOT_B_REVIEW.md`
- `_GAIZAO_GZ*_report.md`（進行中）

## 更新（2026-12-28 晚）
- **改造 178／178 已完成**（見 `GAIZAO-COMPLETE-2026-12-28.md`；C1 已結）。
- **血統 216／216 已完成**（`BLOODLINE-COMPLETE-2026-12-28.md`；12 R2 覆核，37 確認錯誤修正；整修對齊 essence 18→null、ref 0）；新增血統灰色：(a) 87 extra features（原文有詳述未列 traits）、(b) 19 檔 essence null（原文無本質行）、(c) 大量 price null（原文無價格欄）、(d) placeholder feature text（無詳述 trait）、(e) writer build script 未同步 review 修正。
- **技藝／能量池先行評估完成**：`EVAL-JIYI-NENGLIANGCHI-2026-12-28.md` — 技藝 209（僅 7 technique REG→無 REG 流程）、能量池 61（無 REG；待定 schema：levels＝能量池級價／skills＝額外用法／子頁是否獨立資源）。待你拍板後 pilot。
- 全站現況：**655 JSON PASS**／items **10,896 卡**／samples **629**。

## 更新（2026-12-29 凌晨）
- **技藝 209／209 完成**（`JIYI-COMPLETE-2026-12-29.md`）：12 writers＋12 R2（確認錯誤 16 處／12 檔全修）＋4 位 R3（209/209 PASS、R2 修正驗證通過、新錯誤 0）＋整修對齊（levels title 2 檔正規化）＋整體檢查。
- 技藝灰色（列各 R2/R3 報告）：原文矛盾照錄（CQC 1000 分 vs 6 XP、飛燕增幅上限、霸刀二 vs 三、真釋迦價格/前提倒掛、海虎 C/B 無名、劍道 CD/BC/AB 價、元素論 等級 S/價 SS+20000、五極 SSSSS/S+20000、雷電「２１ＸＰ進化」等）；兩儀式系列價 vs 每招價；仙風雲體術 REG §7 待裁定；writer build script 未同步 R2 修正（重跑會覆蓋）。
- **全站現況：864 JSON PASS／items 12,122 卡（特性 5,926／技能 5,644／附屬 526／子資源 26）／samples 838**。
- 下一步：能量池 61 待你拍板 schema（方案 A：levels＝能量池級價＋skills＝額外用法＋子頁 branch 併入或獨立；方案 B：整頁 prose+skills 不造 levels）＋pilot；物品 103、專長 10、狀態/改善表單/批次替換。

## 更新（2026-12-30 早上）
- **物品 103／能量池 61／專長 130 全部完成**（REMAIN-COMPLETE-2026-12-30.md）：writers（pilot＋W1–13＋E1–6＋SB1–4）→ R2 12 位 → R3 3 位 → 整修 → 整體檢查；全站 **1,158 JSON PASS**、items **14,699 卡**、samples **1,132**、物品總覽三視圖。
- 新增決定：物品保留原本質→等級目錄＋總覽頁切換（原文目錄／依等級／依類型）；能量池不標價＝不能買（不自創 price）；專長不標價格（房規）、五類、level 依原文標註；缺陷/天賦/怪癖不進資源（之後規則書）。
- 待辦：P0（樣張首頁文案／篩選／入口）、缺陷/天賦/怪癖規則書頁、狀態/改善表單/批次替換；各類灰色取捨見 R2/R3 報告。
