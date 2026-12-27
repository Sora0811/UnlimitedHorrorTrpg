# GZ4 報告：惡魔果實 15 檔（14 果實＋總綱）

- 日期：2026-12-27。範圍：`data/gaizao/gaizao_<id>.json` 15 檔、`reader/samples/` 對應渲染頁、本報告、`_GAIZAO_GZ4_build.py`。
- 原文權威：`資源/改造/特異本質改造/惡魔果實/...`，`build.rule_digest.parse_blocks`；md-v2 只用來互證。
- 未改其他批次 JSON；未跑索引／站點腳本。

## 一、產出與驗證

| 檔案 | levels | features | skills | attachments | prose | summary 字數 | 原文 blocks |
|---|---:|---:|---:|---:|---:|---:|---:|
| 火焰果實 | 1 | 2 | 4 | 0 | 1 | 58 | 22 |
| 冰霜果實 | 1 | 3 | 1 | 0 | 0 | 68 | 12 |
| 沙之果實 | 1 | 4 | 2 | 0 | 1 | 17 | 19 |
| 閃光果實 | 1 | 4 | 5 | 1 | 1 | 80 | 39 |
| 熔岩果實 | 1 | 4 | 4 | 0 | 1 | 53 | 28 |
| 響雷果實 | 1 | 4 | 5 | 0 | 1 | 53 | 36 |
| 人人果實 | 1 | 4 | 0 | 0 | 0 | 40 | 11 |
| 刀刃果實 | 1 | 3 | 0 | 0 | 0 | 29 | 9 |
| 幽靈果實 | 1 | 4 | 3 | 0 | 0 | 86 | 25 |
| 炸彈果實 | 1 | 3 | 2 | 0 | 1 | 59 | 21 |
| 甜甜果實 | 1 | 3 | 3 | 0 | 1 | 104 | 27 |
| 荷爾蒙果實 | 1 | 4 | 5 | 0 | 1 | 119 | 31 |
| 震震果實 | 1 | 4 | 0 | 0 | 1 | 75 | 15 |
| 橡膠果實 | 1 | 2 | 4 | 0 | 1 | 78 | 29 |
| 惡魔果實（總綱） | 0 | 0 | 0 | 0 | 19 | 136 | 70 |
| **合計** | **14** | **48** | **38** | **1** | **29** | **1055** | **394** |

- 全部 15 檔 `check_resource_json.py`：**PASS 15/15**；`render_resource.py`：**rendered 15/15**。
- trait↔feature 同名同級同 rank：**48／48，orphan 0**（總綱無 traits／features）。
- 玩家文字 regex（§、pN、待裁定、原文疑誤、原文無此欄、自檢、段號、節錄、REG）：**0 命中**。
- 原文覆蓋：394 blocks → 402 邏輯行（幽靈 +7、荷爾蒙 +1，皆為原文塊內 LF 切出的相連小標／特性）；**未對應 0**。逐行去欄位前綴後，正文皆可回原文子串。
- md-v2 互證：**缺段 0**；僅見標題拆分等結構差異（見下）。渲染頁無「其他特性」孤兒區塊。

## 二、原文覆蓋表（block 號 → 去向）

標題 block 由名單 `name` 與標題括號的系別 `label` 承載；`特異本質` 由目錄與總綱承載。以下為自動 tally（同一 block 的多行去向以 `+` 併記）：

```
火焰果實 1→name+label；2→oncePrice/levels.price；3→summary；4→levels.traits；5→levels.trees；6→levels.special；7–8→features；9→prose:修煉；10–22→skills
冰霜果實 1→name+label；2→oncePrice/levels.price；3→summary；4→levels.traits；5→levels.trees；6→levels.special；7–9→features；10–12→skills
沙之果實 1→name+label；2→oncePrice/levels.price；3→summary；4→levels.traits；5→levels.trees；6→levels.special；7–10→features；11→prose:修煉；12–19→skills
閃光果實 1→name+label；2→oncePrice/levels.price；3→summary；4→levels.traits；5→levels.trees；6→levels.special；7–10→features；11→prose:修煉；12–23→skills；24–31→attachments；32–39→skills
熔岩果實 1→name+label；2→oncePrice/levels.price；3→summary；4→levels.traits；5→levels.trees；6→levels.special；7–10→features；11→prose:修煉；12–28→skills
響雷果實 1→name+label；2→oncePrice/levels.price；3→levels.traits；4→levels.trees；5→levels.special；6–7→summary；8–11→features；12→prose:修煉；13–36→skills
人人果實 1→name+label；2→oncePrice/levels.price；3→levels.pool；4→levels.trees；5→levels.traits；6→levels.special；7→summary；8–11→features
刀刃果實 1→name+label；2→oncePrice/levels.price；3→levels.attributes；4→summary；5→levels.traits；6→levels.special；7–9→features
幽靈果實 1→name+label；2→oncePrice/levels.price；3→levels.trees；4→levels.traits；5→levels.special；6→summary；7–13→features；14–25→skills
炸彈果實 1→name+label；2→oncePrice/levels.price；3→levels.attributes；4→summary；5→levels.traits；6→levels.trees；7→levels.special；8–10→features；11–16→prose:修煉；17–21→skills
甜甜果實 1→name+label；2→oncePrice/levels.price；3→levels.attributes；4→summary；5→levels.traits；6→levels.trees；7→levels.special；8–10→features；11→prose:修煉；12–27→skills
荷爾蒙果實 1→name+label；2→oncePrice/levels.price；3–4→summary；5→levels.traits；6→levels.special + levels.trees；7–15→features；16→prose:修煉；17–31→skills
震震果實 1→name+label；2→oncePrice/levels.price；3→levels.trees；4→levels.traits；5→levels.special；6–7→summary；8–12→features；13–15→prose:說明
橡膠果實 1→name+label；2→oncePrice/levels.price；3→levels.attributes；4→summary；5→levels.traits；6→levels.trees；7→levels.special；8–9→features；10–11→prose:修煉；12–29→skills
惡魔果實（總綱） 1→name+type；2→essence；3→summary；4–8→prose:公共特性；9–12→prose:超人系果實；13–15→prose:自然系果實；16–18→prose:元素化；19–26→prose:動物系果實；27–32→prose:變身；33–37→prose:藍波球；38→prose:動物系增強；39–47→prose:動物系失控；48→prose:動物系暴走；49→prose:藥效；50–51→prose:智力強化形態；52–53→prose:腳力強化形態；54–55→prose:重量強化形態；56–57→prose:腕力強化形態；58–59→prose:跳躍強化形態；60–61→prose:角力強化形態；62–63→prose:皮毛強化形態；64–70→prose:暴走狀態
```

## 三、取捨與疑點

1. **本質**：14 個果實頁的原文皆無「本質：」行；依目錄（特異本質改造）及總綱「本質：特異本質」，15 檔 `essence` 均填 `特異本質`。
2. **單一價格頁**：14 果實頁無等級軸，各只有一個價格（D/C/B/A 開頭）。每檔建 1 列 `levels`：`level` 取價格去掉空白後的前綴，`label` 取標題括號中的系別（如自然系、超人系 -超能力），`oncePrice` 與列 `price` 同錄；`row.text=null`，總描述放 `summary`。原文「特殊」中的一次性字樣照錄，不改。
3. **原文標題與名單異名**：冰霜果實原文標題為「冰凍果實（自然系）」、熔岩果實為「岩漿果實（自然系）」；`name/id` 依名單，技能樹名仍依原文（冰凍／岩漿）。此為重要疑點，未自行改名互換。閃光、刀刃標題中的多餘空格亦照原文括號拆出 label；未以標題重造 name。
4. **價格原文空白**：荷爾蒙 `D+5 00`、閃光 `A + 40 00` 照錄（不改字）；level 由去空白後前綴判定 D／A。`skills` 價格皆為 XP 點數，無法判 D/C/B/A，全部 `level:null`。
5. **甜甜果實特性對名**：特性行列「非凡美貌」，詳細段小標為「傾城之貌」。為 trait↔feature orphan 0，feature 用特性名「非凡美貌」，text 取「傾城之貌」段正文（該詞仍在正文中）；原文小標的對名差異列疑點。
6. **幽靈果實塊內 LF**：原文多個 block 以 LF 相連（幽體離脫末段與幽靈生成、靈視與幽體儲存等）；build 拆為邏輯行，再按 trait 重建，故 25 blocks → 32 lines、features 4 條；文字僅換行排版，未改字。荷爾蒙 block 6 同樣拆為「技能樹」與「特殊」兩欄。
7. **技能邊界**：升階／增幅／被動等段一律留在該技能 `effect` 尾（保留標籤）。甜甜「槍吻」的升階＋奴隸之箭未另立技能；火焰「大炎戒」增幅、響雷「雷迎」增幅同理。
8. **無價能力**：炸彈「呼吸爆炸」「惡性爆炸」原文無價格，解鎖條件（投入 28／56 XP）在 `prose/修煉`；JSON 仍收為 `skills`（price:null），未補價。橡膠「覺醒：暫無」同法，price:null、effect「暫無」。
9. **閃光附屬**：天叢雲劍的武器規格（原名、本質、分類、屬性、特性）獨立為 `attachments`（relation「生成」），前一句「以一個移動動作，製造一把光能天叢雲劍…」留在技能 effect，未把規格塞進技能正文。
10. **總綱**：依原文小標切 19 個 prose（公共特性、各系、元素化、動物系各段、藍波球、七種強化形態與失控、暴走狀態等），無 levels／features／skills、oncePrice null。藍波球道具規格留在 prose；公共特性等均為規則文字，不另造 traits。標題 block「惡魔果實（改造）」由 name（名單為「惡魔果實（總綱）」）＋type「改造」承載。
11. **原文用字**：炸彈特性行「鼻屎炸彈（雙特效）」照錄（未改成雙特性）；震震 summary 原文 CRLF 合併為單一空白（`ONE PIECE`）；其餘異體字、全半形空格、標點均照原文。
12. **md-v2 差異**：逐行正文皆能在 md-v2 找到，未見截短／漏段；主要差異是把「小標：正文」拆成 heading。md-v2 的幽靈果實多出「修煉：無需逐級修煉」，總綱自然系段多出「價格：」前綴（原文 block 13 為「自然系果實：B+」），原文 blocks 無此二項，JSON 依原文未收。原創標題／系別在小標上的空白差異亦同原文。

## 四、驗證紀錄

- 重建：`python work/rules-research/_GAIZAO_GZ4_build.py`（15 檔，內建 unused／orphan／regex／md-v2 檢查）。
- 驗證：`python build/check_resource_json.py <本批 15 個 JSON>`（輸出 files 15 bad 0）。
- 渲染：`python build/render_resource.py ...`（15 成功，`reader/samples/gaizao_<id>.html`）。
- 最終自查：**PASS 15／15；orphan 0；regex 0；未對應 0；md-v2 缺段 0**。

RESULT: ok
