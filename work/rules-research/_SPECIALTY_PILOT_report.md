# 專長 pilot 報告（7 條，一頁一專長）

規範：`work/rules-research/_SPECIALTY_COMMON_BRIEF.md`。原文權威＝`build.rule_digest.parse_blocks`（`Resource/資源/專長/<rel>/index.html`）；md-v2 僅互證。
Build script：`work/rules-research/_SPECIALTY_PILOT_build.py`（可重跑；內含 check / render / regex / ref / 子串回查 / 覆蓋）。

## 決策與通則

- 等級只建原文實際標註的級；標題括弧（1~5）不作等級來源。無級標註者（超魔 穿透）不造 levels，整條放 prose「說明」。
- 價格一律不寫：`oncePrice:null`、levels rows `price:null`；沒有補任何 XP/點數換算。原文明確的價格句只存在類別共同規則（見下），未抄入任何專長。
- 玩家文字照原文（異體字、錯字、標點、全半角、空白保留）；只去欄位前綴 `前提：`、`效果：`、`特殊：`，以及分級標題。
- 無級名的 label 依原文 heading 去尾冒號（如「1 級」「1級」；對齊 md-v2 的 `### 1 級`）；有級名的 label 照原文含冒號（如「1 級：袖裏乾坤」「1級：次級強化」）。
- `essence:null`、`summary:""`、`notes:[]`、不寫 `ref`、無 `ref` 鍵。
- category/subcategory：建卡專長(null)／一般專長-互動系／一般專長-心智系／一般專長-生理系／戰鬥專長(null)／輪迴隊專長(null)／超魔專長-一階。

## 每條統計與覆蓋

### 1. specialty_特殊身份（建卡專長）
- source `資源/專長/建卡專長`；blocks p5–p20（16/16 有去處）。
- levels 4：1、2、3、5 級（原文無 4 級，未補）；title「主體等級」。
- 前提：原文「前提：無」→ `prerequisite:null`。summary ""。
- p5=name；p6=prerequisite；p7,8→1 級；p9,10→2 級；p11,12→3 級；p13,14,15→5 級；p16–p20→prose「特殊」（5 段，去「特殊：」前綴）。
- 原文將「1 級 ：」與該級第一段併在同一 `<p>`，已拆為 label＋text，文字未改。
- md-v2：標題／分級經 `##`/`###` 重排，1/2/3/5 級內容、5 條「特殊」與原文一致；無內容差異。

### 2. specialty_洞察人心（一般專長／互動系）
- source `資源/專長/互動系專長`；blocks p1–p8（8/8）。
- levels 3：1、2、3 級；title「主體等級」。
- p1=name；p2=prerequisite（需求感知 3 ，感受技能 3 級）；p3,4→1 級；p5,6→2 級；p7,8→3 級。無 prose。
- md-v2：文字一致；僅 heading 重排。

### 3. specialty_鋼鐵意志（一般專長／心智系）
- source `資源/專長/心智系專長`；blocks p16–p27（12/12）。
- levels 5：1、2、3、4、5 級。
- p16=name；p17=prerequisite（需求決心 3 ，沉着 3）；p18,19→1 級；p20,21→2 級；p22,23→3 級；p24,25→4 級；p26,27→5 級。無 prose。
- md-v2：文字一致；僅 heading 重排。

### 4. specialty_方向感（一般專長／生理系）
- source `資源/專長/生理系專長`；blocks p1–p4（4/4）。
- levels 1：1 級；p1=name；p2=prerequisite（需求感知 2）；p3,4→1 級。無 prose。
- md-v2：文字一致；僅 heading 重排。

### 5. specialty_暗器大師（戰鬥專長）
- source `資源/專長/戰鬥系專長`；blocks p2–p13（12/12）。
- levels 5：1 級：袖裏乾坤／2 級：靈巧手指／3 級：漫天花雨／4 級：一石二鳥／5 級：乾坤一擲。
- p2=name；p3=prerequisite（需求敏捷 3 ，運動技能 2 級並擁有專業“輕投擲武器”）；p4,5→1 級；p6,7→2 級；p8,9→3 級；p10,11→4 級；p12,13→5 級。無 prose。
- md-v2：文字與級名一致；僅 heading 重排。

### 6. specialty_能量池強化（輪迴隊專長）
- source `資源/專長/輪迴隊專長`；blocks p6–p14（9/9）。
- levels 3：1級：次級強化／2級：初級強化／3級：中級強化；title「主體等級」。
- p6=name；p7=prerequisite（擁有通用能量池）；p8,9→1 級；p10,11→2 級；p12,13→3 級；p14→prose「特殊」。
- 三級正文開頭「效果：」為欄位前綴，已去（文字其餘照錄）。
- md-v2 把「特殊：…」接在 3 級小節內（同一 `###` 下）；原文 p14 是獨立 `<p>`、位於 3 級之後，故 JSON 依原文順序放 levels 之後的 prose「特殊」。無文字差異。

### 7. specialty_穿透（超魔專長／一階）
- source `資源/專長/超魔專長`；blocks p6–p7（2/2）。
- 原文單條無分級 → 不造 levels；sections 只有 prose「說明」，text=p7 全文。
- p6=name（原文標題「穿透：」）；無「前提：」欄 → `prerequisite:null`；subcategory「一階」。
- md-v2：`## 一階超魔專長`／`（每個 D+500 ）`／`## 穿透`；內容一致，價格未抄。

## 類別共同規則（未複製進每條專長；屬類別說明）
- 建卡專長：p1–p4（建卡限定／不可正常購買）— 未入任何專長。
- 互動系、心智系、生理系：原檔 p1 即為本批條目（洞察人心／爆破專家／方向感），無檔首類別前言。
- 戰鬥系專長：p1（戰鬥系建卡等級不得高於特殊身份＋1）— 未入暗器大師。
- 輪迴隊專長：p1–p5（輪迴小隊特殊專長說明；含每級專長等級*6XP、6+12+…=90XP 舉例、ST 限制）— 未複製、未換算成 price。
- 超魔專長：p1–p4（超魔法術極限前言、神祕學 4 級前提／二階需 2 個一階、三階需 2 個二階、魔力能量池限制）；p5（「一階超魔專長：（每個 D+500 ）」）— 均未複製進穿透、未抄價格。

## 未覆蓋段與理由
- 本批 7 條的條目範圍內：未覆蓋 0 段（各檔覆蓋 100%；見上）。
- 條目範圍外的 blocks 均屬其他專長或類別共同規則，非本批範圍。

## md-v2 差異總結
- 7 條玩家文字（含異體／空格／標點）與 md-v2 逐句一致；md-v2 只多做 `##`/`###` 標題重排、把行內「1 級 ：內容」拆段。
- 能量池強化：md-v2 的尾段「特殊」視覺上隸屬 3 級小節；原文為獨立段（已在 JSON 以 prose 保值）。
- 超魔：md-v2 以小標表示組別與價格；JSON 以 category/subcategory 表示組別，價格未抄。
- 特殊身份：md-v2 heading「### 1 級」無冒號；JSON label「1 級」（原文行內冒號作分隔用）。

## 疑點
1. **特殊身份無 4 級**：標題「（1~5）」僅是可購範圍；原文只有 1／2／3／5 級且「特殊：本專長不存在 4 級」。JSON levels＝[1,2,3,5]，未造 4 級；5 級效果、覆蓋低級、可重購、攜帶物品 ST 權限、造人限制均在 prose「特殊」。
2. **能量池強化「特殊」歸屬**：md-v2 放在 3 級小節內；原檔獨立成段。本批依原文段落順序置於 prose「特殊」。若主線要求「特殊」併入最後一級 text，只需移一段，文字不變。
3. **穿透前提**：原文此條無「前提：」；「神祕學 4 級才可購買超魔／二階需 2 個一階」是類別共同規則（p3），依指示未複製，故 prerequisite null、summary ""。一階「每個 D+500」亦未抄成 price。
4. **原文錯字／重字照錄**：特殊身份 p8/p10/p12/p15 的「攜帶的物品攜帶的物品」、洞察人心「感受 技能」空格、鋼鐵意志「人物 在進行」等均保留，未校改。
5. **label 尾冒號**：無級名者去尾冒號（「1 級」），呼應 md-v2；有級名者保留原文冒號（「1 級：袖裏乾坤」）。若主線要一律保留原 `<p>` 的「1 級：」，可批次改 label，不影響 text。

## Validation（最後一次 build 執行）
- `python build/check_resource_json.py data/specialty/*.json`：7/7 **PASS**（levels 合計 25、prose 3）。
- `python build/render_resource.py <7 json>`：7/7 **rendered**；`reader/samples/specialty_<name>.html` 已生成。
- regex（`§|pN|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG`）：7 檔全 **0**。
- `ref` 鍵：0；`notes`：全 `[]`；`price` 非 null：0；`essence`：全 null。
- 子串回查（每段玩家文字都是原文 blocks 子串）：7/7 **OK**。
- 覆蓋：7/7 條目內 blocks **100%** 有去處。

## 輸出檔案
- `data/specialty/specialty_特殊身份.json`、`specialty_洞察人心.json`、`specialty_鋼鐵意志.json`、`specialty_方向感.json`、`specialty_暗器大師.json`、`specialty_能量池強化.json`、`specialty_穿透.json`
- `reader/samples/` 同名 7 個 `.html`
- `work/rules-research/_SPECIALTY_PILOT_build.py`、`work/rules-research/_SPECIALTY_PILOT_report.md`
