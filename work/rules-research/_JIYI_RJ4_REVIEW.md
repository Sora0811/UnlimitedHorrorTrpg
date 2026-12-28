# 技藝 J4 獨立覆核報告（RJ4，16 檔）

- 日期：2026-12-28。範圍：`data/jiyi/<id>.json` J4 名單 16 檔、對應 `reader/samples/*.html`、本報告。
- 原文：逐檔 `sys.path.insert(0,'build'); import rule_digest as R; R.parse_blocks('資源/技藝/'+rel)`＋`R.parse_strays`。writer 的 `_JIYI_J4_report.md` 只作對照，未沿用其 self-check。
- 方法：自寫 `_RJ4_review.py`（收尾已刪）全量核對所有玩家文字欄段的原文子串、block/stray 覆蓋、section/levels/features/skills 結構、trait↔feature orphan（雙向）、同名重複、玩家 regex、`ref`、`notes`；另人工抽看六翼刀法、劍道十三章、太玄鑲華劍譜、兇星計都、末日劍法、氣魔劍、泰坦八法、一字電劍，以及唐門、古之六劍的摘要取捨。

## 一、總結

- **RESULT: ok — 16/16 PASS（修後）**。確認錯誤 **3 檔／3 處**，均已最小修正；無未修的實質漏段或規則文字錯誤。
- **保真：16/16 PASS**。玩家文字切段 **840 段**：831 段為原文精確子串；8 段僅原文段內換行/空白折為單空格（已披露，非改字）；1 段為名單指定名稱（唐門，非規則正文）。規則文字非原文 **0**。
- **覆蓋：16/16 PASS**。原文 **615 blocks＋3 strays** 全有去處；3/3 strays 已收入玩家文字；實質漏段 **0**。殘餘覆蓋旗標均為欄位標籤（如「分類：」「前提：」）、標題或「名稱＋價格」被拆入結構欄的複合標題行，非內容漏失。
- **結構：16/16 PASS**。官方 check `files 16 bad 0`；levels 4、features 0、skills 99、attachments 1、prose 12；levels rows 必填齊；trait↔feature orphan **0**／**0**；同名重複 **0**；features 0；skills text/effect 無誤吃下一技能標題或重複 meta 欄。
- **衛生：16/16 PASS**。玩家 regex **0**、`ref` **0**、`notes=[]` **16/16**；無 `§`／`pN`／`待裁定`／內部字樣。
- 官方重跑：`python build/check_resource_json.py <16 files>` → **files 16 bad 0**；`python build/render_resource.py <16 files>` → **rendered 16**（samples 已更新）。

## 二、每檔統計

| id（省略 `jiyi_`） | blocks/strays | levels | features | skills | attachments | prose | 四項結果 |
|---|---|---:|---:|---:|---:|---:|---|
| 一字電劍 | 15/0 | 0 | 0 | 1 | 0 | 0 | 全 PASS |
| 三劍三刀 | 59/0 | 0 | 0 | 6 | 0 | 0 | 全 PASS |
| 仙劍術 | 30/0 | 0 | 0 | 4 | 0 | 1 | 全 PASS |
| 兇星計都 | 56/0 | 0 | 0 | 16 | 0 | 2 | 全 PASS |
| 六翼刀法 | 14/0 | 4 | 0 | 0 | 0 | 0 | 全 PASS |
| 劍道十三章 | 59/2 | 0 | 0 | 11 | 0 | 1 | 全 PASS |
| 古之六劍 | 48/0 | 0 | 0 | 11 | 0 | 0 | 全 PASS |
| 唐門絕技-金蛇捕影 | 28/0 | 0 | 0 | 7 | 1 | 0 | 全 PASS |
| 墨子劍法 | 27/0 | 0 | 0 | 5 | 0 | 0 | 全 PASS |
| 太刀七雷斬 | 35/0 | 0 | 0 | 7 | 0 | 1 | 全 PASS |
| 太玄鑲華劍譜 | 54/0 | 0 | 0 | 7 | 0 | 5 | 全 PASS |
| 心煉劍印術 | 49/1 | 0 | 0 | 9 | 0 | 0 | 全 PASS |
| 末日劍法 | 6/0 | 0 | 0 | 0 | 0 | 1 | 全 PASS |
| 氣魔劍 | 8/0 | 0 | 0 | 6 | 0 | 0 | 全 PASS |
| 泰坦八法 | 125/0 | 0 | 0 | 8 | 0 | 1 | 全 PASS |
| 無名劍法 | 2/0 | 0 | 0 | 1 | 0 | 0 | 全 PASS |
| **合計** | **615/3** | **4** | **0** | **99** | **1** | **12** | **16/16 PASS** |

（四項＝保真／覆蓋／結構／衛生；各項 PASS 數均 16/16，FAIL 0。）

## 三、已修確認錯誤（3 檔／3 處）

1. **一字電劍｜skill.level 漏填**：原文 p6「價格： D+500」，D 級價格明確；同批各項 D 價技能（三劍三刀、仙劍術、太玄等）均填 `level:"D"`，原 JSON 此技為 `null`。最小修正：skill.level `null→"D"`。其他欄位未動。
2. **古之六劍｜summary 保留欄位前綴**：原文 p3 為「分類：技藝」＋換行＋正文，屬欄位標籤而非描述正文；原 JSON summary 以「分類：技藝 悲傷大陸…」開頭。最小修正：刪去 summary 開頭的「分類：技藝 」。正文未改。
3. **唐門絕技-金蛇捕影｜summary 保留欄位前綴**：原文 p3 同樣為「分類：技藝」＋換行＋正文；原 JSON summary 以「分類：技藝 唐門武學…」開頭。最小修正：刪去 summary 開頭的「分類：技藝 」。正文未改。

修後重跑：check 16/16 PASS、render 16/16、orphan 0、regex 0、`ref` 0、`notes=[]` 16/16；substring 規則文字 bad 0。

## 四、高風險檔人工核對

- **六翼刀法**：原文 4 級「D／C／B／A 級：（價格）」與各自兩段效果，JSON 為 4 個 levels rows，level、label、price、text 對應正確；無動作／消耗欄、無 traits，走 levels 合理。未誤把「## 技藝」類 wrapper 當等級。
- **劍道十三章**：原文 p19／p27／p36 確為「CD+3000／BC+3500／AB+5500」（HTML 與 md-v2 均有），JSON 原樣保留 price，level 依章次取 C／B／A；未擅自改價。2 個 strays（p54+1、p58+1）分別併入最後一招的正確位置。
- **太玄鑲華劍譜**：p4「特性：武器嫺熟（劍）」保留為 prose「特性」；因原文無級別、rank 或詳述段，不造 feature，保留文字完整。p5「技能：開啓…技能樹」同為 prose。p3「要求」→prerequisite；7 招 D+600、全頁 CC+3000、各欄位正確。
- **兇星計都**：p1「兇星劍 計都： C+3000」→oncePrice `C+3000`；16 招依 p14–p18 價目表分 D6／C3／B5／A1／S1，price 與 level 正確；進化說明、前提入合適位置。
- **末日劍法**：無具名招式；p4–p6 三條「使用：」合為 prose「使用」，未誤造 skill；全頁價 `Ｄ＋１０００` 原樣保留。
- **氣魔劍**：6 形態名稱、D/C/C/B/A/S price、形態效果全覆蓋；原文「需求…」為無冒號的行內文字，維持在 skill.text，未強拆 prerequisite（見疑點）。
- **泰坦八法**：8 個招式標題與 `Ｄ＋２０００` 全部對應，oncePrice `Ｂ＋２０００`；125 blocks 全覆蓋；各招 D/C/B XP 進階全文保留於 effect，未漏段。
- **一字電劍**：p6 價格、p7 前提、p8–10 skill.text、p11–15 effect 全對應；唯一修正為補 level=D（見上）；summary 無「介紹：」前綴殘留。
- **三劍三刀／仙劍術／古之六劍／唐門／墨子／太刀七雷斬／心煉劍印術／無名劍法**：全量腳本核對無確認錯誤；唐門 attachment「金蛇刺」規格、七招；墨子 oncePrice；太刀全形價；心煉總綱＋7 印；無名單招均與原文一致。

## 五、遺留疑點／灰色取捨（未改）

1. **劍道十三章價格字母**：`CD+3000`、`BC+3500`、`AB+5500` 疑為原稿多打一字母；但 HTML 與 md-v2 一致，依鐵律原樣保留，僅 level 依章次取 C／B／A。
2. **太玄「武器嫺熟（劍）」表示法**：保留為 prose 而非 feature；原文只有並列名稱，無詳述、無級別/rank。若體例要求所有「特性：」均入 features，需另定 level/rank 表示；本輪列疑義不改。
3. **氣魔劍／唐門的行內要求**：氣魔劍各形態「需求…」、唐門摘要「特殊地，要求白刃 4…」為行內文字，非獨立「前提：」欄；目前留在 text／summary，top-level prerequisite 為 null。與嚴格「前提欄」體例不同，列疑義不改。
4. **古之六劍主招數**：原文只列「六劍之一」至「六劍之五：落葉」五主招，未見第六主招；JSON 依原文列 5 主招＋6 個 XP 子招（共 11 skills），未補造。
5. **唐門名稱**：來源頁題為「唐門絕技其一 . 金蛇捕影」，JSON name 依 J4 名單為「唐門絕技-金蛇捕影」；屬名單結構名，非規則正文，保真統計已單列。

## 六、執行紀錄

- 修改 JSON（3 檔）：`data/jiyi/jiyi_一字電劍.json`、`data/jiyi/jiyi_古之六劍.json`、`data/jiyi/jiyi_唐門絕技-金蛇捕影.json`。其餘 13 檔未動。
- 重跑：`build/check_resource_json.py` 16 檔 → files 16 bad 0；`build/render_resource.py` 16 檔 → rendered 16（16 個 J4 samples 更新）。
- 自寫腳本與輸出（`_RJ4_review.py`、`_RJ4_review.out.txt`）收尾已刪除；未改其他批次、scripts、索引或站點檔。
