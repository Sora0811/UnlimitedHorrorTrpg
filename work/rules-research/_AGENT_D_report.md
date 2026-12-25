# Agent D 報告：分支／選項型稱號三檔（黑印騎士、狩魔獵人、聖鬥士）

- 產出（各一檔，皆新建）：
  - `data/title/title_黑印騎士.json` → `reader/samples/title_黑印騎士.html`
  - `data/title/title_狩魔獵人.json` → `reader/samples/title_狩魔獵人.html`
  - `data/title/title_聖鬥士.json` → `reader/samples/title_聖鬥士.html`
- 建置腳本（可重跑，不改其他檔）：`work/rules-research/_agent_d_build.py`
- 原文：`md-v2/資源/稱號/黑暗類/黑印騎士.md`、`md-v2/資源/稱號/施法類/狩魔獵人.md`、`md-v2/資源/稱號/光明類/聖鬥士.md`
- 未跑 `build_item_index.py` / `make_samples_index.py` / `make_reader_site.py`；未改動其他 JSON。

## 驗證

```
python build/check_resource_json.py data/title/title_黑印騎士.json data/title/title_狩魔獵人.json data/title/title_聖鬥士.json
PASS title_黑印騎士  levels=3 features=6 skills=12 attachments=7 matrix=1 prose=6 children=0 options=0
PASS title_狩魔獵人  levels=5 features=6 skills=37 attachments=0 matrix=1 prose=1 children=0 options=6
PASS title_聖鬥士    levels=5 features=15 skills=29 attachments=8 matrix=1 prose=3 children=0 options=0
files 3 bad 0
```

三檔皆用 `python build/render_resource.py <json>` 產出 HTML，皆成功（HTML 無 `None` 字樣）。
另以腳本比對原文：非標題行全數出現在 JSON（僅「價格：」「前提：」「描述：」等欄位標籤被拆進對應欄位、分組價「每個 C+1000」改為逐項 price、原文「稱號：Schwartz Ritter」改放 notes）；`levels[].traits` 與 `features` 的 (level, name) 集合完全一致。

## 各檔摘要

### 黑印騎士（3 levels / 6 features / 12 skills / 7 attachments / 1 matrix / 6 prose）

- 頂層：essence / prerequisite / oncePrice 皆 null（REG §1）。`notes` 記「原文稱號名：Schwartz Ritter（黑印騎士）」（原文 p1「稱號：Schwartz Ritter （黑印騎士）」，空白正規化）。summary = 原文 p2–p3 兩段。
- 主體等級：D+1000／C+2000／B+4000；D 為「墮界聖印（正負特性）＋死之風」、C 為「魔魂召喚＋戰術優勢」、B 為「魔兵集團＋軍團戰陣」；pool/trees 為 null/[]（原文無能量池欄、無技能樹欄；D–B 以外不補級）。
- 分支呈現：
  - `skills[].branch`：協力技（6）／附體技（6），level＝一級／二級／三級，price 依原文 D+1000、DD+2000、C+3000；通則各放一段 prose。
  - `matrix`「神翎強化（軍力／攻擊／防禦）」：軍力 D／C／B 三列（含「你獲得褻瀆或者瑕疵」「你獲得傲慢或者憎惡」照原文）、攻擊／防禦無限級各一列；神翎「必須在獲得魔魂後才能逐級購買」放同節 prose。
  - 魔魂 6 種為 `attachments`（relation 生成）：罪惡／敵意／褻瀆／瑕疵／傲慢／憎恨，各自 描述・消耗・速度・攻擊・防禦・體積・生命值・特殊動作 全文（含 墮落／誓仇／毀滅・災厄／玷污／藐視・狂傲／泄憤）；魔魂通則＋通用命令（攻擊／守護／佈陣）放 prose「魔魂」。
  - 聖咎之劍 1 件為 `attachments`（relation 裝備），全文（價格 C+2000、分類、前提、描述、加持武裝、刀劍限定、救贖之道、基督教義、武器提升、無視黑暗、特殊材質、神聖祝福）。
  - 「黑印騎士技能：神翎 / 魔魂 / 戰陣」：原文標題列以 prose 保留「神翎 / 魔魂 / 戰陣」字樣；原文本篇實際條目為神翎、魔魂、協力技、附體技，**無「戰陣」條目**，不另造內容、不加內部註記（僅本報告記錄）。
- 照原文保留、未自行修正：
  - 協力技二級「DD +2000」、三級「C +3000」（DD 非標準階、C+3000 照原文；價格欄位空白正規化為 DD+2000／C+3000，與其他資源檔一致）。
  - 軍力 C 文「你獲得傲慢或者憎惡」；魔魂名稱照 p82「憎恨」、p109「憎恨――兇暴」（兩處名稱差異原文如此）。
  - 墮氣「以上三項傷害疊加」但前文只列兩項上限——照原文；墮氣「不被視作是一個能量池」故 pool=null。
  - 魔兵集團特性內含魔兵規格，無具名個體，未另立附件。
  - A／AA／S 缺級不補。

### 狩魔獵人（5 levels / 6 features / 37 skills / 0 attachments / 1 matrix / 1 prose / 6 options）

- 頂層：essence / prerequisite / oncePrice 皆 null（REG §1）；summary = 原文 p2–p13 十二行詩（逐行為段）。
- 主體等級 D+1000／C+2000／B+4000／A+8000／AA+12000；各級 `levels[].text` 收該級框架描述全文（D 為「即時備戰」專長＋魔力池、C 為閃避−2＋技能、B/A/AA 為對應段落）。D 級原文無具名特性 → traits=[]；D 級「你獲得魔力池」→ pool「魔力池」。A A 級原文分寫，level 記「AA」。S 缺級不補。
- 特性 6 筆：C 心眼·真、C 心眼·僞、C 黑暗屠殺、B 黑暗屠殺、A 黑暗屠殺、AA 黑暗屠殺（同名跨級分開）；心眼·真／僞原文僅有一句「他獲得技能『心眼·真』和『心眼·僞』。」，兩者 text 即引此句。
- 分支呈現（戰鬥風格技）：
  - `options`「戰鬥風格選擇」：6 風格（詭術師、劍聖、槍神、皇家衛士、水銀、幻影），choose 1、**allowMulti=false**（同時只能開啓一個風格技）、`rule` 引原文「風格技本身沒有任何效果……20 分鐘的短休息來更換你的風格技。」；`benefits` 依「一級／二級／三級」列原文招式名清單。note 說明：六風格皆可學習並各自升級、同時只開啓一個、20 分鐘短休可更換；此處單選＝預覽目前開啓的風格（未選＝全部預覽）。
  - `matrix`「戰鬥風格一覽」：風格／說明（含原文各風格導言與「（注：…）」）／等級與招式／價格／前提（水銀、幻影「訓練等級 A 級」，其餘「不受限制」）。
  - `skills[].branch`：通用技能 branch＝「共通」（6 項，配合選項過濾時永遠顯示）；六風格各一 skills section，branch 與 option name 完全相同（詭術師 6／劍聖 10／槍神 6／皇家衛士 3／水銀 3／幻影 3，共 31 招式）。
  - 價格：通用技能逐項依原文（武器奧義、魔力放出位於 AA 級組但原文價 A+6000，照錄）；風格招式 price 記其所屬風格等級價（一級 15XP／二級 30XP／三級 45XP；水銀、幻影 30／60／90XP），note 註明「掌握風格N級後自動掌握本級所有招式；招式無獨立價格」。
  - 各招式 ref 用 REG 的該風格等級段號範圍（REG 未給逐招段號）。
- 照原文保留、未自行修正：
  - 戰鬥風格技共通規則原文列名「武技長、神射手」，章節題為「劍聖」「槍神」：prose 照原文引「武技長／神射手」，options／matrix／skills 分支名用章節題「劍聖」「槍神」（原文兩處不一，未統一改字）。
  - 「防守反擊」段尾原文重複「二級：怒氣爆發」照錄。
  - 武器奧義、魔力放出價格 A+6000（樹／分組標題 AA 級）照錄。
  - 心智技能『心眼·真』『心眼·僞』原文無獨立技能條目／價／效果，僅列為特性。
  - 風格招式原文無動作／消耗／射程等欄位（寫在正文內），欄位留 null，未另拆。
  - 各風格說明中的「（注 …」原文為獨立小標題＋段落，寫入 matrix「說明」欄，以「（注：…）」呈現。

### 聖鬥士（5 levels / 15 features / 29 skills / 8 attachments / 1 matrix / 3 prose）

- 頂層：essence / prerequisite / oncePrice 皆 null（REG §1）；summary = 原文 p2 一段；p3 全頁規則（光明生物、信仰阿西娜）放 prose「全頁特殊規則」。
- 主體等級 D／C／B／A／S（label：小宇宙覺醒／青銅聖鬥士／白銀聖鬥士／黃金聖鬥士／神鬥士），price 依 REG（原文各級無價欄）：D+1000／C+2000／B+4000／A+8000／S+16000；D pool「小宇宙」（原文「你獲得小宇宙作爲能量池」）；AA 缺級不補。
- 特性 15 筆：D 2、C 3、B 3、A 3、S 4；小宇宙（D／C／B／A／S 五筆）、星座守護（C／B／A 三筆）同名跨級各自一筆。原文小宇宙池上限與恢復規則放 prose「小宇宙能量」。
- 分支／選項呈現（聖衣附加插件，八選一）：
  - prose「聖衣附加插件」：原文 p33–p37 互斥規則全文（「這部分的聖衣插件只能購買一個，如果你想換的話，原先的將無條件失去，不會返還任何分數。」等）。
  - `matrix`「聖衣附加插件一覽（八選一）」：插件／價格／需要／互斥（「只能購買一個（八選一）」）8 列（天龍座之盾、仙女座之鎖鏈、鳳凰座之復活、天琴座之琴、英仙座之盾、烏鴉座羽翼、天秤座之六武器、射手座之黃金箭）。
  - `attachments`「聖衣附加插件」：8 件裝備全文（含價格、需要、效果；天秤座之六武器含六種武器全文）。
  - 未使用 options：插件為裝備購買、非逐級分支，無 per-level benefits；以 prose＋matrix＋attachments 完整呈現互斥與全文。
- 技能 29 項（C 5、B 7、A 16、S 1）：以 `skills` section 分「C 級技能／B 級技能／A 級技能／S 級技能」，items.level＝C/B/A/S，branch=null；欄位：prerequisite（原文「前提：」；天馬彗星拳原文作「需要：」）、cost（原文「能耗：N 點」）、text（原文「描述：」）、effect（原文「效果：」，原文無「效果」欄者取正文）、note（原文「加成：…」；S 技能放原文「特殊：該技能無需購買…」）、ref。原文無獨立動作／射程／範圍／目標／持續欄（寫在效果內），全都 null。
- 照原文保留、未自行修正：
  - 巨蟹座――積屍氣冥界波：原文僅「由於其招數的特殊性，主神未保留其招式」，effect 照錄、其餘欄位 null；price 依 A 級分組 A+4000。
  - 天馬座――天馬彗星拳：前提原文作「A 級或以上級別聖鬥士血統，天馬流星拳」（其餘多作「聖鬥士稱號」），照原文「血統」。
  - 阿西娜的嘆息 Athena-Exclamation：原文無價、無須購買；price=null，note 放原文「特殊：該技能無需購買，在判定支線等級時，視爲 S 級技能。」。
  - 雙魚座――魔宮玫瑰：效果後原文的「魔宮玫瑰特性」（超自然毒素／劇毒玫瑰／麻痹花粉）與「特殊：你可以製造魔宮玫瑰。」併入同技能 effect。
  - 天蠍座――猩紅毒針：原文次節「治癒」段落併入同技能 effect。
  - 仙女座――絕對防禦：原文「加成」以次級標題「加值」呈現（白刃 +2DP），記 note「加成：白刃 +2DP」。
  - 技能名照原文：「獵 犬座――讀心術」（「獵」後有空格）、「天龍座 \ 天秤座――廬山百龍霸」（反斜線）。
  - 插件名／價原文：「仙女座之鎖鏈 DD 級 +1000」「鳳凰座之復活 DD 級 +1000」→ 寫「價格：DD 級 +1000」；天秤座之六武器原文「沒把武器都是 2 個」照錄；天秤座三節棍原文為行內條目（無標題），以「天秤座三節棍，視爲 3L 三節棍……」原文段落保留。
  - 分組價「每個 C+1000／B+2000／A+4000」化為逐項 price。

## 其他

- 三檔皆無新增 `data/child/` 子資源；附表都留在母檔（attachments），不用 children。
- 未把任何 §7／待裁定／原文疑誤／「原文無此欄」等內部字樣寫進 JSON；上述「照原文保留」事項只記錄在本報告。
- 驗證／渲染後再跑腳本確認：技能欄位齊備（name/level/price/branch/action/cost/range/area/target/duration/text/effect/note/ref）、無同名重複技能、HTML 無 None、`reader/samples/title_狩魔獵人.html` 的分支 data-branch 為「共通＋6 風格」且為 6 個 radio。
