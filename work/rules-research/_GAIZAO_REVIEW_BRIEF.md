# 改造批次獨立覆核（R2）共同指示

根目錄 `D:\Codex\UHTRPG rulebook`。你是**獨立覆核者**，不是建檔者；writer 的報告只作參考，不可全信，全部要自己用原文驗。

## 先讀
- `work/rules-research/_GAIZAO_COMMON_BRIEF.md`（規格與原則）
- `work/rules-research/_GAIZAO_BATCHES.md`（你要覆核的批次名單）
- `work/rules-research/GAIZAO-PILOT-2026-12-27.md`、`_GAIZAO_PILOT_A_REVIEW.md`、`_GAIZAO_PILOT_B_REVIEW.md`（覆核標準與已知取捨）

## 覆核項目（每批；用你自己的腳本重驗，不沿用 writer 的 self-check）
1. **原文保真**：對每檔 `parse_blocks('資源/改造/'+rel)`；把 JSON 玩家文字（summary、levels.text/special/attributes/price/pool/trees、traits.name/rank、features.name/text/rank、skills 各文字欄、prose.text、attachments.text）切段去欄位前綴後，檢查是否為原文 blocks 字串的子串；列出所有非原文文字（即使一字/標點/空白差異）與位置。已知可接受例外：段內 CRLF 合併為單空格（需披露）。
2. **原文覆蓋**：原文每個 block 是否有去處（或說明：標題/本質/屬性/頁首欄位/跨段合併/已知排除）。列出漏段（漏段＝嚴重，必須修或明確列理由）。
3. **結構**：validate PASS；levels rows 必填齊；traits↔features 同名同級同 rank orphan 0（雙向）；same-name 重複（level,name）；features text 非空；special/attributes/pool/trees/price 與原文一致（「無」→null）。
4. **skills/道具/總綱**：skills 是否誤吃下一技能標題/漏段/錯 meta（action/cost/range/area/target/duration/prerequisite/price/level）；道具裸價（如 500）level null 是否正確；總綱（無 levels/features/skills，只 prose＋summary）核對。
5. **判斷取捨**：明顯違反鐵律（改字、摘要、補原文沒有、把規則塞錯欄）→ 修；灰色地帶→列報告不改。
6. **玩家向衛生**：regex `§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄` 0 命中；無 ref 欄；notes []。
7. **修正**：只修確認錯誤，最小修改；修完重跑 check/render 與 orphan/regex。疑義不改，列報告。
8. **報告**：`work/rules-research/_GAIZAO_<你的批名>_REVIEW.md`（≤200 行）：每批 PASS/FAIL 計數（保真/覆蓋/結構/衛生）、找到的問題清單（含檔名與原文證據、已修/未修）、遺留疑點。最終訊息簡短：RESULT: ok/問題摘要＋檔數。
9. 範圍：只改你負責批次內的 `data/gaizao/*.json`、重 render 的 `reader/samples/*.html`、你的報告與臨時腳本（可放 work/rules-research/_r2_*，收尾清掉）。不改其他批次、不改 scripts、不跑索引/站點腳本。效率：腳本自動化全量檢查＋人工抽看高風險檔（技能樹/一次性/長文/總綱）；以「全量腳本 0 實錯、疑點列報告」收尾。
