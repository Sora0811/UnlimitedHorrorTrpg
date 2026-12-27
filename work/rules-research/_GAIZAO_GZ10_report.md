# GZ10 改造批次報告（2026-12-27）

- 名單 9 檔（光明生物 2、黑暗生物 7）；無 REG → 不寫 ref。原文 blocks/strays 為權威，md-v2 僅互證。
- 建檔：`work/rules-research/_GAIZAO_GZ10_build.py`（`--audit` 內建 orphan/rank、regex、子串、覆蓋、md-v2 檢查）。
- 產出：`data/gaizao/<id>.json` 9 檔、`reader/samples/<id>.html` 9 檔（經 renderer）。

## 每檔統計

| id | blocks（＋strays） | levels | features | skills | prose | summary字數 | traits |
|---|---:|---:|---:|---:|---:|---:|---:|
| gaizao_烈日行者 | 18 | 1 | 6 | 0 | 0 | 160 | 6 |
| gaizao_神話英雄 | 97 | 9 | 25 | 0 | 1 | 46 | 25 |
| gaizao_安卡如吸血鬼 | 22 | 1 | 6 | 0 | 0 | 222 | 6 |
| gaizao_巫妖 | 19 | 1 | 6 | 0 | 0 | 194 | 6 |
| gaizao_耐奧祖之賜 | 12 | 1 | 3 | 0 | 0 | 126 | 3 |
| gaizao_神孽 | 123＋7 | 15 | 26 | 0 | 1 | 261 | 26 |
| gaizao_遠古魔靈昇華 | 19 | 1 | 5 | 0 | 0 | 34 | 5 |
| gaizao_蓬萊藥 | 23 | 1 | 3 | 0 | 0 | 408 | 3 |
| gaizao_賢者之石 | 49 | 5 | 15 | 0 | 1 | 172 | 15 |

- 未覆蓋段：**0**（blocks 382/382、strays 7/7；標題/本質/價格/屬性/能量池/技能樹/特性列/特殊等皆有去處）。
- 原文無技能樹／專屬道具規格 → 9 檔一律不建 skills／attachments。

## 原文覆蓋表（摘要）

- 建檔時以 `Doc.blk/fld/stray` 逐段認領；audit 再將 JSON 玩家文字切段對原文（CRLF 正規化後）做子串驗證，全部命中（0 例外）。`--audit` 會重印每檔 `used x/y`。
- 神孽 7 個 `<p>` 外游離字（parse_strays）全部納入，見疑點 2。
- CRLF 例外（僅空白）：神話英雄 blocks 18/27/37/48/58/68/80、安卡如 block 8（屬性行）`\r\n`→單空格；神話英雄 block 23（兩特性）、神孽 block 86（強化之力＋X加強）的段內 LF 轉為段落分隔 `\n\n`。無改字。
- semicolon 欄位照原文處理：神話英雄 b22「描述；」、b60「特性；」；神孽 b78「描述；」；賢者之石 b33/b41「屬性；」；特性名前綴「半神；」（神話英雄 b85）、「超凡之體；」（賢者之石 b12）皆已正確去前綴。

## md-v2 互證

- 9 檔內容（去空白後）皆能在 md-v2 找到（389/389 段）；**未見截短或漏段**，md-v2 無原文以外的內文行。
- 差異僅結構／標題：md-v2 以 `#` 重排（頁首「巫妖」vs 原文「巫妖轉化」、「安卡如吸血鬼」vs 原文「安卡如（Akhkharu）-亞山吸血鬼」）；神話英雄 b23 兩特性合併為一段且只有「銅鐵澆築」小標、「半神」無小標；神孽下屬名在 md-v2 是普通行（原 HTML 游離字）、`D級總綱：` 在 md-v2 無尾冒號；賢者之石「屬性自由分配」無 md-v2 小標（內文仍在）。內容不受影響。

## 取捨與疑點

1. **神孽結構（最大疑點）**：原文 D/C/B/A 各有「總綱」（價格／特性／特殊）＋下屬神孽（最低神孽等級／屬性／特性／描述）；下屬無獨立價格，規則為「獲得對應等級時自動獲得同級一個」。JSON 將 4 總綱＋11 下屬全放進 `levels`：下屬 `level` 用所屬 D/C/B/A、`label`=下屬名、`price`=null、`note`=「最低神孽等級：X級」、`attributes`/`traits`/`text` 照原文；`features` 26 依 trait 順序對齊。若維護端要把下屬做成 options 或子資料，需另定 schema。
2. **神孽游離字**：`D級總綱：`、`時間之費阿尼之行`、`創造之阿納希姆之齒輪`、`A級`、`夢境之夢蛹之幻想`、`火之法厄同之熔岩`、`冰之宙克斯克爾之徹骨寒冷`（7 段）原在 `<p>` 外；全數補入（`D級總綱：` 作 D 總綱 label，去尾冒號）。不補會缺 D/C/B 下屬名、A級與三個 A 下屬名。
3. **特性名 vs 詳述小標不一致**：
   - 神話英雄 B「英雄出世」：特性列「直感」、詳述小標「堅韌不拔」→ feature.name 取 trait「直感」，text 保留原文全段「堅韌不拔：…」（不硬套前綴）。
   - 神孽 C「褻瀆之地獄火之驕傲」：特性列「烈焰」、詳述小標「地獄邊緣」→ feature.name「烈焰」，text 保留「地獄邊緣：…」。
   - 神話英雄 A「傳奇英雄」：詳述有兩段同名「超限」（b74、b76–77，b75「天命」夾在中間）→ 合併為單一 feature「超限」，text 依原順序 74→76→77；trait 仍單一超限，避免重複 key。
4. **特性有名、原文無獨立詳述**：烈日行者「光明生物」、神話英雄 D「光明生物」、巫妖「命匣」、蓬萊藥「黑暗生物」、神孽 D「黑暗生物」、賢者之石 D「黑暗生物」→ feature.text 只取特性名本身（GZ2a 慣例，不補新規則）。巫妖命匣的完整說明仍在 prerequisite 原文中，未搬進 feature。
5. **賢者之石**：「屬性自由分配」每級只在特性行 → feature.text 用同級「屬性：」原文值（不死人／GZ3b 慣例）。D 的嵌套「特殊：」（賢者之石規格 b15–16）留在「致命弱點」text 內；row.special 只取 b11。頁尾「賢者能量」（b47–49）非特性列名 → prose「賢者能量」；能量池只有 D 寫「賢者能量」，C–S 無該欄不沿用。
6. **一次性判定**：安卡如、巫妖、耐奧祖、遠古、蓬萊藥無等級 heading → level「一次性」、label「一次性改造」、oncePrice=price。前四檔原文特殊有「一次性改造」；蓬萊藥原文無「一次性」字樣，label 為結構標籤。烈日行者有 C級 heading 且特殊寫「一次性改造」→ 仍作 C 級單列（price C+1000，oncePrice null）。
7. **prerequisite**：巫妖、遠古保留原文「基礎前提；」「特殊前提：」子標與全部後續段（含命匣／轉化流程）入頂層 prerequisite；神話英雄、神孽的「選開：」去前綴後入 prerequisite。巫妖／遠古 oncePrice 為原文「特殊，見下（這視為花費了A+4000）」。
8. **原文照錄**：價格空格（如 D+ 5 00、C+ 10 00、S+ 8 000）、原文異體字／錯字／標點（獲得獲得、太太陽、話英雄、神聖是紋印、原文明列的「特性：無所畏懼…」等）全未改。
9. **神孽 summary** 為「描述：」至「特殊：」前全文（b3–16，含 13 個下屬名列表）；神孽頂層「特殊：」（b17–18、20–24）→ prose「特殊」，選開→prerequisite。神話英雄頂層「特殊：購買順序」（b4）→ prose「特殊」，選開→prerequisite。
10. **蓬萊藥 summary** 含引言至 b14（「沒有自帶帶異能…」「功能一…」兩段無其他欄位標頭，按原文留在描述全文）。屬性行不存在 → 省略 attributes（非 null）。
11. 標題差異：頂層 name/id 依批次名單（安卡如吸血鬼、巫妖），原文頁首見 md-v2 段。
12. 烈日行者 原文「屬性：無」→ attributes="無"（明確欄位照錄）；神孽總綱列無屬性欄 → 省略 attributes（不補）。

## Validation

- `python build/check_resource_json.py`：**PASS 9/9**；`python build/render_resource.py`：**rendered 9/9**（reader/samples）。
- trait↔feature：**95/95**，orphan 0（雙向）、rank mismatch 0、重複 key 0；玩家文字 regex（§／獨立 pN／待裁定／原文疑誤／原文無此欄／自檢／段號／節錄／REG）**0**；切段子串檢查 **0 例外**；覆蓋 **382/382 blocks＋7/7 strays，未覆蓋 0**；`ref` 0；`notes` 全 `[]`。
- 重建：`python work/rules-research/_GAIZAO_GZ10_build.py`；自檢：`python work/rules-research/_GAIZAO_GZ10_build.py --audit`。
