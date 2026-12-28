# 技藝批次 J2 報告

範圍：18 檔（其他能力/BGM … 萬智牌關鍵詞能力組）。原文一律取自
`build.rule_digest.parse_blocks('資源/技藝/其他能力/'+rel)`，程式化抽字、只去欄位前綴，無 ref、notes 全 `[]`。

## 逐檔統計

| id | blocks | levels | features | skills | attachments | prose | summary 字數 | oncePrice |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| jiyi_BGM | 37 | 1 | 3 | 0 | 2 | 1 | 0 | C+2000 |
| jiyi_一次性能力合集 | 397 | 0 | 0 | 38 | 0 | 0 | 0 | null |
| jiyi_丹特麗安的書架 | 104 | 3 | 0 | 4 | 0 | 2 | 0 | null |
| jiyi_六法聚合法 | 13 | 0 | 0 | 1 | 0 | 0 | 142 | C+1000 |
| jiyi_冥星紋身 | 22 | 0 | 0 | 3 | 0 | 1 | 0 | null |
| jiyi_剛達爾夫之契 | 17 | 0 | 0 | 1 | 0 | 0 | 0 | C+2000 |
| jiyi_升格之路 | 15 | 0 | 0 | 2 | 0 | 1 | 0 | C+2000 |
| jiyi_只爲你一人的世界 | 28 | 0 | 0 | 2 | 0 | 0 | 0 | B+3000 |
| jiyi_基礎技藝 | 35 | 0 | 0 | 8 | 0 | 1 | 0 | null |
| jiyi_多重腦域分割 | 13 | 0 | 0 | 4 | 0 | 0 | 0 | null |
| jiyi_夢境與現實的詛咒 | 26 | 0 | 0 | 1 | 0 | 0 | 0 | C+1000 |
| jiyi_心象世界 | 58 | 0 | 0 | 4 | 0 | 1 | 0 | null |
| jiyi_我要這智力有何用！ | 12 | 0 | 0 | 1 | 0 | 0 | 58 | D+500 |
| jiyi_換裝空間 | 16 | 0 | 0 | 2 | 0 | 0 | 0 | C+1500 |
| jiyi_獻祭 | 19 | 0 | 0 | 1 | 0 | 0 | 0 | D+1000 |
| jiyi_生命強化 | 11 | 0 | 0 | 4 | 0 | 0 | 0 | null |
| jiyi_能量池強化 | 10 | 0 | 0 | 4 | 0 | 1 | 0 | null |
| jiyi_萬智牌關鍵詞能力組 | 101 | 0 | 0 | 17 | 0 | 1 | 22 | null |

## 原文覆蓋表（blocks → 去處；未覆蓋段：無，18 檔 strays 皆 0）

| id | 對應 |
|---|---|
| BGM | 1=title；2=essence；3=oncePrice；4=levels.traits；5、6、7–17=features（絕對唯一／調音師／BGM）；18–23=prose 自身演奏能力；24–29、30–37=attachments 移動音樂設備／應景樂隊 |
| 一次性能力合集 | 1–397 全部切為 38 個 skills；p130（名+價格+描述+效果同段）、p151（名+本質同段）按原欄位切；p371–372 為 自爆 的前述文字，併入自爆 text |
| 丹特麗安的書架 | 1=title；2–7=prose 背景；8–25／26–33／34–43=levels D／C／B；44–56=prose 幻書撰寫；57–69／70–83／84–95=skills 三本幻書；96–104=skills 史爾特的災厄之杖 |
| 六法聚合法 | 1=title；2=prerequisite；3=summary；4–13=skills 六法聚合（4 名稱、5 價格、6 描述、7–10 meta、11–13 效果） |
| 冥星紋身 | 1=title；2–4=prose 背景；5–10／11–16／17–22=skills 千眼君王／九翼龍／十臂聖子（含各自三級深造） |
| 剛達爾夫之契 | 1=title；2=essence；3=oncePrice；4=note（分類）；5–17=skill text |
| 升格之路 | 1=name+oncePrice；2=prose；3–9、10–15=skills 殺戮／頌威 |
| 只爲你一人的世界 | 1=name+oncePrice；2–25=skill 只爲你一人的世界；26–28=skill 最後和最堅固的牆（支線 S） |
| 基礎技藝 | 1–5=prose 兼容性規則；6–18=應對技（4 skills）；19–26=支援技（2 skills）；27–35=移動技（2 skills） |
| 多重腦域分割 | 1–4、5–7、8–10、11–13=4 個 skills（各自 要求→prerequisite、效果→effect） |
| 夢境與現實的詛咒 | 1=title；2、5–26=skill text；3=oncePrice；4=prerequisite（原文欄「需求」） |
| 心象世界 | 1=title；2=essence；3=prose；4=prerequisite；5–10／11–16／17–41／42–58=skills D／C／B／A（催眠之境／能量幻形／侵蝕現世／固有結界） |
| 我要這智力有何用！ | 1=title；2=essence；3=oncePrice；4–9=skill meta；10=summary（描述）；11–12=skill effect |
| 換裝空間 | 1=name+oncePrice；2–13=skill 換裝空間；14=sub name+price；15–16=skill 小矮人僕役（增幅） |
| 獻祭 | 1=title；2、4–19=skill text（4 的「獻祭：」前綴去掉）；3=oncePrice |
| 生命強化 | 1–2／3–5／6–8／9–11=4 個 skills（初級→高級，前置欄→prerequisite） |
| 能量池強化 | 1–2=prose；3–4／5–6／7–8／9–10=4 個 skills（基礎→高級） |
| 萬智牌關鍵詞能力組 | 1=title；2=essence；3=summary（描述）；4=prose 特殊；5–101=17 個關鍵詞 skills（5–11／12–17／…／97–101） |

## md-v2 差異
18 檔 md-v2 均存在。抽讀比對：md-v2 主要加 `# 檔名`、`> 來源`、`## 技藝` 等 wrapper，把原文的「名稱：內文」改寫成標題＋內文（如 BGM 絕對唯一、萬智 超載 的射程/目標/範圍），或給編號列表加 `-`；結尾（丹特麗安的書架、一次性能力合集等）完整，未見實質新增或截短。玩家文字仍以原文 blocks 為準。

## 取捨／疑點
1. **BGM**：原文「價格 C+2000＋特性：絕對唯一，BGM，調音師」→ 1 個 levels row（traits 三項）＋3 個同名 features；BGM 本體依原文列為 feature（不作 skill）。BGM道具的 2 件道具入 attachments，道具的 本質/價格/分類 原文保留在 text。
2. **一次性能力合集**：397 blocks 切成 38 個一次性 skills（非 levels）。p130 `氣氛破壞者`（原文「技藝：氣氛破壞者 價格…」獨立條目）另立 skill；p130/p151 是 HTML `<p>` 內用 `<br>` 併欄位的段，按原欄位標籤切分（未改字）。p371–372 兩段自爆引言歸入 `自爆`。原文 p276/p307/p344/p365 等段尾的 `====…` 原樣保留，未刪（來源疑似轉檔殘留，需上游確認）。每條 本質 皆保留在該 skill 的 text 首段（如「本質：自然本質」）；分類 放 note。價格含全形/`分`/`XP`/裸價一律照錄；`DD/CC/SSS` 等作 level，`500 分`、`15XP`、`1000 分` level=null。`現實拆分法` 原文「前提：無」保留 prerequisite="無"。
3. **丹特麗安的書架**：D/C/B 用 levels rows（無 traits，trees=[]）；三本幻書（20xp）與 史爾特的災厄之杖（C+2000，含 魔幻本質 段）入 skills；頁首背景文與 幻書撰寫 入 prose。無 oncePrice（分級購買）。
4. **心象世界**：D/C/B/A 四階用 skills（名稱取 催眠之境／能量幻形／侵蝕現世／固有結界）；B 階的 能耗/動作/範圍/目標/射程/持續 抽進 meta，「關鍵字：【結界】」留在 text；「前提需求」映射 prerequisite。頁首說明 p3 入 prose（不是 summary）。
5. **夢境與現實的詛咒**：單一能力＋全頁價 C+1000，oncePrice 與 skill.price 並存（與 gaizao 體例一致）；原文字樣為「需求：一個陀螺，價值 10 分」而非「前提」，仍作為 prerequisite（報告列明此判斷）。
6. **萬智牌關鍵詞能力組**：17 關鍵詞各自 price/action/effect。p24「超載」把 名稱/價格/動作/效果 以 `<br>` 併在一段；已拆出 price=D+500、action=被動，效果內「射程/目標/範圍」是被附結能力的變更項目，**保留在 effect 內**而不當本關鍵詞 meta。
7. **我要這智力有何用！**：p10 是唯一「描述：」，放頂層 summary；skill 只留 meta＋effect（p11–12）；oncePrice D+500。
8. **一般**：單一單價頁 oncePrice＝該價（BGM、六法、剛達爾夫、升格、只爲你、夢境、我要、換裝、獻祭）；分級/合集頁 oncePrice=null。無描述欄的頁 summary=""（背景文放 prose 或 skill text）。不同 ability 的 前提/前置/先決條件/要求/需求 放各自 skill.prerequisite。頁面 分類 放 skill.note（例如 剛達爾夫=契約、死神的約定/噬文者=能力）。
9. **level**：僅用原價首段（含全形正規化偵測，price 原樣保存）；`D+300`→D、`DD+1000`→DD、`CC+2000`→CC、`SSS+40000`→SSS，無級價者 null。

## 驗證
- `python work/rules-research/_JIYI_J2_build.py`：18 built；strays 0；blocks 全覆蓋；trait↔feature orphan 0（BGM 3/3）；玩家 regex 0；所有段落皆為原文子串。
- `python build/check_resource_json.py`：18 檔 PASS。
- `python build/render_resource.py`：18 檔 rendered（`reader/samples/jiyi_*.html`）。
- 獨立掃描 18 個 JSON：`§|pN|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄|REG` 命中 0；無 ref 欄位；notes 全 `[]`。
