# 技藝 J8 獨立覆核（RJ8）

- 範圍：`_JIYI_BATCHES.md` J8 名單 14 檔（特殊招式：DOTA能力組、RO系列、元氣彈、兩儀式退魔術、分飛燕、千年殺、呼寄之劍、天罡七星步、天龍吼、封魔傳承、少林七十二絕技、左右互搏之術、心眼真_僞、明鏡止水）、其 `reader/samples/*.html`、本報告。writer 報告僅參考。
- 方法：自寫臨時腳本（`_rj8_*`，收尾已刪）全量重驗；另人工抽看 DOTA、RO、少林、兩儀式、天罡、封魔、左右等高風險檔（其餘亦逐 block 對讀）。原文取自 `R.parse_blocks('資源/技藝/'+rel)`＋`R.parse_strays`。

## 一、總結

- **RESULT: ok（14/14 檔）**；確認錯誤 **2 檔／6 處（已修）**；未修確認錯誤 0；遺留疑義見第五節。
- 原文：**567 blocks＋1 stray**（兩儀式 p137+1），全部有去處；正文無漏段、無摘要改寫。
- 結構：`check_resource_json.py` 14/14 PASS；`levels` 4 rows 必填齊；`features` 0、`traits` 0 ⇒ orphan 0/0、rank 不適用；skills 同名（name+level）重複 0；skills meta 逐值回查原文 miss 0。
- 衛生：玩家 regex **0**、`ref` **0**、`notes=[]` 14/14。
- 統計：levels 4、features 0、skills **171**（DOTA 107）、prose 18、summary 合計 237 字。
- 重跑：修改 2 檔後 `check` 14 PASS / bad 0；`render_resource.py` 重 render 天罡七星步、少林七十二絕技（samples 已更新）；再跑全量腳本保真/覆蓋/正則結果不變。

### 覆核計數（修後）

| 項目 | PASS | FAIL |
|---|---:|---:|
| 原文保真（玩家內容欄位，結構欄除外） | 14 | 0 |
| 原文覆蓋（blocks＋strays） | 14 | 0 |
| 結構（validate／必填／orphan／重複／meta） | 14 | 0 |
| 玩家衛生（regex／ref／notes） | 14 | 0 |
| 段落標籤保留（修前） | 12 | **2**（天罡、少林） |
| 段落標籤保留（修後） | 14 | 0 |

## 二、逐檔結果

| id（省略 `jiyi_`） | blocks/strays | levels | features | skills | prose | summary 字 | 保真 | 覆蓋 | 結構 | 衛生 |
|---|---:|---:|---:|---:|---:|---:|---|---|---|---|
| DOTA能力組 | 10/0 | 4 | 0 | 107 | 3 | 0 | PASS | PASS* | PASS | PASS |
| RO系列 | 43/0 | 0 | 0 | 5 | 0 | 0 | PASS | PASS* | PASS | PASS |
| 元氣彈 | 6/0 | 0 | 0 | 1 | 0 | 0 | PASS | PASS* | PASS | PASS |
| 兩儀式退魔術 | 142/1 | 0 | 0 | 14 | 5 | 0 | PASS* | PASS* | PASS | PASS |
| 分飛燕 | 38/0 | 0 | 0 | 1 | 1 | 46 | PASS | PASS* | PASS | PASS |
| 千年殺 | 6/0 | 0 | 0 | 1 | 0 | 0 | PASS | PASS* | PASS | PASS |
| 呼寄之劍 | 68/0 | 0 | 0 | 8 | 1 | 0 | PASS | PASS | PASS | PASS |
| 天罡七星步 | 75/0 | 0 | 0 | 7 | 1 | 56 | PASS | PASS* | PASS | PASS |
| 天龍吼 | 13/0 | 0 | 0 | 1 | 0 | 0 | PASS | PASS* | PASS | PASS |
| 封魔傳承 | 49/0 | 0 | 0 | 15 | 3 | 0 | PASS | PASS* | PASS | PASS |
| 少林七十二絕技 | 81/0 | 0 | 0 | 7 | 1 | 135 | PASS | PASS | PASS | PASS |
| 左右互搏之術 | 18/0 | 0 | 0 | 1 | 3 | 0 | PASS* | PASS | PASS | PASS |
| 心眼真_僞 | 11/0 | 0 | 0 | 2 | 0 | 0 | PASS | PASS* | PASS | PASS |
| 明鏡止水 | 7/0 | 0 | 0 | 1 | 0 | 0 | PASS | PASS* | PASS | PASS |

`*` 僅結構性例外（標題／段名／欄位拆分），見第三節；非正文缺漏。

## 三、已修確認錯誤（2 檔／6 處）

1. **jiyi_天罡七星步**（3 處）：原 block 34、64、75 分別以「增幅：」「增幅：」「研發：」開頭的段落，writer 轉入 effect 時被 `strip_prefix` 吃掉段標（與共同規格「增幅／研發…保留標籤併 effect」及 writer 報告所稱「保留標籤」不符）。已還原為
   - 天璣 effect 第二段「**增幅：**在施展本能力時，…」
   - 開陽 effect 第二段「**增幅：**施展本能力時，…」
   - 瑤光 effect 第二段「**研發：**你可以支付B+2000…」
2. **jiyi_少林七十二絕技**（3 處）：原 block 56、68、81 的「增幅：」段標同樣被吃；已還原大韋陀杵、大力金剛指、須彌山掌三招 effect 第二段的「**增幅：**」。

- 修法：只改 effect 字串前綴，未動其他字；修後逐行回原文子串 0 miss；`check` PASS、`render` 成功。
- writer 報告相關兩處不實：稱分飛燕已含分隔線、稱天罡已保留增幅／研發標籤（實際未含／未留）；前者列為可接受格式排除，後者已修。

## 四、原文覆蓋與例外

- 共 567 blocks + 1 stray，全數有去處；**無漏段**。下列為不能逐字整個 block 子串、但屬結構拆分/格式排除者：
  1. **段內 CRLF→單空格**（披露）：DOTA（10 blocks 中 7）、千年殺（block 1）、心眼（block 2）。文字與標點不改；心眼「需要：白刃或肉搏   5  ，沉着  5」為原 block 多個 `\r\n` 折成 3/2 空格，非改字。
  2. **標題行拆欄**：DOTA/RO 頁標題；RO block 2/7/14「禪心 D+1000」等拆 name+price；元氣彈 block 1 拆 name+price+prerequisite；千年殺 block 1 拆 price+name；封魔 14 個招式首行（block 6…47）拆 name+price+cost；天龍吼/心眼 2 招/明鏡 block 1 拆 name+price。所有欄位值均逐字回原文找到（meta miss 0）。
  3. **兩儀式**：頁名＋4 個招式名原文含尾句號「。」（block 52/59/82/109，另有頁名），name 只去尾標點；prose 標題「背景」「B 級招式」為結構性標題（原文無此小標）；1 stray 已正確插在 p137「…這代表着：」之後、p138「攻擊高達…」之前，位於「無垢識 - 空之境界」effect。
  4. **分飛燕**：block 12 裝飾分隔線「―――…」略過；block 13「《分飛燕》臺詞」作 prose 標題；歌詞（至「合：…」）全在。
  5. **左右互搏之術**：block 3「類型：技藝」DROP — schema 已有 `type:"技藝"`，資訊等價，合理；其餘 block 2/4/5–18 全在。
  6. section 標題（「主體等級」「技能」「特性詳述」等）為結構欄，不列保真檢核。

## 五、高風險檔抽看要點

- **DOTA能力組**：107 招由原文 107 個「動作：」行依序錨定；以腳本重建原行錨（level、name、flavor、action）與 JSON 對齊，107/107 一致（D19/C41/B35/A12；差別僅 3 招原文「動作： 1 輪…」欄前空格）。price 皆與級別一致（D+500/C+1000/B+2000/A+4000）；`能量`→cost、`冷卻`整行→note；block 4「粘性燃油」續段已併前招 effect；prose「技能列表中」保留消耗法力/冷卻規則。
- **RO系列**：5 skills（禪心、蓄氣、爆氣、戰天鬥地、彈指貫天地）；top essence=魔幻本質；爆氣 prerequisite=蓄氣；戰天鬥地 [30]「可支付 D+500 升級爲彈指貫天地」已併 effect；meta（迅捷/反射、能耗、射程/範圍/目標/持續）逐值在原文。
- **少林七十二絕技**：7 skills＝3 篇少林心法（branch 少林心法、action 被動）＋4 絕技（branch 原小標 D/C/B 級七十二絕技）；summary 取 block 26 描述＋27；essence 特異本質；prerequisite 僅燃木刀法有；增幅 3 段已補標籤。
- **兩儀式退魔術**：14 skills（D6/C6/B2）、5 prose、1 stray；各招 name/level/price/effect 邊界正確；B 兩招 long effect 全留；stray 位置正確。
- **天罡七星步**：7 skills（天樞/天璇/天璣/天權/玉衡/開陽/瑤光）；essence/prerequisite/summary 正確；「開陽 B + 2 000」原空格保留；增幅×2、研發×1 已補標籤。
- **封魔傳承**：15 skills（力士 7、遊俠 7、十年霜刃 1）branch 正確；首行 name+price+cost 拆分正確（含「羚羊掛角 :A+6000」「迴風拂柳…消耗 0」）；[31] 例、[40] 若因此而死均併入各自 effect；迴風拂柳無 flavor→text=null；未誤吃下一招。
- **左右互搏之術**：oncePrice「dd 級 +2000」、prerequisite「沉着值高於智力值」；1 skill（level DD、text=block 5–10）；進化/變體/特殊三 prose 完整（特殊前綴作標題）；block 3 類型合理 DROP。

## 六、遺留疑義（均未改）

1. **兩儀式定價單位**：原文 D「每一項的價格爲 D+1000，兩項一起購買是 DD+1500」、C/B 同理；推知「每一項」指系列（D 有虎落笛、無明之月兩系列），但 JSON 給系列內每一招都標同價（14 招全部帶價），可能令玩家誤讀為逐招可購、總價放大。schema 無系列／合購價欄位，writer 報告亦已列；維持原樣，建議日後以 branch/系列價另行處理。
2. **兩儀式 series 未分組**：skill branch 全 null，系列（虎落笛/無明之月等）只能由名稱辨識；非文字錯誤。
3. **心眼/明鏡的「需要：」**：原文欄名為「需要」非「前提」，JSON 保留在 text/effect，prerequisite=null；資訊未失，屬表示取捨。
4. **心眼空間**：text「需要：白刃或肉搏   5  ，沉着  5」的多重空格依 CRLF 合併規格；若日後依原文 CRLF 合併「單空格」字面，應為「…肉搏 5 ，沉着 5」，但與 writer 現用 clean 一致，本次不動。
5. **左右 level 大小寫**：原文價格為小寫「dd 級 +2000」，skill level 記為「DD」（大小寫差異）；oncePrice 保留原文小寫。
6. **DOTA/RO 頁名**：原文頁題「dota （ 2 ）能力組」「RO 技能」與名單 name（DOTA能力組、RO系列）不同，依名單輸出，已列結構例外。
7. **DOTA 冷卻欄**：schema 無冷卻欄，整行「冷卻：X」放 note（含「無」），非遺漏。
8. **分飛燕動作欄**：原文「動作；移動動作啓動」（分號）→ action「移動動作啓動」；分隔線不保留。

## 七、檔案變更

- 修改：`data/jiyi/jiyi_天罡七星步.json`、`data/jiyi/jiyi_少林七十二絕技.json`；重 render 對應 `reader/samples/*.html`。
- 新增：本報告。臨時腳本 `work/rules-research/_rj8_check.py`、`_rj8_fix.py` 收尾已刪。
- 未改其他批次、scripts，未跑索引／站點腳本。
