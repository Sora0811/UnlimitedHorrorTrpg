# 能量池 R2 獨立覆核報告 — RE2（E3 11 檔＋E4 12 檔）

日期：2026-12-30　覆核者：RE2（獨立於 E3/E4 writer）
範圍：`data/nengliangchi/` 的 E3 11 檔（氣、法力、波紋功法、浩然之氣、犯二能量、真元力、真氣、範、精神力A級以上技能、精神力B級技能、精神力D級技能；**不含**精神力C級技能）＋E4 12 檔（精神力概述、五靈仙術、伏魔真訣、基礎道術、文策、清微八陣劍、禾山經、符咒之術、道力概述、道士、電磁力、殺意之波動），共 23 檔。
原文權威：`build/rule_digest.py` 的 `parse_blocks('資源/能量池/'+rel)`＋`parse_strays`（本範圍 strays 0）；md-v2 僅供互證。

## 1. 方法（自己的腳本）

- 自寫 `work/rules-research/_NENGLIANGCHI_RE2_audit.py`（輸出 `_NENGLIANGCHI_RE2_audit.txt`），全量重跑 23 檔：
  - 結構：schema/type/source/id、top-level keys、notes=[]、`"ref"` 0、玩家 regex（`§|p\d|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG`）。
  - 保真：每個玩家欄位逐段（去欄位前綴、段內空白/CRLF 正規化）必須是原文（blocks＋strays）子串；name/title 另列結構性例外。
  - 覆蓋：逐 block 逐行（去標籤前綴、去尾冒號）回查 JSON 全部字串，列出未覆蓋行。
  - 價格：所有非 null price/oncePrice 必須能在原文找到；skill 另做「名稱 block 起至下一 skill 名稱 block」區段內「價格：」比對（逐張）。
  - skill 誤吃下一標題：檢查 text/effect/note 是否有整行等於其他 skill 名稱；另檢查跨 skill 名稱出現。
- `python build/check_resource_json.py` ×23、`python build/render_resource.py` ×23。

## 2. 逐檔結果（全部 PASS）

| id | blocks | strays | sections | prose | skills | 覆核 |
|---|---:|---:|---:|---:|---:|---|
| 氣 | 9 | 0 | 3 | 3 | 0 | PASS |
| 法力 | 11 | 0 | 3 | 3 | 0 | PASS |
| 波紋功法 | 39 | 0 | 7 | 4 | 10 | PASS |
| 浩然之氣 | 2 | 0 | 6 | 5 | 7 | PASS |
| 犯二能量 | 19 | 0 | 3 | 3 | 0 | PASS |
| 真元力 | 17 | 0 | 3 | 3 | 0 | PASS |
| 真氣 | 9 | 0 | 3 | 3 | 0 | PASS |
| 範 | 67 | 0 | 5 | 5 | 0 | PASS |
| 精神力A級以上技能 | 32 | 0 | 1 | 0 | 2 | PASS |
| 精神力B級技能 | 197 | 0 | 1 | 0 | 13 | PASS |
| 精神力D級技能 | 105 | 0 | 1 | 0 | 8 | PASS |
| 精神力概述 | 20 | 0 | 2 | 2 | 0 | PASS |
| 五靈仙術 | 323 | 0 | 6 | 1 | 30 | PASS |
| 伏魔真訣 | 339 | 0 | 2 | 1 | 25 | PASS |
| 基礎道術 | 370 | 0 | 9 | 5 | 36 | PASS |
| 文策 | 21 | 0 | 2 | 1 | 2 | PASS |
| 清微八陣劍 | 25 | 0 | 2 | 1 | 8 | PASS |
| 禾山經 | 187 | 0 | 2 | 1 | 11 | PASS |
| 符咒之術 | 122 | 0 | 2 | 1 | 16 | PASS |
| 道力概述 | 18 | 0 | 1 | 1 | 0 | PASS |
| 道士 | 414 | 0 | 5 | 2 | 22 | PASS |
| 電磁力 | 79 | 0 | 1 | 0 | 17 | PASS |
| 殺意之波動 | 81 | 0 | 2 | 1 | 7 | PASS |
| **合計** | **2506** | **0** | **72** | **46** | **214** | **23/23 PASS** |

- `check_resource_json.py`：files 23 / bad 0。`render_resource.py`：rendered 23（samples 已更新；玩家 regex 掃描 samples 也 0）。
- 保真：玩家欄位逐段子串回查 0 失敗；覆蓋：2506 blocks 全有去處（僅下述結構性切分例外）；notes [] 23/23、ref 0、regex 0。
- skill 誤吃下一技能標題：0（無整行誤收；跨名稱出現皆為原文文意引用，已逐一核對）。
- price null 的 skill 共 19 張（波紋 7＋電磁力 12），其餘 195 張非 null 價皆在原文找到對應（逐張比對「價格：」標籤或該頁共用價句）。

## 3. 問題

### 3.1 已修（1 件，最小修改）

1. **範：頁首標語「強者專用特殊能量」在 JSON 遺失。**
   - 原文 p1＝`強者專用特殊能量 範 B+5000`；JSON 原本只用 name=`範`、oncePrice=`B+5000`，標語無去處（覆蓋檢查抓到）。
   - 修法：`summary` 改為 `強者專用特殊能量\n\n進行本強化後，你獲得了特殊能量池・範`（原文 p1 標語＋原 p3 summary，皆原文照錄；比照同批「恥力」頁首標語置 summary 的做法）。其餘欄位未動。
   - 重跑：check PASS、render rendered、audit 0 hard issue。**源頭提醒**：`work/rules-research/_NENGLIANGCHI_E3_build.py` 的 `build_fan()` 仍用 `summary = pg.b(3)`；若重跑該 build script 會再覆蓋此修正，建議 writer/上層同步（本次依範圍未改批次 build script）。

### 3.2 未修（結構性例外，非玩家規則文字）

- **電磁力 p1**：`強者境界 ( 補完中）`。`強者境界` 已作 section title，`( 補完中）` 是頁面狀態註記，未收入 JSON（列為結構性 title 例外）。若上層要求逐字保留頁首註記，可併入 summary。
- **波紋功法 p1/name**：原文頁首為 `波紋功 D+2000`，批次名單／id 用「波紋功法」；「波紋功」是 name 前綴，價 D+2000 已入 oncePrice，無其他文字遺失。
- **名稱＋價格同一行的切分**：殺意之波動 p1、浩然之氣 p1、範 p1、禾山經 p96（價與 note 跨 CRLF 分行）皆因分欄而無法整行連續回查，內容均已收入。
- **結構性小標**：各檔「介紹」「恢復」「基礎用法」「D 級道術清單」「九字印通則」「殺意之波動技能」等為 writer 結構標題，非原文句子（brief 允許 title 例外）。

### 3.3 疑義（未改，供上層裁量）

1. **波紋功法組合價**（最重要）：p14「波紋能力，投入 C+2000 可以選擇 2 個：」是六招的整組價；JSON 六招 price=null、level=C，整組規則留 prose。p32「高級波紋能力，每個價值 C+2000 ：」→ 高級三招逐招 price=C+2000、level=C。我認為符合「不擅自補價」：六招無單招價、高級逐招明標。若上層要六招也記 C+2000 或把 level 改 null，請統一裁決。
2. **清微八陣劍卦象**：p15「免費獲得兩種，剩下的每個需要花費 1XP 購買」；JSON 8 張卦象一律 price=1XP、level=null，免費二招規則留 prose。1XP 是加購價不是每張一律收費；此為數量折扣情形，已在 prose 保留原文。
3. **五靈仙術順序價**：原文 b14–19「第一個 D+500／第二個 DD+1000／第三個 C+2000／第四個 CC+3000／第五個 B+4500／第六個 BB+6000」，JSON 依每系 6 招原順序填入（level 取價字頭 DD/CC/BB 等）。屬原文明列價目映射，非同級行情推測；若認為「第 N 個」不可對應到卡，可改全 null。
4. **電磁力非標準價字串**：`500`、`D600`、`同 C 級血統`、`B+4000`、`S+22000` 照原文保留；12 張子能力只有「等級數*6／*9」XP 公式，無固定價 → null（level 亦 null）。
5. **道士 essence**：頂層 essence=null；頁內 b21、b145 兩處「本質：魔幻本質」屬「道門九字真言」「九字印」子節，不是全頁本質，未提升為頂層（原文仍在 prose）。
6. **符咒之術 XP 替代價**：oncePrice=`D+1500 或 15XP`、各卡 price 如 `D+500 或 6XP`，保留原文全文，level 取價字頭（D/C）。未拆成純點數價。
7. **禾山經名稱差異**：法器列表「七殺元神」與詳述「名稱：七元殺神」不一致；JSON 依詳述建卡「七元殺神」，原文差異保留（未改字）。
8. **基礎道術映魂**：位於 B 級段（`B 級道術：均爲 B+2000`），卡內明寫 `價格：C+1000`；JSON 取 C+1000、level=C，仍在 B 級清單。依卡內明價，未自創 B+2000。
9. **道士九字印**：`分類：概念武裝` 共 45 處，JSON 中 45 處全數保留於 effect（原文 count=45）；未另造 items/attachments。
10. **電磁力 12 張子能力／道士階段內子項**：皆無獨立標價購買句，保留於父卡 text/effect，未補價、未拆卡。

## 4. 高風險抽驗結論

- **波紋功法**：六招（關節控制法、青緑/銀色/緋色波紋疾走、波紋養生法、波紋保存）price null、level C；高級三招（山吹色波紋疾走、治 愈法、生物控制法）price C+2000、level C；紫色波紋疾走價/級皆 null。價格歸屬與 p14/p32 原文一致；「治 愈法」原空格照錄。
- **浩然之氣**：7 張（四神劍×4＋三絕技×3）各 price D+500、level D；四神劍 prerequisite 依 p2 各「先決條件：」原文（擁有浩然之氣／前招名），三絕技無先決→null；各「特殊：」行入 note，原文多行特殊照序保留；oncePrice D+1000 與 p1 相符。
- **犯二能量**：oncePrice C+2000（p1）；p3「關鍵屬性是風度 + 決心」與 p5「不被視作能量池，也沒有關鍵屬性」兩句矛盾原文皆保留於 prose，未裁改。
- **道士**：414 blocks、45 個「分類：概念武裝」全數保留；4 階段＋九字真言 9＋九字印 9＝22 skills；階段價 D+800/C+1600/B+3200/A+11000 與 p1/7/11/15 相符；九字印 D+500 與 b149「每個九字印的購買價格皆爲 D+500」相符。
- **基礎道術**：36 skills；D/C/B/A 各級 11/10/9/6，與 b2/139/224/314「均爲 D+500/C+1000/B+2000/A+4000」相符；映魂取卡內 C+1000（見疑義 8）。
- **伏魔真訣**：25 skills，逐張價格與「價格：」標籤相符（D+500 起，C+1000/C+2000，B+2000/B+3000，A+6000/A+8000）；oncePrice D+1000；「清心咒符籙」仍留 prose 未造無價卡；「太 極」原空格照錄。
- **符咒之術**：16 skills；oncePrice D+1500 或 15XP；逐張含 XP 替代價照原文（開天眼。D+500 或 6XP …）；名稱句末「。」照錄。
- **五靈仙術**：5 系×6＝30 skills；價格依 b14–19 順序價逐系映射，無等級行情推測。
- **清微八陣劍**：oncePrice D+1000、essence 魔幻本質、prereq 擁有道力；8 卦 price=1XP、level null（見疑義 2）。
- **電磁力**：17 skills（5 階段＋12 子能力）；階段價照原文，子能力 null；summary b2–6 無遺漏，`( 補完中）` 見 §3.2。

## 5. 驗證（本次重跑）

- `python -X utf8 work/rules-research/_NENGLIANGCHI_RE2_audit.py` → files 23、blocks 2506、strays 0、sections 72、prose 46、skills 214、**hard issues 0**；remaining flags 全為 §3.2 結構性 soft note。
- `python -X utf8 build/check_resource_json.py <23 files>` → **PASS 23 / files 23 bad 0**。
- `python -X utf8 build/render_resource.py <23 files>` → **rendered 23**（samples 已更新）。
- 玩家 regex（含 REG、§、pN、待裁定、原文疑誤、原文無此欄、自檢、段號、節錄）：JSON 0、samples 0；`"ref"` 0；notes [] 23/23。
- 僅修改：`data/nengliangchi/nengliangchi_範.json`、其 rendered sample、本報告、`_NENGLIANGCHI_RE2_audit.py/.txt`；未改其他批次／scripts／未跑索引或站點腳本；probe 臨時檔已清掉。
