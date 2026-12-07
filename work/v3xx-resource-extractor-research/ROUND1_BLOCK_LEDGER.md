# 第 1 輪：D 級輔助物品頁有序區塊帳本

狀態：**區塊帳本已建立；尚未做條目／欄位解析、守恆驗收或重跑判定。**

## 權限與來源決定

使用者已確認可直接使用朋友 repository 的資料，且衍生資料可在本研究中使用；本機兩個同名候選頁不是本輪來源。唯一樣本固定為朋友 repository 根目錄 `D級輔助物品.htm`，來源 commit `00184f92aa9157541169da607c647474287fb61a`。因本輪只需一個原始頁，未建立 fork；來源以固定 commit 唯讀下載到隔離研究目錄。

## 交付內容

- `block-ledger.json`：依來源順序保存正文區塊、可見文字、區塊標籤/屬性、來源行與欄位置、區塊狀態，以及候選分隔線。
- `round1_block_ledger.py`：標準函式庫原型產生器，記錄 parser/config 版本與來源 hash；本輪只執行一次，重跑穩定性留待第 3 輪。
- `source/D級輔助物品.htm`：使用者已授權的單頁原始 fixture，供後續重現定位與輸出。未複製到朋友 repository，也未修改來源。

## 輸入識別

- URL: https://github.com/qwe17283991/UHTrpg326/blob/00184f92aa9157541169da607c647474287fb61a/D%E7%B4%9A%E8%BC%94%E5%8A%A9%E7%89%A9%E5%93%81.htm
- bytes: 157,015
- encoding: UTF-8（strict decode 成功）
- SHA-256: `bf4fd8e5bcce709a56cf140eff3b88707403fabce39d1319051afbc001025842`
- ledger version: `ordered-block-ledger-0.1`
- parser version: `0.1.0`

## 區塊盤點

| 記錄類型 | 數量 | 處置 |
|---|---:|---|
| `<p>` 正文區塊 | 266 | 全數按來源順序記錄 |
| 非空正文段落 | 265 | text nodes 依 DOM 順序串接；entity 原寫法留在 `text_raw` |
| 空白 `<p>` 區塊 | 1 | 保留，標記 `empty_content_block` |
| 等號分隔候選 | 22 | 只標記為 `separator_candidate`，尚不切分條目 |
| HTML 註解標記 | 11 | 6 個獨立 ledger marker；5 個位於其父區塊 `markers[]` |
| 表格／圖片等其他正文區塊 | 0 | 本頁本輪正文掃描未見其他記錄標籤 |

區塊位置行號順序檢查為非遞減；輸出中的 `<p>` 記錄數與 parser 觀察到的正文 `<p>` 起始標籤數相同（266）。這是區塊記錄覆蓋檢查，不等同語義守恆驗收，也未獨立驗證 HTML parser 對所有畸形標籤的復原行為。

## 邊界線索

22 個等號段落被保留為候選邊界；沒有用長度門檻直接判定 entry split。一般正文段落仍是 `unclassified`；本輪沒有把裸文字段推定成資源標題、效果或欄位。註解是非可見 marker，保留位置與原文，沒有併入可見文字。

## 限制與下一輪停點

這個帳本可回查固定來源的行/欄與 block index，且原始 fixture 可核對 entity、inline tags 及實際 HTML。然而 parser 目前只做 block collection：不建立資源 entry、不識別標題/效果、不解析欄位，也不處理同段多欄；因此**不宣稱條目邊界可靠、正文無遺漏或已通過抽取驗收**。第 1 輪交付到此為止；依 brief，下一輪才進行最小解析與逐項守恆核對。
