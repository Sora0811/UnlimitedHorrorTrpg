# 下一批進度：魔導書全數 20 本 ＋ 修真／瞳術 pilot（2026-12-27）

## 完成範圍

| 類別 | 已轉 JSON | 內容 |
|---|---:|---|
| 魔導書 | **20／20**（21 REG − 舊 `荷布的魔法作戰筆記_B` 不比對/不轉） | pilot 3（十三夜書、死靈之書、劍魔魔導書）＋ G1 4（夜天之書、天之滅龍魔導書、奧術神座、封印之書）＋ G2 4（影靈衣魔導書、恩至尊魔法師手札、抱朴子、槍火之章）＋ G3 4（火之滅龍魔導書、生化實驗室流漿手冊、第七之書、至衡之書）＋ G4 5（荷布的魔法作戰筆記、蓋魯摩尼克聖典、鐵之魔龍魔導書、阿爾特水晶-ALTOCRYSTARIUM、魔導王手札） |
| 修真 | **2／17**（pilot） | 體修（九層＋屬性層）、五行仙靈元法（D–S 五級） |
| 瞳術 | **2／30**（pilot） | 寫輪眼、直死魔眼 |

全站現況：**220 JSON 檔**（title 170／child 26／grimoire 20／xiuzhen 2／doujutsu 2）→ check **220 PASS**；samples **194**（170＋20＋2＋2）；item 索引 **4,470 卡**（特性 1,357／技能 2,681／附屬 406／子資源 26）。

## 工具

- `build/convert_grimoire_reg.py`（已建，pilot 時完成）
- `build/convert_xiuzhen_reg.py`：修真 REG→JSON；支援「第N層」等級軸（level key=第N層、label=層名（D））、attributes（屬性欄）、描述段號 refs、§5 技能。
- `build/convert_doujutsu_reg.py`：瞳術 REG→JSON；D–S 等級軸、描述段號 refs、§5 技能、屬性欄（多為空）。
- 3 個轉換器的 `parse_traits()` 已改強：先以 feature 全名在特性欄內比對（最長優先、去重），剩下才切分並去（四特性）等標記 → 修真第九層「終極聖體（三特性）極境（雙特性）至尊煉體（雙負特性）」可正確切三項；清新 draft 用（已生成的 pilot 由 agent 修好）。
- `build_item_index.py`／`build/make_samples_index.py`：已掃 title/child/grimoire/xiuzhen/doujutsu。

## QA 結果（新類別）

- 玩家文字 regex（§／pN／待裁定／原文無此欄…）：**0 真命中**；2 個 regex 誤中：劍魔「OR10 分鐘」的 `R10`、荷布 summary 自然語「節錄出來」（非內部標記）。
- trait↔feature orphan：**0**（24 檔全部同名同級對上）。
- 7 條 skills text+effect 都空：全在影靈衣魔導書（7 件影靈衣的武器能力），note 有「加成／擁有技能／額外裝備」規則文字；屬設計（武器能力留附屬）。
- 各批報告／精修紀錄：`_PILOT_grimoire_*_report.md`、`_GRIMOIRE_G1..G4_report.md`、`_PILOT_xiuzhen_report.md`、`_PILOT_doujutsu_report.md`；pilot 紀錄 `GRIMOIRE-PILOT-2026-12-27.md`。

## 重要取捨（各報告詳）

- **魔導書**：
  - 多本原書無書本等級價（只有特性分級）→ levels title「特性分級（原書無書本等級價）」不造價（如 死靈之書、影靈衣、恩至尊、槍火、奧術神座? 等）。
  - trait↔feature 對不上者改名同步：書魔使（本體：AL.AZIF）、書魔使（人型：夜天之書管制人格）、書魔使（本體：無名天書）、書魔使（本體：超越者哈比）、火之滅龍、魔導王等；第七之書把書魔使＋鬼械神「伊甸」合成 S 級「鬼械神（本體：書魔使）」。
  - 與 feature 完全同名同文的附件去重：十三夜書、生機（鬼械神）、影靈衣（書魔使、鬼械神）等。
  - 法術 effect 只留法術效果、武器/召喚物規格留在附屬（note 指向附屬）：巴爾塞偃月刀、拜亞基、黑暗旌旗、鐵龍武器法術、魔導王召喚法術等。
- **修真**：第九層补 終極聖體／極境／至尊煉體；第一層 feature/trait 同名「至尊練體」（原文練/煉異字照原文）；五行 levels title「元法等級」；五行重購 XP 入 prose；巨石翻滾 ref 修正 p191–p200（REG §5 誤 p201，建議回修 REG）；五神獸附件 REG ref 尾巴多含下一選項標題句（text 已切）。
- **瞳術**：寫輪眼 C/B/A traits 修正為「提升-洞察眼」（原誤 洞察眼）、直死 C traits 修正「點線魔眼」；features 去「名稱：」前綴並補回 converter 丟失的首段（寫輪眼 C/B/A/S、直死 B/A/S）；special 用原文「特殊：」句（不用 REG 的 +2 核算摘要）；寫輪眼 15 技能全文核對、直死無技能。
- 直死 `name` 用目錄名「直死魔眼」（原文 p1「直死之魔眼」）；ref 欄 pN 仍保留（renderer `.ref` 會顯示頁碼小字，與稱號頁一致）。

## 下一步

1. **修真其餘 15 份**（`build/convert_xiuzhen_reg.py` → 分批 agent 精修：自訂軸如 拳修 D×3/C×2/B/A/S/SSS、大鵬十層、勾陳九層偶層 DD/CC/BB/AA、一念斬三生一次性、上清八層缺 S…）
2. **瞳術其餘 28 份**（27 新＋舊 3：十字眼、火眼金睛、鐳射眼）
3. 全庫 validate/render/index/線上驗證
4. 然後 改造 176（無 REG）
