# -*- coding: utf-8 -*-
import io
p = 'work/rules-research/RECEIPT-ROUND-2027-01-01.md'
s = io.open(p, encoding='utf-8').read()

rep = [
 ("等級卡顯示 `購買前提`、`選開規則`、`審核狀態`、`自訂層` flags；搜尋卡 `prerequisite`/`flags`（617 卡）；本級複製含全部限制",
  "等級卡顯示 `購買前提`、`選開規則`、`審核狀態`、`自訂層` flags；逐級前提 82 列（23 檔；56 列由等級描述的獨立「前提：」段移入）；搜尋卡 `prerequisite`（5,547 卡）／`flags`（617 卡：選開 598／待確認 23／自訂層 42）；本級複製含全部限制"),
 ("全部 2,982 張等級卡內嵌 `copy-data`（名稱/級別/實際價格/共通前提/購買前提/屬性/能量池/技能樹/特殊/特性文/描述/選開/審核）；2 份選級文件內嵌 `preview-data`（Python 預先算 HTML＋可獨立閱讀 copy；太陽階梯 C：D 舊版去取代句段＋C 現行，保留有效舊級能力）",
  "全部 2,982 張等級卡內嵌 `copy-data`（名稱/級別/實際價格/共通前提/購買前提/屬性/能量池/技能樹/特殊/特性文/描述/選開/審核；真換行）；2 份選級文件內嵌 `preview-data`（Python 預先算 HTML＋可獨立閱讀 copy；太陽階梯 C：D 舊版去取代句段＋C 現行，保留有效舊級能力）"),
 ("- 等級列 `prerequisite`（逐級購買前提）既有 28 列（荒古聖體 B 等）現在被**顯示、索引、複製**；`note`（40 列）也顯示。",
  "- 等級列 `prerequisite`（逐級購買前提）共 **82 列（23 檔）**：26 列既有（荒古聖體 B 等）＋56 列由 `text` 的獨立「前提：…」段移入（17 檔；人機改造等的「位置／前提」條目，原文照錄、只去欄位前綴）；另有 12 列是句中語句（如「…的前提…」），保留在 `text`，頁面與複製仍看得到。`note`（40 列）也顯示。"),
 ("- 搜尋卡（`data/index/items.json`）：`flags`（選開 598 卡、待確認 23 卡、自訂層 45 卡；共 617 卡有 flags）；等級列卡 `prerequisite` 取該列 prerequisite 否則文件 prerequisite；`extra` 含選開/審核文字（可搜尋）；`prerequisite`/`flags` 納入搜尋 hay。",
  "- 搜尋卡（`data/index/items.json`）：`flags`（選開 598 卡、待確認 23 卡、自訂層 42 卡；共 617 卡有 flags；重複 flag 0）；等級列卡 `prerequisite` 取該列 prerequisite 否則文件 prerequisite；`extra` 含選開/審核文字（可搜尋）；`prerequisite`/`flags` 納入搜尋 hay。（R2 覆核 M-2：原先自訂層 flag 重複，已去重。）"),
 ("- 全部 2,982 張等級卡都有 `copy-data`（audit：2,982 texts／0 bad）；`copyCard` 讀 `copy-data[card.id]`（無則 fallback 原 DOM）。",
  "- 全部 2,982 張等級卡都有 `copy-data`（audit：2,982 texts／0 bad）；`copyCard` 讀 `copy-data[card.id]`（無則 fallback 原 DOM）。複製文字為真換行（R2 覆核 M-1：`level_copy_text` 原誤用 `'\\\\n'.join` 字面反斜線 n → 已修為 `'\\n'.join`；audit E2 已加「不得含字面 `\\n`、必須含換行」斷言）。"),
 ("- **E1 R1**：選開 20 檔／審核 1 檔／自訂 3 檔；荒古聖體頁含 選開/待確認/自訂層/購買前提；copy-data 含購買前提、選開、審核；索引卡 flags 正確。",
  "- **E1 R1**：選開 20 檔／審核 1 檔／自訂 3 檔；荒古聖體頁含 選開/待確認/自訂層/購買前提；copy-data 含購買前提、選開、審核；索引卡 flags 正確（重複 flag 0、自訂層 42 卡）；等級列前提 82 列／23 檔。"),
]
for a, b in rep:
    assert s.count(a) == 1, a[:30]
    s = s.replace(a, b)

s += '''
## 11. R2 獨立覆核紀錄（2027-01-01）

覆核：`work/rules-research/_RECEIPT_R2_REVIEW.md`（獨立子代理，只讀驗證；全 repo 只新增該檔）。
- 實測通過：audit exit 0（1,158 docs／0 bad、2,982 rows、18,470 cards／uid 0 missing unique、17,440 anchor／0 missing、embed 1,158/1,158）；Node 實跑真 JS：5 必測卡 get/upgrade/restrict/get/get、快速醫療 344（191/42/85/26）、排序前 5 與真 JS 一致；太陽階梯 C copy 條件全過、有 `<del>`；script/style web=reader SHA 相同；乾淨 temp 複本 `rebuild_all.py` exit 0／48.7s、13 個關鍵檔重建前後 SHA256 全同；`assign_unit_uids.py` 連跑兩次 changed 0；遷移表 18,470/18,470 相符。
- **must-fix（2）→ 已修並回歸：**
  1. **M-1（R2 P0）**：`level_copy_text` 用字面 `\\n` → 2,982 筆 copy-data 黏成一行且印出 `\\n`（audit E2 原本太鬆）。已修 `build/render_resource.py:461`；E2 加斷言；全量重渲染、bad 0。
  2. **M-2（R1 P1）**：自訂層 flag 重複（荒古 自訂層卡 flags 兩個「自訂層」）。已修 `build/build_item_index.py` flags 去重；重跑索引 → 重複 flag 0、自訂層卡 42。
- **should（未阻塞，已記）**：audit 以 print 為主而非 hard assert（exit code 不看 FAIL）；E3 是 Python 重現 JS 規則而非直接跑 JS（真 JS 已由 Node 實跑驗過）；`termCard` 未轉義（既有）；§0 的 prerequisite／flags 數字易誤讀（已修正為 5,547／617 卡）。
- 另在本輪收尾時補做「逐級前提」：把 text 內獨立成段的「前提：…」56 列移入 `prerequisite`（17 檔），級列前提 26 → 82 列（23 檔）；重建、audit E1 已驗。
'''
io.open(p, 'w', encoding='utf-8').write(s)
print('report updated')
