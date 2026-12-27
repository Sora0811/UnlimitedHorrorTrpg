# 改造批次共同指示（無 REG）— writers 必讀

根目錄：`D:\Codex\UHTRPG rulebook`。

## 先讀
1. `work/rules-research/GAIZAO-PILOT-2026-12-27.md`（pilot 經驗與原則）
2. `work/rules-research/_GAIZAO_BATCHES.md`（你的批次名單：md-v2 rel / 輸出 id / name / 原文 rel）
3. 體例範本：`data/gaizao/gaizao_不死人.json`、`gaizao_克圖格亞.json`、`gaizao_假面騎士Amazon.json`、`gaizao_假面騎士_總綱.json`；以及 `data/title/title_機裝體.json`、`title_太陽階梯.json`
4. pilot 報告：`_GAIZAO_PILOT_A_report.md`、`_GAIZAO_PILOT_B_report.md`（看結構取捨與原文抽取方式）
5. 建檔腳本範本：`work/rules-research/_GAIZAO_PILOT_A_build.py`、`_gaizao_pilot_b_build.py`（強烈建議複製其 parse_blocks 抽取方式寫自己的 build 腳本，程式化抽字）

## 來源
- 原文：`sys.path.insert(0,'build'); import rule_digest as R; R.parse_blocks('資源/改造/' + rel)`；**原文本體為權威**。
- md-v2：`md-v2/資源/改造/<rel>.md` 只用來互證（可能截短/漏段；一切玩家文字以原文 blocks 為準）。
- 無 REG → **不寫 `ref`**（省略）。不引用頁碼。

## 輸出 JSON（uhtrpg-resource/1）
- 路徑 `data/gaizao/<id>.json`（id 由名單給定；name 由名單給定）。
- 頂層：`schema,id,type("改造"),name,source("資源/改造/"+rel),essence,prerequisite,oncePrice,summary,sections,notes([])`。
  - `essence`＝原文「本質」；`prerequisite`＝原文「前提」/「選開」等（無→null）；`oncePrice`＝原文「一次性價格」/種族外價格（無→null）；`summary`＝原文「總描述/描述」全文（原文無總描述 → `""` 或 `null`，但不要拿全書規則充當）。
- `sections` 順序建議：`levels`（title「主體等級」；一次性用「一次性」；靈活照原文）→ `features`（title「特性詳述」）→ `skills`（title 用原文樹名或「技能樹」）→ `attachments`（若有生成物/裝備規格，否則不建）→ `prose`（其他全書規則/總綱段，title 用原文小標）。
- **levels** rows 鍵：`level`（D/C/B/A/S/AA 或自訂層名；一次性用「一次性」）、`label`（原文級名，如「D級」「D 級」「第一層」）、`price`（原文價格；無→null）、`pool`（原文能量池；「無」→null）、`trees`（字串陣列；無→[]）、`traits`（`[{name,rank}]`；rank 用原文標記「無/雙特性/三特性/負特性/正負特性/二負特性…」；無標記→「無」）、`special`（原文「特殊：」句全文去前綴；「無」或無欄→null）、`text`（原文該級描述全文，去「描述：」前綴；不要把 屬性/能量池/技能樹/特殊 欄位文字重複塞進 text）、可選 `attributes`（原文「屬性：」字串）、可選 `bonus`（基本加成）、可選 `note`。
  - 原文「屬性：無」而別處有實值 → attributes 放實值；衝突放報告（如 pilot 不死人）。
  - 頁首（等級前）的屬性/價格/特性/特殊行屬一次性頁 → 放在唯一 level row（level「一次性」）或頂層 oncePrice。
- **features** items：`name,level,rank,text`（可選 `tree`：技能樹特性）；text＝原文全文（多段用 `\n\n`；去段首「特性名：」/「特性名（標記）：」前綴）；rank 與 traits 同名同級一致；**traits ↔ features 同名同級 orphan 0**。
- **skills**（原文技能樹/專屬道具才建）：items `name,level,price,action,cost,dc,range,area,target,duration,text,effect,note,prerequisite,produces`（原文無→null 或不填；`ref` 不寫）。道具無等級 → level null、price 原文（純數字如 500 照錄）。effect 不要吃到下一個技能名/下一段；增幅/研發/特殊/升階等段併 effect 尾（保留標籤文字）。
- **attachments**（如有）：`name,relation,text`（原文規格全文）。
- **prose**：`{kind:"prose", title, text}`；title 用原文小標；text 原文全文。**總綱頁**：無 levels/features/skills，只 prose（每 ## 段一個）＋summary（總描述）；oncePrice null。
- **鐵律**：玩家文字全部照原文（不改字、不改異體字/錯字/空格/標點、不摘要、不補原文沒有的規則/數值/價格）；只去欄位前綴（`描述：`、`特性：`、`特殊：`、`價格：`、`本質：`、`前提：`、`屬性：`、`能量池：`、`技能樹：`）；不得有 `§`、`pN`、`待裁定`、`原文疑誤`、`原文無此欄`、`自檢`、`段號`、`錄`、`REG` 等內部字樣；不確定→null＋報告疑點。原文段內 CRLF 可合併為單空格（保留一句，勿改字）；段落之間用 `\n\n`。
- notes `[]`。

## 自檢（每檔）
- `python build/check_resource_json.py data/gaizao/<id>.json` → PASS
- `python build/render_resource.py data/gaizao/<id>.json` → rendered
- trait↔feature 同名同級同 rank orphan 0（以 scripts 實測）
- 玩家文字 regex 0 命中：`§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄`
- **原文覆蓋表**：原文 blocks 每段有去處（或列出未對應段與理由）；玩家文字切段後皆可回原文子串（CRLF 合併例外列出）。

## 報告（務必寫，簡潔）
`work/rules-research/_GAIZAO_<批名>_report.md`（≤250 行）：
- 每檔：levels/features/skills/prose 數、summary 字數、原文 blocks 數、未覆蓋段與理由、md-v2 差異（截短/漏段/異文）
- 遇到的取捨/疑點（不要只寫「已完成」）
- 全部 validation 結果一行（PASS 數/總數）

## 範圍
- 只改/新增你名單內的 `data/gaizao/<id>.json`、`reader/samples/<id>.html`（經 renderer）、你的報告與 build script（可放 `work/rules-research/_GAIZAO_<批名>_build.py`）。
- 不改其他批次檔案、不改 scripts、不跑索引/站點腳本。
- 回報最終訊息簡短：`RESULT: ok`＋檔數/最重要疑點 1–3 行。
- 效率：以「全部檔案有 JSON、過 check/render、orphan 0、regex 0、報告列出疑點」為收尾標準；不要在單檔無限深挖。
