# 血統批次共同指示（無完整 REG）— writers 必讀

根目錄：`D:\Codex\UHTRPG rulebook`。

## 先讀
1. `work/rules-research/_XUEZAO_BATCHES.md`（你的批次名單：md-v2 rel / 輸出 id / name / 原文 rel）
2. 體例範本（改造/修真/瞳術 JSON 相同 schema）：`data/gaizao/gaizao_假面騎士Amazon.json`（含 skills/prose）、`gaizao_克圖格亞.json`（含 D–S levels+features）、`gaizao_假面騎士_總綱.json`（總綱=只有 prose）、`gaizao_不死人.json`（一次性）；`data/xiuzhen/xiuzhen_體修.json`
3. 建檔腳本範本：`work/rules-research/_GAIZAO_PILOT_A_build.py`、`_GAIZAO_GZ3_build.py`（強烈建議複製 parse_blocks 抽取方式，程式化抽字）

## 來源
- 原文：`sys.path.insert(0,'build'); import rule_digest as R; R.parse_blocks('資源/血統/' + rel)`（**原文本體為權威**；若 HTML 有段不在 `<p>`，另用 `R.parse_strays` 收游離段，報告列明）
- md-v2：`md-v2/資源/血統/<rel>.md` 只用來互證（可能截短/漏段；玩家文字以原文 blocks 為準）
- **REG 僅 7 檔有**（`work/experiment/v6/reg/bloodline_半人馬.md`、`光之戰士`、`邪眼火妖`、`刺客_刺客信條`、`第七律者_炎之律者`、`第六律者_死之律者`、`螺旋族`）：若你名單含這些，可參考 REG §7 疑點／§3 特性表，但**玩家文字仍以原文 blocks 為準**；REG 的段號是它自編（§ / 非空段），與 parse_blocks 不同，不要拿 REG 段號寫 ref。
- 無 REG → **不寫 `ref`**。

## 輸出 JSON（uhtrpg-resource/1）
- 路徑 `data/bloodline/<id>.json`（id/name 由名單給定）。
- 頂層：`schema,id,type("血統"),name,source("資源/血統/"+rel),essence,prerequisite,oncePrice,summary,sections,notes([])`。
  - `essence`＝原文「本質」(or 目錄: 人類/光明生物/黑暗生物/非人類 或 特異本質/魔幻本質/科技本質；原文無→依目錄填；仍無法→null)；`prerequisite`＝原文「前提」(無→null)；`oncePrice`＝原文「一次性價格」/一次性頁價格（分級購買→null）；`summary`＝原文「總描述/描述」全文（無→""）。
- sections：`levels`（title「主體等級」；一次性→「一次性」）→ `features`（title「特性詳述」）→ `skills`（title 用原文樹名/「技能樹」）→ `attachments`（generated/裝備規格，如有）→ `prose`（全書規則/總綱段，title 用原文小標）。
- **levels** rows：`level`（D/C/B/A/S/AA/第N層/自訂層/一次性）、`label`（原文級名，如「D級」「D 級」「D級：xxx」）、`price`（原文價格；無→null）、`pool`（原文能量池；「無」→null）、`trees`（字串陣列；無→[]）、`traits`（`[{name,rank}]`；rank 原文標記 無/雙特性/三特性/負特性/正負特性…）、`special`（原文「特殊：」句去前綴；「無」/無欄→null）、`text`（原文該級描述全文，去「描述：」前綴；不重複 屬性/能量池/技能樹/特殊 欄位文字）、可選 `attributes`（原文「屬性：」字串）、可選 `branch`（同級多分支才用）、`note`。
  - 頁首（等級前）的屬性/價格/特性/特殊行屬一次性頁 → 放唯一 level row（level「一次性」）或頂層 oncePrice。
- **features**：`name,level,rank,text`（可選 `tree`：技能樹特性）；text＝原文全文（多段 `\n\n`；去段首「特性名：」/「特性名（標記）：」前綴）；rank 與 traits 同名同級一致；**traits↔features 同名同級 orphan 0**（features 多出而 traits 未列：可保留並在報告列明）。
- **skills**：`name,level,price,action,cost,dc,range,area,target,duration,text,effect,note,prerequisite,produces`（原文無→null 或不填；無 ref）；增幅/研發/特殊/升階等段併 effect 尾（保留標籤）。
- **attachments**（如有）：`name,relation,text` 原文規格全文。
- **prose**：`{kind:"prose", title, text}`；**總綱頁**：無 levels/features/skills（除非原文總綱本身有級別表，如含完整級別就依原文建，並在報告說明），只 prose＋summary。
- **鐵律**：玩家文字全部照原文（不改字、不改異體字/錯字/空格/標點、不摘要、不補原文沒的規則/數值/價格）；只去欄位前綴；不得有 `§`、`pN`、`待裁定`、`原文疑誤`、`原文無此欄`、`自檢`、`段號`、`節錄`、`REG` 等內部字樣；不確定→null＋報告疑點。原文段內 CRLF 合併單空格（保留一句，不改字）；段落之間 `\n\n`。notes `[]`。

## 自檢（每檔）
- `python build/check_resource_json.py data/bloodline/<id>.json` → PASS
- `python build/render_resource.py data/bloodline/<id>.json` → rendered
- trait↔feature 同名同級同 rank orphan 0（腳本實測）
- 玩家 regex 0：`§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄`
- **原文覆蓋表**：原文 blocks 每段有去處（或列未對應段與理由）；玩家文字切段後皆可回原文子串（CRLF 合併例外列出）

## 報告（務必寫，簡潔 ≤250 行）
`work/rules-research/_XUEZAO_<XM>_report.md`：每檔 levels/features/skills/prose 數、summary 字數、原文 blocks 數、未覆蓋段與理由、md-v2 差異、取捨/疑點、validation 一行。

## 範圍
- 只改/新增你名單內的 `data/bloodline/<id>.json`、`reader/samples/<id>.html`（經 renderer）、你的報告與 build script（`work/rules-research/_XUEZAO_<XM>_build.py`）。
- 不改其他批次檔案、不改 scripts、不跑索引/站點腳本。
- 最終回報簡短：`RESULT: ok`＋檔數/最重要疑點 1–3 行。
- 效率：以「全部檔案有 JSON、過 check/render、orphan 0、regex 0、報告列疑點」為收尾標準；不要在單檔無限深挖。
