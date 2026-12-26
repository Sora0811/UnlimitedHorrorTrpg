# -*- coding: utf-8 -*-
"""T2：為 6 個分支型稱號的 levels rows 加入 schools（分支可選技能樹）。

依原文判定；只改 levels rows 的 schools，不動其他欄位與 skills。
"""
import json
import io

ROOT = r"D:\Codex\UHTRPG rulebook"

MAP = {
    "戰士": {
        # D 開 D/C 本樹 + D 通用；C 開 B 本樹 + C 通用 + 另一路線 D 級樹
        "防護戰": ["戰士通用技能樹", "防護戰技能樹", "武器戰技能樹"],
        "武器戰": ["戰士通用技能樹", "武器戰技能樹", "狂暴戰技能樹"],
        "狂暴戰": ["戰士通用技能樹", "狂暴戰技能樹", "防護戰技能樹"],
    },
    "聖騎士": {
        # 原文僅優勢 +1／劣勢 -1 訓練等級，未禁止任何一系；通用亦可學
        "皇冠雄獅": ["通用技能樹", "守護系", "祝福系", "狂熱系"],
        "薔薇十字": ["通用技能樹", "守護系", "祝福系", "狂熱系"],
        "白銀之手": ["通用技能樹", "守護系", "祝福系", "狂熱系"],
    },
    "薩滿祭司": {
        # D 開 D/C 本系 + D 通用；C 開 B 本系 + C 通用 + 另一系 D 級樹
        "元素信徒": ["通用技能樹", "元素系技能樹", "增強系技能樹"],
        "野外獵者": ["通用技能樹", "增強系技能樹", "恢復系技能樹"],
        "元素醫者": ["通用技能樹", "恢復系技能樹", "元素系技能樹"],
    },
    "術士": {
        # 天賦三選一，各系只能購買所選天賦對應法術；通用法術另可購買
        "痛苦系": ["共通", "痛苦系"],
        "惡魔系": ["共通", "惡魔系"],
        "毀滅系": ["共通", "毀滅系"],
    },
    "靈魂觸發者": {
        # 七風格 7 選 1 且不可更改，只能學本風格魂技
        "刀鋒": ["刀鋒"],
        "戰刀": ["戰刀"],
        "撞針": ["撞針"],
        "權杖": ["權杖"],
        "加農": ["加農"],
        "大鐮": ["大鐮"],
        "戰斧": ["戰斧"],
    },
    # CO指揮官：無 skills section，不改。
}


def main():
    for name, branch_map in MAP.items():
        path = f"{ROOT}/data/title/title_{name}.json"
        raw = io.open(path, "rb").read().decode("utf-8")
        data = json.loads(raw)
        skill_branches = set()
        for sec in data.get("sections", []):
            if sec.get("kind") == "skills":
                for it in sec.get("items", []):
                    b = it.get("branch")
                    if b:
                        skill_branches.add(b)
        # 驗證 mapping 的每個 school 都存在
        for br, schools in branch_map.items():
            for s in schools:
                assert s in skill_branches, f"{name}: school {s!r} not in skills branches"
        changed = 0
        for sec in data.get("sections", []):
            if sec.get("kind") != "levels":
                continue
            for row in sec.get("rows", []):
                br = row.get("branch")
                if not br:
                    continue
                assert br in branch_map, f"{name}: unmapped branch {br!r}"
                schools = branch_map[br]
                # 冪等：已存在且相同則不改
                if row.get("schools") != schools:
                    row["schools"] = list(schools)
                    changed += 1
        out = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n")
        if raw.endswith("\r\n"):
            out += "\r\n"
        io.open(path, "wb").write(out.encode("utf-8"))
        print(f"{name}: updated rows={changed}, skill branches={sorted(skill_branches)}")


if __name__ == "__main__":
    main()
