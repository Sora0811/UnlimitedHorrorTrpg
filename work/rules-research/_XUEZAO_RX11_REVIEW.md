# 血統 X11 獨立覆核報告（RX11，18 檔）

- 範圍：`_XUEZAO_BATCHES.md` X11 名單 18 檔：人彘、半妖、大聖妖族、天狐、妖族、滑頭鬼、花之妖怪、蓬萊的不死鳥、覺、邪眼火妖、雪女、鴉天狗、鵺變化、完美生物、影族、復仇死者、怨憎歸還者、惡魔。
- 方法：自寫腳本（`work/rules-research/_rx11_tmp/`，收尾已刪）重驗；原文以 `build/rule_digest.parse_blocks('資源/血統/'+rel)` 為主，另 `parse_strays`。逐欄位（summary／levels text/special/attributes/price/pool/trees/label／traits name,rank／features name,text,rank／skills 各文字欄／attachments name,relation,text／prose title,text）切段、去欄位前綴，驗是否為原文子串；另做 block 覆蓋、level/skill 區段歸屬、orphan/rank、regex、ref、notes、validate/render 全量檢查。writer 報告只作對照，未沿用其 self-check。

## 總結

| 項目 | 結果 |
|---|---|
| validate `check_resource_json.py` | PASS 18/18（bad 0） |
| render | rendered 18/18 |
| 原文保真（嚴格：含 relation；只允許換行合併單空格） | 18/18 PASS（修後；原 6 處非原文已修） |
| 原文覆蓋（blocks＋strays，共 1514＋2） | 18/18 PASS（實際漏段 0；alias 詳見下） |
| 結構 orphan/rank（同名同級同 rank 雙向） | 0 orphan；4 個額外 feature（已列明）；半妖分支同名已列明 |
| skills 區段歸屬／meta | 38 技能全數落於自身標題與下一技能之間；meta 皆見於該技能段落 |
| levels 區段歸屬 | 84 rows 全數欄位落於該級原文區段（branch 依序對應） |
| 玩家 regex（§/pN/待裁定/原文疑誤/原文無此欄/自檢/段號/節錄/REG） | 0 |
| `ref` 欄 | 0（全 JSON 無） |
| `notes` | [] 18/18 |
| 確認錯誤數 | 6（皆 attachments.relation）→ 已修 |
| 遺留實錯 | 0；疑義見下 |

- 總計：blocks 1514、strays 2、levels 84、features 234（traits 230＋額外 feature 4）、skills 38、attachments 6、prose 12、placeholder features 19。

## 每檔結果

| id | blocks(+stray) | L/F/S/P/A | 保真 | 覆蓋 | 結構 | 衛生 |
|---|---|---|---|---|---|---|
| bloodline_人彘 | 44 | 4/9/0/1/0 | PASS | PASS | PASS | PASS |
| bloodline_半妖 | 110 | 12/18/0/3/0 | PASS | PASS | PASS* | PASS |
| bloodline_大聖妖族 | 155 | 5/18/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_天狐 | 49(+2) | 5/15/0/0/0 | PASS | PASS（含 strays） | PASS | PASS |
| bloodline_妖族 | 159 | 4/7/11/0/1 | PASS（修後） | PASS | PASS | PASS |
| bloodline_滑頭鬼 | 33 | 3/8/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_花之妖怪 | 80 | 4/12/0/2/5 | PASS（修後） | PASS | PASS | PASS |
| bloodline_蓬萊的不死鳥 | 47 | 5/16/0/1/0 | PASS | PASS | PASS | PASS |
| bloodline_覺 | 40 | 4/13/0/0/0 | PASS | PASS | PASS（+1 額外 feature） | PASS |
| bloodline_邪眼火妖 | 31 | 3/8/0/0/0 | PASS | PASS | PASS（+1 額外 feature） | PASS |
| bloodline_雪女 | 50 | 5/13/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_鴉天狗 | 44 | 4/9/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_鵺變化 | 39 | 4/15/0/0/0 | PASS | PASS | PASS（+1 額外 feature） | PASS |
| bloodline_完美生物 | 93 | 5/19/0/1/0 | PASS | PASS | PASS | PASS |
| bloodline_影族 | 41 | 4/16/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_復仇死者 | 53 | 4/15/0/1/0 | PASS | PASS | PASS（+1 額外 feature） | PASS |
| bloodline_怨憎歸還者 | 46 | 4/11/0/2/0 | PASS | PASS | PASS | PASS |
| bloodline_惡魔 | 400 | 5/12/27/1/0 | PASS | PASS | PASS | PASS |

\* 半妖 12 rows 為 3 分支×4 級，`(name,level)` 同名重複係 branch 設計所需；orphan 以 branch 分鍵為 0。

## 已修（確認錯誤，6 處）

1. **`bloodline_妖族` attachments.relation（酒葫蘆，1 處）**：原 `技能樹附帶物品`（建檔者自創）→ 改為原文用詞 **`妖類技能樹`**（原文 p55 起「D級妖類技能樹：」、p126「酒葫蘆」、p133「A級妖類技能樹：」；原文沒有「技能樹附帶物品」）。
2. **`bloodline_花之妖怪` attachments.relation（5 處）**：4 個花種 `可培育花種` → **`預設花種`**（原文 p41「預設花種：」）；日冕 `專屬武器` → **`專用武器`**（原文 p78「因此也被花之妖怪作爲專用武器來使用」）。原文均無「可培育花種」「專屬武器」。
   - 修法：只改 relation 字串（JSON 其餘欄位、縮排不動）。修後全量重跑：嚴格保真 0 非原文、覆蓋 0 漏、orphan 0、regex 0、ref 0、notes []；`check_resource_json.py` 18 PASS、`render_resource.py` 18 rendered；已重新產出 `reader/samples/` 對應 2 檔。

## 非原文但允許／結構性（不列玩家文字失敗）

- 區段標題：`主體等級`／`特性詳述`（通用結構標題）、妖族 `技能樹附帶物品`（附件區段自訂結構標題）、花之妖怪 `預設花種`／`預設武器`（原文小標）、其餘 prose 標題皆原文小標或分支名。
- 天狐 A/S 標題取自 `parse_strays`：`(31,1) A 級：靈狐變`、`(40,1) S 級：天狐變`，已納入 levels label，非漏段。
- 玩家文字全部為原文子串；段內換行合併單空格者：大聖妖族、花之妖怪、惡魔等（writer 已披露 p 號；本輪以正規化空白比對通過）。

## 灰色取捨／遺留疑點（未改，列報告）

1. **trait 名與詳述段名不一致，feature.name 採 trait 名**（依覆核 brief「trait 名為 feature.name」）：大聖妖族 `提升-妖族本相`←詳述 `強化-妖族本相`；天狐 `提升特性 - 狐火`←`狐火`；滑頭鬼 `鏡花水月 ( 提升特性）`←`鏡花水月`；完美生物 `神之體！`←`神之體`；雪女 `永遠留下的方法`←`永遠留下的方法（凍住，不許走！）`；鵺變化 `不明因子製造`←`不明因子製作`；花之妖怪/妖族等 `提升特性` 對齊同名詳述。feature.text 均取原文，orphan 0。
2. **placeholder 19 個**（text＝特性名；原文該級無同名詳述）：半妖 D 黑暗生物×3；大聖妖族 C/B/A/S 妖族基因×4；天狐 D 黑暗生物；妖族 D 黑暗生物；滑頭鬼 D 黑暗生物；花之妖怪 D 黑暗生物；雪女 D 黑暗生物；鵺變化 D 黑暗生物；邪眼火妖 B 邪眼隱藏；惡魔 D/C/B/A/S 屬性自由分配×5。大聖妖族 D 有 `妖族基因：` 詳述（p12），C/B/A/S 僅列名，故 placeholder；是否把 D 詳述沿用至其他級屬體例判斷，未改。
3. **額外 features 4 個**（原文有詳述、特性行未列；rank 無，text 取原文）：覺 D `選開`、邪眼火妖 B `邪王炎殺劍`、鵺變化 A `光粒彈幕`、復仇死者 B `白晝黎明`（C 已有同名 trait，B 為另一段詳述）。覆核 brief 允許 features 多於 traits 但要列明；REG `bloodline_邪眼火妖.md` §4/§7 #7 則把邪王炎殺劍視為生成武器、不逕列特性；本檔現為額外 feature，與 REG 取捨不同，列疑點不改。
4. **半妖分支**：3 分支 prose 分別取原文 p4–5、p32–34、p61–63；南/北分支原文有 `動作：被動`、`描述：` 欄，writer 保留於 prose.text（西之分支原文無「動作」欄）。`(name,level)` 同名重複屬三支平行階梯，branch 欄位皆填；D→A 每支各 4 rows，合計 12。
5. **大聖妖族五路線**：`妖族·力量型／敏捷型／耐力型／風度型／魅惑型`（p14–36）與各級「提升-妖族本相」下路線強化，保留在 trait 對應 feature.text 內，不另拆 feature；原文全覆蓋。各 route 的 `屬性：` 行亦留在 feature.text，row.attributes 仍為該級頁首 `屬性：無`（正確）。
6. **覺**：四級標題無「D/C/B/A 級」字樣（如 `覺醒的讀心者/無意識的操作者`），等級依緊接 `價格：D+600` 等判別並寫入 price；D 額外 feature `選開` rank 無。
7. **雪女**：B 級屬性行原文無 `屬性：` 前綴（`風度 +4 ，耐力 +4`），仍入 attributes；C `永遠留下的方法` trait 對齊詳述（見上）。
8. **妖族**：技能樹 title 用原文樹名（D/C/B/A 妖類技能樹），11 技能全數區段符合；`酒葫蘆` 原文無價格欄，列 attachment，relation 已修；D 黑暗生物 placeholder。
9. **花之妖怪**：4 花種與日冕原文皆有 `價格：`/`分類：` 等，依原文留 attachment.text（attachment schema 無 price 欄）；4 花種/日冕 relation 已修；培育說明/花種共通規則入 prose。
10. **完美生物**：A `戰鬥流法` 內嵌輝彩滑刀武器規格原文留在 feature.text；文末 p82–93 `血量` 規則入 prose；D 另有 `血量` trait/feature 與 prose 同名，屬原文不同區塊，皆保留。
11. **復仇死者**：B `白晝黎明` 詳述（p37）未列於 B 特性行（C 特性行有同名），列額外 feature；p47–53 混骸鬼模板入 prose `混骸鬼`（title 非原文欄名但為原文 p47 標題）。summary 空（原文無總描述）。
12. **惡魔**：400 blocks；p4–25 `罪` 規則入 prose，D–S 5 級、技能樹 D/C/B/A 共 27 技能；技能內嵌數據表/增幅/被動/自動升級全保留 effect；`屬性自由分配` ×5 placeholder。全量 skill 區段檢查 0 越界。
13. **天狐**：A/S 標題游離段已收；D 黑暗生物 placeholder；B `提升特性 - 狐火` 對齊 `狐火`。
14. **鴉天狗**：C `護甲障礙` rank `正負特性`、`風之眷屬――高速` rank `三特性`；B/A `高速提升――急速`／`急速提升――神速` 皆 trait 原名，原文一致。
15. **怨憎歸還者**：`外部特徵`、`可選` prose 前綴已去；D `我魂如夜（正負特性）` rank 原文；各級 `技能樹：無，` 之尾逗號為原文，trees 依「無」轉 []。

## 高風險檔人工抽看紀錄

- **惡魔**：逐段核對 400 blocks 的等級/技能樹界線；5 levels、12 features、27 skills、prose `罪`；D/C/B/A 技能名/級/價/動作/能耗/射程/目標/持續與原文一致；`屬性自由分配` 無詳述 placeholder 5 個。
- **半妖**：12 rows（西之莉芙路/南之露西愛拉/北之伊斯雷各 D–A）、18 features、3 分支 prose；D 黑暗生物×3 placeholder；A 完全覺醒原文長武器規格全文保留；branch 對齊正確。
- **大聖妖族**：D–S 五級、18 features；D 五路線全部原文覆蓋；`強化-妖族本相`→`提升-妖族本相` alias 已核；C/B/A/S 妖族基因 placeholder。
- **天狐**：49 blocks＋2 strays；A/S 標題、5 級、15 features；D 黑暗生物 placeholder；B 狐火 alias。
- **邪眼火妖**：與 REG §7 #7 對照：B `邪眼隱藏` 無詳述 placeholder、`邪王炎殺劍` 為額外 feature；D `能量場：妖力`→pool 妖力；無 ref。
- **妖族**：4 levels、7 features、4 技能樹 11 skills、attachment 酒葫蘆；技能區段全部落在自身標題與下一技能之間。
- **鴉天狗**：4 levels、9 features；rank 原樣（正負/三/四/雙特性）。
- **花之妖怪**：4 levels、12 features、5 attachments、2 prose；4 花種/日冕 relation 修後為原文詞。

## 驗證指令與結果（修後）

- `python build/check_resource_json.py data/bloodline/<18 files>` → PASS 18、bad 0。
- `python build/render_resource.py data/bloodline/<18 files>` → rendered 18。
- 自寫嚴格保真腳本：6 處 relation 非原文 → 修後 0；覆蓋：1514 blocks＋2 strays 全部有去處（其餘 flag 皆為欄位前綴/特性名切分/alias/區段標題等非漏段）；orphan 0；regex 0；ref 0；notes [] 18/18。
- 修正範圍僅 X11 的 2 個 JSON（妖族、花之妖怪）；因修後重跑 render，18 個 samples 皆重新產出（內容僅上述 2 檔有變）。未改其他批次、scripts、索引/站點檔；臨時腳本 `_rx11_tmp/` 收尾已刪。
