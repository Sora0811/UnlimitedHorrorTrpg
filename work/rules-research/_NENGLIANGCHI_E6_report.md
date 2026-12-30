# 能量池 E6 批次報告（6 檔）

日期：2026-12-30　writer：E6　根目錄：`D:\Codex\UHTRPG rulebook`
建檔腳本：`work/rules-research/_NENGLIANGCHI_E6_build.py`
來源一律為 `R.parse_blocks('資源/能量池/'+rel)`（原文權威）；`R.parse_strays` 照收；md-v2 只互證。
輸出：`data/nengliangchi/<id>.json` ×6、`reader/samples/<id>.html` ×6。

## 統計

| id | blocks | strays | sections | prose | skills | 備註 |
|---|---:|---:|---:|---:|---:|---|
| nengliangchi_通用C級法術 | 970 | 0 | 1 | 0 | 55 | 54×C+1000＋1×D+500（精準） |
| nengliangchi_通用D級法術 | 1054 | 0 | 1 | 0 | 65 | 全 D+500 |
| nengliangchi_零級法術補充包 | 229 | 0 | 2 | 1 | 14 | oncePrice=300+3XP（補充包價） |
| nengliangchi_魔力概述 | 9 | 3 | 4 | 4 | 0 | 3 strays 已併回 summary／title |
| nengliangchi_魔法力體質 | 9 | 0 | 2 | 2 | 0 | oncePrice=D+500 |
| nengliangchi_龍氣 | 16 | 0 | 4 | 4 | 0 | summary=導言 |
| **合計** | **2287** | **3** | **14** | **11** | **134** | 未覆蓋 block 0、stray 0 |

所有檔頂層：`type:"能量池"`、`source:"資源/能量池/"+rel`、`notes:[]`、無 `ref`。
`essence` 全部 null（原文本頁無法本質欄）；`prerequisite` 全部 null（無「前提／先決條件」欄；魔法力體質的要求表屬法術學習條件，見疑點）。
`oncePrice` 僅零級法術補充包 `300+3XP`、魔法力體質 `D+500`；其餘 null。
`summary` 非空：零級法術補充包（導言 2 段）、魔力概述（導言＋關鍵屬性）、龍氣（導言）；C/D、魔法力體質 summary 為空。

## 手切決策

1. **通用 C／D 級法術清單（55／65 張）**
   - 技能名偵測：第一行非欄位、下一個 block 首行是 `關鍵字/關鍵詞/專業/威力值/價格/等級`，即視為新法術。
     操控風相原文把「操控風相」與關鍵詞／專業／威力值塞在同一個 block，已按首行辨識為獨立 skill；
     操控風相、操控水位都因此沒有落在常規「名稱單獨成 block」格式，仍由同一規則辨識。偵測數 55／65 與價格欄位數 55／65 相符。
   - 欄位：`關鍵字/關鍵詞→keywords`、`專業→profession`、`威力值→power`、`價格→price`、
     `動作→action`、`能耗/消耗→cost`、`成分/成份→components`、`射程→range`、`目標→target`、
     `範圍/影響區域→area`、`持續→duration`、`描述→text`、`效果→effect`、`等級→level`。
   - `效果`（含其後無標籤續段）→ effect；`增幅`、`升階`、`研發`、原文誤字「升級」→ effect，
     **保留「增幅：」「升階：」「升級：」「研發：」前綴**，依原文順序合併。
   - `特殊`、`注` → note，保留前綴（暗夜之型／操控水位「特殊」；D 的兩處「注」）。
   - 同一 block 多標籤（操控風相關鍵詞／專業／威力值、動作／能耗、影響區域／持續／描述／效果）逐行切分，不丟行。
   - **5 個法術原文「持續：…」後直接接效果本文而沒有「效果：」前綴**：C 操控水位、D 提升抗力；
     這些未標籤段一律歸 effect，不誤掛 duration。
   - `價格` 原樣照錄（C+1000、D+500，未正規化空白）；`level` 依原文「等級」欄，無則依價格前綴推得。
     C 頁的「精準」原文即 `D+500`、威力值 2，level 取 D，不改為 C。
   - 「心靈視界」原始 block 為 `描述：效果：你在魔眼中…`：只去「描述：」欄位前綴，text 保留原文的「效果：…」字樣。
   - 升階／研發中出現的新子能力（無獨立價格）全留在該法術 effect，不另拆 skill。
2. **零級法術補充包**
   - block 2–3 為頁首導言 → summary；block 4 `價格：300+3XP` → oncePrice（**這是補充包本身的價格，不是任何零級法術的價格**）。
   - block 5–12（解鎖、法術卡內容、施法者職能、無職能者施放次數、自選施法屬性技能、不可升階）→ 單一 prose「零級法術補充包」。
   - block 13 `零級通用法術：` → skills section title「零級通用法術」。
   - block 14–229 共 14 個零級法術（偵測魔法／信仰／惡意／毒素／美食、火花、霜花、法師之手／口／弓、
     戲法、小刀、記憶、健足）各一 skill；`等級：無支線` → level「無支線」，`威力值：0` → power「0」；
     **14 張全部 price=null**（原文未逐法術標價）。原文無 `專業` 者 profession=null。
   - 戲法的 6 項子效果（念動／清潔／污染／修補／調節／加工）原文無標籤，全留在 effect。
3. **魔力概述（prose-only）**
   - 頁首標題 block1「魔力」→ section title；block2 + stray1 + stray2 → summary
     （「魔力的關鍵屬性爲智力 +感知。」：兩個 stray 為原文換行，依「段內換行合併單空格」以空格接回）。
   - stray3「魔力的基礎用法：」→ prose title；block3 為本文。
   - block4 `魔法能量波動包括：魔法的施展…` → 去掉標題性前綴「魔法能量波動包括：」，prose title「魔法能量波動包括」，text 為後文（比照 md-v2）。
   - block5「魔力的恢復：」→ prose title；block6–8 → 同一 prose。
   - block9「可選規則：…」原文為完整段落，保留整段（含「可選規則：」前綴）作 prose「可選規則」，不改字。
4. **魔法力體質（prose-only）**
   - block1 title；block2 `價格：D+500` → oncePrice；block3–4 → prose「介紹」；block5–9 五個法術等級的屬性門檻 → prose「法術等級要求」。
   - 無獨立「可買用法」與價格欄 → 不建 skills；`prerequisite` 留 null（理由見疑點）。
5. **龍氣（prose-only）**
   - block1「龍氣：」→ prose title「龍氣」；block2 → summary；
   - block3–4（池大小、東方通用能量池）→ prose「龍氣池」；
   - block5 `龍氣的基礎用法：…` → 去前綴作 prose「龍氣的基礎用法」；
   - block6–13（吞噬其他能量池、解除原限制、招式消耗改龍氣、符合／不符合相容條件、不可降低消耗）→ prose「龍氣的特性」；
   - block14「龍氣的恢復：」→ prose title；block15–16 → prose「龍氣的恢復」。全文無價格、無可買用法 → 無 skills、oncePrice=null。

## 原文覆蓋表

```
## nengliangchi_通用C級法術 blocks 970 strays 0
1–17→skill:惡魔倒影 | 18–39→skill:暗夜之型 | 40–56→skill:大地束縛 | 57–73→skill:智慧恩賜 | 74–92→skill:暴風雪 | 93–114→skill:冰牆術 | 115–121→skill:操控風相 | 122–138→skill:操控水位 | 139–156→skill:熾焰法球 | 157–172→skill:衝擊之潮 | 173–194→skill:觸手召喚術 | 195–208→skill:刺目光箭 | 209–227→skill:地動術 | 228–240→skill:定身 | 241–255→skill:防護遠程攻擊 | 256–269→skill:廢酸溶解 | 270–288→skill:飛行術 | 289–310→skill:過去視 | 311–324→skill:喚潮之佑 | 325–342→skill:火牆術 | 343–359→skill:火球術 | 360–376→skill:劍刃障壁 | 377–391→skill:加速術 | 392–410→skill:極冰射線 | 411–428→skill:鏡槍水箭 | 429–446→skill:狂戰士之魂 | 447–464→skill:朦朧術 | 465–477→skill:能量護罩 | 478–504→skill:普里米爾鍊金術 | 505–522→skill:氣體凝結術 | 523–538→skill:銳鋒術 | 539–557→skill:死黑天使 | 558–576→skill:傷痛抑制 | 577–592→skill:閃爍 | 593–613→skill:生命賦予 | 614–625→skill:聖域術 | 626–642→skill:審判烙印 | 643–659→skill:時間魔術 | 660–684→skill:使魔使役 | 685–701→skill:衰敗術 | 702–716→skill:物理盾 | 717–739→skill:翔空星道 | 740–758→skill:心靈視界 | 759–777→skill:陽炎炮 | 778–795→skill:遙視術 | 796–815→skill:隱形 | 816–831→skill:意識感應場 | 832–852→skill:召雷術 | 853–868→skill:灼燒射線 | 869–889→skill:鐳石術 | 890–905→skill:山崩地裂 | 906–922→skill:地震間斷面 | 923–937→skill:踏浪而行 | 938–954→skill:透光奇點 | 955–970→skill:精準
## nengliangchi_通用D級法術 blocks 1054 strays 0
1–15→skill:變巨術 | 16–37→skill:鏡影術 | 38–57→skill:表面性質改變 | 58–84→skill:操控幻影 | 85–99→skill:大地之力 | 100–114→skill:導向射擊 | 115–127→skill:凍寒金屬 | 128–144→skill:防護法術 | 145–157→skill:法師護甲 | 158–172→skill:法師之冰 | 173–189→skill:通曉語言 | 190–203→skill:作戰智慧 | 204–216→skill:縮小術 | 217–232→skill:能量保護 | 233–249→skill:羣體防護環境 | 250–265→skill:法師之電 | 266–281→skill:法師之火 | 282–296→skill:風行術 | 297–312→skill:光之屏障 | 313–327→skill:寒冰閃耀 | 328–344→skill:喚醒靈性 | 345–362→skill:護盾 | 363–375→skill:槲寄生詛咒 | 376–391→skill:混沌晶壁 | 392–406→skill:火狩 | 407–421→skill:火焰箭 | 422–436→skill:護體石膚 | 437–452→skill:胡因之眼 | 453–465→skill:極度絕望 | 466–483→skill:荊棘叢生 | 484–496→skill:克敵機先 | 497–514→skill:控制聲音 | 515–529→skill:零動量之壁 | 530–543→skill:魅惑之語 | 544–557→skill:明辨是非 | 558–578→skill:魔法飛彈 | 579–605→skill:魔法射手 | 606–619→skill:魔牙 | 620–635→skill:納劍鬼 | 636–651→skill:判罪之眼 | 652–665→skill:強酸箭 | 666–682→skill:七彩噴射 | 683–697→skill:神導術 | 698–714→skill:收納術 | 715–731→skill:睡眠術 | 732–746→skill:水之撫慰 | 747–760→skill:天使之賜福 | 761–777→skill:天使之淚 | 778–791→skill:天使之障壁 | 792–807→skill:提升抗力 | 808–830→skill:霧化術 | 831–843→skill:心靈震爆 | 844–856→skill:行動無蹤 | 857–870→skill:行動自如 | 871–885→skill:旋風護盾 | 886–904→skill:油膩術 | 905–925→skill:照明術 | 926–943→skill:偵測隱形 | 944–956→skill:中和毒性 | 957–977→skill:祝福術 | 978–989→skill:住手！ | 990–1005→skill:灼熱武器 | 1006–1020→skill:灼燒術 | 1021–1039→skill:蛛網術 | 1040–1054→skill:滋養術
## nengliangchi_零級法術補充包 blocks 229 strays 0
1→prose title | 2–3→summary | 4→oncePrice | 5–12→prose:零級法術補充包 | 13→skills title | 14–28→skill:偵測魔法 | 29–43→skill:偵測信仰 | 44–58→skill:偵測惡意 | 59–73→skill:偵測毒素 | 74–88→skill:偵測美食 | 89–104→skill:火花 | 105–120→skill:霜花 | 121–136→skill:法師之手 | 137–148→skill:法師之口 | 149–164→skill:法師之弓 | 165–184→skill:戲法 | 185–198→skill:小刀 | 199–214→skill:記憶 | 215–229→skill:健足
## nengliangchi_魔力概述 blocks 9 strays 3
1→section title | 2→summary | 3→prose:魔力的基礎用法 | 4→prose:魔法能量波動包括 | 5→prose title | 6–8→prose:魔力的恢復 | 9→prose:可選規則 | stray1→summary | stray2→summary | stray3→prose:魔力的基礎用法
## nengliangchi_魔法力體質 blocks 9 strays 0
1→prose title | 2→oncePrice | 3–4→prose:介紹 | 5–9→prose:法術等級要求
## nengliangchi_龍氣 blocks 16 strays 0
1→prose title | 2→summary | 3–4→prose:龍氣池 | 5→prose:龍氣的基礎用法 | 6–13→prose:龍氣的特性 | 14→prose title | 15–16→prose:龍氣的恢復
```

未覆蓋段：無。stray：魔力概述 3 段，兩段併入 summary（原文換行以單空格接回），一段作
「魔力的基礎用法」title。逐 block 級覆蓋由 build 的 `assert_covered()` 保證。

## md-v2 差異（只互證，未回寫）

- md-v2 保留所有欄位標籤（`關鍵字：`、`價格：`、`效果：`、`增幅：`…）；JSON 依 schema 去前綴放 meta 欄位，
  增幅／升階／升級／研發／特殊／注保留原文前綴。
- md-v2 將 `影響區域`、部分 `消耗：3`、操控風相的 `關鍵詞` 等以 `###` 或原行呈現；JSON 依欄位語意映射
  area／cost／keywords，未另立小標。
- md-v2 保留同一 block 內的換行；JSON 依「段內 CRLF→單空格」把同一 block 的多行合成一個段落，block 之間以 `\n\n` 分段。
- md-v2 零級補充包把 `價格：300+3XP` 當普通行；JSON 放 oncePrice。md-v2 以 `### 零級通用法術` 呈現清單名，JSON 作 skills section title。
- md-v2 魔力概述把 `魔力的關鍵屬性爲智力 +感知。` 放導言、`魔法能量波動包括` 作小標、`可選規則：…` 留在正文；
  JSON 相同（summary／prose title／prose 原文）。
- 其餘文字 md-v2 與 parse_blocks 一致（差異僅上述結構化與空白正規化）。

## 疑點

1. **魔法力體質的 prerequisite 留 null**：原文 block5–9 是「D級法術，神祕學4，智力6／C級…／S級…」，
   讀來是「學習各級法術所需的屬性與神祕學門檻」，不是購買魔法力體質本身的前提；且無「前提／先決條件」欄。
   若上層要把這 5 行當 prerequisite，需另行裁定；本批不把它搬到 prerequisite，原文完整留在 prose「法術等級要求」。
2. **零級法術補充包 oncePrice=300+3XP**：這是補充包本體價格，不是零級法術的價格；14 張 skill 的 price 全部 null。
   同頁又是「法術列表」中的特殊商品頁（不是標準能量池），依名單仍 `type:"能量池"`；若 schema 對此類有專用 type，需統一調整。
3. **通用C級法術中的「精準」原文價格 D+500、威力值 2**：不是 C+1000；level 依價格前綴為 D，保留原文，未改成 C。
4. **魔力概述兩段 stray 合併**：`魔力的關鍵屬性爲智力` 與 `+感知。` 為原文兩個游離行，JSON 以單空格接成
   「魔力的關鍵屬性爲智力 +感知。」（與 md-v2 一致）；若嚴格要求不得補空格，需改為 `\n\n` 兩段。
5. **原文錯字／異常照錄**：冰牆術「火牆的範圍」、法師之弓「無支線級別的的彈藥」、魔法射手「找到雷電傷害」、
   冰牆術「火牆」等皆未改；心靈視界 text 保留原 block 的「效果：」前綴；地動術等「升級：」保留原文誤字前綴。
6. **魔法力體質 oncePrice D+500**：頁首只有這一個價格，頁內無其他可買用法；若此頁在別批被視為「體質」而非能量池，
   可能需移至別的資料夾，當下依 E6 名單輸出 `data/nengliangchi/`。

## Validation

- `python work/rules-research/_NENGLIANGCHI_E6_build.py`：6 檔 built；逐 block / stray 覆蓋、玩家子串回查、meta 對原文、
  skill 誤吃檢查、regex 檢查全數通過。
- `python build/check_resource_json.py`（6 檔）：PASS 6、bad 0。
- `python build/render_resource.py`（6 檔）：rendered 6；`reader/samples/nengliangchi_*.html` 均更新。
- 獨立 regex 掃描：`§|pN|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG` 命中 0；`"ref"` 0；`notes` 全為 `[]`。
- 獨立逐行回查：六檔所有原文行（去欄位前綴後）均在 JSON 內可回查（C/D/零級 0 缺；魔力概述剩 title 前綴；
  龍氣剩「龍氣：」title 與「龍氣的基礎用法：」前綴，均已結構化為 title）；skill 標題被誤吃 0。
