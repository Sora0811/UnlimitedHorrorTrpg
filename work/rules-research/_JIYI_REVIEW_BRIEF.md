# 技藝批次獨立覆核（R2）共同指示

根目錄 `D:\Codex\UHTRPG rulebook`。你是**獨立覆核者**，不是建檔者；writer 報告只參考，要自己用原文驗。

## 先讀
- `work/rules-research/_JIYI_COMMON_BRIEF.md`（規格與原則）
- `work/rules-research/_JIYI_BATCHES.md`（你負責的批次名單）
- `work/rules-research/_XUEZAO_REVIEW_BRIEF.md`、`_XUEZAO_RX2_REVIEW.md`、`_XUEZAO_RX6_REVIEW.md`（覆核標準與常見錯誤）

## 覆核項目（每檔；自己寫腳本重驗）
1. **原文保真**：`parse_blocks('資源/技藝/' + rel)`（另 `parse_strays`）；JSON 玩家文字（summary、levels.text/special/attributes/price/pool/trees、traits.name/rank、features.name/text/rank、skills/attachments 各文字欄、prose.text）切段去欄位前綴後，是否為原文 blocks 字串的子串；列出所有非原文文字（一字/標點/空白）與位置。允許例外：段內 CRLF 合併單空格（披露）、結構性標題（section title/name 依名單等，需列明）。
2. **原文覆蓋**：原文每個 block/stray 是否有去處（標題/欄位/跨段合併/已知排除可）；列漏段（漏段＝嚴重，必修或明確理由）。
3. **結構**：validate PASS；levels rows 必填齊；traits↔features 同名同級同 rank orphan 0（雙向；extra features 可接受但要列）；same-name 重複；features text 非空；skills meta 對原文（action/cost/range/area/target/duration/prerequisite/price/level/dc/produces）且不誤吃下一技能標題；special/attributes/pool/trees/price 對原文（「無」→null）。
4. **表示取捨**：技法用 skills（有動作/消耗/射程/效果）vs levels（純等級表）是否合理；`## 技藝` wrapper 不當 level；等級式技法（如 霸氣 ## D級）是否進 skills 且 meta 正確。
5. **玩家向衛生**：regex `§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄` 0 命中；無 ref；notes []。
6. **修正**：只修確認錯誤（最小修正，修完重跑 check/render + orphan/regex）；疑義不改、列報告。
7. **報告**：`work/rules-research/_JIYI_<JM>_REVIEW.md`（≤200 行）：PASS/FAIL 計數（保真/覆蓋/結構/衛生）、問題清單（文件＋證據、已修/未修）、遺留疑點。最終訊息簡短：RESULT＋檔數/問題數。
8. 範圍：只改負責批次的 `data/jiyi/*.json`、重 render 的 samples、報告與臨時腳本（收尾清掉）。不改其他批次/scripts、不跑索引/站點腳本。效率：腳本全量＋人工抽看高風險檔（長文/多技法/等級式/技能樹/一次性），盡快收尾。
