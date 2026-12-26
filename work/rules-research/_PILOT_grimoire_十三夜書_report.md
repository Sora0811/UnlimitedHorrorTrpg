# PILOT 精修報告｜魔導書《十三夜書》

- 精修對象：`data/grimoire/grimoire_十三夜書.json`
- 原文：`Resource/資源/魔導書/十三夜書/index.html`（`build/rule_digest.py` 的 `parse_blocks("資源/魔導書/十三夜書")` 共 155 段，`parse_strays` 游離文字 0 段）
- REG：`work/experiment/v6/reg/grimoire_十三夜書.md`
- 範圍：只修改上述 JSON，新增本報告；未改其他 JSON，未跑索引／站點腳本。（驗證用的 `render_resource.py` 依指示執行，輸出更新了既有的 `reader/samples/grimoire_十三夜書.html`。）

## 一、核對結果

### 1. 章節切片對照（精修後）

| 區塊 | 採用的原文章號 | 備註 |
|---|---|---|
| `summary` | p2、p3、p4 | p2 英文引文、p3 別名、p4 實際形象，三段原文全文 |
| `prose` 全書規則／說明 | p5、p20、p21–p24 | p5 特殊規則；p20「法術：」導言；p21–p24 D–A 法術名錄 |
| `levels` D | p6–p7 | 「D 級：…」全文＋「效果：…」全文 |
| `levels` C | p8–p9 | 同上，無夾帶下一級 |
| `levels` B | p10–p11 | 同上 |
| `levels` A | p12–p13 | 同上 |
| `levels` S | 原文無 S 級段落 | 僅作鬼械神特性的掛載列，`price: null`、`text: null` |
| `features` 鬼械神 | p15–p19 | 五段全文；p14 為名稱（正規化空白後入 `name`） |
| `attachments` 長矛與歌唱骷髏（一組） | p71–p72 | 含「描述：」前綴，兩段全文 |
| `attachments` 哥布爾（七個） | p93 | 含「描述：」前綴，全文 |
| `skills` 第二～第十三夜禮（12 條） | p26–p155，逐條見下 | 名稱／價格取各法術首段；其餘欄位依原文字塊 |

### 2. 12 條夜禮法術逐條核對

- **`text`**：全部取自各條原文「描述：」段全文（只去掉「描述：」欄位前綴，未用 REG 摘要）。後續無標籤段落依原文順序併入 `text`：
  - 第三夜禮 p48（蝠印疊加／重複購買全文）→ text
  - 第五夜禮 p72（長矛與骷髏分單位、解除）＋p73（額外 3 點魔力以反射動作施放）→ text
  - 第六夜禮 p84（特殊的：雙倍魔力封鎖進出、重複購買擴容、與第五夜禮合唱）→ text
- **`effect`**：只有三條有原文「增幅」段，前綴保留、全文照錄：
  - 第九夜禮 p115：「增幅：…（到達 S 級時一共可以購買 3 次）」
  - 第十夜禮 p126：「增幅：…（到達 S 級時一共可以購 3 次）」
  - 第十二夜禮 p146：「增幅：…獲得更多的魔鬼印（到達 S 級時一共可以購 2 次）」——原文即作「魔鬼印」與「購 2 次」，未擅自更正
  - 其餘 9 條原文無「效果／增幅／研發／特殊：」段，`effect: null`
- **`note`**：只用原文的附帶時間欄，前綴保留：
  - p35「開閉時間：一個自由動作」（第二夜禮）
  - p45「準備時間：一小時全神貫注於閱讀本書」（第三夜禮；p46 激活時間進 `action`）
  - p58「開閉時間：一個自由動作」＋p59「移植時間：一個迅捷動作」（第四夜禮）
  - p82「開閉時間：一個自由動作」（第六夜禮）
  - p103「開閉時間：一個自由動作」（第八夜禮）
  - 其餘各條原文無此類欄位，`note: null`
- **meta**：
  - `action` 一律取「施展時間」；僅第三夜禮取「激活時間：一個自由動作」（p46），未誤用「開閉時間」。第八夜禮依規則取 p102「一小時全神貫注於閱讀本書」，非 p103 開閉時間。
  - `cost` 一律取「花費」；原文寫「花費：無」者保留 `"無"`。第六夜禮「1 點魔力／死人」、第七夜禮「1 點魔力／每次設置」、第十夜禮「每次激活 10 點魔力」均完整。
  - `area` 取「範圍」；全部 12 條原文均無「射程」「目標」欄，JSON 未填 `range`／`target`。
  - `duration` 取「持續時間」；第六、七、十二、十三夜禮原文無持續欄，JSON 未填；第五夜禮「特殊」、第六夜禮無、第九夜禮「特殊，見描述」等均照原值。
  - `power`、`profession`、`components`、`keywords`（原欄名「專有」→`《十三夜書》`）、`opposed` 逐條核對無缺；全書僅第五夜禮有「對抗：反射」。各條威力值：D 級 2、C 級 4、B 級 6、A 級 10，全部正確。
  - 12 條名稱與價格（D+500／C+1000／B+3000／A+6000）正確，無串入相鄰法術。

| 段號 | 法術 | 級／價 | action | note 來源 |
|---|---|---|---|---|
| p26–p36 | 第二夜禮 2-headed Snake | D／D+500 | 施展時間 p34 | 開閉 p35 |
| p37–p48 | 第三夜禮 3 Baseball Bats | D／D+500 | 激活時間 p46 | 準備 p45 |
| p49–p60 | 第四夜禮 4 Icky Eyeballs | D／D+500 | 施展時間 p57 | 開閉 p58、移植 p59 |
| p61–p73 | 第五夜禮 5 Singing Skulls | D／D+500 | 施展時間 p70 | 無 |
| p74–p84 | 第六夜禮 6 Corpses Caroling | C／C+1000 | 施展時間 p81 | 開閉 p82 |
| p85–p93 | 第七夜禮 7 Gobins Gobbling | C／C+1000 | 施展時間 p92 | 無 |
| p94–p104 | 第八夜禮 8 Marching Mutants | C／C+1000 | 施展時間 p102 | 開閉 p103 |
| p105–p115 | 第九夜禮 9 Werewolves Waiting | B／B+3000 | 施展時間 p113 | 無 |
| p116–p126 | 第十夜禮 10 Demons Dancing | B／B+3000 | 施展時間 p124 | 無 |
| p127–p136 | 第十一夜禮 11 Withches Withching | B／B+3000 | 施展時間 p135 | 無 |
| p137–p146 | 第十二夜禮 12 Ghosts a-Ghosting | A／A+6000 | 施展時間 p144 | 無 |
| p147–p155 | 第十三夜禮 13 Thirsty Vampires | A／A+6000 | 施展時間 p154 | 無 |

### 3. 其他原文段落

- p1 書名、p14 鬼械神名已入 `name`；p25「D 級：」等法術段前小標不另存（法術名稱內已含夜禮序與級價，`level` 欄亦有級別）。
- p15–p19 鬼械神全文與 REG §3 特性清單一致；p71–p72、p93 附屬原文與 draft 逐字不相異。
- 全書 D–A 無等級價、無能量池、無技能樹、無基本加成、無屬性欄：JSON 未加 `bonus`／`attributes`；`price`／`pool` 保持 null、`trees: []`、`special: null`。
- 「每級只贈一個專有法術、不贈通法、不贈甲冑、不可放棄特殊能力或鬼械神換更多法術」完整保留在 `prose`（p5）。「書本無等級價」是原文欄位缺省而非原文規則句，以 `price: null` 表達，不寫入玩家文字。

## 二、修改內容（對照初稿）

1. **summary 補回 p3 別名**：加入 `It is also called "The Gift Book of Halloween Ritual （《萬聖節禮書》） ".`，初稿漏此句。
2. **prose 補回 p20「法術：」導言**：置於全書規則（p5）與 D–A 法術名錄（p21–p24）之間，讓名錄有明確標題。
3. **levels D–A 移除誤併入的 p5 重複全文**：初稿把 p5 特殊規則在 D／C／B／A 四列各重覆一次；精修後各列嚴格為該級「X 級：…」段＋「效果：…」段（p6–7／p8–9／p10–11／p12–13），不含下一級、不含 p5。p5 仍完整保留在 `prose` 一次。
4. **levels S 清理**：`price` 由內部註記「缺級（原文無 S 級）」改為 `null`；`text` 由 p15 改為 `null`（p15 已屬鬼械神特性全文，且 S 級特性在渲染時會展開該特性全文，留在此處會在同一張 S 級卡內再重複一次）。`traits` 保留鬼械神條目，名稱與 `features` 完全相同；S 列僅作特性掛載，不虛構 S 級價格或等級段落。
5. **attachments 去重（取捨）**：移除與 `features` 鬼械神完全同名同文的第 1 項；`attachments` 保留「長矛與歌唱骷髏（一組）」「哥布爾（七個）」兩件。REG §4 的三件附屬仍全部可查：鬼械神在 `features`（並由 S 級特性引用展開），另兩件在 `attachments`。如此避免同頁鬼械神全文在 S 級特性卡、特性詳述、附屬區各出現一次的第三次重複。
6. 12 條法術的 text／effect／note／meta 經逐條核對**未發現錯誤或缺漏，未改動**；初稿原本就保留了原文全文而非 REG 摘要。
7. 其他：JSON 檔尾補換行（純格式）。

## 三、遺留取捨／疑點

- **S 級列**：原文沒有 S 級段落，現行 `text: null`、`price: null`；若下游要求各級 `text` 必須非空，建議把 S 列視為「無等級段落、僅特性引用」處理，不宜回填 p15（會重複），更不宜自造 S 級價。
- **鬼械神重複顯示**：本魚選擇「features 保留、attachments 移除同文第 1 項」。若下游驗收堅持 `attachments` 必須機械對應 REG §4 的 3 列，可把該條原樣加回；內容已在 features，不會遺失，但玩家頁會再重複一次鬼械神全文。
- **原文異文一律照錄、不更正**：p146 增幅作「更多的魔鬼印」「購 2 次」；p127 標題 `Withches Withching`；p85 標題 `Gobins Gobbling`；第三夜禮標題與 p21 的「棒球郞」等，均維持原字。REG §7 的疑點與內部說明完全沒有放入玩家文字。
- **名稱／meta 的排版正規化**：沿用轉檔器／REG 的既有慣例，英文與中文間多餘空白、括號前空白、meta 內「 / 」→「／」、`感知× 20 米`→`感知×20 米` 作排版清理；不改任何詞句、數值或原意。正文段落、效果、note 前綴皆照原文（含全半形、標點）。
- **`ref` 欄位**：依專案既有慣例保留 15 個 `ref` 作溯源欄（features 1、attachments 2、skills 12），它是結構性來源標記，不屬玩家文字欄位；既有 `_clean_internal_refs_scan.py` 的玩家可見欄位清單亦排除 `ref`。`render_resource.py` 會把 `ref` 以 `.ref` 小字渲染在標題右側；若驗收口徑把 `ref` 也算顯示文字，需再另行移除這 15 個 `ref`（內容不受影響）。
- 全文沒有「書本等級價」可補；未新增 `bonus`／`attributes`，因原書無此欄。

## 四、驗證紀錄

1. `python build/check_resource_json.py data/grimoire/grimoire_十三夜書.json` → **PASS**
   `{'name': '十三夜書', 'levels': 5, 'features': 1, 'skills': 12, 'attachments': 2, 'matrix': 0, 'prose': 1, 'children': 0, 'options': 0}`、`files 1 bad 0`、exit 0。
2. `python build/render_resource.py data/grimoire/grimoire_十三夜書.json` → **成功**
   `rendered D:\Codex\UHTRPG rulebook\reader\samples\grimoire_十三夜書.html 46022 chars`、exit 0。
3. 自查 regex `§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄`：
   - 對象：`summary`、`prose.text`、`levels` 的 `text`／`special`／`label`／`price`／`pick`／`gift`、`features` 的 `name`／`text`、`attachments` 的 `name`／`relation`／`text`、`skills` 的 `name`／`price`／`action`／`cost`／`range`／`area`／`target`／`duration`／`power`／`profession`／`components`／`keywords`／`opposed`／`text`／`effect`／`note` → **0 命中**。
   - 擴大掃「原文|原書|缺級|REG|待裁定|疑誤|自檢|段號|節錄|內部|§|pN」同批欄位 → **0 命中**。
   - `ref` 溯源欄另計，不在此玩家文字掃描範圍（見上節）。
4. 逐段覆蓋：另以程式比對 155 段，正文／效果／note／meta 都被 JSON 引用；未引用者僅為 p1 標題樣式、p14 標題空白正規化、p25 小標與各法術名稱的空白／全半形差異，無規則文字漏收。D–C–B–A 每列與原文段落逐字相等（正規化換行後），無多段、無少段。
