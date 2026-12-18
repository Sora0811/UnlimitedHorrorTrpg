from pathlib import Path
reg=Path(r"D:\Codex\UHTRPG rulebook\work\experiment\v6\reg")
for p in [reg/"title_靈魂觸發者.md", reg.parent/"_agent4_title80/gen_soul.py"]:
    s=p.read_text(encoding="utf-8").replace("p48–p628","p48–p616")
    p.write_text(s,encoding="utf-8")
print("fixed")
