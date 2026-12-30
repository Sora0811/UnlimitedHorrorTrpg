# 能量池 R2 獨立覆核報告 — RE3（E5＋E6，13 檔）

日期：2026-12-30　角色：獨立覆核者（非建檔者）
根目錄：`D:\Codex\UHTRPG rulebook`
範圍：E5 7 檔＋E6 6 檔（名單見 `_NENGLIANGCHI_BATCHES.md`）。

## 結論

**RESULT: ok — 13 檔、272 skills、63 sections；確認錯誤 0，未修改任何 JSON。**

以自寫腳本對 `R.parse_blocks('資源/能量池/'+rel)`＋`R.parse_strays` 全量重驗：
原文行覆蓋、玩家文字保真、meta 對原文、價格/level 出處、結構、regex/ref/notes、check/render 全部通過。
writer 的 E5/E6 報告只作參考；下列數字與判斷均為本輪獨立結果。

## 統計（本輪重數）

| id | 原文 blocks | strays | sections | prose | skills | essence | prerequisite | oncePrice |
|---|---:|---:|---:|---:|---:|---|---|---|
| nengliangchi_靈力概述 | 20 | 0 | 7 | 7 | 0 | 魔幻本質 | null | null |
| nengliangchi_靈力通用技能 | 147 | 0 | 2 | 1 | 10 | null | null | null |
| nengliangchi_靈感體質 | 8 | 0 | 3 | 3 | 0 | 魔幻本質 | null | D+1000 |
| nengliangchi_靈能 | 240 | 0 | 26 | 6 | 49 | null | 能量池規則條件句 | null |
| nengliangchi_鬥氣 | 68 | 3 | 8 | 8 | 0 | null | null | null |
| nengliangchi_A級S級以上通用法術 | 459 | 0 | 2 | 1 | 27 | null | null | null |
| nengliangchi_通用B級法術 | 592 | 0 | 1 | 0 | 52 | null | null | null |
| nengliangchi_通用C級法術 | 970 | 0 | 1 | 0 | 55 | null | null | null |
| nengliangchi_通用D級法術 | 1054 | 0 | 1 | 0 | 65 | null | null | null |
| nengliangchi_零級法術補充包 | 229 | 0 | 2 | 1 | 14 | null | null | 300+3XP |
| nengliangchi_魔力概述 | 9 | 3 | 4 | 4 | 0 | null | null | null |
| nengliangchi_魔法力體質 | 9 | 0 | 2 | 2 | 0 | null | null | D+500 |
| nengliangchi_龍氣 | 16 | 0 | 4 | 4 | 0 | null | null | null |
| **合計** | **3821** | **6** | **63** | **37** | **272** | | | |

## 全量驗證方法與結果

1. **原文覆蓋（blocks＋strays）**
   - 將每個 block／stray 逐行（含 `<br>` 切出的行）比對 JSON 串聯文字；容許去欄位前綴、CRLF→空格、段落↔`\n\n`。
   - 逐檔未覆蓋的「內容行」0。僅標題型行未以正文回查：`恢復靈感疲勞：`、`通用靈力技能：`、`魔力的恢復：`、`魔力的基礎用法：`（stray）、`魔力的基礎用法：`、`龍氣：`、`龍氣的恢復：`、`鬥氣的恢復：`、`鬥氣的基本用法：`、`通用黑魔法系列：`、`零級通用法術：` 等，均已成為 section/prose 的 `title`（結構性欄位）；A 頁 8 個「`標籤 :值`」行（半形冒號前有空格）已映射為 cost/area/range/components/profession/opposed/duration/action，值均在 JSON 中找到。屬 brief 允許的結構性例外。
   - **strays**：鬥氣 3（`D+1200`、`B+3600`、`鬥氣盔甲`）→ 全在 prose；魔力概述 3（`魔力的關鍵屬性爲智力`、`+感知。`、`魔力的基礎用法：`）→ 前二併入 summary、第三成 prose title。未覆蓋 stray 0。
2. **玩家文字保真（JSON→原文）**
   - 所有 summary／prerequisite／prose.text／skill text/effect/note 及 meta 值，逐段（`\n\n` 切）回查原文去空白子串：**13 檔未匹配段 0**。
   - 未發現改字、重排、臆造或摘要。
3. **meta 對原文**
   - 以「技能名在原文的出現位置→下一技能名」切段（272/272 段全部定位成功），逐段驗證 price/action/cost/range/area/target/duration/keywords/profession/power/components/opposed/prerequisite。
   - 非 null 值全部在該技能所在原文段中；零缺失。唯一 `META-PAGE` 提示為靈能共用價表（見第 4 點）與名稱重複造成的假警報（白噪音「區域：」屬 area、旋風護盾所在段重定位後正常）。
   - 反向：原文有 `關鍵字/專業/威力值/動作/能耗/射程/目標/範圍/持續/成分/對抗` 而 JSON 為 null 者 0；`描述：`↔text、`效果：`↔effect 的 presence 也 0 不符。
4. **不擅自補價格／level**
   - every non-null `price` 均在原文：靈能以共用句 `所有的技能的價格爲：D級：D+1000／C級：C+2000／B級：B+4000／A級：A+8000／S級：S+12000` 對應（共 49 張）；其餘清單頁均在各自技能段內找到該價。
   - price 分佈：靈能 16/15/9/7/2（D/C/B/A/S）；A 頁 15×A+6000＋9×S+10000＋3×null；B 頁 44×B+3000＋3×BB+4000＋5×null；C 頁 54×C+1000＋1×D+500；D 頁 65×D+500；零級 14×null；靈力通用技能 4×D+500＋1×D+1000＋3×C+1000＋2×C+2000。
   - `oncePrice` 僅 3 個非 null（靈感體質 D+1000、零級補充包 300+3XP、魔法力體質 D+500），皆可在原文頁首找到；鬥氣 D+1200 非頁首，故 oncePrice=null。
   - level 全部可由原文價前綴或原文 `等級：` 欄／原文明示等級表對上；例外部見「疑義」。
5. **結構**
   - `check_resource_json.py`：**13/13 PASS，bad 0**。
   - `render_resource.py`：**rendered 13/13**，`reader/samples/nengliangchi_*.html` 已更新。
   - 玩家 regex `§|(?<![A-Za-z0-9])p\d{1,3}(?![A-Za-z0-9])|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄`：raw 掃描 **0**；`"ref"` 0；`notes` 全部 `[]`；無 `REG`。
   - skill 誤吃下一技能標題：0（272 張皆無「另一技能名單獨成段」）。
   - 原文技能名偵測數與 JSON 對齊：靈力通用 10/10、靈能 50 偵測−1 假陽性=49、A 22+5（`名稱：`）=27、B 56−4 假陽性=52、C 68−13=55、D 70−5=65、零級 14/14。

## 高風險抽看結果

- **靈能 49 招**：心靈 6／生化 13／預言 12／念動 9／血天使 9，合計 49；各招 level/price 與所屬派系標題及價表一致；血天使 9 招 prerequisite 為原文「只有血天使可以開啓並選擇此靈能派系」；頂層 prerequisite 為原文能量池規則條件句；`亞空間之速` 原文「效果；」照錄未改。
- **通用 B/C/D 法術**：52／55／65，逐一技能名與原文比對齊全；共用區塊切分後無漏行；`=` 分隔線不進玩家文字；同一原文段多技能皆成功拆開。
- **零級法術補充包**：`oncePrice=300+3XP`（原文 block4 `價格：300+3XP`）；14 招各 `price=null`、`level=無支線`（原文 `等級：無支線`）、power=0。
- **鬥氣**：四級價 `D+1200 / C+2400 / B+3600 / A+4800` 全數保留在 prose（D/B 來自 stray 併回），0 skills、oncePrice=null，符合指定檢查。
- **奧術彈幕**：原文無價格、無等級 → `price=null, level=null`（power 10、動作「一個整輪動作」、花費 10 點魔力均有原文）。
- **解除魔法（普里米爾虛無魔法）／爆破（普里米爾虛無魔法）**：`price=BB+4000`、`level=B`，原文特殊欄「需要BB購買，但…5級（B級）法術」支撐；月靈髓液 `BB+4000/level=BB`。
- **魔力概述**：3 strays 全入 JSON；summary=`魔力是一個西方通用能量池。\n\n魔力的關鍵屬性爲智力 +感知。`（兩 stray 以單空格併回，與 md-v2 同）；「魔力的基礎用法：」「魔力的恢復：」「可選規則：」處理正確。
- **魔法力體質**：`prerequisite=null`（block5–9 是「各級法術」的學習門檻，不是購買本體的前提），原文全留 prose「法術等級要求」。
- **靈力通用技能**：10 招；無「能耗」欄→cost null；側擊碟／咒玩／靈光劍嵌入的武器、人偶數據留在效果，不另立卡。
- **靈感體質**：本體 `oncePrice=D+1000`；特性無獨立價格，不拆 skills，原文全入 prose。

## 疑義（未改，待上層裁定）

1. **通用B級法術 4 招的 level=B**：`寒冰閃耀-冰尖柱爆裂`、`霜寒刺骨`、`冰川風暴`、`法師鎖鏈` 原文無 `等級：` 也無價格，B 來自整頁清單標題「通用B級法術」。依「等級只依原文明示（等級/價前綴）」嚴格解可改 null；本輪保留，理由是同批其他頁（死氣之火、波紋功法）同做法，且頁名即原文明示級別。若上層採嚴格口徑，4 招應改 null。
2. **月靈髓液 level=BB**：原文無等級欄，取原文價格記法 `BB+4000` 前綴；若要求「法術等級＝B」可改 B（price 仍是 BB+4000）。
3. **零級法術 level=無支線**：照原文 `等級：無支線`；「無支線」非等級字母，但屬原文明示欄位，未自行改 null。
4. **鬥氣 oncePrice=null**：D+1200 出現在「D 級鬥氣」段而非頁首；依 brief「頁首基礎價」處理，四級價全留在 prose。若上層視 D+1200 為基礎價，需明示。
5. **魔力概述兩 stray 合併**：`智力` 與 `+感知。` 以單空格接為一句。原文為兩個游離片段，非同一 `<p>`；若要嚴格語法可改 `\n\n`，本輪保留（與 md-v2 一致）。
6. **魔法力體質 prerequisite 留 null**：若上層要將五行門檻搬到 prerequisite，需裁定；本輪不搬。
7. **映魂**：不在 E5/E6 範圍（屬 E4 `道力/基礎道術`），本輪未驗。
8. **writer E5 報告統計筆誤（不影響 JSON）**：B 頁實為 `B+3000×44、BB+4000×3、null×5`（合計 52），報告總表敘述「47 招 B+3000」之算術不符；A 頁實為 A+6000×15、S+10000×9、null×3。以本報告數字為準。

## Validation（本輪實際執行）

```
python build/check_resource_json.py <13 files>   → files 13, bad 0 (13/13 PASS)
python build/render_resource.py <13 files>       → rendered 13
raw regex scan / "ref" / notes / REG              → 0 / none / []×13 / 0
blocks 3821 + strays 6 原文覆蓋                   → 內容行未覆蓋 0
玩家文字逐段回查（summary/prereq/prose/skill）     → 未匹配段 0
```

無確認錯誤 → 未改 data JSON；samples 已由 render 重新產生。
臨時審核腳本於收尾時移除。
