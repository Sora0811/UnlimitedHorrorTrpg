# 能量池 E5 報告（7 檔）

範圍：靈力概述、靈力通用技能、靈感體質、靈能、鬥氣、A級S級以上通用法術、通用B級法術。
原文權威：`R.parse_blocks('資源/能量池/'+rel)`；`R.parse_strays` 照收；md-v2 只互證。
無 REG、不寫 ref、notes 全部 `[]`。價格只填原文明示者，未推導。

## 總表

| id | 原文 blocks | strays | 原文行 items | sections | prose | skills | essence | prerequisite | oncePrice |
|---|---|---|---|---|---|---|---|---|---|
| nengliangchi_靈力概述 | 20 | 0 | 21 | 7 | 7 | 0 | 魔幻本質 | null | null |
| nengliangchi_靈力通用技能 | 147 | 0 | 147 | 2 | 1 | 10 | null | null | null |
| nengliangchi_靈感體質 | 8 | 0 | 8 | 3 | 3 | 0 | 魔幻本質 | null | D+1000 |
| nengliangchi_靈能 | 240 | 0 | 678 | 26 | 6 | 49 | null | 靈能無法自行開啓…（原文 b4 全句） | null |
| nengliangchi_鬥氣 | 68 | 3 | 68 | 8 | 8 | 0 | null | null | null |
| nengliangchi_A級S級以上通用法術 | 459 | 0 | 461 | 2 | 1 | 27 | null | null | null |
| nengliangchi_通用B級法術 | 592 | 0 | 881 | 1 | 0 | 52 | null | null | null |

- 原文覆蓋：7 檔全部 blocks 與 strays 均有去處，**未覆蓋段 0、未覆蓋 stray 0**（逐檔 20/20、147/147、8/8、240/240、68/68+3/3、459/459、592/592）。
- 逐行覆蓋（同一 block 內含多技能時以原文行切分）亦全部覆蓋，無遺漏行。
- skill 誤吃下一技能標題：0（build audit 對相鄰 items 的 text/effect/note 整段比對）。
- md-v2 差異：見各檔「md-v2」欄；主要是 md-v2 把小標／價格列成 heading、把嵌入的武器數據另立 heading，本批以原文 blocks + 原文行為準。

## 逐檔決策

### 1. 靈力概述
- `本質：魔幻本質` → essence；`描述：…` 去前綴 → summary。
- prose 小標：介紹 / 靈力池 / 使用靈力 / 能量兼容 / 能量抵消 / 靈力的基礎用法 / 恢復靈感疲勞。
- b5、b6、b14、b17 的「小標：」只去前綴入 title；b5 段內第二行「靈力池無法獲得…」依原文段內換行合併單空格；其餘 block 全文照錄。
- 無標價，0 skills。md-v2 另立 heading，本文依其 heading 取結構小標。

### 2. 靈力通用技能（清單頁）
- b1「通用靈力技能：」只作 section title（不重複入正文）；b2「所有本頁下的技能皆爲魔幻本質。」→ prose。
- 10 招：靈火/側擊碟/光榮之手/瞬步/咒玩/靈丸/靈光劍/超加速/念動螺旋/被封印的房間。
- 欄位：價格→price（D+500×4、D+1000×1、C+1000×3、C+2000×2）、動作→action、啓動 DC／意志 DC→dc、射程/目標/範圍/持續/描述/效果→對應欄位。無「能耗」欄→cost null。
- 側擊碟、咒玩、靈光劍的武器／人偶數據塊（分類、體積、武器屬性、咒術人偶屬性…）係原文效果內續段，**不另立 skill**，保留在 effect（原文行間以單空格合併，段落以 `\n\n`）。
- 增幅行保留「增幅：」前綴入 effect。md-v2 把嵌入的「側擊碟」「靈光劍」另立 heading，本批只取 10 個真正技能標題。

### 3. 靈感體質
- `本質：魔幻本質`→essence；`價格：D+1000`（頁首）→oncePrice；`能量池：靈力`、`技能樹：…`、`特性：…` 全文入 prose「能量池與技能樹」。
- 靈異第六感／感知靈體兩段各成 prose；特性為取得資源所附能力，**原文沒有逐項可買價格**，不拆 skills（0 張）。怪異與否見「疑點」。

### 4. 靈能（本體頁 + 通用技能清單）
- summary=b2「這是一個西方通用能量池。」；b4「靈能無法自行開啓…」為明示條件句→prerequisite（全文照錄，亦保留在 prose「能量池規則」）。
- prose：能量池規則（b3-4）／靈能的基礎用法（b5-8）／靈能的恢復（b9）／可選：靈能現象（b10-58，含列表全部原文）／價格（b59-64）。
- 49 招，依原文 5 個派系與等級標題切成 20 個 skills 段：通用靈能―心靈系（D/C/A）、通用靈能－生化系（D/C/B/A）、通用靈能－預言系（D/C/B/A/S）、通用靈能－念動系（D/C/B）、血天使靈能（D/C/B/A/S）。
- 價格：原文明列「所有的技能的價格爲：D級：D+1000／C級：C+2000／B級：B+4000／A級：A+8000／S級：S+12000」，故每招 price 按原文明示價表填（非推導），level 依原文明示等級標題。
- 欄位：類別／類型→note（保留「類別：」「類型：」前綴）、消耗／花費→cost、射程／距離→range、區域→area、持續時間→duration、施展時間→action、效果→effect、增幅→effect（保留前綴）、特殊→note（保留前綴）。
- 血天使：原文 b227 次行「只有血天使可以開啓並選擇此靈能派系」→ prose「血天使靈能」+ 該派系 9 招 prerequisite（原文全句）。
- 心靈傳感：原文明示「視爲精神力技能・念控之力，但消耗的能量是靈能能量」無欄位前綴，置入 effect（類別仍入 note）。
- 「亞空間之速」原文用「效果；」非冒號，該行整行照錄入 effect，不改標點。
- md-v2 把派系/等級/價表另立 heading，本批以原文 blocks 的行結構為準。

### 5. 鬥氣
- summary=b2；prose：能量池規則 / 鬥氣的恢復 / 鬥氣的基本用法 / D 級鬥氣 / C 級鬥氣 / B 級鬥氣 / A 級鬥氣 / 鬥氣類型。
- 3 條 strays 全部照收：`D+1200`（p11+1）入 D 級首段、`B+3600`（p19+1）入 B 級首段、`鬥氣盔甲`（p23+1）入 B 級數據塊前。
- C+2400、A+4800 為原文 block；B 級鬥氣鎧甲數據（本質/分類/盔甲防禦…）全文入 prose。
- **無 skills、oncePrice null**：D/C/B/A 是本能量池自身等級成長（非獨立命名用法），依 brief「能量池本身＝一頁介紹（規則原文）」全入 prose；且 D+1200 不在頁首，按「頁首基礎價才填」不當 oncePrice。原文四級價（D+1200/C+2400/B+3600/A+4800）已完整留在 prose，未推導。
- 鬥氣類型（火焰/神聖/星空，含 C/B/A 級效果、XP 說明、鬥氣長劍數據）入同一 prose「鬥氣類型」（b36 只作 title，b37-68 全文）。
- md-v2 有 D+1200、B+3600，但 parse_blocks 漏收（落於 strays）；本批以 parse_strays 補回，故 md-v2 與 blocks 的「差」已對齊。

### 6. A級S級以上通用法術（清單頁）
- b1「通用黑魔法系列：」→ prose title；b2 導言→ prose。27 招：殲星射線…奇蹟術。
- 技能名「名稱：末日浩劫／造物術／副意識／法術恆定術／次級時間倒退」只去「名稱：」前綴。
- 欄位：關鍵字/關鍵詞→keywords、專業→profession、威力值/威力→power、價格→price、動作/施法時間/施展時間→action、能耗/消耗/花費→cost、成份/成分/法術成分→components、射程/距離→range、目標→target、範圍/影響區域→area、持續/持續時間→duration、對抗→opposed、描述→text、效果/增幅/升階/研發/進化→effect（保留前綴）、特殊/咒文→note（保留前綴）、等級→level、前提→prerequisite。
- 價格/等級：27 招中 price 有價者 24；**奧術彈幕（無價格、無等級→均 null）**、**壺中天地（等級：A、無價格→level A、price null）**、**次元天衣（等級：S、無價格→level S、price null）**。其餘按原文價（A+6000 / S+10000）推 level（原文有價）。
- 九極星神變：原文同時有「能耗：9」與「花費：9 魔力」，兩者同為 cost，取含單位的「9 魔力」（另一值為重複同義）。
- 斷罪之劍：原文「特殊：…」後接武器數據塊「斷罪之劍／本質：魔幻本質／…」，該數據塊歸 effect（非 note），其後「進化：」亦入 effect；note 只留「特殊：…」。
- 死亡黑核爆裂地獄：無「效果：」欄，原文「第一輪：」「第二輪：」接於描述後，依原文順序全文入 text。
- md-v2 把「斷罪之劍」「力場劍」等嵌入數據另立 heading；本批不另立 skill，保留於所屬技能 effect。

### 7. 通用B級法術（清單頁）
- 原文多個技能以 `=====` 分隔線併入同一 `<p>`（如睡魔之瞳+投影魔術、戰鬥之歌+烈陽光束、以血還血+精魂返回、形態操控/聖痕十字、護身掌、法師鎖鏈），本批**以原文行切分**，52 招全數獨立成卡。
- 價格：47 招 B+3000；解除魔法／爆破 price=BB+4000（原文特殊欄明示「需要BB購買，但…5級（B級）法術」→ level 取 B）；月靈髓液 price=BB+4000、level 取原文價格記法 BB。
- price null 5 招：寒冰閃耀-冰尖柱爆裂、霜寒刺骨、冰川風暴、法師鎖鏈、謳歌生命月之輝（原文該招無價格）。謳歌原文「等級：B」→level B；其餘 4 招無等級欄，寒冰閃耀-冰尖柱爆裂按原頁「通用B級法術」頁級取 B（其餘依 price 推 level；霜寒/冰川/法師鎖鏈 price null、level B，因原文頁即 B 級清單）。
- 寒冰閃耀-冰尖柱爆裂 prerequisite=寒冰閃耀（原文「前提：寒冰閃耀」）；專有：無→note（保留前綴）。
- 力牆術：原文有兩個「範圍：」；第一個是範圍（area），第二個實為效果正文（「你可造出隱形力牆…」），移入 effect（去「範圍：」前綴，文字不改），area 只留第一段。
- 咒文/特殊/增幅/升階/進化前綴保留；「本質」「分類」「武器…」等嵌入數據留在所屬 effect（非欄位）。
- md-v2 與原文：md-v2 的 skill 數 52 與本批相同；md-v2 多出的 ### 小標（影響區域、金剛拳、龍與地下城4E…）係技能內文小標，本批保留在 effect/note 段落，不另立卡。

## 疑點（最重要）
1. **鬥氣 0 skills**：四級價格都明示，但無獨立用法名，視為能量池自身成長而全入 prose；若上層期望 D/C/B/A 作 4 張 skill（name 需自擬如「D 級鬥氣」）或把 D+1200 當 oncePrice，需裁定。目前依 brief「頁首基礎價」與「能量池本身＝一頁介紹」處理。
2. **寒冰閃耀-冰尖柱爆裂 level=B**：該招無價格、無等級欄，依原頁「通用B級法術」歸 B；嚴守「無→null」者可改 null。
3. **月靈髓液 level=BB**：原文無等級欄，依 price BB+4000 的原文記法；若以「法術等級 B」表示，可改 B。
4. **靈感體質**：特性（靈異第六感、感知靈體）無獨立價格，未拆 skills；oncePrice D+1000 為頁首資源價。
5. **解除魔法／爆破**：price BB+4000、level B（原文特殊欄明示 5 級/B 級），刻意與 price 推導的 BB 不同。
6. **奧術彈幕**：原文無價、無等級、無關鍵字，level/price 均 null（不推導）。
7. **靈能 prerequisite**：b4 為明示條件句，已填頂層 prerequisite；血天使條件句亦填 9 招 prerequisite，若認為僅屬 prose 可清掉。
8. **靈能現象表**：b10「可選：」與 b11-58、價表 b59-64 全入 prose；原文行內 `\r\n` 合併單空格，保留全形數字/標點。
9. **力牆術第二個「範圍：」**：原文標籤疑似誤植；已按內容移入 effect（去前綴，不改字），如要求 meta 全照標籤可改回 area。

## Validation
- `python build/check_resource_json.py`：7/7 PASS（skills/prose 計數與上表一致）。
- `python build/render_resource.py`：7/7 rendered（reader/samples/<id>.html 已產生）。
- 玩家 regex（§/pN/待裁定/原文疑誤/原文無此欄/自檢/段號/節錄）：7 檔皆 0；`REG` 0；`"ref"` 0；notes 全部 `[]`。
- 原文覆蓋：blocks/strays 全覆蓋（未覆蓋 0）；逐行覆蓋全覆蓋；玩家文字逐段子串回查原文（CRLF/同 block 行合併單空格例外）全部通過。
- skill 誤吃下一技能標題：0；skill 名稱、meta 值（price/action/cost/dc/range/area/target/duration/keywords/profession/power/components/opposed/prerequisite）皆回查原文子串通過。
- 產出：`data/nengliangchi/<7 ids>.json`、`reader/samples/<7 ids>.html`、`work/rules-research/_NENGLIANGCHI_E5_build.py`、本報告。

