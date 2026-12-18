import re
from pathlib import Path
names=["靈魂觸發者","植物師","死靈牧者","七曜魔法使","靈魂同行者","亞馬遜","唐門","華山氣宗","老兵傳奇","超鏈者","未來人","靈魂奏者","先祖傳承","西鬥月拳"]
for name in names:
    s=(Path(r"D:\Codex\UHTRPG rulebook\work\experiment\v6\reg")/f"title_{name}.md").read_text(encoding="utf-8")
    sec=s[s.find("## 7."):s.find("## 8.")]
    rows=[l for l in sec.split("\n") if l.startswith("|")][2:]
    n=len(rows)
    refs=sorted(set(int(x) for x in re.findall(r"§7\s*#(\d+)", s)))
    bad=[x for x in refs if x<1 or x>n]
    # notes bullets labels
    labels=sorted(set(int(x) for x in re.findall(r"(?m)^- #(\d+)：", sec)))
    missing=[x for x in range(1,n+1) if x not in labels]
    extra=[x for x in labels if x>n]
    print(f"{name}: rows={n} refs={refs} badrefs={bad} note_labels={labels} missing_labels={missing} extra={extra}")
