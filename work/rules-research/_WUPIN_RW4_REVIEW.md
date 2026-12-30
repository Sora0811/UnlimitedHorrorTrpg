# 物品 W6(9)＋W7(6) R2 獨立覆核報告（RW4）

日期：2026-12-30。範圍：15 檔（W6 9 檔＋W7 6 檔，依指派清單）。
原文權威：`sys.path.insert(0,'build'); R.parse_blocks('資源/物品/'+rel)`＋`R.parse_strays`。
方法：自寫 audit 腳本全量重驗；逐檔比對原文 blocks/strays、JSON 欄位與玩家文字；抽看高風險項。writer 報告僅作對照。

## 一、逐檔結果

| id | items | abilities | prose | blocks | strays | md-v2 H2 | check | regex/ref | 回查 fail | stats 核心軸 |
|---|---:|---:|---:|---:|---:|---:|---|---|---|---|
| wupin_載具_C級機械類載具 | 27 | 147 | 0 | 435 | 2 | 23 | PASS | 0/0 | 0 | 0 |
| wupin_載具_C級生物類戰獸 | 5 | 25 | 0 | 101 | 0 | 3 | PASS | 0/0 | 0 | 0 |
| wupin_載具_D級生物類戰獸 | 2 | 3 | 0 | 32 | 0 | 3 | PASS | 0/0 | 0 | 0 |
| wupin_載具_S級機械類載具 | 5 | 36 | 0 | 104 | 2 | 4 | PASS | 0/0 | 0 | 0 |
| wupin_載具_S級生物類戰獸 | 1 | 3 | 0 | 13 | 0 | 2 | PASS | 0/0 | 0 | 0 |
| wupin_載具_前進基地 | 1 | 7 | 1 | 60 | 0 | 4 | PASS | 0/0 | 0 | 0 |
| wupin_載具_無人機 | 15 | 0 | 2 | 222 | 2 | 14 | PASS | 0/0 | 0 | 0 |
| wupin_載具_載具改造 | 11 | 119 | 2 | 165 | 0 | 2 | PASS | 0/0 | 0 | 0 |
| wupin_防具_特異輕甲 | 10 | 21 | 2 | 101 | 0 | 11 | PASS | 0/0 | 0 | 0 |
| wupin_防具_特異重甲 | 16 | 79 | 1 | 210 | 0 | 17 | PASS | 0/0 | 0 | 0 |
| wupin_防具_科技盾牌 | 4 | 10 | 1 | 41 | 0 | 5 | PASS | 0/0 | 0 | 0 |
| wupin_防具_科技重甲 | 20 | 96 | 1 | 247 | 0 | 21 | PASS | 0/0 | 0 | 0 |
| wupin_防具_魔幻盾牌 | 17 | 59 | 1 | 202 | 1 | 18 | PASS | 0/0 | 0 | 0 |
| wupin_防具_魔幻輕甲 | 29 | 119 | 5 | 359 | 0 | 30 | PASS | 0/0 | 0 | 0 |
| wupin_防具_魔幻重甲 | 23 | 85 | 4 | 307 | 0 | 24 | PASS | 0/0 | 0 | 0 |
| **合計** | **186** | **809** | **20** | **2599** | **7** | **181** | 15/15 | 0/0 | 0 | 0 |

- `notes` 全 `[]`；`ref` 0；`type:"物品"`；頂層 `essence/prerequisite/oncePrice` 全 null（防具/載具頁本質不屬單一本質）。
- 玩家 regex（§ / pN / 待裁定 / 原文疑誤 / 原文無此欄 / 自檢 / 段號 / 節錄）0。
- 結構：`python build/check_resource_json.py <15 files>` → `files 15 bad 0`（PASS ×15）。
- 渲染：`python build/render_resource.py <15 files>` → rendered ×15（`reader/samples/wupin_*.html`）。
- 回查：item 各欄（name/essence/price/category/size/prerequisite/text/stats.k/v/abilities/note）、prose、summary 以去空白子串回查原文 blocks+strays；段落以 `\n\n` 分段後回查。fail 0。
- 覆蓋：逐 block/stray 拆行後比對 JSON 文字（容許欄位標籤拆成 key/value、標題行拆出 name+price、結構性分隔線/空標籤略去）。內容未覆蓋 0；僅見結構性殘餘（見四）。

## 二、已修確認錯誤（3 處，最小修改）

1. **wupin_載具_無人機／電子星獸 Ａ８ ０８６**：原 stats 把 `防禦：２ ０ 基礎防禦 ＋ ５ 防禦附加成功` 拆成 `防禦=２ ０` 與 `基礎防禦=＋ ５ 防禦附加成功`；`基礎防禦` 並非原文欄位名。改回單筆 `k:"防禦", v:"２ ０ 基礎防禦 ＋ ５ 防禦附加成功"`（原文字面）。stats 168→167。
2. **wupin_載具_C級機械類載具／第四世代量產ＫＮＩＧＨＴＭＡＲＥ（主神和諧版）**：原 `能源` 值吞掉同 block 另一欄位 `逃生系統：…`。拆為 `k:"能源"`（至「低功耗狀態．」）與新 `k:"逃生系統", v:"能在危機時刻…當前位置處於機體100米外"`。stats 321→322。
3. **wupin_載具_S級生物類戰獸／墨麒麟**：原 `天生防禦` 值吞掉 `閃避防禦4、洞察防禦4、全能量抗力8，全傷害吸收8`。依原文拆為 5 筆 stats：`天生防禦=22（防彈、防能量武器）`、`閃避防禦=4`、`洞察防禦=4`、`全能量抗力=8`、`全傷害吸收=8`。stats 20→24。

三處均為 stats k/v 違反「照原文欄位名/值、不合併」；修改後重跑 audit（回查 0）與 check/render（PASS/render 15）。

## 三、抽看結果（高風險）

- **防具（特異重甲/科技重甲/魔幻盾牌/魔幻輕甲/魔幻重甲/科技盾牌/特異輕甲）**：item 數與原文標題行一致（16/20/17/29/23/4/10）；`盔甲防禦`、`盔甲基本屬性`、`盔甲特殊屬性`、`升級`、`套裝`、`血統` 前提等均在 stats/text/prerequisite；套裝導言（白觸發/米爾伍德/野蠻人/維京/屠魔）在 prose 或 ability，未誤當 item。md-v2 H2 多/少已由 writer 記錄（md-v2 對本批多為轉換器重建標題）；本魚候選標題行掃描未見漏 item。
- **C級生物 5 坐騎**：雙足飛龍、龍龜、骷髏戰馬、半天界戰馬、迅猛龍全在；屬性/技能/專長/體積/攻擊/防禦與特性 abilities 對應原文；「DR3/黑暗」等欄位未誤成 item。
- **前進基地**：單 item 前進基地，price「一個 D 級支線」level D；介紹/聯繫/升級/權限/標準能力/擴展組件/附註為 7 abilities；頁首故事 7 block 為 prose。原文「光幕顯示/電能控制/偵察能力/能量盾/能量炮」與「生活區/醫療區/位面支持/傳送站/次元引擎」在原文無獨立 heading，保留於對應 ability text（與 writer 記錄一致）。無誤。
- **無人機**：15 item（含天眼、電子星獸、頭腦戰艦 夕張）；stats 的 機動/載重/硬度/結構/防禦/控制 與多筆 `效果` 照原文；strays（電子星獸名/價格）已入 item；POD 描述合併自由段落為 text（段間 `\n\n`）。修後 stats 無核心欄位。
- **載具改造**：逃生艙系統＋烈火雄風＋D/DD/C/CC/B/BB/A/AA/S 共 11 item；通用改造選項為 abilities；規則/詩句為 prose/文字，未增價格。
- **GLASGOW／KNIGHTMARE**：見四（疑義，未改）。
- **價格/等級**：所有非 null price 均能在原文回查；level 只取原文價格前綴或原文明示（如「一個 D 級支線」→D、汗血寶馬裸價「５００」→null）。全形價前綴（ＤＤ＋４０００→level "DD"）是 ASCII 正規化，未改 price 字面，亦無推導價。

## 四、遺留疑義（未改，待上層裁定）

1. **GLASGOW（最低武裝空機）Ｃ＋３０００／第四世代量產ＫＮＩＧＨＴＭＡＲＥ（主神和諧版）**：原文連續兩行標題，價格只在第一行，全部 stats/abilities 在第二行之後；且逃生系統文字稱「當最低武裝空機生命值歸0時」。writer 保留為 2 item（GLASGOW 僅名/價、KNIGHTMARE 僅 stats）。若實為同一機的兩個名稱，應合併為 1 item 並把 C+3000 給 KNIGHTMARE（本批 items 186→185、C級機械 27→26）。目前無硬證據，保留並列出。
2. **md-v2 與原文 item 數不一致**：本批 14/15 檔 md-v2 的 `##` 數與實際 item 數不同（見上表 H2 欄；如 C級機械 23 vs 27、魔幻輕甲 30 vs 29）。本魚逐檔以原文標題行/內容核對，未發現可確認漏收或多收；md-v2 不作 item 權威。
3. **原文異形名稱/空白**：如「魔滅之服 物品」「野 蠻人盔甲」「白銀基 座戰甲」「無 人機：“天眼”」保留原文空白與字面，未清理。
4. **覆蓋殘餘 78 行**：均屬（a）純欄位標籤/空標籤（`基本能力：`、`特性：`、`武器：`）、（b）章節/裝飾線（`――――`、`====`）、（c）標題行（name+price/註記，拆存 name/price/prose title）、（d）無冒號的表格式屬性行（拆成 stats k/v）、（e）長 prose 標題行「重裝甲：…」取為 title+text。逐類抽查內容均在 JSON，無正文遺失。

## 五、驗證

```
python build/check_resource_json.py <15 files>  → files 15 bad 0
python build/render_resource.py <15 files>     → rendered ×15
自寫 audit：items 186、abilities 809、prose 20；回查 fail 0；stats 核心軸 0；regex 0；ref 0；notes []
```

僅修改上述 3 個 JSON；其餘 12 檔未動；15 檔 samples 已重 render。未修改 scripts/、其他批次，未跑索引/站點腳本；臨時腳本已刪。
