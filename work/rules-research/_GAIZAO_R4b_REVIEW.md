# R4b 獨立覆核｜GZ9（20 檔）

- 日期：2026-12-28
- 範圍：GZ9 名單 20 檔 `data/gaizao/*.json`（空間震精靈十質點、空間震精靈改造（總綱）；正義天使、墮落天使、正義星靈（總綱）、保護者／烈陽／皎月／暮光／戰爭星靈、星靈改造（總綱））；`reader/samples/` 20 頁；本報告。
- 原文：`build.rule_digest.parse_blocks('資源/改造/魔幻本質類改造/' + rel)` 重抽，**不採用 writer 報告的計數與自檢結論**。md-v2 僅抽查互證。
- 方法（自寫腳本，未沿用 `_GAIZAO_GZ9_build.py --audit`）：
  1. 以指定玩家欄位逐段（`\n\n`）做原文 blocks 精確子字串比對，列非原文段與欄位。
  2. 逐 block 找落點（原文精確命中、去欄位前綴、特性行拆名、等級標題）；另以**獨立解析**按「價格」定位每個 level row 的區間，核對 price/attributes/pool/trees/special/trait line 是否落在自己那一級，檢查 label/level。
  3. skills 逐技能按「技能名→下一個技能名／下一級標題」界定區間，核對 price/action/cost/range/area/target/duration/dc/text/effect 等皆在自身區間，且 text/effect 不含其他技能名或等級標題。
  4. 結構 orphan/rank/重複/必填/空 text；正則、notes、ref、頂層 schema/id/source/name。
  5. 官方 `check_resource_json.py`、`render_resource.py` 實跑；渲染頁抽查。

## 總結

| 覆核項 | 結果 | 實測 |
|---|---|---|
| 原文保真 | **PASS 20/20** | 玩家欄位切段後全為原文 blocks 子字串；**0 段改字／摘要／補寫**（僅下列結構性推算標籤不在原文，另計） |
| 原文覆蓋 | **PASS 20/20** | 20 檔 blocks 合計 **1447**，全部有落點，**0 漏段**（結構性標題 9 行未另存別名，見 §2） |
| 結構 | **PASS 20/20** | 58 levels、172 features、15 skills、1 attachment、4 prose；trait↔feature 雙向 orphan 0、rank mismatch 0、重複 0；level text 空值皆因原文本無各級「描述」（非漏收） |
| 技能／裝備／總綱 | **PASS** | 6 檔技能 15 條邊界正確，無吃下一技能標題／等級；正義天使武器 1 件（blocks 37–65）；2 總綱＋正義星靈（總綱）核對通過 |
| 玩家向衛生 | **PASS 20/20** | 指定 regex 全字串 0 命中；`notes=[]`；無 `ref`；id/type/source/schema 全符 |
| 官方驗證 | **PASS 20/20** | check `files 20 bad 0`（exit 0）；render `rendered` 20（exit 0）；渲染頁無 `extra-features`／「其他特性」 |
| 修正 | **1 檔 1 處** | `gaizao_第三質點-理解.json` B 級「提升-天使：刻刻帝」錯掛同名 C 級全文，已修（見 §3） |

## 1. 原文保真

- 逐檔切段比對：summary、levels 的 text/special/attributes/price/pool/trees、traits.name/rank、features.name/text/rank、skills 各文字欄、attachments.text、prose.text 全部可回原文 blocks；**未發現非法改字、改標點、摘要、補規則**。
- 非原文段僅 6 處結構性文字（其餘皆原文）：
  - `正義天使` attachments[0].relation = `專屬武器`（schema 結構值）。
  - 由價格推得、原文無級標題的 label：`第八質點-榮耀` `BB級`、`正義星靈_總綱` `D級`、`暮光星靈` `D級`（另有 `第二質點-智慧` `C級`、`第十質點-王國` `B級` 屬同型推算，因字串恰也在原文出現而未落入 non-orig 清單）。屬灰色取捨，見 §4。
- CRLF 未改；`第三質點` 描述內原文即含 `\r\n`，原樣保留。

## 2. 原文覆蓋（1447 blocks）

- 1447/1447 有落點：標題／本質／前提／頁首描述→name/essence/prerequisite/summary；價格、屬性、能量池、技能樹、特性、特殊→level row；特性段含「解鎖技能」段全文→feature.text；技能 stat→skills；正義天使武器→attachments；總綱→summary＋prose；`無`→null/[]。
- 9 行特性段首帶括號別名（第九 1、第五 4、第四 4，如 `天使：破軍歌姬（Gabriel）：`、`提升-天使：灼爛殲鬼（Camael）：`、`提升-天使：冰結傀儡（Zadkiel） ：`）：別名後綴未另存為玩家文字，段首其後正文完整在 feature.text，判定為結構性標題／別名，非漏段。
- `技能樹：無`、`能量池：無`、`特殊：無` 以 null/[] 表示；各級無「描述」欄者 text=null（質點十檔全數、墮落天使 A 等），非漏收。
- 總綱：空間震精靈總綱 17 blocks → summary＋3 prose；星靈改造總綱 10 blocks → summary＋1 prose（含六星靈名單）；皆無漏段。

## 3. 確認錯誤（已修，1 檔 1 處）

### F1 — `gaizao_第三質點-理解` B 級「提升-天使：刻刻帝」掛錯文、上一個特性吃進七之彈

- 原文證據（1-based blocks）：
  - block 94 `提升-神威靈裝三番：`；95–97 為該特性正文（敏捷感知+4、致命抵禦 5 次、不懼偷襲提升至 B 級）。
  - block 98 `召喚天使後你解鎖一個新的技能：七之彈（Zayin）`；99–109 為七之彈 stat 與效果，止於「這是一個B級時間律的效果。」
  - **B 級原文沒有「提升-天使：刻刻帝：」段首**（與 D 級缺「天使：刻刻帝：」同型）。
- 修正前 JSON：
  - B「提升-神威靈裝三番」text 447 字，把 blocks 98–109 的七之彈全文吃進尾端（跨特性污染）。
  - B「提升-天使：刻刻帝」text 343 字，被同名 C 級全文（四之彈 Dalet）覆蓋，與 C 級完全相同。
- 最小修正（只改兩個 feature.text，逐 block 取原文，不改字）：
  - B「提升-神威靈裝三番」= blocks 95–97，共 3 段。
  - B「提升-天使：刻刻帝」= blocks 98–109，共 12 段（召喚句、七之彈、動作/能耗/射程/目標/範圍/持續/描述/效果）。
- 修後重跑：check `files 20 bad 0`、render 20/20、orphan 0、rank 0、regex 0、覆蓋 1447/1447、技能／特性邊界複驗 0 錯；渲染頁 B 級兩特性文字正確。僅改 `data/gaizao/gaizao_第三質點-理解.json`（及其 samples 重 render）。

## 4. 灰色取捨／疑點（未改，列報告）

1. **缺級標題以價推**：`第八質點-榮耀`（無級標題，價格 `BB+8000` → level `BB`、label `BB級`）、`第十質點-王國`（`B+4000` → B/B級）、`第二質點-智慧`（`C+2000` → C/C級）、`暮光星靈`（C/B/A 有標題，首段價格 `D+500` → 隱式 D/D級）、`正義星靈（總綱）`（`D+1000` → D/D級）。暮光與正義星靈的隱式 D 有清楚分級結構，合理；第二／第八／第十為單價頁且特殊行含「一次性改造」，level 取價格前綴而 label 非原文。與 R2a 對單價頁「level 取價格前綴」先例一致，且品牌語意可爭，**列疑點待維護端裁定**（若改為 level `一次性`，須同步調整特性和價位呈現）。
2. **`正義星靈（總綱）` 實為 D 級頁**：原文僅 13 blocks，含完整 D 級欄位（前提、價格、屬性、能量池魔力、技能樹無、特性 2、特殊、描述、兩特性全文），故 levels 1＋features 2 正確；前提放頂層、summary 空、D row.text 存描述，合理，非「只有 prose 的系列頁」。
3. **`第三質點-理解` D 級「天使：刻刻帝」無段首**：feature.text 自 block 15 起至 block 55（長針／短針武器資料、刻刻之彈、一之彈、二之彈），原文包一整塊；把武器與解除技能全文留在該特性可接受（與 B 級修正後同型），未造 skills／未漏段。是否應拆 prose 屬風格取捨。
4. **`正義天使` B 特性名異文**：特性行 `聖火飛翼（雙特性）`，正文段首 `天使羽翼：`；feature.name 取特性行名、text 去正文段首前綴，rank 一致，可接受（與 R2b 先例同型）。異文 `天使羽翼` 未保留，屬原文自身不一致。
5. **無詳述 trait 以屬性值／同名特性充 text**：`加值轉換`（多檔；有詳述者用自身級全文，如王冠用 D 級句；無詳述者用該級屬性值 `見靈裝`，如第七質點等）；`正義天使` C「光明生物」、`墮落天使` C「黑暗生物」無詳述 → text = 該級屬性行 `智力+3，耐力+3`；`墮落天使` C「束縛的雙翼」無 C 級詳述 → 用 B 級全文。皆為原文文字、非捏造，為維持 text 非空與 orphan 0 的權宜；語意上屬性行不等於特性規則，**列疑點（建議維護端決定是否允許 text 為空或改放佔位說明）**，未改。
6. **essence 多為 null**：17 檔原文無「本質：」欄，未依目錄推補；僅空間震精靈總綱、暮光星靈、星靈改造總綱為 `魔幻本質`。正確。
7. **summary 取捨**：質點頁 summary 含頁名、識別名／代號、描述，第七並含頁首級特殊句；各星靈頁 summary 空、敘事在 level.text；總綱 summary 為總描述。皆原文、未重複塞規則，可接受。
8. **技能等級取自價格**：`第二質點-智慧`「未來記載」price `A+4000` → skill.level `A`（頁面主等級 C）；skill branch/樹 feature 用去「開啓」之樹名「智慧技能樹」。技能本身價位為 A，取 A 合理；未另建 skills 的質點檔，其解鎖技能全文留在對應 feature（未漏段，與原文無正式技能樹一致）。
9. **無技能樹頁不建 skills**：王冠等 9 質點頁原文「沒有技能樹」或無技能樹欄；未拆 skills，解鎖技能全文留在 feature。可接受，若維護端要求統一拆技能需另案。

## 5. 人工抽查高風險檔（均核對原文）

- 正義星靈（總綱）：見 §4.2；prerequisite 正確、D 級欄位完整。
- 第八／第十／第二／暮光：見 §4.1；等級欄位各自落在原文正確區間（屬性、能量池、特殊、特性行），無錯配。
- 第三質點 D「天使：刻刻帝」：見 §4.3；B 級錯掛已修（§3）。
- 正義天使 B「聖火飛翼 vs 天使羽翼」：見 §4.4；A「聖裁之刻」止於 block 35，未吃入 block 36 起的星界之劍“美德”，武器 blocks 37–65 完整入 attachments，未漏 block 66 技能樹標題（作為 tree 位置，不進武器 text）。
- 無詳述 trait：見 §4.5。
- 技能邊界：正義天使／墮落天使／保護者／戰爭各 3、暮光 2、第二 1；末技能皆到檔尾、無殘留段；text/effect 無下一個技能名或等級標題；`關鍵字／專業／威力值／成份` 等 meta 照原文；`價格：B+ 3 000` 等空格原樣保留。

## 6. 驗證紀錄（修正後實跑）

```text
python build/check_resource_json.py <20 檔>  → files 20 bad 0（exit 0）
python build/render_resource.py <20 檔>      → rendered 20（exit 0）
self audit（保真／覆蓋／orphan／rank／正則／notes／ref）→ 非原文結構值僅列於 §1；覆蓋 1447/1447；orphan 0；rank 0；regex 0；notes []；ref 無
```

- 重 render 的 20 個 `reader/samples/gaizao_*.html` 已更新；未跑索引／站點腳本；未改其他批次、scripts、writer 報告。
- 臨時覆核腳本與輸出（`_r4b_*`）已清除。

## 7. 結論

**RESULT: ok** — GZ9 共 20 檔；原文保真／覆蓋（1447 blocks）／結構／衛生全數通過；發現並修正 1 檔 1 處確認錯誤（`gaizao_第三質點-理解` B 級「提升-天使：刻刻帝」錯掛／七之彈被吞），其餘 9 項灰色取捨（缺級標題以價推、無詳述 trait 以屬性充 text 等）列明未改，待維護端裁定。
