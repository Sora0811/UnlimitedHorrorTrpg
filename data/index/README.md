# item 級搜尋卡索引（data/index/items.json）

由 `build/build_item_index.py` 從 `data/title/*.json`＋`data/child/*.json` 產生（2026-12-21 起）。
用途：搜尋結果卡片（名稱命中／效果命中）、來源、價格、前提、取得方式。**瘦身版**：只放分析與判斷用的欄位；動作／消耗／射程／完整效果全文留在 JSON 詳情。

## 欄位

| 欄位 | 說明 |
|---|---|
| `id` | 穩定 ID：`{resource_id}/feature/{level}/{name}` 或 `.../skill/{level}/{name}`；子資源為 `{母id}/{子名}` |
| `name` | 名稱 |
| `kind` | `特性`／`技能`／`子資源`（未來：法術／物品／附屬…） |
| `resource_id` | 所屬資源（母資源或子資源的 id） |
| `parent_id` | 母資源 id（子資源的項目指回母資源） |
| `level` | D/C/B/A/AA/S 或原文自訂級；子資源 null |
| `price` | 該級價格（特性）或技能自身價格（技能）；原文未標 null |
| `acquisition` | `direct`（隨資源特性）／`tree`（技能樹；含 `features.tree` 技能樹特性）／`upgrade`（提升-…）／`attached`（子資源・附屬） |
| `prerequisite` | 資源級前提（一句；日後可加項目級） |
| `summary` | 原文前 1–2 句（≤~110 字，供結果卡；非改寫） |
| `ref` | 段號（可選） |

## 目前覆蓋（首批，2026-12-21）

6 個主資源＋26 子資源 → **340 張卡**：特性 94／技能 219／附屬 1／子資源 26。

| 資源 | 卡數 | 構成 |
|---|---:|---|
| title_死靈法師 | 61 | 17 特性＋44 技能（+22 子資源卡、風月 8 技能另計） |
| title_死靈法師/風月 | 9 | 8 技能＋子資源卡；其餘 21 子資源各 1 張 |
| title_唐門 | 20 | 8 特性＋11 技能＋1 附屬（龍鬚針） |
| title_機裝體 | 48 | 32 特性＋16 技能 |
| title_太陽階梯 | 39 | 15 特性＋24 技能 |
| title_薩滿祭司 | 81 | 14 特性＋63 技能＋4 子資源卡（圖騰、幽魂狼、土元素、火元素） |
| title_鬼滅之刃 | 61 | 8 特性＋53 技能 |

- 機裝體：6 主體特性＋**26 技能樹特性**（`features[].tree`：D 級 5、C 級 17、B 級 4）；item 索引中技能樹特性 `acquisition: tree`（例 產能、電力強化、自動維修…）。

**驗證示例**（items.json 內查 summary/name）：
- `滋養死靈` → 1 張：死靈法師技能、C、C+1000、tree
- `納米維修機器人` → 機裝體技能 D D+500；`高強度仿生陶瓷` → C C+1000；`鈦合金零件` → B 但 **D+500**（原文照錄）
- `快速醫療` → 6 張（自動維修／軀體替換／納米維修機器人／高強度仿生陶瓷…）
- `提升-二類生命` → C 與 A 兩張（身份分開）

## 重跑

```powershell
python build/build_item_index.py
```

輸出：`data/index/items.json`（JSON array）。
驗證：`python -c "import json;d=json.load(open('data/index/items.json',encoding='utf-8'));print(len(d))"`
