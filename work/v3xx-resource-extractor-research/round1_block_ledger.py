from __future__ import annotations
import argparse
import hashlib
import html
import json
import re
from html.parser import HTMLParser
from pathlib import Path

PARSER_VERSION = "0.1.0"
COMMIT = "00184f92aa9157541169da607c647474287fb61a"
SOURCE_URL = "https://github.com/qwe17283991/UHTrpg326/blob/00184f92aa9157541169da607c647474287fb61a/D%E7%B4%9A%E8%BC%94%E5%8A%A9%E7%89%A9%E5%93%81.htm"
BLOCK_TAGS = {"p", "div", "h1", "h2", "h3", "h4", "h5", "h6", "ul", "ol", "li", "table", "tr", "td", "th", "caption", "pre", "blockquote", "hr", "img"}

class LedgerParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.in_body = False
        self.blocks = []
        self.active = None
        self.stack = []
        self.loose = []
        self.loose_pos = None
        self.source_p_count = 0
        self.comments = 0
        self.errors = []

    def _pos(self):
        line, col = self.getpos()
        return {"line": line, "column_1based": col + 1}

    def _flush_loose(self):
        if self.loose and "".join(self.loose).strip():
            text_raw = "".join(self.loose)
            self.blocks.append({"tag": "#text", "kind": "loose_text", "locator": self.loose_pos, "text_raw": text_raw, "text_visible": html.unescape(text_raw), "attributes": {}, "boundary_hints": [], "parse_status": "unclassified"})
        self.loose = []
        self.loose_pos = None

    def _add_block(self, tag, attrs, pos, kind=None):
        self._flush_loose()
        self.active = {"tag": tag, "kind": kind or ("structural_marker" if tag in {"hr", "img"} else "content_block"), "locator": pos, "text_parts": [], "attributes": dict(attrs), "markers": [], "boundary_hints": [], "parse_status": "unclassified"}

    def _finish_active(self):
        if self.active is None:
            return
        raw = "".join(self.active.pop("text_parts"))
        self.active["text_raw"] = raw
        self.active["text_visible"] = html.unescape(raw)
        if self.active["tag"] == "img":
            self.active["kind"] = "image_reference"
            self.active["parse_status"] = "metadata_only"
        elif self.active["tag"] == "hr":
            self.active["kind"] = "separator_candidate"
            self.active["parse_status"] = "boundary_signal_only"
        elif self.active["tag"] == "#comment":
            self.active["kind"] = "comment_marker"
            self.active["parse_status"] = "non_visible_marker"
        else:
            if not self.active["text_visible"].strip():
                self.active["parse_status"] = "empty_content_block"
            m = re.fullmatch(r"\s*={4,}\s*", self.active["text_visible"])
            if m:
                self.active["kind"] = "separator_candidate"
                self.active["boundary_hints"].append({"type": "equals_rule_candidate", "decision": "candidate_only", "evidence": "text block contains four or more equals signs"})
        self.active["block_index"] = len(self.blocks) + 1
        self.blocks.append(self.active)
        self.active = None

    def handle_starttag(self, tag, attrs):
        if tag == "body":
            self.in_body = True
            return
        if not self.in_body:
            return
        self.stack.append(tag)
        if tag == "p":
            self.source_p_count += 1
        if self.active is None and tag in BLOCK_TAGS:
            self._add_block(tag, attrs, self._pos())
            if tag in {"hr", "img"}:
                self._finish_active()
        elif self.active is not None and tag in {"br", "hr", "img"}:
            self.active["markers"].append({"tag": tag, "locator": self._pos(), "attributes": dict(attrs)})

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in {"hr", "img", "br"}:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag == "body":
            if self.active is not None:
                self._finish_active()
            self._flush_loose()
            self.in_body = False
            return
        if not self.in_body:
            return
        if self.active is not None and tag == self.active["tag"]:
            self._finish_active()
        if tag in self.stack:
            idx = len(self.stack) - 1 - self.stack[::-1].index(tag)
            del self.stack[idx:]

    def handle_data(self, data):
        if not self.in_body or not data:
            return
        if self.active is not None:
            self.active["text_parts"].append(data)
        else:
            if self.loose_pos is None:
                self.loose_pos = self._pos()
            self.loose.append(data)

    def handle_entityref(self, name):
        if not self.in_body:
            return
        token = f"&{name};"
        if self.active is not None:
            self.active["text_parts"].append(token)
        else:
            if self.loose_pos is None:
                self.loose_pos = self._pos()
            self.loose.append(token)

    def handle_charref(self, name):
        if not self.in_body:
            return
        token = f"&#{name};"
        if self.active is not None:
            self.active["text_parts"].append(token)
        else:
            if self.loose_pos is None:
                self.loose_pos = self._pos()
            self.loose.append(token)

    def handle_comment(self, data):
        if not self.in_body:
            return
        self.comments += 1
        if self.active is not None:
            self.active["markers"].append({"tag": "#comment", "locator": self._pos(), "text_raw": data})
        else:
            self._add_block("#comment", {"comment": data}, self._pos(), kind="comment_marker")
            self._finish_active()

    def close(self):
        super().close()
        if self.active is not None:
            self._finish_active()
        self._flush_loose()


def main():
    ap = argparse.ArgumentParser(description="Build a one-page ordered HTML block ledger.")
    ap.add_argument("source", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    raw = args.source.read_bytes()
    text = raw.decode("utf-8-sig", errors="strict")
    parser = LedgerParser()
    parser.feed(text)
    parser.close()
    for i, block in enumerate(parser.blocks, 1):
        block["block_index"] = i
    result = {
        "ledger_version": "ordered-block-ledger-0.1",
        "parser_version": PARSER_VERSION,
        "config": {"body_only": True, "block_tags": sorted(BLOCK_TAGS), "visible_text_policy": "preserve source text and entity spellings; text_visible is derived by HTML entity decoding", "boundary_policy": "mark separator candidates only; do not split entries"},
        "source": {"repository": "https://github.com/qwe17283991/UHTrpg326", "commit": COMMIT, "path": "D級輔助物品.htm", "url": SOURCE_URL, "sha256": hashlib.sha256(raw).hexdigest(), "byte_length": len(raw), "encoding": "utf-8"},
        "summary": {"ledger_block_count": len(parser.blocks), "source_p_tag_count": parser.source_p_count, "comment_marker_count": parser.comments, "warnings": parser.errors},
        "blocks": parser.blocks,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result["summary"], ensure_ascii=False))
    print(result["source"]["sha256"])

if __name__ == "__main__":
    main()
