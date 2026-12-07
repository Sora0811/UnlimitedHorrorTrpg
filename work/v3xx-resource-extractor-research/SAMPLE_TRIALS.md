# V3.26 試驗樣本資料摘要（非完整原文）

> 授權狀態未確認。本檔只保存短欄位名、抽取模型和核對結論，不含規則正文副本。來源內容請由連結回看。

## Sample A — 血統/本質型

- Source path: `資訊統合思念體.htm`
- Source: https://github.com/qwe17283991/UHTrpg326/blob/main/%E8%B3%87%E8%A8%8A%E7%B5%B1%E5%90%88%E6%80%9D%E5%BF%B5%E9%AB%94.htm
- Shape: 1 主條目；前置說明；多個階段；技能/能力描述區；多個重複效果和自由段落。
- Observed labels (representative, not exhaustive): `本質`、`價格`、`屬性`、`能量池`、`技能樹`、`特性`、`特殊`；技能區可見 `威力值`、`專業`、`成分`、`動作`、`能耗`、`射程`、`目標`、`範圍`、`持續`、`效果`。
- Extraction outcome: preserve document order; model phase sections with occurrence arrays; keep free prose and references as evidence-bearing blocks.
- Cross-check: 「見下」類引用不是空值；不同階段欄位不應被強制補齊；能力效果可重複。
- Unresolved: formal category key; whether phase labels map to one standard progression schema; automatic prerequisite extraction.

## Sample B — D 級輔助物品

- Source path: `D級輔助物品.htm`
- Source: https://github.com/qwe17283991/UHTrpg326/blob/main/D%E7%B4%9A%E8%BC%94%E5%8A%A9%E7%89%A9%E5%93%81.htm
- Shape: one HTML file groups multiple entries; separators vary; each entry may contain common labeled fields plus effect-name/prose blocks.
- Observed general field names: `本質`、`價格`、`分類`、`體積`、`重量`、`描述`。
- Extraction outcome: entries remain ordered list; labels and effect headings are represented as repeated occurrences; source node text is aggregated before parsing.
- Cross-check: `A99呼吸面罩` includes effect headings such as `免疫毒氣` and `供氧`; those are entry effects, not necessarily members of a closed universal field list.
- Unresolved: robust title-vs-prose detection; missing or malformed separators; class-wide item schema.

## Sample C — 輕型載具

- Source path: `輕型載具.htm`
- Source: https://github.com/qwe17283991/UHTrpg326/blob/main/%E8%BC%95%E5%9E%8B%E8%BC%89%E5%85%B7.htm
- Shape: multiple entries, separator paragraphs, general resource fields, vehicle stats, named features/effects, nested component/weapon grouping.
- Observed fields include: `本質`、`價格`、`分類`、`描述`、`體積`、`結構值`、`裝甲值`、`硬度`、`閾值`、`速度`、`旅行速度`、`重量`、`載員`、`出力`、`機動`、`特性`。
- Extraction outcome: generic and vehicle fields remain ordered occurrences; same paragraph may contain multiple labels; preserve raw unit/value string; represent suspected nested component relationships as candidate unless explicit.
- Cross-check: first entry includes compound vehicle stats; later title and weapon system enhancement group show a file can contain nested content beyond the primary vehicle record.
- Unresolved: reliable pairing of same-line labels; normalization of units/number semantics; component ownership/installation semantics.

## Trial status

All three pages were read as source HTML and manually summarized against their visible source block structure. There was no automated parser, full local HTML snapshot, block-by-block text inventory, or repeat-run determinism check. Therefore this is a successful **research loop** but not a machine-extraction pass/fail claim.
