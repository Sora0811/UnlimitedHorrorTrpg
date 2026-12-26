# Cleanup plan (dry run)

- fields to change: 183
- files to change: 68
- whitelisted false positives: 2
- fields with strict hits still remaining after planned cleanup: 0
- unused overrides: 0

## Whitelisted (legitimate rule text)

- title_薩滿祭司.json `sections[4].items[53].effect`: '向安置好的圖騰進行激活，使其成爲一個土元素圖騰。\n\n激活後，在你的本輪結束後，召喚出一個只能聽懂“進攻”“停下”“防禦”的土元素。召喚結束後圖騰自行被大地吞沒消失。土元素屬性如下：\n\n力量16 敏捷10 耐力16 智力3 感知10 決心16 風度10 操縱3 沉着10\n\n技能\n\n肉搏11（拳）\n\n求生11（自我保護）\n\n運動5\n\n學識11（地質學）\n\n專長：擒拿5、重武器投擲專家5、死硬5\n\n元素生物特性\n\n生命值：30\n\n體型：8\n\n意志：30\n\n先攻：20\n\n速度：80米\n\n攻擊：\n\n天生武器：8L石拳，擁有【魔法】【破甲6】【威猛】特性\n\n防禦：\n\n天生防禦：12點，【防彈】【防能量武器】【法術抗力2】【物理傷害吸收2】DR5/精金、DR10/魔法\n\n特性\n\n圖騰招來之物：土元素無法離開以圖騰位置爲中心，200米半徑範圍內，不然他就會被取消召喚回到土元素世界當中。\n\n巨石拋投：土元素可以通過一個整輪動作完成一次投擲攻擊，它使用的是從腳下的泥土中取出的等同於自己體積的石頭。\n\n核心土軀：可以對土元素進行一次特定攻擊減值爲10的特定部位攻擊來摧毀土元素的核心，對核心造成10點傷害，土元素即會直接死亡。\n\n滾動攻擊：土元素可以以整輪動作對其移動軌跡的所有敵對目標造成相當於其體型值的物理範圍嚴重傷害，目標反射豁免。土元素進行敏捷+運動檢定，每有1點成功數，則目標的範圍豁免檢定失去1DP。' contains rule stat 'DR10/魔法'
- title_薩滿祭司.json `sections[4].items[54].effect`: '向安置好的圖騰進行激活，使其成爲一個火元素圖騰。\n\n激活後，在你的本輪結束後，召喚出一個只能聽懂“進攻”“防禦”的火元素。召喚結束後圖騰自己就會被火焰燃燒殆盡成爲一堆灰燼。火元素屬性如下：\n\n力量14 敏捷18 耐力14 智力10 感知16 決心11 風度8 操縱2 沉着3\n\n技能\n\n肉搏11（拳）\n\n求生11（自我保護）\n\n運動11（輕投擲武器）\n\n神祕學5（塑能）\n\n專長：輕靈戰士4、閃避與格擋5、健步如飛3、精通先攻2、\n\n元素生物特性\n\n生命值：25\n\n體型：6\n\n意志：20\n\n先攻：40\n\n速度：120米\n\n攻擊：\n\n天生武器：6L火爪，擁有【魔法】【幽冥】【破甲8】【破魔2】特性，造成火焰嚴重傷害。\n\n天生防禦：6點，【防彈】【防能量武器】【法術抗力4】DR10/魔法\n\n特性\n\n圖騰招來之物：火元素無法離開以圖騰位置爲中心，200米半徑範圍內，不然他就會被取消召喚回到火元素世界當中。\n\n焚身爆！：火元素受到致命一擊後立即自爆，對以火元素爲中心，半徑火元素體積/米爲半徑的範圍內造成相當於其本次所受傷害的火焰嚴重傷害，目標反射豁免。\n\n火焰鏢：火元素可以以一個迅捷動作，以智力+神祕學（塑能）進行檢定，每有1個成功數，則可以製造一枚火焰飛鏢。\n\n火焰飛鏢\n\n分類：暗器\n\n武器基礎屬性：武器傷害6L，破魔2\n\n武器特殊屬性：【魔法】【短點射】\n\n火焰飛鏢：使用本飛鏢將造成火焰傷害。\n\n用後摧毀：火焰飛鏢只能火元素使用，任何其他目標無法使用，火焰飛鏢使用後立即摧毀，無法再次使用。' contains rule stat 'DR10/魔法'

## Remaining strict hits


## Planned changes

### 1. title_300玩家.json — `sections[4].items[10].target` (skills.target, override)

OLD:
```text
衝鋒路徑上的所有目標（p159又作「見下」）
```
NEW:
```text
衝鋒路徑上的所有目標
```

### 2. title_300玩家.json — `sections[4].items[11].target` (skills.target, override)

OLD:
```text
衝鋒路徑上的所有目標（p173又作「見下」）
```
NEW:
```text
衝鋒路徑上的所有目標
```

### 3. title_一拳超人.json — `sections[1].rows[0].special` (levels.special, override)

OLD:
```text
+1 特性（原文 p20：由於沒有能量池）
```
NEW:
```text
+1 特性（由於沒有能量池）
```

### 4. title_七曜魔法使.json — `sections[3].items[0].note` (skills.note, generic)

OLD:
```text
專業：塑能；威力值：2；成分：姿勢，語言；升級／備註：升級：C DD+1000；B CC+2000（p61–p62）
```
NEW:
```text
專業：塑能；威力值：2；成分：姿勢，語言；升級／備註：升級：C DD+1000；B CC+2000
```

### 5. title_七曜魔法使.json — `sections[3].items[1].note` (skills.note, generic)

OLD:
```text
專業：召喚；威力值：2；成分：姿勢；關鍵字：【水】；升級／備註：升級：C DD+1000，範圍半徑50米並造成糾纏（p80）
```
NEW:
```text
專業：召喚；威力值：2；成分：姿勢；關鍵字：【水】；升級／備註：升級：C DD+1000，範圍半徑50米並造成糾纏
```

### 6. title_七曜魔法使.json — `sections[3].items[5].note` (skills.note, generic)

OLD:
```text
專業：塑能；威力值：4；成分：姿勢，語言；關鍵字：【風】；升級／備註：升級：B CC+2000，半徑80米、威力值一半附加成功、治療與解咒（p141）
```
NEW:
```text
專業：塑能；威力值：4；成分：姿勢，語言；關鍵字：【風】；升級／備註：升級：B CC+2000，半徑80米、威力值一半附加成功、治療與解咒
```

### 7. title_七曜魔法使.json — `sections[3].items[6].note` (skills.note, generic)

OLD:
```text
專業：塑能；威力值：4；成分：姿勢，語言；升級／備註：升級：B CC+2000，改為成功數劇痛與恐懼點數（p156）
```
NEW:
```text
專業：塑能；威力值：4；成分：姿勢，語言；升級／備註：升級：B CC+2000，改為成功數劇痛與恐懼點數
```

### 8. title_中華武術基本教材第一版.json — `sections[3].items[6].effect` (skills.effect, generic)

OLD:
```text
攻擊檢定+6DP招式加值與1點附加成功；格擋+6點格擋防禦與1點防禦附加成功；近戰命中額外2點物理嚴重傷害並獲【貫穿】；免疫墜落傷害、流體表面移動、無視困難地形；習得後立刻失去且不可再獲得【南拳北腿】【太極八卦】【棍】【槍】【身輕如燕】五項強化（p71）
```
NEW:
```text
攻擊檢定+6DP招式加值與1點附加成功；格擋+6點格擋防禦與1點防禦附加成功；近戰命中額外2點物理嚴重傷害並獲【貫穿】；免疫墜落傷害、流體表面移動、無視困難地形；習得後立刻失去且不可再獲得【南拳北腿】【太極八卦】【棍】【槍】【身輕如燕】五項強化
```

### 9. title_中華武術基本教材第一版.json — `sections[3].items[10].effect` (skills.effect, generic)

OLD:
```text
天生防禦+6並獲【防彈】；決心檢定+2點附加成功；內練一口氣所選池上限+20，短休息後回覆傳奇耐力/點；習得後立刻失去且不可再獲得【豪氣沖天】【外練筋骨皮】【內練一口氣】三項強化（p101）
```
NEW:
```text
天生防禦+6並獲【防彈】；決心檢定+2點附加成功；內練一口氣所選池上限+20，短休息後回覆傳奇耐力/點；習得後立刻失去且不可再獲得【豪氣沖天】【外練筋骨皮】【內練一口氣】三項強化
```

### 10. title_亞馬遜.json — `sections[2].items[1].note` (skills.note, generic)

OLD:
```text
研發：11XP 爆裂箭；12XP 祭奠箭（p39–p40）
```
NEW:
```text
研發：11XP 爆裂箭；12XP 祭奠箭
```

### 11. title_亞馬遜.json — `sections[2].items[2].note` (skills.note, generic)

OLD:
```text
研發：12XP 極凍箭；12XP 凍結箭（p51–p52）
```
NEW:
```text
研發：12XP 極凍箭；12XP 凍結箭
```

### 12. title_亞馬遜.json — `sections[2].items[3].note` (skills.note, generic)

OLD:
```text
增幅：花費1點意志力可無需動作，包含在其他弓箭攻擊中（p63）
```
NEW:
```text
增幅：花費1點意志力可無需動作，包含在其他弓箭攻擊中
```

### 13. title_亞馬遜.json — `sections[2].items[4].note` (skills.note, override)

OLD:
```text
X為目標數；增幅：1意志可無需動作（p75）；p67 欄名誤作「價格」（§7 #3）
```
NEW:
```text
X為目標數；增幅：1意志可無需動作
```

### 14. title_亞馬遜.json — `sections[2].items[5].note` (skills.note, generic)

OLD:
```text
研發：9XP 刺爆（p88）
```
NEW:
```text
研發：9XP 刺爆
```

### 15. title_亞馬遜.json — `sections[2].items[7].note` (skills.note, generic)

OLD:
```text
研發：11XP 充能一擊；11XP 閃電攻擊（p110–p111）
```
NEW:
```text
研發：11XP 充能一擊；11XP 閃電攻擊
```

### 16. title_亞馬遜.json — `sections[2].items[9].note` (skills.note, generic)

OLD:
```text
研發：11XP 瘟疫標槍（p135）
```
NEW:
```text
研發：11XP 瘟疫標槍
```

### 17. title_亞馬遜.json — `sections[2].items[10].note` (skills.note, override)

OLD:
```text
R17 未具名分身列 §7 #5
```
NEW:
```text
null
```

### 18. title_人民英雄.json — `sections[4].items[2].note` (skills.note, override)

OLD:
```text
名稱在游離文字 p64+1
```
NEW:
```text
null
```

### 19. title_人民英雄.json — `sections[4].items[6].note` (skills.note, generic)

OLD:
```text
本質：特異本質；分類：長棍；體積：6（p90–93）
```
NEW:
```text
本質：特異本質；分類：長棍；體積：6
```

### 20. title_代行者.json — `sections[2].items[4].note` (skills.note, generic)

OLD:
```text
動作（施展時間）：被動（原文 p81）
```
NEW:
```text
動作（施展時間）：被動
```

### 21. title_代行者.json — `sections[2].items[6].note` (skills.note, generic)

OLD:
```text
動作（施展時間）：被動（原文 p89）
```
NEW:
```text
動作（施展時間）：被動
```

### 22. title_代行者.json — `sections[2].items[10].note` (skills.note, generic)

OLD:
```text
動作（施展時間）：被動（原文 p101）
```
NEW:
```text
動作（施展時間）：被動
```

### 23. title_信息員.json — `sections[4].items[14].duration` (skills.duration, override)

OLD:
```text
立即（原文 p201 作「效果：立即」）
```
NEW:
```text
立即
```

### 24. title_兵聖.json — `sections[1].rows[0].special` (levels.special, override)

OLD:
```text
+1 特性（原文 p16：沒有能量池）
```
NEW:
```text
+1 特性（沒有能量池）
```

### 25. title_刀藤流.json — `sections[3].items[3].effect` (skills.effect, override)

OLD:
```text
近戰白刃攻擊，視爲已用36種劍技各攻擊一次；目標無法用防禦附加成功，忽略一切防禦洞察與招式加值；防禦降到0以下則爲致命攻擊；免疫多次攻擊減值者改以敏捷+白刃（彎刀）對抗感知+白刃（白刃格擋）；p52 有研發
```
NEW:
```text
近戰白刃攻擊，視爲已用36種劍技各攻擊一次；目標無法用防禦附加成功，忽略一切防禦洞察與招式加值；防禦降到0以下則爲致命攻擊；免疫多次攻擊減值者改以敏捷+白刃（彎刀）對抗感知+白刃（白刃格擋）
```

### 26. title_劍舞者.json — `sections[0].rows[0].special` (levels.special, override)

OLD:
```text
+1 特性（沒有能量池；原文 p11）
```
NEW:
```text
+1 特性（沒有能量池）
```

### 27. title_化妝師.json — `sections[1].rows[0].special` (levels.special, override)

OLD:
```text
+1 特性（沒有能量池；原文 p10）
```
NEW:
```text
+1 特性（沒有能量池）
```

### 28. title_塵埃劍典.json — `sections[3].items[0].effect` (skills.effect, override)

OLD:
```text
使用「平生榮顯落塵埃」時能耗變爲3點；造成至少1點傷害時在敵體內埋下1分「怨毒」，回合結束時爆發使敵人受到等同白刃等級附加成功/點褻瀆傷害；增幅 p21 每額外支付1點能量可使攻擊+2高速／+2破甲／+2破魔（三選一），上限白刃等級附加成功+1
```
NEW:
```text
使用「平生榮顯落塵埃」時能耗變爲3點；造成至少1點傷害時在敵體內埋下1分「怨毒」，回合結束時爆發使敵人受到等同白刃等級附加成功/點褻瀆傷害；增幅：每額外支付1點能量可使攻擊+2高速／+2破甲／+2破魔（三選一），上限白刃等級附加成功+1
```

### 29. title_塵埃劍典.json — `sections[3].items[9].effect` (skills.effect, override)

OLD:
```text
被動 p103：使用「平生榮顯落塵埃」並對自己造成嚴重傷害時，可進行一次瞬間移動，直接出現在射程內的敵人面前進行攻擊；效果 p104：你進行一次瞬間移動
```
NEW:
```text
被動：使用「平生榮顯落塵埃」並對自己造成嚴重傷害時，可進行一次瞬間移動，直接出現在射程內的敵人面前進行攻擊；效果：你進行一次瞬間移動
```

### 30. title_天霧辰明流.json — `sections[2].items[5].note` (skills.note, override)

OLD:
```text
效果分 p94–p96 三步
```
NEW:
```text
null
```

### 31. title_天霧辰明流.json — `sections[2].items[7].note` (skills.note, override)

OLD:
```text
效果含 p118 續句
```
NEW:
```text
null
```

### 32. title_天霧辰明流.json — `sections[2].items[9].note` (skills.note, override)

OLD:
```text
名稱與價格同段 p129；效果 p130–p131
```
NEW:
```text
null
```

### 33. title_天霧辰明流.json — `sections[2].items[10].note` (skills.note, override)

OLD:
```text
效果含 p142–p143 續句
```
NEW:
```text
null
```

### 34. title_天霧辰明流.json — `sections[2].items[16].note` (skills.note, override)

OLD:
```text
增幅 p205–p206
```
NEW:
```text
null
```

### 35. title_天霧辰明流.json — `sections[2].items[17].note` (skills.note, override)

OLD:
```text
效果含 p217 續句
```
NEW:
```text
null
```

### 36. title_奇蹟劍士.json — `sections[0].rows[0].special` (levels.special, override)

OLD:
```text
+1 特性（原文 p8：沒有能量池）
```
NEW:
```text
+1 特性（沒有能量池）
```

### 37. title_奇蹟劍士.json — `sections[0].rows[2].special` (levels.special, override)

OLD:
```text
−1 特性（原文 p22：開啓技能樹，額外減少一個特性）
```
NEW:
```text
−1 特性（開啓技能樹，額外減少一個特性）
```

### 38. title_小刀使.json — `sections[3].items[0].text` (skills.text, override)

OLD:
```text
p37
```
NEW:
```text
你全身放鬆，看似隨意的閃躲，然而卻沒有人能擊中你，而少數可能命中的攻擊也被你用匕首一一架開。
```

### 39. title_小刀使.json — `sections[3].items[1].text` (skills.text, override)

OLD:
```text
p47
```
NEW:
```text
你的精神與肉體合二爲一，令你能夠比敵人更快的行動。
```

### 40. title_小刀使.json — `sections[3].items[1].note` (skills.note, override)

OLD:
```text
被動效果寫於 p48
```
NEW:
```text
null
```

### 41. title_小刀使.json — `sections[3].items[2].text` (skills.text, override)

OLD:
```text
p54
```
NEW:
```text
對於小刀這種既短小又沒有什麼傷害力的武器來說，必須準確的命中要害才能快速解決戰鬥。而只要發現了弱點，只要一擊就能將目標重創。
```

### 42. title_小刀使.json — `sections[3].items[3].text` (skills.text, override)

OLD:
```text
p59
```
NEW:
```text
你就如同對方身上的影子，無論他怎麼逃避，也始終無法躲開你。
```

### 43. title_小刀使.json — `sections[3].items[4].text` (skills.text, override)

OLD:
```text
p71
```
NEW:
```text
你的意志彷彿超越了時間的限制，令你能夠更快、更快的作出更多行動。
```

### 44. title_小刀使.json — `sections[3].items[5].text` (skills.text, override)

OLD:
```text
原文 p77「無」
```
NEW:
```text
null
```

### 45. title_巫師路線.json — `sections[0].rows[0].special` (levels.special, override)

OLD:
```text
+1 特性（原文 p6：無技能樹）
```
NEW:
```text
+1 特性（無技能樹）
```

### 46. title_巫師路線.json — `sections[0].rows[1].special` (levels.special, override)

OLD:
```text
+1 特性（原文 p14：無技能樹）
```
NEW:
```text
+1 特性（無技能樹）
```

### 47. title_幻獸騎士.json — `sections[3].items[2].note` (skills.note, override)

OLD:
```text
分類：見下；詳 p6–p7
```
NEW:
```text
null
```

### 48. title_幻獸騎士.json — `sections[3].items[3].note` (skills.note, override)

OLD:
```text
描述段 p10 原文重「描述」二字
```
NEW:
```text
null
```

### 49. title_忍者.json — `sections[4].items[0].effect` (skills.effect, override)

OLD:
```text
對兩個目標分別進行一次投擲攻擊，需使用等於目標數量的投擲武器；增幅 p71 每點傳奇敏捷可額外支付2點查克拉再指定2名射程內單位
```
NEW:
```text
對兩個目標分別進行一次投擲攻擊，需使用等於目標數量的投擲武器；增幅：每點傳奇敏捷可額外支付2點查克拉再指定2名射程內單位
```

### 50. title_忍者.json — `sections[4].items[6].effect` (skills.effect, override)

OLD:
```text
創造與你等同的影分身（狀態同你使用能力後），無意志力、受擊即消失；每回合一個標準動作、在你行動後行動，上限傳奇耐力*1個、距你決心*50米，每輪須移動動作專注維持；分身所受影響反饋本體（死亡／傷害除外），死亡或受傷時你承受3點精神束縛；升級 p132 至A級可支付B+2000提升爲多重影分身術
```
NEW:
```text
創造與你等同的影分身（狀態同你使用能力後），無意志力、受擊即消失；每回合一個標準動作、在你行動後行動，上限傳奇耐力*1個、距你決心*50米，每輪須移動動作專注維持；分身所受影響反饋本體（死亡／傷害除外），死亡或受傷時你承受3點精神束縛；升級至A級可支付B+2000提升爲多重影分身術
```

### 51. title_忍者.json — `sections[4].items[9].effect` (skills.effect, override)

OLD:
```text
被動 p158：習得後開啓仙術查克拉能量池；啓動後每輪行動開始須支付1點仙術查克拉維持，否則結束；持續期間觸及+40米、所有攻擊獲【魔法】【幽冥】、攻擊檢定獲得決心值DP能量加值、傳奇耐力/點快速醫療、敏感範圍翻倍
```
NEW:
```text
被動：習得後開啓仙術查克拉能量池；啓動後每輪行動開始須支付1點仙術查克拉維持，否則結束；持續期間觸及+40米、所有攻擊獲【魔法】【幽冥】、攻擊檢定獲得決心值DP能量加值、傳奇耐力/點快速醫療、敏感範圍翻倍
```

### 52. title_新格拳_颶風拳斗士.json — `sections[0].rows[1].special` (levels.special, generic)

OLD:
```text
你無法在同一輪戰鬥中同時使用力量和敏捷作爲肉搏攻擊檢定的關鍵屬性。（原文 p21）
```
NEW:
```text
你無法在同一輪戰鬥中同時使用力量和敏捷作爲肉搏攻擊檢定的關鍵屬性。
```

### 53. title_新格拳_颶風拳斗士.json — `sections[3].items[0].effect` (skills.effect, override)

OLD:
```text
整輪綁定一件不小於自身體積的近戰武器為媒介武器；以標準動作插入腳下產生半徑（武器體積+武器支線等級+稱號等級）×10米光環；消耗1氣，光環內天生武器傷害+（武器支線等級+稱號等級）點；C／B／A 級範圍與能耗提升見 p54–p56
```
NEW:
```text
整輪綁定一件不小於自身體積的近戰武器為媒介武器；以標準動作插入腳下產生半徑（武器體積+武器支線等級+稱號等級）×10米光環；消耗1氣，光環內天生武器傷害+（武器支線等級+稱號等級）點
```

### 54. title_新格拳_颶風拳斗士.json — `sections[3].items[4].effect` (skills.effect, override)

OLD:
```text
用滑步遠離目標時，立即對觸及內目標肉搏攻擊，觸及範圍+後退距離；命中附衝撞擊退；目標撞障礙物反彈X米並額外受X點墜落傷害、浮空；增幅見p97
```
NEW:
```text
用滑步遠離目標時，立即對觸及內目標肉搏攻擊，觸及範圍+後退距離；命中附衝撞擊退；目標撞障礙物反彈X米並額外受X點墜落傷害、浮空
```

### 55. title_新格拳_颶風拳斗士.json — `sections[3].items[7].effect` (skills.effect, override)

OLD:
```text
受攻擊時以反射動作下蹲，視為對本次攻擊進行全力防禦；對抗範圍攻擊的檢定不受全力防禦加值；增幅見p127
```
NEW:
```text
受攻擊時以反射動作下蹲，視為對本次攻擊進行全力防禦；對抗範圍攻擊的檢定不受全力防禦加值
```

### 56. title_新格拳_颶風拳斗士.json — `sections[3].items[8].effect` (skills.effect, override)

OLD:
```text
使用俯衝、擺動時，力量關鍵獲體積/點DP能量加值；敏捷關鍵命中則額外造成傳奇力量/點傷害；每次可選翔拳、直拳、腹拳、錘擊之一效果；增幅見p144
```
NEW:
```text
使用俯衝、擺動時，力量關鍵獲體積/點DP能量加值；敏捷關鍵命中則額外造成傳奇力量/點傷害；每次可選翔拳、直拳、腹拳、錘擊之一效果
```

### 57. title_新格拳_颶風拳斗士.json — `sections[3].items[9].effect` (skills.effect, override)

OLD:
```text
在意念驅動光環內產生1個幻影分身；分身完全模仿動作、不受他人行為影響；存在時每輪自動消耗5點氣；肉搏攻擊時同時進行兩次相同攻擊判定；特殊冷卻見p157
```
NEW:
```text
在意念驅動光環內產生1個幻影分身；分身完全模仿動作、不受他人行為影響；存在時每輪自動消耗5點氣；肉搏攻擊時同時進行兩次相同攻擊判定
```

### 58. title_新格拳_颶風拳斗士.json — `sections[3].items[10].effect` (skills.effect, override)

OLD:
```text
標準動作對目標進行相當於傳奇耐力/次肉搏攻擊（視為一次攻擊）；或整輪動作對目標進行生理系屬性取高之傳奇屬性/次肉搏攻擊；增幅見p170
```
NEW:
```text
標準動作對目標進行相當於傳奇耐力/次肉搏攻擊（視為一次攻擊）；或整輪動作對目標進行生理系屬性取高之傳奇屬性/次肉搏攻擊
```

### 59. title_新格拳_颶風拳斗士.json — `sections[3].items[15].effect` (skills.effect, override)

OLD:
```text
標準動作對目標作三次不帶招式的普通攻擊（視為三次攻擊）；之後可無動作追加一次俯衝攻擊-翔拳或進入蓄力；蓄力每輪消耗10氣、失去動作並累積力量+肉搏檢定X；停止蓄力以整輪動作對目標及周圍造成X點範圍傷害並擊飛X米，反射豁免；特殊見p217、增幅p218
```
NEW:
```text
標準動作對目標作三次不帶招式的普通攻擊（視為三次攻擊）；之後可無動作追加一次俯衝攻擊-翔拳或進入蓄力；蓄力每輪消耗10氣、失去動作並累積力量+肉搏檢定X；停止蓄力以整輪動作對目標及周圍造成X點範圍傷害並擊飛X米，反射豁免
```

### 60. title_新格拳_颶風拳斗士.json — `sections[3].items[18].effect` (skills.effect, override)

OLD:
```text
肉搏攻擊造成惡性傷害；每受1點傷害向下擊落100米；落地受墜落傷害並倒地、震懾1輪；對落地點半徑力量值*10米地面目標造成墜落傷害值點嚴重範圍傷害，反射豁免；在地面則直接倒地震懾1輪並取消範圍傷害；特殊見p251
```
NEW:
```text
肉搏攻擊造成惡性傷害；每受1點傷害向下擊落100米；落地受墜落傷害並倒地、震懾1輪；對落地點半徑力量值*10米地面目標造成墜落傷害值點嚴重範圍傷害，反射豁免；在地面則直接倒地震懾1輪並取消範圍傷害
```

### 61. title_新格拳_颶風拳斗士.json — `sections[3].items[19].effect` (skills.effect, override)

OLD:
```text
對感知範圍內全部敵對目標依次作近戰肉搏攻擊，無視傷害減免；將全部目標強制攜帶至最後一名敵人所在地（包括自己）；期間無敵、不受任何傷害與效果；特殊見p263–p266
```
NEW:
```text
對感知範圍內全部敵對目標依次作近戰肉搏攻擊，無視傷害減免；將全部目標強制攜帶至最後一名敵人所在地（包括自己）；期間無敵、不受任何傷害與效果
```

### 62. title_未來人.json — `sections[3].items[0].note` (skills.note, override)

OLD:
```text
p40 稱每個 D+500 或 8XP、每個僅限 1 次
```
NEW:
```text
每個 D+500 或 8XP、每個僅限 1 次
```

### 63. title_未來人.json — `sections[3].items[7].note` (skills.note, override)

OLD:
```text
原文無獨立價；依 p51「B 級 每個 B+2000」
```
NEW:
```text
B 級 每個 B+2000
```

### 64. title_桃花舞.json — `sections[4].items[0].note` (skills.note, override)

OLD:
```text
本質特異、分類特殊武器（古琴）、體積 3；武器屬性見 p27–p31；效果／屬性：武器傷害 6L，【雙手】；奇門精通：以表達-演奏施展時加入武器傷害，每掌握 1 個技能樹能力傷害 +1；音樂精通：演奏檢定 +6DP 器械；琴音震魄：標準動作風度＋表達-演奏＋武器傷害遠程攻擊 50 米，音波嚴重傷害，上限表達-演奏＋武器傷害×2
```
NEW:
```text
本質特異、分類特殊武器（古琴）、體積 3；效果／屬性：武器傷害 6L，【雙手】；奇門精通：以表達-演奏施展時加入武器傷害，每掌握 1 個技能樹能力傷害 +1；音樂精通：演奏檢定 +6DP 器械；琴音震魄：標準動作風度＋表達-演奏＋武器傷害遠程攻擊 50 米，音波嚴重傷害，上限表達-演奏＋武器傷害×2
```

### 65. title_桃花舞.json — `sections[4].items[12].note` (skills.note, override)

OLD:
```text
p174 為大陣虛影的畫面描述；p168 等詳見效果；效果／屬性：風度＋表達檢定記錄成功數為「陣」（上限風度＋表達技能等級×1）；範圍內目標不能施展低於 S 級空間能力，你可模糊定位；敵離開需 DC「陣」智力＋學識（地理），失敗行動無效但動作返還；你無法被定位（他人可標準動作對抗定位）；你失去所有動作，但每輪行動開始選一：1 任意敵全檢定 -陣 環境 1 輪；2 任意敵受陣點嚴重傷害或不良狀態（自選類型與豁免，可分別、疊加）；3 友方全檢定 +陣 幸運 1 輪；4 施展本流派動作≤整輪能力並改射程／範圍為風度×500 米；5 結束本能力
```
NEW:
```text
效果／屬性：風度＋表達檢定記錄成功數為「陣」（上限風度＋表達技能等級×1）；範圍內目標不能施展低於 S 級空間能力，你可模糊定位；敵離開需 DC「陣」智力＋學識（地理），失敗行動無效但動作返還；你無法被定位（他人可標準動作對抗定位）；你失去所有動作，但每輪行動開始選一：1 任意敵全檢定 -陣 環境 1 輪；2 任意敵受陣點嚴重傷害或不良狀態（自選類型與豁免，可分別、疊加）；3 友方全檢定 +陣 幸運 1 輪；4 施展本流派動作≤整輪能力並改射程／範圍為風度×500 米；5 結束本能力
```

### 66. title_植物師.json — `sections[0].rows[0].special` (levels.special, override)

OLD:
```text
+1 特性（能量池：無；p6）
```
NEW:
```text
+1 特性（能量池：無）
```

### 67. title_樂師.json — `sections[1].items[16].action` (skills.action, generic)

OLD:
```text
被動（原文 p103）
```
NEW:
```text
被動
```

### 68. title_武僧路線.json — `sections[0].rows[0].special` (levels.special, override)

OLD:
```text
+1 特性（原文 p5：由於沒有技能樹，額外獲得 1 個特性）
```
NEW:
```text
+1 特性（由於沒有技能樹，額外獲得 1 個特性）
```

### 69. title_武僧路線.json — `sections[0].rows[1].special` (levels.special, override)

OLD:
```text
無（原文 p16「特殊：無」）
```
NEW:
```text
無
```

### 70. title_武僧路線.json — `sections[0].rows[2].special` (levels.special, override)

OLD:
```text
無（原文 p27「特殊：無」）
```
NEW:
```text
無
```

### 71. title_死亡騎士.json — `sections[0].rows[0].special` (levels.special, override)

OLD:
```text
無（原文 p11「特殊：無」）
```
NEW:
```text
無
```

### 72. title_死亡騎士.json — `sections[0].rows[1].special` (levels.special, override)

OLD:
```text
無（原文 p20「特殊：無」）
```
NEW:
```text
無
```

### 73. title_死亡騎士.json — `sections[0].rows[2].special` (levels.special, override)

OLD:
```text
無（原文 p27「特殊：無」）
```
NEW:
```text
無
```

### 74. title_死亡騎士.json — `sections[0].rows[3].special` (levels.special, override)

OLD:
```text
無（原文 p36「特殊：無」）
```
NEW:
```text
無
```

### 75. title_死神稱號.json — `sections[0].rows[4].special` (levels.special, generic)

OLD:
```text
由於沒有技能樹，額外獲得1個特性（p63）
```
NEW:
```text
由於沒有技能樹，額外獲得1個特性
```

### 76. title_死靈牧者.json — `sections[3].items[1].effect` (skills.effect, override)

OLD:
```text
若範圍內有屍體，修復並喚醒，以 p68–p81 數值替換；可共享視野／心靈鏈接，同時存在數=操控附加+1，永久；超出操控值*1米化灰；可用自由動作消解。
```
NEW:
```text
若範圍內有屍體，修復並喚醒，以「被喚醒的屍體」的數值替換；可共享視野／心靈鏈接，同時存在數=操控附加+1，永久；超出操控值*1米化灰；可用自由動作消解。
```

### 77. title_死靈牧者.json — `sections[3].items[1].note` (skills.note, override)

OLD:
```text
升級：至C／B／A，p82–p85；價依序 D+500／C+1000／B+2000（§7 #5）；專業：死靈；威力值：2；成分：姿勢，語言
```
NEW:
```text
升級：至C／B／A；價依序 D+500／C+1000／B+2000；專業：死靈；威力值：2；成分：姿勢，語言
```

### 78. title_死靈牧者.json — `sections[3].items[6].note` (skills.note, override)

OLD:
```text
XP 規則見 p158；專業：死靈；威力值：6；成分：姿勢，語言
```
NEW:
```text
專業：死靈；威力值：6；成分：姿勢，語言
```

### 79. title_死靈牧者.json — `sections[3].items[8].note` (skills.note, generic)

OLD:
```text
可額外支付5點意志力以反射動作施展（p190）；專業：死靈；威力值：10；成分：姿勢，語言
```
NEW:
```text
可額外支付5點意志力以反射動作施展；專業：死靈；威力值：10；成分：姿勢，語言
```

### 80. title_死靈牧者.json — `sections[3].items[10].effect` (skills.effect, override)

OLD:
```text
召喚一隻僕幽靈（屬性見 p218–p235）；同時最多智力附加成功/隻，超過則第一隻消失；當回合可立即行動，之後共享先攻；心靈共享。
```
NEW:
```text
召喚一隻僕幽靈（屬性見附屬）；同時最多智力附加成功/隻，超過則第一隻消失；當回合可立即行動，之後共享先攻；心靈共享。
```

### 81. title_死靈牧者.json — `sections[3].items[10].note` (skills.note, override)

OLD:
```text
幽靈龍未有獨立規格段（§7 #8）；專業：死靈；威力值：10；成分：姿勢，語言
```
NEW:
```text
專業：死靈；威力值：10；成分：姿勢，語言
```

### 82. title_死靈牧者.json — `sections[3].items[11].note` (skills.note, generic)

OLD:
```text
對光明生物：其強韌與意志對抗失去最高支線等級+死靈牧者稱號等級之成功數（p250）；專業：死靈；威力值：10；成分：姿勢，語言
```
NEW:
```text
對光明生物：其強韌與意志對抗失去最高支線等級+死靈牧者稱號等級之成功數；專業：死靈；威力值：10；成分：姿勢，語言
```

### 83. title_殘暴馭手.json — `sections[2].items[4].text` (skills.text, override)

OLD:
```text
p23
```
NEW:
```text
你的左手出現了一個封印，這個封印代表了你與你坐騎鏈接在一起的決心！

你或者你的坐騎現在獲得任何臨時性質的增益效果時，另一個共享這些增益效果。如同圓桌騎士的神賜坐騎一般，但是這個效果是雙向的。

一般而言，這些BUFF都不能是以自身爲目標的，比如戰鬥之歌，狼人變身。

一般而言，這些BUFF都是臨時性質的，若持續時間爲一場景或者一場恐怖片，甚至N/A，雖然他們也有持續時間，但是並不視爲臨時效果。

一般而言，若你由於開啓了某種能力臨時獲得了某些加值，或者能力，這些也無法共享。如：基因鎖。

一般而言，修行加值，內在加值，器械加值，無法疊加。這包括裝備，毒品，稱號，血統等增幅效果無法共享。

一般而言，這些BUFF都不能是以目標有限制的，比如召喚物專用等。

你與你的坐騎針對同一個效果無法重複計算。例：你獲得了5點屬性，然後你的坐騎由於你獲得了5點屬性而獲得了1點屬性，這是一個臨時的效果，但是這1點屬性你不會再次獲得。

同時你與你的坐騎之間建立B級心靈鏈接，感官爲視覺。

並且你現在可以將你的坐騎存放在封印中，封印中自動提供給充足的水和食物，以及自動清理糞便。你可以以一個整輪動作呼喚你的坐騎現身，將坐騎再次放回封印也是一個整輪動作。
```

### 84. title_殘暴馭手.json — `sections[2].items[6].action` (skills.action, generic)

OLD:
```text
被動（p40）
```
NEW:
```text
被動
```

### 85. title_流氓路線.json — `sections[0].rows[0].special` (levels.special, generic)

OLD:
```text
無（原文 p6）
```
NEW:
```text
無
```

### 86. title_流氓路線.json — `sections[0].rows[1].special` (levels.special, generic)

OLD:
```text
無（原文 p14）
```
NEW:
```text
無
```

### 87. title_漫遊槍手.json — `sections[1].rows[0].special` (levels.special, override)

OLD:
```text
+1 特性（沒有能量池；原文 p11）
```
NEW:
```text
+1 特性（沒有能量池）
```

### 88. title_火藥聖者.json — `sections[3].items[0].note` (skills.note, override)

OLD:
```text
升級：支付8XP進行研發（p63）；價格原文「500」無前綴
```
NEW:
```text
升級：支付8XP進行研發
```

### 89. title_火藥聖者.json — `sections[3].items[3].note` (skills.note, generic)

OLD:
```text
本稱號特有「架勢」（p97）
```
NEW:
```text
本稱號特有「架勢」
```

### 90. title_火藥聖者.json — `sections[3].items[4].note` (skills.note, generic)

OLD:
```text
本稱號特有「架勢」（p109）
```
NEW:
```text
本稱號特有「架勢」
```

### 91. title_炸彈支配者.json — `sections[4].items[26].effect` (skills.effect, override)

OLD:
```text
炸彈生物以接觸攻擊擊中時可不引爆自己，直接對目標造成相當於自身爆炸的傷害（無範圍傷害，目標如常豁免），之後該炸彈生物繼續存在；p150 特殊：無法與「氣態」「液態」共存
```
NEW:
```text
炸彈生物以接觸攻擊擊中時可不引爆自己，直接對目標造成相當於自身爆炸的傷害（無範圍傷害，目標如常豁免），之後該炸彈生物繼續存在；特殊：無法與「氣態」「液態」共存
```

### 92. title_無雙將.json — `sections[2].items[1].effect` (skills.effect, override)

OLD:
```text
造成傷害超過目標體積時，可把目標擊退傷害數 / 米，撞障礙額外受剩餘米數鈍擊衝擊傷害；p66 增幅每級稱號可額外耗 1 點無雙值換 1 附加成功與傷害上限
```
NEW:
```text
造成傷害超過目標體積時，可把目標擊退傷害數 / 米，撞障礙額外受剩餘米數鈍擊衝擊傷害；增幅：每級稱號可額外耗 1 點無雙值換 1 附加成功與傷害上限
```

### 93. title_無雙將.json — `sections[2].items[2].effect` (skills.effect, override)

OLD:
```text
購買時二選一：1. 空：反射或迅捷動作耗 20 點無雙值持續 1 輪（2DR/-、2 點全能量抗力、近戰自動打觸及內所有敵人不減值）；2. 結合一個已習得招式視爲自創技能（8DP 招式加值、2 附加成功、觸及或基礎射程+1倍）；p81 特殊可冥想改選項
```
NEW:
```text
購買時二選一：1. 空：反射或迅捷動作耗 20 點無雙值持續 1 輪（2DR/-、2 點全能量抗力、近戰自動打觸及內所有敵人不減值）；2. 結合一個已習得招式視爲自創技能（8DP 招式加值、2 附加成功、觸及或基礎射程+1倍）；特殊：可冥想改選項
```

### 94. title_無雙將.json — `sections[2].items[3].effect` (skills.effect, override)

OLD:
```text
立即移動基礎移動速度距離，對沿途觸及所有敵對目標造成獨門兵器武器傷害範圍傷害（帶武器全部特性），目標反射豁免，每 1 成功使範圍豁免失 1DP；p92 特殊：獨門兵器為弓箭則不能用
```
NEW:
```text
立即移動基礎移動速度距離，對沿途觸及所有敵對目標造成獨門兵器武器傷害範圍傷害（帶武器全部特性），目標反射豁免，每 1 成功使範圍豁免失 1DP；特殊：獨門兵器為弓箭則不能用
```

### 95. title_無雙將.json — `sections[2].items[4].effect` (skills.effect, override)

OLD:
```text
格擋中受攻擊時若攻擊者在觸及內，可立即在攻擊後反擊一次；承受對方攻擊成功數的無名減值，無法應用攻擊附加成功；p97 特殊：反擊無法觸發反擊
```
NEW:
```text
格擋中受攻擊時若攻擊者在觸及內，可立即在攻擊後反擊一次；承受對方攻擊成功數的無名減值，無法應用攻擊附加成功；特殊：反擊無法觸發反擊
```

### 96. title_無雙將.json — `sections[2].items[6].effect` (skills.effect, override)

OLD:
```text
p115 被動：觸及永久+5米；攻擊檢定對範圍造成成功數的範圍嚴重傷害（受傷害上限），帶攻擊全部特性，反射豁免；p117 增幅每額外 1 點無雙值範圍擴大一倍
```
NEW:
```text
被動：觸及永久+5米；攻擊檢定對範圍造成成功數的範圍嚴重傷害（受傷害上限），帶攻擊全部特性，反射豁免；增幅：每額外 1 點無雙值範圍擴大一倍
```

### 97. title_無雙將.json — `sections[2].items[7].effect` (skills.effect, override)

OLD:
```text
近戰攻擊命中後，對目標與其臨近敵對目標造成武器傷害+傳奇力量+傳奇敏捷+傳奇耐力之物理嚴重傷害，反射豁免、攻擊成功數作減值；目標無完好生命槽+2附加成功、嚴重填滿改+4；p128 增幅每額外1點無雙值攻擊+1附加成功
```
NEW:
```text
近戰攻擊命中後，對目標與其臨近敵對目標造成武器傷害+傳奇力量+傳奇敏捷+傳奇耐力之物理嚴重傷害，反射豁免、攻擊成功數作減值；目標無完好生命槽+2附加成功、嚴重填滿改+4；增幅：每額外1點無雙值攻擊+1附加成功
```

### 98. title_煉氣士.json — `sections[2].items[0].action` (skills.action, override)

OLD:
```text
被動（原文 p40「被動：被動」）
```
NEW:
```text
被動
```

### 99. title_牛仔.json — `sections[3].items[3].effect` (skills.effect, override)

OLD:
```text
任何繩索視爲硬度傷害的鈍擊軟兵器（鞭／繩索），以運動代白刃；捆起及展開各為標準動作；可將非消耗投擲武器綁上繩索（武器傷害提升支線等級+1、得【回力】）；多段規則見 p53–p59
```
NEW:
```text
任何繩索視爲硬度傷害的鈍擊軟兵器（鞭／繩索），以運動代白刃；捆起及展開各為標準動作；可將非消耗投擲武器綁上繩索（武器傷害提升支線等級+1、得【回力】）
```

### 100. title_牛仔.json — `sections[3].items[4].effect` (skills.effect, override)

OLD:
```text
須持繩索；同一時間套牢不超過傳奇力量*1名單位；以觸及內的近戰白刃接觸攻擊命中後對抗力量+運動（繩索），勝出則「套牢」（脫離、傳送、距離與第三方強制移動規則見 p72–p78）；p79 有12XP研發
```
NEW:
```text
須持繩索；同一時間套牢不超過傳奇力量*1名單位；以觸及內的近戰白刃接觸攻擊命中後對抗力量+運動（繩索），勝出則「套牢」（脫離、傳送、距離與第三方強制移動規則）；有12XP研發
```

### 101. title_牧師路線.json — `sections[0].rows[0].special` (levels.special, override)

OLD:
```text
+1 特性（原文 p5：無技能樹）
```
NEW:
```text
+1 特性（無技能樹）
```

### 102. title_牧師路線.json — `sections[0].rows[1].special` (levels.special, override)

OLD:
```text
+1 特性（原文 p12：無技能樹）
```
NEW:
```text
+1 特性（無技能樹）
```

### 103. title_特工之路.json — `sections[0].rows[0].special` (levels.special, override)

OLD:
```text
+1 特性（原文 p12：沒有能量池）
```
NEW:
```text
+1 特性（沒有能量池）
```

### 104. title_狙擊手.json — `sections[3].items[8].note` (skills.note, override)

OLD:
```text
特殊：本技能使用時其他目標不得使用反射動作（p122）；增幅 p123–p124
```
NEW:
```text
特殊：本技能使用時其他目標不得使用反射動作
```

### 105. title_獵人.json — `sections[2].items[3].note` (skills.note, generic)

OLD:
```text
增幅：每多消耗1點獸性，攻擊鑑定再增加1點附加成功，增幅上限爲稱號等級×2（p43）
```
NEW:
```text
增幅：每多消耗1點獸性，攻擊鑑定再增加1點附加成功，增幅上限爲稱號等級×2
```

### 106. title_琴絃師.json — `sections[3].items[1].action` (skills.action, generic)

OLD:
```text
被動（p71）
```
NEW:
```text
被動
```

### 107. title_琴絃師.json — `sections[3].items[5].action` (skills.action, generic)

OLD:
```text
被動（p116）
```
NEW:
```text
被動
```

### 108. title_皇家護衛.json — `sections[2].items[0].note` (skills.note, override)

OLD:
```text
本質：特異本質（p32）；本質：消耗品（p34，疑為分類）；特殊 p40 影片內雙倍點數
```
NEW:
```text
本質：特異本質；本質：消耗品；特殊：臨時契約可以在影片內支付雙倍的點數購買
```

### 109. title_皇家護衛.json — `sections[2].items[6].note` (skills.note, override)

OLD:
```text
效果含 p76 續句
```
NEW:
```text
null
```

### 110. title_皇家護衛.json — `sections[2].items[10].note` (skills.note, override)

OLD:
```text
被動 p116／主動效果 p117–p119
```
NEW:
```text
null
```

### 111. title_皇家護衛.json — `sections[2].items[11].note` (skills.note, override)

OLD:
```text
被動 p129／主動效果 p130–p131
```
NEW:
```text
null
```

### 112. title_皇家護衛.json — `sections[2].items[12].note` (skills.note, override)

OLD:
```text
被動 p141／主動效果 p142–p144
```
NEW:
```text
null
```

### 113. title_皇家護衛.json — `sections[2].items[13].note` (skills.note, override)

OLD:
```text
被動 p154／主動效果 p155–p156
```
NEW:
```text
null
```

### 114. title_皇家護衛.json — `sections[2].items[18].note` (skills.note, override)

OLD:
```text
效果含 p189 續句
```
NEW:
```text
null
```

### 115. title_皇家護衛.json — `sections[2].items[19].note` (skills.note, override)

OLD:
```text
效果含 p200 續句
```
NEW:
```text
null
```

### 116. title_皇家護衛.json — `sections[2].items[22].note` (skills.note, generic)

OLD:
```text
維持每輪 3 點綁定能量（p231）
```
NEW:
```text
維持每輪 3 點綁定能量
```

### 117. title_皇家護衛.json — `sections[2].items[23].note` (skills.note, override)

OLD:
```text
被動 p241–p242／主動 p243–p245
```
NEW:
```text
null
```

### 118. title_皇家護衛.json — `sections[2].items[24].note` (skills.note, override)

OLD:
```text
被動 p255／主動 p256–p257
```
NEW:
```text
null
```

### 119. title_皇家護衛.json — `sections[2].items[26].note` (skills.note, override)

OLD:
```text
被動 p277／主動 p278–p281
```
NEW:
```text
null
```

### 120. title_皇家護衛.json — `sections[2].items[27].note` (skills.note, override)

OLD:
```text
被動 p291／主動 p292–p294
```
NEW:
```text
null
```

### 121. title_皇牌機師ACE.json — `sections[3].items[9].action` (skills.action, override)

OLD:
```text
移動動作（原文 p135 誤作「動作：D+500」）
```
NEW:
```text
移動動作
```

### 122. title_福音傳道者.json — `sections[0].rows[0].special` (levels.special, override)

OLD:
```text
+1 特性（原文 p9：由於沒有能量池，額外獲得1個特性）
```
NEW:
```text
+1 特性（由於沒有能量池，額外獲得1個特性）
```

### 123. title_精血養劍術.json — `sections[1].rows[0].special` (levels.special, override)

OLD:
```text
+2 特性（原文 p8：分數翻倍再翻倍，額外獲得 2 個特性）
```
NEW:
```text
+2 特性（分數翻倍再翻倍，額外獲得 2 個特性）
```

### 124. title_結界師.json — `sections[3].items[0].note` (skills.note, override)

OLD:
```text
增幅：每提升 1 級可額外花費 2 點消耗提高體積上限（p78）；價見樹標題 p72
```
NEW:
```text
增幅：每提升 1 級可額外花費 2 點消耗提高體積上限
```

### 125. title_結界師.json — `sections[3].items[1].note` (skills.note, override)

OLD:
```text
特殊：擒抱檢定你無法因爲你的體積使對方獲得任何減值（p84）；價見樹標題 p72
```
NEW:
```text
特殊：擒抱檢定你無法因爲你的體積使對方獲得任何減值
```

### 126. title_結界師.json — `sections[3].items[2].note` (skills.note, override)

OLD:
```text
增幅 p91–p92；價見樹標題 p85
```
NEW:
```text
null
```

### 127. title_結界師.json — `sections[3].items[3].note` (skills.note, override)

OLD:
```text
價見樹標題 p85
```
NEW:
```text
null
```

### 128. title_結界師.json — `sections[3].items[4].note` (skills.note, override)

OLD:
```text
原文無「使用時間」欄；價見樹標題 p100
```
NEW:
```text
null
```

### 129. title_結界師.json — `sections[3].items[5].note` (skills.note, override)

OLD:
```text
延長規則 p109；增幅 p110；價見樹標題 p100
```
NEW:
```text
null
```

### 130. title_老兵傳奇.json — `sections[2].items[3].note` (skills.note, generic)

OLD:
```text
增幅：可額外支付不超過稱號等級*1點意志，每點再+3DP士氣與1附加成功（p59）
```
NEW:
```text
增幅：可額外支付不超過稱號等級*1點意志，每點再+3DP士氣與1附加成功
```

### 131. title_老惡棍.json — `sections[0].rows[0].special` (levels.special, override)

OLD:
```text
+1 特性（原文 p7：由於沒有能量池）
```
NEW:
```text
+1 特性（由於沒有能量池）
```

### 132. title_華山劍派.json — `sections[1].rows[0].special` (levels.special, override)

OLD:
```text
無（原文 p10「特殊：無。」）
```
NEW:
```text
無
```

### 133. title_華山劍派.json — `sections[1].rows[1].special` (levels.special, override)

OLD:
```text
無（原文 p22「特殊：無。」）
```
NEW:
```text
無
```

### 134. title_華山氣宗.json — `sections[2].items[0].note` (skills.note, generic)

OLD:
```text
增幅：額外支付X*4內力，命中再+2點純能量；X=傳奇感知與傳奇耐力取低（p26）
```
NEW:
```text
增幅：額外支付X*4內力，命中再+2點純能量；X=傳奇感知與傳奇耐力取低
```

### 135. title_華山氣宗.json — `sections[2].items[2].note` (skills.note, override)

OLD:
```text
p47 畫面說明：投出飛劍後閃身接劍攻擊
```
NEW:
```text
null
```

### 136. title_華山氣宗.json — `sections[2].items[3].effect` (skills.effect, generic)

OLD:
```text
選一方向進行近戰白刃攻擊，本次+8【破甲】；以自身為源點，對該方向寬2高2長=射程範圍內所有敵方造成等同檢定成功數的物理嚴重傷害，反射豁免。每殺死一名單位，攻擊檢定獲4DP無名加值，上限白刃技能等級*1點，持續2輪（p58）。
```
NEW:
```text
選一方向進行近戰白刃攻擊，本次+8【破甲】；以自身為源點，對該方向寬2高2長=射程範圍內所有敵方造成等同檢定成功數的物理嚴重傷害，反射豁免。每殺死一名單位，攻擊檢定獲4DP無名加值，上限白刃技能等級*1點，持續2輪。
```

### 137. title_華山氣宗.json — `sections[2].items[5].note` (skills.note, override)

OLD:
```text
原文三次／兩次混用（§7 #4）
```
NEW:
```text
null
```

### 138. title_華山氣宗.json — `sections[2].items[6].note` (skills.note, generic)

OLD:
```text
研發：54XP 破甲；12XP 擊飛（p89–p90）
```
NEW:
```text
研發：54XP 破甲；12XP 擊飛
```

### 139. title_華山氣宗.json — `sections[2].items[7].note` (skills.note, generic)

OLD:
```text
研發：20XP 外傷；31XP 力強；59XP 風凍（p101–p103）
```
NEW:
```text
研發：20XP 外傷；31XP 力強；59XP 風凍
```

### 140. title_詠唱師.json — `sections[1].rows[0].special` (levels.special, override)

OLD:
```text
+1 特性（原文 p11：無能量池）
```
NEW:
```text
+1 特性（無能量池）
```

### 141. title_超鏈者.json — `sections[3].items[0].note` (skills.note, generic)

OLD:
```text
研發：最高支線B時可付37XP，將上限改為沉着+電腦技能等級*2（p41）
```
NEW:
```text
研發：最高支線B時可付37XP，將上限改為沉着+電腦技能等級*2
```

### 142. title_醉拳大師.json — `sections[2].items[1].effect` (skills.effect, override)

OLD:
```text
被動 p43：倒地時可正常移動，基礎移動速度減半；效果 p44：倒地時立即起身並立即進行一次肉搏格擋，格擋防禦額外+4
```
NEW:
```text
被動：倒地時可正常移動，基礎移動速度減半；效果：倒地時立即起身並立即進行一次肉搏格擋，格擋防禦額外+4
```

### 143. title_醉拳大師.json — `sections[2].items[2].effect` (skills.effect, override)

OLD:
```text
被動 p53：免疫墜落傷害；效果 p54–p55：對目標近戰攻擊，視爲全力攻擊並獲得等同體積值的DP增強加值，攻擊後立即倒地；若具飛行能力且在空中，可立即墜落到地面並獲得飛行速度/100的DP增強加值
```
NEW:
```text
被動：免疫墜落傷害；效果：對目標近戰攻擊，視爲全力攻擊並獲得等同體積值的DP增強加值，攻擊後立即倒地；若具飛行能力且在空中，可立即墜落到地面並獲得飛行速度/100的DP增強加值
```

### 144. title_醉拳大師.json — `sections[2].items[3].effect` (skills.effect, generic)

OLD:
```text
習得後可在體內存儲酒液（每1體積與1傳奇耐力存1劑500ml）；使用時消耗1劑，對對方進行噴吐接觸攻擊（耐力+運動（噴吐），目標反射豁免）；成功則目標獲得差值浸酒、眩暈與目眩點數（強韌豁免）；火焰傷害可觸發浸酒轉燃燒等（p67–p69）
```
NEW:
```text
習得後可在體內存儲酒液（每1體積與1傳奇耐力存1劑500ml）；使用時消耗1劑，對對方進行噴吐接觸攻擊（耐力+運動（噴吐），目標反射豁免）；成功則目標獲得差值浸酒、眩暈與目眩點數（強韌豁免）；火焰傷害可觸發浸酒轉燃燒等
```

### 145. title_醉拳大師.json — `sections[2].items[6].effect` (skills.effect, override)

OLD:
```text
被動效果 p100：踢擊可如順勢斬連射，攻擊近戰觸及內多個敵人且不承受減值；效果 p101：將敵人擊退／擊飛後，消耗3點醉意與3點內力，選一名敵人追加一次近戰攻擊（不在觸及內可衝鋒，擊飛需跳躍檢定）
```
NEW:
```text
被動效果：踢擊可如順勢斬連射，攻擊近戰觸及內多個敵人且不承受減值；效果：將敵人擊退／擊飛後，消耗3點醉意與3點內力，選一名敵人追加一次近戰攻擊（不在觸及內可衝鋒，擊飛需跳躍檢定）
```

### 146. title_降龍十八掌.json — `sections[3].items[17].effect` (skills.effect, override)

OLD:
```text
p186 被動：天生武器傷害增加已習得招式數*1點；攻擊觸及+20米，獲本回合已施展招式次數*2附加成功與等額傷害上限；目標過 DC 為傷害值的強韌檢定，失敗則天生武器傷害部分提升1級
```
NEW:
```text
被動：天生武器傷害增加已習得招式數*1點；攻擊觸及+20米，獲本回合已施展招式次數*2附加成功與等額傷害上限；目標過 DC 為傷害值的強韌檢定，失敗則天生武器傷害部分提升1級
```

### 147. title_靈光波動拳.json — `sections[2].items[0].effect` (skills.effect, generic)

OLD:
```text
兩種用法：1. 標準動作全力攻擊，以靈力啓動檢定成功數作加值與減值；2. 整輪動作向前方45度錐形打出三個靈丸，複數靈力彈不視爲一次攻擊；各用法各有增幅（p33、p35）
```
NEW:
```text
兩種用法：1. 標準動作全力攻擊，以靈力啓動檢定成功數作加值與減值；2. 整輪動作向前方45度錐形打出三個靈丸，複數靈力彈不視爲一次攻擊；各用法各有增幅
```

### 148. title_靈魂同行者.json — `sections[3].items[3].effect` (skills.effect, generic)

OLD:
```text
依誓約身份：魔術師以敏捷+手上功夫對抗智力+神祕學，成功造成眩暈；歌奏者以操控+表達-演奏對抗感知+感受，成功造成迷情。 增幅：啓動DC每+1，敏捷+手上功夫或操控+表達-演奏檢定+1DP（p63）。
```
NEW:
```text
依誓約身份：魔術師以敏捷+手上功夫對抗智力+神祕學，成功造成眩暈；歌奏者以操控+表達-演奏對抗感知+感受，成功造成迷情。 增幅：啓動DC每+1，敏捷+手上功夫或操控+表達-演奏檢定+1DP。
```

### 149. title_青蓮劍歌.json — `sections[4].items[3].effect` (skills.effect, override)

OLD:
```text
p71 被動：以白刃代表達-書法，觀賞名家互動檢定獲2DP士氣；效果：近戰白刃攻擊獲表達-書法等級招式加值，命中刻詩句傷口，首次見者意志豁免DC=傷害值，失敗震懾1輪
```
NEW:
```text
被動：以白刃代表達-書法，觀賞名家互動檢定獲2DP士氣；效果：近戰白刃攻擊獲表達-書法等級招式加值，命中刻詩句傷口，首次見者意志豁免DC=傷害值，失敗震懾1輪
```

### 150. title_青蓮劍歌.json — `sections[4].items[5].effect` (skills.effect, override)

OLD:
```text
p93–p94 被動：以白刃代表達-繪畫、防禦獲傳奇風度*2偏斜加值；效果：本次格擋額外獲表達-丹青等級格擋加值
```
NEW:
```text
被動：以白刃代表達-繪畫、防禦獲傳奇風度*2偏斜加值；效果：本次格擋額外獲表達-丹青等級格擋加值
```

### 151. title_青蓮劍歌.json — `sections[4].items[6].effect` (skills.effect, override)

OLD:
```text
p99 被動：每習得一個上半闕技能，用「劍氣化碧」武器攻擊獲2DP修行加值；效果：選一已掌握主動招式（不含將進酒）施展一次（能耗翻倍＋額外5點意志力）不造成效果，記錄DP與附加成功變爲一朵劍氣蓮花（規格見§4）
```
NEW:
```text
被動：每習得一個上半闕技能，用「劍氣化碧」武器攻擊獲2DP修行加值；效果：選一已掌握主動招式（不含將進酒）施展一次（能耗翻倍＋額外5點意志力）不造成效果，記錄DP與附加成功變爲一朵劍氣蓮花（規格見附屬）
```

### 152. title_騎士路線.json — `sections[3].items[4].effect` (skills.effect, generic)

OLD:
```text
以移動動作消耗5點鬥氣，下一次攻擊獲得相當於傳奇力量與稱號等級之和的額外附加成功，直到進行一次攻擊（§7 #8）
```
NEW:
```text
以移動動作消耗5點鬥氣，下一次攻擊獲得相當於傳奇力量與稱號等級之和的額外附加成功，直到進行一次攻擊
```

### 153. title_鬥破蒼穹.json — `sections[3].items[0].effect` (skills.effect, override)

OLD:
```text
遠程肉搏攻擊，成功造成傷害時目標強韌對抗，失敗則朝你方向直線移動差值*1米並承受差值一半流血點數；p78 特例可吸取物品（額外支付鬥氣提升體積上限）
```
NEW:
```text
遠程肉搏攻擊，成功造成傷害時目標強韌對抗，失敗則朝你方向直線移動差值*1米並承受差值一半流血點數；特殊：可吸取物品（額外支付鬥氣提升體積上限）
```

### 154. title_鬥破蒼穹.json — `sections[3].items[1].effect` (skills.effect, override)

OLD:
```text
近戰肉搏攻擊，判斷多次攻擊減值時視作已先對其4次攻擊；命中額外造成3點純能量嚴重傷害；增幅 p89 每級可額外支付2點鬥氣再+1次並+1傷害
```
NEW:
```text
近戰肉搏攻擊，判斷多次攻擊減值時視作已先對其4次攻擊；命中額外造成3點純能量嚴重傷害；增幅：每級可額外支付2點鬥氣再+1次並+1傷害
```

### 155. title_鬥破蒼穹.json — `sections[3].items[2].effect` (skills.effect, override)

OLD:
```text
立刻移動一次，陸行速度提升一倍；持續內下一次近戰攻擊獲得4DP速度加值；研發 p100 至C級後可支付31XP研發，花反射動作5點鬥氣施展
```
NEW:
```text
立刻移動一次，陸行速度提升一倍；持續內下一次近戰攻擊獲得4DP速度加值；研發：至C級後可支付31XP研發，花反射動作5點鬥氣施展
```

### 156. title_鬥破蒼穹.json — `sections[3].items[8].effect` (skills.effect, override)

OLD:
```text
該次攻擊分別獲得9點【破甲】與【破魔】；增幅 p158 每級可額外支付1點鬥氣使破甲破魔各+1
```
NEW:
```text
該次攻擊分別獲得9點【破甲】與【破魔】；增幅：每級可額外支付1點鬥氣使破甲破魔各+1
```

### 157. title_鬥破蒼穹.json — `sections[3].items[9].effect` (skills.effect, override)

OLD:
```text
命中額外造成6點腐蝕嚴重傷害；增幅 p170 每級可額外支付2點鬥氣使腐蝕傷害+1
```
NEW:
```text
命中額外造成6點腐蝕嚴重傷害；增幅：每級可額外支付2點鬥氣使腐蝕傷害+1
```

### 158. title_鬥破蒼穹.json — `sections[3].items[10].effect` (skills.effect, override)

OLD:
```text
該次攻擊獲得15點【高速優勢】；增幅 p182 每級可額外支付1點鬥氣使高速優勢+2
```
NEW:
```text
該次攻擊獲得15點【高速優勢】；增幅：每級可額外支付1點鬥氣使高速優勢+2
```

### 159. title_鬥破蒼穹.json — `sections[3].items[12].effect` (skills.effect, override)

OLD:
```text
受到攻擊時施展，僅針對該次攻擊防禦獲得15點招式加值；增幅 p205 每級可額外支付3點鬥氣使防禦+3
```
NEW:
```text
受到攻擊時施展，僅針對該次攻擊防禦獲得15點招式加值；增幅：每級可額外支付3點鬥氣使防禦+3
```

### 160. title_鬼畜戰士.json — `sections[0].rows[0].special` (levels.special, override)

OLD:
```text
+1 特性（沒有能量池；原文 p5）
```
NEW:
```text
+1 特性（沒有能量池）
```

### 161. title_魔彈射手.json — `sections[3].items[0].text` (skills.text, override)

OLD:
```text
原文 p32「無」
```
NEW:
```text
null
```

### 162. title_魔彈射手.json — `sections[3].items[1].text` (skills.text, override)

OLD:
```text
原文 p44「無」
```
NEW:
```text
null
```

### 163. title_魔彈射手.json — `sections[3].items[2].text` (skills.text, override)

OLD:
```text
原文 p56「無」
```
NEW:
```text
null
```

### 164. title_魔彈射手.json — `sections[3].items[3].text` (skills.text, override)

OLD:
```text
原文 p68「無」
```
NEW:
```text
null
```

### 165. title_魔彈射手.json — `sections[3].items[4].text` (skills.text, override)

OLD:
```text
原文 p78「無」
```
NEW:
```text
null
```

### 166. title_魔彈射手.json — `sections[3].items[5].text` (skills.text, override)

OLD:
```text
原文 p88「無」
```
NEW:
```text
null
```

### 167. title_魔彈射手.json — `sections[3].items[6].text` (skills.text, override)

OLD:
```text
原文 p100「無」
```
NEW:
```text
null
```

### 168. title_魔法殺手.json — `sections[0].rows[0].special` (levels.special, override)

OLD:
```text
+1 特性（原文 p11：由於沒有能量池，額外獲得1個特性）
```
NEW:
```text
+1 特性（由於沒有能量池，額外獲得1個特性）
```

### 169. title_黑客.json — `sections[0].rows[0].special` (levels.special, override)

OLD:
```text
+1 特性（原文 p8：能量池：無）
```
NEW:
```text
+1 特性（能量池：無）
```

### 170. title_黑暗殺手.json — `sections[1].rows[0].special` (levels.special, override)

OLD:
```text
+1 特性（原文 p8：由於沒有能量池，額外獲得1個特性）
```
NEW:
```text
+1 特性（由於沒有能量池，額外獲得1個特性）
```

### 171. title_七曜魔法使.json — `sections[3].items[2].note` (skills.note, extra-override)

OLD:
```text
專業：變化；威力值：2；成分：姿勢，語言；關鍵字：【風】；升級／備註：原文未列升級；描述欄即效果
```
NEW:
```text
專業：變化；威力值：2；成分：姿勢，語言；關鍵字：【風】
```

### 172. title_刺客路線.json — `sections[2].items[5].note` (skills.note, extra-override)

OLD:
```text
名稱原文含空格
```
NEW:
```text
null
```

### 173. title_天霧辰明流.json — `sections[2].items[18].note` (skills.note, extra-override)

OLD:
```text
原文「效果：、」多一頓號
```
NEW:
```text
null
```

### 174. title_巫女_神祝.json — `sections[2].items[4].note` (skills.note, extra-override)

OLD:
```text
價格前綴 DD 原文如此；威力值：2；專業：詛咒；成分：語言，姿勢
```
NEW:
```text
威力值：2；專業：詛咒；成分：語言，姿勢
```

### 175. title_巫女_神祝.json — `sections[2].items[7].note` (skills.note, extra-override)

OLD:
```text
射程原文作「決心*1 0 米」；威力值：4；專業：詛咒；成分：語言，姿勢
```
NEW:
```text
威力值：4；專業：詛咒；成分：語言，姿勢
```

### 176. title_未來人.json — `sections[3].items[5].note` (skills.note, extra-override)

OLD:
```text
原文無獨立動作欄；依標題接續列
```
NEW:
```text
null
```

### 177. title_火藥聖者.json — `sections[3].items[1].note` (skills.note, extra-override)

OLD:
```text
價格原文「500」無前綴
```
NEW:
```text
null
```

### 178. title_獵人.json — `sections[2].items[0].note` (skills.note, extra-override)

OLD:
```text
原文重「佯 佯攻」
```
NEW:
```text
null
```

### 179. title_皇家護衛.json — `sections[2].items[25].note` (skills.note, extra-override)

OLD:
```text
原文無描述欄
```
NEW:
```text
null
```

### 180. title_靈魂奏者.json — `sections[2].items[3].cost` (skills.cost, extra-override)

OLD:
```text
1點意志力／無（原文兩列）
```
NEW:
```text
1點意志力／無
```

### 181. title_靈魂奏者.json — `sections[2].items[4].cost` (skills.cost, extra-override)

OLD:
```text
3點意志力／無（原文兩列）
```
NEW:
```text
3點意志力／無
```

### 182. title_鬼滅之刃.json — `sections[3].note` (options.note, extra-override)

OLD:
```text
D 級選定一項並獲得（互斥）。本稱號可反覆購買，每多買一次可再選一項未獲得的呼吸法（見原文）；多項呼吸法可同時啓動、修行加值可疊加。此頁勾選多項＝預覽已掌握的多個呼吸法（不含重複購買計價）。
```
NEW:
```text
D 級選定一項並獲得（互斥）。本稱號可反覆購買，每多買一次可再選一項未獲得的呼吸法；多項呼吸法可同時啓動、修行加值可疊加。此頁勾選多項＝預覽已掌握的多個呼吸法（不含重複購買計價）。
```

### 183. title_小刀使.json — `sections[3].items[5].note` (skills.note, extra-override)

OLD:
```text
原文禁止攀附主動能力
```
NEW:
```text
該次攻擊不可攀附任何主動能力
```

