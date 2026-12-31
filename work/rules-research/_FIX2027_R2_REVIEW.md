# _FIX2027_R2_REVIEW

- 覆核日期：2027-01-01
- 範圍：`_FIX2027_R2_BRIEF.md` A–F；以 `Resource/<source>/index.html`（`build/rule_digest.py` 的 `parse_blocks`／`parse_strays`，NFKC、去空白、小寫正規化）為原文真值。
- 基線：`c7e2a8d7`。本次工作區改動未 commit。
- **總結論：PASS（must-fix 0）。** A–E 的數值與 brief 預期一致；F 的現有產物檢查 0 回歸。仍在的原文落差屬既有未處理範圍，見「風險／未決」。

## A. 稱號 price 與全部 priceSource — PASS

- 全部 `levels` rows：2,982。`priceSource`：`原文` 1,438、`規則預設` 1,107、`整理` 14、null 423，與 brief 逐項相同。
- `effectivePrice == price or priceDefault`：全量重算 0 不符；非 null 2,559、null 423。
- 對基線逐個稱號 JSON 逐列比對（608 列）：price 恰 236 列有變，其中 215 列改 null（全屬原等於 `priceDefault` 的列），21 列為 `CO指揮官` 的 `D–A` 列；無其他稱號 price 變動。`CO指揮官` 共 24 列有 price 變化＝上述 21 列原文片段＋3 列納入 215 列的 B/A/AA 預設價清空，並非多改。
- 21 列 `CO指揮官` 的 price 全為 `D+500 ， DD+1000 ， C+2000 ， B+3000`，可在原文逐字尋得。
- `work/_fix_scope.py`：title `price_fail 0`；xiuzhen `price_fail 10`、jiyi `price_fail 4`，與全部 `priceSource=整理` 的 14 列一致。

## B. 六個 feature text — PASS

- 六個（奇蹟劍士・百戰之軀、小刀使・看破、華山劍派・因材施教、記憶獵人・記憶超載、遊戲主播・專業眼光、阿薩辛刺客・死亡切割）都和原文 block 重組值逐字相符：首段去「名稱：」、其餘原文段落、段間 `\n\n`（單段不附加尾端空行）。
- 六個都無殘留 `#####`、`- ` 清單符號、`---`。
- 全稱號 `ttext_n 1216`、`ttext_fail 0`、`ttext_ok 1216`。

## C. 死神稱號 — PASS

- `source` 改為 `資源/稱號/戰士類/死神稱號`；`Resource/資源/稱號/戰士類/死神稱號/index.html` 存在，解析成功。
- `oncePrice=null` 合理：原文沒有標註一次性，各級已另列價格。
- C/B/A `pool=null`；原文 C/B/A 無能量池行，D 級「能量池：靈力」保留。
- AA 的原文特性行只有「特性：卍解（八特性）」；假特性「額外獲得的1個特性（原文未具名）」已從 traits 與 features 移除。原文 AA 的「特殊：由於沒有技能樹，額外獲得1個特性」仍保留在 `special`，未把原文的「額外獲得 1 個特性」效果一併刪掉。
- 死神稱號針對 rows（label/attributes/price/special/text/traits）與 features text 逐項重算：0 不符；該檔 features 10 項（不再含假特性）。`notes[0]` 已同步改述。
- 全索引 features 卡總數 6,041（其中 6,039 有 anchor、2 無 anchor），卡總數 18,470；anchor 17,440、missing 0、dup 0；overview 1,773 張、bad 0。

## D. samples index — PASS

- `reader/samples/index.html` 有 1,159 個 `.html` href，皆唯一，全部檔案存在：missing 0（含先前兩個 specialty 壞連結已消失）。
- 卡片 1,132 張。lead 實際文字：血統 216、改造 178、稱號 168、瞳術 30、修真 17、魔導書 20、技藝 209、物品 103、能量池 61、專長 130，共 1,132；逐 type 重算資料後完全相同。
- 注意：`data/gaizao/*.json` 檔案數是 176，但 1,132 份資源的 `type` 計數確是改造 178（差額來自其他目錄中 `type=改造` 的資源），lead 是對的，不能拿檔案數否定它。

## E. 穩定識別 — PASS

- `data/index/items.json` 18,470 張卡：`uid` 全有、全唯一；全量驗證 `uid == resource_id + '#' + (anchor or id)`，0 不符。
- `data/index/feature_id_map_2026-12-31.json` 37 筆（15 個 title）：舊 key 全含 `/feature/x/`，新 id 全含 `/feature/<等級>/`（實際 key/id 前有 resource 前綴）；37 個新 id 全對到現行卡，name/level/resource_id/uid/anchor 全一致。
- anchor 穩定性：以 `(resource_id, anchor)` 回查基線索引，37 筆的 anchor 與名稱全部相同（基線中舊 `/feature/x/` id 已不存在，故不能用舊 id 直接 join；UID 本身是本次新增，也不能用基線 UID join）。

## F. 回歸 — PASS（就現有產物）

- `build/check_resource_json.py` 直接呼叫 `check()` 驗證 1,158 份 `data/*/*.json`（排除 index）：**1,158 檔、0 bad**。該 CLI 不給路徑時會顯示 `files 0 bad 0`，不可拿那個輸出當覆核，已改為逐檔 direct check。
- `work/_anchor_check.py`：anchor 17,440、missing 0、dup 0；overview 1,773 張、bad 0。
- `data/index/page_map.json`：1,000 筆。
- 用 `work/_s2t_pairs.txt` 重做繁簡正規化搜尋模擬（用 `data/index/items.json` 與 `reader/search-index.json`）：`D級 血統` → 495 筆（其中 `kind=血統` 174）、頁 100；`D級 改造` → 364 筆（kind 改造 115）、頁 112；`D級 稱號` → 356 筆（kind 稱號 164）、頁 79；`D級 物品` → 523 筆（kind 物品 371）、頁 132。四項搜尋皆非空且 kind 命中正常。
- 未重跑全量重建（只讀限制；重建會寫入大量檔案）。本輪以現有產物＋基線 diff／anchor／index 重算覆核，未見回歸；「全量重建逐 byte 可重現」屬未獨立驗證，不是 FAIL。

## 風險／未決（既有，不是本次新增）

1. **既有原文欄位落差仍在**（`_fix_scope.py`）：title label_fail 68；bloodline label_fail 12；gaizao label_fail 46、text_fail 1；xiuzhen label_fail 117、attributes_fail 16；doujutsu label_fail 20、attributes_fail 9；grimoire label_fail 4、trait_fail 12。這些集中在 label／attributes／trait 命名或格式，未涉及本次 A–E 的 6 個 feature、稱號 price 或死神欄位；應另案，不阻擋本次。
2. **內部溯源註記仍外洩**：`data/*/*.json` 掃描非 notes 字串中匹配 `（原文 p`／`(原文 p`，有 23 次命中，分布 pool 5、trees 16、prerequisite 1、price 1；本次查到的正值，不是 brief 的約 15 檔舊估。亦仍有 **23 檔** `notes` 非空。建議後續另案清理玩家欄位，不能混稱本次已修完。
3. **未決驗證**：全量重渲染／全量重建可重現性未在此只讀覆核重跑；samples lead 與 1,132 卡連結已由現有檔案全量驗證。

## 重現用證據指令（cwd=`D:\Codex\UHTRPG rulebook`；`$env:PYTHONIOENCODING='utf-8'`）

```powershell
python work/_fix_scope.py
python work/_anchor_check.py
# CLI 無參數會 0 files，故用 direct check：
@'
import glob,sys
sys.path.insert(0,'build'); import check_resource_json as C
ps=[p for p in glob.glob('data/*/*.json') if '/index/' not in p.replace('\\','/')]
bad=[(p,C.check(p)[0]) for p in ps if C.check(p)[0]]
print('files',len(ps),'bad',len(bad))
'@ | python -
```

- A 的逐列基線比對：以 `git show c7e2a8d7:<title.json>` 與現行 JSON 配對，逐 `levels.rows` 比較 price；另全量重算 `priceSource`／`effectivePrice` 分類與 2,982 列集合。
- B 的逐字比對：以 `parse_blocks(source)[lo:hi]` 重組六段，去首段「名稱：」，和 JSON `features.items[].text` 比對。
- C 的直接欄位驗證：對死神稱號逐 rows／traits／features text 以原文字串（`parse_blocks`＋`parse_strays`）重算，0 fail。
- D 的重算：`reader/samples/index.html` 的 href 全量 `os.path.exists`；由 1,132 個 JSON 的 `type` 重算 lead 計數。
- E 的重算：`data/index/items.json` 檢查 UID 數／唯一性／公式；feature map 逐筆檢查 `feature/x/`→`feature/<level>/`、現行卡是否存在、欄位及基線 `(resource_id, anchor)`。
- F 的搜尋：以 `_s2t_pairs.txt` 建 S2T 表，正規化後對 `name/summary/extra/kind/category/level/price` 做 AND token 比對，並對 `reader/search-index.json` 做頁面比對。

**must-fix 數：0。未決：既有 label／attributes 等原文落差與 23 檔 notes／內部註記未清理；全量重建可重現性未重跑。**
