# -*- coding: utf-8 -*-
"""Extract readable text from the book's original HTML pages for verification."""
import argparse
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def html_to_text(raw: str) -> str:
    raw = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", "", raw)
    raw = re.sub(r"(?i)<br\s*/?>", "\n", raw)
    raw = re.sub(r"(?i)</(p|div|tr|li|h\d|td|th)>", "\n", raw)
    raw = re.sub(r"(?i)<(p|div|tr|li|h\d)\b[^>]*>", "\n", raw)
    raw = re.sub(r"(?s)<[^>]+>", "", raw)
    raw = html.unescape(raw)
    raw = raw.replace("\xa0", " ").replace("\u3000", " ")
    lines = []
    for line in raw.splitlines():
        line = re.sub(r"[ \t\r]+", " ", line).strip()
        if line:
            lines.append(line)
    # collapse duplicate blank-ish lines
    out = []
    for line in lines:
        if out and out[-1] == line:
            continue
        out.append(line)
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("title", help="title name (without title_ prefix)")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    base = ROOT / "Resource" / "資源"
    matches = sorted(base.rglob(args.title) if base.exists() else [])
    # rglob above matches files/dirs named title; prefer directories with index.html
    candidates = [p for p in matches if p.is_dir() and (p / "index.html").exists()]
    if not candidates:
        # known category paths fallback: search any index.html with matching title element
        hits = []
        for p in sorted(base.rglob("index.html")):
            head = p.read_text(encoding="utf-8", errors="ignore")[:2000]
            if f"<title>{args.title}</title>" in head:
                hits.append(p.parent)
        candidates = hits
    if not candidates:
        raise SystemExit(f"no original HTML for {args.title}")
    src = candidates[0] / "index.html"
    text = html_to_text(src.read_text(encoding="utf-8", errors="ignore"))
    out_dir = ROOT / "work" / "rules-research" / "_clean_internal_refs_refs"
    out_dir.mkdir(exist_ok=True)
    out = Path(args.out) if args.out else out_dir / f"{args.title}.txt"
    out.write_text(text + "\n", encoding="utf-8")
    print("source", src)
    print("wrote", out, "lines", len(text.splitlines()))


if __name__ == "__main__":
    main()
