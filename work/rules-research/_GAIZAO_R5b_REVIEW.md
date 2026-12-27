# R5b 獨立覆核｜GZ11 魔幻本質類改造（10 檔）

- 日期：2026-12-28
- 範圍：`_GAIZAO_BATCHES.md` GZ11 名單 10 檔（菲特身體改造、虛化改造、黃金妖精、黑皇帝序列、傳承記憶_夙慧覺醒、奪心魔、龍脈改造、魔法少女、魔裝改造、魔靄領主）。
- 方法：**自寫腳本**重抽原文（`R.parse_blocks('資源/改造/魔幻本質類改造/'+name)`），不沿用 writer 的 Track/self-check；JSON 只信任權威 blocks。md-v2 僅作互證。
- 範圍限制：只改本批 10 檔 JSON、重 render 的 10 個 `reader/samples`、本報告與臨時腳本；未改其他批次、scripts、未跑索引/站點腳本。

## 總結

- **RESULT: ok**。確認 1 類錯誤（`source` 重複 `資源/改造/` 前綴），**10 檔 × 1 欄 = 10 處，已全數最小修正**；修正後重跑 check/render 與全部獨立檢查通過。**0 未修確認實錯**。
- 原文保真硬錯 0；覆蓋 1014/1014（6 段 meta/標題 + 3 段魔法少女級首拆分，均已說明）；traits↔features 92↔92 orphan 0；玩家向衛生全 0；check 10/10 PASS、render 10/10。

| 檔 | blocks | strays | L/F/S/P | traits↔features | 逐段 exact | CRLF 合併 | 非原文硬錯 | check | render |
|---|---:|---:|---|---|---|---:|---:|---|---|---|
| 菲特身體改造 | 666 | 0 | 5/18/44/2 | 18↔18 | 845 | 6 | 0 | PASS | OK |
| 虛化改造 | 15 | 0 | 1/1/0/0 | 1↔1 | 22 | 0 | 0 | PASS | OK |
| 黃金妖精 | 50 | 0 | 3/11/0/0 | 11↔11 | 100 | 2 | 0 | PASS | OK |
| 黑皇帝序列 | 40 | 0 | 4/13/0/3 | 13↔13 | 133 | 0 | 0 | PASS | OK |
| 傳承記憶_夙慧覺醒 | 26 | 0 | 4/10/0/0 | 10↔10 | 82 | 0 | 0 | PASS | OK |
| 奪心魔 | 31 | 0 | 3/6/0/0 | 6↔6 | 60 | 0 | 0 | PASS | OK |
| 龍脈改造 | 52 | 0 | 5/14/0/0 | 14↔14 | 120 | 1 | 0 | PASS | OK |
| 魔法少女 | 42 | 0 | 3/8/0/1 | 8↔8 | 85 | 0 | 0 | PASS | OK |
| 魔裝改造 | 39 | 0 | 4/7/0/0 | 7↔7 | 75 | 1 | 0 | PASS | OK |
| 魔靄領主 | 53 | 0 | 1/4/4/0 | 4↔4 | 82 | 0 | 0 | PASS | OK |
| **合計** | **1014** | **0** | **33/92/48/6** | **92↔92** | **1604** | **10** | **0** | **10/10** | **10/10** |

- Fidelity 段數：全檔抽出 1633 段；扣除 19 段 app 側結構標題（主體等級×8、特性詳述×10、專屬物品升級規則×1）後，玩家文字 1614 段＝1604 段精確原文子串 + 10 段 CRLF 合併（允許例外）；0 段需去空白/改字才命中。
- L/F/S/P＝levels／features／skills／prose 數。skills：菲特 44＝命運改造計劃技能樹 27（D6/C8/B5/A8）+ 專屬物品 17（D5/C4/B4/A4）；魔靄 4。

## 已修：F1 `source` 重複前綴（10 檔）

- 原文/規格證據：`_GAIZAO_COMMON_BRIEF.md` 規定 `source("資源/改造/"+rel)`，GZ11 的 rel 為 `魔幻本質類改造/<name>`；pilot 慣例為 `資源/改造/特異本質改造/不死人`。權威原文實際位於 `Resource/資源/改造/魔幻本質類改造/<name>/index.html`。
- 修正前 10 檔皆為 `資源/改造/資源/改造/魔幻本質類改造/<name>`（不存在的路徑）；修正後 `資源/改造/魔幻本質類改造/<name>`（全部目錄實測存在）。
- 最小修正：只改頂層 `source`，其餘欄位未動；10 檔重 render。
- 根因（供主線注意）：`_GAIZAO_GZ11_build.py` 內 `SRC='資源/改造/魔幻本質類改造/'`，又寫 `'資源/改造/' + SRC + name`。**若重跑該 build script 會重現此錯**；本次依範圍未改 writer 的 build script，主線若要重跑請先修該行（或改用已修 JSON）。
- 為何 writer self-check 沒抓到：其 audit 不驗 `source` 是否存在/符合名單，且回原文檢查採空白正規化，沒有獨立核對 source。

## 原文保真（自行受控）

- 我先抽取全部玩家文字（summary、essence、prerequisite、oncePrice、levels 的 text/special/attributes/price/pool/trees、traits name/rank、features name/text/rank、skills 全部文字欄、prose.text、section 標題），按 `\n\n` 切段後先試**精確子串**；失敗者才做空白正規化並人工核對。
- 結果：非結構標題 1614 段，1604 段精確命中；10 段僅空白差異，全部確認為**原文段內 CRLF→單一空白**（逐段檢查 raw block：CRLF 數 1~2，無 LF/CR；其他非空白字元完全相同），與 writer 報告 §9 披露一致：
  - 菲特：blocks 313（力場系-防護服 text）、485（光子靈槍-繁星飛耀 effect）、499（雷子靈槍 text）、518（雷神震怒 effect）、578（雷牙裂霸 text）、636（雷冕聖刃 effect）＝6 段。
  - 黃金妖精：43（此時此刻的光輝）、46（妖精鄉之門）＝2 段。
  - 龍脈改造：22（龍之貪婪）＝1 段；魔裝改造：34（A 級 TYPE ZERO 描述）＝1 段。
- 無「只去空格才命中」（即無刪字/增字/改標點）；10 檔 strays 全 0。
- 19 段非原文結構標題屬 schema/UI 側（主體等級、特性詳述、專屬物品升級規則），非玩家規則文字，沿用 pilot 慣例，不視為改字。

## 原文覆蓋 1014/1014

- 1005 段可直接在 JSON 找到去處；其餘 9 段已逐一確認：
  - meta（標題/作者/來源）：菲特 1（名稱+來源）、3（作者）；黃金妖精 2（來源）、4（作者）；傳承記憶 1（標題）；龍脈改造 1（標題）＝6 段。
  - 魔法少女 5／21／33：級首 `D 級魔法少女`、`C 級治癒系魔法少女`、`B 級致鬱系魔法少女`，被拆成 `label`（D 級/C 級/B 級）＋`row.text`（魔法少女／治癒系魔法少女／致鬱系魔法少女），內容完整去重後無漏。
- 各級 row 的 price/attributes/special/traits/trees/text 逐段回查**該級原文區間**（菲特 6–21/22–34/35–45/46–56/57–68；其他 7 檔同法），全 OK、無跨級錯掛。
- 覆蓋與 writer 報告表一致；差異僅在 writer 把「meta 也算已覆蓋」，本覆核把 6 段 meta 與 3 段級首拆分明列。

## 結構、orphan、skills

- 10 檔頂層鍵皆為規格 11 欄；無任何 `ref` 鍵；notes 全 `[]`；levels rows 必填 8 欄齊全，features text 全非空。
- traits↔features（同 level/name/rank 多重集合）：18/18、1/1、11/11、13/13、10/10、6/6、14/14、8/8、7/7、4/4，**orphan 0、rank mismatch 0、重名 (level,name) 0**。
- **獨立重解析 skills**：
  - 菲特：27 個技能樹項目（原文 `專業：`/`威力值：`/`價格：` 各 27，與 JSON 27 一致）逐項重抽 name/前提/專業/威力值/價格/動作/能耗/成分/射程/目標/範圍/持續/描述/效果，與 JSON 逐欄位（空白正規化）全等；14 個升級/增幅/研發/升階/特殊段正確併入 effect 尾。17 個專屬物品（原文 17 個 `本質：`）逐項重抽 name/price/text 全等；無吃到下一技能標題，無漏技能。D 級強襲形態原文無價格→`price:null, level:"D"`，未自行補價。
  - 魔靄：4 技能（blocks 15–53）逐項對 15/16/17、23/24/25、27–34、35–53 重抽，name/price/action/text/effect 全等；`技能強化`/`魔靄軀體` action「被動」、`兵刃` note「分類：特殊附魔」、`來！我的夥伴！` 射程/目標/範圍/持續 全部原文對應。
  - 無裸價道具（純數字 price）案例，本批不適用「裸價 level null」專項。
- 官方 `check_resource_json.py`：10/10 PASS（`files 10 bad 0`，exit 0）；`render_resource.py`：10/10 rendered（exit 0）。渲染頁實測 traits 92 個 → `tb-text` 92、data-trait 184（每特性 2 個 hook），無「其他特性」/孤兒區塊。
- 玩家 regex（`§|pN|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄`）對全部字串：**0 命中**。

## 灰色取捨（疑義，未改）

1. **菲特**：D 級「雷光戰斧-強襲形態」無價格（原文 block 80–86 確無價格；C 級升級註 block 115 才提「D+1000」）→ `price:null` 是字面忠實，未補價。
2. **菲特**：S 級特性行 `提升-高速回避（雙特性）`，詳述標題 `高速回避` → feature name 依特性行、text 取詳述正文（去 `高速回避：`）；奪心魔 B 級 `提升―腦髓之味` vs 標題 `腦髓之味` 同型處理。屬名稱對齊慣例，可接受。
3. **龍脈**：少年龍特性行只列 龍晶/巨龍免疫，但正文 block 22 有獨立 `龍之貪婪：…`；writer 依原文補 trait＋同名 feature（rank 原文未標→「無」）。保留原文特性內容合理；若要求「特性行封閉」則此為待裁定。
4. **魔法少女**：B 特性行有 `魔力充能（雙特性）` 但原文無詳述段，feature text 只填特性名「魔力充能」（依 GZ2a 先例，不臆造規則）；B 級正文 `魔法少女的信念：…`（blocks 41–42）不在特性行，放 prose 同名段而非 feature。可接受，但此兩處是後續若補規則時要 revisit 的點。
5. **格位慣例**：菲特頁首「特殊」（女性人類/克隆體）未放 prerequisite 而放 prose；黑皇帝「選開」放 prose 而非 prerequisite；pool 只在原文有寫的級別保留（其餘 null）——皆字面忠實＋pilot 慣例。
6. **重複技能名**：菲特專屬物品 雷光戰斧-強襲形態／巨鐮形態／聖刃形態／雷舞形態 在 D/C/B/A 各出現一次（升級版不同 level/branch），屬原文結構，非重複錯誤。
7. **菲特專屬物品 text** 保留原文欄標（`本質：`、`分類：`、`體積：`、`武器基本屬性：` 等）於技能描述內；技能樹 text/effect 則去 `描述：`/`效果：`。皆原文文字、可追溯，未改。
8. 本批 10 檔各自 prose 標題沿用原文小標；結構標題為 app 側（見上），非新增規則。

## 驗證輸出摘要（修正後）

```text
check_resource_json.py: PASS×10  files 10 bad 0  (exit 0)
render_resource.py:      rendered×10  (exit 0)
獨立 fidelity:  exact 1604 / CRLF-merge 10 / hard-nonorig 0 / 結構標題 19(排除)
獨立 coverage:  1014/1014（meta 6 + 級首拆分 3 已說明）
獨立 structure: files=10 issues=0；traits 92 ↔ features 92；regex 0；ref 0；notes []
skills 重解析:  菲特 27 樹 + 17 物全等；魔靄 4 全等
```

## 結論

**RESULT: ok** — 10 檔全部通過；修復 `source` 前綴重複 10 處（已修、已重 render），0 未修確認實錯；10 段 CRLF 合併與上述灰色取捨已列明。**注意**：writer 的 `_GAIZAO_GZ11_build.py` 若不修 `SRC`（L20）與各 `source` 拼接（L603/L707/L795），重跑 build 會再現 F1。
