# AGENT C 報告：分支／選項型稱號轉換（3 檔）

日期：2026-12-26
範圍：超頻連線者（Burst Linker）、靈魂觸發者、暗器使。

## 產出

| 檔案 | levels 列數 | features | skills | options | matrix | attachments |
|---|---:|---:|---:|---:|---:|---:|
| `data/title/title_超頻連線者（Burst Linker）.json` | 4 | 12 | 62 | 9（互斥） | 1 | 1（BIC） |
| `data/title/title_靈魂觸發者.json` | 32（4 主體＋28 風格） | 28 | 52 | 7（互斥） | 1 | 28（魂力武器） |
| `data/title/title_暗器使.json` | 3 | 9 | 35 | 3（可多選） | 1 | 0 |

`超頻連線者（Burst Linker）` 沿用既有正名（含英文括號）與 REG 檔名，故輸出名為 `title_超頻連線者（Burst Linker）.json`（不是 `title_超頻連線者.json`）。

## 分支怎麼呈現

### 超頻連線者（Burst Linker）
- `options`：9 色（紅／藍／黃／紫／綠／橙／黑／白／金屬），`choose: 1`、`allowMulti: false`；`rule` 引 p6「按顏色分類，購買稱號時必須選擇其中一個顏色」及 p44「只能購買…顏色或共通的強化項目」。
- 原文九色沒有逐級追加條文；顏色只決定可購買的強化樹。因此 `options[].benefits` 以 `特色` 鍵放原文顏色表（如紅＝遠程攻擊），不假造 D／C／B／A 條文。選色後 JS 會隱藏其他顏色技能分支、保留 `共通`。
- `skills[].branch`：`共通`＋九色。`matrix`：顏色→特色→顏色強化樹（D–A）／共通強化樹（D–C）／互斥（9 選 1）。
- 主體等級 D–A，label 保留原文 `Rank.I／II／III／VI`（`Rank.VI` 為原文筆誤，照錄）。
- `特殊物品：BIC` 以 `attachments` 收入（本質／價格／分類／描述／連接全文）。

### 靈魂觸發者
- `options`：7 風格（刀鋒／戰刀／撞針／權杖／加農／大鐮／戰斧），`choose: 1`、`allowMulti: false`；`rule` 引 p7「選一個…之後不可更改…每一級都只能選擇這個風格」。
- `options[].benefits`：依 D／C／B／A 放各風格特性全文（與 `features` 相同；因 trait 名即風格名，renderer 不另做 呼吸法 式注入）。
- `levels`：每級一列主體列（價格、D 級魂力池、該級通用說明）＋七列風格列（`branch`＝風格名、`traits`＝該級風格特性、`trees`＝該風格技能樹）。共 4×8＝32 列。
- `skills[].branch`：7 風格。`matrix`：風格→D／C／B／A 魂力武器→技能樹→互斥（7 選 1）。
- 28 個魂力武器形制以 7 個 `attachments` 區段（每風格 D–A 各一武器）收入全文；`ref` 用 REG §4。武器隨稱號等級提升、非獨立購買的說明由 `matrix`／風格制度呈現，未另造價格欄位。
- 魂技 `note` 收原文「充能效果」與「OVER LOAD」全文（含原文 `?` 條列符號）；`熔岩蛋糕☆復生` 的「特殊：這個技能無法使死者復活」與 `永劫之讚美詩` 的毒素定義括號也收入 note。

### 暗器使
- `options`：3 流派（體流／技流／器流），`choose: 1`、`allowMulti: true`、`previewMulti: true`；`rule` 引 p10「首購三選一、不得變更；可重購學習其他兩派，第二次分數減半、第三次免費」。`benefits` 以 `簡介` 放原文三流派簡介（原文無逐級流派條文）。
- `skills[].branch`：3 流派。`matrix`：流派→D／C／B 技能樹→互斥／重購。
- `levels` 3 級；D 級特殊照錄「由於沒有能量池，額外獲得一個特性。」；C 級特性名依 REG 作 `提升-暗器精通`（原文標題只作「暗器精通」），`features[].name` 與 `levels[].traits` 完全一致。
- 器流物品形技能（起爆符、操具系列等）的本質／分類／體積／武器基本屬性／武器特殊屬性收入 `note`；前提收入 `prerequisite`。價格 `15`、`300點` 照原文。

## Validator／Render

```
PASS data/title/title_超頻連線者（Burst Linker）.json  levels=4 features=12 skills=62
PASS data/title/title_靈魂觸發者.json                 levels=32 features=28 skills=52
PASS data/title/title_暗器使.json                     levels=3 features=9 skills=35
```

已跑 `python build/render_resource.py` 產出：

- `reader/samples/title_超頻連線者（Burst Linker）.html`
- `reader/samples/title_靈魂觸發者.html`
- `reader/samples/title_暗器使.html`

## 照原文保留／待確認的點

- 超頻：`Rank.VI`（A 級標籤）、`1DP洞察減值`、前提 `無形之白II」`（缺前引號）均照原文；`狂野改裝-N`、`金屬之翼IV` 原文無價格與動作，欄位為 `null`。
- 超頻 `summary` 收頁首 p3–p7 全部敘述（含九色表）；暗器 `summary` 收 p4–p9（含三流派簡介）。若只需 REG §1 所指的 p3／p4 單段，可再裁短；目前不刪原文。
- 靈魂：原文特性標題前綴 `?`（如 `?刀鋒`）只用於產出，feature name 依 REG 作 `刀鋒` 等以對齊 traits；p616 單獨一個 `?` 不是技能內容，未放入（其餘技能文字照錄，含「汝暴風雨般」等原字）。
- 靈魂 C／B 級風格特性末尾的通用句「現在開始你可以對魂技進行…段填充」是頁級進度規則，未併入風格特性文字（已在總覽由等級進度表達）。
- 靈魂武器原文 `獲得新特性：信念之破信念之愈`（撞針 A）未補分隔符，照原文。
- options 的 `benefits` 在超頻／暗器使用非等級鍵（`特色`／`簡介`），原因是原文無該選項的逐級條文；靈魂則為 D／C／B／A。
- 未改其他 JSON；未跑 `build_item_index.py`／`make_samples_index.py`／`make_reader_site.py`。
