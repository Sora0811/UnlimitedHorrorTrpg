# 技藝 J7 獨立覆核（RJ7）

範圍：J7 17 檔 `data/jiyi/jiyi_*.json`（六合槍、槍法掌握、清河戈術、焚城槍法、盤蛇七衝陣、花飛舞槍訣、龍王槍術『怪奇談』、將技、示現流、程咬金三板斧、雲耀太刀、魚龍大活殺、九曜極速（身法）、天位力量、天魔功（心法）、皇璽劍印、紫微玄鑑（心法））。
方法：自寫腳本重讀 `parse_blocks('資源/技藝/'+rel)`＋`parse_strays`，逐行檢查 JSON 玩家文字是否為原文子串（僅允許段內新行改單空格）；原文 blocks/strays 逐字回推覆蓋；另檢查結構必填、trait↔feature orphan、同名重複、skills meta、玩家 regex、ref、notes；官方 check/render 重跑。抽看全部高風險檔（天位力量、天魔功、皇璽劍印、紫微玄鑑、將技、龍王槍術、焚城槍法、盤蛇七衝陣，另含將技原文單 block 拆段）。

## 覆核計數

| 項目 | PASS | FAIL |
|---|---:|---:|
| 原文保真（修前） | 16 | 1（天魔功：1 個 skill name 非原文） |
| 原文保真（修後） | 17 | 0 |
| 原文覆蓋 | 17 | 0 |
| 結構（validate/必填/orphan/dup） | 17 | 0 |
| 玩家衛生（regex/ref/notes） | 17 | 0 |

- 確認錯誤：1（已修）；未修確認錯誤：0。疑義列於末節，不改。
- 官方 `check_resource_json.py`：17 PASS / bad 0；`render_resource.py`：17 rendered。
- 合計：886 blocks＋1 stray；levels 25、features 0、skills 95、prose 6、attachments 0。
- 原文覆蓋：全部 blocks/strays 均有去處（含 CRLF 段內合併、標題欄位、分隔線略過）；低於 98% 字面子串者抽驗均為欄位標籤／標點／分隔線（如「效果：」「價格：」「先決條件：」「――――」），無正文漏段。
- 玩家 regex 0、ref 0、notes 均 `[]`；trait↔feature orphan 0/0；skills 同名重複 0；levels rows 必填齊、text 非空；level 與 price 字母級一致 0 不符。

## 已修（1 條）

1. **jiyi_天魔功（心法）**：skill 名「魔龍皇拳・掌握」不是原文子串；原文 block 155 為「掌握： B+3200」。最小修正改為 name「掌握」（branch 仍為「魔龍皇拳」），改後重跑 check/render，逐行保真 0 失敗、regex 0。註：writer 的子串檢查跳過所有 `name` 鍵，故報告「0 失敗」未涵蓋此點。

## 抽看要點（高風險 8 檔，無其他確認錯誤）

- **天位力量**：2 levels（B 小天位、A 強天位）；每級「前提：」與全文完整保留在該級 text，top-level prerequisite=null；價格 B+5000+10xp、A+10000+20xp 對原文。
- **天魔功（心法）**：5 levels（D–S）＋1 prose「墮落值」＋9 skills。skills：天魔蝕界、天魔蝕肉、天魔蝕魂、天魔極樂、魔龍皇拳、掌握、轟雷赤帝衝、天魔大滅絕、魔龍幻化；三絕式各 A+8000，block 178「每一式都要 A+8000」資訊以 price 保留；各 skill effect 邊界正確，未吃下一技能標題；原文「?」照留。
- **皇璽劍印**：4 levels（D–A）；D 級「需求：天魔功?心法（ D 級）」入 top-level prerequisite，要求文字未丟；各級效果全文入 text，分隔線／「效果：」標籤略過。
- **紫微玄鑑（心法）**：5 levels（D–S）；需求（智力５＋內力／魔力池）入 top-level prerequisite；各級全文入 text（含 S 級 block 58 長文），無漏段。
- **將技**：原文僅 2 blocks（block 2 為全頁）；程式拆段得 7 skills（一擊、氣旋、拖刀、連刺、大喝、挑斬、亂舞），summary 1 段＋prerequisite 1 段；各 skill 的「特殊：」「可選規則：」均留在 effect，未串招。
- **龍王槍術『怪奇談』**：3 skills（月兔、霧雨、即望）；月兔 action/cost/note（類別：特殊）正確，block 11 後的 stray 已入月兔 effect；霧雨、即望的進化技（星塵狂歡、殺人木偶、狂與 5X）保留於各自 effect，未丟 XP 文字。
- **焚城槍法**：5 levels（自訂 基礎、D 入門、C 強化、B 掌握、A 精通）＋6 應用技 skills＋1 prose；分級價格與進化說明完整；分隔線略過不影響正文；技能名保留原文（含「（應用技）」）。
- **盤蛇七衝陣**：8 skills；「前提」「先決」「連續技」「奧義・七探七變七幻截」全文均在；skill 名保留原文空格（「三 鬼」）與括號玩笑名；無誤吃下一技能標題。

## 遺留疑義（均未改）

1. **標題括號分類依名單裁切**：天魔功（心法?魔道武學）、紫微玄鑑（心法?星賢者武學）、九曜極速（身法 + 護身勁?星賢者武學）、焚城槍法（招式・槍法）、斧技・魚龍大活殺、龍王槍術第一章… 等 title 尾綴/分類詞未入 JSON（top-level name 依名單）；屬結構性標題例外，特此列明。
2. **level text 保留「前提：」標籤**：天位力量、天魔功各級 text 以「前提：…」開頭，top-level prerequisite=null；資訊完整，僅表示位置不同（levels row 無獨立 prerequisite 欄）。
3. **需求欄入 prerequisite**：皇璽劍印、紫微玄鑑原文欄名為「需求：」而非「前提：」，已入 top-level prerequisite；魚龍大活殺「強化前提：」同。
4. **inline 消耗未入 meta**：清河戈術「血舞狂風」原文 block 31「…消耗 5」在 effect 內、cost=null；資訊未失。
5. **branch 正規化**：天魔功 skill branch「天魔功招式」「魔龍皇拳」「魔龍皇拳・三絕式」「天魔勁進階」由原文「?招式」「?三絕式」等標題正規化；branch 屬結構分類，未改任何規則正文。
6. **oncePrice 取基礎價**：槍法掌握 600、盤蛇 D+500、花飛舞 D+1000、龍王 C ＋ 4000、示現流 D + 500、雲耀 CC+3000 等為基礎購入價，後續招/進化另購；沿用既有資料慣例，未改。
7. **原文異樣照留**：`?`（天魔功、皇璽劍印、九曜等）、全形數字、重複標點（六合槍「金剛不壞：：」原文）、花飛舞「小 蒼蘭」空格、將技 `\r\n` 段內合併，均按原文保留，未校改。
8. **md-v2 差異**：花飛舞 block 26 原文「小 蒼蘭」、將技單 block 結構，已以原文為準（與 writer 報告一致）。
