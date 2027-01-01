# -*- coding: utf-8 -*-
import io
p = 'DOCS-MAP.md'
s = io.open(p, encoding='utf-8').read()
old_head = '# 文件地圖（DOCS-MAP） — 2026-12-21\n\n> 這頁的功能：告訴你「現在該讀哪一份、哪一份已經過期」。\n> 舊文件不刪（保留沿革），但**現行入口以這頁為準**。更新：2026-12-21。'
new_head = '''# 文件地圖（DOCS-MAP） — 2027-01-01

> 這頁的功能：告訴你「現在該讀哪一份、哪一份已經過期」。
> 舊文件不刪（保留沿革），但**現行入口以這頁為準**。更新：2027-01-01。下方 §1 起為 2026-12-21 的脈絡（現已進展到全量，現行入口看 §0）。

## 0. 現行入口（2027-01-01）

| 文件／路徑 | 用途 |
|---|---|
| [`work/rules-research/IMPLEMENTATION-REPORT-2027-01-01.md`](work/rules-research/IMPLEMENTATION-REPORT-2027-01-01.md) | **施作總報告**（成果、流程、驗證、殘留、使用方式） |
| [`work/rules-research/SITE-AUDIT-2027-01-01.md`](work/rules-research/SITE-AUDIT-2027-01-01.md) | 整體檢查（2027-01-01；結構／索引／樣張／連結／搜尋／線上） |
| [`data/SCHEMA.md`](data/SCHEMA.md)、[`data/README.md`](data/README.md) | JSON 規格（含 priceDefault／effectivePrice／priceSource、索引 uid／anchor） |
| [`README.md`](README.md) | 總入口（線上連結、數據、怎麼抽、文件地圖） |
| [`work/rules-research/FIX2027-2027-01-01.md`](work/rules-research/FIX2027-2027-01-01.md)、[`FIX123-2026-12-31.md`](work/rules-research/FIX123-2026-12-31.md) | 兩輪修補紀錄 |
| [`work/rules-research/EXTRACT-SURVEY-2026-12-31.md`](work/rules-research/EXTRACT-SURVEY-2026-12-31.md) | 三項調查（D級擷取／準確率／版本可控範圍） |
| [`work/rules-research/OPEN-ISSUES-2026-12-27.md`](work/rules-research/OPEN-ISSUES-2026-12-27.md) | 既有問題清單（殘留待辦） |
| `data/*/*.json`（1,158 檔）、`data/index/items.json`（18,470 卡）、`reader/samples/`（1,158 份） | 現行資料／索引／樣張（全量） |
| 線上入口 | https://sora0811.github.io/UnlimitedHorrorTrpg/ （root `index.html`） |

'''
assert s.count(old_head) == 1
s = s.replace(old_head, new_head)
s = s.replace('3 份主樣張（死靈法師／薩滿祭司／鬼滅之刃）＋死靈法師 22 個子資料', '全量 1,158 檔 JSON（11 型式；早期 pilot 為死靈法師／薩滿祭司／鬼滅之刃）')
s = s.replace('**樣張首頁**（6 主資源卡＋死靈法師 22 子資料連結）', '**樣張首頁**（1,132 卡＋子資料連結；全量）')
io.open(p, 'w', encoding='utf-8').write(s)
print('docsmap patched')
