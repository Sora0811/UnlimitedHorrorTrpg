# 專長 SB1 報告（29 條）

- 規範：`work/rules-research/_SPECIALTY_COMMON_BRIEF.md`；名單：`_SPECIALTY_REMAIN_BATCHES.md` 的 SB1。
- 原文權威：`R.parse_blocks('資源/專長/'+rel)`；md-v2 僅互證。
- Build script：`work/rules-research/_SPECIALTY_SB1_build.py`（可重跑；逐條 check / render / regex / ref / price / notes / 子串回查 / 覆蓋）。
- 範圍：建卡專長 4、互動系 7、心智系 6、生理系 12，共 29 條；一頁一 JSON。

## 統計與 Validation

- JSON **29/29**、samples **29/29**（均非空）；`check_resource_json.py` **29/29 PASS**；`render_resource.py` **29/29 rendered**。
- levels rows 合計 **75**；prose sections 合計 **5**；原文 blocks 合計 **205/205（100%）有去處**。
- regex（`§|pN|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG`）**0**；`ref` 鍵 **0**；`notes` 全 `[]`；`oncePrice` 全 `null`；levels `price` 全 `null`；`essence` 全 `null`。
- 玩家文字子串回查 **29/29 OK**（只做規範允許的 block 內換行合併；跨 block 保留段落）。
- 特別命名：`id` 照名單保留 `specialty_狼孩 / 人猿泰山`；檔名依 repository 與 `render_resource.py` 的 `/`→`__` 慣例，為 `data/specialty/specialty_狼孩 __ 人猿泰山.json` 及同名 sample。

## 通則

- **等級只用原文實際標註的「N 級」**；標題括弧 `(1~3)`、`(2)` 等不當等級來源，也不補未標註的級。
- `label`：無級名者去尾冒號（例「1 級」「2級」「3級」）；有級名者照原文保留冒號與級名（例「1 級：爆破手」「3 級：貝爺」）。
- 價格一律不標、不換算：`oncePrice:null`、`price:null`；原文自帶的 XP 句子只在文字中照錄（見疑點 4）。
- 玩家文字只去欄位前綴（`前提：`／`特殊：`／`注：`）與分級標題；不改字、異體、錯字、標點、全半角。同一 block 的 `<br>` 續行合為單空格，不同 block 以 `\n\n` 分段。
- `特殊：` 集中為 prose「特殊」；`傾城之貌` 的 `注：` 為 prose「注」（p39，獨立於 4 級之外）。
- 原文把多個欄位塞在同一 `<p>` 者，依 `<p>` 內實際 `<br>` 分行拆欄：`狼孩` p40、`程序猿` p13–14、`語言` p48、`冥想` p43–45 等。
- `summary` 全 `""`；不複製類別共同規則（建卡 p1–p4 等）。

## 條目與原文覆蓋表

`name`＝標題、`prerequisite`＝前提、`level N`＝該級標題與正文、`prose 特殊/注`＝尾段。表內每個 block 均有去處；同一 block 含多欄位者逐一列出。

| # | id | source | blocks | levels（級：label） | prose | 覆蓋去向 |
|---:|---|---|---:|---|---|---|
| 1 | `specialty_巨大身材` | 建卡專長 | p21–24（4/4） | 1：2 級 | — | p21=name; p22=prerequisite; p23–24=level 2 |
| 2 | `specialty_靈異第六感` | 建卡專長 | p25–27（3/3） | 1：2 級 | — | p25=name; p26=prerequisite; p27=level 2 |
| 3 | `specialty_傾城之貌` | 建卡專長 | p28–39（12/12） | 4：1 級、2 級、3 級、4 級 | 注 | p28=name; p29=prerequisite; p30–31=level 1; p32–33=level 2; p34–35=level 3; p36–38=level 4; p39=prose 注 |
| 4 | `specialty_狼孩 / 人猿泰山` | 建卡專長 | p40–41（2/2） | 1：3級 | — | p40=name+prerequisite+level 3; p41=level 3 |
| 5 | `specialty_鼓舞士氣` | 互動系專長 | p9–16（8/8） | 3：1 級、2 級、3 級 | — | p9=name; p10=prerequisite; p11–12=level 1; p13–14=level 2; p15–16=level 3 |
| 6 | `specialty_酒吧蒼蠅` | 互動系專長 | p17–24（8/8） | 3：1 級、2 級、3 級 | — | p17=name; p18=prerequisite; p19–20=level 1; p21–22=level 2; p23–24=level 3 |
| 7 | `specialty_魔鬼律師` | 互動系專長 | p29–37（9/9） | 3：1 級、2 級、3 級 | — | p29=name; p30=prerequisite; p31–32=level 1; p33–34=level 2; p35–37=level 3 |
| 8 | `specialty_千面人` | 互動系專長 | p38–45（8/8） | 3：1 級、2 級、3 級 | — | p38=name; p39=prerequisite; p40–41=level 1; p42–43=level 2; p44–45=level 3 |
| 9 | `specialty_聽我怒吼` | 互動系專長 | p46–53（8/8） | 3：1 級、2 級、3 級 | — | p46=name; p47=prerequisite; p48–49=level 1; p50–51=level 2; p52–53=level 3 |
| 10 | `specialty_馴獸師` | 互動系專長 | p54–61（8/8） | 3：1 級、2 級、3 級 | — | p54=name; p55=prerequisite; p56–57=level 1; p58–59=level 2; p60–61=level 3 |
| 11 | `specialty_幽默（誤）大師` | 互動系專長 | p62–70（9/9） | 3：1 級、2 級、3 級 | 特殊 | p62=name; p63=prerequisite; p64–65=level 1; p66–67=level 2; p68–69=level 3; p70=prose 特殊 |
| 12 | `specialty_爆破專家` | 心智系專長 | p1–11（11/11） | 3：1 級：爆破手、2 級：爆破鬼才、3 級：爆破之王 | — | p1=name; p2=prerequisite; p3–5=level 1; p6–8=level 2; p9–11=level 3 |
| 13 | `specialty_程序猿` | 心智系專長 | p12–15（4/4） | 2：1 級、2 級 | — | p12=name; p13=prerequisite+level 1; p14=level 1+level 2; p15=level 2 |
| 14 | `specialty_廣博知識` | 心智系專長 | p28–31（4/4） | 1：2級 | — | p28=name; p29=prerequisite; p30–31=level 2 |
| 15 | `specialty_回春妙手` | 心智系專長 | p32–40（9/9） | 3：1 級、2 級、3 級 | — | p32=name; p33=prerequisite; p34–35=level 1; p36–37=level 2; p38–40=level 3 |
| 16 | `specialty_冥想` | 心智系專長 | p41–46（6/6） | 3：1 級、2 級、3 級 | 特殊 | p41=name; p42=prerequisite; p43=level 1; p44=level 2; p45=level 3; p46=prose 特殊 |
| 17 | `specialty_語言` | 心智系專長 | p47–49（3/3） | 5：1 級、2 級、3 級、4 級、5 級 | 特殊 | p47=name; p48=prerequisite+level 1+level 2+level 3+level 4+level 5; p49=prose 特殊 |
| 18 | `specialty_鋼鐵胃袋` | 生理系專長 | p5–9（5/5） | 1：3 級 | — | p5=name; p6=prerequisite; p7–9=level 3 |
| 19 | `specialty_荒野求生` | 生理系專長 | p10–20（11/11） | 3：1 級：求生專家、2 級：荒野生存、3 級：貝爺 | — | p10=name; p11=prerequisite; p12–14=level 1; p15–17=level 2; p18–20=level 3 |
| 20 | `specialty_即時備戰` | 生理系專長 | p21–29（9/9） | 3：1 級、2 級、3 級 | 特殊 | p21=name; p22=prerequisite; p23–24=level 1; p25–26=level 2; p27–28=level 3; p29=prose 特殊 |
| 21 | `specialty_健步如飛` | 生理系專長 | p30–37（8/8） | 3：1 級、2 級、3 級 | — | p30=name; p31=prerequisite; p32–33=level 1; p34–35=level 2; p36–37=level 3 |
| 22 | `specialty_精通先攻` | 生理系專長 | p38–45（8/8） | 3：1 級、2 級、3 級 | — | p38=name; p39=prerequisite; p40–41=level 1; p42–43=level 2; p44–45=level 3 |
| 23 | `specialty_警覺` | 生理系專長 | p46–53（8/8） | 3：1 級、2 級、3 級 | — | p46=name; p47=prerequisite; p48–49=level 1; p50–51=level 2; p52–53=level 3 |
| 24 | `specialty_空空妙手` | 生理系專長 | p54–59（6/6） | 2：2 級、3 級 | — | p54=name; p55=prerequisite; p56–57=level 2; p58–59=level 3 |
| 25 | `specialty_強健背肌` | 生理系專長 | p60–65（6/6） | 2：1 級、2 級 | — | p60=name; p61=prerequisite; p62–63=level 1; p64–65=level 2 |
| 26 | `specialty_忍耐力` | 生理系專長 | p74–81（8/8） | 3：1 級、2 級、3 級 | — | p74=name; p75=prerequisite; p76–77=level 1; p78–79=level 2; p80–81=level 3 |
| 27 | `specialty_特技駕駛` | 生理系專長 | p94–97（4/4） | 1：3 級 | — | p94=name; p95=prerequisite; p96–97=level 3 |
| 28 | `specialty_死硬` | 生理系專長 | p98–109（12/12） | 5：1 級、2 級、3 級、4 級、5 級 | — | p98=name; p99=prerequisite; p100–101=level 1; p102–103=level 2; p104–105=level 3; p106–107=level 4; p108–109=level 5 |
| 29 | `specialty_武器嫺熟` | 生理系專長 | p110–113（4/4） | 1：2 級 | — | p110=name; p111=prerequisite; p112–113=level 2 |

## 未覆蓋段與範圍外

- 本批 29 條的條目範圍內：**未覆蓋 0 段**（205/205）。
- 建卡專長 p1–p4（建卡限定／不可正常購買）是類別共同規則，未複製進本批條目；其餘他條專長（含 pilot 的 `特殊身份`、`洞察人心`、`鋼鐵意志`、`方向感`、`暗器大師` 等）均在名單外，未收錄。
- 互動系／心智系／生理系檔首即為 pilot 條目，未見另置的類別共同前言；各檔其他 blocks 屬其他專長。

## md-v2 差異

- 逐條目比對 md-v2：本批條目未見用字差異；md-v2 主要把標題重排為 `##`／`###`、把同段分行展開。
- **程序猿**：md-v2 把原文 p14 的「2 級：」誤接在 1 級段落末尾；JSON 依原文 `<p>` 內實際換行，將「2 級：」獨立為 label，p14 前半才是 1 級正文。
- **狼孩 / 人猿泰山**：原文 p40 把標題、前提、「3級：」與正文塞在同一 `<p>`；JSON 拆出 title／prerequisite／level 3。p41 為 3 級續段。md-v2 的軟換行與本批 block 內合併為單空格的做法不影響文字。
- **傾城之貌**：md-v2 的尾段「注」不在 4 級小節內；JSON 依原文 p39 另放 prose「注」。
- **酒吧蒼蠅 / 忍耐力**：原文 p24／p81 尾部的長分隔線與正文在同一 `<p>`，md-v2 也保留；本批依「只去前綴」保留於 3 級 text。
- **語言**：p48 為前提＋5 個分級全部行內；p49 為兩個「特殊：」；JSON 拆成 5 級＋prose「特殊」。

## 疑點

1. **最重要：`鋼鐵胃袋` 標題括弧寫「(2)」，內文實際只有「3 級：」且無 2 級段落**。依共同指示「等級依原文實際標註」，本批只建 3 級（levels=[3]），沒有造 2 級；若主線視標題為準，需原文裁定，不能由本批自行補級。
2. **`狼孩 / 人猿泰山` 的 id 含 `/`**：JSON `id` 與 `name` 照名單保留；檔名／sample 依既有 `/`→`__` 慣例，為 `specialty_狼孩 __ 人猿泰山`（兩側空格保留，與 `render_resource.py` 一致）。
3. **`酒吧蒼蠅` p24、`忍耐力` p81 的分隔線**：原始 `<p>` 與 md-v2 都帶 `=====…`，本批照錄進 3 級 text；若主線要清理為純規則文字，可統一後處理，不影響條目結構。
4. **`語言` 原文自帶 XP 句**：p48 第 5 級「花費 1XP」、p49「每級購買價格皆只需要 3XP」均為原文玩家文字，照錄；`price`／`oncePrice` 一律 null，未做換算或欄位化。
5. **其他實際級標註與標題範圍不同者**：`巨大身材` 只 2 級、`靈異第六感` 只 2 級、`廣博知識` 只 2 級、`特技駕駛` 只 3 級、`武器嫺熟` 只 2 級；皆依實際標註，未按括弧補級。
