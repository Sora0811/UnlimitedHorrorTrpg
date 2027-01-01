# UHTRPG 資源 JSON 格式 v1（程式抽取用）

主檔：`data/title/<id>.json`（UTF-8、純 JSON、無註解）。渲染器 `build/render_resource.py` 吃 JSON 產出玩家閱讀版 HTML（`reader/samples/<id>.html`）。

## 頂層

```json
{
  "schema": "uhtrpg-resource/1",
  "id": "title_死靈法師",
  "type": "稱號",
  "name": "死靈法師",
  "source": "資源/稱號/施法類/死靈法師",
  "essence": "魔幻本質",
  "prerequisite": "智力2，神祕學2",
  "oncePrice": null,
  "summary": "總描述（原文照錄，可合併成多段，用 \\n\\n 分段；不要放原文沒有的總結）",
  "sections": [ ... ],
  "notes": ["可選的玩家向附註（原文依據）"]
}
```

- `essence`／`prerequisite`／`oncePrice`：原文無此欄 → `null`。
- `summary`：原文頁首總描述全文（可去掉開頭「描述：」）。
- 不要放段號表格、§7、原文疑誤、待裁定、核算、模板、`原文無此欄` 等內部欄位（`ref` 可選保留段號）。

## 子資料來源（child resource）

母資源內可獨立說明的項目（召喚物／生成物等）可以拆成獨立 JSON（放 `data/child/`），母檔只留清單：

```json
// data/child/title_死靈法師__風月.json
{
  "schema": "uhtrpg-resource/1",
  "id": "title_死靈法師/風月",
  "type": "子資源",
  "subtype": "召喚物・生成物",
  "name": "風月（含蛻變 I–III）",
  "parent": "title_死靈法師",
  "parent_name": "死靈法師",
  "relation": "生成",
  "essence": null, "prerequisite": null, "oncePrice": null,
  "summary": "",
  "sections": [ /* prose / skills … */ ]
}
```

- `id` 用 `母資源id/子名稱`（渲染檔名把 `/` 換成 `__`）。
- 母檔用 `children` section 指向它們；母頁不重複放全文。
- 子資源可有自己的 `levels / features / skills / prose` 等 sections（如風月有專屬技能樹）。
- 只能透過母資源取得者，子資源 `relation` 記「生成」等；搜尋時應帶 parent 與取得方式。

## sections[]（依玩家閱讀順序）

### 1. `levels` 等級表

```json
{ "kind": "levels", "title": "主體等級",
  "rows": [ { "level": "D", "label": "D 級", "price": "D+1000",
              "pool": "魔力", "trees": ["死靈法師D級技能樹"],
              "traits": [ {"name": "神之本源", "rank": "雙特性"},
                          {"name": "死者身軀", "rank": "負特性"} ],
              "special": null, "text": null, "branch": null } ] }
```

- `level`：D/C/B/A/AA/S 或原文自訂軸（照原文短字）；`label` 原文等級名（替換名照原文）。
- `pool`：原文該級能量池名；無 → `null`。`trees`：該級開啓的樹名清單；無 → `[]`。
- `rank`：`無`／`雙特性`／`三特性`／`四特性`／`八特性`／`負特性`／`雙負特性`／`正負特性`／`三正一負特性`／`雙特性（提升）` 等原文標記；語意登錄者寫 `無`。
- `special`／`text`：原文特殊欄／該級描述（沒有 → `null`）。
- `attributes`（字串，選填）：原文「屬性」欄（例：修真 力量+2、耐力+2（修行加值））。`bonus`（字串，選填）：原文「基本加成」欄（魔導書）。兩者渲染器在等級卡 marks 顯示「屬性：…」「基本加成：…」。
- `branch`：分支名稱（主體 → `null`）。同一 levels 區段有多個不同 branch 時，渲染器在第一個 levels 前自動加「分支」切換列（全部／各支），切換時只顯示該分支與無分支的等級卡（例：九劍宗師 軍道／賢者／天誅）。
- `pick`／`gift`（選填，可取代 `special`）：擇招限制／贈送內容分列（QA 2026-12-26 Q05 九劍宗師）；頁面顯示為「贈送：…」「擇招：…」兩段。
- `schools`（選填，字串陣列）：該分支可選的技能樹流派（由 pick 解析；九劍宗師 軍道 5／賢者 6／天誅 3）；頁面分支切換時技能一併只顯示該分支 schools 的 branch（＋共通）。
- 特性全文對應：`features[]` 可帶 `branch`；渲染器以 (branch, level, name) 對應 levels[].traits（沒有 branch 者退回 (level, name)）。同名同級分支特性不再互相覆蓋。
- `priceDefault`／`effectivePrice`／`priceSource`（2026-12-31 加，全部 levels rows 都有）：
  - `priceDefault`：規則書《主神空間》的預設價（血統／瞳術 D+600、C+1200、B+3600、A+7200、AA+10800、S+14400；稱號 D+1000、C+2000、B+4000、A+8000、AA+12000、S+16000）；標準級以外與無預設條文的類型 → `null`。
  - `effectivePrice`：`price`（原文價）有值用 `price`，否則用 `priceDefault`；填角色卡用這個。
  - `priceSource`：`原文`（逐字可尋）／`規則預設`（原文無價，由預設承接）／`整理`（由原文格式正規化，如 `[7]XP`→`7XP`、`D 級： +1000`→`D+1000`）／`null`。

### 2. `features` 特性詳述

```json
{ "kind": "features", "title": "特性詳述", "items": [
  { "name": "神之本源", "level": "D", "rank": "雙特性",
    "text": "完整特性內文（原文照錄；段落用 \\n\\n）", "ref": "p9、p11" } ] }
```

- **技能樹特性**（不屬主體等級表 `levels[].traits` 的特性，例如機裝體的「產能」「電力強化」「自動維修」）：加 `"tree": "D級技能樹"`。`build/annotate_tree_traits.py` 會自動把沒對上等級表的 features 標上該級樹名；渲染器放到「技能樹特性」區分組；item 索引 `acquisition` 用 `tree`。
- **特性內嵌生成物／物品／招式**（例：神之本源內嵌風月、製作圖騰內嵌圖騰、死屍製作→死靈士兵）：配合 `children` 清單，特性的 `text` 只留本身規則，加 `"children": [{"id": "title_死靈法師/風月", "name": "風月（含蛻變 I–III）"}]`。渲染器在特性文字下顯示「→ 子資料來源：…」連結，詳述在子資源頁。掃描候選：`build/scan_embedded_children.py` → `work/rules-research/EMBEDDED-CHILDREN-CANDIDATES.md`。

### 3. `skills` 技能

```json
{ "kind": "skills", "title": "技能", "branch": null, "items": [
  { "name": "骨矛", "level": "D", "price": "D+1000", "branch": "主體",
    "action": "標準動作", "cost": "1 點魔力", "range": "10 米",
    "area": null, "target": "單體", "duration": "立即",
    "text": "原文描述（可省略 → null）", "effect": "效果全文", "note": null, "ref": "p…" } ] }
```

- 無此欄 → `null`；`text`/`effect` 有哪個填哪個（原文「描述」「效果」分欄；只有一段者放 `effect` 或 `text` 均可，另一為 `null`）。
- 成群：可用多個 `skills` section（一樹一 section）或單一 section＋每 item 的 `branch`／`level`；渲染器預設先 branch 再 level。
- `group_by: "level"`（section 層級，選填）：先依等級（D→C→B→A→AA→S）分組、再依 `branch` 分組；可配 `branch_order` 指定分支次序、`level_order` 指定等級次序列（非標準等級如 一級／1 級／跟隨稱號 D–S 用；未填＝D,C,B,A,AA,S）。（例：九劍宗師「九劍武術（依等級）」；18 個多 skills-section 稱號已於 2026-12-26 合併為「技能（依等級）」：反擊咒術士、太陽階梯、怪物獵人、戰士、植物師、武僧路線、決鬥者、狩魔獵人、獵人、皇家護衛、絕地武士_西斯武士、聖騎士、聖鬥士、舞者、薩滿祭司、術士、青蓮劍歌、鬼滅之刃。）預設未填＝`branch`（先分支後等級）。
- `dc`（選填）：原文「啓動DC」欄（死神稱號 52 項鬼道）；渲染器在 meta 顯示「啓動DC」。原文「增幅」段落併入 `effect` 末尾（`\n\n增幅：…`）；詠唱文等額外欄位放 `note`。
- `power`／`profession`／`components`／`keywords`／`opposed`（選填，字串）：魔導書／瞳術等子資源常見欄位 威力值／專業／成分（成份）／關鍵詞（關鍵字）／對抗；渲染器在 skill meta 顯示「威力值／專業／成分／關鍵詞／對抗」。原文無此欄不填。
- 技能「產生實體」有名字時可放 `produces`（可選）。
- 新類型（2026-12-27 pilot）：`data/grimoire/grimoire_<名>.json`（type: 魔導書；轉換器 `build/convert_grimoire_reg.py`）。魔導書 levels 原書常無等級價（price/pool null）、§2 常只有「特殊能力」文與特性分級；§5 欄位逐書不同（轉換器用欄名→schema 對照＋未知欄落 note）。

### 4. `attachments` 附屬／生成物

```json
{ "kind": "attachments", "title": "附屬", "items": [
  { "name": "幽魂狼", "relation": "生成", "text": "規格全文（可 \n\n）", "ref": "p…" } ] }
```

### 4b. `children` 子資料來源清單（母檔用）

```json
{ "kind": "children", "title": "附屬與生成物（子資料來源）", "items": [
  { "name": "風月（含蛻變 I–III）", "id": "title_死靈法師/風月", "relation": "生成", "ref": "p…" } ] }
```

- `items[].id` 指向 `data/child/` 的 JSON；渲染器會生成連結卡片（開新頁）。
- 子資源的正文不再重複放在母檔。

### 5. `matrix` 矩陣表

```json
{ "kind": "matrix", "title": "路線→技能樹開啓矩陣",
  "headers": ["路線", "D 級開啓", "C 級開啓", "互斥"],
  "rows": [ ["元素信徒", "…", "…", "…"] ] }
```

### 6. `prose` 區塊

```json
{ "kind": "prose", "title": "…", "text": "…" }
```

### 7. `options` 選項（互斥選擇、玩家預覽）

```json
{ "kind": "options", "title": "呼吸法選擇", "choose": 1,
  "note": "D 級時於下列呼吸法選定一項並獲得（互斥；選定後不可更換）…",
  "options": [
    { "id": "水", "name": "水之呼吸",
      "benefits": { "D": "水之呼吸：…", "C": "水之呼吸：…", "B": "水之呼吸：…", "A": "水之呼吸：…" } }
  ] }
```

- `options[].benefits`：該選項在各級的追加條文（渲染器會填進對應等級目標特性的 `.tb-choice` 位置）。
- `traits`（選填，字串陣列）：要套用 benefits 的特性名；未指定時相容舊資料＝`["呼吸法"]`（鬼滅之刃）。死神稱號用 `["斬拳走鬼訓練","提升雙特性——斬拳走鬼訓練"]`，D/C 各填入斬／拳／走／鬼對應條文。
- 若 options 沒有 `traits`（沒有指定特性目標，例：暗器使／狩魔獵人／絕地武士／術士／超頻連線者／靈魂觸發者）：頁面在選項區下方顯示 `#opt-result` 面板；未選＝全部選項的 benefits（依 key 分段），選定＝所選選項的 benefits。
- 被選項影響的特性（如「呼吸法」）在 `features[].text` 只留共通規則；各選項條文只在 `options`。
- 技能以 `branch` 分組：`共通` 永遠顯示，其餘與選定選項的 `name` 相同者才顯示（鬼滅之刃：8 個呼吸法分支）。
- 頁面：選項區塊自動放在**第一個 `levels` 之前**（第一次能選擇的位置上方）；列 `全部（自由預覽）` 狀態＋選項（`allowMulti: true` → checkbox 可多選；否則 radio 單選互斥）＋`清除選擇（全部）` 鈕。未選＝全部條文與全部技能；選定＝顯示所選選項合併條文、共通＋所選分支技能；狀態行列所選清單。
- `allowMulti`：能否同時掌握多項（依原文）。預設 false＝互斥（例：一般路線 3 選 1）；鬼滅之刃＝true（可反覆購買稱號、多項呼吸法同時啓動、修行加值可疊加）。`rule`：原文依據引句（顯示在選項上方）；`previewMulti` 僅紀錄是否預覽用多選。
- 範例：`data/title/title_鬼滅之刃.json`（選項 8：水／炎／音／霞／雷／獸／蟲／戀）。

### 8. `level_preview` 選級預覽／替換劃線／複製（頂層選填）

```json
"level_preview": { "title": "選級預覽", "mode": "traits", "levels": ["D","C","B","A","S"],
                   "note": "選擇等級，查看截至該級的全部特性；被「提升」明確替換的舊句段以紅色刪除線標出，複製時只留現行內容。" }
```

- 畫面：在第一個 `levels` 前（選項區之後）加「選級預覽」面板；按鈕選等級 → 列出截至該級內容；「複製此級」輸出仍有效內容（不含 `<del>` 舊句段、按鈕、工程註記）。
- `mode`：
  - `"traits"`（預設）：列出截至該級的全部特性。同名「提升-X」與基礎 X 為同一條鏈：列各版本，舊版中被 `replaces` 列出的句段以 `<del>`（紅線刪除線）標出，最新版標「現行」；複製時移除 `<del>` 內容。
  - `"matrix"`：在 matrix 找第一欄含「等級」者，顯示對應等級列（表格列）＋截至該級為止的 `levels[].text` 等級說明（例：CO指揮官）。
- features[].replaces（字串陣列，選填）：該「提升」特性明確替換的**舊版原句**（要與舊版 text 完全一致）。只有明確替換才劃線；沒有就不劃線、兩段都保留。範例：`data/title/title_太陽階梯.json`（二類生命 D→C→A 有明確「改為／不再」故劃線；血肉根鬚 D→B 無明確替換語，B 是加算「傷害上限／全力攻擊與衝鋒」，不劃線、兩段並存）。
- 目前套用：太陽階梯（traits）、CO指揮官（matrix）。

## 索引與錨點（`data/index/`，2026-12-31～2027-01-01）

- `data/index/items.json`：搜尋卡索引（18,470 卡）。欄位：`id, uid, name, kind, resource_id, parent_id, level, price, acquisition, prerequisite, summary, ref, anchor, extra, category`。
  - `uid`（2027-01-01 起）：**單元穩定 ID**（存在 JSON 單元上，如 `title_太陽階梯#f0007`／`#k0012`／`#i0003`／`#a0001`／`#l0005`；資源卡 `#resource`、專長卡 `#specialty`、子資源卡 `#child`）。插入／搬移／改名不變；外部引用／快取請用 `uid`（深連結另用 `anchor`）。舊 anchor-based uid 的遷移對照見 `data/index/uid_migration_2027-01-01.json`；規則見 `data/ID-POLICY.md`。
  - `anchor`：樣張頁內錨點；特性 `f-{sec}-{j}`、技能 `k-{sec}-{j}`、物品 `item-{sec}-{j}`、附屬 `a-{sec}-{j}`、等級列 `lv-{sec}-{j}`、段 `s{sec}`。目前 17,440 卡的 anchor 可在樣張解析（`work/_anchor_check.py`）。
  - 等級列卡（2026-12-31 加，2,640 張，kind＝血統／改造／稱號／瞳術／修真／魔導書／技藝）：`anchor=lv-{sec}-{j}`、`price=effectivePrice`。專長已有專長卡，不重複建列卡。
- `data/index/page_map.json`：舊頁 `p`（去尾斜線）→ 樣張 `resource_id`（來源唯一者；1,000 筆）。
- `data/index/feature_id_map_2026-12-31.json`：37 張特性卡因 `feature.level` 由 null 補值造成的 `id` 舊→新對照（`anchor`/`uid` 不變）。
- 樣張頁內嵌 `<script type="application/json" id="uhtrpg-resource">`（＝該 JSON 全文），每頁可獨立抽取；`build/render_resource.py` 產出，`build/build_item_index.py` 產索引。


## R1 限制／選開／審核欄位（2027-01-01 加，選填）

- 單元 `uid`（M2）：`levels.rows[]`／`features.items[]`／`skills.items[]`／`items.items[]`／`attachments.items[]` 每個單元有 `uid`（`{resource_id}#{f|k|i|a|l}{4位序號}`）。由 `build/assign_unit_uids.py` 指派（可重跑；已有 uid 不動）。不要重用已刪除的號；新單元給新號。
- 個別等級購買前提：`levels.rows[].prerequisite`（原文該級「前提」；有才填，沒有 → 不填或 null）。
- 個人等級備註：`levels.rows[].note`（原文該級的註記，有才填）。
- 文件級選開規則：`selectionRules`（string[]；原文「選開」段落；來自 prose 標題含「選開」或含「選開」的段落；20 檔）。資源頁頁首、等級卡、搜尋卡 `flags` 會標「選開」。
- 文件級審核說明：`reviewStatus`（例 `待確認`；原文有未經審核／建議不開放等）＋`reviewNote`（原文文字；1 檔：荒古聖體）。頁首與等級卡會標「待確認」。
- 自訂層：`levels.rows[].level` 含「自訂」（`自訂層`／`自訂`）時，樣張頁／搜尋卡標「自訂層」；不另加資料欄位。
- 搜尋卡 `flags`（string[]）：`選開`／`待確認`／`自訂層`（依文件與等級列）；等級卡 `prerequisite` = 該列 prerequisite，否則文件 prerequisite。
- 本級複製：樣張頁內嵌 `<script type="application/json" id="copy-data">` → `{ "lv-{sec}-{j}": "<複製文字>" }`；含名稱、級別、實際價格（effectivePrice；預設價加「（預設價）」）、共通前提、購買前提、屬性／能量池／技能樹、特殊、特性文、等級描述、選開規則、審核狀態。
- 選級預覽：`level_preview` 文件內嵌 `<script type="application/json" id="preview-data">` → `{ "<級>": {"html": "...", "copy": "..."} }`（HTML 含 `<del>` 編輯刪線；`copy` 為可獨立閱讀的有效內容：名稱、前提、選開、審核、截至該級的等級資訊、有效特性（舊版去除被取代句段＋現行版））。由 Python 端預先計算，JS 只顯示／複製。
- 段落 id：不再是 `sec-{hash}`（不穩定）；只用注入的 `s{i}`（段序）。

## 重建入口（M1）

- `python build/rebuild_all.py`：驗證 JSON → 重渲染 1,158 份樣張 → 索引（items.json／page_map.json）→ 物品總覽 → 樣張首頁 → 舊 reader 站（md-v2→reader，**不刪 samples**）。
- `python build/rebuild_all.py --no-old`：只做資料層產物（樣張／索引／總覽），不重建 md-v2 舊頁。
- 舊站生成器 `build/make_reader_site.py`：script.js／style.css 來自 `web/reader_script.js`、`web/reader_style.css`（非從 Resource 拼舊版）；保留 `reader/samples/`、`reader/v6-preview/`。
- 重建是確定性的（同一輸入 → 同樣位元組；已移除 hash 隨機的 `sec-` id）。

## 原則

- 玩家向：不放「原文無此欄／缺級／§7 #N／依 M-01 結案／段號自檢」等內部資料。
- 原文照錄；有錯字照原文（不要自行更正）；不加原文沒有的規則。
- 分支（呼吸法前綴、路線、風格）用 `branch` 或各 section 的 `title` 呈現；不要丟掉任何分支。
- 完整：所有等級、特性（含負特性）、技能、附屬都要在（原文沒有的不用造）。
- 檔案寫好後跑 `python build/check_resource_json.py data/title/<id>.json` 驗證 PASS。
