# UHTrpg V3.xx 資源抽取器規格草案

**狀態：** 研究草案，根據 2026-10-27 的三頁手工試驗；不等於批准實作、批次抽取或發布。  
**涵蓋來源：** `qwe17283991/UHTrpg326` commit `00184f92aa9157541169da607c647474287fb61a`。  
**核心原則：** 所有抽取值都可回到來源；原文不被正規化取代；不認得的內容仍被保存並列警告。

## 1. 流程邊界

1. **來源識別**：記錄 repository URL、固定 commit、相對路徑、來源 URL、取得時間、byte length、SHA-256、HTML charset/doctype。禁止把 branch 名當不可變來源版本。
2. **原始輸入保存**：依授權政策保留原始 HTML bytes；若暫無保存權限，暫停建立本地 fixtures，只做外部頁面的人工觀察。不得清洗、覆寫來源。
3. **HTML 讀取**：容錯 HTML parser 載入原始 HTML，同時保存 byte source。不要用 regex 對整份標籤巢狀結構直接抽取。保留 DOM 順序、標籤文字與可定位節點。
4. **文件分段**：先轉成有序 blocks，而不是直接丟進統一欄位。候選 blocks 可含標題、段落、列表、表格、圖片、分隔標記、連結、未知元素及註解標記。
5. **條目切分**：由類別 adapter 使用標題/分隔線/固定欄位序列共同提出 entry 邊界。分隔線只是一種線索；分隔長度、空行或單一註解不得作唯一判斷。邊界信心不足就保留為 `candidate_boundary` 並警告。
6. **結構抽取**：先識別穩定欄名，再由類別 adapter 解析階段、載具規格、能力/效果等。所有欄位以「出現序列」表示，避免重複欄值被覆蓋。
7. **正規化**：只建立可回源的 derived value。原始文字、標點、字形、空白、HTML 編碼文本都保留；不得把推導值寫回 raw。
8. **驗證與報告**：輸出逐段 conservation 檢查、欄位證據、未知內容及異常；錯誤不得被轉成空字串或猜測值。

## 2. 建議資料模型

以下是概念 schema；不是已採用的 JSON Schema 或固定實作形式。

```json
{
  "schema_version": "v3xx-draft-0.1",
  "source": {
    "repository": "https://github.com/qwe17283991/UHTrpg326",
    "commit": "<immutable commit sha>",
    "path": "<repository-relative path>",
    "url": "<source page URL>",
    "retrieved_at": "<ISO-8601>",
    "sha256": "<raw bytes hash>",
    "encoding": "<detected or declared encoding>"
  },
  "document": {
    "title_raw": "<source title>",
    "blocks": [
      {"id": "b0001", "kind": "paragraph", "text_raw": "...", "dom_locator": "body > p:nth-of-type(1)", "hash": "..."}
    ],
    "entries": [
      {
        "name_raw": "...",
        "category": {"value": null, "status": "unknown", "evidence": []},
        "sections": [],
        "fields": [
          {"label_raw": "價格", "label_key": "price", "value_raw": "B+2000", "value_normalized": null, "evidence": ["b0004"], "status": "observed"}
        ],
        "relationships": [],
        "unknown_blocks": [],
        "warnings": []
      }
    ]
  }
}
```

### 模型約束

- `raw` 是不可變輸入證據；`normalized` 是可重建衍生值。
- 每一個欄位 occurrence、條目名稱、階段標記、能力/效果段都要有 block evidence。DOM locator 優先用穩定定位方式或節點序號 + block hash；CSS selector 僅作輔助，因 DOM 可能變動。
- `fields[]` 順序依來源；允許相同 label 多次出現、同一段多欄、多個無標籤 effect。
- `category`、欄位語義、階級語義可能 unknown；不得從檔名猜成確定事實。
- `relationships[]` 表示原文明示的前置、選擇、包含、強化、安裝、引用等關係，必須附證據和方向；推測關係用 `status: candidate`。
- `unknown_blocks[]` 儲存原始段落與未解析原因。不能只在警告中放一個摘要而丟掉文字。

## 3. 共用核心與 adapter 分層

### 共用核心（不帶 V3 類別語義）

- 原始 bytes/來源 hash/版本記錄。
- HTML decode 和有序 DOM block 收集。
- 可見文字抽取、保留來源節點順序；HTML entity decode 可作 secondary view，不替換原始 fragment。
- 通用欄位候選辨識：`標籤：值`，允許節點內拆分、全形/半形冒號差異和同段多欄；欄名字典由版本 adapter 提供。
- ordered occurrence、段落、清單、表格和未知 block 資料模型。
- 欄位證據、警告、錯誤、內容保全差異報告。
- 穩定序列化與重複執行 hash。

### V3.xx 分類 adapter（需真實樣本擴充）

| Adapter 候選 | 現有證據 | 第一版可抽取候選 | 需人工/unknown |
|---|---|---|---|
| `bloodline_or_essence` | `資訊統合思念體.htm` | 階段標題、段落欄位 occurrence、能力區塊 | 階段語義、複雜前置/分支、跨段引用 |
| `assist_item` | `D級輔助物品.htm` | 題名候選、通用欄位、效果標題/段落 | 多筆邊界信心不足、效果正文語義分類 |
| `vehicle` | `輕型載具.htm` | 通用欄、載具欄位 occurrence、命名特性 | 同段多欄切分、內嵌武器/強化元件關係 |
| `ability_or_skill` | 血統樣本含技能/能力欄名 | 能力欄位 occurrence、重複效果 | 是否與獨立技能頁相同 schema，尚待確認 |

Adapter 按實際內容特徵配置；不得只靠檔名判定，除非清單只用於生成候選並明確保留「推斷」狀態。共用核心不得加入單頁名稱、資源名稱或目錄名稱專用分支。

## 4. 原文、正規化及特例處理

- 文字最少保留三種視圖：`raw_html_fragment`（若授權可保存）、`text_raw`（按 DOM 順序拼接的原始可見字元序列）、`text_normalized`（僅明示規則的空白/HTML entity 衍生 view）。
- 不統一繁簡字、同義標籤、標點、數字表示、資源名稱或單位。
- 數值拆解需獨立 `parsed` 欄位，如數字、符號、單位、解析狀態；價格格式 `B+2000` 等先保留原文，直到規則和多案例測試證明可安全解析。
- 同段多值（例如載具體積與結構值）先留為一個 raw block，再抽出多個具 evidence 的 field occurrence；抽取器不得因 delimiter 不熟悉而丟失剩餘文本。
- 特殊頁記錄 source block、一般規則失敗原因、候選處理規則、可能影響範圍及核准狀態。未核准時放入分類 adapter 候選或 unknown，不加靜默 override。
- 圖片、表格、連結、內嵌註解、空白/分隔線都要成為可盤點 block；圖片需記 URL/alt/尺寸，若有 OCR 必須分離且標為推導內容。

### 4.1 人工確認的 V3.26 輔助物品處理規則

以下是 2026-10-28 對第 3 輪三筆樣本的人工裁決；它們是已確認的抽取規格，不是單次輸出註記。規則只適用於明確列出的內容及同類標籤，不得推廣成未經確認的全站語義。

1. **提示／備註類標籤**：`注意`、`備註`、`特殊` 等同類提示標籤，抽取時另列為該物品的「特性」並保留原始標籤與全文；建立索引時忽略這類特性。若某個新標籤是否屬於此類不明，保留原標籤並標示待確認，不自行分類。此規則不表示所有具名效果標籤都要從索引排除。
2. **跨段延續但不拆特性**：A99 呼吸面罩 block 10 的 `供氧` 特性延續至 block 11。兩個 block 合併表達為同一個完整特性內容；保留各 block 原文、順序及定位，段落／備註仍屬於此特性，不拆成另一個欄位或購買條目。
3. **遙控段落**：蜂窩式自動守衛崗哨 blocks 245–250 都屬於 block 244 `遙控` 特性之下。將 blocks 244–250 作為同一特性的完整內容，不拆成多個特性或欄位；每個來源 block 仍分別保留以供追溯。
4. **A99 複合值**：block 10 的 `供氧` 原始值直接保留，不拆解其中的時間、價格、體積、重量或動作敘述。連同 block 11 延續內容，保留完整敘述與段落界線。
5. **守衛崗哨 block 252**：原始標籤 `炮臺屬性` 與整段複合原文均須保留；人工確認的上層分類標註為「特性」，且該標註明確表示整段原始值保持為一筆、不再拆分數值或動作子欄位。不可只把欄位名稱改成「特性」後丟失此不拆分規則。

上述裁決來源為 Work Review batch `round3-samples-1-9-20` 的五筆已答問題；對應 item/question/review ID 與原始審閱意見保存在 `round3-field-trials.json` 的 `human_review_decisions`。

## 5. 錯誤與警告

建議嚴重級別：

- `error`: 無法讀取輸入、來源版本缺少、entry 內容消失、block conservation 失敗、schema 結構不合法。
- `warning`: 邊界候選、未知欄名/區塊、疑似跨段引用、數值無法解析、多欄同段未完全切分、疑似重複條目。
- `info`: normalization 或 adapter 分類推測、source-level malformed HTML 被 parser 修復。

每筆記錄至少包含 code、source locator、原文短摘要/hash、處置狀態、影響的 entry/field、期待人工決定事項。原文 source defect 與 parser defect 分開記錄。

## 6. 驗收與核對表

一筆 sample/批次不能只因成功輸出 JSON 即通過。每個樣本需有一列逐項記錄：

1. 固定 source commit、path、bytes hash。
2. 條目數、題名與順序逐一對照。
3. 所有來源 blocks 都對應一個 output field/body/unknown；同一 block 不重複消耗，除非欄位 mapping 有明確理由。
4. 標籤/階段/前置/價格/效果/限制/數值/單位逐項比對。
5. 表格、清單、圖片、特殊標記和關係逐項盤點。
6. 所有 unknown 和警告有人工 disposition；未處理不計 pass。
7. 來源定位可由輸出回到同一原始 block。
8. 至少兩次相同輸入/設定得到相同 canonical output hash。
9. 原文 Unicode codepoint/文字順序保全，不以「語意差不多」作通過條件。
10. 例外明確標記通過、需修改或人工保留；不得把未核對項算進分母以美化通過率。

### 建議停止條件

遇到授權不明而需保存/分發原文、無法確認來源 commit、條目邊界不明、未解析內容未保留、出現未審核的 parser 誤判、資料模型需要跨版本等價推斷時，停止擴大該類別，先修訂規格或取得權利人/使用者決定。

## 7. 2.34 的重用邊界

- 可重用：來源快照/hash、DOM 收集、block ledger、證據定位、unknown/unparsed、內容 conservation、錯誤報告與抽樣驗收方法。
- 不共享語義：路徑與 index 發現、分類名稱、欄位詞典、分級/價格/效果/前置語義、adapter、角色卡映射。
- 2.34 本機規格目前以 `Resource/**/index.html` 為唯一正確性來源；V3.xx 已見根目錄 `.htm` 聚合頁。需各自使用獨立 source adapter，不得用一套規則跨版解析。
- 不按名稱建立自動資源對應，不將同名、相似欄位或相同標籤視為語義等價。

## 8. 實作前仍需回答

- 作者是否允許儲存/處理完整 HTML、生成衍生資料和是否允許 fork？
- 根目錄 `.htm` 全量清單如何與首頁/左導覽/搜尋索引對應？`___left_data.js` 如何生成？
- 類別 schema 來源是規則書正文、作者資料字典，還是只能以頁面用法歸納？
- 多筆頁面中的條目邊界是否存在一致 DOM 模板？有哪些無分隔案例？
- 跨頁引用、連結與內嵌元件怎麼表示？
- 角色卡 consumer 所需欄位和生成器中現有判斷是否有既有資料字典？
