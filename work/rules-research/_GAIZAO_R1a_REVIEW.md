# GZ2a／GZ2b 改造資料獨立覆核（R1a）

- 覆核範圍：`data/gaizao/` 20 檔（GZ2a 9、GZ2b 11）與其 rendered samples；只讀原 blocks 與 writer 報告。
- 方法：自寫獨立腳本，逐檔以 `R.parse_blocks('資源/改造/'+rel)` 重驗；另以 `R.parse_strays` 核對循環系統的 HTML 游離文字。
- 檢查：玩家文字逐段回原文（只容許去欄位前綴、既有 CRLF 合併）、block 覆蓋、levels／features／skills／attachments／prose、trait↔feature orphan／rank、玩家 regex、`ref`、`notes`。
- 結論：**20/20 PASS**（GZ2a 9/9、GZ2b 11/11）。確認錯誤 **14 處／4 檔，已修**；未修疑義列於第四節。

## 一、批次通過數（修後）

| 批次 | 檔數 | 保真 | 覆蓋 | 結構 | 衛生 |
|---|---:|---:|---:|---:|---:|
| GZ2a（人機改造） | 9 | 9/9 PASS | 9/9 PASS | 9/9 PASS | 9/9 PASS |
| GZ2b（科技改造） | 11 | 11/11 PASS | 11/11 PASS | 11/11 PASS | 11/11 PASS |

- 保真：修後玩家文字段落皆可回原文；沒有改字、改標點或摘要。GZ2b 跨 block 排版合併的殘差見第四節第 5 點。
- 覆蓋：原文 594＋HTML 游離 2 段（GZ2a）、1162 段（GZ2b）全部有去處；無規則內容遺漏。頁名、欄位名、特性名改用 schema 欄位、純標題拆分均已列明。
- 結構：官方 `check_resource_json.py` **20/20 PASS**；`render_resource.py` **20/20 rendered**。levels 必要欄位齊；features text 非空；trait→feature orphan 0、feature→trait orphan 0、rank mismatch 0；以 `(branch, level, name)` 計的 trait／feature 重複 0，skills 重複鍵 0。
- 衛生：玩家文字 regex（`§|pN|待裁定|原文疑誤|原文無此欄|自檢|段號|節錄`）0 命中；`ref` 0；`notes=[]` 20/20；無額外頂層鍵。
- 內容量：GZ2a 73 levels／272 features／0 skills／20 prose；GZ2b 39 levels／105 features／73 skills／12 attachments／16 prose。

## 二、人工抽看結果

- **GZ2a 人機改造**：9 檔的價格、等級、屬性、特性、特性內文、位置／前提與 specials 逐列看過；深挖神經系統 14 列／78 特性、插件 19 列／67 特性、運動系統 16 列／58 特性與義肢／義體 7 列。 trait↔feature 對應、無詳述特性的 fallback、四項義體的負效呈現均與報告一致，沒有發現錯接等級或漏列規則。
- **GZ2b 星際陸戰隊／星際戰甲**：星際陸戰隊 12 列、46 特性，灰騎士五項靈能與 C/B/A 升級規則均在；星際戰甲 15 技能、5 件戰甲、後段 208 段覆蓋完整，無技能文字吃進下一技能標題。
- **GZ2b 技能樹 6 檔**：星際戰甲 15、特甲 11、崩源體 6、蒼色 18、獵戶座 9、艦娘 14，合計 73 條技能；逐條看 name／price／level／branch／前置／動作／能耗／射程／目標／持續。未見下一技能名被吞進 effect；同名「第一級／第二級」以 branch 區分；艦娘／獵戶座純數字價格技能 level=null 正確。
- **GZ2b 相連附件與長文**：星際戰甲 5 件、特甲 4 件、蒼色 3 件附件的 name／relation／text 與原文對應；強殖裝甲凱普單一特性長文（含裝備與武裝）、AA 巨人殖裝、艦娘 6 分支與 14 特性、機裝少女 5 特性均核對。
- **總綱**：`gaizao_人機改造_總綱` 無 levels／features／skills，summary 149 字＋prose 5 段，16 段全覆蓋；oncePrice=null。

## 三、確認錯誤（已修，14 處／4 檔）

1. **`gaizao_特甲兒童訓練` skills.effect：11 段冒號後空格被吃掉**（blocks 26、27、34、54、60、61、82、103、104、110、111）。
   - 例：原文 block 26「傳送供能： 你…」誤成「傳送供能：你…」；block 110「12.7mm超導式重機槍 ： 你…」誤成「12.7mm超導式重機槍：你…」。
   - 其餘為傳送彈藥、轉換四肢、空中之翼、長腕、灼刃、拆彈專家、爆炸專家、爆炸嗅覺、強效偵測；皆只補回原文空格，未改字。
2. **`gaizao_蒼色騎士` skills「懸浮」effect：冒號後空格被吃掉**（block 160「飛行： 獲得…」誤成「飛行：獲得…」）。已補回。
3. **`gaizao_強殖裝甲` AA 巨人殖裝 level.text 保留「描述：」前綴**（block 58）。已去前綴。
4. **`gaizao_逆生命樹程序體：機殼` S 無神論 level.text 保留「描述：」前綴**（block 107；名稱來源另為 block 102）。已去前綴。

修後重驗：官方 check 20/20 PASS、render 20/20；自寫腳本玩家文字 not-in-source = 0、orphan = 0、rank mismatch = 0、regex = 0、ref = 0、notes=[]。已重 rendered 全部 20 個 samples。

## 四、疑義／取捨（未改）

1. **GZ2a 內文小標改映射到 trait 名**：原文「耗能：」5 處（呼吸 blocks 20/39/50、神經 block 128、義肢 block 21）之 body 被收進 trait「能耗」；運動 block 55「強力肌肉：」被收進 trait「人造肌肉」。正文均有保留，無規則遺漏；只丟小標前綴。神經 block 68「請注意：」成為獨立腦子 prose 的正文前綴刪除。屬名稱異體／合併取捨。
2. **`gaizao_插件.json` 頂層 essence 取等離子系列 block 78「科技本質」**；但人工丹田、龍晶核心各段有「本質：魔幻本質」且已保留在 row.text／特性。該檔並無全檔共同「本質」行，所以頂層 essence 的選擇有語意疑義（未改）。
3. **義肢／義體的四個義體**：原文「負效：特殊」被結構化為 trait `負效`／rank `特殊`，feature text 以「效果：」開頭；四項 body 完整。rank 的語意（類型或階級）屬維護端裁定，未改。
4. **循環系統的 HTML 游離文字**：`R.parse_blocks` 得 47 段；另 2 段原 HTML 文字「獨立心臟：」「雷因斯聖血」用 `R.parse_strays` 補入（前者成 prose 標題，後者成 C 列）。若只把 `parse_blocks` 當唯一權威，這 2 段須由維護端確認；它們確為原 HTML 既有文字，非新增規則。
5. **GZ2b 有 34 處相鄰原 block 以單空格合併成同一段**（星際陸戰隊 5、星際戰甲 8、特甲 5、機殼 3、強殖 9、蒼色 4）。文字逐字一致，只少了 block 邊界（例：聖錘之手靈能屬性列、五件戰甲屬性列、特甲四件武器規格、機殼「1：血統／2：改造」列表、強殖裝備資料列）。本覆核視為已知「跨段合併」排版取捨，未改；若要求每段都必須是某一單一 block 的字面子串，這 34 處是唯一殘差。
6. **GZ2b 名稱異體／群組標題**：機裝少女 block 10 內文標題「機甲招來」、trait 用「機甲召來」；艦娘 block 13「艦娘訓練Ⅰ」對 trait「艦娘訓練」，block 63「D 級：每個 D+500」由各技能自己的 price 承載，block 44「戰列艦改造 / 正航改造 A+4000」拆為兩列 branch。均見 writer 報告，內容未漏。
7. **頁名與章節標題**：`gaizao_生殖系統`、`gaizao_義肢與義體`、`gaizao_人機改造_總綱` 等頁名如「人機改-生殖系統」未逐字當玩家文字，依名單使用規範化 id/name；神經／運動等子系統以原文頁名作 prose title。屬 schema 結構欄，不計缺段。
8. **星際戰甲本質**：原文本質作「特異本質」（位於科技本質改造資料夾），照錄未改，已在 writer 報告揭示。
9. **維護註記**：本次修正直接落在 JSON；writer 的 `_GAIZAO_GZ2b_build.py` 不在本次允許修改範圍，未動。若日後重跑 writer build，第三節的 12 個空格與 2 個「描述：」前綴會被還原，需同步修 build 再重建。

## 五、方法與收尾

- 腳本以原 blocks 為準，未沿用 writer 的 `audit` 或 `self-check`；所有玩家欄位（summary、levels、traits、features、skills 各文字欄、attachments、prose）逐值切段反查。
- 原文覆蓋逐 block 以標籤、句子、特性清單拆解核對；同時檢出 writer 報告因「忽略所有空白」而沒抓到的 whitespace 實錯（本次 12 處）。
- 最終驗證：`check_resource_json.py` 20/20 PASS；`render_resource.py` 20/20 rendered；trait／feature orphan 0、rank mismatch 0；regex 0；ref 0；notes=[]。
