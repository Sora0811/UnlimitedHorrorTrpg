# 能量池 E2 批次報告（10 檔）

日期：2026-12-30　writer：E2　根目錄：`D:\Codex\UHTRPG rulebook`
建檔腳本：`work/rules-research/_NENGLIANGCHI_E2_build.py`
來源一律為 `R.parse_blocks('資源/能量池/'+rel)`（原文權威）；`R.parse_strays` 照收；md-v2 只互證。
輸出：`data/nengliangchi/<id>.json` ×10、`reader/samples/<id>.html` ×10。

## 統計

| id | blocks | strays | sections | prose | skills | 備註 |
|---|---:|---:|---:|---:|---:|---|
| nengliangchi_土遁 | 83 | 0 | 1 | 0 | 5 | 頁首標題→skills title |
| nengliangchi_忍術 | 261 | 0 | 1 | 0 | 16 | 飛雷神含 LV1–5 |
| nengliangchi_忍術概述 | 4 | 0 | 1 | 1 | 0 | essence=魔幻本質 |
| nengliangchi_水遁 | 201 | 0 | 1 | 0 | 12 | |
| nengliangchi_火遁 | 128 | 0 | 1 | 0 | 7 | |
| nengliangchi_通靈術 | 200 | 0 | 1 | 0 | 7 | 頁首標題→skills title |
| nengliangchi_雷遁 | 111 | 0 | 1 | 0 | 7 | |
| nengliangchi_風遁 | 54 | 0 | 1 | 0 | 3 | 頁首標題→skills title |
| nengliangchi_八門遁甲 | 138 | 0 | 2 | 1 | 8 | summary=描述 |
| nengliangchi_死氣之火 | 277 | 1 | 7 | 3 | 30 | oncePrice 多級並列 |
| **合計** | **1457** | **1** | **17** | **5** | **95** | 未覆蓋 block 0、stray 0 |

所有檔頂層：`type:"能量池"`、`source:"資源/能量池/"+rel`、`notes:[]`、無 `ref`。
essence 僅忍術概述有原文「本質：魔幻本質」；其餘 null。prerequisite 皆 null（無「前提／先決條件」欄）。
oncePrice 僅死氣之火有頁首購買價；其餘 null。summary 僅八門遁甲（描述）、死氣之火（頁首導言＋描述）非空。

## 手切決策

1. **忍術系清單頁**（土遁、忍術、水遁、火遁、通靈術、雷遁、風遁、八門遁甲）
   - 每個「技能名」原文 block 開一張 skills item；`關鍵字→keywords`、`專業→profession`、
     `威力值→power`、`價格→price`、`動作→action`、`能耗/消耗→cost`、`成分→components`、
     `射程/距離→range`、`目標→target`、`範圍→area`、`持續→duration`、`描述→text`。
   - `效果`（及其後無標籤續段）→ effect；`增幅`、`升階`、`研發` 原文加在 effect 之後，
     **保留「增幅：」「升階：」「研發：」前綴**（比照 pilot 精神力 C 的增幅處理）。
   - `特殊`、`例`、`例子`、`本質`（飛雷神個別術）→ note，保留前綴；`被動`→ effect，保留前綴。
   - 技能內的資料表（水分身的本體、鐵臂蛤蟆／蛤蟆文太／蛤蟆健／蛤蟆廣／蛞蝓／猿魔的屬性與
     招式、蛤蟆三人衆等）無獨立標價，不另拆 skill，原文整段留在該 parent skill 的 effect/text。
   - 價格**原樣**保留 parse_blocks 抽出的空白（如 `火遁·豪火球之術` 的 `D+ 5 00`、
     `水遁・霧隱術` 的 `C + 10 00`、`雷遁護體` 的 `B + 3 000`、`飛雷神之術` 的 `A + 4 000`），
     只用去空白後的前綴推 `level`（不做價格正規化）。
   - 升階/研發/增幅行有多條者全部按原文順序併入該 skill 的 effect。
2. **飛雷神之術的 LV1–LV5**（忍術）：原文在「研發：」後以 `LV1／價格：14 XP／動作／效果` 分列；
   一旦進入「研發：」即把該 skill 剩餘 block 原樣當段落收進 effect（含 LV 標題、XP 價格、動作、
   效果），避免 LV 內的重複「價格／動作／效果」標籤蓋掉主術欄位。
3. **螺旋丸**：`研發：` 後有「風遁・螺旋手裏劍：…」「仙法・螺旋手裏劍：…」兩個具名子研發；
   無標籤、無獨立價格，照原文作 effect 續段（不改字、不另立 skill）。
4. **忍術概述**：block1「忍術」→ prose title；block2「本質：魔幻本質」→ 頂層 essence；
   block3–4（查克拉能耗、請注意施法檢定規則）→ 單一 prose，title「忍術」。summary 空。
5. **八門遁甲**：block1 標題→skills title「八門遁甲」；block2「描述」去前綴→ summary；
   block3「特殊：本能力所有皆爲自由動作開啓…」去前綴→ prose「特殊」；
   第一門～第八門各一 skill，description 的「開門／休門…」等全在 text。
   原文無「D/C/B/A 級」字樣，level 取價格前綴原樣（DD、CC、BB、AA）。
6. **死氣之火本體頁**
   - block1（頁首標題行＋「死氣之火是一個東西方通用能量池」）＋block3「描述」去前綴→ summary
     （比照 pilot 查克拉概述把頁首標題行收進 summary 的作法）。
   - block2「購買死氣之火的 價格爲：D+500，C+1000，B+2000，A+4000」→ oncePrice
     `D+500，C+1000，B+2000，A+4000`（原樣多級並列）。
   - block4–12（能量池大小、屬性選擇、多重購買、技能疊加成長、戒指媒介、覺悟、硬度、上限）
     → prose「死氣之火規則」；唯一 stray（錨段 block 11 之後「你每次消耗的死氣之火不能超過…」）
     按原文順序緊接 block11 之後，仍屬同一 prose。
   - block13「死氣之火的基礎用法：…」、block14「死氣之火的恢復：…」→ 各一 prose，前綴變 title。
   - block15/85/150/203「D/C/B/A 級死氣之火」→ 各成 skills section title；
     每級七屬（大空、嵐、雨、雷、晴、霧、雲）各一 skill，level 取該級（D/C/B/A），
     **price 一律 null**（原文未對單一用法標價；該頁價格只屬於能量池本體購買）。
   - A 級雷之火原文另立兩個具名子能力「電磁屏障」「雷之角」：拆為獨立 skills item
     （level A、price null），雷之火本體（block241–242）保留其「雷之火：…」導言與被動。
   - B 級雲之火原始 block201 是「名稱＋能耗／動作／…」同一 block 多行；按原始行解析，
     `能耗：5點死氣之火+x` 等欄位照錄。
7. 標題 block（土遁、風遁、通靈之術、八門遁甲）不作正文重複，只用為 skills section title；
   coverage 標為 `section title`。

## 原文覆蓋表（block 範圍→去處；逐 block 級覆蓋由 build 的 `assert_covered()` 保證）

```
## nengliangchi_土遁 blocks 83 strays 0
1→section title | 2–19→skill:土遁・土流大河 | 20–34→skill:土遁・心中斬首之術 | 35–49→skill:土遁・土流壁 | 50–67→skill:土遁・土龍彈 | 68–83→skill:土遁・黃泉沼
## nengliangchi_忍術 blocks 261 strays 0
1–17→skill:封火法印 | 18–32→skill:變化術 | 33–46→skill:分身術 | 47–58→skill:倍化之術 | 59–75→skill:忍法・爪合 | 76–87→skill:忍法 - 創造再生 | 88–98→skill:醫療忍術 | 99–110→skill:定身術 | 111–126→skill:五行封印/解印 | 127–139→skill:舌齒黏酸 | 140–152→skill:封邪法印 | 153–172→skill:四象封印 | 173–185→skill:幻龍九封盡 | 186–198→skill:大蛇丸流替身術 | 199–214→skill:螺旋丸 | 215–261→skill:飛雷神之術
## nengliangchi_忍術概述 blocks 4 strays 0
1→prose title | 2→essence | 3–4→prose
## nengliangchi_水遁 blocks 201 strays 0
1–18→skill:水遁・水鮫彈之術 | 19–35→skill:水遁 - 水飴拿原 | 36–48→skill:水遁・鐵炮彈 | 49–73→skill:水遁・水分身 | 74–89→skill:水遁・霧隱術 | 90–103→skill:水遁 - 豪水腕之術 | 104–119→skill:水遁・水陣壁 | 120–133→skill:水遁 - 水牢之術 | 134–150→skill:水遁・爆水衝波 | 151–168→skill:水遁・水龍彈 | 169–185→skill:水遁・大鮫彈之術 | 186–201→skill:水遁・大瀑布之術
## nengliangchi_火遁 blocks 128 strays 0
1–20→skill:火遁·豪火球之術 | 21–39→skill:火遁·鳳仙火之術 | 40–51→skill:火遁·蛤蟆油焰彈 | 52–71→skill:火遁·龍火之術 | 72–88→skill:火遁·頭刻苦 | 89–110→skill:火遁·火龍炎彈 | 111–128→skill:火遁．豪火滅卻
## nengliangchi_通靈術 blocks 200 strays 0
1→section title | 2–26→skill:鐵臂蛤蟆 | 27–44→skill:蛤蟆嘴束縛術 | 45–75→skill:通靈術・蛤蟆文太 | 76–105→skill:通靈術・蛤蟆健 | 106–134→skill:通靈術・蛤蟆廣 | 135–167→skill:通靈術・蛞蝓 | 168–200→skill:通靈術・猿魔
## nengliangchi_雷遁 blocks 111 strays 0
1–15→skill:千鳥千本 | 16–31→skill:雷遁·黑斑差 | 32–47→skill:雷遁·僞暗 | 48–62→skill:忍體術 - 雷遁護體 | 63–77→skill:雷遁 - 千鳥 | 78–93→skill:雷遁·千鳥流 | 94–111→skill:雷遁-麒麟
## nengliangchi_風遁 blocks 54 strays 0
1→section title | 2–17→skill:風遁・真空玉 | 18–37→skill:風遁・鐮鼬 | 38–54→skill:風遁・壓害
## nengliangchi_八門遁甲 blocks 138 strays 0
1→section title | 2→summary | 3→prose:特殊 | 4–15→skill:第一門 | 16–27→skill:第二門 | 28–41→skill:第三門 | 42–56→skill:第四門 | 57–71→skill:第五門 | 72–90→skill:第六門 | 91–113→skill:第七門 | 114–138→skill:第八門
## nengliangchi_死氣之火 blocks 277 strays 1
1→summary | 2→oncePrice | 3→summary | 4–12→prose:死氣之火規則 | 13→prose:死氣之火的基礎用法 | 14→prose:死氣之火的恢復 | 15→level heading | 16–25→skill:D:大空之火 | 26–35→skill:D:嵐之火 | 36–44→skill:D:雨之火 | 45–54→skill:D:晴之火 | 55–64→skill:D:雷之火 | 65–74→skill:D:霧之火 | 75–84→skill:D:雲之火 | 85→level heading | 86–94→skill:C:大空之火 | 95–102→skill:C:嵐之火 | 103–111→skill:C:雨之火 | 112–121→skill:C:晴之火 | 122–131→skill:C:雷之火 | 132–140→skill:C:霧之火 | 141–149→skill:C:雲之火 | 150→level heading | 151–159→skill:B:大空之火 | 160–167→skill:B:嵐之火 | 168–176→skill:B:雨之火 | 177–184→skill:B:晴之火 | 185–191→skill:B:雷之火 | 192–200→skill:B:霧之火 | 201–202→skill:B:雲之火 | 203→level heading | 204–215→skill:A:大空之火 | 216–224→skill:A:嵐之火 | 225–231→skill:A:雨之火 | 232–240→skill:A:晴之火 | 241–242→skill:A:雷之火 | 243–253→skill:A:電磁屏障 | 254–263→skill:A:雷之角 | 264–271→skill:A:霧之火 | 272–277→skill:A:雲之火 | stray1→prose:死氣之火規則
```

未覆蓋段：無。stray：死氣之火 1 段，已收進「死氣之火規則」prose，位置在 block11 之後。

## md-v2 差異（只互證，未回寫）

- md-v2 由渲染器正規化價格與數字周圍空白：`A + 4 000`→`A+4000`、`C + 10 00`→`C+1000`、
  `D+ 5 00`→`D+500`；本批 JSON 的 price/meta 保留 parse_blocks 原樣（只去欄位前綴）。
- md-v2 把技法資料表（水分身、鐵臂蛤蟆、蛤蟆文太…）與 LV1–LV5 拆成 `##` 小標；
  本批 JSON 依「一個原文技能名一張 skill」原則，資料表與 LV 子段留在 parent skill 的
  effect/text（無獨立價格，不另立可買技能）。
- md-v2 的死氣之火把 stray 規則併進「特殊的是」段落；JSON 依原文錨段（block11 之後）放在
  「死氣之火規則」內，順序與 md-v2 一致。
- md-v2 死氣之火頁首把「購買死氣之火的 價格爲」拆成小標＋價格行；JSON 把價格放 oncePrice，
  導言/描述放 summary。
- md-v2 將八門遁甲標題、忍術概述的「忍術」等作 `#` 標題；JSON 僅作 section title 或 prose title。
- 其餘文字 md-v2 與 parse_blocks 一致（差異僅上述結構化與空白正規化）。

## 疑點

1. **死氣之火 oncePrice 為多級並列字串**：原文 `購買死氣之火的 價格爲：D+500，C+1000，B+2000，A+4000`，
   非單一基礎價；本批照原文填 `oncePrice:"D+500，C+1000，B+2000，A+4000"`。
   若上層 schema 只接受單一價格，需統一改為 null 或另行設計；單一用法 skills 的 `price` 均已依指示為 null。
2. **雷遁・千鳥千本 原文關鍵字為【風】**（不是【雷】）；照原文保留，未改成【雷】。
3. **八門遁甲層級**：原文無 D/C/B/A 級字樣，僅價格前綴 `D+500／DD+1000／C+1500／CC+2000／
   B+3000／BB+4000／A+6000／AA+8000`；level 依價格前綴原樣填 D／DD／C／CC／B／BB／A／AA。
   若 schema 要單字母等級，需要統一口徑。
4. **死氣之火 A 級雷之火**：原文「雷之火：…分別爲電磁屏障和雷之角技能」後列出兩個完整子能力；
   本批拆為 雷之火＋電磁屏障＋雷之角 三張 skill（皆 level A、price null）。若希望子能力只留在
   雷之火 effect 內，可再調整。
5. **死氣之火 summary 開頭**：block1 原文含標題行，故 summary 為「死氣之火 死氣之火是一個東西方通用
   能量池\n\n死氣之火是指…」；與 pilot 查克拉概述同樣保留頁首標題行。若不想要重複的頁名可再議。
6. **原文價格空白**：`D+ 5 00`、`C + 10 00`、`B + 3 000`、`A + 4 000`、`價格： 2 8 XP` 等均原樣保留；
   只以去空白後前綴配 level（不做數字正規化）。
7. **土遁／風遁／通靈術頁首標題 block** 只作為 skills section title，未再生成 prose；
   `通靈術` 頁首原文為「通靈之術」，section title 用原文「通靈之術」。
8. **忍術概述** summary 為空，規則本文（含「請注意：」）放 prose title「忍術」；essence 取原文
   「本質：魔幻本質」。若概述頁慣例要 summary 收一行導言，可再調整。
9. **skill 誤吃檢查**：以「技能名原文 block 為邊界」構造，95 張 skill 全部以原文名稱行起頭；
   來源正文中正常提及他技名（如蛤蟆文太 effect 的「蛤蟆三人衆：…蛤蟆廣與…蛤蟆健」）不算誤吃。
   audit 檢查下一 skill 標題不成為上一 skill 任一欄的整段，結果 0。

## Validation

- `python work/rules-research/_NENGLIANGCHI_E2_build.py`：10 檔全 built；`assert_covered()` 通過
  （1457 blocks＋1 stray 全有去處）、玩家 regex 0、ref 0、`notes==[]`、所有玩家文字切段子串回查原文通過、
  meta 值對原文、skill 誤吃 0。
- `python build/check_resource_json.py <10 檔>`：`files 10 bad 0`（逐檔 PASS）。
- `python build/render_resource.py <10 檔>`：10 檔全部 rendered（reader/samples/<id>.html）。
- 另以獨立腳本掃 10 檔 JSON：BAD regex（§／pN／待裁定／原文疑誤／原文無此欄／自檢／段號／節錄／REG）
  命中 0、`"ref"` 出現 0、notes 皆 []、skills 合計 95。
- 未改 scripts／其他批次；未跑索引、站點腳本；只新增 10 JSON、10 samples、本報告與 E2 build script。
