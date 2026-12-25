# SKILLFIX S3 報告（技能內文補回）

日期：2026-12-26
範圍：5 個稱號，共 41 項技能
來源：各稱號 `source` 指向的 `Resource/資源/稱號/.../index.html`，以 `build/rule_digest.py::parse_blocks` 取段（`[pN]` 段號即 JSON `ref` 段號）。
不改原文、不改錯字、不刪內容；`name`／`level`／`price`／`ref`／`branch`（及既有 `prerequisite`、`produces` 等）全部原樣保留，其餘頂層欄位、其他 JSON、其他頁面均未動。

## 結果總覽

| 檔案 | 技能數 | text 補齊 | effect 補齊 | text+effect 都有 | 至少一項非空 | 缺漏 |
|---|---:|---:|---:|---:|---:|---:|
| `data/title/title_哈迪倫暗殺術.json` | 10 | 3 (3/10) | 10 (10/10) | 3 | 10/10 | 0 |
| `data/title/title_二天一流.json` | 9 | 9 (9/9) | 9 (9/9) | 9 | 9/9 | 0 |
| `data/title/title_老惡棍.json` | 8 | 8 (8/8) | 8 (8/8) | 8 | 8/8 | 0 |
| `data/title/title_華山劍派.json` | 7 | 7 (7/7) | 7 (7/7) | 7 | 7/7 | 0 |
| `data/title/title_預言之子.json` | 7 | 3 (3/7) | 7 (7/7) | 3 | 7/7 | 0 |
| **合計** | **41** | **30** | **41** | **30** | **41/41** | **0** |

> `text` 未填的 11 項（哈迪倫 7、預言之子 4）**原文確實沒有「描述」欄／獨立描述段**，只有效果內文，依規則保持 `null`，並非漏抽。全部 41 項原本 `text`、`effect` 皆為 `null`。

## 每檔補了哪些欄位（相對原檔新增非空值）

| 檔案 | 補齊欄位（項數） |
|---|---|
| 哈迪倫暗殺術 | action 10、cost 10、range 10、area 10、target 10、duration 9、text 3、effect 10、note 8 |
| 二天一流 | text 9、effect 9、note 1 |
| 老惡棍 | action 8、cost 5、range 5、area 5、target 5、duration 5、text 8、effect 8 |
| 華山劍派 | text 7、effect 7（action／cost／range／area／target／duration 原檔已有，解析結果一致，未改） |
| 預言之子 | text 3、effect 7、note 1 |

### 哈迪倫暗殺術（10 項，全部補回）

- 10 項：月光鋸、威武軍刀、眼之斬、X 口徑炮、V 字金鋸、漩渦發射器、頸部錯位、旋轉火花、黑登謝幕、重力風暴。
- `text`（描述）3 項：月光鋸、眼之斬、漩渦發射器；其餘 7 項原文無描述欄。
- `note` 8 項：
  - 月光鋸：特殊（反射動作施展的說明，p24）。
  - 威武軍刀／眼之斬／V 字金鋸／頸部錯位／旋轉火花／黑登謝幕／重力風暴：前提。
  - 頸部錯位：前提＋兩個升級（風暴製造者 p83–p84、終結者 p85–p86）。**升級段 p83–p86 位於本技能與「旋轉火花」之間，但原 `ref` 只到 p82；依「收到下一個技能前」原則仍納入 `note`，`ref` 未改。**
- 眼之斬原文無「持續」欄，`duration` 保持 `null`。

### 二天一流（9 項，全部補回）

- 9 項：鉗斬、犀回、四戒、逆輪、雙重扇形斬、先先之先、先之先、後之先、星爆氣流斬（其中四戒／逆輪／雙重扇形斬同在 p11，以名稱切分）。
- 原文無「動作：」「能耗：」等欄位標籤，為無標籤散文；以語意切分：**劍理／架勢描述 → `text`，規則內文 → `effect`**，`action`／`cost`／`range`／`area`／`target`／`duration` 保持 `null`（動作敘述仍完整留在 effect，如「標準動作使用」）。
- 星爆氣流斬的「需求：…」收入 `note`（p17）。

### 老惡棍（8 項，全部補回）

- 8 項：飛燕迴翔、食（xian）人（yu）魚（tu）打（ci）擊、快撩、唯快不破、削弱式攻擊、最強的自己、獨狼、雲晃旋。
- 有「動作／能耗／射程／目標／範圍／持續」的招式（快撩、唯快不破、最強的自己、獨狼、雲晃旋）一併補入對應欄位；飛燕迴翔、食人魚打擊、削弱式攻擊只有被動＋描述＋效果。
- 快撩、雲晃旋末尾的「這是一個身法。」、最強的自己與獨狼的後續無標籤段落，均接到 `effect`，未遺漏。

### 華山劍派（7 項，全部補回）

- 7 項：鐵線劍式、希夷劍法、養吾劍法、太嶽三青峯、奪命連環三仙劍、朝陽一氣劍、無雙無對，寧氏一劍。
- 既有 `action`／`cost`／`range`／`area`／`target`／`duration`／`prerequisite` 保留不變；補 `text`（描述）、`effect`（效果及後續無標籤段落）。
- 六項的「前提：…」已存在於 `items[].prerequisite`，依既有 JSON 慣例不重複寫入 `note`（故 `note` 皆 null）。

### 預言之子（7 項，全部補回）

- 7 項：避矢祝福、敏銳思維、不屈意志、敏銳感官、眷戀之翼、化身形態、技能大師。
- 原文無欄位標籤；以語意切分描述與效果：
  - 避矢祝福（p19 描述 → text、p20 → effect）、不屈意志（p24 → text、p25 → effect）。
  - 眷戀之翼（p30 於句號切分：羽翼描述 → text，意志／偏斜防禦 → effect）。
  - 敏銳思維、敏銳感官、化身形態：全段皆規則內文 → effect，`text` null。
  - 技能大師：effect p36；「前提：敏銳思維」已存在於 `prerequisite`，不重複入 note（`note` null）。

## 仍找不到的 skill

**無。** 5 檔 41 項全部在原文定位到對應內文，`text`/`effect` 每項至少一項非空；`text` 為 null 的 11 項是原文沒有描述欄，不是找不到。

## 驗證

- `python build/check_resource_json.py` 五檔：**PASS ×5（bad 0）**。
- `python build/render_resource.py` 五檔：**rendered ×5 成功**（`reader/samples/title_<名>.html` 已更新）。
- 自檢（`work/rules-research/_skillfix_s3/verify.py`）：
  - 41 項：text 非空 30、effect 非空 41、兩者皆有 30、至少一項非空 41、**缺漏 0**。
  - `name`／`level`／`price`／`ref`／`branch` 及所有非技能欄位逐項比對原檔：**全部未變**。
  - text／effect 逐行比對原文（去空白後比對）：**全部可溯源**，未新增原文沒有的文字。
- 格式：保留原檔 UTF-8、CRLF、結尾無換行。

## 產出 / 工具

- 修改：`data/title/title_哈迪倫暗殺術.json`、`title_二天一流.json`、`title_老惡棍.json`、`title_華山劍派.json`、`title_預言之子.json`；重渲染 `reader/samples/title_<同名>.html`。
- 建置腳本：`work/rules-research/_skillfix_s3/build_fix.py`（可重跑；原檔備份於 `work/rules-research/_skillfix_s3/orig/`）。
- 自檢腳本與輸出：`work/rules-research/_skillfix_s3/verify.py`、`verify.txt`、`stats.txt`、`newcounts.txt`。
- 未執行 `build_item_index.py`、`make_samples_index.py`、`make_reader_site.py`。
