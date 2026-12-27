# 改造（GA­IZAO）pilot 與分批計畫（2026-12-27）

## 1. 盤點（無 REG）

- `md-v2/資源/改造/**/*.md`：**178 檔**；`Resource/資源/改造/...` 原文頁同數。
  - 科技本質改造 **21**（含 人機改造 9）
  - 特異本質改造 **93**（假面騎士 12、惡魔果實 15、X戰警系列 10、變種人系列 6、契約者 5、蟲族改造 3…）
  - 魔幻本質類改造 **64**（縫合怪_生體改造 14、空間震精靈改造 11、星靈改造 9、黑暗生物 7、光明生物 2…）
  - 其中 **總綱 9**（系列規則頁，無等級/無價，如 假面騎士/總綱、X戰警系列/總綱、惡魔果實/總綱、人機改造/總綱、星靈改造/總綱、空間震精靈改造/總綱、縫合怪/總綱…）
- 原有的 2 個改造 JSON 在 `data/title/`：`title_機裝體.json`、`title_太陽階梯.json`（type: 改造）→ 作體例範本。
- md-v2 標題結構普查：68 檔有等級式 `##`（D級/D 級/D/第N層/自訂…）；110 檔無等級 heading（一次性改造、系列頁等）；12 檔有技能樹 section。style 差異大 → 不能靠單一 regex 全自動。

## 2. Pilot 4 檔（本輪）

| 檔 | 文體 | 產出 |
|---|---|---|
| 不死人 | 一次性改造（無等級） | `data/gaizao/gaizao_不死人.json`：levels 1（一次性）／features 2 |
| 克圖格亞 | D–S 五級、特性為 `##` 段 | `gaizao_克圖格亞.json`：levels 5／features 10 |
| 假面騎士Amazon | D/C/B 三級、`###` 特性、`####` 專屬道具 | `gaizao_假面騎士Amazon.json`：levels 3／features 15／skills 5（Amazons記錄器、新Amazons記錄器、A mazons驅動器、新Amazons驅動器、高濃縮蛋白質藥劑）／prose 1（失去基因鎖） |
| 假面騎士/總綱 | 系列總綱（無等級/無價） | `gaizao_假面騎士_總綱.json`：prose 2（變身、額外特性）／summary 235 字 |

驗證：4 檔 `check_resource_json.py` PASS、`render_resource.py` 成功、trait↔feature orphan 0、玩家 regex 0 命中。

建檔原則（無 REG 版本）：
- **原文 blocks 為權威**：`sys.path.insert(0,'build'); import rule_digest as R; R.parse_blocks('資源/改造/...')`；md-v2 只用來互證（md-v2 若截短，一律以原文 blocks 為準）。
- 玩家文字全部由程式化取 block 字串（去欄位前綴、`\n\n` 串段）；不改字、不摘要、不補原文沒的規則；不確定 → null＋報告疑點。
- 結構：頂層 11 欄（schema,id,type,name,source,essence,prerequisite,oncePrice,summary,sections,notes）；levels rows 9 欄（level,label,price,pool,trees,traits,special,text[,attributes]）；features（name,level,rank,text[,tree]）；skills（name,level,price,action,cost,range,area,target,duration,text,effect,note,prerequisite,produces…）；prose（title,text）。
- 一次性改造：level key「一次性」、label「一次性改造」、oncePrice/price 取原文價格。
- 總綱：無 levels/features/skills、只 prose、oncePrice null。
- 無 REG → **不寫 ref pN**（無來源段號可依；亦避免玩家頁出現頁碼小字）。

## 3. 覆核強度（維持）

每批流程：
1. 建檔（writers；1 人 2–4 檔，視長度）→ 每檔 self-check（check/render、trait↔feature orphan 0、玩家 regex 0、原文 blocks 全覆蓋表）→ 報告 `_GAIZAO_<batch>_report.md`。
2. **獨立覆核者（R2）**：另派 agent 不信任建檔者報告，實際逐段驗：
   - 玩家文字切段後是否都是原文 blocks 的子串（非原文文字列清單）；
   - 原文 blocks 是否全部有去處（覆蓋表）；
   - trait↔feature 同名同級同 rank；結構必填；special/attributes/pool/trees/price 原文對應；
   - skills 是否吃到下一技能標題/漏段/誤 meta；
   - 玩家 regex 0；validate/render；
   - 只修確認錯誤，疑義列報告。
   - 寫 `_GAIZAO_<batch>_REVIEW.md`。
3. 主線：check 全檔 PASS、render、orphan/regex/覆蓋 audit、index/samples 重建、線上抽驗、commit/push。

（模板：pilot A/B 的 `_GAIZAO_PILOT_A_report.md`、`_GAIZAO_PILOT_B_report.md`、`_GAIZAO_PILOT_A_REVIEW.md`、`_GAIZAO_PILOT_B_REVIEW.md`。）

## 4. 批次規劃（176 剩餘 → 分批）

| 批次 | 範圍 | 檔數（約） |
|---|---|---:|
| pilot | 不死人、克圖格亞、假面騎士Amazon、假面騎士_總綱（＋已有 機裝體、太陽階梯） | 4（累計 6/178） |
| GZ-2 | 科技本質改造 其餘：人機改造 8＋總綱？、星際陸戰隊、星際戰甲、特甲兒童訓練、逆生命樹程序體：機殼、崩源體 Bugster、強殖裝甲、蒼色騎士、機械戰警、機裝少女改造、獵戶座計劃斯巴達人體強化手術、艦娘改造 | ~19 |
| GZ-3 | 特異本質改造 第 1 批（假面騎士 11、契約者 4、蟲族 3、X戰警剩餘…；先排除已做 Amazon/總綱） | ~28 |
| GZ-4 | 特異本質改造 第 2 批（惡魔果實 15 等） | ~28 |
| GZ-5 | 特異本質改造 第 3 批（變種人系列 6、其餘一次性/多級） | ~30 |
| GZ-6 | 魔幻本質類改造 第 1 批（縫合怪 14、空間震精靈 11、星靈等） | ~30 |
| GZ-7 | 魔幻本質類改造 第 2 批（黑暗生物 7、光明生物 2、其餘） | ~34 |

每批 20–30 檔、4–6 writers＋2–3 independent reviewers（R2），全部過一樣的 gates。若某檔文體特異（多技能樹/選項分支/長文），拉長為獨立小批或 pilot。

## 5. 待決定問題（pilot 已遇到）

- 不死人：原文兩行「屬性：」→ attributes 取「11點屬性，自由分配，最高不得超過 4 點」；第二行「屬性：無」略（報告記）。feature「自由屬性分配」原文無獨立詳述（以屬性行作 text）。
- 克圖格亞：pool 只有 D 級原文寫「魔力」（C/B/A/S 無欄，不自行沿用）。
- Amazon：原文「失去基因鎖」只有一段 → prose＋D/C/B 同名 feature 同文重複掛回（原文特性行各級都列）；道具 skills「Amazons記錄器」（price 500）等無等級 → level null；「開放專屬道具」為 tree feature（非 trait）。
- 總綱：以 type「改造」、無 levels、只 prose 呈現（系列規則頁）。

## 6. Pilot 獨立覆核結果（R2）

- A（不死人／克圖格亞）review：`_GAIZAO_PILOT_A_REVIEW.md` — 原文保真 PASS（不死人 14/14 段、克圖格亞 78/78 段皆為精確子串；0 非原文文字）；覆蓋 克圖格亞 47/47、不死人 8/9（唯一 Q1：p5「屬性：無」未入欄，與 p3「11點屬性…」衝突、attributes 單值 → 待裁定）；trait↔feature 12/12、rank 一致；玩家 regex 0；check/render PASS。**0 確認實錯，JSON 未改。**
- B（Amazon／總綱）review：`_GAIZAO_PILOT_B_REVIEW.md` — 原文保真 PASS（100/13 blocks 逐段；6 段（69,82,90–93）段內 CRLF 合併為單空格，無字元改寫，已披露）；覆蓋 Amazon 100/100、總綱 13/13；結構 PASS（14 核心 traits↔14 features；1 tree feature 開放專屬道具；skills 5 條中 2 條 level=None（道具點數價）、3 條 D/D/C）；失去基因鎖 prose＋三級 feature 同文重複＝表示層（原文只一段）；衛生 PASS、check/render PASS。**0 確認實錯，JSON 未改。**
- 遺留顯示政策：renderer `render_skills` 不顯示 prerequisite；level=None 道具排在前面；失去基因鎖同文重複顯示（可接受，未改）。
- 主線最終：4 檔 PASS、render 4 頁；全站 **267 docs／5,126 cards**（特性 1,805／技能 2,861／附屬 434／子資源 26）；samples **241**。

## 7. 下一步（GZ-2 →）

- **GZ-2**：科技本質改造其餘 ~19（人機改造 8＋總綱、星際陸戰隊、星際戰甲、特甲兒童訓練、逆生命樹程序體：機殼、崩源體 Bugster、強殖裝甲、蒼色騎士、機械戰警、機裝少女改造、獵戶座計劃斯巴達人體強化手術、艦娘改造…）
- 之後 GZ-3…GZ-7 見 §4；每批一樣 writers → self-check → independent R2 → main audit → commit。
