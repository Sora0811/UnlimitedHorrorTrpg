# 血統批次 X8 獨立覆核（RX8）

- 範圍：`_XUEZAO_BATCHES.md` 的 **X8 17 檔**（悲風血統、戈隆血統、毒茸之侵略者、流魂街居民血統、清純的黑龍姬、白子之龍、神血英雄、聖寶石體質、聖戰天使、魔物娘史萊姆、猴子人、貓怪之靈、賢狼、仙民血統、泰坦、淮陰柳氏、牛頭人）。
- 方法：自寫腳本（`work/rules-research/_rx8_*`，收尾已刪）逐檔 `R.parse_blocks('資源/血統/'+rel)`＋`parse_strays`；全量檢查玩家欄位→原文子串、block/stray 覆蓋、levels 屬性/價格/能量池/技能樹/特性/特殊/描述、skills 全 meta 與所屬技能區段、orphan/rank/duplicate、regex/ref/notes、官方 check。人工抽看：聖戰天使、流魂街居民血統、魔物娘史萊姆、清純的黑龍姬、神血英雄、悲風血統、泰坦、淮陰柳氏。
- 結論：**無確認實錯、未改任何 JSON**。玩家文字只有 3 個已披露的後設/目錄例外；12 個覆蓋殘差全為標題、來源引用、欄位小標或已披露異名，非漏段。

## 總結

| 項目 | 結果 |
|---|---|
| 原文保真 | 17/17 PASS；玩家文字逐段回查 0 實錯（3 個下述例外） |
| 原文覆蓋 | 1505 blocks + 2 strays 全有落點；實質漏段 0（12 個殘差皆非內容） |
| 結構 | 17/17 PASS；76 levels、203 traits、239 features、42 skills、7 attachments、12 prose；rows 必填缺 0；features text 空 0；同鍵重複 0 |
| traits↔features | trait→feature orphan **0**、rank mismatch **0**；features 多出 trait **36**（皆已列明） |
| skills/附件 | 聖戰 22、史萊姆 20；全部 42 技能的 action/cost/range/area/target/duration/prerequisite/price/level 與原文所屬區段一致；無誤吃下一技能標題 |
| 玩家向衛生 | regex **0**、ref key **0**、notes=[] 17/17 |
| 官方檢查 | `check_resource_json.py` 17 檔 → **files 17 bad 0**；`render_resource.py` → **rendered 17**（samples 已更新） |
| 修正 | JSON **0 檔 0 處**；samples 17 個重 render |

### 逐檔計數

| 檔 | levels | features | skills | attach | prose | extraF | 結果 |
|---|---:|---:|---:|---:|---:|---:|---|
| 悲風血統 | 5 | 14 | 0 | 0 | 0 | 0 | PASS |
| 戈隆血統 | 5 | 11 | 0 | 0 | 0 | 0 | PASS |
| 毒茸之侵略者 | 5 | 12 | 0 | 0 | 0 | 0 | PASS |
| 流魂街居民血統 | 5 | 11 | 0 | 0 | 2 | 0 | PASS（S 疑點） |
| 清純的黑龍姬 | 4 | 9 | 0 | 1 | 0 | 1 | PASS |
| 白子之龍 | 5 | 10 | 0 | 0 | 0 | 0 | PASS |
| 神血英雄 | 4 | 12 | 0 | 0 | 0 | 1 | PASS |
| 聖寶石體質 | 5 | 18 | 0 | 0 | 0 | 0 | PASS |
| 聖戰天使 | 4 | 43 | 22 | 5 | 7 | 33 | PASS |
| 魔物娘史萊姆 | 4 | 18 | 20 | 1 | 2 | 1 | PASS |
| 猴子人 | 5 | 10 | 0 | 0 | 0 | 0 | PASS |
| 貓怪之靈 | 4 | 13 | 0 | 0 | 0 | 0 | PASS |
| 賢狼 | 4 | 9 | 0 | 0 | 0 | 0 | PASS |
| 仙民血統 | 5 | 17 | 0 | 0 | 0 | 0 | PASS |
| 泰坦 | 5 | 16 | 0 | 0 | 0 | 0 | PASS |
| 淮陰柳氏 | 4 | 8 | 0 | 0 | 1 | 0 | PASS |
| 牛頭人 | 3 | 8 | 0 | 0 | 0 | 0 | PASS |

## 原文保真例外（皆已披露，不計實錯）

1. **流魂街居民血統**：S 列 `label` 為 `S 級：驕矜的新貴`。原文無 S 級標題，只有 block 43 `價格：驕矜的新貴` 與 block 44 `價格：S+14400`；label 為結構性重建，`price` 取 block 44。
2. **魔物娘史萊姆**：頂層 `name` 取批次名 `魔物娘史萊姆`，原文頁題為 `魔物娘 - 史萊姆`（名稱依名單）。
3. **仙民血統**：原文無「本質」欄，`essence=魔幻本質` 依目錄回填（已披露）。

另外，7 個 attachments 的 `relation`（清純 1、聖戰 5、史萊姆 1）、聖戰 4 個技能樹（說明）prose title 為後設結構標籤，不是玩家規則正文；不屬原文保真欄位。

## 原文覆蓋殘差（12，皆已解釋）

- 頁名/來源引用（6）：戈隆 b1 `（來源：魔獸世界）`；流魂街 b1 `（來源：BLEACH）`；清純 b1 `（僞）`；魔物娘 b1 頁題；猴子 b1 `猴子血統`；賢狼 b1 `賢狼變化`（頁題/名稱依名單）。
- 異名詳述小標（5）：流魂街 b41 `聞見的止符：`→trait `聞見的異辭`；清純 b33 `幽蘭之火：`→trait `幽藍之火`；神血 b26/b33 `神性增強：`→trait `提升――神性增強`；聖戰 b14 `同契：`→trait `同 契`。
- 流魂街 b43 `價格：驕矜的新貴`：作為 S 列 label 的來源，非規則正文。
- strays：悲風 `紳士哲學` 已入 A 級 feature；神血 `神行凌空` 已入 B 級 `提升―― 神行凌空`（D 級同名 body 另在 b11）。

## 高風險檔人工核對

- **聖戰天使**：D/C/B 各 11 個 `煌環-X` 變體（共 33）全部保留為 extra feature（trait 行只有 `煌環`）；D `同 契`/`煌環` 等正文完整。22 技能按 D 12、C 4、B 4、A 2 分段；5 個武器模板、7 個 prose（購買特殊、模板導言、核石能量、4 樹說明）與原文一致；`特殊：同類煌環效果不會疊加。` 已內嵌於 `煌環` feature 正文。
- **流魂街居民血統**：S 標題異常如上；A `聞見的異辭` 配 b41 正文；D `改造封鎖` 無正文，feature text 佔位；原件無 S 標題，未見構造性規則遺漏。
- **魔物娘史萊姆**：b15 以換行同時含 `雜食者` 與 `新生`，已拆為兩個 feature，兩段正文皆覆蓋；D/C/B/A 的 `失去基因鎖` 取總描述原句作 text，B `液化` 無詳述故佔位；B `水中君王` 為 sources 有正文但 trait 行未列的 extra；20 skills 與洋裙附件全數對應。
- **清純的黑龍姬**：D `龍息` 無詳述故佔位，`龍火引爆` 為 trait 行未列但原文有正文的 extra（D 特殊句另給一個額外特性，寫者取捨已披露）；B `幽藍之火`/`幽蘭之火` 異名依 trait 名配對；黑紗扇完整入附件。
- **神血英雄**：D `神行凌空` b11 與 B stray「完美/增加10米」升級分列；B/A `提升――神性增強` 對應同名詳述；D `英雄體魄` 為 extra、`迅捷如風` 無正文故佔位。
- **悲風血統**：A `紳士哲學` 游離段已補入 feature；其餘 53 blocks 無漏段。
- **泰坦**：D–S 五列；D `泰坦血脈（正負特性）` 等 rank、C–S 提升特性雙特性/無都依原文；16 features 無 orphan。
- **淮陰柳氏**：summary 1028 字（blocks 3–11）完整；block 12「可選規則」入 prose；D–A 四列無 S，符合原文。

## 疑點／未修改

1. **流魂街居民血統 S header**：原文明顯把標題寫成 `價格：驕矜的新貴`，下一行才是 `價格：S+14400`。JSON label 的重建是必要結構修補，但字面不是原文；保留現狀，交原典裁定正確級名。
2. **特性名 vs 詳述小標異名**：全程依 trait 名作 feature.name、詳述 body 貼入；已列於上方覆蓋殘差。若原典其實是頭行漏字，需另校，非本次可證實的資料錯誤。
3. **無詳述 feature 佔位**：戈隆 S `單屬性上限突破`、毒茸 S `播撒散下虛空的果實`、流魂街 D `改造封鎖`、清純 D `龍息`、神血 D `迅捷如風`、聖寶石 A `提升 - 魔力提升`、魔物 B `液化` 等以名稱或屬性句作 text；皆為原文子串、不補規則。
4. **extra features（36）**：聖戰 33 個 `煌環-X`＋清純 `龍火引爆`＋神血 `英雄體魄`＋魔物 `水中君王`；原文有獨立詳述但 trait 行未列，保留並列明。trait→feature 雙向核心檢查為 0 orphanT、0 rank mismatch。
5. **rank 嵌入 name**：如戈隆 `提升雙特性――獨眼的巨獸`、賢狼 `提升雙特性 - 變身能力`，name 保留原文、rank 另填 `雙特性`；屬體例慣例，未改。

## 執行紀錄

- 修改前：無確認錯誤，未改 JSON。
- `python build/check_resource_json.py <17 檔>` → `files 17 bad 0`。
- `python build/render_resource.py <17 檔>` → `rendered 17`；抽驗 samples 含 `S 級：驕矜的新貴`、`煌環-地`、`史萊姆洋裙`、`神行凌空`、`紳士哲學`。
- 獨立腳本：FID_BAD 3（全為上述例外）、保真 WS 0、LEVEL 0、SKILL 42/42 區段/META 0 錯、orphanT 0、orphanF 36、rankMismatch 0、duplicates 0、regex 0、ref 0、notesBad 0、checkFail 0。
- 收尾：已刪除 `work/rules-research/_rx8_*` 臨時腳本與輸出；未改其他批次、scripts、索引/站點檔。

**RESULT: ok** — X8 17/17 PASS；確認實錯 0 檔 0 處（未改 JSON）；覆蓋 1505 blocks＋2 strays 無實質漏段；36 個 extra features 已列明，官方 check/render 17/17 通過。
