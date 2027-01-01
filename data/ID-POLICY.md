# 資源與能力 ID 政策（2027-01-01）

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
