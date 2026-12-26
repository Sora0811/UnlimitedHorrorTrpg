# 魔導書批次精修 G4（5 本）報告

- 日期：2026-12-27
- 範圍：只修改以下 5 檔 JSON 與新增本報告；未改 `_B`、轉換器、索引或其他 JSON，未跑索引／站點腳本。
  - `data/grimoire/grimoire_荷布的魔法作戰筆記.json`
  - `data/grimoire/grimoire_蓋魯摩尼克聖典.json`
  - `data/grimoire/grimoire_鐵之魔龍魔導書.json`
  - `data/grimoire/grimoire_阿爾特水晶-ALTOCRYSTARIUM.json`
  - `data/grimoire/grimoire_魔導王手札.json`
- 原文段數（`rule_digest.parse_blocks`，游離文字皆 0）：荷布 215、蓋魯 181、鐵龍 140、阿爾特 293、魔導王 247。
- 共通處理：
  1. summary、prose、features、attachments、skills 的文字皆改由原文 refs 段落重建；skills 依「描述／效果／增幅／研發／特殊」等欄名重新切分，不沿用 REG 摘要。
  2. 五本原書皆沒有書本 D–S 等級價（只有特性分級），levels title 一律改「特性分級（原書無書本等級價）」；保留有特性掛載的級列，price=null、text=null，不造價。原書有具名而無特性／無價格的空層不硬留空列。
  3. trait↔feature 全部同名同級；書魔使與鬼械神依原文語意改名（見各本）。魔術甲冑 B／A 仍同名、同級掛載。
  4. attachments 的 `ref` 全部改為 REG §4 的「規格段號」，`text` 改為該段號原文全文（逐件與 blocks 比對，全部一致）；維持 REG §4 的件數：2／16／7／4／7。
  5. 未發現「與 features 完全同名且同文」的重複附屬；同名相近但名稱不同者依 REG §4 保留（如 feature「魔術甲冑」vs 附屬「魔術甲冑（B）」）。因此本次未刪任何附屬。
  6. 玩家文字欄位不再輸出 reg 的 §7、頁碼、待裁定、原文疑誤、原文無此欄、列表備註、自檢等內部內容；`ref` 僅保留結構溯源欄。

## 一、逐本結果

### 1. 荷布的魔法作戰筆記

- 卡數：summary 124 字；prose 270 字；levels 2（B、A）；features 3；attachments 2；skills 12。
- 修正點：
  - summary 依原文 p2 全文補回「節錄」二字（初稿被清成「中出來」）。
  - prose 補回 p3「規則：」及 p12–p15 的 D–A 法術名錄；原書規則、材質、名錄不再散失。
  - levels 改為特性分級 title；B／A 各只掛「魔術甲冑」，無價、無逐級文，避免自造書本價。
  - attachments 的 ref 由整段範圍改為規格段號：魔術甲冑（B）p9、魔術甲冑（A）p11；文字與段號逐字相等。
  - 12 條專有法術以原文重建：移除數條 effect 開頭重複的「專業：…」meta（瑪荷頓、阿斯多隆、夫巴哈）；保留各條「效果」全文與「增幅／進化」全文；meta 取原文動作、消耗、射程、持續、威力、專業、成分、關鍵詞。
  - B／A 魔術甲冑與 features 文字相同但名稱不同（feature 無級後綴），依 REG §4 保留兩件附屬。
- 取捨／疑點：
  - p2 原文本身含「節錄」；玩家文字 regex 因此命中 1 次。這是原文合法詞句，非 REG 摘要標記；為遵守「原文照錄不改字」未改成其他字。其餘內部痕跡 regex 0 命中。
  - 原書頁首「知識體系：正義戰術」為無級共用特性，保留在 features 的「頁首（共用）」，不強掛 levels。
  - 荷布 p6「何布的魔法筆記」等原文異字照錄。

### 2. 蓋魯摩尼克聖典

- 卡數：summary 57 字；prose 376 字；levels 3（B、A、S）；features 4；attachments 16（REG §4 全數）；skills 11。
- 修正點：
  - summary 保留 p2 日文名與 p3 成書來歷（原 REG 總描述只列 p3；為不遺漏原文，summary 收 p2–p3）。
  - prose 補回 p4–p5 來歷、p21–p28「召喚術系列」通則及 D–S 特有法術名錄。
  - levels title 改特性分級；B／A／S 只保留特性掛載，無價、無逐級文。
  - trait↔feature 對齊：A 級「書魔使」與 feature「蓋魯摩尼克的本體：聖血天使艾爾瑪」統一改名為 **「書魔使（本體：聖血天使艾爾瑪）」**；S 級 trait 改與 feature 同名 **「鬼械神：黃道之光（Zodiac）」**。
  - attachments 16 件全數保留；ref 改規格段號（魔術甲冑 B p8、A p10–p12、本體 p14–p18、鬼械神 p20、聖石 p11–p12、11 召喚物各自規格段），文字逐件等於所指原文。
  - 11 條召喚術以原文重建；每條 text（描述）、effect（效果及後續無標籤段）、meta 均為原文，不保留 REG 摘要；`note` 不再放內部註記。
- 取捨／疑點：
  - feature「鬼械神：黃道之光（Zodiac）」與附屬「鬼械神：黃道之光」名稱不同，未合併；兩者文字相同，但依「完全同名同文才去重」與 REG §4 清點，保留。
  - 五級名錄在 prose 與法術卡並存，屬原書目錄＋詳述的正常重複。
  - 原文「你召喚是伊甸」等錯字照錄。

### 3. 鐵之魔龍魔導書

- 卡數：summary 130 字；prose 890 字；levels 2（B、A）；features 3；attachments 7；skills 7。
- 修正點：
  - levels 初稿把 p4 全書句重複塞進 D／C／B／A／S 五列；現全移入 prose 一次，levels 只留實際有特性的 B／A 列，title 改特性分級，price／text 全 null。
  - prose 補齊 p3–p6 龍魔力、購買限制、血統與龍脈改造擴展，及 p19–p24 特有法術名錄（含原書 S 級空列）。
  - trait↔feature 對齊：A 級「書魔使」與本体 feature 統一改名為 **「書魔使（本體：超越者潘薩利亞）」**。
  - attachments 7 件全數保留；refs 全改 REG §4 規格段號（p9、p11、p13–p18、p35–p41、p95–p103、p130–p139、p17），文字逐件全文。
  - 武器類法術：鐵龍之劍、鐵龍槍－鬼薪、業魔－鐵神劍的完整武器規格移回 attachments，skill 只留描述＋法術效果＋升階／增幅，`note` 指向附屬；skill 不再重複武器規格。
  - 鐵龍鋼鱗補回原漏掉的 p81 效果正文（初稿只到描述 p80 與兩條增幅）。
  - 7 條法術全部以原文重抽 meta（動作、花費、威力、成分、範圍、專業、對抗、持續等）與 text／effect。
- 取捨／疑點：
  - 原書沒有書本等級價，D／C／S 級僅為空列或無特性，不保留成空殼 levels row；S 級「不贈法術」與「S 級：」名錄保留在 prose。
  - 頂層名稱沿用檔名／頁名「鐵之魔龍魔導書」；原書 p1 作「鐵之滅龍魔導書」、feature 與附件保留「鐵之滅龍魔導書」原文，檔名與原文異名照記。
  - attachment「雙手巨劍」依 REG §4 規格段號 p17 收整段原文，該段同時包含變巨術本體效果，未另行切割。

### 4. 阿爾特水晶-ALTOCRYSTARIUM

- 卡數：summary 387 字；prose 1297 字；levels 2（B、A）；features 5；attachments 4；skills 14。
- 修正點：
  - summary 由 p4–p15 全數重組並移除欄名前綴「描述：」，補回奧利恩斯／四聖庭原文。
  - prose 大量補回：p16 能量池、p20 甲冑不可放棄規則、p25–p30 靈魔基礎用法、p31–p40 魔力效率／威力、p41–p45 法術名錄、p46–p47 元素前綴、p48–p69 元素優化；不再只留殘缺片段或重複等級句。
  - levels title 改特性分級；移除只有能量池、無特性且無價的 D 列，保留 B／A 兩列（B 魔術甲冑、A 魔術甲冑＋書魔使）。
  - trait↔feature 對齊：A 級「書魔使」與本體 feature 統一改名為 **「書魔使（本體：莫古利（MOOGLE））」**。
  - attachments 4 件（魔術甲冑 B、A、本體、靈魔）全留；refs 改規格段號 p22／p23／p24／p19、p26–p30，文字逐件與段號相符。
  - 14 條法術全部重建：`action` 取原文「詠唱」（初稿缺 action，改塞進 note）；`note` 清掉 REG 內部註記（列表未列、原文疑誤、升階摘要等）；meta 用原文「目標／範圍／對抗／花費／威力值／成份」等。
  - ○○RF 的 effect 不再重複關鍵詞（移至 keywords）；○○BOM 初稿為 REG 摘要，已改回 p107–p108 兩段原文效果（text=null）。
  - 初級迴避等升階法術的 tier-specific「詠唱／持續／升階效果」全文保留在 effect，不當成主法術 meta。
- 取捨／疑點：
  - D 列僅有「能量池：朱雀魔力」，已移 prose p16，不在 levels 造空列；若下游要求保留 D 列，可加回 null 純列，但原書無書本價與逐級文。
  - 「本體：莫古利（MOOGLE）」attachment 依 REG §4 原名保留；feature 改名為書魔使（本體：…），兩者未合併。
  - 原文 p266「感受」、p212 重複「高級康復」等錯字／異文照錄，未收 REG §7。

### 5. 魔導王手札

- 卡數：summary 63 字；prose 92 字；levels 3（B、A、S）；features 4；attachments 7；skills 11。
- 修正點：
  - prose 補回 p40–p44 的 D–A 法術名錄；summary 保留 p2–p4 原文。
  - levels title 改特性分級；B／A／S 只保留特性掛載，無價、無逐級文。
  - trait↔feature 對齊：A 級「書魔使」與本體 feature 統一改名為 **「書魔使（本體：妮爾 Jr.）」**；S 級 trait「鬼械神」與 feature「傳說機神 龍戰士魯西華」統一改名為 **「鬼械神（傳說機神 龍戰士魯西華）」**。
  - attachments 7 件全留（魔術甲冑 B／A、本體、機神、火精靈、炎虎、餓鬼集羣）；refs 改 REG §4 規格段號，文字逐件全文（火精靈補回原文 p92 的「；」）。
  - 11 條法術全部重建 meta／text／effect：`action` 取原文「施展時間」；初稿缺 action／effect 的項目已補齊。
  - 靈波火焰陣、炎虎招來、暴兇飢餓地獄的召喚物分散規格移入附件，skill effect 只留召喚效果段，`note` 指向附屬；暴兇的原文「咒文」保留在 note，不因指向附屬而覆蓋。
  - 積層型立體魔法陣：p213–p217 原文描述歸 text，p218「特殊，每 2 點自動成功…」歸 effect，不再整段塞 text。
  - 原文「咒文：…」段落歸 note，未刪；其餘效果／增幅／特殊／升階按原文欄位歸 effect。
- 取捨／疑點：
  - 全部 11 條法術原文無價格，price 維持 null；未依其他書階梯造價。
  - 原文無書本等級段落；levels 只是特性分級（B／A／S），D／C 無特性不列。
  - 咒文段落放在 note，是依「其餘→note」的欄位規則；若下游想把咒文視為 flavor text 可再移至 text，內容未遺失。

## 二、驗證紀錄

1. `check_resource_json.py`：5 檔全 PASS（files 1 bad 0，exit 0）。
   - 荷布：levels 2／features 3／skills 12／attachments 2／prose 1
   - 蓋魯：levels 3／features 4／skills 11／attachments 16／prose 1
   - 鐵龍：levels 2／features 3／skills 7／attachments 7／prose 1
   - 阿爾特：levels 2／features 5／skills 14／attachments 4／prose 1
   - 魔導王：levels 3／features 4／skills 11／attachments 7／prose 1
2. `render_resource.py`：5 檔全部成功（exit 0），頁長分別 45,352／52,371／44,070／48,687／49,750 chars。
3. 玩家文字 regex `§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄`：
   - 蓋魯、鐵龍、阿爾特、魔導王：**0 命中**。
   - 荷布：**1 命中**，位置僅 summary p2 原文「研究和學習筆記中節錄出來」的「節錄」；為原文照錄保留，並非 REG 摘要／內部註記。除此之外 0 命中。
4. trait↔feature：5 本所有 levels.traits 均能找到同名 features（含改名的書魔使／鬼械神），且同名 feature 存在於同級。
5. 逐段覆蓋：skills 全部 ref 區段內原文段落，除欄位標籤（名稱／級／價格）與已移附屬的武器／召喚物規格段外，均在 text／effect／note／meta 找到對應原文；attachments 每件文字與規格段號 blocks 完全相等。
6. 未執行索引、samples index 或站點建置。

RESULT: ok（5 檔 JSON 完成、validate PASS、render 成功；唯一 regex 例外為荷布 summary 原文合法詞「節錄」）
