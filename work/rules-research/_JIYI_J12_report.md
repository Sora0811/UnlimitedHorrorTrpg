# J12（肉搏技藝 14 檔）建檔報告

- 範圍：`data/jiyi/jiyi_<id>.json` ×14、`reader/samples/jiyi_<id>.html` ×14（經 `build/render_resource.py`）。
- 建檔腳本：`work/rules-research/_JIYI_J12_build.py`（`parse_blocks` 程式化抽字；同 block 內以 `<br>` 分行者在 block 內切成連續子串，不增減字）。
- 玩家文字全部逐字取自原文 blocks（只去欄位前綴）；段內換行合併單空格，段間 `\n\n`；未寫 `ref`；`notes=[]`。
- 原文 leaf：`Resource/資源/技藝/肉搏技藝/<rel>/index.html`，邏輯 source：`資源/技藝/肉搏技藝/<rel>`。

## 每檔統計（原文 blocks / levels / features / skills / prose / summary 字數）

| id | blocks | strays | levels | features | skills | prose | summary | essence | oncePrice | prerequisite |
|---|---|---|---|---|---|---|---|---|---|---|
| jiyi_氣掌握 | 17 | 0 | 4 | 0 | 0 | 0 | 9 | null | null | null |
| jiyi_波動拳 | 25 | 0 | 0 | 0 | 5 | 0 | 0 | null | D+500 | 原 b3 前提（見原文） |
| jiyi_海虎爆破拳 | 22 | 0 | 4 | 0 | 0 | 1 | 34 | null | null | null |
| jiyi_無名肉搏技 | 5 | 0 | 0 | 0 | 2 | 1 | 0 | null | DD+1000 | null |
| jiyi_無限拳 | 27 | 0 | 0 | 0 | 5 | 0 | 0 | null | D+500 | 原 b2 前提 |
| jiyi_獸王拳 | 34 | 0 | 4 | 0 | 0 | 2 | 38 | null | null | null |
| jiyi_真釋迦擲象功 | 6 | 0 | 0 | 0 | 9 | 1 | 224 | 特異本質 | null | null |
| jiyi_究極亡靈踢 | 8 | 0 | 0 | 0 | 1 | 1 | 0 | null | B+3000 | 原 b6「基本需求」 |
| jiyi_聖堂防身術 | 81 | 0 | 0 | 0 | 11 | 2 | 109 | null | null | null |
| jiyi_花神七式 | 33 | 0 | 0 | 0 | 7 | 4 | 187 | null | CC+3000 | 原 b2 前提 |
| jiyi_蛇咬之拳 | 34 | 0 | 4 | 0 | 0 | 2 | 254 | null | null | null |
| jiyi_蠻子也學得會的初級法術 | 10 | 0 | 0 | 0 | 3 | 1 | 370 | 魔幻本質 | null | 原三法「前置」：擁有“氣”能量池 |
| jiyi_釘拳 | 3 | 0 | 0 | 0 | 1 | 1 | 151 | null | D+500 | 原 b1 前提 |
| jiyi_雷電神腿 | 51 | 0 | 0 | 0 | 9 | 2 | 50 | null | Ｃ＋３０００ | null |

合計：blocks 356、strays 0、levels 16、features 0、skills 53、prose 18。本批無 traits/features（orphan 0）。

## 原文覆蓋表（blocks → 去處；未覆蓋 0 段、游離段 0）

- **氣掌握**（17）：b1 title；b2 summary；b3–10 levels/D 級；b11–13 levels/C 級；b14–15 levels/B 級；b16–17 levels/A 級。
- **波動拳**（25）：b1 title；b2 oncePrice/波動拳.price；b3 prerequisite；b4–6 波動拳；b7–10 真・波動拳（3XP）；b11–15 豪波動；b16–20 龜派氣功波動拳（6XP）；b21–25 真空波動拳。
- **海虎爆破拳**（22）：b1 title（括號分類 → prose 分類）；b2 summary；b3–6 levels/D 氣灌雙拳；b7–10 levels/C；b11–15 levels/B（含「天空爆破拳」小標）；b16–22 levels/A（含「海虎爆破拳」小標與全段）。
- **無名肉搏技**（5）：b1 prose 無名武功系列＋oncePrice；b2–3 無名掌法；b4–5 無名爪法。
- **無限拳**（27）：b1 title＋oncePrice；b2 prerequisite；b3–6 無限拳；b7–10 C 級無限拳；b11–17 B 級無限拳；b18–22 A 級無限拳；b23–27 真・無限拳。
- **獸王拳**（34）：b1 title（括號分類 → prose）；b2 summary；b3–5 prose 修習說明；b6–8 levels/D；b9–16 levels/C；b17–24 levels/B；b25–34 levels/A（含白金之拳、世界之拳）。
- **真釋迦擲象功**（6）：b1 title＋essence（本質在該 block 第 2 行）；b2 prose 分類；b3 intro→summary＋釋迦穩固體式＋釋迦佛掌；b4 大摔碑式／金剛粉碎／飛星傳恨／羅摩擒龍／須彌周流（前半）；b5 須彌周流（後半）；b6 如露如電／達摩拔山。
- **究極亡靈踢**（8）：b1 title；b2 prose 分類；b3 price；b4–5 skill.text；b6 prerequisite；b7 cost；b8 effect。
- **聖堂防身術**（81）：b1 title；b2 summary；b3 prose 精神集中；b4 prose 變體；b5–11 −0；b12–18 −1；b19–25 −5；b26–32 −7；b33–39 −13；b40–46 −25；b47–53 −33；b54–60 −49；b61–67 −54；b68–74 −73；b75–81 −83。
- **花神七式**（33）：b1 title＋oncePrice＋單招價格（prose）；b2 prerequisite；b3 summary；b4 prose 特殊的；b5 prose 花飛花；b6 prose 狀態持續時間；b7–10 花須蝶芒；b11–14 披星戴月；b15–18 飛花落葉；b19–23 枯木生花；b24–26 花飛蝶舞；b27–29 移花接玉；b30–33 花神莫敵。
- **蛇咬之拳**（34）：b1 title；b2 summary；b3 prose 注 1；b4 prose 注 2；b5–11 levels/D 蛇；b12–18 levels/C 蟒；b19–26 levels/B 蛟龍；b27–34 levels/A 荒蛇之牙。
- **蠻子也學得會的初級法術**（10）：b1 title；b2 essence；b3 prose 分類＋summary（對話）；b4–6 飛翔術；b7–8 風刃術；b9–10 粉碎術（含額外效果、扮演效果）。
- **釘拳**（3）：b1 title＋prerequisite＋summary；b2 prose 畫面效果；b3 skill（名稱/價格/性質/能量/效果/詳細/升級表/上限）。
- **雷電神腿**（51）：b1 title＋oncePrice＋分類（prose）；b2 summary；b3–6 基礎身法；b7 技能樹標題（section 名）；b8 prose 技能樹說明；b9–11 電光初現；b12–16 雷電橫空；b17–19 雷動九天；b20–25 蛇行電步；b26–30 雷電分飛；b31–37 春雷乍響；b38–45 雷霆萬鈞；b46–51 電光毒龍鑽。

## md-v2 互證差異

- 名單 14 檔在 `md-v2/資源/技藝/肉搏技藝/` 皆有檔。逐 block 去除空白比對後，差異全部來自 md-v2 把同一 block 內的多行升為 `##`/`###` 標題，因而略去緊隨的「：」或換行（例：氣掌握 b3「D 級 +500 ：…」→ `## D 級 +500`＋正文；聖堂「招式效果：」「連續技：」；釘拳 b2–b3 全段標題化；雷電 b7「技能樹：」）。
- 正文字詞未見缺失；本批一律以原文 blocks 為準，**未採用 md-v2 的標題切法**，冒號、空白、標點照原文。

## 取捨與疑點（原文照錄、未自行裁定）

1. **價格原樣**：等級式或含幣值的價格依原文保留空格/全形/「分」後綴，如 `D 級 +500`、`A 級 +6000`、`+1000 分`、`D+1000 分`、`Ｃ＋３０００`、`Ｃ＋１０００`；`level` 另行正規化（Ｄ→D 等）。`oncePrice` 取頁首價（波動拳 D+500、無限拳 D+500、無名 DD+1000、花神 CC+3000、雷電 Ｃ＋３０００）；其餘分級/多招頁為 null。
2. **海虎爆破拳**：D 級原文技名為「氣灌雙拳」；C/B 級原文僅有價（C+2000、B+4000），levels `label` 用原文子串 C/B；A 級價 `A 級 +6000`、段內另起「海虎爆破拳」小標，全數保留於 text。頁首分類「（招式 . 拳法）」另存 prose。

   **原文前提/價格倒掛疑點**：真釋迦擲象功的「如露如電」B+1000 前提「A 級師子縛手」、「達摩拔山」B+1000 前提「A 級擲象祕傳」、「飛星傳恨」C+1000 前提「B 級擲象祕傳」，原文如此，未改。同頁「拌碑成功後…」與「摔碑」用字不一，亦照錄。
3. **究極亡靈踢**：原文 b8「效果：：全力攻擊發動…」有雙冒號；去「效果：」後 effect 開頭保留「：」。原「基本需求」寫入頂層與 skill 的 `prerequisite`。
4. **花神七式**：七招共用單招價 D+1000（原文 b1 括號「單獨購買其中一招，價格是 D+1000」），故各 skill price 皆 D+1000／level D；括號內文另存 prose「單招價格」。性別價差留在頂層 prerequisite。只有「花須蝶芒」的「特殊：…」放 `note`，其餘招式段全在 text。
5. **聖堂防身術**：每招「加成：…」放 `note`（沿用既有批次慣例）；「先決」放 `prerequisite`；「連續技」「進化」留在 effect 並保留原標籤；價 `D+1000 分` 照錄。頁規則 b3 標題（精神集中）與 b4「變體」為 prose 自訂小標。
6. **蠻子也學得會的初級法術**：原文無頁級「描述」欄，summary 放 b3 對話（去首行「分類：技藝」）；三法術共用「前置：擁有“氣”能量池」，寫入頂層 prerequisite 與各 skill。魔幻本質。
7. **無名肉搏技**：b1（含 `DD+1000`、自由動作、系列名）全句放 prose「無名武功系列」；`oncePrice` 記 DD+1000。技能 `action` 未推填（b1 是系列共用敘述，非每招欄位）。
8. **雷電神腿**：「雷電分飛（招式）」原文為「２１ＸＰ進化―…」，`price` 記 `２１ＸＰ進化`、`level` null；各招式名保留「（招式）」。技能樹共用說明放 prose「技能樹說明」（原序：基礎身法→技能樹說明→技能樹）。全形價格照錄。
9. **氣掌握／獸王拳／蛇咬之拳／海虎爆破拳**：無獨立招式名或無動作欄的等級式內容放 `levels`（text 含全部等級效果）；有獨立名稱的招式/法術放 `skills`。獸王拳 b3–5（內力/替換/可選規則）放 prose「修習說明」，b2 作 summary；等級價裸價 `800／1600／3200／6400` 照錄。蛇咬之拳四級 label 用原文「蛇／蟒／蛟龍／荒蛇之牙」，price `+1000 分` 等。
10. **表述分欄**：聖堂、雷電的 effect 去「招式效果：」；「消耗」「價格」「前提／先決／強化前提／前置」等入對應欄位；「連續技／進化／增幅／連招／額外效果／扮演效果」保留標籤併 effect（花神「特殊」入 note、釘拳「性質：招式」入 note、釘拳「詳細／升級表／上限」入 effect）。

## 自檢

- `python build/check_resource_json.py`：14/14 **PASS**（files 14 bad 0）。
- `python build/render_resource.py`：14/14 **rendered**（reader/samples/jiyi_<id>.html）。
- 腳本 `audit`：blocks 全覆蓋（uncovered 0）、strays 0、trait↔feature orphan 0、玩家 regex 0（含全部字串掃描）、`ref` 0、`notes=[]`；每個玩家文字段經 `\n\n` 切段皆為原文 block 子串。
