# 稱號 JSON 玩家可見文字：內部痕跡清理報告

日期：2026-12-26  
範圍：`data/title/title_*.json` 中 `type == "稱號"` 的 **168 檔**（`data/title` 實際有 170 檔 `title_*.json`；另 2 檔 `太陽階梯`、`機裝體` 的 `type` 是「改造」，不屬本任務，未改動）。全量掃描了 170 檔以確認邊界，實際修改 68 檔，全部是「稱號」。

## 1. 結果總覽

| 項目 | 清理前 | 清理後 |
|---|---:|---:|
| 有 strict 命中的檔案 | 65 | 1（僅白名單） |
| 有 strict 命中的欄位 | 172 | 2（僅白名單） |
| strict regex 命中數 | 236 | 2（僅白名單） |
| 非白名單 strict 命中 | 236 | **0** |
| 修改的 JSON 檔 | — | 68 |
| 修改的玩家可見欄位 | — | 183（含 13 個非 strict「原文」備註） |
| 設為 `null` 的欄位 | — | 42（34 個 `skills.note` + 8 個 `skills.text`） |

strict regex（重掃用）：

```regex
§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|R\d{2}|M-\d+|依T3
```

重掃後僅剩 2 個白名單命中（見 §5）。另外，我用範圍更廣的關鍵字（`原文|疑為|欄名|混用|見原文|依標題|§…`）複核，玩家欄位中已無 `原文` 這類轉換備註；唯一剩下的「混用」是《紋章劍術》規則內文「根據與不同紋章的混用」，屬正常規則文字，未改。

## 2. 各欄位清除數（strict regex，前 → 後）

「前／後」為 `匹配數 / 命中欄位數`；「本次改動欄位」包含為清理非 strict「原文…」備註而改的欄位。

| 欄位 | 前 | 後 | 清除 | 本次改動欄位 |
|---|---:|---:|---:|---:|
| `levels.special` | 34 / 34 | 0 / 0 | 34 / 34 | 34 |
| `skills.note` | 112 / 66 | 0 / 0 | 112 / 66 | 76（含 +10 非 strict 原文備註） |
| `skills.effect` | 67 / 49 | 2 / 2（白名單） | 65 / 47 | 47 |
| `skills.text` | 14 / 14 | 0 / 0 | 14 / 14 | 14 |
| `skills.action` | 6 / 6 | 0 / 0 | 6 / 6 | 6 |
| `skills.target` | 2 / 2 | 0 / 0 | 2 / 2 | 2 |
| `skills.duration` | 1 / 1 | 0 / 0 | 1 / 1 | 1 |
| `skills.cost` | 0 / 0 | 0 / 0 | 0 / 0 | 2（非 strict 原文備註） |
| `options.note` | 0 / 0 | 0 / 0 | 0 / 0 | 1（非 strict「見原文」） |
| `summary`、`levels.text/pick/gift`、`features.text`、`skills.range/area`、`options.rule/benefits`、`attachments.text`、`prose.text` | 0 / 0 | 0 / 0 | 0 / 0 | 0 |

- strict 命中欄位改動：**170** 欄（172 個 strict 命中欄位 − 2 個白名單欄位）。
- 非 strict 內部備註改動：**13** 欄（10 個 `skills.note`、2 個 `skills.cost`、1 個 `options.note`）。
- 合計 **183** 個欄位；68 檔。

## 3. 整欄只有頁碼的清單與處理（14 欄，全部為 `skills.text`）

先回原書 HTML（`Resource/資源/稱號/.../index.html`）逐一核對技能段：

| 檔案 | 技能 | 原值 | 處理後 |
|---|---|---|---|
| 小刀使 | 陽炎 | `p37` | 補原文描述：「你全身放鬆，看似隨意的閃躲，然而卻沒有人能擊中你，而少數可能命中的攻擊也被你用匕首一一架開。」 |
| 小刀使 | 神速 | `p47` | 補原文描述：「你的精神與肉體合二爲一，令你能夠比敵人更快的行動。」 |
| 小刀使 | 弱點打擊 | `p54` | 補原文描述：「對於小刀這種既短小又沒有什麼傷害力的武器來說，必須準確的命中要害才能快速解決戰鬥。而只要發現了弱點，只要一擊就能將目標重創。」 |
| 小刀使 | 如影隨形 | `p59` | 補原文描述：「你就如同對方身上的影子，無論他怎麼逃避，也始終無法躲開你。」 |
| 小刀使 | 意在行前 | `p71` | 補原文描述：「你的意志彷彿超越了時間的限制，令你能夠更快、更快的作出更多行動。」 |
| 小刀使 | 幻影殺手 | `原文 p77「無」` | 原文描述即「無」→ `null` |
| 殘暴馭手 | 同甘共苦 | `p23` | 補原文描述全文（由「你的左手出現了一個封印…」至「…將坐騎再次放回封印也是一個整輪動作。」，共 10 段，依原書 HTML 逐字填入） |
| 魔彈射手 | 穿刺魔彈 | `原文 p32「無」` | 原文描述即「無」→ `null` |
| 魔彈射手 | 追蹤魔彈 | `原文 p44「無」` | `null` |
| 魔彈射手 | 變軌魔彈 | `原文 p56「無」` | `null` |
| 魔彈射手 | 分裂魔彈 | `原文 p68「無」` | `null` |
| 魔彈射手 | 詛咒魔彈 | `原文 p78「無」` | `null` |
| 魔彈射手 | 相位魔彈 | `原文 p88「無」` | `null` |
| 魔彈射手 | 死亡魔彈 | `原文 p100「無」` | `null` |

共 14 欄：**6 欄補回原文描述**（小刀使 5 + 殘暴馭手 1）、**8 欄設 `null`**（小刀使 1 + 魔彈射手 7）。原書 HTML 與 JSON 之頁碼對照以技能名稱定位；頁碼只用於本次核對，未寫入玩家欄位。

## 4. 難例改寫前後

| 檔案 | 欄位 | 清理前 | 清理後 |
|---|---|---|---|
| 一拳超人 | levels.special | `+1 特性（原文 p20：由於沒有能量池）` | `+1 特性（由於沒有能量池）` |
| 死靈牧者（不死僕從） | skills.effect | `若範圍內有屍體，修復並喚醒，以 p68–p81 數值替換；…` | `若範圍內有屍體，修復並喚醒，以「被喚醒的屍體」的數值替換；…` |
| 死靈牧者（不死僕從） | skills.note | `升級：至C／B／A，p82–p85；價依序 D+500／C+1000／B+2000（§7 #5）；專業：死靈；威力值：2；成分：姿勢，語言` | `升級：至C／B／A；價依序 D+500／C+1000／B+2000；專業：死靈；威力值：2；成分：姿勢，語言` |
| 死靈牧者（莉蓮娜僕幽靈） | skills.effect | `召喚一隻僕幽靈（屬性見 p218–p235）；…` | `召喚一隻僕幽靈（屬性見附屬）；…`（附屬 section 內有「僕幽靈」全文） |
| 死靈牧者（莉蓮娜僕幽靈） | skills.note | `幽靈龍未有獨立規格段（§7 #8）；專業：死靈；威力值：10；成分：姿勢，語言` | `專業：死靈；威力值：10；成分：姿勢，語言` |
| 青蓮劍歌（劍氣蓮花） | skills.effect | `p99 被動：…（規格見§4）` | `被動：…（規格見附屬）` |
| 華山氣宗 | skills.note | `原文三次／兩次混用（§7 #4）` | `null`（純 QA 備註，依建議整條刪除） |
| 亞馬遜 | skills.note | `X為目標數；增幅：1意志可無需動作（p75）；p67 欄名誤作「價格」（§7 #3）` | `X為目標數；增幅：1意志可無需動作` |
| 皇家護衛（臨時契約） | skills.note | `本質：特異本質（p32）；本質：消耗品（p34，疑為分類）；特殊 p40 影片內雙倍點數` | `本質：特異本質；本質：消耗品；特殊：臨時契約可以在影片內支付雙倍的點數購買` |
| 塵埃劍典（困龍淺談私恨生） | skills.effect | `…；增幅 p21 每額外支付1點能量…` | `…；增幅：每額外支付1點能量…` |
| 塵埃劍典（高維移動） | skills.effect | `被動 p103：…；效果 p104：…` | `被動：…；效果：…` |
| 300玩家 | skills.target | `衝鋒路徑上的所有目標（p159又作「見下」）` | `衝鋒路徑上的所有目標`（p173 同） |
| 信息員 | skills.duration | `立即（原文 p201 作「效果：立即」）` | `立即` |
| 小刀使（幻影殺手） | skills.text / note | text `原文 p77「無」`；note `原文禁止攀附主動能力` | text `null`；note `該次攻擊不可攀附任何主動能力` |
| 煉氣士 | skills.action | `被動（原文 p40「被動：被動」）` | `被動` |
| 七曜魔法使 | skills.note | `…；升級／備註：原文未列升級；描述欄即效果` | `專業：變化；威力值：2；成分：姿勢，語言；關鍵字：【風】` |
| 巫女_神祝 | skills.note | `價格前綴 DD 原文如此；威力值：2；…` | `威力值：2；專業：詛咒；成分：語言，姿勢` |
| 巫女_神祝 | skills.note | `射程原文作「決心*1 0 米」；威力值：4；…` | `威力值：4；專業：詛咒；成分：語言，姿勢` |
| 鬼滅之刃 | options.note | `…可再選一項未獲得的呼吸法（見原文）；…` | `…可再選一項未獲得的呼吸法；…` |

其他同類原則：`增幅 pXX …` → `增幅：…`；`被動 pXX：` → `被動：`；`升級 pXX` → `升級`；純頁碼／§ 括註直接移除；只有指標、沒有規則文字的片段（如 `增幅見p97`、`特殊見p251`、`價見樹標題 p72`、`效果含 p118 續句`）刪除，未改動任何既有數值、條件、名稱。**沒有**把被指標省略的原書規則擴寫回 JSON（除上表 §3 的整欄頁碼技能與上述明示的對象名／附屬參照外）；此為本次保守清理的邊界。

## 5. 白名單（重掃仍會命中的合理保留項）

| 檔案 | 欄位 | 命中 | 原因 |
|---|---|---|---|
| 薩滿祭司 | `sections[4].items[53].effect`（土元素） | `R10` | 規則文字「天生防禦：12點，【防彈】【防能量武器】【法術抗力2】【物理傷害吸收2】DR5/精金、DR10/魔法」；`R10` 是 `DR10` 的子字串，不是內部參照 |
| 薩滿祭司 | `sections[4].items[54].effect`（火元素） | `R10` | 規則文字「天生防禦：6點，【防彈】【防能量武器】【法術抗力4】DR10/魔法」；同上 |

除這 2 個白名單外，玩家可見欄位 strict 命中為 **0**。其他合理未改項：`skills.target/range/...` 內原本的「見下」是指向本卡效果段的正常用語；`紋章劍術` 的「混用」是規則內文。`summary` 全部未動。

**範圍外／未改**：`name`、`level`、`price`、`ref`、`branch`、`rank`、`id`、`source`、`produces`、`children`、`matrix`、`level_preview`、`top-level notes` 等未在任務清單中的欄位一律未動；2 檔 `type=改造` 未動；其他 JSON 未改。

## 6. 驗證

1. **重掃**：`_clean_internal_refs_after.json` 顯示 170 檔中僅 1 檔（薩滿祭司）、2 欄命中 strict regex，且全在白名單；非白名單命中 0。前後命中明細：`_clean_internal_refs_before.json`、`_clean_internal_refs_after.json`。
2. **`check_resource_json.py`**：全部 170 個 `title_*.json` 皆 PASS（bad 0）；其中 68 個修改檔另有一份逐檔記錄。日誌：`_clean_internal_refs_check.log`（修改檔）、`_clean_internal_refs_check_all.log`（全量）。
3. **`render_resource.py`**：68/68 修改檔全部 render 成功（exit 0）。日誌：`_clean_internal_refs_render.log`。
4. **與 git HEAD 比對**：68 檔、183 個葉節點變更，**allowed player-visible 欄位之外的變更 = 0**；top-level keys、section kinds、rows/items/options 長度均不變。詳見 `_clean_internal_refs_verify.json`。
5. **檔案格式**：JSON 僅重新序列化修改檔（2 空格縮排，檔尾換行）；diff 為 241 insertions / 241 deletions（含各檔 EOF newline），無整檔重排。

## 7. 產物

- 掃描：`work/rules-research/_clean_internal_refs_scan.py`、`_clean_internal_refs_before.json`、`_clean_internal_refs_after.json`、`_clean_internal_refs_dump.md`、`_clean_internal_refs_after_dump.md`
- 清理計畫／套用：`_clean_internal_refs_apply.py`、`_clean_internal_refs_plan.md`、`_clean_internal_refs_plan.json`
- 驗證：`_clean_internal_refs_verify.py`、`_clean_internal_refs_verify.json`、`_clean_internal_refs_check.log`、`_clean_internal_refs_check_all.log`、`_clean_internal_refs_render.log`
- 原書核對用文字：`_clean_internal_refs_refs/`（小刀使、殘暴馭手、魔彈射手等）
- 本報告：`work/rules-research/_CLEAN_INTERNAL_REFS_report.md`

## 8. 邊界備註

- 任務描述說「168 個稱號 JSON」；實際 `data/title` 有 170 個 `title_*.json`，其中 168 個的 `type` 是「稱號」、2 個是「改造」。本報告的 168 檔範圍指前者；那 2 個改造檔（太陽階梯、機裝體）完全不動。
- 開始清理後，工作樹另出現非本任務的 `DOCS-MAP.md` 與 `data/index/items.json` 修改（分別在 21:18 後及 21:21 左右由其他並行工作更新，本次未執行任何索引／站點腳本，也未編輯這兩檔）。本報告的 68 檔 title JSON 變更均已逐檔核對，與 `_clean_internal_refs_plan.json` 完全一致；`data/index/items.json` 不在本任務修改清單內。
