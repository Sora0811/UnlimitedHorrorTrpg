# GZ10b 報告（11 檔：魔幻本質類改造）

## 方法
- 建檔腳本：`work/rules-research/_GAIZAO_GZ10b_build.py`。原文一律 `R.parse_blocks('資源/改造/魔幻本質類改造/<name>')` 逐 block 取字；md-v2 只用來互證。
- 段內 CRLF 合併為單一空格（同 pilot B）；欄位只去前綴（`本質：`、`價格：`、`前提：`、`屬性：`、`能量池：`、`技能樹：`、`特性：`、`特殊：`、`描述：`、特性名`：`），其餘不改字。
- build script 內建 audit：trait↔feature 同名同級同 rank（雙向）、玩家文字 regex、玩家段落原文子串、block 覆蓋（Doc.c 取用即記 used，未用即列）。

## 逐檔統計

| 檔 | blocks | levels | features | attachments | prose | summary 字數 | 未覆蓋 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 瓦爾哈拉轉生 | 15 | 1 | 2 | 0 | 0 | 230 | 0 |
| 妄想症候羣 | 28 | 1 | 3 | 1 | 0 | 214 | 0 |
| 自然賜福 | 52 | 1 | 3 | 0 | 0 | 138 | 0 |
| 英靈契約 | 66 | 1 | 5 | 0 | 0 | 200 | 0 |
| 食恐靈魂 | 11 | 1 | 1 | 0 | 0 | 0 | 0 |
| 冥界の龍 | 14 | 1 | 5 | 0 | 0 | 58 | 0 |
| 神羅戰士 | 37 | 3 | 11 | 0 | 0 | 288 | 0 |
| 納垢改造 | 53 | 5 | 19 | 0 | 0 | 0 | 0 |
| 惡魔人 | 21 | 1 | 4 | 0 | 1 | 66 | 0 |
| 惡魔附身者 | 19 | 1 | 4 | 0 | 0 | 86 | 0 |
| 渾天寶鑑 | 138 | 9 | 24 | 0 | 2 | 342 | 0 |
| **合計** | **454** | **25** | **81** | **1** | **3** | — | **0** |

- 無等級 total 的 skills 皆為 0（11 檔原文皆無技能樹/專屬道具，技能樹：無 → `trees: []`）。

## md-v2 互證
- 11 檔原文內容在 md-v2 皆找得到（去欄位前綴後），**無截短、無漏段、無異文**。
- 差異只屬結構：md-v2 把特性名/子特性行變成標題、去冒號。
  - 英靈契約：md-v2 另拆 `不可復活/契約/寶具/技能，招式/職階` 與十個 class 標題；原文 class 行（block 27/30/33/39/43/47/51/56/60/63，`saber：`…`ruler：`）在我們是 職階 feature 內文。
  - 冥界の龍：block 9「在變身後，你可以獲得以下特性：」md-v2 作 `##` 標題（去冒號）；我們併入 龍化 text。
  - 神羅戰士：md-v2 另拆 `地上最強生物/片翼天使/赤紅的地獄犬` 等 `###`；原文全在 分支選擇 text。
  - 自然賜福：md-v2 只列 3 個 `##`；六項子賜福留在 元素賜福 內文。

## 取捨／疑點
1. **妄想症候羣**：原文本質寫「特異本質」（雖歸於魔幻目錄）照錄；屬性行原文作「屬性；」（分號）→ attributes「感知 +3 智力+3」。`Di-Sword` 武器規格（block 19–28，本質/分類/前提/描述/武器基本屬性/武器特殊屬性/幻象武器/神祕之劍/不穩定幻象/舉例）建 attachments 1 條（name Di-Sword、relation「武器」）；feature Di-Sword 只放召喚能力段（block 17）。
2. **自然賜福**：`元素賜福`（block 12–52）全文含 地/水/火/風/光/暗 六子賜福；因特性行只列「元素賜福」，子賜福不另建 feature（避免 orphan）。能量池「魔力」；屬性「無」照錄。
3. **英靈契約**：原文特性行「屬性自由分配」重複列兩次 → traits 去重一次（5 項）。「屬性自由分配」無獨立詳述段 → feature text 用該級屬性行。「職階」無獨立導言 → feature text = block 27–66（saber…ruler 全文含其子特性段）；契約/寶具保留原文分段（含「技能，招式：」「法術：」「物品：」子標題）。
4. **神羅戰士**：原文無等級標題，按價格分 C/B/A 三等（無 D 級）。C 列 label 用原文首段「Jenova 神羅戰士 改造」，B/A 列 label 同為原文「神羅精銳戰士」（level 不同、key 唯一）。各級「屬性自由分配」feature text 取該級屬性行；僅 C 級有「能量池：無」→ 全部 pool null（不自行沿用）；B/A 無能量池行。
5. **納垢改造**：D「信仰導向（負特性）」、S「單屬性極限突破」原文無獨立詳述段 → feature text 用特性名本身（原文子串）；「提升-X」trait 保留原名，feature 文字去原文「X：」前綴；B 級無描述段 → text null。D 有「能量池：無」，C/B/A/S 無 → 全部 pool null。
6. **冥界の龍**：block 9「在變身後，你可以獲得以下特性：」併入 龍化 text；block 14「腐蝕毒素的基礎效果無法自然恢復…」依語意併入 龍鱗解藥 text。原文無能量池行 → pool null。
7. **惡魔人**：block 5（價格前）「特殊：任何通過複製…承受『飢渴』特性」屬全書規則 → prose「特殊」；block 11（特性後）特殊 → row.special。top prerequisite =「接受此改造前，必須爲人類。」。
8. **惡魔附身者**：原文無屬性/能量池行（特殊句稱無屬性、技能樹）→ attributes 省略、pool null、trees []。
9. **渾天寶鑑**：level key 第一層…第九層，label 用原文 heading（第九層：天晶・血蒼穹）；價 D/D/C/C/B/B/A/A/S。energy pool「罡氣」只第一層原文有（其餘層無，不沿用）；屬性「無」照錄。summary = block 3–16（描述＋九層象徵列表）。prose「特殊」= block 18–19；prose「能量池」= block 20–28。第七層 block 113–116（「滔天勢」與「浪卷勢」共同範圍模式）併入 滔天勢 text；第八層 block 122 描述原文無「描述：」前綴照錄。`血蒼穹修煉/血蒼穹（第九層）` 依原文 trait 名。
10. **食恐靈魂**：原文無描述段 → summary `""`、row.text null。**瓦爾哈拉轉生**：summary 收 block 8–11（描述＋引文＋末段）。**冥界の龍** summary 只 block 7（描述）；其餘照原文。
11. 通則：原文屬性值「無」照錄 attributes；能量池「無」→ pool null；技能樹「無」→ trees []；特殊句全文去前綴；原文「屬性/特性/分數」重複或錯字/空格/半形標點一律保留（只報告，不改字）。

## Validation
- `python work/rules-research/_GAIZAO_GZ10b_build.py`：ALL OK（11 檔 built、未覆蓋 0）。
- `python build/check_resource_json.py data/gaizao/gaizao_<id>.json`：**PASS 11/11**（bad 0）。
- `python build/render_resource.py data/gaizao/gaizao_<id>.json`：**rendered 11/11** → `reader/samples/gaizao_<id>.html`。
- 讀回 JSON 獨立 audit：traits **81 / features 81**、orphan 0（雙向）、rank mismatch 0；玩家 regex **0**；玩家段落原文子串 **353/353**；block 覆蓋 **454/454**、未覆蓋 0；無 `ref`、notes 皆 []。
