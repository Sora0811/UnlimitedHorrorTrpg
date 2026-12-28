# 血統批次 X5 報告（14 檔）

- 產出：`data/bloodline/<id>.json` ×14；`reader/samples/<id>.html` ×14（經 renderer）。
- 建檔腳本：`work/rules-research/_XUEZAO_X5_build.py`（`parse_blocks` 抽取；`parse_strays` 全檔 0）。
- 原文：`資源/血統/<rel>`；md-v2 只作互證。無 REG、無 `ref`、`notes: []`。

## 統計（blocks／summary 字數／levels／features／skills／prose）

| id | blocks | summary字 | L | F | S | P |
|---|---|---|---|---|---|---|
| bloodline_亞斯加德神性武者 | 61 | 186 | 5 | 14 | 0 | 0 |
| bloodline_人魚 | 176 | 10 | 5 | 15 | 10 | 1 |
| bloodline_光明神 | 48 | 22 | 5 | 19 | 0 | 0 |
| bloodline_圓桌騎士 | 313 | 0 | 5 | 19 | 24 | 2 |
| bloodline_加百列 | 109 | 110 | 5 | 19 | 0 | 0 |
| bloodline_拉斐爾 | 96 | 110 | 5 | 19 | 0 | 0 |
| bloodline_沙利爾 | 113 | 110 | 5 | 23 | 0 | 1 |
| bloodline_米迦勒 | 91 | 110 | 5 | 18 | 0 | 0 |
| bloodline_天使之塵_總綱 | 11 | 1178 | 0 | 0 | 0 | 1 |
| bloodline_路西法 | 91 | 110 | 5 | 18 | 0 | 0 |
| bloodline_晨光之子 | 44 | 321 | 4 | 12 | 0 | 0 |
| bloodline_瓦爾基里 | 37 | 241 | 4 | 9 | 0 | 0 |
| bloodline_艾爾拉思天使轉生 | 58 | 183 | 5 | 19 | 0 | 0 |
| bloodline_草薙家族之不滅神焰血脈 | 142 | 0 | 4 | 9 | 10 | 3 |

**原文覆蓋：14 檔全部 blocks 均有去處（未覆蓋段 0）、strays 0。** 標題／本質／屬性／頁首欄位均歸入 top-level 或 levels；技能樹與規則段歸入 skills／prose；特徵明細逐段歸入 features。玩家文字切段後皆為原文 blocks 子串（建檔腳本內建檢查）。

## md-v2 互證
- 14 檔 md-v2 內容與原文 blocks 的全部內容互證一致；差異僅為 markdown 格式（特性名／技能樹標題以 `#` 呈現、標題冒號省略、級名拆行），未發現 md-v2 獨有的規則差異。
- 原文段內 CRLF 合併為單空格（brief 允許例外）：圓桌騎士 blocks 17、19、35、48、63；草薙 blocks 21、24、37、89、130（特性／技能名中的 `<br>`）。

## 取捨與疑點（按檔）

1. **加百列**：名單／`name`／`id` 用「加百列」；原文 b1 標題作「加百利」，內文亦混用「加百利／加百列」。依名單定 name，玩家文字保留原文。
2. **亞斯加德神性武者**：A 級特性行「提升 - 武鬥專家 神賜僕役」缺逗號；以同級詳述段名切為 `提升 - 武鬥專家`、`神賜僕役`、`提升勇者之路` 三個 trait，未改字。trait「瓦爾希里亞之珍饈」對應詳述「瓦爾希里亞珍饈」、trait「提升勇者之路」對應詳述「勇者之路」：feature.name 用 trait 行原文、text 去詳述段名。
3. **圓桌騎士**：高文／帕西瓦爾／特里斯坦／蘭斯洛特的特性行以空白或換行分隔而缺逗號，已依同級詳述段名切成正確 trait。trait「提升特性 - 高傲決鬥者」「提升特性 - 傲決鬥者」對應詳述「高傲決鬥者」：feature.name 用 trait 原文、text 去詳述段名。等級標題（加雷思變化…）為原文級名；「怒氣」為 prose；「真容」preamble 為 prose（b234）。
   - 技能：原文每個 tier 只有一個「樹／招式價格」行（D+500、C+1000、B+2000、A+4000、S+8000），未逐技能標價；各 tier 的每個 skill item 套用該級共通 `price`，`level` 由該價推得。tier D/C/B/A/S 分別 7/7/4/4/2 項。D 級「圓桌勇氣」無效果段，`effect:null`，被動文字在 `text`。
4. **草薙家族之不滅神焰血脈**：等級只有 D/C/B/A（無 S）、無價格行 → `price:null`。C 級起無能量池／特殊欄 → null。技能價格逐項原文：`CC+1500`／`CC+3000` 的 skill `level` 記「CC」。原文「必殺技：」作技能段名；「超必殺技：B+2000」放 prose（title 超必殺技、text B+2000）；「MAX 超必殺技 A+4000（每次發動耗費 2 點意志）」放 prose（title MAX 超必殺技）。「控火等級」為 prose。技能樹欄名原文「草雉流古武術」照抄（另處原文作草薙）。
5. **瓦爾基里**：原文各級只有價格行（D+600…）而無級名；`label` 用該原文價格行、`level` 由價格推得，`price` 同值。`summary` 開頭保留副標「Valkyrie 變化」及「描述」全文（含「本血統只有女性角色纔可以選擇。」；原文無「前提」欄，故 `prerequisite:null`）。只到 A。
6. **人魚／光明神／晨光之子**：等級均無價格行 → `price:null`。光明神 C/B/A 的「描述：無」依原文保留為 `text:"無"`。晨光之子只有 D/C/B/A；`label` 由「D ：」清成「D」。人魚 D 級技能樹「激烈之詩」的結果表（結果／影響／1-20…）保留於該技能 `effect`，增幅段在其後，順序照原文。
7. **天使之塵各分檔（加百列／拉斐爾／沙利爾／米迦勒／路西法）**：D 級 特性「天使降臨」詳述原文內含該天使專屬法器規格（加百列「黃銅號角」、拉斐爾「真本聖經」）與沙利爾月相表；全部保留在該 feature 文字內，未拆 attachments。沙利爾檔首「特殊：…既是天使，又是墮天使」放 prose。沙利爾 B/A/S 特性列有「邪眼之力（負特性）」但同級無獨立詳述段（C 級有），該級同名 feature.text 以 trait 名補足。
8. **天使之塵_總綱**：依 brief 只 prose＋summary，無 levels/features/skills。`summary` 取 b2–b10（總綱敘事全文），`prose` 取 b11（崇拜天使選擇規則），prose title 用 b1 原文「天使之塵（修正版）」。
9. **無獨立詳述的 trait**（review brief 允許）：`屬性自由分配`／`自由屬性分配`／`全屬性自由分配`／`全自由屬性分配` 的 feature.text 用該級 `attributes` 屬性句；`光明生物`、`信仰導向` 及上述沙利爾各級 `邪眼之力` 用 trait 名。trait↔feature 同名同級同 rank，雙向一致（orphan 0）。
10. **essence**：亞斯加德、天使之塵五檔、艾爾拉思原文無本質列，依目錄填「光明生物」；圓桌騎士亦依目錄填「光明生物」（原文無本質列）。其餘取原文本質。
11. **summary**：圓桌騎士／草薙原文無總描述 → `""`。亞斯加德取 b2 導言；晨光之子取 b3+b4；艾爾拉思取 b2–b8；總綱見上。
12. **附件**：全部 0（原文無獨立附件規格；法器嵌在 feature 內，見 7）。

## Validation
- `python build/check_resource_json.py <14檔>`：**PASS 14/14**（bad 0）。
- `python build/render_resource.py <14檔>`：**rendered 14/14**。
- trait↔feature 同名同級同 rank orphan **0**（雙向；14 檔各 14/15/19/19/19/19/23/18/0/18/12/9/19/9 條）。
- 玩家 regex（`§`、`pN`、待裁定、原文疑誤、原文無此欄、自檢、段號、節錄、REG）**0 命中**；無 `ref`；`notes: []`。
- 建檔腳本自檢另含：字符串皆為原文 block 子串、strays 0、原 block 覆蓋完整。
