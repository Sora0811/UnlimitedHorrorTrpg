# 改造 178／178 完成 ＋ 整修對齊（2026-12-28）

## 完成範圍
- 178 檔案全部有 JSON：`data/gaizao/` 176 檔（pilot 4：不死人、克圖格亞、假面騎士Amazon、假面騎士_總綱；批次 GZ2a 9、GZ2b 11、GZ3 10、GZ3b 8、GZ4 15、GZ5 16、GZ6 20、GZ7 19、GZ8 14、GZ9 20、GZ10 9、GZ10b 11、GZ11 10）；既有 2 檔在 `data/title/`（機裝體、太陽階梯，未搬動）。
- 批次名單：`_GAIZAO_BATCHES.md`／manifest；共同指示 `_GAIZAO_COMMON_BRIEF.md`、覆核指示 `_GAIZAO_REVIEW_BRIEF.md`。
- 所有改造 JSON：原文 `parse_blocks` 為權威（程式化抽字），不寫 ref（gaizao 176 檔 ref=0；title 2 檔既有 ref 保留）。

## 覆核（R2）結果
10 個獨立覆核者全數完成，全量腳本驗原文保真（玩家文字切段→原文子串；CRLF 合併例外已披露）、原文 blocks 覆蓋、trait↔feature orphan、rank、玩家 regex、check/render：

| reviewer | 批次 | 檔數 | 確認錯誤（已修） |
|---|---|---:|---|
| R1a | GZ2a+GZ2b | 20 | 14 處／4 檔（特甲效應 11 段冒號空格、蒼色懸浮 1 段、強殖 AA／機殼 S row.text「描述：」殘留） |
| R1b | GZ3+GZ3b | 18 | 1 處（Overlord 漏 block15 描述） |
| R2a | GZ4 | 15 | 0 |
| R2b | GZ5 | 16 | 0 |
| R3a | GZ6 | 20 | 1 處（貝薩因都「愛與寬容」開啟條件括號被當前綴剝掉） |
| R3b | GZ7 | 19 | 3 處（寄生獸／替身使者漏 strays；最屌之人 B 級同名 feature 以 branch 消歧） |
| R4a | GZ8 | 14 | 0 |
| R4b | GZ9 | 20 | 1 處（第三質點 B「提升-天使：刻刻帝」段錯掛、七之彈被吃段） |
| R5a | GZ10+GZ10b | 20 | 3 處（自然賜福／英靈契約／渾天寶鑑漏 strays） |
| R5b | GZ11 | 10 | 1 類×10 檔（source 前綴重複「資源/改造/」） |

合計確認錯誤 **24 處**（10 類），全數最小修正；其餘為灰色取捨（原文名/詳述名不一致、無詳述 trait 以名稱/屬性句充 text、缺級標題以價推、目錄式 rows、一次性 label 等）列各 review 報告未改。
註：部分 writer build script 未同步 review 修正（重跑會覆蓋：GZ2b、GZ3、GZ11 等）；如需重跑建檔，先修 script 或直接用現行 JSON 為準。

## 一起整修對齊（主線）
- **essence**：45 檔原文無「本質：」行而 null → 依目錄本質（科技本質改造→科技本質／特異本質改造→特異本質／魔幻本質類改造→魔幻本質）補齊；`特異 本質`（美食細胞）正規化為「特異本質」→ 共 46 檔修改。
- **ref**：gaizao 176 檔無 ref（覆核階段已清）；notes 全為 []。
- **oncePrice**：所有一次性 level row 有價者皆已同步 oncePrice（audit 0 缺口）；summary 全為字串（text 116／'' 62）。
- **型別/目錄**：data/gaizao 176 檔 id `gaizao_*`、type 改造；title 2 檔（機裝體／太陽階梯）保留原位 `title_*`（不搬，避免既有連結改動）。
- **主線最終**：全站 **439 JSON PASS**、改造 178 檔 trait↔feature orphan **0**、玩家 regex **0**；item 索引 **7,407 卡**（特性 3,528／技能 3,394／附屬 459／子資源 26）；samples **413**。

## 遺留（未自裁、列表見各報告）
1. 特性名 vs 詳述段名不一致：一律 trait 名為 feature.name、text 取詳述全文（落差列報告）。
2. 原文無詳述段之 trait：feature.text 以原文名稱／屬性句／前提句充當（不改字）。
3. 無級標題頁以價推 level（第二/第八/第十/暮光等）；目錄式 pages（基礎基因 29 列、雷獸、蟲王、縫合怪篇、希望育成 45 levels、貝薩因都 skills 等）保留自訂 level/表示，R2 已列為灰色取捨。
4. 缺本質/本描述頁：essence 已依目錄補；summary 空字串。
5. 原文錯字/異寫照錄（富江「加值變化」、戰姬「可變武器」、馬里奧「頂磚」、紅馬尾「空想具現/空想具限」、冰霜「冰凍果實」、熔岩「岩漿果實」等）；name 依名單。
6. 神孽下屬選項以 levels rows 表示（無價、最低等級 note）——若維護端要 options/子資料需另定 schema。
7. 一次性頁 section title「一次性」vs「主體等級」依 writer 而異（label 一律原文）；可後續統一。
8. 尚未搬動 title_機裝體／title_太陽階梯 至 data/gaizao（id/連結政策）。
