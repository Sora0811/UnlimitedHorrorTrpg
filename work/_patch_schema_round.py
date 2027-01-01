# -*- coding: utf-8 -*-
import io
p = 'data/SCHEMA.md'
s = io.open(p, encoding='utf-8').read()

old = "  - `uid = resource_id + '#' + (anchor or id)`：穩定識別（唯一）；外部引用／快取請用 `anchor` 或 `uid`。\n"
new = "  - `uid`（2027-01-01 起）：**單元穩定 ID**（存在 JSON 單元上，如 `title_太陽階梯#f0007`／`#k0012`／`#i0003`／`#a0001`／`#l0005`；資源卡 `#resource`、專長卡 `#specialty`、子資源卡 `#child`）。插入／搬移／改名不變；外部引用／快取請用 `uid`（深連結另用 `anchor`）。舊 anchor-based uid 的遷移對照見 `data/index/uid_migration_2027-01-01.json`；規則見 `data/ID-POLICY.md`。\n"
assert s.count(old) == 1
s = s.replace(old, new)

insert = '''
## R1 限制／選開／審核欄位（2027-01-01 加，選填）

- 單元 `uid`（M2）：`levels.rows[]`／`features.items[]`／`skills.items[]`／`items.items[]`／`attachments.items[]` 每個單元有 `uid`（`{resource_id}#{f|k|i|a|l}{4位序號}`）。由 `build/assign_unit_uids.py` 指派（可重跑；已有 uid 不動）。不要重用已刪除的號；新單元給新號。
- 個別等級購買前提：`levels.rows[].prerequisite`（原文該級「前提」；有才填，沒有 → 不填或 null）。
- 個人等級備註：`levels.rows[].note`（原文該級的註記，有才填）。
- 文件級選開規則：`selectionRules`（string[]；原文「選開」段落；來自 prose 標題含「選開」或含「選開」的段落；20 檔）。資源頁頁首、等級卡、搜尋卡 `flags` 會標「選開」。
- 文件級審核說明：`reviewStatus`（例 `待確認`；原文有未經審核／建議不開放等）＋`reviewNote`（原文文字；1 檔：荒古聖體）。頁首與等級卡會標「待確認」。
- 自訂層：`levels.rows[].level` 含「自訂」（`自訂層`／`自訂`）時，樣張頁／搜尋卡標「自訂層」；不另加資料欄位。
- 搜尋卡 `flags`（string[]）：`選開`／`待確認`／`自訂層`（依文件與等級列）；等級卡 `prerequisite` = 該列 prerequisite，否則文件 prerequisite。
- 本級複製：樣張頁內嵌 `<script type="application/json" id="copy-data">` → `{ "lv-{sec}-{j}": "<複製文字>" }`；含名稱、級別、實際價格（effectivePrice；預設價加「（預設價）」）、共通前提、購買前提、屬性／能量池／技能樹、特殊、特性文、等級描述、選開規則、審核狀態。
- 選級預覽：`level_preview` 文件內嵌 `<script type="application/json" id="preview-data">` → `{ "<級>": {"html": "...", "copy": "..."} }`（HTML 含 `<del>` 編輯刪線；`copy` 為可獨立閱讀的有效內容：名稱、前提、選開、審核、截至該級的等級資訊、有效特性（舊版去除被取代句段＋現行版））。由 Python 端預先計算，JS 只顯示／複製。
- 段落 id：不再是 `sec-{hash}`（不穩定）；只用注入的 `s{i}`（段序）。

## 重建入口（M1）

- `python build/rebuild_all.py`：驗證 JSON → 重渲染 1,158 份樣張 → 索引（items.json／page_map.json）→ 物品總覽 → 樣張首頁 → 舊 reader 站（md-v2→reader，**不刪 samples**）。
- `python build/rebuild_all.py --no-old`：只做資料層產物（樣張／索引／總覽），不重建 md-v2 舊頁。
- 舊站生成器 `build/make_reader_site.py`：script.js／style.css 來自 `web/reader_script.js`、`web/reader_style.css`（非從 Resource 拼舊版）；保留 `reader/samples/`、`reader/v6-preview/`。
- 重建是確定性的（同一輸入 → 同樣位元組；已移除 hash 隨機的 `sec-` id）。

'''
anchor = '## 原則'
assert s.count(anchor) == 1
s = s.replace(anchor, insert + anchor)
io.open(p, 'w', encoding='utf-8').write(s)
print('SCHEMA updated')

# ID-POLICY.md
pol = '''# 資源與能力 ID 政策（2027-01-01）

## 1. 資源 ID（`id`）
- 格式：`{類型前綴}_{名稱}`（如 `title_太陽階梯`、`bloodline_荒古聖體`），同 `data/<dir>/<id>.json`（`/` 為子資源路徑）。
- **資源 id 一經發佈不改**。改名以新增資源＋在 `data/index/id_migration_*.json` 記錄 `舊 id → 新 id`；不要重用舊 id。

## 2. 單元穩定 ID（`uid`）
- 範圍：`levels.rows[]`（l）、`features.items[]`（f）、`skills.items[]`（k）、`items.items[]`（i）、`attachments.items[]`（a）。
- 格式：`{resource_id}#{l|f|k|i|a}{四位序號}`，例 `title_太陽階梯#f0007`。序號在該資源該類中遞增、**永不重用**。
- `uid` 存在 JSON 單元上，故**插入、搬移、排序、改名、改 level、改 price 都不變**。
- 新增單元：`python build/assign_unit_uids.py` 會給沒有 uid 的單元補新號（已有 uid 不動）；也可手動指定不重複的新號。
- 刪除單元：不要從其他單元借號；`data/index/uid_migration_*.json` 不需記錄刪除，但 `data/index/items.json` 不再有該卡（可用舊快取比對找消失者）。
- 卡片 uid：單元卡＝該單元 uid；資源卡 `{rid}#resource`；專長卡 `{rid}#specialty`；子資源卡 `{cid}#child`。
- 舊 anchor-based uid（`rid#anchor` / `rid#id`）→ 新 uid：`data/index/uid_migration_2027-01-01.json`（18,470 筆）。

## 3. 頁內錨點（`anchor`）＝位置深連結
- `f-{sec}-{j}`、`k-…`、`item-…`、`a-…`、`lv-…`、`s{sec}`：**位置性**，插入/搬移後可能改變。只用來連到頁面位置，不用機器身分。
- 外部引用（角卡、AI 快取、patch 對照）用 `uid`；頁面連結用 `resource_id + '#' + anchor`。

## 4. 索引與對照
- `data/index/items.json`：卡的 `id`（人可讀 slug，含 name/level，可能隨改名/補 level 而變）、`uid`（穩定）、`anchor`（位置）、`flags`、`prerequisite`。
- `data/index/feature_id_map_2026-12-31.json`：37 張特性卡 `id` 舊→新（uid 亦更新為新制）。
- `data/index/uid_migration_2027-01-01.json`：uid 舊→新。
- `data/index/page_map.json`：舊頁路徑 → `resource_id`。
'''
io.open('data/ID-POLICY.md', 'w', encoding='utf-8').write(pol)
print('ID-POLICY written')
