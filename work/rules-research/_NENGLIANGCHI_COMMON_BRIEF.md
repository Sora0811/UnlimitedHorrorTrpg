# 能量池批次共同指示（無 REG）— writers 必讀

根目錄：`D:\Codex\UHTRPG rulebook`。決策（用戶 2026-12-29 晚）：
- **能量池本身＝一頁介紹**（規則原文）；**其他效果／用法另外拆成技能卡**。
- **不擅自補價格**：原文不標價＝不能買（能量池規則）→ `price`/`oncePrice` 一律 null，不可依等級/同級行情推導、不可寫「通常價」、不可把別處價格搬來。

## 先讀
1. `work/rules-research/_NENGLIANGCHI_BATCHES.md`（名單；pilot 名單另給）
2. 既有 schema 範例：`data/jiyi/jiyi_止戈流.json`、`data/bloodline/bloodline_血族.json`、`data/jiyi/jiyi_仙風雲體術.json`
3. `build/check_resource_json.py`、`build/render_resource.py`

## 來源
- 原文：`sys.path.insert(0,'build'); import rule_digest as R; R.parse_blocks('資源/能量池/' + rel)`（**原文權威**；`R.parse_strays` 照收）
- md-v2：`md-v2/資源/能量池/<rel>.md` 只互證
- 無 REG；**不寫 ref**；notes `[]`。

## 輸出 JSON
- 路徑 `data/nengliangchi/<id>.json`（id/name/rel 見名單）。
- `type:"能量池"`；`source:"資源/能量池/"+rel`。
- 頂層：`schema,id,type,name,source,essence,prerequisite,oncePrice,summary,sections,notes`。
  - `essence`：原文有「本質：」才填；無→null（**不要**拿目錄分類當本質）。
  - `prerequisite`：原文有「前提／先決條件」欄或明示條件句才填；無→null。
  - `oncePrice`：頁首基礎價（如 元氣 `D+1000`、殺氣 `D+600`）才填；無→null；**禁止推導**。
  - `summary`：導言/介紹（無→""）。

## Sections 規則
- **本體頁（元氣、殺氣、劍氣、龍氣、浩然之氣、波紋功法、範、恥力、真元力、氣、法力、真氣、念力、星辰力、靈能、死氣之火、佛力、鬥氣、電磁力、靈能…）**：
  - `prose`：能量池規則本文——導言／基礎用法／恢復／限制／兼容／特殊規則；原文照錄；title 用原文小標（有 `##`/`###` 時）或結構性小標（「介紹」「基礎用法」「恢復」「限制」等，非玩家文字）。
  - `skills`：**可購買的用法/效果**各一張（元氣：自愈/附加/傳遞/賦予/放出/打消/爆發/補強/同調；浩然之氣：四神劍×4/三絕技×3；殺氣：收斂殺氣/不倒/殺意/化戾為氣；etc）：欄位 `name, level, price, branch, action, cost, dc, range, area, target, duration, text, effect, note, prerequisite, produces`（原文無→null）。
    - `price`：**原文有標價才填**（如 自愈 D+1000、打消 C+2000、四神劍 D+500）；原文沒標 → null。
    - `level`：原文有的等級字樣（D/C/B/A/S/AA…）；沒標→null。純文字頁內用法名+價格要語意切分（例 元氣「自愈：D+1000 利用元氣…」→ name=自愈, price=D+1000, text=後面原句；「增幅：」行接該用法之後，放 `effect` 原文並保留「增幅：」標籤）。
  - 純文字頁（無欄位標籤）的切法：照原文順序，將「用法名＋（價）＋說明句」切為一張 skill；規則/介紹/增幅/限制句留 prose 或該 skill 的 effect；**不要重排/改寫原文**；段落標題（若無原文）只作結構。
- **概述頁**（查克拉概述、魔力概述、精神力概述、道力概述、內力概述、妖力概述、靈力概述…）：`prose`（+ summary），多數 prose-only；若原文有可買用法（有價）才拆 skills。
- **技能／法術清單頁**（查克拉/忍術/*、精神力*級技能、魔力/法術列表/*、道力/*、靈力通用技能、妖力通用技能、內力心法/通用武學…）：照技藝 skills 格式（`## 名`；價格/動作/能耗/射程/目標/範圍/持續/描述/效果/增幅/關鍵字/專業/威力值/成分 → keywords/profession/power/components/opposed 等）；level 依原文（無→null）；price 原文有才填。
  - 清單頁若自帶頁首說明/規則（如 基礎道術通則）→ prose（title 用原文小標）。
- **不擅自補價格**（最重要）：原文沒寫價＝不能買，price null；不接受「同級技能 D+500」這種推定；`oncePrice` 同理。
- **鐵律**：玩家文字照原文（不改字/異體/錯字/標點/全半角/空白；只去欄位前綴；段內 CRLF→單空格；段間 `\n\n`）；不得含 `§`、`pN`、`待裁定`、`原文疑誤`、`原文無此欄`、`自檢`、`段號`、`節錄`、`REG`。

## 自檢
- `python build/check_resource_json.py` PASS、`render_resource.py` rendered
- 玩家 regex 0：`§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄`；ref 0；notes []
- 原文覆蓋表（blocks/strays 有去處）；玩家文字切段回查原文子串（CRLF 合併例外）
- skill 誤吃下一技能標題 0、meta 值對原文

## 報告
`work/rules-research/_NENGLIANGCHI_PILOT_report.md`（pilot）／`_NENGLIANGCHI_<E#>_report.md`（≤250 行）：每檔 sections 數、skills 數、prose 數、原文 blocks、未覆蓋段與理由、md-v2 差異、**手切決策**（純文字頁如何切：哪些句→prose、哪些→skill、增幅歸屬）、疑點、validation 一行。

## 範圍
只改/新增名單內 `data/nengliangchi/<id>.json`、`reader/samples/<id>.html`、報告、build script（`work/rules-research/_NENGLIANGCHI_<批次>_build.py`）。不改其他批次/scripts、不跑索引/站點腳本。最終回報短：`RESULT: ok`＋檔數/最重要疑點。
