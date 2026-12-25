# _SKILLFIX_S2 報告：5 個稱號技能內文補回

日期：2026-12-26
範圍：`data/title/title_武僧路線.json`、`title_戰場廚師.json`、`title_京都神鳴流.json`、`title_心靈塑師.json`、`title_次元支配者.json`（uhtrpg-resource/1）

## 方法

- 以 JSON 的 `source` 為準，`sys.path.insert(0,'build'); import rule_digest as R; R.parse_blocks(source)` 取得去標籤全文段落；另以 `md-v2/<source>.md` 對照。
- 依 JSON 的 skill 名稱（忽略空白、容許全／半角斜線與「・」）在段落中定位；內文收至下一個 skill 名稱或下一個等級／技能樹標題（如 `D 級…`、`C級心靈法術：`、`B 級《戰場的盛宴》技能樹`、`武術宗師技能樹`）。
- 欄位對應：`動作`→`action`、`能耗`／`消耗`→`cost`、`射程`→`range`、`範圍`→`area`、`目標`→`target`、`持續`→`duration`、`描述`→`text`、`效果`→`effect`；`增幅` 收入 `effect` 並保留「增幅：」；`前提`／`先決`／`專業`／`威力值`／`成分`／`原材料`／`體積`／`烹飪時間` 等收入 `note`（`欄位：值`，以「；」分隔）。多段 `效果`、續文以 `\n\n` 連接。
- `價格` 列不覆寫既有 `price`；`name`／`level`／`price`／`ref`／`branch` 一律不動；`心靈塑師` 的 `produces` 保留。
- 只改上述 5 個 JSON；未執行 `build_item_index.py` / `make_samples_index.py` / `make_reader_site.py`。

## 每檔統計

| 檔案 | skills | 原本 text/effect 皆 null | 補後 text 有值 | 補後 effect 有值 | 至少一項有值 | 仍缺 |
|---|---:|---:|---:|---:|---:|---:|
| title_武僧路線.json | 14 | 14 | 12 | 14 | 14 | 0 |
| title_戰場廚師.json | 13 | 13 | 0 | 13 | 13 | 0 |
| title_京都神鳴流.json | 12 | 12 | 12 | 6 | 12 | 0 |
| title_心靈塑師.json | 12 | 12 | 12 | 11 | 12 | 0 |
| title_次元支配者.json | 12 | 12 | 7 | 12 | 12 | 0 |
| **合計** | **63** | **63** | **43** | **56** | **63** | **0** |

## 各檔補的欄位

### 武僧路線（14 項）

- 補：`action` 14、`cost` 12、`range` 11、`area` 11、`target` 13、`duration` 13、`text` 12、`effect` 14、`note`（前提）11。
- `能耗`→`cost`、`效果`→`effect`、`描述`→`text`、`前提`→`note`。
- 無 `描述` 的 2 項：氣感、蓄氣（原文只有 `效果`，故 `text=null`）；無 `能耗` 的 2 項：六合拳、爆氣（`cost=null`）；蓄氣原文無 `射程`／`範圍`（`range`／`area=null`）。其餘欄位依原文缺省為 null，未自行補造。

### 戰場廚師（13 項）

- 補：`action`（食用動作）13、`effect`（食用效果）13、`note` 13。
- `note` 改為只收 `原材料：…；體積：…；烹飪時間：…`；原本混在 `note` 的「食用動作」「食用效果」拆到 `action`／`effect`，內容一字未改。
- 原文沒有 `text`、`cost`、`range`、`area`、`target`、`duration`，皆維持 null。

### 京都神鳴流（12 項）

- 補：`text` 12、`effect` 6、`note`（先決）5。
- 原文為無欄位標籤的敘述體：技能開頭至第一個特殊段落前的正文→`text`；`增幅：…`、`――二之太刀：…`、`進化：…`→`effect`，**依原文順序**保留（D 級四招為「增幅 → 二之太刀」，未搬動順序）；`先決：…`→`note`。
- 原文無 `動作`／`能耗`／`射程` 等欄位標籤，故 action/cost/range/area/target/duration 維持 null，未從敘述推測填入。
- 純文字的 斬鐵閃、百花繚亂 等原文僅有正文／機制敘述（無增幅段落），`effect=null`；其全文均在 `text`。

### 心靈塑師（12 項）

- 補：`action` 12、`cost`（能耗）12、`range` 12、`area` 12、`target` 12、`duration` 12、`text`（描述）12、`effect`（效果）11、`note` 12。
- `專業`／`威力值`／`成分`→`note`（如 `專業：幻象；威力值：2；成分：姿勢`）。
- 多段 `效果：` 依原順序以 `\n\n` 合併（如 傑斯的幻象）；無標籤的 `近戰攻擊模式：…` 等續文留在 `effect`。
- 薄紗幻象原文只有 `描述`（無 `效果` 欄），`effect=null`、全文在 `text`。
- `produces` 欄位原樣保留。

### 次元支配者（12 項）

- 補：`action` 12、`cost` 8、`range` 8、`area` 8、`target` 8、`duration` 8、`text` 7、`effect` 12。
- 多段 `增幅：…`（相位變換、次元錨、惡意轉移、次元凍結）依原文順序接到 `effect` 末尾，以 `\n\n` 分隔；`text` 無誤收。
- 無 `描述` 的 5 項：攜帶、遠距、反射、虛空躍、次元凍結（僅 `效果`，`text=null`）；原文無 `能耗` 的 4 項（攜帶、遠距、反射、虛空躍）`cost=null`。原文無 `note` 類欄位，`note` 全為 null。

## 驗證

- `python build/check_resource_json.py <5 檔>`：5/5 PASS（levels/features/skills 數不變）。
- `python build/render_resource.py <5 檔>`：5/5 成功，已更新 `reader/samples/title_<名>.html`。
- 自檢（`work/rules-research/_skillfix_s2/verify.py`）：
  - 原本 `text`/`effect` 皆 null 的 63 項，補後至少一項非空：63/63；仍缺 0。
  - 逐段比對原文本體：原文段落（去欄位標籤後）在 JSON 欄位中全部找得到，`lost=0`。
  - `name`/`level`/`price`/`ref`/`branch` 與 HEAD 相同；非 skills 區塊（levels/features）未變。
  - 內文未含「§7」「待裁定」「原文疑誤」等非玩家向字樣（bad=0）。
- 自檢輸出：`work/rules-research/_skillfix_s2/verify.txt`；extraction 腳本：`extract.py`、分段 dump：`blocks.txt`。

## 仍找不到的 skill

無。5 檔共 63 項技能全部定位成功，沒有缺漏、沒有需要猜測補寫的內文。
