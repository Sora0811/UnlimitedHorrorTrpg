# -*- coding: utf-8 -*-
"""Apply the player-visible internal-reference cleanup to data/title/*.json.

Safety model:
  * Only fields enumerated in _clean_internal_refs_scan.iter_player_fields are read/written.
  * Two-phase: dry-run writes a plan; --apply writes only after the plan is reviewed.
  * Explicit overrides (or small string replacements) assert the recorded original string.
"""
from __future__ import annotations

import argparse
import ast
import json
import re
from pathlib import Path

import _clean_internal_refs_scan as S

ROOT = S.ROOT
TITLE_DIR = S.TITLE_DIR
WORK_DIR = S.WORK_DIR

PAGE = r"p\d{1,3}(?:\s*[–—~-]\s*p?\d{1,3})?"
REF = rf"(?:原文\s*)?{PAGE}|§\s*\d+(?:\s*#\s*\d+)?"
PURE_REF_PAREN = re.compile(rf"\s*[（(]\s*(?:{REF})(?:\s*[、，,/／]\s*(?:{REF}))*\s*[）)]")


def rep(old: str, new: str = ""):
    def f(s: str) -> str:
        return s.replace(old, new)

    return f


def reps(*pairs):
    def f(s: str) -> str:
        for old, new in pairs:
            s = s.replace(old, new)
        return s

    return f


# Explicit rewrites for fields that contain a strict hit.  Value: new string / None (JSON null) / callable(old).
OVERRIDES: dict[tuple[str, str], object] = {
    # 300玩家：只移除原文異文括註，保留目標規則
    ("title_300玩家.json", "sections[4].items[10].target"): rep("（p159又作「見下」）"),
    ("title_300玩家.json", "sections[4].items[11].target"): rep("（p173又作「見下」）"),
    # levels rows special
    ("title_一拳超人.json", "sections[1].rows[0].special"): rep("（原文 p20：由於沒有能量池）", "（由於沒有能量池）"),
    ("title_兵聖.json", "sections[1].rows[0].special"): rep("（原文 p16：沒有能量池）", "（沒有能量池）"),
    ("title_劍舞者.json", "sections[0].rows[0].special"): rep("；原文 p11"),
    ("title_化妝師.json", "sections[1].rows[0].special"): rep("；原文 p10"),
    ("title_奇蹟劍士.json", "sections[0].rows[0].special"): rep("（原文 p8：沒有能量池）", "（沒有能量池）"),
    ("title_奇蹟劍士.json", "sections[0].rows[2].special"): rep("（原文 p22：開啓技能樹，額外減少一個特性）", "（開啓技能樹，額外減少一個特性）"),
    ("title_巫師路線.json", "sections[0].rows[0].special"): rep("（原文 p6：無技能樹）", "（無技能樹）"),
    ("title_巫師路線.json", "sections[0].rows[1].special"): rep("（原文 p14：無技能樹）", "（無技能樹）"),
    ("title_植物師.json", "sections[0].rows[0].special"): rep("；p6"),
    ("title_武僧路線.json", "sections[0].rows[0].special"): rep("（原文 p5：由於沒有技能樹，額外獲得 1 個特性）", "（由於沒有技能樹，額外獲得 1 個特性）"),
    ("title_武僧路線.json", "sections[0].rows[1].special"): "無",
    ("title_武僧路線.json", "sections[0].rows[2].special"): "無",
    ("title_死亡騎士.json", "sections[0].rows[0].special"): "無",
    ("title_死亡騎士.json", "sections[0].rows[1].special"): "無",
    ("title_死亡騎士.json", "sections[0].rows[2].special"): "無",
    ("title_死亡騎士.json", "sections[0].rows[3].special"): "無",
    ("title_漫遊槍手.json", "sections[1].rows[0].special"): rep("；原文 p11"),
    ("title_牧師路線.json", "sections[0].rows[0].special"): rep("（原文 p5：無技能樹）", "（無技能樹）"),
    ("title_牧師路線.json", "sections[0].rows[1].special"): rep("（原文 p12：無技能樹）", "（無技能樹）"),
    ("title_特工之路.json", "sections[0].rows[0].special"): rep("（原文 p12：沒有能量池）", "（沒有能量池）"),
    ("title_福音傳道者.json", "sections[0].rows[0].special"): rep("（原文 p9：由於沒有能量池，額外獲得1個特性）", "（由於沒有能量池，額外獲得1個特性）"),
    ("title_精血養劍術.json", "sections[1].rows[0].special"): rep("（原文 p8：分數翻倍再翻倍，額外獲得 2 個特性）", "（分數翻倍再翻倍，額外獲得 2 個特性）"),
    ("title_老惡棍.json", "sections[0].rows[0].special"): rep("（原文 p7：由於沒有能量池）", "（由於沒有能量池）"),
    ("title_華山劍派.json", "sections[1].rows[0].special"): rep("（原文 p10「特殊：無。」）"),
    ("title_華山劍派.json", "sections[1].rows[1].special"): rep("（原文 p22「特殊：無。」）"),
    ("title_詠唱師.json", "sections[1].rows[0].special"): rep("（原文 p11：無能量池）", "（無能量池）"),
    ("title_鬼畜戰士.json", "sections[0].rows[0].special"): rep("；原文 p5"),
    ("title_魔法殺手.json", "sections[0].rows[0].special"): rep("（原文 p11：由於沒有能量池，額外獲得1個特性）", "（由於沒有能量池，額外獲得1個特性）"),
    ("title_黑客.json", "sections[0].rows[0].special"): rep("（原文 p8：能量池：無）", "（能量池：無）"),
    ("title_黑暗殺手.json", "sections[1].rows[0].special"): rep("（原文 p8：由於沒有能量池，額外獲得1個特性）", "（由於沒有能量池，額外獲得1個特性）"),
    # skills.action / duration
    ("title_信息員.json", "sections[4].items[14].duration"): rep("（原文 p201 作「效果：立即」）"),
    ("title_煉氣士.json", "sections[2].items[0].action"): "被動",
    ("title_皇牌機師ACE.json", "sections[3].items[9].action"): rep("（原文 p135 誤作「動作：D+500」）"),
    # skills.note：純粹內部備註 → null
    ("title_亞馬遜.json", "sections[2].items[4].note"): "X為目標數；增幅：1意志可無需動作",
    ("title_亞馬遜.json", "sections[2].items[10].note"): None,
    ("title_人民英雄.json", "sections[4].items[2].note"): None,
    ("title_天霧辰明流.json", "sections[2].items[5].note"): None,
    ("title_天霧辰明流.json", "sections[2].items[7].note"): None,
    ("title_天霧辰明流.json", "sections[2].items[9].note"): None,
    ("title_天霧辰明流.json", "sections[2].items[10].note"): None,
    ("title_天霧辰明流.json", "sections[2].items[16].note"): None,
    ("title_天霧辰明流.json", "sections[2].items[17].note"): None,
    ("title_小刀使.json", "sections[3].items[1].note"): None,
    ("title_幻獸騎士.json", "sections[3].items[2].note"): None,
    ("title_幻獸騎士.json", "sections[3].items[3].note"): None,
    ("title_未來人.json", "sections[3].items[0].note"): "每個 D+500 或 8XP、每個僅限 1 次",
    ("title_未來人.json", "sections[3].items[7].note"): "B 級 每個 B+2000",
    ("title_桃花舞.json", "sections[4].items[0].note"): rep("武器屬性見 p27–p31；"),
    ("title_桃花舞.json", "sections[4].items[12].note"): rep("p174 為大陣虛影的畫面描述；p168 等詳見效果；"),
    ("title_火藥聖者.json", "sections[3].items[0].note"): "升級：支付8XP進行研發",
    ("title_狙擊手.json", "sections[3].items[8].note"): "特殊：本技能使用時其他目標不得使用反射動作",
    ("title_皇家護衛.json", "sections[2].items[0].note"): "本質：特異本質；本質：消耗品；特殊：臨時契約可以在影片內支付雙倍的點數購買",
    ("title_皇家護衛.json", "sections[2].items[6].note"): None,
    ("title_皇家護衛.json", "sections[2].items[10].note"): None,
    ("title_皇家護衛.json", "sections[2].items[11].note"): None,
    ("title_皇家護衛.json", "sections[2].items[12].note"): None,
    ("title_皇家護衛.json", "sections[2].items[13].note"): None,
    ("title_皇家護衛.json", "sections[2].items[18].note"): None,
    ("title_皇家護衛.json", "sections[2].items[19].note"): None,
    ("title_皇家護衛.json", "sections[2].items[23].note"): None,
    ("title_皇家護衛.json", "sections[2].items[24].note"): None,
    ("title_皇家護衛.json", "sections[2].items[26].note"): None,
    ("title_皇家護衛.json", "sections[2].items[27].note"): None,
    ("title_結界師.json", "sections[3].items[0].note"): "增幅：每提升 1 級可額外花費 2 點消耗提高體積上限",
    ("title_結界師.json", "sections[3].items[1].note"): "特殊：擒抱檢定你無法因爲你的體積使對方獲得任何減值",
    ("title_結界師.json", "sections[3].items[2].note"): None,
    ("title_結界師.json", "sections[3].items[3].note"): None,
    ("title_結界師.json", "sections[3].items[4].note"): None,
    ("title_結界師.json", "sections[3].items[5].note"): None,
    ("title_華山氣宗.json", "sections[2].items[2].note"): None,
    ("title_華山氣宗.json", "sections[2].items[5].note"): None,
    # skills.text：整欄只有頁碼 → 回原文補描述；原文「無」→ null
    ("title_小刀使.json", "sections[3].items[0].text"): "你全身放鬆，看似隨意的閃躲，然而卻沒有人能擊中你，而少數可能命中的攻擊也被你用匕首一一架開。",
    ("title_小刀使.json", "sections[3].items[1].text"): "你的精神與肉體合二爲一，令你能夠比敵人更快的行動。",
    ("title_小刀使.json", "sections[3].items[2].text"): "對於小刀這種既短小又沒有什麼傷害力的武器來說，必須準確的命中要害才能快速解決戰鬥。而只要發現了弱點，只要一擊就能將目標重創。",
    ("title_小刀使.json", "sections[3].items[3].text"): "你就如同對方身上的影子，無論他怎麼逃避，也始終無法躲開你。",
    ("title_小刀使.json", "sections[3].items[4].text"): "你的意志彷彿超越了時間的限制，令你能夠更快、更快的作出更多行動。",
    ("title_小刀使.json", "sections[3].items[5].text"): None,
    ("title_殘暴馭手.json", "sections[2].items[4].text"): (
        "你的左手出現了一個封印，這個封印代表了你與你坐騎鏈接在一起的決心！\n\n"
        "你或者你的坐騎現在獲得任何臨時性質的增益效果時，另一個共享這些增益效果。如同圓桌騎士的神賜坐騎一般，但是這個效果是雙向的。\n\n"
        "一般而言，這些BUFF都不能是以自身爲目標的，比如戰鬥之歌，狼人變身。\n\n"
        "一般而言，這些BUFF都是臨時性質的，若持續時間爲一場景或者一場恐怖片，甚至N/A，雖然他們也有持續時間，但是並不視爲臨時效果。\n\n"
        "一般而言，若你由於開啓了某種能力臨時獲得了某些加值，或者能力，這些也無法共享。如：基因鎖。\n\n"
        "一般而言，修行加值，內在加值，器械加值，無法疊加。這包括裝備，毒品，稱號，血統等增幅效果無法共享。\n\n"
        "一般而言，這些BUFF都不能是以目標有限制的，比如召喚物專用等。\n\n"
        "你與你的坐騎針對同一個效果無法重複計算。例：你獲得了5點屬性，然後你的坐騎由於你獲得了5點屬性而獲得了1點屬性，這是一個臨時的效果，但是這1點屬性你不會再次獲得。\n\n"
        "同時你與你的坐騎之間建立B級心靈鏈接，感官爲視覺。\n\n"
        "並且你現在可以將你的坐騎存放在封印中，封印中自動提供給充足的水和食物，以及自動清理糞便。你可以以一個整輪動作呼喚你的坐騎現身，將坐騎再次放回封印也是一個整輪動作。"
    ),
    ("title_魔彈射手.json", "sections[3].items[0].text"): None,
    ("title_魔彈射手.json", "sections[3].items[1].text"): None,
    ("title_魔彈射手.json", "sections[3].items[2].text"): None,
    ("title_魔彈射手.json", "sections[3].items[3].text"): None,
    ("title_魔彈射手.json", "sections[3].items[4].text"): None,
    ("title_魔彈射手.json", "sections[3].items[5].text"): None,
    ("title_魔彈射手.json", "sections[3].items[6].text"): None,
    # skills.effect：保留規則文字，只移除頁碼／§ 指標
    ("title_刀藤流.json", "sections[3].items[3].effect"): rep("；p52 有研發"),
    ("title_塵埃劍典.json", "sections[3].items[0].effect"): rep("增幅 p21 每額外", "增幅：每額外"),
    ("title_塵埃劍典.json", "sections[3].items[9].effect"): reps(("被動 p103：", "被動："), ("效果 p104：", "效果：")),
    ("title_忍者.json", "sections[4].items[0].effect"): rep("增幅 p71 每點", "增幅：每點"),
    ("title_忍者.json", "sections[4].items[6].effect"): rep("升級 p132 至A級", "升級至A級"),
    ("title_忍者.json", "sections[4].items[9].effect"): rep("被動 p158：", "被動："),
    ("title_新格拳_颶風拳斗士.json", "sections[3].items[0].effect"): rep("；C／B／A 級範圍與能耗提升見 p54–p56"),
    ("title_新格拳_颶風拳斗士.json", "sections[3].items[4].effect"): rep("；增幅見p97"),
    ("title_新格拳_颶風拳斗士.json", "sections[3].items[7].effect"): rep("；增幅見p127"),
    ("title_新格拳_颶風拳斗士.json", "sections[3].items[8].effect"): rep("；增幅見p144"),
    ("title_新格拳_颶風拳斗士.json", "sections[3].items[9].effect"): rep("；特殊冷卻見p157"),
    ("title_新格拳_颶風拳斗士.json", "sections[3].items[10].effect"): rep("；增幅見p170"),
    ("title_新格拳_颶風拳斗士.json", "sections[3].items[15].effect"): rep("；特殊見p217、增幅p218"),
    ("title_新格拳_颶風拳斗士.json", "sections[3].items[18].effect"): rep("；特殊見p251"),
    ("title_新格拳_颶風拳斗士.json", "sections[3].items[19].effect"): rep("；特殊見p263–p266"),
    ("title_死靈牧者.json", "sections[3].items[1].effect"): "若範圍內有屍體，修復並喚醒，以「被喚醒的屍體」的數值替換；可共享視野／心靈鏈接，同時存在數=操控附加+1，永久；超出操控值*1米化灰；可用自由動作消解。",
    ("title_死靈牧者.json", "sections[3].items[1].note"): "升級：至C／B／A；價依序 D+500／C+1000／B+2000；專業：死靈；威力值：2；成分：姿勢，語言",
    ("title_死靈牧者.json", "sections[3].items[6].note"): "專業：死靈；威力值：6；成分：姿勢，語言",
    ("title_死靈牧者.json", "sections[3].items[10].effect"): "召喚一隻僕幽靈（屬性見附屬）；同時最多智力附加成功/隻，超過則第一隻消失；當回合可立即行動，之後共享先攻；心靈共享。",
    ("title_死靈牧者.json", "sections[3].items[10].note"): "專業：死靈；威力值：10；成分：姿勢，語言",
    ("title_炸彈支配者.json", "sections[4].items[26].effect"): rep("；p150 特殊：", "；特殊："),
    ("title_無雙將.json", "sections[2].items[1].effect"): rep("；p66 增幅每級稱號", "；增幅：每級稱號"),
    ("title_無雙將.json", "sections[2].items[2].effect"): rep("；p81 特殊可冥想改選項", "；特殊：可冥想改選項"),
    ("title_無雙將.json", "sections[2].items[3].effect"): rep("；p92 特殊：", "；特殊："),
    ("title_無雙將.json", "sections[2].items[4].effect"): rep("；p97 特殊：", "；特殊："),
    ("title_無雙將.json", "sections[2].items[6].effect"): reps(("p115 被動：", "被動："), ("；p117 增幅每額外", "；增幅：每額外")),
    ("title_無雙將.json", "sections[2].items[7].effect"): rep("；p128 增幅每額外", "；增幅：每額外"),
    ("title_牛仔.json", "sections[3].items[3].effect"): rep("；多段規則見 p53–p59"),
    ("title_牛仔.json", "sections[3].items[4].effect"): reps(
        ("（脫離、傳送、距離與第三方強制移動規則見 p72–p78）", "（脫離、傳送、距離與第三方強制移動規則）"),
        ("；p79 有12XP研發", "；有12XP研發"),
    ),
    ("title_醉拳大師.json", "sections[2].items[1].effect"): reps(("被動 p43：", "被動："), ("效果 p44：", "效果：")),
    ("title_醉拳大師.json", "sections[2].items[2].effect"): reps(("被動 p53：", "被動："), ("效果 p54–p55：", "效果：")),
    ("title_醉拳大師.json", "sections[2].items[6].effect"): reps(("被動效果 p100：", "被動效果："), ("效果 p101：", "效果：")),
    ("title_降龍十八掌.json", "sections[3].items[17].effect"): rep("p186 被動：", "被動："),
    ("title_青蓮劍歌.json", "sections[4].items[3].effect"): rep("p71 被動：", "被動："),
    ("title_青蓮劍歌.json", "sections[4].items[5].effect"): rep("p93–p94 被動：", "被動："),
    ("title_青蓮劍歌.json", "sections[4].items[6].effect"): reps(("p99 被動：", "被動："), ("（規格見§4）", "（規格見附屬）")),
    ("title_鬥破蒼穹.json", "sections[3].items[0].effect"): rep("；p78 特例可吸取物品", "；特殊：可吸取物品"),
    ("title_鬥破蒼穹.json", "sections[3].items[1].effect"): rep("增幅 p89 每級", "增幅：每級"),
    ("title_鬥破蒼穹.json", "sections[3].items[2].effect"): rep("研發 p100 至C級後", "研發：至C級後"),
    ("title_鬥破蒼穹.json", "sections[3].items[8].effect"): rep("增幅 p158 每級", "增幅：每級"),
    ("title_鬥破蒼穹.json", "sections[3].items[9].effect"): rep("增幅 p170 每級", "增幅：每級"),
    ("title_鬥破蒼穹.json", "sections[3].items[10].effect"): rep("增幅 p182 每級", "增幅：每級"),
    ("title_鬥破蒼穹.json", "sections[3].items[12].effect"): rep("增幅 p205 每級", "增幅：每級"),
}

# Legitimate rule text that the mechanical regex false-positives on (DR10/魔法).
WHITELIST = {
    ("title_薩滿祭司.json", "sections[4].items[53].effect"),
    ("title_薩滿祭司.json", "sections[4].items[54].effect"),
}

# Internal-meta notes that do not contain the page/§ tokens from the strict regex but are
# clearly conversion/QA remarks.  Values: (expected_old, new, key_label).
EXTRA_OVERRIDES: dict[tuple[str, str], tuple[str, object, str]] = {
    ("title_七曜魔法使.json", "sections[3].items[2].note"): (
        "專業：變化；威力值：2；成分：姿勢，語言；關鍵字：【風】；升級／備註：原文未列升級；描述欄即效果",
        "專業：變化；威力值：2；成分：姿勢，語言；關鍵字：【風】",
        "skills.note",
    ),
    ("title_刺客路線.json", "sections[2].items[5].note"): ("名稱原文含空格", None, "skills.note"),
    ("title_天霧辰明流.json", "sections[2].items[18].note"): ("原文「效果：、」多一頓號", None, "skills.note"),
    ("title_巫女_神祝.json", "sections[2].items[4].note"): (
        "價格前綴 DD 原文如此；威力值：2；專業：詛咒；成分：語言，姿勢",
        "威力值：2；專業：詛咒；成分：語言，姿勢",
        "skills.note",
    ),
    ("title_巫女_神祝.json", "sections[2].items[7].note"): (
        "射程原文作「決心*1 0 米」；威力值：4；專業：詛咒；成分：語言，姿勢",
        "威力值：4；專業：詛咒；成分：語言，姿勢",
        "skills.note",
    ),
    ("title_未來人.json", "sections[3].items[5].note"): ("原文無獨立動作欄；依標題接續列", None, "skills.note"),
    ("title_火藥聖者.json", "sections[3].items[1].note"): ("價格原文「500」無前綴", None, "skills.note"),
    ("title_獵人.json", "sections[2].items[0].note"): ("原文重「佯 佯攻」", None, "skills.note"),
    ("title_皇家護衛.json", "sections[2].items[25].note"): ("原文無描述欄", None, "skills.note"),
    ("title_靈魂奏者.json", "sections[2].items[3].cost"): ("1點意志力／無（原文兩列）", rep("（原文兩列）"), "skills.cost"),
    ("title_靈魂奏者.json", "sections[2].items[4].cost"): ("3點意志力／無（原文兩列）", rep("（原文兩列）"), "skills.cost"),
    ("title_鬼滅之刃.json", "sections[3].note"): (
        "D 級選定一項並獲得（互斥）。本稱號可反覆購買，每多買一次可再選一項未獲得的呼吸法（見原文）；多項呼吸法可同時啓動、修行加值可疊加。此頁勾選多項＝預覽已掌握的多個呼吸法（不含重複購買計價）。",
        rep("（見原文）"),
        "options.note",
    ),
    ("title_小刀使.json", "sections[3].items[5].note"): (
        "原文禁止攀附主動能力",
        "該次攻擊不可攀附任何主動能力",
        "skills.note",
    ),
}


def generic_clean(value: str) -> str:
    out = PURE_REF_PAREN.sub("", value)
    out = re.sub(r"[ \t]+([，。；、：:）)])", r"\1", out)
    out = re.sub(r"([（(])[ \t]+", r"\1", out)
    out = re.sub(r"[ \t]{2,}", " ", out)
    return out.strip()


def load_before():
    p = WORK_DIR / "_clean_internal_refs_before.json"
    return json.loads(p.read_text(encoding="utf-8"))


def path_tokens(path: str):
    tokens = []
    pos = 0
    while pos < len(path):
        ch = path[pos]
        if ch == ".":
            pos += 1
            continue
        if ch == "[":
            end = path.index("]", pos)
            inside = path[pos + 1 : end]
            tokens.append(ast.literal_eval(inside) if inside[:1] in ("'", '"') else int(inside))
            pos = end + 1
            continue
        m = re.match(r"[A-Za-z_][A-Za-z0-9_]*", path[pos:])
        if not m:
            raise ValueError(f"cannot parse path at {pos}: {path!r}")
        tokens.append(m.group(0))
        pos += len(m.group(0))
    return tokens


def set_at_path(doc, path: str, value):
    tokens = path_tokens(path)
    parent = doc
    for t in tokens[:-1]:
        parent = parent[t]
    parent[tokens[-1]] = value


def get_at_path(doc, path: str):
    cur = doc
    for t in path_tokens(path):
        cur = cur[t]
    return cur


def eval_new(spec, old):
    return spec(old) if callable(spec) else spec


def build_plan():
    before = load_before()
    entries = before["entries"]
    baseline = {(e["file"], e["path"]): e["value"] for e in entries}
    changes = []
    leftovers = []
    whitelisted = []
    used_overrides = set()
    for fp in sorted(TITLE_DIR.glob("title_*.json")):
        doc = json.loads(fp.read_text(encoding="utf-8"))
        for key, path, val in S.iter_player_fields(doc):
            if not isinstance(val, str) or not S.STRICT_RE.search(val):
                continue
            k = (fp.name, path)
            if k not in baseline:
                raise SystemExit(f"new hit not in baseline: {k}: {val!r}")
            if baseline[k] != val:
                raise SystemExit(f"baseline mismatch for {k}:\n  baseline={baseline[k]!r}\n  current ={val!r}")
            if k in OVERRIDES:
                new = eval_new(OVERRIDES[k], val)
                used_overrides.add(k)
                how = "override"
            elif k in WHITELIST:
                whitelisted.append({"file": fp.name, "path": path, "key": key, "value": val})
                continue
            else:
                new = generic_clean(val)
                how = "generic"
            if new is not None and S.STRICT_RE.search(new):
                leftovers.append({"file": fp.name, "path": path, "key": key, "value": new, "stage": "after"})
            elif new is None or new != val:
                changes.append({"file": fp.name, "path": path, "key": key, "how": how, "old": val, "new": new})
    for (fname, path), (expected_old, spec, key) in EXTRA_OVERRIDES.items():
        fp = TITLE_DIR / fname
        doc = json.loads(fp.read_text(encoding="utf-8"))
        cur = get_at_path(doc, path)
        if cur != expected_old:
            raise SystemExit(f"extra override mismatch {fname} {path}:\n  expected={expected_old!r}\n  current ={cur!r}")
        new = eval_new(spec, cur)
        if new is not None and S.STRICT_RE.search(new):
            leftovers.append({"file": fname, "path": path, "key": key, "value": new, "stage": "extra-after"})
        changes.append({"file": fname, "path": path, "key": key, "how": "extra-override", "old": cur, "new": new})
    unused = sorted(set(OVERRIDES) - used_overrides)
    return {
        "changes": changes,
        "leftovers": leftovers,
        "whitelisted": whitelisted,
        "unused_overrides": unused,
    }


def write_plan(plan):
    (WORK_DIR / "_clean_internal_refs_plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Cleanup plan (dry run)",
        "",
        f"- fields to change: {len(plan['changes'])}",
        f"- files to change: {len({c['file'] for c in plan['changes']})}",
        f"- whitelisted false positives: {len(plan['whitelisted'])}",
        f"- fields with strict hits still remaining after planned cleanup: {len(plan['leftovers'])}",
        f"- unused overrides: {len(plan['unused_overrides'])}",
        "",
    ]
    if plan["unused_overrides"]:
        lines += ["## Unused overrides", ""]
        for f, p in plan["unused_overrides"]:
            lines.append(f"- {f} `{p}`")
        lines.append("")
    if plan["whitelisted"]:
        lines += ["## Whitelisted (legitimate rule text)", ""]
        for e in plan["whitelisted"]:
            lines.append(f"- {e['file']} `{e['path']}`: {e['value']!r} contains rule stat 'DR10/魔法'")
        lines.append("")
    lines += ["## Remaining strict hits", ""]
    for e in plan["leftovers"]:
        lines += [f"- {e['file']} `{e['path']}`: {e['value']!r}"]
    lines += ["", "## Planned changes", ""]
    for i, c in enumerate(plan["changes"], 1):
        lines += [
            f"### {i}. {c['file']} — `{c['path']}` ({c['key']}, {c['how']})",
            "",
            "OLD:",
            "```text",
            str(c["old"]),
            "```",
            "NEW:",
            "```text",
            str(c["new"]) if c["new"] is not None else "null",
            "```",
            "",
        ]
    (WORK_DIR / "_clean_internal_refs_plan.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def apply_plan(plan):
    by_file = {}
    for c in plan["changes"]:
        by_file.setdefault(c["file"], []).append(c)
    for fname, changes in by_file.items():
        fp = TITLE_DIR / fname
        doc = json.loads(fp.read_text(encoding="utf-8"))
        for c in changes:
            if get_at_path(doc, c["path"]) != c["old"]:
                raise SystemExit(f"apply mismatch {fname} {c['path']}")
            set_at_path(doc, c["path"], c["new"])
        fp.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("wrote", fname)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    plan = build_plan()
    write_plan(plan)
    print(json.dumps({k: len(v) for k, v in plan.items()}, ensure_ascii=False))
    print("plan:", WORK_DIR / "_clean_internal_refs_plan.md")
    if args.apply:
        if plan["leftovers"] or plan["unused_overrides"]:
            raise SystemExit("refusing to apply: leftovers/unused overrides present")
        apply_plan(plan)


if __name__ == "__main__":
    main()
