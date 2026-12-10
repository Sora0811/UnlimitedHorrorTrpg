import json
import pathlib

rows = json.loads(pathlib.Path("work/experiment/v6/verify.json").read_text(encoding="utf-8"))
lines = []
for r in sorted(rows, key=lambda x: -x["src_chars"]):
    lines.append(
        "{name} src={s} out={o} miss={m} extra={e} h={h1}/{h2}/{h3}/{h4} nofield={nf} map={mp}".format(
            name=r["name"], s=r["src_chars"], o=r["out_chars"], m=r["missing"], e=r["extra"],
            h1=r["h1"], h2=r["h2"], h3=r["h3"], h4=r["h4"], nf=r["h2_no_field"], mp=r["has_map"],
        )
    )
pathlib.Path("work/experiment/v6/_verify_report.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("pages", len(rows))
