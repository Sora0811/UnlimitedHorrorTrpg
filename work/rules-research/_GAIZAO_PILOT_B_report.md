# GAIZAO pilot B 報告｜假面騎士Amazon、假面騎士總綱

- 對象：`data/gaizao/gaizao_假面騎士Amazon.json`、`data/gaizao/gaizao_假面騎士_總綱.json`
- 原文：`資源/改造/特異本質改造/假面騎士/假面騎士Amazon`（`parse_blocks` 100 段）；`資源/改造/特異本質改造/假面騎士/總綱`（13 段）。未使用 REG。
- 範圍：只新增以上兩份 JSON、指定報告與本批建檔腳本；依指示執行 renderer，另產生兩份閱讀版 HTML。未改其他 JSON，未跑索引或站點腳本。

## 一、欄位數與建檔結果

| 檔案 | 頂層欄位 | sections | levels rows | features items | skills items | prose | summary 字數 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 假面騎士Amazon | 11 | 4 | 3 | 15 | 5 | 1 | 182 |
| 假面騎士（總綱） | 11 | 2 | 0 | 0 | 0 | 2 | 235 |

- 兩份頂層 11 欄：`schema,id,type,name,source,essence,prerequisite,oncePrice,summary,sections,notes`；`notes` 均為 `[]`。
- Amazon：等級列 D／C／B 各 9 欄（`level,label,price,pool,trees,traits,special,text,attributes`，無 `branch`）；features 15 項中 14 項 4 欄、1 項 5 欄（多 `tree`）；skills 5 項各 14 欄；prose 1 項 3 欄。
- 總綱：兩個 prose 各 3 欄；沒有 `levels`／`features`／`skills`，未造等級、價格或特性。

## 二、原文對照方式

1. 兩份 JSON 的所有玩家文字皆由 `build/rule_digest.py` 的 `parse_blocks` 取得；不使用 md-v2 的縮略或改寫文字。
2. 段落之間以 `\n\n` 串接；只在欄位邊界去除標題式前綴（如「描述：」「特性名：」「價格：」「前提：」），並依原文小標保留其他文字。原文用字、異體字（如「爲」）、錯字、標點、全半形空格照錄。
3. 原文 HTML 排版換行在少數段內出現 `CRLF`（如段 69、82、90–93 的 `Condorer Core`、`Amazons Neo之刃`）；為避免被 renderer 當成新段落，只把段內換行合併為一個空格，其他文字未改。這與原 HTML 視覺上的同一段一致。
4. `parse_blocks` 的每一段均有分派：

| 內容 | Amazon 原文段 | 落點 |
|---|---|---|
| 名稱／本質 | 1、2 | 頂層 `name`／`essence`（名稱用任務指定的目錄名） |
| 描述、選開 | 3、4 | `summary`（去「描述：」前綴；保留「選開：」） |
| 失去基因鎖全書規則 | 5 | `prose`＋D／C／B 同名 feature |
| D 級列 | 6–12 | `levels` D 列 |
| C 級列 | 23–28 | `levels` C 列 |
| B 級列 | 34–39 | `levels` B 列 |
| D 特性 | 13–22 | `features` D（另含 `開放專屬道具`） |
| C 特性 | 29–33 | `features` C |
| B 特性 | 40–43 | `features` B |
| 專屬道具清單 | 44–100 | skills 標題與 5 個標價道具；44 是清單標題 |

- 段 11／27／38 的「特性：…」行已結構化為 `traits`，未另塞原文行；段 11 的「Amazons」與其後空白、段 11／27 的「特性：」後空白僅屬欄位排版，特性名本身為 `Amazons`。
- 總綱：summary＝段 1＋3–5（段 1 的「假面騎士」前言、段 3 去「總描述：」、段 4–5）；`prose/變身`＝段 6–12（去「變身：」）；`prose/額外特性`＝段 13（去「額外特性：」）。段 2 的本質由頂層承載。

## 三、假面騎士Amazon：取捨與結構

### 1. 名稱／summary／prose

- 原文頁面標題、目錄與任務指定名為「假面騎士Amazon」；原文段 1 的正文寫「假面騎士 Amazons」（有空格）。依任務指定的目錄名採用 `name: 假面騎士Amazon`，未把段 1 的異體寫法偷改為其他文字。
- `summary` 為段 3–4：段 3 去「描述：」，段 4 保留「選開：」。未加入任何規則或註解。
- 段 5 同時是原文的「失去基因鎖」全書規則段，也是 D／C／B 特性行所指向的負特性說明。因任務要求 D 級 trait 有同名同級 feature，將段 5 同時放入：`prose/失去基因鎖` 與 D／C／B 三個同名 feature。三份 feature 文字相同，皆逐字取段 5；不是新增三套規則，而是把原文的一條說明掛回三級 trait。原文只有這一個說明段。

### 2. levels

| 級 | label | price | pool | trees | traits 數 | special | attributes |
|---|---|---|---|---:|---|---|---:|
| D | D級 | D+1000 | null（原文能量池：無） | `開啓 假面騎士 Amazons專屬道具` | 5 | 原文 D 級特殊句（無句末標點，照原文） | 力量+2，耐力+2 |
| C | C級 | C+2000 | null（原文技能樹：無，未另列能量池） | [] | 4 | 原文 C 級特殊句（有句號） | 力量+3，耐力+3 |
| B | B級 | B+4000 | null（原文技能樹：無，未另列能量池） | [] | 5 | 原文 B 級特殊句（有句號） | 力量+4，耐力+4 |

- 未造 A／S 等原文沒有的等級。`pool` 原文「無」依任務規格轉為 `null`；C／B 原文只有「技能樹：無」，trees 為空陣列。
- traits 的名稱與 rank 依原文特性行；B 級原文特性行列序為「野性直覺、野性堅韌」，body 的詳細順序為「野性堅韌、野性直覺」，本 JSON 的 `traits` 保留特性行順序，`features` 保留原文詳細段順序。兩者同名同級且 rank 相符。

### 3. features

- 14 個核心 trait 全部有同名同級 feature，rank 與 traits 相同；核心 orphan 0。
- D 另有 1 個 `開放專屬道具` feature（原文段 22，rank 無，`tree: 假面騎士 Amazons專屬道具`）。它不在原文特性行中，故不寫入 traits；它是原文 `### 開放專屬道具` 的樹規則／購買權限，以 `tree` 欄作為技能樹特性呈現，不計入核心 trait↔feature orphan。
- D／C／B 的 `Amazons`、`加值轉化`、`失去基因鎖` feature 各自按原文掛回；B 的 `Amazons` 原文無特性標記，rank 為 `無`。
- 原文特性全文均保留（包含「食人的怪物」三句、傳承的覺悟三段等），未用摘要替代。

### 4. skills（專屬道具）

- 只有同時具備「前提：Amazons 改造」與「價格：…」的 5 件標價條目列為 skills；清單標題「開放專屬道具」為 skills section 標題。`branch` 用技能樹本體名「假面騎士 Amazons專屬道具」，D 級 `trees` 欄保留原文的「開啓 假面騎士 Amazons專屬道具」。
- 各道具的「本質、分類、體積、描述」放 `text`；道具後的能力段（如馴養的怪物、軍用怪物、加速者握柄、強化變身、蛋白質吸收）放 `effect`，保留原文能力名與全文。非標價子項（如 Amazons盔甲、戰鬥者握柄、成長盔甲、Amazons Neo之刃等）沒有獨立價格，未另造 skills 或 features，均收在對應驅動器的 `effect` 中。
- `level`：原文道具未另列等級；`D+500`、`D+2000`、`C+2000` 依價格前綴取 D／D／C；價格只寫「500」「200」的 `Amazons記錄器`、`高濃縮蛋白質藥劑` 無法判定等級，依「不確定→null」保留 `null`。`price` 仍照原文（未補成 D+500 等）。

| 道具 | 原文段 | price | level | prerequisite |
|---|---|---|---:|---|
| Amazons記錄器 | 45–53 | 500 | null | Amazons 改造 |
| 新Amazons記錄器 | 54–61 | D+500 | D | Amazons 改造 |
| A mazons驅動器 | 62–75 | D+2000 | D | Amazons 改造 |
| 新Amazons驅動器 | 76–93 | C+2000 | C | Amazons 改造 |
| 高濃縮蛋白質藥劑 | 94–100 | 200 | null | Amazons 改造 |

- `高濃縮蛋白質藥劑` 原文沒有「描述：」段，故 `text` 只有本質／分類／體積，沒有替它補描述；效果全在 `effect`。
- 原文段 62 的「A mazons驅動器」中間空格照原文；`A mazons` 與其他 `Amazons` 的拼寫差異未統一。段 69 等內部換行僅作空白合併。

## 四、假面騎士（總綱）：取捨與說明

- 這頁是系列規則頁，不是可兌換的等級改造：沒有等級、等級價、一次性價、特性行或技能樹；`oncePrice` 為 `null`，不造 `levels`／`features`／`skills`。
- 名稱：原文 HTML `<title>` 與目錄段為「總綱」，正文首段為「假面騎士」，md-v2 的 H1 為「總綱」。採任務允許的複合名 `假面騎士（總綱）`，避免與個別改造同名；`id` 仍為 `gaizao_假面騎士_總綱`，`source` 指向 `.../假面騎士/總綱`。
- `summary` 取原文段 1（「假面騎士」前言）＋段 3–5；段 3 去「總描述：」前綴，段 4–5 原文照錄；段 2 的本質由 `essence` 承載。沒有把「變身」或「額外特性」規則塞進 summary。
- 兩個 prose：`變身`（段 6–12，去「變身：」）、`額外特性`（段 13，去「額外特性：」）；各段全文照錄。沒有把一般規則拆成自造特性。

## 五、md-v2 與原文差異

### Amazon

- 以 100 個原始 blocks 逐段核對，md-v2 能對到所有可辨識的原文段落，未見整段截斷；但它不是原文結構的完整等價物：
  - 原文的 D／C／B 三級 body 都有 `失去基因鎖` 特性行所指涉的重複說明需求；md-v2 只在頁首以 `## 失去基因鎖` 放一次，C／B 只剩 traits 行，沒有各自 feature 段。本 JSON 依三級 traits 與同一段原文補回同名同級 feature（文字未改）。
  - 原文 D 的 `開放專屬道具` 是 D 級 body 段；md-v2 也保留在 D 的 `### 開放專屬道具`。
  - 原文是大量 `<P>` 平列，md-v2 自行加上 `##`／`###`／`####`／`#####` 標題；道具清單中的 `新Amazons記錄器`、`新Amazons驅動器`、`高濃縮蛋白質藥劑` 等被放進不同層級（例如記錄器置於「馴養的怪物」之下），與原文平列關係不同；文字段落本身仍在。
  - md-v2 的 H1 是「假面騎士Amazon」，正文首行是「假面騎士 Amazons」；本 JSON 名稱用目錄名，不影響正文。
  - 段 93 的 `假面騎士Amazons NeoAmazon Neo之爪：…` 在 md-v2 中併入 `Amazons Neo之針` 區塊而非獨立標題；原文 block 本身標題就是這樣，JSON 保留原文文字，未自行正名。

### 總綱

- 13 段文字在 md-v2 全部可對到，未見截斷；差異主要是把原文的「變身：」「額外特性：」升為 `##` 標題，以及把正文首行「假面騎士」與 `<title>`「總綱」分開。JSON 以原 blocks 重建，不依 md-v2 的檔名或標題層級造規則。

## 六、原文疑點／取捨記錄

1. `成長盔甲` 原文連續兩次寫「當改造等級在C級時」分別給【魔法】與【幽冥】；依原文照錄，未推測第二句應為 B 級或其他等級。
2. `假面騎士Amazons NeoAmazon Neo之爪：` 是原文段落中的合併／錯名，與上一段的「Amazons Neo之爪」不一致；照原文保留，未改字。
3. `對多爲友好`（疑似「最多」）、`完美控制直接體內`、`使用該變生器` 等原文用字照錄，未校對。
4. `Amazons記錄器` 的價格「500」、`高濃縮蛋白質藥劑` 的價格「200」沒有字母階級；未自行補成 D 價或 B 價，skill 的 `level` 設 `null`。
5. D 級列明載開啟「假面騎士 Amazons專屬道具」技能樹，但實際道具清單位於 B 級段之後；原文未逐件明載等級。JSON 不把清單硬歸為 B 級，依各價格前綴能判者填 D／C，其餘 `null`。
6. 技能樹列保留原文「開啓 假面騎士 Amazons專屬道具」；feature/skill 的 `tree`／`branch` 以樹本體名「假面騎士 Amazons專屬道具」分組，這是結構欄位的正規化，不是玩家規則文字。
7. `失去基因鎖` 的 feature 重複於 D／C／B、prose 亦收一次；這是唯一一段原文的全書規則兼負特性說明，無另造差異文字。
8. 所有 `ref` 省略（任務允許），因此玩家 JSON 不含頁碼字樣。原文所有段落仍可回溯到 `source` 與本報告的段號對照。

## 七、驗證紀錄

- `python build/check_resource_json.py data/gaizao/gaizao_假面騎士Amazon.json`：PASS。
- `python build/check_resource_json.py data/gaizao/gaizao_假面騎士_總綱.json`：PASS。
- `python build/render_resource.py data/gaizao/gaizao_假面騎士Amazon.json data/gaizao/gaizao_假面騎士_總綱.json`：成功，輸出
  - `reader/samples/gaizao_假面騎士Amazon.html`（38,916 chars）
  - `reader/samples/gaizao_假面騎士_總綱.html`（23,468 chars）
- 自查：
  - Amazon 核心 traits 14 ↔ 核心 features 14，rank 全部相符，trait↔feature orphan 0；另有 1 個非 trait 的 `tree` 特性 `開放專屬道具`。
  - 總綱無 traits／features／skills，無 trait orphan 可計。
  - Amazon 100 段全數有落點（段 6／23／34／44 為等級或清單標題，段 11／27／38 為 traits 列，已結構化）。
  - 總綱 13 段全數有落點。
  - 玩家文字 regex（`§`、獨立 `pN`、`待裁定`、`原文無此欄`、`自檢`、`段號`、`節錄`、`REG`、`摘要`）命中 0。
  - 未使用 REG；未執行索引／站點腳本。
