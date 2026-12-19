# UHTRPG 資源登錄整理包（2026-12-20）

範圍：六類資源已登錄的 REG（v7 八節、§7 六欄）＋整併報告與規範。原文（`Resource/資源`）唯讀未收錄。

## 內容

```
reg/    243 份 REG：稱號 168、修真 17、瞳術 30、魔導書 21、血統 7
docs/   41 份：規範、大彙整、EC 合併、裁定分流與待處理清單、R2B 複核報告、R2f 變更紀錄、R3 檢查、回溯 changelog、工具腳本
README.md
```

`docs/` 必看四份：
1. `TITLE-CONSOLIDATED-2026-12-18.md` — 稱號全量彙整（168 頁；含逐檔索引）
2. `CONSOLIDATED-REVIEW-2026-12-18.md` — 六類大彙整（進度、全庫 §7 統計、EC 趨勢）
3. `ENUM-RULING-BUCKETS-TITLE.md` — 稱號 622 條「裁定」分流：386 列可自裁、236 列→9 條需維護者主題與方案
4. `EC-CONSOLIDATED-v2.md` — 例外類別 EC1–EC31（含稱號第二輪新增）

## 統計（五類六欄 REG 全 243 檔）

| 類型 | 檔數 | §7 列 | 備註 |
|---|---:|---:|---|
| 稱號 | 168 | 1,548 | 稱號 138／流派 30；四步完成 120（第二輪 40＋第三輪 80），回溯 48 |
| 修真 | 17 | 234 | 全部四步完成 |
| 瞳術 | 30 | 184 | 新 27 四步；舊 3 回溯 |
| 魔導書 | 21 | 261 | 新 20 四步；舊 `荷布_B` 1 回溯 |
| 血統 | 7 | 77 | 7 檔回溯 |
| **合計** | **243** | **2,304** | |

§7 類別合計：**裁定 852／原文疑誤 448／變體待補 257／備註 747**。
逐列清單：`docs/PENDING-RULINGS-2026-12-18.md`（非備註 1,557 列：裁定 852＋原文疑誤 448＋變體待補 257）。

校驗：`build/reg_qa.py` 稱號 166／168 PASS（2 WARN：`title_死神稱號`、`title_預言之子` 仍為舊 K §2）；修真 17／17、瞳術 30／30 PASS；血統 6／7（`bloodline_螺旋族` WARN）、魔導書 20／21（`grimoire_荷布的魔法作戰筆記_B` WARN）。WARN 皆為既有舊格式問題。

## 未完成／未收錄

- **改造 178** 未開始；**血統** 209 份未做（僅 7 檔回溯）
- 4 個「總綱」頁（稱號）未登錄（屬規則頁）
- 稱號 §7 需維護者 9 條主題（見 `ENUM-RULING-BUCKETS-TITLE.md`；建議方案 A 皆已在報告中）
- 稱號第三輪 10 個 EC 候選（未併入 `EC-CONSOLIDATED-v2.md`）
- 舊格式檔待重做：`title_死神稱號`、`title_預言之子`、`bloodline_螺旋族`、`grimoire_荷布的魔法作戰筆記_B`
- 未收錄：`technique/`、`item/`、`spell/`、`specialty/` 等舊格式檔（非本次六類範圍）

## 工具

- `docs/gen_title_consolidated.py` — 重生成 `TITLE-CONSOLIDATED`（路徑寫死 `D:\Codex\UHTRPG rulebook`）
- `docs/gen_pending_rulings.py` — 重生成 `PENDING-RULINGS`
- 主工具在 repo `build/reg_qa.py`、`build/rule_digest.py`（未放入本包 docs）
