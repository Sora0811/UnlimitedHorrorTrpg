# 血統 X12 獨立覆核報告（RX12，18 檔）

- 範圍：`_XUEZAO_BATCHES.md` X12 名單全部 18 檔（斯卡雷特之血族、斯巴達之子、死亡騎士、殭屍、深潛者、狼人、真祖、萬物支配者、血咒者、血族、血祭支配者、西行寺之殤、超自然災害源假定種類、遠野血脈、餓鬼、骷髏、魔人、魔鬼）。
- 方法：獨立自寫腳本，未沿用 writer self-check。原文以 `rule_digest.parse_blocks('資源/血統/'+rel)` 為準，另查 `parse_strays`；逐欄檢查 summary、levels（label/price/pool/trees/attributes/special/text）、traits name/rank、features name/rank/text、skills 全部文字／meta、attachments 全部文字、prose.text；切段去欄位前綴後反查原文子串，另做 block 去處、level/skill 區段、orphan、正則、ref、notes、validate/render 檢查。writer 報告只作對照。

## 總結

| 項目 | 結果 |
|---|---|
| `check_resource_json.py` | **PASS 18/18**（bad 0） |
| `render_resource.py` | **rendered 18/18** |
| 原文保真（正文／規格） | **PASS 18/18**：切段後只允許欄位前綴、段內換行合併及 split page 的分段；未發現改字、摘要、增補。 |
| 原文保真（嚴格含 `attachments.relation`） | 16/18 PASS；血咒者、餓鬼各 1 筆 relation=`專屬物品` 非源文字樣（見遺留疑點 1），依結構欄位慣例列灰色、未修。 |
| 原文覆蓋 | **PASS 18/18**：3,451 blocks＋2 strays；所有規則／規格內容有去處，0 實質漏段。5 個頁標題變體未重複入 JSON（見遺留疑點 5），非內容遺漏。 |
| 結構 orphan／rank | **PASS**：81 levels、223 traits、225 features；trait→feature 缺項 0、rank mismatch 0；既有 2 個 extra features 已列明。 |
| skills／附件／prose 區段 | **PASS**：207/207 skills 的 name／price 源對源配對成功，未吃進下一技能名；action 計數與原文逐條相符；招牌／附件／prose 無錯置。 |
| 玩家向衛生 | **PASS 18/18**：正則 `§\|pN\|待裁定\|原文疑誤\|原文無此欄\|自檢\|段號\|節錄` 0；`ref` 0；`notes` 全 `[]`。 |
| 確認並修正問題 | **5 筆**（皆為 skill.level；見已修清單）。 |
| 規模 | levels 81／features 225／skills 207／attachments 11／prose 17；traits 223；summary 合計 2,215 字。 |

## 每檔結果

L/F/S/P/A＝levels／features／skills／prose／attachments 數。保真為正文與規格欄；結構為 trait↔feature 與 levels 必填欄。全部檔案正則 0、ref 0、notes `[]`、validate PASS、render 成功。

| id | blocks（＋stray） | L/F/S/P/A | 保真 | 覆蓋 | 結構 | 衛生 |
|---|---:|---|---|---|---|---|
| bloodline_斯卡雷特之血族 | 173 | 4/10/9/1/0 | PASS | PASS | PASS | PASS |
| bloodline_斯巴達之子 | 245 | 5/13/22/2/0 | PASS | PASS | PASS | PASS |
| bloodline_死亡騎士 | 87 | 5/16/3/2/0 | PASS | PASS | PASS | PASS |
| bloodline_殭屍 | 52 | 5/18/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_深潛者 | 52 | 5/12/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_狼人 | 46 | 5/10/0/1/0 | PASS | PASS | PASS | PASS |
| bloodline_真祖 | 46 | 3/6/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_萬物支配者 | 417 | 5/12/24/2/7 | PASS（修後） | PASS | PASS | PASS |
| bloodline_血咒者 | 213 | 4/14/11/0/1 | PASS（正文；relation 見註） | PASS | PASS（2 extra features） | PASS |
| bloodline_血族 | 1192（＋1） | 4/12/91/6/0 | PASS（修後） | PASS | PASS | PASS |
| bloodline_血祭支配者 | 177 | 5/10/13/0/0 | PASS | PASS | PASS | PASS |
| bloodline_西行寺之殤 | 326 | 4/11/24/0/2 | PASS | PASS | PASS | PASS |
| bloodline_超自然災害源假定種類 | 38 | 4/11/0/1/0 | PASS | PASS | PASS | PASS |
| bloodline_遠野血脈 | 62 | 4/7/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_餓鬼 | 163（＋1） | 4/12/10/2/1 | PASS（正文；relation 見註） | PASS | PASS | PASS |
| bloodline_骷髏 | 56 | 5/22/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_魔人 | 37 | 5/11/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_魔鬼 | 69 | 5/18/0/0/0 | PASS | PASS | PASS | PASS |

## 已修（確認錯誤，共 5 筆）

1. **`bloodline_萬物支配者`：`心理支配學` level `null` → `D`。**
2. **`bloodline_血族`：`時光術 - 時間感知`、`亡靈術 - 靈視`、`奇術 - 偏轉木樁劫難`、`奇術 - 微語之息` 四筆 level `null` → `D`。**

證據：萬物 b75「D級技能樹：」、b76「心理支配學」、b77「價格：500分」；血族 stray（錨 b118）「D 級血族異能技能樹：」、b119「時光術 - 時間感知」／b120「價格：500 分」、b344–345「亡靈術 - 靈視」／「價格：500 分」、b445–446「奇術 - 偏轉木樁劫難」／「價格：500 分」、b455–456「奇術 - 微語之息」／「價格：500」。五筆均為 D 樹內能力（非裸價裝備）；原價無 `D+` 前綴故 writer 推不到 level，補回已在原文樹標明的 D 級，屬最小結構修正。僅改這五個 level 值，未改任何玩家文字；修後重跑 check/render 及全部稽核。

## 高風險檔人工抽看

- **血族**：1,192 blocks＋D 樹 stray；4 級 12 traits 全配對；91 個 skills 逐棵 D/C/B/A 為 33/29/17/12，name/price 全配對，無下一技能被吃、無漏價；6 個 prose 中的 4 級氏族屬性、血量、異能說明均完整。D 級源文同樣有「能量：血量」與特殊「沒有能量池」矛盾（b5/b8），保留原文。
- **萬物支配者**：417 blocks；5 級 12 traits、24 skills、7 attachments；D 樹 16 skills、C 樹 8 skills；7 件附件及能量武裝內兩件改造（暗亡者的微笑、生命承載者的倒生樹）均保留，無漏；`心理支配學` level 已修。
- **魔鬼**：69 blocks；5 級 18 traits/features、summary 248 字；D–S 各級欄位與特性配對正常，無技能樹、無漏段。
- **西行寺之殤**：326 blocks；4 級、11 features、24 skills、2 attachments；源文把「預設武器／預設防具」嵌在 C 技能樹中，JSON 依 schema 順序移到 skills 後，兩件全文完整；A traits 與 feature 異名依 trait 名配對，無 orphan；24 個 skills 的靈力DC／價格／動作與原文一致。
- **斯卡雷特之血族**：173 blocks；D 級 `pool=血量` 與 `special=由於沒有能量池…` 為源文矛盾，照錄；9 個 skills 的兩件餐叉／碎心規格留 effect，無拆錯或漏段；10 traits/features 對齊。
- **狼人**：46 blocks；5 個自訂層名（初級／中級／高級／狼王／先祖之狼）；兩個 trait↔詳述異名用 trait 名配對；狼王 `狼王姿態` text 中保留源文「狼人變身」→「狼人姿態」子段；無漏段。level 欄用原文層名、label 保留原文（狼王／先祖 label 含冒號）。
- **血咒者**：213 blocks；4 級 14 features；C「儀式」、B「無絕」為 traits 未列的 2 個 extra features，已列明；C/B「血咒」無詳述，依 trait 名保底，未推級；A 級、人皮口袋全文及 A/B/C 技能皆無漏。
- **死亡騎士**：87 blocks；5 級 16 features、C 樹 3 skills；屬性行 b6/b15/b23/b31/b39/b47 的段內換行合併為單空格（已允許），無漏字；兩個「可選」prose 對應源文 b4、b55–56，皆為原文（源文自身重複該導言）。
- **真祖**：46 blocks；3 級 6 features，summary 227 字；階級論重複於 D/C/B 各有正確級別；無漏段。
- **餓鬼**：163 blocks＋D 樹 stray；4 級 12 features、10 skills；D 樹 title 取自 stray；技能內嵌鬼火、鬼切丸規格未另拆；金剛角附件全文保留（源文無價，未補價）；relation 灰色見下。
- **骷髏**：56 blocks；5 級 22 features；5 筆「屬性自由分配」以該級屬性句作 feature text，S「屬性極限突破」無詳述以名稱保底，皆依 brief 容許的無詳述處理；無漏段。

## 遺留疑點（未改）

1. **附件 relation 自擬標籤**：`bloodline_血咒者` 人皮口袋 relation=`專屬物品`（源 b32–36 無此字樣）；`bloodline_餓鬼` 金剛角 relation=`專屬物品`（源 b119–127 無此字樣）。屬 schema 關聯顯示值而非條文正文，依既往 RX4「relation 屬結構值」慣例不改；若上游要求所有 relation 也必須為源電子串，需另定 schema／關聯詞後統一修。
2. **源文自相矛盾**：斯卡雷特 D（b6 血量／b9 沒有能量池）、血族 D（b5 能量：血量／b8 沒有能量池）均照原文保留，未仲裁；斯卡雷特 writer 已披露，血族本報告補列。
3. **狼人層級與異名**：5 層以原層名入 `level`（非字面「自訂層」）；狼王 `狼王姿態` 以源文「狼人變身」及後續「狼人姿態」子段作詳述，初級 `敏銳感知` 取源文「感官敏銳」段；均為避免 orphan／保真的對齊，列灰色。
4. **血咒者 extra features**：C「儀式」、B「無絕」源文有詳述但 traits 行未列，writer 保留為 feature，rank=`無`，orphan 僅此 2 筆；屬 brief 可接受的「features 多出 trait 未列」。
5. **頁標題變體未重複**：`斯巴達之子(血統)`、`殭屍血統`、`深潛者血統`、`狼人變異`、`餓鬼變異` 5 個 b1 只作頁標題；JSON 依名單用 `name`，未另存為玩家文字。規則內容覆蓋 0 漏，但 writer 報告的「3451/3451 blocks」若逐 block 計標題，實際有這 5 個標題變體未直接入 JSON。
6. **結構標題／自制 prose 小標**：血族 `D/C/B/A 級氏族屬性`、部分 `總述`／`專屬物品` 等為結構性標題，原文無同名小標；未改動玩家條文。附件 schema 要求 `relation` 及 section title，故未強行去除。
7. **segments 內嵌規格**：斯卡雷特餐叉／碎心、血族蹣跚之族等、餓鬼鬼火／鬼切丸等仍留 skills.effect／text；西行寺 2 件預設裝備、血咒者人皮口袋、萬物 7 件物品為 attachments。兩者依原文層級區分，無漏內容。
8. **CRLF／段內換行**：87 個源 block 含段內換行（斯巴達 14、死亡騎士 6、殭屍 1、深潛者 1、狼人 2、真祖 1、萬物 21、血咒者 15、血族 16、血祭 5、西行寺 3、骷髏 1、魔人 1）；依 brief 以 split page 分段或合併單空格，未改字。死亡騎士屬性行、深潛者引文、血族英文字句等已按同一規則處理。

## 修後驗證

- `python build/check_resource_json.py <18 files>`：**PASS 18，bad 0**。
- `python build/render_resource.py <18 files>`：**rendered 18**。
- 自寫稽核（18 檔）：正文 strict 非原文子串 0；3,451 blocks＋2 strays 規則內容 0 漏；orphan 0（2 extra features 依 brief）；regex 0；ref 0；notes `[]` 18/18。
- 207 skills 全數核對 name/price；無誤吃下一技能名；修正後全部 skills 的 level 與所屬 D–S 樹一致。
- 臨時腳本與輸出已刪除；未改其他批次、scripts、索引或站點檔。
