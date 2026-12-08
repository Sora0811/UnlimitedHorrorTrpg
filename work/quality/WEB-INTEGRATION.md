# 網頁整合紀錄（新版資料回裝）

> 2026-12-07　位置：`D:\Codex\UHTRPG rulebook`
> 目標：讓玩家透過既有入口網站介面查詢新版（md-v2）資料，並保留原文站與閱讀指南。

## 一、既有網頁架構（整合前）

| 元件 | 內容 |
|---|---|
| 根 `index.html` | 525 bytes，`meta refresh` 直接跳轉 `Resource/index.html` |
| `Resource/index.html` | CHM 轉換站的外殼：頂欄＋目錄 iframe＋閱讀 iframe，支援 `?page=<相對路徑>#錨點` |
| `Resource/left.htm` | dtree 目錄（`d.add(id,parent,name,url)`），指向各資料夾的 `index.html` |
| `Resource/script.js` | 路徑驗證（`isValidPage`）、iframe 載入、歷史紀錄、錨點捲動、連結接管 |
| `Resource/style.css` | 版面、目錄抽屜、閱讀區樣式 |
| 搜尋 | **只有介面**：送出後顯示「搜尋功能尚未開放。」 |

判定：資料來源是 `Resource/**/index.html`（原文頁）；**新版 md-v2 從未接入**，搜尋為空殼。

## 二、整合方式

新增 `reader/`（靜態站），沿用既有外殼與 URL 規則，不改動 `Resource/`（原文保留）：

```
reader/
  index.html          沿用 Resource/index.html（DEFAULT_PAGE 改為 guide/）
  script.js           同檔＋搜尋實作
  style.css           同檔＋搜尋結果樣式
  left.htm            由 md-v2/INDEX.md 產生的 dtree 目錄（1,021 個節點，0 失效）
  search-index.json   1,019 筆（標題＋前 400 字）
  資源/<路徑>/index.html   1,019 頁（由 md-v2 轉換）
  guide/index.html    規則閱讀指南（12 誤區）
  tips/index.html     資源頁閱讀提示
```

轉換與產生：`python build/make_reader_site.py`（自寫 Markdown → HTML，無外部依賴）。

### 呈現對應

| 需求 | 實作 |
|---|---|
| 資源分類 | dtree 依 `資源/<分類>/…` 分層，含「規則閱讀指南／資源頁閱讀提示／原文規則書（另開）」 |
| 階級／價格／前提／技能樹／特性 | 標題層級 h1–h4；`欄位：值` 逐行；特性清單照原文 |
| 多條目頁 | 每條目一個 h2，子能力 h3/h4 |
| 表格 | 轉為 `<table>` 並包 `.table-wrap`（窄螢幕可橫向捲動） |
| 頁內導覽 | 每頁自動產生「本頁目錄」（h2/h3 錨點） |
| 跨頁引用 | 麵包屑：首頁／閱讀指南／閱讀提示／目前頁；路徑由頁面深度計算 |
| 閱讀提示 | 8 個案例頁在頁首顯示藍色提示條，可跳指南或提示總表 |
| 搜尋 | 標題＋內文子字串比對，即時顯示（輸入即搜），結果高亮、點擊載入 |

## 三、與舊版的結構差異

| 項目 | 舊（Resource） | 新（reader） |
|---|---|---|
| 頁面數 | 原文頁（含未開放） | 資源 1,019 頁（整理後） |
| 多條目頁 | 原文 HTML 結構 | 條目 h2／特性 h3–h4 |
| 等級標題 | 原文樣式 | `## D 級` 等，階級可辨識 |
| 骰表／編號表 | 原文段落 | 列表項目 |
| 搜尋 | 未開放 | 標題＋內文，1,019 筆 |

## 四、實際測試

### 4.1 HTTP 層（本機 `python -m http.server`）

| # | 檢查 | 結果 |
|---|---|---|
| 1 | `/index.html` | 200（三入口卡片） |
| 2 | `/reader/index.html` | 200 |
| 3 | `/reader/left.htm` | 200；1,021 節點、**0 失效** |
| 4 | `/reader/guide/index.html` | 200；含「誤區 12」 |
| 5 | `/reader/tips/index.html` | 200 |
| 6 | `/reader/search-index.json` | 200；1,019 筆 |
| 7 | 一般資源頁（新人類） | 200 |
| 8 | 多階級頁（機殼） | 200；含 S 級與提示條 |
| 9 | `/Resource/index.html` | 200（原文站未受影響） |
| 10 | 麵包屑抽樣 30 頁 | 0 失效 |
| 11 | 表格 | 11 頁含 `<table>`（`.table-wrap` 可捲動） |

### 4.2 真實渲染（headless Chrome，截圖存 `work/quality/shots/`）

| 圖 | 內容 | 觀察 |
|---|---|---|
| `01-landing.png` | 入口三卡片 | 正常 |
| `02-reader-guide.png` | 閱讀器＋指南 | 目錄樹（含圖示）、外殼內 iframe、頁內目錄皆正常 |
| `03-page-shell.png` | 機殼頁 | 麵包屑／提示條／目錄（五階級＋S 級兩項）／欄位／層級皆正確 |
| `04-search.png` | 搜尋「蟲族」 | 即時顯示 5 個結果、關鍵字高亮、摘要乾淨 |
| `05-mobile.png` | 窄螢幕（500px） | 目錄與內文自動換行，無裁切 |

### 4.3 本輪修正（由測試發現）

| 問題 | 原因 | 修正 |
|---|---|---|
| 目錄樹沒有圖示 | `reader/` 沒帶 `img/` | 建置時複製 `Resource/img`（14 檔） |
| 搜尋摘要出現 `#`、`**`、`|` | 索引直接取 Markdown 原文 | 產生索引時清除記號 |
| 窄螢幕文字被裁切 | 目錄連結 `nowrap` 撐寬 | 允許換行＋`overflow-wrap:anywhere` |
| 搜尋無法分享 | 只有輸入框 | 新增 `?q=關鍵字` 直接出結果 |

## 五、repo 上的站（部署狀態）

- 正式站：<https://sora0811.github.io/UnlimitedHorrorTrpg/>（GitHub Pages，main 分支根目錄）
- 目前線上仍是舊入口（只有「正在前往規則書」跳轉頁）；`/reader/` 目前 404。
- 本輪成果已 commit，**推送後**才會出現在線上：`/`（新入口）與 `/reader/`（整理版）。
- 原文站 `/Resource/` 不受影響。

## 六、已知限制

| # | 問題 | 影響 | 處置 |
|---|---|---|---|
| 1 | 搜尋為子字串比對，未斷詞、未加權 | 結果多時排序粗略 | 後續可加標題權重 |
| 2 | 指南與提示為獨立頁，不能在資源頁就地展開 | 需跳頁 | 以提示條連結 |
| 3 | 規則區仍指向原文站（未轉 md） | 兩區樣式不同 | 原文保留，屬既定方向 |
| 4 | 390px 真機未驗（headless 最小視窗約 500px） | 極窄螢幕未知 | 需實機或裝置模擬 |
| 5 | `reader/` 為產生檔（1,019 頁） | repo 體積增加 | `make_reader_site.py` 可重建 |

## 七、重跑方式

```bash
python build/make_reader_site.py                  # 重建 reader/
python -m http.server 8765 --bind 127.0.0.1      # 預覽 http://127.0.0.1:8765/
# 截圖（headless）
chrome --headless=new --window-size=1280,900 --screenshot=out.png "http://127.0.0.1:8765/reader/index.html?q=蟲族"
```

### 4.4 全站完整性（最終）

| 檢查 | 結果 |
|---|---|
| 頁面數 | 1,019（＋外殼、指南、提示） |
| 模板殘留（{{ }}） | 0 |
| 麵包屑連結失效 | 0（外殼頁本身除外） |
| 表格轉換 | md-v2 11 個含表格頁 → HTML 全部轉出，0 遺漏 |
| 稀疏頁 | 36 頁僅一個 h1（單一能力短頁），正文段落完整 |
| reader/ 檔案數 | 1,042（含 img 14 檔、搜尋索引、目錄） |

註：36 頁「標題少」不是缺內容——例如 夜戰八方：原文 5 段（名稱／價格／前提／效果／傷害上限）全在，
只是該頁沒有子章節，因此只有一個 h1。

## 八、功能定位（2026-12-08 維護者指示）

本輪目標是**資料重組**，搜尋與篩查屬後續階段。因此：

- 搜尋保留實作，但在介面上標示「**實驗中／實驗功能**」，不視為正式功能。
- 正式版搜尋另行設計：斷詞、標題權重、分類篩選、結果排序。
- 資料層（頁面、目錄、索引、指南、提示）才是本輪交付主體。

截圖：shots/06-search-experimental.png（搜「血統」→ 184 筆，標題顯示「（實驗功能）」）。

