# GZ11 改造批次報告（2026-12-27）

範圍：`_GAIZAO_BATCHES.md` GZ11 名單 10 檔（魔幻本質類改造）。
方法：`build/rule_digest.parse_blocks` 讀原文 blocks，程式化抽字（`_GAIZAO_GZ11_build.py`）；md-v2 僅互證；不寫 `ref`；不跑索引/站點腳本。
產出：`data/gaizao/<id>.json` 10 檔、`reader/samples/<id>.html` 10 頁（經 renderer）、本報告、build script。

## 每檔統計

| 檔 | levels | features | skills | prose | summary 字數 | 原文 blocks | 未覆蓋段 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 菲特身體改造 | 5 | 18 | 44 | 2 | 178 | 666 | 0 |
| 虛化改造 | 1 | 1 | 0 | 0 | 333 | 15 | 0 |
| 黃金妖精 | 3 | 11 | 0 | 0 | 92 | 50 | 0 |
| 黑皇帝序列 | 4 | 13 | 0 | 3 | 464 | 40 | 0 |
| 傳承記憶_夙慧覺醒 | 4 | 10 | 0 | 0 | 127 | 26 | 0 |
| 奪心魔 | 3 | 6 | 0 | 0 | 160 | 31 | 0 |
| 龍脈改造 | 5 | 14 | 0 | 0 | 67 | 52 | 0 |
| 魔法少女 | 3 | 8 | 0 | 1 | 85 | 42 | 0 |
| 魔裝改造 | 4 | 7 | 0 | 0 | 62 | 39 | 0 |
| 魔靄領主 | 1 | 4 | 4 | 0 | 470 | 53 | 0 |
| **合計** | **33** | **92** | **48** | **6** | — | **1014** | **0** |

- 菲特：skills 44 = 技能樹 27（D6/C8/B5/A8）＋ 專屬物品 17（D5/C4/B4/A4）。
- 魔靄領主：一次性 A+8000，skills 4。
- 虛化改造：一次性 A+8000。
- 未覆蓋段 0；標題/作者/來源等 meta 段（不入玩家欄）見下方覆蓋表 `meta`。

## 原文覆蓋表（block 號→去向；`meta` = 標題/作者/來源，非玩家規則文字）

- **菲特身體改造**（666/666）：1→meta；2→essence；3→meta；4→summary；5→prose:特殊；6→levels；7→levels.price；8→levels.attributes；9→levels.pool；10→levels.trees；11→levels.traits；12→levels.special；13→levels.text；14–21→features；22→levels；23→levels.price；24→levels.attributes；25→levels.trees；26→levels.traits；27→levels.special；28→levels.text；29–34→features；35→levels；36→levels.price；37→levels.attributes；38→levels.trees；39→levels.traits；40→levels.special；41→levels.text；42–45→features；46→levels；47→levels.price；48→levels.attributes；49→levels.trees；50→levels.traits；51→levels.special；52→levels.text；53–56→features；57→levels；58→levels.price；59→levels.attributes；60→levels.trees；61→levels.traits；62→levels.special；63→levels.text；64–68→features；69→skills.title；70–113→skills:D級專屬物品；114→skills.title；115→prose:專屬物品升級規則；116–155→skills:C級專屬物品；156→skills.title；157→prose:專屬物品升級規則；158–200→skills:B級專屬物品；201→skills.title；202→prose:專屬物品升級規則；203–245→skills:A級專屬物品；246→skills.title；247–351→skills:D級命運改造計劃技能樹；352→skills.title；353–471→skills:C級命運改造計劃技能樹；472→skills.title；473–548→skills:B級命運改造計劃技能樹；549→skills.title；550–666→skills:A級命運改造計劃技能樹
- **虛化改造**（15/15）：1→meta；2→essence；3→prerequisite；4→oncePrice；5→levels.attributes；6→levels.pool；7→levels.traits；8→levels.special；9→summary；10–15→features
- **黃金妖精**（50/50）：1–2→meta；3→essence；4→meta；5→summary；6→prerequisite；7→levels；8→levels.price；9→levels.attributes；10→levels.pool；11→levels.trees；12→levels.traits；13→levels.special；14–15→levels.text；16–22→features；23→levels；24→levels.price；25→levels.attributes；26→levels.trees；27→levels.traits；28→levels.special；29→levels.text；30–35→features；36→levels；37→levels.price；38→levels.attributes；39→levels.trees；40→levels.traits；41→levels.special；42→levels.text；43–50→features
- **黑皇帝序列**（40/40）：1→meta；2→essence；3–7→summary；8→prose:物品形態；9–10→prose:失控；11–13→prose:選開；14→levels；15→levels.price；16→levels.attributes；17→levels.pool；18→levels.trees；19→levels.traits；20→levels.special；21→levels.text；22–25→features；26–27→features+levels+levels.attributes+levels.price+levels.special+levels.text+levels.traits+levels.trees；28→levels；29→levels.price；30→levels.attributes；31→levels.trees；32→levels.traits；33→levels.special；34→levels.text；35–40→features
- **傳承記憶_夙慧覺醒**（26/26）：1→meta；2→essence；3→summary；4→levels；5→features+levels.attributes；6→levels.pool；7→levels.traits；8→levels.special；9–10→features；11→levels；12→features+levels.attributes；13→levels.traits；14→levels.special；15→features；16→levels；17→features+levels.attributes；18→levels.traits；19→levels.special；20→features；21→levels；22→features+levels.attributes；23→levels.traits；24→levels.special；25–26→features
- **奪心魔**（31/31）：1→meta；2→essence；3–4→summary；5→levels；6→levels.price；7→levels.attributes；8→levels.pool；9→levels.trees；10→levels.traits；11→levels.special；12→levels.text；13–14→features；15→levels；16→levels.price；17→levels.attributes；18→levels.trees；19→levels.traits；20→levels.special；21–22→features；23→levels；24→levels.price；25→levels.attributes；26→levels.trees；27→levels.traits；28→levels.special；29→levels.text；30–31→features
- **龍脈改造**（52/52）：1→meta；2→essence；3→summary；4→levels；5→levels.price；6→levels.attributes；7→levels.traits；8→levels.special；9→levels.text；10–11→features；12→levels；13→levels.price；14→levels.attributes；15→levels.traits；16→levels.special；17→levels.text；18–22→features；23→levels；24→levels.price；25→levels.attributes；26→levels.traits；27→levels.special；28→levels.text；29–31→features；32→levels；33→levels.price；34→levels.attributes；35→levels.traits；36→levels.special；37→levels.text；38–40→features；41→levels；42→levels.price；43→levels.attributes；44→levels.traits；45→levels.special；46→levels.text；47–52→features
- **魔法少女**（42/42）：1→meta；2→essence；3→summary；4→prerequisite；5→levels；6→levels.price；7→levels.attributes；8→levels.pool；9→levels.trees；10→levels.traits；11→levels.special；12–20→features；21→levels；22→levels.price；23→levels.attributes；24→levels.trees；25→levels.traits；26→levels.special；27–32→features；33→levels；34→levels.price；35→levels.attributes；36→levels.trees；37→levels.traits；38→levels.special；39–40→features；41–42→prose:魔法少女的信念
- **魔裝改造**（39/39）：1→meta；2→essence；3→summary；4→levels；5→levels.price；6→levels.attributes；7→levels.pool；8→levels.traits；9→levels.special；10→levels.text；11–12→features；13→levels；14→levels.price；15→levels.attributes；16→levels.traits；17→levels.special；18→levels.text；19–20→features；21→levels；22→levels.price；23→levels.attributes；24→levels.traits；25→levels.special；26→levels.text；27–28→features；29→levels；30→levels.price；31→levels.attributes；32→levels.traits；33→levels.special；34→levels.text；35–39→features
- **魔靄領主**（53/53）：1→meta；2→essence；3→oncePrice；4→levels.pool；5→levels.trees；6→levels.traits；7→levels.special；8→summary；9–13→features；14→skills.title；15–53→skills:魔靄領主技能樹

## md-v2 互證

- 以 10 檔 JSON 的全部玩家文字段落回查 md-v2（忽略 markdown `#` 與全/半形冒號的排版差異），**全部可尋得（0 missing）**；未見 md-v2 截短/漏段/異文。
- md-v2 只用來互證；本次產出一律以原文 blocks 為權威。

## 取捨與疑點

1. **菲特身體改造（最大檔）**
   - 專屬物品以 `skills` 呈現（依 pilot Amazon、假面騎士 Wizard 的專屬道具慣例），分 D/C/B/A 四節；技能樹 4 棵為另 4 節（D6/C8/B5/A8）。價格／動作／能耗／射程／目標／範圍／持續／前提／專業／威力值／成分／描述／效果均對應；增幅、研發、升階、特殊段併 effect 尾（保留標籤文字）。
   - D 級「雷光戰斧-強襲形態」原文無價格（C 級升級註明「D級強襲形態的價格視爲D+1000」），故該 skill `price: null`、level D；基礎「魔導器-雷光戰斧」為 D+1000。未自行補價。
   - C/B/A 專屬物品升級註（blocks 115/157/202）→ prose「專屬物品升級規則」。
   - 頁首「特殊」（女性人類限定、克隆體化）原文欄名為「特殊」而非前提 → prose「特殊」；top-level `prerequisite: null`。
   - A 級「TYPE ZERO」段原文無「描述：」前綴（block 34）→ 入 row.text；標題跨行「TYPE ZERO」合併，因描述開頭已含型名，副名不重複。
   - S 級特性行「提升-高速回避（雙特性）」而詳述標題為「高速回避」→ feature 名依特性行，text 去「高速回避：」前綴。
2. **奪心魔**：B 級特性行「提升―腦髓之味（雙特性）」vs 詳述標題「腦髓之味」→ feature 名依特性行，text 去「腦髓之味：」前綴（同 GZ3b 瑪基先例）。
3. **龍脈改造**：少年龍改造特性行只列「龍晶（雙特性）、巨龍免疫」，正文卻有獨立特性段「龍之貪婪：…」→ 依原文補 `traits`（龍之貪婪，rank 原文未標→「無」）並建同名 feature，避免把正文特性藏掉。另 block 19 標題「巨龍免疫 ：」冒號前有空格，屬原文排版，解析時容許。
4. **魔法少女**：B 級特性行「被剝離靈魂的肉體，魔力充能（雙特性）」中「魔力充能」原文無詳述段 → feature.text 取原文特性名「魔力充能」（依 GZ2a 先例，不補新規則）。B 級另有正文段「魔法少女的信念：…」不在特性行 → prose「魔法少女的信念」。C 級 rank「提升特性」照錄。
5. **黑皇帝序列**：「物品形態」「失控」「選開」三段為全書規則 → prose（title 用原文小標）；「選開」是可選開規則而非兌換前提，故 top-level `prerequisite: null`（同 Overlord 先例）。C/B 級原文在單一 `<p>` 內以 `<br>` 含多行，依原文換行拆邏輯行解析。來源「總描述：」5 段全入 summary。
6. **傳承記憶_夙慧覺醒**：特性「屬性自由分配」無獨立詳述 → feature.text 取原文屬性行（同 pilot 不死人）。標題「D 級 :D+500」等由標題抽 price，label 保留「D 級」。
7. **魔裝改造**：A 級原文無「描述：」標籤（heading 之後直接 block 34）→ 收入 row.text；標題「TYPE ZERO」跨行合併、副名不重複（描述開頭已含）。
8. **能量池/技能樹不自行沿用**：黃金妖精、奪心魔、魔裝改造、菲特身體改造僅 D 級列能量池，C 以上原文未列 → `pool: null`（同 pilot 克圖格亞）。黃金妖精 C/B 仍照錄「屬性：見下」；技能樹行「無」→ `trees: []`。
9. **排版例外（不改字）**：段內 CRLF 併為單一空白（如龍脈「增加 2 點」）；`<br>` LF 拆為邏輯行後用 `\n\n`；同一 block 內軟換行且上段未以句末標點結尾時以單一空白接回（如黃金妖精「D級和C 級」、菲特「TYPE ZERO」「霞之天使, 嵐之天使」）。字元未改，僅空白正規化；audit 以空白正規化回查原文，非原文子串 0。
10. **meta 段**：各檔標題（name 由名單）、來源、作者不入玩家欄，覆蓋表記 `meta`；無未覆蓋段。`屬性：無`（虛化）保留 `attributes: "無"`；魔靄領主原文無屬性欄，故不寫。

## 驗證結果

- `build/check_resource_json.py`：**PASS 10/10**（files 10 bad 0）。
- `build/render_resource.py`：**rendered 10/10**（`reader/samples/<id>.html`）。
- trait↔feature 同名同級同 rank orphan：**0**（10/10 OK）。
- 玩家文字 regex（`§|pN|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄`）：**0**。
- 玩家文字回原文（空白正規化、切段後子串）：**0 non-orig**；原文 blocks 覆蓋 **1014/1014（0 未覆蓋）**。
- md-v2 回查：**0 missing**。
- 未跑索引/站點腳本；未改其他批次檔案。
