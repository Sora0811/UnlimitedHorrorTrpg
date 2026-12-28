# 技藝批次共同指示（無完整 REG）— writers 必讀

根目錄：`D:\Codex\UHTRPG rulebook`。

## 先讀
1. `work/rules-research/_JIYI_BATCHES.md`（你的批次名單：md-v2 rel / 輸出 id / name / 原文 rel）
2. 體例範本（同 schema 跨類別）：`data/bloodline/bloodline_血族.json`（levels+features+skills）、`data/bloodline/bloodline_告死鴉.json`、`data/gaizao/gaizao_假面騎士Amazon.json`、`data/gaizao/gaizao_克圖格亞.json`、`data/title/title_機裝體.json`
3. 建檔腳本範本：`work/rules-research/_XUEZAO_X5_build.py`、`_XUEZAO_X9_build.py`、`_GAIZAO_GZ3_build.py`（強烈建議複製 parse_blocks 抽取方式，程式化抽字）

## 來源
- 原文：`sys.path.insert(0,'build'); import rule_digest as R; R.parse_blocks('資源/技藝/' + rel)`（**原文本體為權威**；段不在 `<p>` 的用 `R.parse_strays` 收，報告列明）
- md-v2：`md-v2/資源/技藝/<rel>.md` 只互證（可能截短/漏段；玩家文字以原文 blocks 為準）
- **REG 僅 7 個 technique REG**：`technique_仙風雲體術.md` + `_B/_K/_B_K/_K5/_B_K5` 變體、`technique_永久瞳術固化.md`；若名單含仙風雲體術可參考 REG §7 疑點，但 REG 段號是它自編（§/非空段），與 parse_blocks 不同，且玩家文字仍以原文 blocks 為準。其餘無 REG → **不寫 `ref`**（全都不要寫 ref）。

## 技藝頁常见結構（209 檔文體分散，先讀你名單各檔原文）
- 多數：`# 名` →（可選 `## 技藝` wrapper）→ 欄位行 `價格：`／`本質：`／`前提：`／`特性：`／`技能樹：`／`分類：`／`描述：`… → `## 特性名`（特性全文）→ `## 技法名`（技能：`動作：`／`消耗：`／`能耗：`／`射程：`／`範圍：`／`目標：`／`持續：`／`效果：`／`描述：`／`增幅：`／`研發：`…）
- 有些頁：`## D級`／`## B 級` 等「等級式技法」（該級含 價格/動作/效果…）→ **放 skills**（level=D、price、meta…），或若該級有 traits/特性而無動作→ levels/features。
- `## 被動能力`／`## 連續技`／`## 女` 等小標：依內容判定（有動作/消耗/射程→skills；否→features/prose）。
- `## 技藝` wrapper 不當 level；同名多技法可用 level/branch 區分。一頁可能多技法→同一 JSON 的 `skills`。

## 輸出 JSON（uhtrpg-resource/1）
- 路徑 `data/jiyi/<id>.json`（id/name 由名單）；`type:"技藝"`；`source:"資源/技藝/"+rel`。
- 頂層：`schema,id,type,name,source,essence,prerequisite,oncePrice,summary,sections,notes([])`。
  - `essence`＝原文「本質」（無→目錄? 技藝目錄多為類別如 其他能力/劍法_刀法 → 非本質 → null；原文有 科技/特異/魔幻 本質才填）；`prerequisite`＝原文「前提」（無→null，不要把必要條件誤當前提除非原文有前提欄/句）；`oncePrice`＝原文「一次性價格」或一次性全頁價（分級購買→null）；`summary`＝原文「總描述/描述」全文（無→""）。
- sections 建議：`levels`（title「主體等級」）→ `features`（title「特性詳述」）→ `skills`（title「技能」或原文樹名）→ `attachments`（裝備/生成物規格，如有）→ `prose`（全書規則/總描述/分類說明，title 用原文小標）。
- **levels** rows（只用於明確等級表/有等級價的資源；不是每頁都需要）：`level`（D/C/B/A/S/AA/自訂/一次性）、`label`（原文級名）、`price`、`pool`、`trees`（陣列）、`traits`（`[{name,rank}]` 原文標記 無/雙特性/…）、`special`、`text`（原文該級描述全文，去前綴；不重複欄位文字）、可選 `attributes`/`branch`/`note`。**若該級只有 skill 式欄位（動作/消耗/效果），放 skills 不放 levels**（避免 meta 無處放）。
- **features**：`name,level,rank,text`（可選 `tree`）；text＝原文全文（多段 `\n\n`，去「特性名：」前綴）；rank 與 traits 同名同級一致；**traits↔features 同名同級 orphan 0**。
- **skills**：`name,level,price,branch,action,cost,dc,range,area,target,duration,text,effect,note,prerequisite,produces`（原文無→null）；level 可取 D–S/自訂（原文有級名）；price 依原文（含裸價/一次價）；text=原文描述全文（去「描述：」）、effect=原文效果全文（去「效果：」，增幅/研發/特殊/被動段保留標籤併 effect 或 note）；meta 只依原文欄位；無 ref。
- **attachments**（如有）：`name,relation,text`（原文規格全文；relation 用原文用語）。
- **prose**：`{kind:"prose", title, text}`；title 用原文小標。
- **鐵律**：玩家文字全部照原文（不改字、不改異體字/錯字/空格/標點、不摘要、不補原文沒的規則/數值/價格）；只去欄位前綴；不得有 `§`、`pN`、`待裁定`、`原文疑誤`、`原文無此欄`、`自檢`、`段號`、`節錄`、`REG` 等內部字樣；不確定→null＋報告疑點。原文段內 CRLF 合併單空格（不改字）；段落之間 `\n\n`。notes `[]`。

## 自檢（每檔）
- `python build/check_resource_json.py data/jiyi/<id>.json` PASS；`python build/render_resource.py data/jiyi/<id>.json` rendered
- trait↔feature 同名同級同 rank orphan 0（腳本實測）
- 玩家 regex 0：`§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄`
- **原文覆蓋表**：原文 blocks 每段有去處（或列未對應段與理由）；玩家文字切段後皆可回原文子串（CRLF 合併例外列出）

## 報告（務必寫，簡潔 ≤250 行）
`work/rules-research/_JIYI_<JM>_report.md`：每檔 levels/features/skills/prose 數、summary 字數、原文 blocks 數、未覆蓋段與理由、md-v2 差異、取捨/疑點、validation 一行。

## 範圍
- 只改/新增名單內的 `data/jiyi/<id>.json`、`reader/samples/<id>.html`（經 renderer）、你的報告與 build script（`work/rules-research/_JIYI_<JM>_build.py`）。
- 不改其他批次/scripts、不跑索引/站點腳本。
- 最終回報簡短：`RESULT: ok`＋檔數/最重要疑點 1–3 行。
- 效率：全部檔有 JSON、過 check/render、orphan 0、regex 0、報告列疑點即收尾；不要單檔無限深挖。
