# 血統 X9 獨立覆核報告（RX9，18 檔）

- 範圍：`_XUEZAO_BATCHES.md` X9 名單 18 檔（迦樓羅、閻魔、龍魂、三眼族、勇者與神魔裔血統、半人馬、吸血鬼獵人、深海娜迦、獸族勇士、矮人、精靈、紅魔族、羽人、裂魂人、隱形刺客_力丸、雅娜斯特、魔女、黑暗精靈）。
- 方法：自寫腳本（`work/rules-research/_rx9_tmp/`，收尾已刪）。原文 `build/rule_digest.parse_blocks('資源/血統/'+rel)`＋`parse_strays`；逐欄位（summary／levels text/special/attributes/price/pool/trees/label／traits name,rank／features name,text,rank／skills 各文字欄／attachments name,relation,text／prose title,text）切段、去欄位前綴，驗是否為原文 block 子串；再以 block 位置做覆蓋、level/skill 區段歸屬、orphan、regex、ref、notes、validate 全量檢查。
- writer 報告只作對照，未沿用其 self-check。

## 總結

| 項目 | 結果 |
|---|---|
| validate `check_resource_json.py` | PASS 18/18（bad 0） |
| render | rendered 18/18 |
| 原文保真（嚴格：只允許換行合併單空格） | PASS（非原文文字僅 4 類，見下；其中 3 欄已修） |
| 原文覆蓋 | 2048 blocks + 2 strays，實際漏段 0（3 個 flag 皆為標題/branch 欄位，見下） |
| 結構 orphan（同名同級同 rank 雙向） | 0（羽人 2 個額外「可選」feature 已列明；勇者 A 雙分支同名 feature 已列明） |
| skills 區段歸屬（欄位須落於自身技能 heading 與下一技能之間） | 101 技能全數落在自身原文區段；無誤吃下一技能標題 |
| levels 區段歸屬 | 全部欄位/特性落在該級原文區段；僅合併段與 rank「無」合成屬正常 |
| 玩家 regex（§/pN/待裁定/原文疑誤/原文無此欄/自檢/段號/節錄） | 0 |
| `ref` 欄 | 0（全 JSON 無） |
| `notes` | [] 18/18 |
| 確認錯誤數 | 3（皆在 `bloodline_閻魔` 的 attachments.relation）→ 已修 |

- 總計：levels 75、traits 201、features 203、skills 101、prose 5、attachments 6、blocks 2048、strays 2。

## 每檔結果

| id | blocks(+stray) | L/F/S/P/A | 保真 | 覆蓋 | 結構 | 衛生 |
|---|---|---|---|---|---|---|
| bloodline_迦樓羅 | 34 | 4/10/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_閻魔 | 92 | 5/14/0/1/3 | PASS（修後） | PASS | PASS | PASS |
| bloodline_龍魂 | 70 | 4/12/9/0/0 | PASS | PASS | PASS | PASS |
| bloodline_三眼族 | 91 | 3/8/2/0/3 | PASS | PASS | PASS | PASS |
| bloodline_勇者與神魔裔血統 | 48(+1) | 6/17/0/0/0 | PASS（本質依目錄） | PASS | PASS | PASS |
| bloodline_半人馬 | 31 | 4/8/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_吸血鬼獵人 | 53 | 5/19/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_深海娜迦 | 160(+1) | 4/7/14/0/0 | PASS | PASS | PASS | PASS |
| bloodline_獸族勇士 | 37 | 4/9/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_矮人 | 64 | 5/11/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_精靈 | 131 | 3/6/9/1/0 | PASS | PASS | PASS | PASS |
| bloodline_紅魔族 | 277 | 3/7/16/1/0 | PASS | PASS | PASS | PASS |
| bloodline_羽人 | 43 | 4/15/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_裂魂人 | 42 | 4/15/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_隱形刺客_力丸 | 51 | 4/14/0/0/0 | PASS（名稱依名單） | PASS | PASS | PASS |
| bloodline_雅娜斯特 | 682 | 5/8/51/2/0 | PASS | PASS | PASS | PASS |
| bloodline_魔女 | 104 | 4/12/0/0/0 | PASS | PASS | PASS | PASS |
| bloodline_黑暗精靈 | 38 | 4/11/0/0/0 | PASS | PASS | PASS | PASS |

「保真 PASS」指所有玩家文字切段去欄位前綴後（允許段內換行合併單空格）皆為原文子串；全批僅下列 4 處非原文，其中 3 處已修。

## 已修（確認錯誤）

1. **`bloodline_閻魔` attachments.relation ×3（已修）**
   - 原文 b14「獲得閻摩的特殊神器“悔悟之棒”，具體屬性見下。」、b15「獲得閻摩的特殊神器“淨琉璃之鏡”，具體屬性見下。」、b82「獲得閻摩的特殊神器“天雷”，具體屬性如下：」；原文沒有 writer 寫的「D 級特性「淨琉璃之鏡」贈予的神器」「D 級特性「悔悟之棒」贈予的神器」「S 級特性「夜摩天之神力」贈予的神器」。
   - 這是 player-facing 的 attachments 文字欄（renderer 會以 relation pill 顯示），非原文衍生描述，屬於保真違規。最小修正：三筆 relation 均改為原文用詞 **「神器」**。
   - 修後已重跑 check/render，並重跑全部保真/覆蓋/結構/衛生檢查。

## 非原文但允許／已披露（不改）

2. `bloodline_勇者與神魔裔血統`：`essence="魔幻本質"`（原文本質欄缺失，依共同 brief「原文無→依目錄填」；目錄路徑為魔幻本質）。
3. `bloodline_隱形刺客_力丸`：`name="隱形刺客_力丸"`（原文 b1 標題為「隱形刺客 / 力丸」；name/id 依名單給定，屬結構命名）。覆蓋 flag 的 b1 即此標題。
4. **區段標題**（非玩家文字，不列保真失敗）：通用 `主體等級`/`特性詳述`/`附件`，樹名標題依原文（如 `B 級三眼族技能樹`、`D 級龍魂技能樹`、`元素共生契約`）。覆蓋檢查的勇者 b22「神裔：」/b28「魔裔：」為 branch 標題，已由 levels rows 的 `branch` 欄位（神裔/魔裔）承載。

## 灰色取捨（未改，列遺留疑點）

1. **trait 名 vs 詳述段名不一致（feature.name 採 trait 原名、feature.text 取詳述段）**：全批 orphan 0，依覆核 brief「trait 名為 feature.name」處理。
   - 龍魂 D：trait `龍魂加護` ← 詳述 b5 `龍魂寄體`。
   - 龍魂 C：trait `鱗皮化龍（提升）――龍鱗鐵筋` ← 詳述 b9 `龍鱗鐵筋`。
   - 勇者與神魔裔 A：trait `妖力爆發` ← 詳述 b32 `妖力覺醒`。
   - 魔女 B：trait `夜宴` ← 詳述 `魔女之夜`。
   - 紅魔族 B：trait `唯氣勢不可缺` ← 詳述 `唯氣勢不可或缺`。
   - 隱形刺客 A：trait `等級天賦（ 25 級）` ← 詳述 `等級天賦`。
   - 三眼族 B／隱形刺客等「提升特性 - X」與詳述 `X` 以 trait 原名對齊；此批特徵名與詳述名的不一致屬原文現象，保留原貌並對齊。
2. **矮人 trait 前綴拆分**：原文 `提升雙特性――土靈後裔`、`提升三特性――石像形態`、`提升四特性――石像形態`、`提升――矮人天賦` 等被拆為 name（`土靈後裔` 等）／rank（`提升雙特性` 等）。rank 值與 name 皆為原文子串，且與詳述段名一致；但「提升」作為 rank 而非 name 前綴屬判斷取捨。三眼族 B 的 `提升特性 - 第三隻眼` 則保留完整 name、rank「無」。兩檔處理方式不完全一致，列疑點不改。
3. **勇者與神魔裔 A 級雙分支**：神裔／魔裔各一列，`label` 同為「A 級：可選分支，神裔或魔裔」，以 `branch` 區分；兩列各含同名 feature `全屬性自由分配`（同 text，rank 無），故 `(level,name)` 重複 1 組。屬分支設計所需，非誤重複。
4. **羽人 D/C「可選」**：原文 `可選：…` 的 D、C 兩段不列入 traits，保留為 2 個額外 features（name `可選`，level D/C，rank 無），已列明；orphan 檢查將此 2 筆視為額外 feature（trait 無對應），非缺失。
5. **段落內換行合併（已披露）**：blocks 含段內換行的檔為 閻魔 2、龍魂 25、三眼族 2、紅魔族 6、隱形刺客_力丸 1、魔女 1、黑暗精靈 5（例：`Guilty ⏎ or Not Guilty`、龍魂 `D 級 ⏎蛟龍之魂`、三眼族 `魔彈球 C+3000` 多行屬性）。輸出以單空格合併，無字元改動。
6. **深海娜迦「毒擊」**：原文 b96 後、b97 價格前有游離段 `毒擊`（parse_strays），作為 C 級技能「毒擊」的標題，後續 b97–b105 歸屬該技能；技能區段檢查顯示其欄位確落於 b97 之後。這是原文結構缺技能名所致，非漏段。
7. **勇者「D 級」**：游離段置於 b3 後，作為 D 級標題；`summary` 取 b2+b3（總描述前兩段），未含 D 級標題。
8. **閻魔 S 級**：text `無`（原文「描述：無」）；D 級「能量池：無」等欄「無」已依規則轉 null（special/price/pool/trees）。其他檔 `attributes`/`special` 內含實義的「無」字句（如「由於沒有技能樹」）保留。
9. **三眼族／精靈 `summary=""`**：等級前只有檔名標題與本質欄，無總描述/描述段。三眼族 attachment `魔彈球` 首行 `魔彈球 C+3000`（原文 b63 即合併名稱與價格），未拆出 price 欄；屬原文如此。
10. **附件 `relation`**：三眼族三筆 `三眼族獨特造物` 為原文技能樹名子串（可接受）；閻魔三筆原為衍生文字，已修為 `神器`。附件 schema 需 relation，三眼族/閻魔的 section title `三眼族科技造物`/`附件` 為結構標題。

## 高風險檔人工抽看

- 雅娜斯特（682 blocks、51 skills、5 個技能樹 section）：levels 5／features 8／skills 51／prose 2；D 級 10 個元素精靈 `雙翼初生體` 及巡禮者／魔語者／通用技能樹順序、技能 name/level/price 與原文區段一致；`地獄浩劫` 的魔王 stat block 留在 effect 內（未拆附件）；技能區段檢查 0 越界。特性 `元素共生契約` 的 10 個元素精靈契約為 skills，規則段為 prose，符合體例。
- 勇者與神魔裔血統：D stray、A 雙分支、S 級；總描述 b2+b3 完整；A 神裔／魔裔 traits 與 b24/b30 行一致；feature `妖力爆發` 文字取 b32，已在灰色點列明。
- 龍魂：段內換行 25 個，B 級屬性行 `耐力 +2 ，感知 +1 ，決心 +4 風度 +4 ，沉着 +1` 原樣保留；9 技能（D4/C2/B3）全數落在各自標題區段，D 技能 `被動`／C `潛龍在淵` 能耗等 meta 與原文一致。
- 魔女：summary 為整段長文；D 特性 `真理追尋之道` 等 12 項、`夜宴`（詳述 `魔女之夜`）對齊 trait；換行合併 1 段。
- 黑暗精靈：4 級 11 特性和 11 feature 一一對應；rank `正負特性`（畏光）原樣。
- 半人馬：D 級「能量池：無」→ pool null；A 級特性和 feature 一致；REG 未引用（本檔無 ref）。summary 取等級前敘述原文 b3。
- 閻魔、羽人：閻魔 3 附件已修 relation；羽人 15 features 含 2 個 `可選`，已在灰色點列明。

## 驗證指令（修後）

- `python build/check_resource_json.py <18 files>` → PASS 18，bad 0。
- `python build/render_resource.py <18 files>` → rendered 18。
- 自寫稽核（18 檔）：strict 非原文 left = 2（皆為本質依目錄／name 依名單，非規則文字）；覆蓋 0 實漏；orphan 0；regex 0；ref 0；notes [] 18/18。
- 收尾已刪除 `_rx9_tmp/` 臨時腳本與備份；未修改其他批次、scripts 或索引/站點檔。
