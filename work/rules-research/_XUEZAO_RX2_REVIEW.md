# RX2 血統批次獨立覆核｜X2（17 檔，人類/特異本質）

- 日期：2026-12-28。範圍：`data/bloodline/<id>.json` 17 檔（本批名單）、對應 `reader/samples/*.html`、本報告。
- 原文：逐檔 `sys.path.insert(0,'build'); import rule_digest as R; R.parse_blocks('資源/血統/'+rel)`＋`R.parse_strays`。writer 報告僅作對照，未沿用其 self-check。
- 方法：自寫臨時腳本（`_rx2_*`，收尾已刪）全量重驗：所有玩家字串欄位（含 label、summary、levels、traits、features、skills 全部 meta 欄、prose）逐段回查原文 block/stray；block/stray 覆蓋（標籤剝除後字元覆蓋＋疑點逐塊人工核）；trait↔feature orphan/rank；必填/重複；級別欄位與技能 meta 的「標籤＋值」同區段歸屬（正向與反向：原文有、JSON 缺）；skills 誤吃下一標題；玩家 regex/ref/notes。另人工抽看 21世紀、刺客、半人半靈、極速者、復仇派系、光之戰士、博麗巫女、彭格列（含全部 8 檔的 level/feature/skill 邊界與原文 block 對讀）。

## 一、總結

- **RESULT: ok — 17/17 PASS（修後）**。確認錯誤 **5 檔／7 處**，已最小修復；未修疑義列第三節。
- 保真：玩家文字 **1925 段**，1917 段為已折合段內換行的原文精確子串；其餘 8 段全部是 `21世紀`、`彭格列` 的 `level.label`（「級別行＋副標」兩段原文以單空格組合，結構欄組合，非規則正文）。0 段改字/改標點/摘要/補寫；0 段需本覆核另行空白折疊。
- 覆蓋：原文 **1602 blocks＋13 strays** 全部有去處（13/13 strays 進玩家文字）。未直配／低覆蓋 block 僅：頁名/署名/`技能樹：無` 正規化（見第二節），無實質漏段。
- 結構：`check_resource_json.py` **files 17 bad 0**；levels 71、features 172、skills 77、prose 7；trait→feature orphan **0**、rank mismatch **0**、同名重複 **0**、features text 非空；feature 多出 trait **1**（倖存者 B「奇蹟運氣」，已披露）。
- 衛生：玩家 regex **0**、`ref` **0**、`notes=[]` 17/17、頂層鍵齊全。
- 官方重跑：`python build/check_resource_json.py <17>` → **files 17 bad 0**；`python build/render_resource.py <17>` → **rendered 17**。

| 檔（id 省略 `bloodline_`） | blocks/strays | levels | features | skills | prose | 保真/覆蓋/結構/衛生（各項 PASS） |
|---|---:|---:|---:|---:|---:|---|
| 21世紀的夜霧殺人鬼 | 176/4 | 4 | 12 | 16 | 1 | PASS |
| Doom | 40/0 | 4 | 11 | 0 | 0 | PASS |
| Orphnoch血統 | 146/0 | 4 | 6 | 7 | 0 | PASS |
| 不滅炎黃 | 55/0 | 5 | 16 | 0 | 0 | PASS |
| 倖存者 | 78/0 | 4 | 12 | 0 | 0 | PASS |
| 傾聽者（whisper） | 37/0 | 4 | 11 | 0 | 1 | PASS |
| 光之戰士 | 14/0 | 4 | 10 | 0 | 1 | PASS |
| 兩儀家血脈 | 48/0 | 5 | 10 | 0 | 0 | PASS |
| 刺客_刺客信條 | 8/7 | 3 | 4 | 0 | 0 | PASS |
| 半人半靈 | 114/1 | 4 | 11 | 6 | 0 | PASS |
| 博麗巫女 | 161/0 | 4 | 9 | 11 | 1 | PASS |
| 奇蹟之人 | 48/0 | 4 | 11 | 0 | 0 | PASS |
| 彭格列家族血統 | 39/0 | 4 | 10 | 0 | 0 | PASS |
| 新人類 | 33/0 | 4 | 9 | 0 | 0 | PASS |
| 極速者（閃電俠） | 222/1 | 5 | 14 | 14 | 1 | PASS |
| 水行俠 | 40/0 | 4 | 6 | 0 | 1 | PASS |
| 復仇派系 | 343/0 | 5 | 10 | 23 | 1 | PASS |
| **合計** | **1602/13** | **71** | **172** | **77** | **7** | **17/17 PASS** |

（表中保真/覆蓋/結構/衛生：`PASS` 見上列總計；「–」表示該檔無新增問題。）

## 二、確認錯誤（已修，5 檔／7 處）

1. **彭格列家族血統｜D 級 pool 保留欄位前綴**：原文 block 8「能量：死氣之火」；JSON `pool` 誤作「能量：死氣之火」（半人半靈同類「能量：靈力」已正確剝成「靈力」）。已改為「死氣之火」。
2. **倖存者｜A「神化武裝」遺失詳述限定語**：原文 block 71「神化武裝（隨手化劍和隨手化盾的提升）：」；原 JSON 只留「神化武裝」名，text 自 block 72「面對危險…」開始，丟失「隨手化劍和隨手化盾的提升」。已在 text 首段補回原文括號（獨立段落，不改字）：`（隨手化劍和隨手化盾的提升）：`。
3. **奇蹟之人｜D「燦爛夜空之夢」遺失詳述限定語**：原文 block 16「燦爛夜空之夢（水晶專屬）：你獲得…」；原 JSON name/rank 取特性行（名「燦爛夜空之夢」、rank「無」），text 丟失「水晶專屬」。已於 text 開頭補回原文 `（水晶專屬）：`（rank 仍依特性行「無」，orphan 0）。
4. **極速者（閃電俠）｜B「特異神速」text 誤吃下一級標題**：原 text 末尾多出 `\n\nA 級`（原文 block 52，A 級列）；已刪除末尾標題段，B 級 text 收在 block 51。
5. **Orphnoch血統｜3 個技能 text/effect 誤吃下一組標題**：原文 block 79「C級專屬道具：」被接在「深紅電鑽」effect 尾；block 96「B級專屬道具：」接在「SB-555 W Faiz Axel」effect 尾；block 117「A級專屬道具：」接在「機械天馬」text 尾。三者已自技能欄移除；分組仍由各技能 `branch`（D/C/B/A級專屬道具）承載並在樣本頁以 branch 小標顯示。block 41「D級專屬道具：」原本即只以 branch 呈現，同論。

修後覆核：玩家 text bad=0（除上述 2 檔 label 組合）、官方 check 17/17 PASS、render 17/17、orphanT 0、rank mismatch 0、regex 0、ref 0、notes=[]。

## 三、未覆蓋／正規化區塊（非漏內容）

- 傾聽者 block 3「出自：全金屬狂潮」、Orphnoch block 3「作者：劍舞隨風落」：作者/出處 metadata，未收入玩家文字（writer 報告已列）。
- Orphnoch block 1「假面騎士 Orphnoch」、倖存者 block 1「倖存者血統（ LIFEKEEPER ）」、新人類/兩儀家血脈等頁名：玩家 `name` 依系統名單取規範名；僅頁名綴字未逐字收入。
- 彭格列 blocks 10/18/28/36「技能樹：無」：依規格「無」→ `trees: []`，係正規化非漏段。
- 光之戰士 blocks 4/12 的字元低覆蓋，僅因同段並列「屬性/能量/特性/技能/特殊」被拆入不同欄位，值均存在，非漏文字。
- 原文分組小標（如「SMART BRAIN 騎士系統：」「D/C/B/A級專屬道具：」）：以 skills 的 section `title` 與 `branch` 承載；其餘 skill 名稱逐一在原文找到，未見技能漏列或錯序。

## 四、疑點／灰色取捨（未改，列出供裁定）

1. **level.label 的「級別＋副標」組合（21世紀、彭格列）**：`D 級：`／`C 級 ：` 與下一 block 副標以單空格接成 label；非任何單一 block 的子串（其餘檔 label 均為原文子串）。屬結構欄組合，未改；若要求 label 也必須單 block 子串，需另定表示法。
2. **skills.text 保留原文附屬欄位行**：schema 無 本質/專業/分類 等欄，故原文 `本質：特異本質`、`專業：結界` 等留在 text 首段（21世紀 黑皇的左手套、黑色淚珠的小丑小姐、黯淡的明亮之光；Orphnoch 4 個道具技能；極速者 閃點碧盔；博麗 11 技能 text 均含「專業：結界」）；均為原文子串，非新增文字。復仇派系「第一刑罰・格林的瘟疫」原文僅有「特殊：由於對平民殺傷力過大…」而無名/價/meta 行，現 name 取自標題、text 保留該句、price/level null；是否應列為 skill 屬體例疑點（writer 已披露）。
3. **21世紀嵌入道具規格**：「月中的紅斑和同族的異類」effect 內含「血肉撲克」全套規格（原文 blocks 76–84）；「紅裳的圓舞者」effect 內含「黑色綁袋」規格（原文其後 blocks）。未另拆 attachments，維持 effect 原文；屬組織取捨。
4. **倖存者**：B「提升特性 - 隨手化劍（強化）」無專屬詳述，text 重複 C「隨手化劍」原文；B「奇蹟運氣」有詳述但特性行列未列，保留為多出 feature（extraF=1）；C/A `trees` 收「無技能樹，額外獲得…」、B `special` 為「無技能樹，額外獲得一個特性」（原文欄位句不以「無」單字結尾，故非規格「無」→null/[]）；D–S 特性行重名/跨級重複（如「隨手化劍」D/C、B「提升特性 - 隨手化劍」）依原文各級保留。
5. **無獨立詳述的特性 fallback**：光之戰士 D–A「自由屬性分配」C/B/A 及 D 級各列以同級屬性句為 text；極速者 S「屬性上限突破」以 S 屬性句為 text；彭格列 C/B/A「自由屬性分配」以屬性句為 text。皆原文子串、orphan 0，是否另立專屬詳述待原典確認。
6. **特性行名 vs 詳述標題異寫**：半人半靈 D「半身大悟」詳述題頭作「半身：」；Doom「提升 - 壯烈擊殺」詳述題頭「壯烈擊殺：」→ 名稱依特性行、text 去短題頭；奇蹟之人「眼界與天賦緊密相連（和絃專屬）」rank 取「和絃專屬」，同級「燦爛夜空之夢」特性行無標記故 rank「無」（其「水晶專屬」已依原文補入 text）。原文異寫照錄，不改字。
7. **博麗巫女**：「幻想一重」text 含「專業：結界」與描述，effect 後併「博麗靈符」規格（原文 blocks 46–51）；`dc` 取「意志 DC：4」；技能 `action` 多為原文簡寫「標準」；皆原樣。D 級 pool=靈力、`special` 依原文「特殊」無 → null。
8. **不滅炎黃 S 級**：`trees` 依原文欄位「技能樹：由於沒有技能樹，額外獲得 1 個特性。」收入該句（語意近 special，但依原欄位）；已列為體例疑點。
9. **summary 取捨**：奇蹟之人、極速者、復仇派系等以頁首世界觀段為 summary（原文無頁級「描述：」）；水行俠、光之戰士等則依頁級描述/無描述處理；光之戰士、Doom summary 為 `""`（原文確無總描述）；均與原文字串一致，不改。
10. **刺客（刺客信條）**：頁首「本質：特異本質」與 D 級欄位同 block，summary 只取世界觀敘述；B 級欄位、C 級特殊、自由奔跑詳述來自 strays（p5+1…p5+7）；block 6「特殊：…2 屬性」依版面位置屬 B 級 special（writer 報告同）。`基因記憶：` 後原文有空格，text 去前綴保留原文內文。
11. **原作附屬出處**：作者/出處、頁名綴字、目錄式 title 不收入玩家文字，屬既定排除；`essence` 全檔依目錄/原文「本質：特異本質」；`oncePrice` 全 null（無一次性頁）；`prerequisite` 僅不滅炎黃「人物國籍中國…」原文 block 4。

## 五、執行紀錄

- 修改 JSON：`bloodline_彭格列家族血統`（D pool）、`bloodline_倖存者`（A 神化武裝 text）、`bloodline_奇蹟之人`（D 燦爛夜空之夢 text）、`bloodline_極速者（閃電俠）`（B 特異神速 text）、`bloodline_Orphnoch血統`（3 技能 text/effect）。其餘 12 檔未動。
- 重跑：`check_resource_json.py` 17/17 PASS；`render_resource.py` 17/17 rendered（已更新 17 個 samples）。獨立腳本重跑：text bad 僅 8 段 label 組合；uncovered 6 段皆頁名/署名/`技能樹：無`；orphanT 0、rankMis 0、extraF 1、regex 0、ref 0、notes=[]、strays 13/13 使用。
- 臨時腳本與輸出（`work/rules-research/_rx2_*`）已刪除。未改其他批次、scripts、索引/站點。
