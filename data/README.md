# 資源 JSON 資料層（uhtrpg-resource/1）

「玩家看得到的規則書」與「程式抽取」分兩層：
- `data/title/<id>.json`：**機器可讀主檔**（純 JSON）
- `reader/samples/<id>.html`：由同一份 JSON 經 `build/render_resource.py` 產生的**玩家閱讀版**（單檔 HTML＋CSS，可離線開、手機可讀、可列印）

## 目前樣張（3 個大型稱號）

| id | 段數 | levels | features | skills | attachments | prose/matrix |
|---|---:|---:|---:|---:|---:|---|
| title_死靈法師 | 1427 | 4 | 17 | 44（母檔；風月 8 在子資源） | **22 子資源**（`children` 連結；全文在 `data/child/`） | prose 1 |
| title_薩滿祭司 | 1090 | 8 | 14 | 63（通用15＋元素17＋增強19＋恢復12） | **4 子資源**（圖騰、幽魂狼、土元素、火元素） | prose 1＋matrix 1（路線矩陣） |
| title_鬼滅之刃 | 655 | 4 | 8 | 53（呼吸法前綴分組） | 0 | prose 1 |
| title_唐門 | — | 4 | 8 | 11 | 1（龍鬚針） | prose 1 |
| title_機裝體 | — | 3 | 32 | 16 | 0 | prose 3 |
| title_太陽階梯 | — | 5 | 15 | 24 | 0 | — |

- HTML：`reader/samples/title_死靈法師.html`／`title_薩滿祭司.html`／`title_鬼滅之刃.html`
- JSON 已內嵌一份在 HTML 的 `<script type="application/json" id="uhtrpg-resource">`（同資料，整頁抽取用）

## 子資料來源（試行：死靈法師、薩滿祭司）

- **死靈法師**：22 個附屬／生成物（風月、死靈士兵、骷髏、殭屍、幽靈…）已從母檔分離到 `data/child/title_死靈法師__*.json`。母檔只留 `children` 清單（name/id/relation/ref）；母頁有 22 張連結卡片；子頁有「← 母資源」回連。
  - **風月**的子資源含：說明（召喚＋屬性＋能力）、風月專屬技能樹（8 技能）、風月技能學習說明。
  - **特性內嵌拆出**：`神之本源` 原本夾帶整個風月規格 → 現在只留特性本身規則（276 字），後面顯示「→ 子資料來源：風月」連結；詳述在風月子頁。`死屍製作` D/C/B/A 也加了對應召喚物（死靈士兵／骷髏／殭屍／幽靈）的連結。
  - 工具：`build/split_deathmage_children.py`、`build/split_embedded_children.py`（可重跑）。
- **薩滿祭司**：4 個附屬（圖騰、幽魂狼、土元素、火元素）已分離到 `data/child/title_薩滿祭司__*.json`；`製作圖騰` 特性只留製造規則（80 字）＋「→ 子資料來源：圖騰」連結。工具：`build/split_shaman_children.py`。
- 掃描其他「特性內嵌子資料」候選：`build/scan_embedded_children.py` → [work/rules-research/EMBEDDED-CHILDREN-CANDIDATES.md](../work/rules-research/EMBEDDED-CHILDREN-CANDIDATES.md)。

## 結構（`data/SCHEMA.md` 為完整規格）

```json
{
  "schema": "uhtrpg-resource/1",
  "id": "title_鬼滅之刃",
  "type": "稱號",
  "name": "鬼滅之刃",
  "source": "資源/稱號/戰士類/鬼滅之刃",
  "essence": "魔幻本質",
  "prerequisite": "需求白刃技能3以上，耐力6以上",
  "oncePrice": null,
  "summary": "…總描述…",
  "sections": [ { "kind": "levels", "title": "…", "rows": [ … ] }, … ]
}
```

`sections[].kind`：

| kind | 用途 | 主要欄位 |
|---|---|---|
| `levels` | 等級表（一部可多列；分支以 `branch` 標） | level / label / price / pool / trees[] / traits[{name,rank}] / special / text / branch |
| `features` | 特性詳述（原文全文） | name / level / rank / text / ref |
| `skills` | 技能（一樹一 section 或以 branch 分組） | name / level / price / branch / action / cost / range / area / target / duration / text / effect / note / ref |
| `attachments` | 附屬／生成物 | name / relation / text / ref |
| `matrix` | 矩陣（如路線→技能樹開啓） | headers[] / rows[[]] |
| `prose` | 全頁規則／說明 | title / text |

- 玩家向：不含 §7、原文疑誤、待裁定、核算、「原文無此欄」等內部資料；原文照錄，不改錯字。
- 缺此欄 → `null`；分支保留於 `branch` 或分 section。
- `ref`（段號）為可選的溯源欄；程式要回查原文可用。

## 程式抽取

```python
import json
d = json.load(open("data/title/title_鬼滅之刃.json", encoding="utf-8"))
levels  = [r for s in d["sections"] if s["kind"] == "levels" for r in s["rows"]]
skills  = [it for s in d["sections"] if s["kind"] == "skills" for it in s["items"]]
traits  = [it for s in d["sections"] if s["kind"] == "features" for it in s["items"]]
D_skills = [k for k in skills if k["level"] == "D"]
D_traits = [k["name"] for k in D_skills[0:0]]  # 範例
```

- 技能分組：`branch`（呼吸法前綴／樹名）＋`level`
- 特性查詢：由 `levels[].traits[].name` 對 `features[].name`（同名跨級用 `level` 區分）
- 等第（rank）：`無`／`雙特性`／`三特性`／`四特性`／`正負特性`／`負特性`…照原文

## 工具

| 工具 | 用法 |
|---|---|
| `build/check_resource_json.py` | `python build/check_resource_json.py data/title/*.json` → PASS／FAIL＋條數 |
| `build/render_resource.py` | `python build/render_resource.py data/title/title_*.json` → `reader/samples/<id>.html` |

## 狀態與下一步

- 已完成：3 份大型稱號樣張（JSON＋HTML）
- 未轉：其餘 165 份稱號、修真 17、瞳術 30、魔導書 21、血統 7（仍為 v7 REG 底稿 `work/experiment/v6/reg/`）
- 轉換順序建議：先看這 3 份的樣式與 JSON 結構 → 定案後批次轉（可由 REG＋原文半自動，人／代理校對）
